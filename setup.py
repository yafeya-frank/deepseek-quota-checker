#!/usr/bin/env python3
"""
DeepSeek余额监控程序安装脚本
"""

import os
import sys
import subprocess
import platform

def check_python_version():
    """检查Python版本"""
    print("检查Python版本...")

    if sys.version_info < (3, 7):
        print(f"错误: 需要Python 3.7或更高版本，当前版本: {sys.version_info.major}.{sys.version_info.minor}")
        return False

    print(f"✓ Python版本: {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    return True

def install_dependencies():
    """安装依赖包"""
    print("\n安装依赖包...")

    requirements_file = "requirements.txt"

    if not os.path.exists(requirements_file):
        print(f"错误: 找不到 {requirements_file}")
        return False

    try:
        # 使用国内镜像源加速安装
        mirror = "https://pypi.tuna.tsinghua.edu.cn/simple"

        if platform.system() == "Windows":
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", requirements_file, "-i", mirror])
        else:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", requirements_file, "-i", mirror])

        print("✓ 依赖包安装完成")
        return True

    except subprocess.CalledProcessError as e:
        print(f"错误: 安装依赖包失败: {e}")
        return False

def create_config_file():
    """创建配置文件"""
    print("\n创建配置文件...")

    config_example = "config_example.json"
    config_file = "config.json"

    if os.path.exists(config_file):
        print(f"✓ 配置文件已存在: {config_file}")
        return True

    if os.path.exists(config_example):
        import shutil
        shutil.copy(config_example, config_file)
        print(f"✓ 已创建配置文件: {config_file}")
        print("  请编辑此文件并填入您的API密钥")
        return True
    else:
        print(f"警告: 找不到配置文件模板 {config_example}")
        return False

def create_shortcut():
    """创建快捷方式（Windows）"""
    if platform.system() != "Windows":
        return True

    print("\n创建快捷方式...")

    try:
        # 创建批处理文件
        bat_content = """@echo off
echo DeepSeek余额监控程序
echo.
python deepseek_balance_monitor_v2.py
pause
"""

        with open("启动监控.bat", "w", encoding="gbk") as f:
            f.write(bat_content)

        print("✓ 已创建启动脚本: 启动监控.bat")
        return True

    except Exception as e:
        print(f"警告: 创建快捷方式失败: {e}")
        return True  # 这不是致命错误

def show_instructions():
    """显示使用说明"""
    print("\n" + "="*60)
    print("安装完成!")
    print("="*60)

    print("\n下一步:")
    print("1. 获取DeepSeek API密钥:")
    print("   - 访问 https://platform.deepseek.com/")
    print("   - 登录您的账户")
    print("   - 创建API密钥")

    print("\n2. 运行监控程序:")

    if platform.system() == "Windows":
        print("   方法A: 双击运行 '启动监控.bat'")
        print("   方法B: 命令行运行: python deepseek_balance_monitor_v2.py")
    else:
        print("   命令行运行: python deepseek_balance_monitor_v2.py")

    print("\n3. 设置环境变量（可选）:")
    print("   Windows: set DEEPSEEK_API_KEY=your_api_key_here")
    print("   Linux/Mac: export DEEPSEEK_API_KEY=your_api_key_here")

    print("\n4. 测试API连接:")
    print("   运行: python test_api.py")

    print("\n5. 查看日志:")
    print("   - deepseek_monitor.log (程序日志)")
    print("   - balance_history.json (余额历史)")

    print("\n" + "="*60)
    print("如有问题，请查看 README.md 文件")
    print("="*60)

def main():
    """主函数"""
    print("="*60)
    print("DeepSeek余额监控程序安装向导")
    print("="*60)

    # 检查Python版本
    if not check_python_version():
        return

    # 安装依赖
    if not install_dependencies():
        print("\n是否继续? (y/n): ", end="")
        if input().strip().lower() != 'y':
            return

    # 创建配置文件
    create_config_file()

    # 创建快捷方式（Windows）
    create_shortcut()

    # 显示使用说明
    show_instructions()

    print("\n按Enter键退出...")
    input()

if __name__ == "__main__":
    main()