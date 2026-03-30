@echo off
echo DeepSeek账户余额监控程序
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到Python，请先安装Python 3.7或更高版本
    pause
    exit /b 1
)

REM 检查依赖是否安装
echo 检查Python依赖...
pip list | findstr "requests" >nul
if errorlevel 1 (
    echo 安装依赖包...
    pip install -r requirements.txt
) else (
    echo 依赖包已安装
)

echo.
echo 启动监控程序...
echo 按Ctrl+C停止程序
echo.

REM 运行监控程序
python deepseek_balance_monitor.py

pause