# Security Patch Bot - Simplified Advisory Mode

Slack-based security email advisor that analyzes vulnerability emails and provides command suggestions.

## Features

- 📧 **AI Email Parsing**: Uses LLM to parse security vulnerability emails
- 🔴 **Risk Assessment**: Automatically assesses risk levels and applies appropriate emojis
- 💡 **Command Suggestions**: Generates OS-appropriate patch commands using vLLM
- 🎯 **Advisory Only**: No automatic execution - provides guidance only

## Deployment

### Docker Deployment

1. **Build Image**
```bash
docker login core.harbor.cloudcore-tu.net
g.qu@ntt.com
docker tag derumo:latest core.harbor.cloudcore-tu.net/aggpf/derumo:latest
docker push core.harbor.cloudcore-tu.net/aggpf/derumo:latest

docker tag derumo:latest quguangyu/derumo:latest
docker push quguangyu/derumo:latest
```



```bash
docker buildx build \
  --platform=linux/amd64 \
  -t derumo:latest \
  .
```

2. **Run Container**
```bash
docker run -d \
  --name derumo \
  --env-file .env \
  -v $(pwd)/data/hosts.json:/app/data/hosts.json \
  derumo:latest
```

### Helm Deployment (Kubernetes)

1. **Configure values.yaml**
Edit `charts/derumo/values.yaml` with your settings (API URL, model name, etc.) and Slack tokens.

2. **Install Chart**
```bash
helm upgrade --install derumo ./charts/derumo
```

## How It Works

### Risk Level 1-4 (Low Risk)

1. Bot detects email with `リスクレベル` keyword
2. Parses vulnerability information
3. Adds 🔵 emoji
4. Posts skip message in thread: "リスクレベルX は無視できます"

### Risk Level 5 (High Risk)

1. Bot detects high-risk vulnerability
2. Adds 🔴 emoji  
3. Generates command suggestions using vLLM based on:
   - Package name
   - Target host OS type
   - Security patch requirements
4. Posts detailed advisory in thread with:
   - Vulnerability details
   - Step-by-step commands for each host
   - Safety warnings

## Architecture

```
derumo/
├── src/
│   ├── bot/
│   │   ├── app.py           # Slack Bolt app setup
│   │   └── handlers.py      # Event handlers
│   ├── llm/
│   │   ├── client.py        # vLLM client
│   │   ├── prompts.py       # Email parsing prompts
│   │   └── command_prompts.py  # Command generation prompts
│   ├── parser/
│   │   └── email_parser.py  # Email parsing logic
│   ├── skills/
│   │   ├── executor.py      # Command suggestion generator
│   │   └── ssh_operations.py  # Host config manager
│   ├── models/
│   │   ├── email.py         # Vulnerability data models
│   │   └── host.py          # Host info model
│   ├── config.py            # Configuration
│   └── main.py              # Entry point
├── data/
│   └── hosts.json           # Host configurations (via ConfigMap in K8s)
└── .env                     # Environment variables (via Secret in K8s)
```

## Development

```bash
# Run tests
python -m pytest tests/

# Check setup
python check_setup.py

# Debug mode
# Set DEBUG=True in .env
```
