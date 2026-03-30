# DeepSeek账户余额监控程序

这是一个Python程序，用于监控DeepSeek API账户余额，并在每天指定时间显示桌面通知。

## 版本说明

- `deepseek_balance_monitor_v2.py`: 主程序（推荐使用）
  - 支持自动探测API端点
  - 灵活的余额解析
  - 交互式菜单
  - 余额历史记录

- `deepseek_balance_monitor.py`: 基础版本
  - 简单直接
  - 需要手动配置API端点

## 功能特性

## 功能特性

- ✅ 每日定时检查DeepSeek账户余额
- ✅ 桌面通知提醒（Windows系统）
- ✅ 余额历史记录保存
- ✅ 详细的日志记录
- ✅ 可配置的检查时间

## 快速开始

### 1. 一键安装（推荐）
```bash
python setup.py
```

### 2. 手动安装

#### 安装Python
确保已安装Python 3.7或更高版本。

#### 安装依赖
```bash
pip install -r requirements.txt
```

#### 获取DeepSeek API密钥
1. 访问 [DeepSeek平台](https://platform.deepseek.com/)
2. 登录您的账户
3. 在API密钥管理页面创建新的API密钥
4. 复制API密钥

## 使用方法

### 使用v2版本（推荐）
```bash
python deepseek_balance_monitor_v2.py
```

程序提供交互式菜单：
1. **立即检查余额**: 立即获取当前余额
2. **查看历史记录**: 查看之前的余额记录
3. **启动每日监控**: 设置定时监控
4. **测试API连接**: 测试API端点是否可用

### 设置环境变量（可选）
```bash
# Windows
set DEEPSEEK_API_KEY=your_api_key_here

# Linux/Mac
export DEEPSEEK_API_KEY=your_api_key_here
```

### 使用基础版本
```bash
python deepseek_balance_monitor.py
```

## 程序选项

### v2版本功能
1. **自动API端点探测**: 无需手动配置API端点
2. **智能余额解析**: 自动识别不同的API响应格式
3. **交互式菜单**: 提供多种操作选项
4. **余额历史记录**: 保存和查看历史余额
5. **桌面通知**: Windows系统桌面提醒

### 基础版本功能
1. **API密钥**: 必填，用于访问DeepSeek API
2. **检查时间**: 格式为 HH:MM，默认 09:00
3. **通知方式**: 桌面通知（Windows）

## 文件说明

- `deepseek_balance_monitor_v2.py`: 主程序文件（推荐）
- `deepseek_balance_monitor.py`: 基础版本程序
- `test_api.py`: API连接测试工具
- `setup.py`: 一键安装脚本
- `requirements.txt`: Python依赖包列表
- `config_example.json`: 配置文件示例
- `config.json`: 用户配置文件（安装后创建）
- `deepseek_monitor.log`: 程序运行日志
- `balance_history.json`: 余额历史记录
- `启动监控.bat`: Windows启动脚本（安装后创建）
- `run_monitor.bat`: 基础版本启动脚本

## 注意事项

1. **API端点**: 程序使用了假设的API端点 `/billing/usage`。如果DeepSeek的实际API端点不同，可能需要调整代码。
2. **Windows通知**: 桌面通知功能需要Windows 10或更高版本。
3. **网络连接**: 程序需要互联网连接来访问DeepSeek API。
4. **安全性**: API密钥会存储在环境变量或配置文件中，请妥善保管。

## 故障排除

### 问题1: 无法安装依赖
```bash
# 使用国内镜像源
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 问题2: 无法显示桌面通知
- 确保已安装 `win10toast` 库
- Windows系统需要启用通知功能
- 如果无法显示，程序会回退到命令行输出

### 问题3: API请求失败
- 检查API密钥是否正确
- 检查网络连接
- 查看 `deepseek_monitor.log` 获取详细错误信息

## 自定义开发

如果您需要修改程序功能：

1. **修改检查频率**: 在 `deepseek_balance_monitor.py` 中修改 `schedule.every().day.at(check_time)` 部分
2. **添加新的通知方式**: 在 `show_desktop_notification` 方法中添加其他通知逻辑
3. **调整API端点**: 根据DeepSeek官方文档修改 `get_balance` 方法中的API端点

## 许可证

MIT License

## 支持

如有问题或建议，请提交Issue或联系开发者。