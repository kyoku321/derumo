# AGENTS.md - Development Guidelines for Security Patch Bot

This document provides guidelines for AI agents working on this codebase.

## Project Overview

Slack-based security patch management bot with AI-powered email parsing and automated patch execution. Supports Ubuntu/Debian (apt) and CentOS/RHEL/AWS Linux (yum).

## Build, Lint, and Test Commands

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Run the Application
```bash
python src/main.py
```

### Run All Tests
```bash
python -m pytest tests/
```

### Run Single Test File
```bash
python -m pytest tests/test_parser.py -v
```

### Run Single Test Method
```bash
python -m pytest tests/test_parser.py::TestEmailParser::test_parse_email -v
```

### Debug/Check Setup
```bash
python check_setup.py
```

### Test Component Manually
```bash
# Test LLM client
python -c "from src.llm.client import LLMClient; c = LLMClient(); print('OK')"

# Test email parser
python -c "from src.parser.email_parser import EmailParser; from src.llm.client import LLMClient; p = EmailParser(LLMClient()); print('OK')"
```

## Code Style Guidelines

### Imports
- Use absolute imports from `src` package (e.g., `from src.config import Config`)
- Group imports: standard library → third-party → local application
- One import per line

```python
import json
import sys
import asyncio

from slack_sdk.web.async_client import AsyncWebClient
from src.config import Config
```

### Type Hints
- Use type hints for function parameters and return values
- Use `typing` module for complex types (`List`, `Dict`, `Optional`)
- Use Pydantic `BaseModel` for data structures

```python
from typing import List, Dict, Optional
from pydantic import BaseModel

class EmailParseResult(BaseModel):
    vulnerability_id: str
    risk_level: int
    target_hosts: List[str]

def check_package_version(self, hostname: str, package_name: str) -> str:
```

### Naming Conventions
- **Classes**: `PascalCase` (e.g., `SlackBotHandler`, `EmailParser`)
- **Functions/Variables**: `snake_case` (e.g., `check_package_version`, `risk_level`)
- **Constants**: `UPPER_SNAKE_CASE` (e.g., `SLACK_BOT_TOKEN`, `RISK_LEVEL_PATTERN`)
- **Private Methods**: prefix with underscore (e.g., `_execute_function`)

### Error Handling
- Use `try/except` blocks with specific exception types when possible
- Always clean up resources in `finally` blocks or use context managers
- Log errors appropriately before re-raising or returning error messages
- Provide user-friendly error messages in Slack responses

```python
try:
    resp = requests.post(url, json=payload, timeout=300, verify=False)
    resp.raise_for_status()
except requests.RequestException as e:
    raise Exception(f"LLM API request failed: {e}")
```

### Async/Await Patterns
- Use `async def` for Slack event handlers and I/O operations
- Always `await` async functions
- Use `AsyncWebClient` for Slack API calls

```python
async def handle_security_email(self, event, client: AsyncWebClient, say):
    await client.chat_postMessage(channel=channel_id, text=text)
```

### File Organization
```
src/
├── bot/           # Slack handlers, messages, app setup
├── llm/           # LLM client, prompts
├── parser/        # Email parsing logic
├── skills/        # SSH operations, executor, tools
├── models/        # Pydantic data models
├── config.py      # Configuration singleton
└── main.py        # Entry point
```

### Code Patterns

#### Config Singleton
Access configuration via class attributes:
```python
from src.config import Config

Config.SLACK_BOT_TOKEN
Config.validate()
```

#### SSH Operations
Always use `SSHManager` for remote commands:
```python
ssh_manager = SSHManager(hosts_config)
result = ssh_manager.check_package_version(hostname, package_name)
```

#### Message Templates
Use `Messages` class for Slack message blocks:
```python
from src.bot.messages import Messages

blocks = Messages.create_confirmation_blocks(result)
await client.chat_postMessage(channel=channel_id, blocks=blocks)
```

### Logging and Debug
- Use `print()` for debug output (project uses this pattern)
- Use `Config.DEBUG` flag to enable detailed logging
- Wrap print statements in debug checks:
```python
if Config.DEBUG:
    print(f"✅ Parsed result: {result.dict()}")
```

### Security Best Practices
- Never log or hardcode credentials
- Use environment variables via `.env` file
- Validate all user inputs before processing
- Use command whitelists for SSH operations
- Suppress SSL warnings only when using self-signed certs:
```python
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
```

### Adding New Features

#### New Agent Skill
1. Define tool in `src/skills/tools.py`
2. Implement SSH operation in `src/skills/ssh_operations.py`
3. Add execution logic in `src/skills/executor.py`

#### New Data Model
1. Create file in `src/models/`
2. Use Pydantic `BaseModel` with type hints
3. Export from `src/models/__init__.py` if needed

#### New OS Support
1. Update OS-specific commands in `src/skills/ssh_operations.py`
2. Add OS type to `data/hosts.json` validation

### Testing Guidelines
- Place tests in `tests/` directory
- Use `unittest` framework
- Mock external dependencies (SSH, LLM API)
- Test file naming: `test_<module>.py`
- Test class naming: `Test<ClassName>`
- Test method naming: `test_<method_name>`

```python
import unittest
from unittest.mock import Mock, patch

class TestSSHOperations(unittest.TestCase):
    @patch('src.skills.ssh_operations.paramiko.SSHClient')
    def test_check_package_version(self, mock_ssh):
        # test implementation
```
