import json
import sys
import asyncio
from src.config import Config
from slack_sdk.web.async_client import AsyncWebClient
from src.llm.client import LLMClient
from src.parser.email_parser import EmailParser
from src.skills.ssh_operations import SSHManager
from src.skills.executor import AgentExecutor
from src.bot.app import SlackApp
from src.bot.handlers import SlackBotHandler

async def main():
    try:
        Config.validate()
        
        web_client = AsyncWebClient(token=Config.SLACK_BOT_TOKEN)
        try:
            auth_info = await web_client.auth_test()
            print(f"✅ Bot Token 验证成功")
            print(f"   Workspace: {auth_info.get('team', 'unknown')}")
            print(f"   Bot User: {auth_info.get('user', 'unknown')}")
            print(f"   Bot ID: {auth_info.get('user_id', 'unknown')}")
        except Exception as e:
            print(f"❌ Bot Token 验证失败: {e}")
            print(f"   请检查 SLACK_BOT_TOKEN 是否正确")
            sys.exit(1)
        
        with open("data/hosts.json", "r", encoding="utf-8") as f:
            hosts_config = json.load(f)
        
        llm_client = LLMClient()
        
        email_parser = EmailParser(llm_client)
        
        ssh_manager = SSHManager(hosts_config)
        
        agent_executor = AgentExecutor(llm_client, ssh_manager)
        
        app = SlackApp.create()
        
        SlackBotHandler(app, email_parser, agent_executor)
        
        print("🤖 Security Patch Bot 正在启动...")
        print("📡 监听 Slack 消息中...")
        print("🎯 触发关键词: リスクレベル")
        
        await SlackApp.start(app)
    
    except KeyboardInterrupt:
        print("\n👋 Bot 已停止")
        sys.exit(0)
    except Exception as e:
        print(f"❌ 启动失败: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
