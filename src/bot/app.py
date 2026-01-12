import asyncio
from slack_bolt.app.async_app import AsyncApp
from slack_bolt.adapter.socket_mode.async_handler import AsyncSocketModeHandler
from slack_sdk.web.async_client import AsyncWebClient
from src.config import Config

class SlackApp:
    @staticmethod
    def create() -> AsyncApp:
        return AsyncApp(token=Config.SLACK_BOT_TOKEN)
    
    @staticmethod
    async def start(app: AsyncApp):
        print("📡 监听 Slack 消息中...")
        handler = AsyncSocketModeHandler(app, Config.SLACK_APP_TOKEN)
        await handler.start_async()
