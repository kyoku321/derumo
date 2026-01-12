# Security Patch Bot - 完整部署指南

## 📦 项目文件清单 (30 个文件)

### 核心代码 (13 个)
```
src/
├── __init__.py
├── config.py                    # 配置管理
├── main.py                      # 入口文件
├── bot/
│   ├── __init__.py
│   ├── app.py                   # Slack Bolt App 初始化
│   ├── handlers.py              # 事件处理器
│   └── messages.py              # Slack 消息模板
├── llm/
│   ├── __init__.py
│   ├── client.py                # LLM 客户端 (基于 vLLM)
│   └── prompts.py               # 提示词模板
├── parser/
│   ├── __init__.py
│   └── email_parser.py          # 邮件解析器
├── skills/
│   ├── __init__.py
│   ├── tools.py                 # Function Calling 工具定义
│   ├── executor.py              # Agent 执行器
│   └── ssh_operations.py        # SSH 操作封装
└── models/
    ├── __init__.py
    ├── email.py                 # 邮件解析结果模型
    └── host.py                  # 主机配置模型
```

### 配置文件 (2 个)
```
data/
└── hosts.json                   # 主机配置文件

.env.example                    # 环境变量示例
```

### 测试文件 (3 个)
```
tests/
├── test_parser.py               # 邮件解析测试
└── test_ssh.py                  # SSH 操作测试

test_email.txt                   # 测试邮件样本
```

### 文档文件 (5 个)
```
README.md                        # 项目说明
QUICKSTART.md                    # 快速启动指南
ARCHITECTURE.md                  # 系统架构文档
DEVELOPMENT.md                   # 开发指南
DEPLOYMENT.md                    # 本文件
```

### 工具脚本 (1 个)
```
check_setup.py                   # 诊断工具
```

### 其他 (2 个)
```
requirements.txt                 # Python 依赖
.gitignore                       # Git 忽略配置
```

---

## 🚀 部署步骤

### 步骤 1: 环境准备

```bash
# 确认 Python 版本 (3.8+)
python --version

# 创建虚拟环境 (推荐)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows
```

### 步骤 2: 安装依赖

```bash
pip install -r requirements.txt
```

依赖列表：
- slack-bolt>=1.18.0 (Slack Bot 框架)
- slack-sdk>=3.26.0 (Slack SDK)
- paramiko>=3.4.0 (SSH 客户端)
- requests>=2.31.0 (HTTP 客户端)
- urllib3>=2.0.0 (URL 处理)
- python-dotenv>=1.0.0 (环境变量)
- pydantic>=2.0.0 (数据验证)

### 步骤 3: 配置 Slack App

#### 3.1 创建 Slack App

1. 访问 https://api.slack.com/apps
2. 点击 "Create New App"
3. 选择 "From scratch"
4. 填写 App 名称 (如: Security Patch Bot)
5. 选择你的 Workspace

#### 3.2 启用 Socket Mode

1. 在左侧菜单选择 "Socket Mode"
2. 开启 "Enable Socket Mode"
3. 复制 "App-Level Token"

#### 3.3 配置 OAuth & Permissions

1. 在左侧菜单选择 "OAuth & Permissions"
2. 添加以下 Bot Token Scopes:
   - `channels:history`
   - `groups:history`
   - `im:history`
   - `mpim:history`
   - `chat:write`
   - `reactions:write`
   - `app_mentions:read`
   - `files:write`

3. 点击 "Install to Workspace"
4. 复制 "Bot User OAuth Token"

#### 3.4 配置 Event Subscriptions

1. 在左侧菜单选择 "Event Subscriptions"
2. 开启 "Enable Events"
3. 在 "Subscribe to bot events" 中添加:
   - `message.channels`
   - `message.groups`
   - `message.im`
   - `message.mpim`

4. 点击 "Save Changes"

#### 3.5 邀请 Bot 到频道

1. 在 Slack 中打开目标频道
2. 输入 `/invite @Security Patch Bot`
3. Bot 加入频道

### 步骤 4: 配置环境变量

```bash
# 复制示例文件
cp .env.example .env

# 编辑 .env 文件
nano .env  # 或使用你喜欢的编辑器
```

`.env` 内容:

