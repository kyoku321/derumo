import re
from slack_bolt.app.async_app import AsyncApp
from slack_sdk.web.async_client import AsyncWebClient
from src.parser.email_parser import EmailParser
from src.skills.executor import AgentExecutor
from src.bot.messages import Messages

RISK_LEVEL_PATTERN = re.compile(r"リスクレベル")

class SlackBotHandler:
    def __init__(self, app: AsyncApp, parser: EmailParser, executor: AgentExecutor):
        self.app = app
        self.parser = parser
        self.executor = executor
        self.setup_handlers()
    
    def setup_handlers(self):
        @self.app.event("message")
        async def handle_security_email(message, client: AsyncWebClient, say, logger):
            print(f"\n{'='*60}")
            print(f"🚨🚨🚨 handle_security_email 被调用了！")
            print(f"   Message: {message}")
            print(f"{'='*60}\n")

            from src.config import Config
            channel_id = message["channel"]
            ts = message["ts"]
            text = message.get("text", "")

            # If text is empty but there's an email file, use the file content
            if not text and 'files' in message and message['files']:
                file = message['files'][0]
                if file.get('filetype') == 'email':
                    text = file.get('plain_text', '')

            if not RISK_LEVEL_PATTERN.search(text):
                return

            if Config.DEBUG:
                print(f"\n{'='*60}")
                print(f"✅ 关键词匹配成功！触发安全邮件处理流程")
                print(f"   Channel: {channel_id}")
                print(f"   Timestamp: {ts}")
                print(f"   Message Text: {text[:200] if len(text) > 200 else text}")
                print(f"   Full Text Length: {len(text)} chars")
                print(f"{'='*60}\n")

            logger.info(f"关键词匹配成功 - Channel: {channel_id}, Timestamp: {ts}")

            try:
                email_content = text
                if Config.DEBUG:
                    print(f"🔄 开始解析邮件内容...")
                    print(f"   Content Preview: {email_content[:100] if email_content else '(empty)'}...")

                result = self.parser.parse(email_content)

                if Config.DEBUG:
                    print(f"✅ 解析完成！")
                    print(f"   Risk Level: {result.risk_level}")
                    print(f"   Package: {result.package_name}")
                    print(f"   CVE ID: {result.cve_id}")

                if result.risk_level >= 5:
                    await client.reactions_add(
                        channel=channel_id,
                        timestamp=ts,
                        name="thumbsup"
                    )

                    blocks = Messages.create_confirmation_blocks(result)
                    await client.chat_postMessage(
                        channel=channel_id,
                        thread_ts=ts,
                        blocks=blocks,
                        text=f"需要立即处理的安全漏洞 (风险等级 {result.risk_level})"
                    )
                else:
                    await client.reactions_add(
                        channel=channel_id,
                        timestamp=ts,
                        name="thumbsdown"
                    )

                    await client.chat_postMessage(
                        channel=channel_id,
                        thread_ts=ts,
                        text=Messages.create_skip_message(result)
                    )

            except Exception as e:
                if Config.DEBUG:
                    print(f"\n{'='*60}")
                    print(f"❌ 邮件解析失败！")
                    print(f"   Error: {str(e)}")
                    print(f"{'='*60}\n")

                await client.chat_postMessage(
                    channel=channel_id,
                    thread_ts=ts,
                    text=f"❌ 邮件解析失败: {str(e)}"
                )
        
        @self.app.action("execute_patch")
        async def handle_execute_patch(ack, body, client: AsyncWebClient):
            await ack()
            
            channel_id = body["channel"]["id"]
            thread_ts = body["message"]["thread_ts"]
            message_ts = body["message"]["ts"]
            
            try:
                values = body["state"]["values"]
                target_host = values["host_select"]["selected_option"]["value"]
                package_name = values["package_input"]["value"]
                
                await client.chat_update(
                    channel=channel_id,
                    ts=message_ts,
                    blocks=Messages.create_executing_blocks()
                )
                
                async def thread_callback(text: str):
                    await client.chat_postMessage(
                        channel=channel_id,
                        thread_ts=thread_ts,
                        text=text
                    )
                
                await thread_callback(f"🚀 开始在 `{target_host}` 上处理 `{package_name}` 的安全补丁...")
                
                await self.executor.execute(
                    user_message=f"在主机 {target_host} 上升级软件包 {package_name}",
                    thread_callback=thread_callback
                )
                
                await client.chat_update(
                    channel=channel_id,
                    ts=message_ts,
                    blocks=Messages.create_completed_blocks()
                )
            
            except Exception as e:
                await client.chat_postMessage(
                    channel=channel_id,
                    thread_ts=thread_ts,
                    text=f"❌ 执行失败: {str(e)}"
                )
        
        @self.app.action("cancel_patch")
        async def handle_cancel_patch(ack, body, client: AsyncWebClient):
            await ack()
            
            channel_id = body["channel"]["id"]
            message_ts = body["message"]["ts"]
            
            await client.chat_update(
                channel=channel_id,
                ts=message_ts,
                text="❌ 已取消安全补丁操作"
            )
