# 快速启动指南

## 步骤 1: 安装依赖

```bash
pip install -r requirements.txt
```

## 步骤 2: 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入实际的配置值。

## 步骤 3: 配置目标服务器

编辑 `data/hosts.json`，添加你的服务器配置：

```json
{
  "your-server-name": {
    "hostname": "your-server.example.com",
    "os_type": "ubuntu"  # 或 "amzn", "centos", "rhel", "debian"
  }
}
```

## 步骤 4: 运行诊断工具

```bash
python check_setup.py
```

这会检查：
- ✅ 配置是否正确
- ✅ 主机配置是否有效
- ✅ 依赖是否安装
- ✅ LLM 连接是否正常
- ✅ 邮件解析是否工作

## 步骤 5: 启动 Bot

如果诊断全部通过，运行：

```bash
python src/main.py
```

## 使用说明

### 测试邮件

你可以发送以下测试邮件到 Slack 频道：

```
#情報セキュリティ管理プラットフォーム（ISMP）からの自動通知です。

【システム名】
测试系统

【リスクレベル】
5

【対象ホスト】
server2

■脆弱性ID　　：62055
■タイトル　　：Ubuntu 24.04 LTS などの libcaca にサービス妨害の問題
■CVE ID：
　CVE-2022-0856
```

### 低风险测试（Risk Level 3）

将上面的邮件中 `【リスクレベル】` 改为 `3`，Bot 应该：
- 添加 🔵 emoji
- 在 Thread 回复无需处理

### 高风险测试（Risk Level 5）

Bot 应该：
- 添加 🔴 emoji
- 显示确认对话框
- 点击执行后，显示补丁执行过程

## 故障排除

### Bot 不响应

1. 检查 Bot 是否被邀请到频道
2. 确认消息包含 `リスクレベル`
3. 查看终端日志输出

### SSH 连接失败

1. 确认 `.env` 中的 SSH 凭证正确
2. 检查服务器网络连接
3. 确认服务器 SSH 端口开放

### LLM 解析错误

1. 确认 LLM API URL 可访问
2. 检查模型名称是否正确
3. 查看终端错误信息
