# 开发指南

## 项目概述

这是一个基于 Slack Bolt 和 LLM 的安全补丁自动化运维助手，可以：
- 解析安全漏洞邮件
- 自动评估风险等级
- 执行远程服务器补丁更新
- 实时反馈执行结果

## 核心技术栈

- **Slack Bolt**: Python Slack 框架
- **Paramiko**: Python SSH 库
- **vLLM**: OpenAI 兼容的 LLM API
- **Pydantic**: 数据验证和类型提示

## 目录结构说明

```
derumo/
├── src/
│   ├── bot/              # Slack Bot 相关
│   │   ├── app.py        # Bolt App 初始化
│   │   ├── handlers.py   # 事件处理器
│   │   └── messages.py   # 消息模板
│   ├── llm/              # LLM 集成
│   │   ├── client.py     # LLM 客户端
│   │   └── prompts.py    # 提示词模板
│   ├── parser/           # 邮件解析
│   │   └── email_parser.py
│   ├── skills/           # Agent Skills
│   │   ├── tools.py      # Function Calling 工具定义
│   │   ├── executor.py   # 执行器
│   │   └── ssh_operations.py  # SSH 操作
│   ├── models/           # 数据模型
│   │   ├── email.py
│   │   └── host.py
│   ├── config.py         # 配置管理
│   └── main.py           # 入口文件
├── data/
│   └── hosts.json        # 主机配置
└── tests/                # 单元测试
```

## 开发流程

### 1. 修改 LLM 提示词

编辑 `src/llm/prompts.py`:

```python
EMAIL_PARSE_PROMPT = """
你的自定义提示词...
"""
```

### 2. 添加新的 Agent Skill

#### Step 1: 在 `src/skills/tools.py` 中定义工具

```python
tools = [
    # ... 现有工具
    {
        "type": "function",
        "function": {
            "name": "your_new_skill",
            "description": "描述你的新技能",
            "parameters": {
                "type": "object",
                "properties": {
                    "param1": {"type": "string", "description": "参数1"},
                    "param2": {"type": "integer", "description": "参数2"}
                },
                "required": ["param1", "param2"]
            }
        }
    }
]
```

#### Step 2: 在 `src/skills/ssh_operations.py` 中实现 SSH 操作

```python
def your_new_operation(self, hostname: str, param1: str, param2: int) -> str:
    host = self.get_host_info(hostname)
    # 实现你的 SSH 命令
    command = f"your-command {param1} {param2}"
    return self.execute_command(hostname, command)
```

#### Step 3: 在 `src/skills/executor.py` 中添加调用逻辑

```python
def _execute_function(self, function_name: str, arguments: dict, callback: callable) -> str:
    # ... 现有代码
    
    elif function_name == "your_new_skill":
        result = self.ssh.your_new_operation(
            hostname=arguments["hostname"],
            param1=arguments["param1"],
            param2=arguments["param2"]
        )
        callback(f"🎯 执行结果：\n```\n{result}\n```")
        return result
```

### 3. 支持新的操作系统

在 `src/skills/ssh_operations.py` 中添加：

```python
def check_package_version(self, hostname: str, package_name: str) -> str:
    host = self.get_host_info(hostname)
    os_type = host.os_type
    
    if os_type in ["ubuntu", "debian"]:
        command = f"dpkg -l | grep {package_name}"
    elif os_type in ["centos", "rhel", "amzn"]:
        command = f"rpm -q {package_name}"
    elif os_type == "arch":
        command = f"pacman -Q {package_name}"
    # 添加你的新 OS
    else:
        return f"Unsupported OS type: {os_type}"
    
    return self.execute_command(hostname, command)
```

### 4. 添加新的 Slack 事件处理器

在 `src/bot/handlers.py` 中添加：

```python
def setup_handlers(self):
    # ... 现有处理器
    
    @self.app.event("app_mention")
    async def handle_mention(event, client: WebClient):
        channel_id = event["channel"]
        user_id = event["user"]
        
        client.chat_postMessage(
            channel=channel_id,
            text=f"你好 <@{user_id}>! 我是安全补丁助手。"
        )
```

### 5. 添加新的数据模型

在 `src/models/` 中创建新文件：

```python
from pydantic import BaseModel
from typing import List

class YourModel(BaseModel):
    field1: str
    field2: int
    field3: List[str]
```

## 调试技巧

### 1. 启用详细日志

在 `src/main.py` 中添加：

```python
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

### 2. 测试 LLM 连接

运行诊断工具：

```bash
python check_setup.py
```

### 3. 测试单个组件

```python
# 测试邮件解析
python -c "
from src.llm.client import LLMClient
from src.parser.email_parser import EmailParser
import json

llm = LLMClient()
parser = EmailParser(llm)
with open('test_email.txt', 'r') as f:
    result = parser.parse(f.read())
print(json.dumps(result.dict(), indent=2, ensure_ascii=False))
"
```

### 4. 测试 SSH 连接

```python
# 测试 SSH
python -c "
import json
from src.skills.ssh_operations import SSHManager

with open('data/hosts.json', 'r') as f:
    hosts = json.load(f)

ssh = SSHManager(hosts)
result = ssh.check_package_version('server2', 'libcaca')
print(result)
"
```

## 单元测试

运行所有测试：

```bash
python -m pytest tests/
```

运行单个测试：

```bash
python -m pytest tests/test_parser.py -v
```

## 常见问题

### Q: 如何更改触发关键词？

修改 `src/bot/handlers.py`:

```python
@self.app.message("你的关键词")
async def handle_security_email(message, client: WebClient, say):
    # ...
```

### Q: 如何添加更多的 Slack 权限？

在 Slack App 设置页面添加，并在 `.env` 中不需要额外配置。

### Q: 如何处理 SSH 超时？

在 `src/skills/ssh_operations.py` 中调整 `timeout` 参数：

```python
client.connect(
    hostname=host.hostname,
    port=22,
    username=self.username,
    password=self.password,
    timeout=60  # 增加超时时间
)
```

### Q: 如何添加多语言支持？

在 `src/bot/messages.py` 中添加语言切换逻辑：

```python
class Messages:
    @staticmethod
    def create_skip_message(result: EmailParseResult, lang: str = "ja") -> str:
        if lang == "ja":
            return "🔵 *リスクレベル {result.risk_level} - 対応不要*"
        elif lang == "en":
            return "🔵 *Risk Level {result.risk_level} - No Action Required*"
```

## 性能优化建议

1. **SSH 连接复用**: 实现 SSH 连接池，避免频繁建立连接
2. **LLM 缓存**: 对相同的邮件内容使用缓存
3. **并发执行**: 对多个主机使用并发处理
4. **消息异步**: 使用异步 Slack API 调用

## 安全最佳实践

1. **定期更新依赖**: `pip install -r requirements.txt --upgrade`
2. **使用 SSH 密钥认证**: 比密码更安全
3. **限制 Bot 权限**: 只给予必要的 Slack 权限
4. **审计日志**: 记录所有敏感操作
5. **输入验证**: 验证所有用户输入

## 贡献指南

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

## 资源链接

- [Slack Bolt 文档](https://slack.dev/bolt-python/tutorial/getting-started)
- [Paramiko 文档](https://docs.paramiko.org/)
- [Pydantic 文档](https://docs.pydantic.dev/)
- [vLLM 文档](https://docs.vllm.ai/)
