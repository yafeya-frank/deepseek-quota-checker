#!/usr/bin/env python3
"""
DeepSeek账户余额监控程序 v2
支持可配置的API端点和灵活的余额解析
"""

import os
import json
import time
import requests
import schedule
from datetime import datetime
import logging
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, asdict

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

@dataclass
class BalanceInfo:
    """余额信息数据类"""
    timestamp: str
    total_balance: float
    used_balance: float
    remaining_balance: float
    currency: str = "USD"
    raw_data: Optional[Dict] = None

class DeepSeekBalanceMonitor:
    def __init__(self, api_key: str, api_endpoint: str = None):
        """
        初始化监控器

        Args:
            api_key: DeepSeek API密钥
            api_endpoint: API端点URL，如果为None则自动探测
        """
        self.api_key = api_key
        self.base_url = "https://api.deepseek.com"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        self.api_endpoint = api_endpoint
        self.balance_history: List[BalanceInfo] = []

    def discover_api_endpoint(self) -> Optional[str]:
        """
        自动探测可用的API端点

        Returns:
            可用的API端点URL，如果找不到返回None
        """
        endpoints = [
            f"{self.base_url}/billing/usage",
            f"{self.base_url}/v1/usage",
            f"{self.base_url}/v1/billing",
            f"{self.base_url}/account/balance",
            f"{self.base_url}/user/balance",
        ]

        logger.info("正在探测可用的API端点...")

        for endpoint in endpoints:
            try:
                response = requests.get(endpoint, headers=self.headers, timeout=5)
                if response.status_code == 200:
                    logger.info(f"找到可用端点: {endpoint}")
                    return endpoint
                else:
                    logger.debug(f"端点 {endpoint} 不可用: {response.status_code}")
            except requests.exceptions.RequestException as e:
                logger.debug(f"端点 {endpoint} 连接失败: {e}")

        logger.error("无法找到可用的API端点")
        return None

    def parse_balance_response(self, data: Dict[str, Any]) -> Optional[BalanceInfo]:
        """
        解析API响应，提取余额信息

        Args:
            data: API响应数据

        Returns:
            解析后的余额信息，如果解析失败返回None
        """
        try:
            # 尝试不同的字段名来提取余额信息
            balance_patterns = [
                # 模式1: 直接包含余额字段
                {
                    'total': ['total_balance', 'total_amount', 'balance', 'credit'],
                    'used': ['used_balance', 'used_amount', 'usage'],
                    'remaining': ['remaining_balance', 'remaining', 'available_balance']
                },
                # 模式2: 嵌套结构
                {
                    'total': ['data.total_balance', 'result.balance', 'account.total'],
                    'used': ['data.used_balance', 'result.usage', 'account.used'],
                    'remaining': ['data.remaining_balance', 'result.remaining', 'account.remaining']
                }
            ]

            def get_nested_value(obj, key_path):
                """获取嵌套字典的值"""
                keys = key_path.split('.')
                current = obj
                for key in keys:
                    if isinstance(current, dict) and key in current:
                        current = current[key]
                    else:
                        return None
                return current

            total_balance = None
            used_balance = None
            remaining_balance = None

            # 尝试所有模式
            for pattern in balance_patterns:
                for total_key in pattern['total']:
                    total_balance = get_nested_value(data, total_key) if '.' in total_key else data.get(total_key)
                    if total_balance is not None:
                        break

                for used_key in pattern['used']:
                    used_balance = get_nested_value(data, used_key) if '.' in used_key else data.get(used_key)
                    if used_balance is not None:
                        break

                for remaining_key in pattern['remaining']:
                    remaining_balance = get_nested_value(data, remaining_key) if '.' in remaining_key else data.get(remaining_key)
                    if remaining_balance is not None:
                        break

                # 如果找到所有值，跳出循环
                if total_balance is not None:
                    break

            # 如果只找到部分值，尝试计算缺失的值
            if total_balance is not None:
                total_balance = float(total_balance)

                if used_balance is not None:
                    used_balance = float(used_balance)
                    if remaining_balance is None:
                        remaining_balance = total_balance - used_balance
                elif remaining_balance is not None:
                    remaining_balance = float(remaining_balance)
                    if used_balance is None:
                        used_balance = total_balance - remaining_balance
                else:
                    # 只有总余额，假设剩余余额等于总余额
                    remaining_balance = total_balance
                    used_balance = 0.0

                return BalanceInfo(
                    timestamp=datetime.now().isoformat(),
                    total_balance=total_balance,
                    used_balance=used_balance,
                    remaining_balance=remaining_balance,
                    raw_data=data
                )

            logger.warning(f"无法从响应中解析余额信息: {data}")
            return None

        except (ValueError, TypeError, KeyError) as e:
            logger.error(f"解析余额信息时出错: {e}")
            return None

    def get_balance(self) -> Optional[BalanceInfo]:
        """
        获取账户余额信息

        Returns:
            余额信息对象，如果失败返回None
        """
        # 如果没有设置端点，尝试自动探测
        if not self.api_endpoint:
            self.api_endpoint = self.discover_api_endpoint()
            if not self.api_endpoint:
                return None

        try:
            response = requests.get(
                self.api_endpoint,
                headers=self.headers,
                timeout=10
            )

            if response.status_code == 200:
                data = response.json()
                logger.info(f"API响应: {json.dumps(data, indent=2)[:500]}...")

                balance_info = self.parse_balance_response(data)
                if balance_info:
                    self.balance_history.append(balance_info)
                    # 只保留最近100条记录
                    if len(self.balance_history) > 100:
                        self.balance_history = self.balance_history[-100:]

                return balance_info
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
            logger.info(f"已发送桌面通知: {title}")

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
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # 创建通知消息
            title = "DeepSeek账户余额通知"
            message = f"""
时间: {current_time}
总余额: ${balance_info.total_balance:.2f}
已使用: ${balance_info.used_balance:.2f}
剩余余额: ${balance_info.remaining_balance:.2f}
货币: {balance_info.currency}
            """.strip()

            # 显示通知
            self.show_desktop_notification(title, message)

            # 保存历史记录
            self.save_balance_history()
        else:
            error_msg = "无法获取DeepSeek账户余额信息"
            logger.error(error_msg)
            self.show_desktop_notification("DeepSeek监控错误", error_msg)

    def save_balance_history(self):
        """保存余额历史记录到文件"""
        try:
            history_data = [asdict(info) for info in self.balance_history]

            with open('balance_history.json', 'w', encoding='utf-8') as f:
                json.dump(history_data, f, indent=2, ensure_ascii=False)

            logger.info(f"已保存 {len(self.balance_history)} 条余额记录")

        except Exception as e:
            logger.error(f"保存余额历史记录时出错: {e}")

    def load_balance_history(self):
        """从文件加载余额历史记录"""
        try:
            if os.path.exists('balance_history.json'):
                with open('balance_history.json', 'r', encoding='utf-8') as f:
                    history_data = json.load(f)

                self.balance_history = [
                    BalanceInfo(**data) for data in history_data
                ]
                logger.info(f"已加载 {len(self.balance_history)} 条历史记录")

        except Exception as e:
            logger.error(f"加载余额历史记录时出错: {e}")

    def show_balance_history(self, limit: int = 10):
        """显示余额历史记录"""
        if not self.balance_history:
            print("暂无历史记录")
            return

        print(f"\n余额历史记录 (最近{min(limit, len(self.balance_history))}条):")
        print("-" * 80)

        for info in self.balance_history[-limit:]:
            date_str = datetime.fromisoformat(info.timestamp).strftime("%Y-%m-%d %H:%M")
            print(f"{date_str} | 总余额: ${info.total_balance:.2f} | "
                  f"已使用: ${info.used_balance:.2f} | "
                  f"剩余: ${info.remaining_balance:.2f}")

    def run_daily(self, check_time: str = "09:00"):
        """
        设置每日定时检查

        Args:
            check_time: 每日检查时间，格式为"HH:MM"
        """
        # 加载历史记录
        self.load_balance_history()

        logger.info(f"设置每日 {check_time} 检查DeepSeek账户余额")

        # 安排每日任务
        schedule.every().day.at(check_time).do(self.check_and_notify)

        # 立即运行一次
        self.check_and_notify()

        print(f"\n监控程序已启动，每天 {check_time} 检查余额")
        print("按Ctrl+C退出程序")
        print(f"日志文件: deepseek_monitor.log")
        print(f"历史记录: balance_history.json")

        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # 每分钟检查一次是否有任务需要执行
        except KeyboardInterrupt:
            logger.info("监控程序已停止")
            print("\n监控程序已停止")
        except Exception as e:
            logger.error(f"监控程序运行时出错: {e}")

