# i-NUIST 南京信息工程大学校园网自动登录脚本

![Python](https://img.shields.io/badge/Python-3.x-blue.svg)
![NUIST](https://img.shields.io/badge/School-NUIST-green.svg)
![License](https://img.shields.io/badge/license-MIT-yellow.svg)

**南京信息工程大学-本部校园网自动认证脚本（最新版）**  
支持 Windows、Mac、Linux、OpenWrt 路由器等多种平台。

---

# 📋 更新日志

## 🔖 v2.0.0 — 2026.08.30

### 🧹 代码全面重构

- ♻️ **模块化封装**：将原有分散逻辑统一封装为 `NUISTLogin` 类，提高代码复用性与可维护性
- 📁 **目录结构优化**：按功能分层组织（核心逻辑、工具函数、配置分离），便于后续扩展
- 🧪 **增加测试示例**：在 `__main__` 中提供完整使用示例，降低上手门槛
- 📝 **完善文档注释**：为所有公开方法添加详细的 Docstring，支持 IDE 智能提示

### ✨ 新增功能

- 🛠 **命令行参数支持**：可通过 `username=xxx password=xxx` 方式传参，适合脚本化调用

### 🐛 错误处理优化

- 📋 **错误码映射表**：将服务器返回的英文错误码翻译为中文提示，问题定位更直观
- ⏱️ **超时控制**：所有网络请求均设置超时时间，避免卡死
- 🧾 **调试模式**：支持 `debug=True` 打印详细请求响应，便于排查问题

---

## 🔖 v1.0.0 — 2025.10.25

### 🚀 重大更新

- 🚨 **协议升级**：认证服务器地址变更为 `http://10.255.255.16`
- 🔐 **加密增强**：引入 AES 加密逻辑，适配学校最新认证接口
- 🛠 **初始封装**：将登录逻辑初步封装为类结构

### ✨ 新增功能

- 🔐 **AES-ECB 加密**：适配学校最新认证接口，密码传输更加安全
- 🌐 **多运营商支持**：内置运营商映射（校园网/移动/电信/联通），切换更便捷
- 📡 **在线状态检测**：登录前自动检测当前账号是否在线，避免重复登录
- 🔄 **强制登录模式**：支持 `force_login` 参数，可主动注销后重新登录

---

## ✨ 功能特性

- ✅ **命令行传参**：支持 `username=xxx password=xxx` 快速登录，无需修改代码
- ✅ **自动获取 IP**：自动识别本机内网 IP，无需手动配置
- ✅ **全运营商支持**：校园网、中国移动、中国电信、中国联通
- ✅ **最新加密协议**：内置 AES 加密，完美模拟浏览器行为
- ✅ **多平台兼容**：Python 编写，可在任何支持 Python 的设备上运行
- ✅ **详细日志**：清晰的登录反馈，包含错误原因解析

---

## 🛠️ 安装

### 1. 环境准备

本脚本依赖 Python 3.x 环境，安装依赖库：

```bash
pip install requests pycryptodome
```

> **注意**：加密库请务必安装 `pycryptodome`，不要安装 `crypto`，否则会报错。

### 2. 下载脚本

```bash
git clone https://github.com/3355190239/i-NUIST.git
cd i-NUIST
```

---

## 🚀 运行方法

### 方式一：命令行传参（推荐，无需修改代码）

```bash
# 基本用法（自动使用校园网）
python login.py username=202412xxxxx password=xxxxx

# 指定运营商（1:校园网 2:移动 3:电信 4:联通）
python login.py username=202412xxxxx password=xxxxx channel=1

# 关闭调试信息（静默运行）
python login.py username=202412xxxxx password=xxxxx debug=false

# 不强制登录（检测到在线则跳过）
python login.py username=202412xxxxx password=xxxxx force=false

# 完整参数
python login.py username=202412xxxxx password=xxxxx channel=1 ifautologin=0 debug=true force=false
```

### 方式二：直接运行（修改配置文件）

如果不想每次输入参数，可以直接在脚本中配置：

打开 `login.py`，修改配置区：

```python
# ===================== 配置区 =====================
USERNAME = "202412xxxxx"     # 你的学号/账号
PASSWORD = "xxxxx"           # 你的密码
CHANNEL = "1"                # 1:校园网 2:移动 3:电信 4:联通
IFAUTOLOGIN = "0"            # 是否自动登录
BASE_URL = "http://10.255.255.16"
DEBUG = True                 # True=打印调试信息
FORCE_LOGIN = True           # True=强制注销后重新登录
# ==================================================
```

然后直接运行：

```bash
python login.py
```

### 方式三：在代码中调用

```python
from login import NUISTLogin

nuist = NUISTLogin(
    username="202412xxxxx",
    password="xxxxx",
    channel="1",
    base_url="http://10.255.255.16",
    debug=True
)

# 自动登录
result = nuist.auto_login(force_login=True)
print(result['message'])

# 或手动控制
# nuist.get_ip()
# result = nuist.login()
# result = nuist.logout()  # 注销
```

---

## 📊 运行示例

```text
===== I-NUIST校园网自动登录 =====
📡 正在获取IP地址...
✅ 获取IP成功: 10.14.223.178
📡 正在查询在线状态...
✅ 账号已在线
   👤 用户名: 202412xxxxx
   💰 余额: 0元
   ⏱️ 在线时长: 90秒
   🌐 运营商: 校园网

📌 结果: 登录成功
   👤 用户名: 202412xxxxx
   🌐 运营商: 校园网
   📍 IP: 10.14.223.178
   💰 余额: 0元
   ⏱️ 在线时长: 90秒
```

---

## 📚 API 文档

### NUISTLogin 类

#### 构造函数

```python
NUISTLogin(username, password, channel, ifautologin="0", base_url="http://10.255.255.16", debug=False)
```

| 参数 | 类型 | 说明 |
|------|------|------|
| `username` | str | 学号/账号 |
| `password` | str | 密码 |
| `channel` | str | 1=校园网，2=移动，3=电信，4=联通 |
| `ifautologin` | str | '1' 或 '0' |
| `base_url` | str | 认证服务器地址 |
| `debug` | bool | 是否打印调试信息 |

#### 方法

| 方法 | 返回值 | 说明 |
|------|--------|------|
| `get_ip()` | bool | 获取本机 IP 地址 |
| `check_online()` | (bool, dict) | 检查当前账号是否在线 |
| `login()` | dict | 执行登录 |
| `logout()` | dict | 执行注销 |
| `auto_login(force_login=False)` | dict | 自动登录（获取IP→检查状态→登录） |

#### 返回值格式

```python
{
    "success": True,        # 是否成功
    "message": "登录成功",   # 提示信息
    "data": {}              # 服务器返回的数据
}
```

---

## ⚠️ 常见错误及解决方案

| 错误提示 | 含义 | 解决方案 |
| :--- | :--- | :--- |
| `Passwd_Err` | 密码错误 | 检查输入的密码 |
| `UserName_Err` | 用户名错误 | 检查学号/账号是否正确 |
| `status_Err` | 账号欠费/状态异常 | 检查宽带账户余额 |
| `Limit Users Err` | 超出最大并发限制 | 先注销其他设备 |
| `获取会话信息失败` | 未连接到校园网 | 确保已连接 i-NUIST WiFi |
| `数据同步中...` | 注销后立即登录 | 等待几秒后重试，或用 `force=false` |

---

## 📁 项目结构

```
i-NUIST/
├── login.py          # 主脚本（含 NUISTLogin 类）
├── README.md         # 项目文档
└── LICENSE           # MIT 许可证
```

---

## ⚖️ 免责声明

本项目仅供学习交流使用，请勿用于任何商业用途或破坏学校网络安全。使用本脚本产生的任何后果由使用者自行承担。

---

## ⭐ 支持

如果本项目对你有帮助，欢迎 Star ⭐️ 或 Fork！

**GitHub**：[https://github.com/3355190239/i-NUIST](https://github.com/3355190239/i-NUIST)

---

**最后更新**：2025.10.25