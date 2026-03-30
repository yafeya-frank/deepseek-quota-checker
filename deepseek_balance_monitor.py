#!/usr/bin/env python3
"""
DeepSeek账户余额监控程序
每天检查DeepSeek API余额并显示桌面通知
"""

import os
import json
import time
import requests
import schedule
from datetime import datetime
import logging
from typing import Optional, Dict, Any

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('deepseek_monitor.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DeepSeekBalanceMonitor:
    def __init__(self, api_key: str):
        """
        初始化监控器

        Args:
            api_key: DeepSeek API密钥
        """
        self.api_key = api_key
        self.base_url = "https://api.deepseek.com"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

    def get_balance(self) -> Optional[Dict[str, Any]]:
        """
        获取账户余额信息

        Returns:
            包含余额信息的字典，如果失败返回None
        """
        try:
            # DeepSeek余额查询API端点
            # 注意：需要确认实际的API端点
            response = requests.get(
                f"{self.base_url}/billing/usage",
                headers=self.headers,
                timeout=10
            )

            if response.status_code == 200:
                data = response.json()
                logger.info(f"成功获取余额信息: {data}")
                return data
            else:
                logger.error(f"API请求失败: {response.status_code} - {response.text}")
                return None

        except requests.exceptions.RequestException as e:
            logger.error(f"网络请求错误: {e}")
            return None
        except json.JSONDecodeError as e:
            logger.error(f"JSON解析错误: {e}")
            return None

    def show_desktop_notification(self, title: str, message: str):
        """
        显示桌面通知

        Args:
            title: 通知标题
            message: 通知内容
        """
        try:
            # Windows系统使用win10toast
            from win10toast import ToastNotifier

            toaster = ToastNotifier()
            toaster.show_toast(
                title=title,
                msg=message,
                duration=10,  # 显示10秒
                threaded=True
            )
            logger.info(f"已发送桌面通知: {title} - {message}")

        except ImportError:
            logger.warning("未安装win10toast库，无法显示桌面通知")
            print(f"\n{'='*50}")
            print(f"通知: {title}")
            print(f"内容: {message}")
            print(f"{'='*50}\n")
        except Exception as e:
            logger.error(f"显示桌面通知时出错: {e}")
            print(f"\n通知: {title}\n内容: {message}\n")

    def check_and_notify(self):
        """
        检查余额并发送通知
        """
        logger.info("开始检查DeepSeek账户余额...")

        balance_info = self.get_balance()

        if balance_info:
            # 解析余额信息
            # 根据实际API响应调整字段
            total_balance = balance_info.get('total_balance', 0)
            used_balance = balance_info.get('used_balance', 0)
            remaining_balance = balance_info.get('remaining_balance', total_balance - used_balance)

            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # 创建通知消息
            title = "DeepSeek账户余额通知"
            message = f"""
时间: {current_time}
总余额: ${total_balance:.2f}
已使用: ${used_balance:.2f}
剩余余额: ${remaining_balance:.2f}
            """.strip()

            # 显示通知
            self.show_desktop_notification(title, message)

            # 记录到文件
            self.log_balance(balance_info)
        else:
            error_msg = "无法获取DeepSeek账户余额信息，请检查API密钥和网络连接"
            logger.error(error_msg)
            self.show_desktop_notification("DeepSeek监控错误", error_msg)

    def log_balance(self, balance_info: Dict[str, Any]):
        """
        记录余额信息到日志文件

        Args:
            balance_info: 余额信息字典
        """
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "balance_info": balance_info
        }

        log_file = "balance_history.json"

        try:
            # 读取现有日志
            if os.path.exists(log_file):
                with open(log_file, 'r', encoding='utf-8') as f:
                    history = json.load(f)
            else:
                history = []

            # 添加新记录
            history.append(log_entry)

            # 保存日志（只保留最近100条记录）
            if len(history) > 100:
                history = history[-100:]

            with open(log_file, 'w', encoding='utf-8') as f:
                json.dump(history, f, indent=2, ensure_ascii=False)

            logger.info(f"余额信息已记录到 {log_file}")

        except Exception as e:
            logger.error(f"记录余额信息时出错: {e}")

    def run_daily(self, check_time: str = "09:00"):
        """
        设置每日定时检查

        Args:
            check_time: 每日检查时间，格式为"HH:MM"
        """
        logger.info(f"设置每日 {check_time} 检查DeepSeek账户余额")

        # 安排每日任务
        schedule.every().day.at(check_time).do(self.check_and_notify)

        # 立即运行一次
        self.check_and_notify()

        logger.info("监控程序已启动，按Ctrl+C退出")

        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # 每分钟检查一次是否有任务需要执行
        except KeyboardInterrupt:
            logger.info("监控程序已停止")
        except Exception as e:
            logger.error(f"监控程序运行时出错: {e}")

def main():
    """主函数"""
    print("="*60)
    print("DeepSeek账户余额监控程序")
    print("="*60)

    # 检查API密钥
    api_key = os.environ.get("DEEPSEEK_API_KEY")

    if not api_key:
        print("\n请设置DEEPSEEK_API_KEY环境变量:")
        print("Windows: set DEEPSEEK_API_KEY=your_api_key_here")
        print("Linux/Mac: export DEEPSEEK_API_KEY=your_api_key_here")
        print("\n或者直接在下方输入API密钥:")
        api_key = input("API密钥: ").strip()

        if not api_key:
            print("错误: 必须提供API密钥")
            return

    # 创建监控器
    monitor = DeepSeekBalanceMonitor(api_key)

    # 设置检查时间
    print("\n设置每日检查时间 (格式: HH:MM, 默认: 09:00)")
    check_time = input("检查时间: ").strip()

    if not check_time:
        check_time = "09:00"

    # 验证时间格式
    try:
        datetime.strptime(check_time, "%H:%M")
    except ValueError:
        print(f"错误: 时间格式无效，使用默认时间 09:00")
        check_time = "09:00"

    print(f"\n监控设置:")
    print(f"- API密钥: {'*' * min(8, len(api_key))}...")
    print(f"- 检查时间: 每天 {check_time}")
    print(f"- 通知方式: 桌面通知")
    print(f"- 日志文件: deepseek_monitor.log")
    print(f"- 历史记录: balance_history.json")
    print("\n开始监控...")

    # 运行监控
    monitor.run_daily(check_time)

if __name__ == "__main__":
    main()