def main():
    """主函数"""
    print("="*60)
    print("DeepSeek账户余额监控程序 v2")
    print("="*60)

    # 检查API密钥
    api_key = os.environ.get("DEEPSEEK_API_KEY")

    if not api_key:
        print("\n请设置DEEPSEEK_API_KEY环境变量或直接输入:")
        print("Windows: set DEEPSEEK_API_KEY=your_api_key_here")
        print("Linux/Mac: export DEEPSEEK_API_KEY=your_api_key_here")
        print("\n输入API密钥:")
        api_key = input("API密钥: ").strip()

        if not api_key:
            print("错误: 必须提供API密钥")
            return

    # 询问是否指定API端点
    print("\n是否指定API端点? (留空使用自动探测)")
    api_endpoint = input("API端点URL: ").strip()
    if not api_endpoint:
        api_endpoint = None
        print("将使用自动探测查找API端点")

    # 创建监控器
    monitor = DeepSeekBalanceMonitor(api_key, api_endpoint)

    # 显示选项菜单
    while True:
        print("\n" + "="*60)
        print("菜单:")
        print("1. 立即检查余额")
        print("2. 查看历史记录")
        print("3. 启动每日监控")
        print("4. 测试API连接")
        print("5. 退出")
        print("="*60)

        choice = input("请选择 (1-5): ").strip()

        if choice == "1":
            monitor.check_and_notify()
        elif choice == "2":
            limit = input("显示多少条记录? (默认10): ").strip()
            limit = int(limit) if limit.isdigit() else 10
            monitor.show_balance_history(limit)
        elif choice == "3":
            print("\n设置每日检查时间 (格式: HH:MM, 默认: 09:00)")
            check_time = input("检查时间: ").strip()
            if not check_time:
                check_time = "09:00"

            try:
                datetime.strptime(check_time, "%H:%M")
                monitor.run_daily(check_time)
                break  # 退出菜单，开始监控
            except ValueError:
                print(f"错误: 时间格式无效")
        elif choice == "4":
            print("\n测试API连接...")
            if monitor.api_endpoint:
                print(f"使用端点: {monitor.api_endpoint}")
            else:
                print("自动探测端点...")
                endpoint = monitor.discover_api_endpoint()
                if endpoint:
                    print(f"找到端点: {endpoint}")
                    monitor.api_endpoint = endpoint
                else:
                    print("未找到可用端点")
        elif choice == "5":
            print("退出程序")
            break
        else:
            print("无效选择，请重试")

if __name__ == "__main__":
    main()