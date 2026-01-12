# 系统架构文档

## 总体架构

```
┌─────────────────────────────────────────────────────────────┐
│                        Slack Channel                         │
│  ┌──────────────┐                                            │
│  │ 邮件到达     │  包含 "リスクレベル"                        │
│  └──────────────┘                                            │
└─────────────────────────┬───────────────────────────────────┘
                          │ Socket Mode (WebSocket)
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                    Slack Bot (Bolt)                          │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Handlers                                               │  │
│  │  - 检测邮件消息 (リスクレベル)                         │  │
│  │  - 处理用户按钮点击                                    │  │
│  │  - 发送 Thread 消息反馈                                │  │
│  └──────────────────────────────────────────────────────┘  │
└───────┬──────────────────────────────────┬──────────────────┘
        │                                  │
        ▼                                  ▼
┌───────────────────────┐      ┌───────────────────────┐
│   Email Parser        │      │   Agent Executor      │
│  ┌─────────────────┐  │      │  ┌─────────────────┐  │
│  │ LLM 邮件解析    │  │      │  │ Function Calling│  │
│  │ - 提取风险等级  │  │      │  │ - 检查版本      │  │
│  │ - 提取目标主机  │  │      │  │ - 应用补丁      │  │
│  │ - 提取包名      │  │      │  │ - 验证结果      │  │
│  └─────────────────┘  │      │  └─────────────────┘  │
└───────────────────────┘      └───────────┬───────────┘
                                          │
                                          ▼
                              ┌───────────────────────┐
                              │   SSH Manager         │
                              │  ┌─────────────────┐  │
                              │  │ Paramiko SSH     │  │
                              │  │ - Ubuntu (apt)  │  │
                              │  │ - CentOS (yum)  │  │
                              │  │ - AWS Linux      │  │
                              │  └─────────────────┘  │
                              └───────────┬───────────┘
                                          │
                                          ▼
                              ┌───────────────────────┐
                              │   Target Servers       │
                              │  - server2 (Ubuntu)    │
                              │  - server3 (AWS Linux) │
                              │  - server4 (CentOS)    │
                              └───────────────────────┘
```

## 数据流

### 场景 1: 低风险邮件 (Risk Level 1-4)

```
Slack 邮件
   │
   ├─→ Bot 检测 "リスクレベル"
   │   │
   │   ├─→ LLM 解析邮件
   │   │   │
   │   │   └─→ 提取风险等级: 3
   │   │
   │   ├─→ 添加 🔵 emoji
   │   │
   │   └─→ Thread 回复: "风险等级低，无需处理"
   │
   └─→ 结束
```

### 场景 2: 高风险邮件 (Risk Level 5)

```
Slack 邮件
   │
   ├─→ Bot 检测 "リスクレベル"
   │   │
   │   ├─→ LLM 解析邮件
   │   │   │
   │   │   ├─→ 提取风险等级: 5
   │   │   ├─→ 提取目标主机: server2
   │   │   ├─→ 提取包名: libcaca
   │   │   └─→ 提取 CVE: CVE-2022-0856
   │   │
   │   ├─→ 添加 🔴 emoji
   │   │
   │   └─→ 显示确认对话框
   │       │
   │       ├─→ 用户选择主机
   │       ├─→ 用户确认包名
   │       └─→ 用户点击 "执行"
   │           │
   │           └─→ Agent Executor 开始
   │               │
   │               ├─→ Step 1: 检查当前版本
   │               │   │
   │               │   ├─→ SSH 连接 server2
   │               │   ├─→ 执行: dpkg -l | grep libcaca
   │               │   └─→ Thread 回复: "当前版本: 0.99.beta19"
   │               │
   │               ├─→ Step 2: 应用补丁
   │               │   │
   │               │   ├─→ SSH 连接 server2
   │               │   ├─→ 执行: apt-get install -y libcaca
   │               │   └─→ Thread 回复: "补丁安装成功"
   │               │
   │               ├─→ Step 3: 验证结果
   │               │   │
   │               │   ├─→ SSH 连接 server2
   │               │   ├─→ 执行: dpkg -l | grep libcaca
   │               │   └─→ Thread 回复: "最新版本: 0.99.beta20"
   │               │
   │               └─→ 更新按钮状态: "已完成"
   │
   └─→ 结束
```

## 组件说明

### 1. LLM Client (`src/llm/client.py`)

- **功能**: 与 vLLM API 通信
- **特点**: 
  - 基于 OpenAI 兼容格式
  - 支持 Thinking 模式
  - 无需 API Key

### 2. Email Parser (`src/parser/email_parser.py`)

- **功能**: 使用 LLM 解析安全邮件
- **提取信息**:
  - 风险等级 (Risk Level 1-5)
  - 目标主机列表
  - 软件包名称
  - CVE ID
  - 脆弱性标题

### 3. SSH Manager (`src/skills/ssh_operations.py`)

- **功能**: 执行远程 SSH 命令
- **支持操作系统**:
  - Ubuntu/Debian: 使用 `apt`
  - CentOS/RHEL: 使用 `yum`
  - AWS Linux: 使用 `yum`
- **操作**:
  - 检查包版本
  - 应用安全补丁
  - 验证补丁结果

### 4. Agent Executor (`src/skills/executor.py`)

- **功能**: 协调 Function Calling 流程
- **流程**:
  1. 接收用户指令
  2. LLM 决定调用哪个工具
  3. 执行对应的 SSH 操作
  4. 实时反馈到 Slack Thread

### 5. Slack Bot (`src/bot/`)

- **App**: 初始化 Slack Bolt App
- **Handlers**: 处理消息和按钮事件
- **Messages**: 生成 Slack UI 模板

## 安全特性

1. **凭据管理**
   - 所有凭证存储在 `.env` 文件
   - 不在代码中硬编码密码

2. **命令白名单**
   - 只执行预定义的安全命令
   - 不允许任意命令执行

3. **用户确认**
   - 执行前需要用户手动确认
   - 显示详细的操作信息

4. **操作审计**
   - 所有操作记录到 Slack Thread
   - 实时显示执行结果

## 配置文件

### `.env`

```bash
SLACK_BOT_TOKEN=xoxb-...
SLACK_APP_TOKEN=xapp-...
LLM_API_URL=https://...
LLM_MODEL=glm-4.7-fp8
SSH_USERNAME=admin
SSH_PASSWORD=***
```

### `data/hosts.json`

```json
{
  "server2": {
    "hostname": "server2.example.com",
    "os_type": "ubuntu"
  }
}
```

## 依赖关系

```
slack-bolt → slack_sdk
paramiko   → cryptography
pydantic
requests
python-dotenv
```

## 扩展性

### 添加新的 OS 类型

在 `SSHManager` 中添加新的 OS 处理逻辑：

```python
elif os_type == "arch":
    command = f"pacman -S {package_name}"
```

### 添加新的 Skill

在 `tools.py` 中定义新工具：

```python
{
    "name": "check_system_status",
    "description": "检查系统状态",
    "parameters": { ... }
}
```

在 `SSHManager` 中实现对应方法，并在 `executor.py` 中添加调用逻辑。