```bash
# Slack
SLACK_BOT_TOKEN=xoxb-your-bot-token-here
SLACK_APP_TOKEN=xapp-your-app-token-here

# LLM (基于你提供的 vLLM 示例)
LLM_API_URL=https://glm.aggpf.gpu-k8s.cloudcore-tu.net/v1/chat/completions
LLM_MODEL=glm-4.7-fp8

# SSH (统一凭据，适用于所有服务器)
SSH_USERNAME=your-ssh-username
SSH_PASSWORD=your-ssh-password
```

### 步骤 5: 配置目标服务器

编辑 `data/hosts.json`:

```json
{
  "server2": {
    "hostname": "server2.example.com",
    "os_type": "ubuntu"
  },
  "server3": {
    "hostname": "server3.example.com",
    "os_type": "amzn"
  },
  "server4": {
    "hostname": "server4.example.com",
    "os_type": "centos"
  }
}
```

**支持的 os_type:**
- `ubuntu` / `debian` → 使用 `apt`
- `centos` / `rhel` → 使用 `yum`
- `amzn` (AWS Linux) → 使用 `yum`

### 步骤 6: 验证配置

```bash
# 运行诊断工具
python check_setup.py
```

预期输出:
```
==================================================
Security Patch Bot - 诊断工具
==================================================
检查配置...
✅ 配置验证通过
   - LLM API URL: https://glm.aggpf.gpu-k8s.cloudcore-tu.net/v1/chat/completions
   - LLM Model: glm-4.7-fp8
   - SSH Username: admin

检查主机配置...
✅ 找到 3 台主机配置:
   - server2: server2.example.com (ubuntu)
   - server3: server3.example.com (amzn)
   - server4: server4.example.com (centos)

检查依赖...
✅ 所有依赖已安装

测试 LLM 连接...
✅ LLM 连接成功

测试邮件解析器...
✅ 邮件解析成功:
   - 风险等级: 5
   - 脆弱性ID: 62055
   - 目标主机: ['server2']
   - 软件包: libcaca

==================================================
诊断完成: 5/5 项通过
==================================================

✅ 所有检查通过！可以运行 bot:
   python src/main.py
```

### 步骤 7: 启动 Bot

```bash
python src/main.py
```

预期输出:
```
🤖 Security Patch Bot 正在启动...
📡 监听 Slack 消息中...
🎯 触发关键词: リスクレベル
```

---

## 🧪 测试 Bot

### 测试 1: 低风险邮件 (Risk Level 3)

将 `test_email.txt` 中的 `【リスクレベル】` 改为 `3`，发送到 Slack 频道。

**预期结果:**
- Bot 添加 🔵 emoji
- 在 Thread 回复: "风险等级低，无需处理"

### 测试 2: 高风险邮件 (Risk Level 5)

发送完整的测试邮件到 Slack 频道。

**预期结果:**
- Bot 添加 🔴 emoji
- 显示确认对话框:
  - 漏洞详情
  - 目标主机选择器
  - 软件包名称输入
  - 执行/取消按钮

**执行测试:**
1. 选择目标主机 (如 server2)
2. 确认包名称 (如 libcaca)
3. 点击 "执行补丁" 按钮

**预期执行流程:**
```
🚀 开始在 server2 上处理 libcaca 的安全补丁...
🤖 正在分析任务...
🔧 正在执行 `check_package_version` 参数: {'hostname': 'server2', 'package_name': 'libcaca'}
📊 版本检查结果：
libcaca  0.99.beta19-2.2  amd64
🔧 正在执行 `apply_security_patch` 参数: {'hostname': 'server2', 'package_name': 'libcaca'}
⚙️ 正在应用安全补丁...
🔧 补丁应用结果：
Reading package lists... Done
Building dependency tree... Done
...
🔧 正在执行 `verify_patch` 参数: {'hostname': 'server2', 'package_name': 'libcaca'}
✓ 正在验证补丁...
✔️ 验证结果：
libcaca  0.99.beta20-1ubuntu1  amd64
✅ 任务完成：
安全补丁已成功应用到 server2，版本从 0.99.beta19 升级到 0.99.beta20。
```

---

## 📊 监控和日志

### 查看运行日志

Bot 运行时，所有操作都会在终端输出：

