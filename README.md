# Security Patch Bot

Slack-based security patch management bot with AI-powered email parsing and automated patch execution.

## Features

- 📧 **AI Email Parsing**: Uses LLM to parse security vulnerability emails and extract key information
- 🔴 **Risk Assessment**: Automatically assesses risk levels and applies appropriate actions
- 🔧 **Automated Patching**: Executes security patches on remote servers with user confirmation
- 🔒 **Multi-OS Support**: Supports Ubuntu/Debian (apt) and CentOS/RHEL/AWS Linux (yum)
- 📊 **Real-time Feedback**: Provides real-time execution results in Slack threads

## Architecture

```
derumo/
├── src/
│   ├── bot/                 # Slack Bot handlers and messages
│   ├── llm/                 # LLM client integration
│   ├── parser/              # Email parsing logic
│   ├── skills/              # Agent skills and SSH operations
│   └── models/              # Data models
├── data/
│   └── hosts.json           # Server configurations
├── .env                     # Environment variables
└── requirements.txt
```

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

Edit `.env`:

```bash
# Slack
SLACK_BOT_TOKEN=xoxb-your-bot-token
SLACK_APP_TOKEN=xapp-your-app-token

# LLM
LLM_API_URL=https://glm.aggpf.gpu-k8s.cloudcore-tu.net/v1/chat/completions
LLM_MODEL=glm-4.7-fp8

# SSH
SSH_USERNAME=admin
SSH_PASSWORD=your_password_here
```

### 3. Configure Hosts

Edit `data/hosts.json`:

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

### 4. Setup Slack App

1. Create a Slack App at https://api.slack.com/apps
2. Enable **Socket Mode**
3. Add the following OAuth scopes:
   - `channels:history`
   - `chat:write`
   - `reactions:write`
4. Install the app to your workspace
5. Invite the bot to the channel where security emails are posted

### 5. Run the Bot

```bash
python src/main.py
```

## Usage

### Triggering the Bot

The bot listens for messages containing `リスクレベル` (risk level).

### Risk Level 1-4 (Low Risk)

1. Bot detects security email with low risk level
2. Adds 🔵 emoji to the message
3. Posts a thread message explaining no action is needed

### Risk Level 5 (High Risk)

1. Bot detects security email with high risk level
2. Adds 🔴 emoji to the message
3. Posts a confirmation dialog in the thread with:
   - Vulnerability details
   - Target host selector
   - Package name input
   - Execute/Cancel buttons
4. User clicks "Execute" to approve patch
5. Bot executes the following steps in the thread:
   - Check current package version
   - Apply security patch
   - Verify patch installation
6. Bot posts real-time results for each step

## Agent Skills

The bot uses function calling to execute the following skills:

1. **check_package_version**: Check the current version of a package
2. **apply_security_patch**: Install security updates for a package
3. **verify_patch**: Verify that the patch was successfully applied

## Security

- Credentials stored in environment variables
- No hardcoded passwords
- SSH connections use Paramiko with secure key handling
- All operations require user confirmation before execution
- Command whitelist - only predefined safe commands are executed

## Development

### Running Tests

```bash
python -m pytest tests/
```

### Adding New Hosts

Add entries to `data/hosts.json`:

```json
{
  "new-host": {
    "hostname": "new-host.example.com",
    "os_type": "ubuntu"
  }
}
```

## Troubleshooting

### Bot not responding to messages

- Ensure the bot is invited to the channel
- Check that the message contains `リスクレベル`
- Verify the Slack app has the required permissions

### SSH connection failures

- Verify SSH credentials in `.env`
- Check that the server is accessible
- Ensure the SSH port (22) is not blocked by firewall

### LLM parsing errors

- Check LLM API URL and model name in `.env`
- Verify the LLM endpoint is accessible
- Review email format matches expected structure

## License

MIT