```
2024-01-12 14:30:45 - INFO - 收到安全邮件
2024-01-12 14:30:46 - INFO - 解析结果: risk_level=5, hosts=['server2']
2024-01-12 14:31:00 - INFO - 开始执行安全补丁
2024-01-12 14:31:05 - INFO - 检查版本: 0.99.beta19
2024-01-12 14:32:00 - INFO - 应用补丁完成
2024-01-12 14:32:05 - INFO - 验证结果: 0.99.beta20
```

### 在 Slack 中查看

所有操作结果都会实时显示在 Slack Thread 中，包括：
- 执行的命令
- 命令输出
- 错误信息（如有）
- 最终结果

---

## 🛠️ 故障排除

### 问题 1: Bot 不响应

**检查清单:**
- [ ] Bot 是否被邀请到频道?
- [ ] 消息是否包含 "リスクレベル"?
- [ ] Bot Token 是否正确?
- [ ] Socket Mode 是否已启用?

**解决方法:**
```bash
# 重新启动 Bot
python src/main.py

# 检查 Bot 权限
# 在 Slack App 设置中确认所有权限已启用
```

### 问题 2: SSH 连接失败

**检查清单:**
- [ ] SSH 用户名和密码是否正确?
- [ ] 目标服务器是否可达?
- [ ] SSH 端口 (22) 是否开放?
- [ ] 目标服务器 hostname 是否正确?

**解决方法:**
```bash
# 手动测试 SSH 连接
ssh your-username@server2.example.com

# 检查 .env 配置
cat .env | grep SSH
```

### 问题 3: LLM 解析失败

**检查清单:**
- [ ] LLM API URL 是否正确?
- [ ] 模型名称是否正确?
- [ ] LLM 服务是否运行中?

**解决方法:**
```bash
# 测试 LLM 连接
python -c "
from src.llm.client import LLMClient
llm = LLMClient()
result = llm.chat_completion([{'role': 'user', 'content': 'Hello'}])
print(result)
"
```

### 问题 4: 依赖安装失败

**解决方法:**
```bash
# 升级 pip
pip install --upgrade pip

# 使用国内镜像 (如需要)
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

---

## 🔒 安全建议

1. **使用 SSH 密钥认证** (更安全)
2. **定期更新依赖**: `pip install -r requirements.txt --upgrade`
3. **限制 Bot 权限**: 只授予必要的 Slack 权限
4. **审计日志**: 定期检查 Slack Thread 记录
5. **网络隔离**: 在受信任的网络环境中运行

---

## 📈 扩展功能

### 添加更多服务器

编辑 `data/hosts.json`:

```json
{
  "server2": { "hostname": "server2.example.com", "os_type": "ubuntu" },
  "server3": { "hostname": "server3.example.com", "os_type": "amzn" },
  "server4": { "hostname": "server4.example.com", "os_type": "centos" },
  "server5": { "hostname": "server5.example.com", "os_type": "ubuntu" }
}
```

### 添加新的触发关键词

编辑 `src/bot/handlers.py`:

```python
@self.app.message("リスクレベル|vulnerability|安全漏洞")
async def handle_security_email(message, client: WebClient, say):
    # ...
```

### 添加定时检查

编辑 `src/main.py`:

```python
import threading

def scheduled_check():
    while True:
        time.sleep(3600)  # 每小时检查一次
        # 实现定时检查逻辑

threading.Thread(target=scheduled_check, daemon=True).start()
```

---

## 📚 相关文档

- [README.md](README.md) - 项目概述
- [QUICKSTART.md](QUICKSTART.md) - 快速启动
- [ARCHITECTURE.md](ARCHITECTURE.md) - 系统架构
- [DEVELOPMENT.md](DEVELOPMENT.md) - 开发指南

---

## 🤝 支持

如有问题，请：
1. 查看故障排除部分
2. 运行诊断工具: `python check_setup.py`
3. 查看相关文档

---

## ✅ 部署检查清单

- [ ] Python 3.8+ 已安装
- [ ] 虚拟环境已创建
- [ ] 依赖已安装
- [ ] Slack App 已创建
- [ ] Socket Mode 已启用
- [ ] Bot Token 已获取
- [ ] Bot 已邀请到频道
- [ ] .env 已配置
- [ ] hosts.json 已配置
- [ ] 诊断工具通过
- [ ] Bot 可以正常启动
- [ ] 测试邮件可以正常处理
- [ ] SSH 连接正常
- [ ] 补丁执行成功

---

**恭喜！你现在拥有一个完整的 Security Patch Bot！** 🎉
