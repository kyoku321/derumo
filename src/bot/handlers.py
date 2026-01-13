import re
import json
from slack_bolt.app.async_app import AsyncApp
from slack_sdk.web.async_client import AsyncWebClient
from src.parser.email_parser import EmailParser
from src.skills.executor import AgentExecutor
from src.bot.messages import Messages
from src.state.state_manager import StateManager, ExecutionState
from src.config import Config

RISK_LEVEL_PATTERN = re.compile(r"リスクレベル")

class SlackBotHandler:
    def __init__(self, app: AsyncApp, parser: EmailParser, executor: AgentExecutor):
        self.app = app
        self.parser = parser
        self.executor = executor
        self.state_manager = StateManager()
        self.setup_handlers()
    
    def setup_handlers(self):
        @self.app.event("message")
        async def handle_security_email(message, client: AsyncWebClient, say, logger):
            """Handle incoming security email messages"""
            print(f"\n{'='*60}")
            print(f"🚨 handle_security_email called")
            print(f"{'='*60}\n")

            channel_id = message["channel"]
            ts = message["ts"]
            text = message.get("text", "")

            # Handle email file attachments
            if not text and 'files' in message and message['files']:
                file = message['files'][0]
                if file.get('filetype') == 'email':
                    text = file.get('plain_text', '')

            if not RISK_LEVEL_PATTERN.search(text):
                return

            if Config.DEBUG:
                print(f"✅ Keyword matched - processing security email")
                print(f"   Channel: {channel_id}")
                print(f"   Text length: {len(text)} chars\n")

            logger.info(f"Security email detected - Channel: {channel_id}, TS: {ts}")

            try:
                # Parse email for ALL vulnerabilities
                if Config.DEBUG:
                    print(f"🔄 Parsing email content...")

                email_result = self.parser.parse(text)

                if Config.DEBUG:
                    print(f"✅ Parsed {len(email_result.vulnerabilities)} vulnerabilities")

                # Process each vulnerability separately
                for vuln in email_result.vulnerabilities:
                    if Config.DEBUG:
                        print(f"\n📋 Processing vulnerability ID: {vuln.vulnerability_id}")
                        print(f"   Risk Level: {vuln.risk_level}")
                        print(f"   Package: {vuln.package_name}")

                    if vuln.risk_level >= 5:
                        # High risk - needs immediate action
                        await client.reactions_add(
                            channel=channel_id,
                            timestamp=ts,
                            name="red_circle"
                        )

                        blocks = Messages.create_confirmation_blocks(vuln)
                        await client.chat_postMessage(
                            channel=channel_id,
                            thread_ts=ts,
                            blocks=blocks,
                            text=f"緊急対応が必要 (リスクレベル {vuln.risk_level})"
                        )
                    else:
                        # Low risk - just note and skip
                        await client.reactions_add(
                            channel=channel_id,
                            timestamp=ts,
                            name="large_blue_circle"
                        )

                        skip_message = Messages.create_skip_message(vuln)
                        await client.chat_postMessage(
                            channel=channel_id,
                            thread_ts=ts,
                            text=skip_message
                        )

            except Exception as e:
                if Config.DEBUG:
                    print(f"❌ Email parsing failed: {str(e)}")
                    import traceback
                    traceback.print_exc()

                await client.chat_postMessage(
                    channel=channel_id,
                    thread_ts=ts,
                    text=f"❌ メール解析エラー: {str(e)}"
                )
        
        @self.app.action("execute_patch")
        async def handle_execute_patch(ack, body, client: AsyncWebClient):
            """Start patch execution - create execution plan"""
            await ack()
            
            channel_id = body["channel"]["id"]
            thread_ts = body["message"]["thread_ts"]
            message_ts = body["message"]["ts"]
            
            try:
                values = body["state"]["values"]
                target_host = values["host_select"]["host_select_action"]["selected_option"]["value"]
                package_name = values["package_input"]["package_input_action"]["value"]
                vulnerability_id = body["actions"][0].get("value", "unknown")
                
                if Config.DEBUG:
                    print(f"\n🚀 Starting patch execution")
                    print(f"   Host: {target_host}")
                    print(f"   Package: {package_name}")
                    print(f"   Vuln ID: {vulnerability_id}\n")
                
                # Update original confirmation message to remove buttons
                await client.chat_update(
                    channel=channel_id,
                    ts=message_ts,
                    text=f"✅ 選択完了: `{target_host}` の `{package_name}` - 実行計画を作成中..."
                )
                
                # Post processing message in thread
                await client.chat_postMessage(
                    channel=channel_id,
                    thread_ts=thread_ts,
                    text=f"🔄 `{target_host}` の `{package_name}` の補丁修復を準備中..."
                )
                
                # Generate execution plan using vLLM
                host_info = self.executor.ssh.get_host_info(target_host)
                execution_plan = self.executor.plan_execution(
                    hostname=target_host,
                    package_name=package_name,
                    task_description=f"{package_name} のセキュリティパッチ適用"
                )
                
                if Config.DEBUG:
                    print(f"📋 Generated {len(execution_plan)} steps")
                
                # Save state
                state = ExecutionState(
                    vulnerability_id=vulnerability_id,
                    hostname=target_host,
                    package_name=package_name,
                    os_type=host_info.os_type,
                    execution_plan=execution_plan,
                    current_step_index=0
                )
                self.state_manager.save_state(thread_ts, state)
                
                # Show first step for user confirmation
                current_step = state.current_step
                if current_step:
                    step_blocks = Messages.create_step_confirmation_blocks(
                        step_info={
                            "action": current_step.action,
                            "command": current_step.command,
                            "description": current_step.description
                        },
                        current_step=current_step.step_number,
                        total_steps=len(execution_plan),
                        previous_result=None
                    )
                    
                    await client.chat_postMessage(
                        channel=channel_id,
                        thread_ts=thread_ts,
                        blocks=step_blocks,
                        text=f"ステップ {current_step.step_number}: {current_step.description}"
                    )
                
            except Exception as e:
                if Config.DEBUG:
                    print(f"❌ Execution planning failed: {str(e)}")
                    import traceback
                    traceback.print_exc()
                
                await client.chat_postMessage(
                    channel=channel_id,
                    thread_ts=thread_ts,
                    text=f"❌ 実行計画エラー: {str(e)}"
                )
        
        @self.app.action("execute_step")
        async def handle_execute_step(ack, body, client: AsyncWebClient):
            """Execute a single step and show next step"""
            await ack()
            
            channel_id = body["channel"]["id"]
            thread_ts = body["message"]["thread_ts"]
            message_ts = body["message"]["ts"]
            
            try:
                # Get state
                state = self.state_manager.get_state(thread_ts)
                if not state:
                    await client.chat_postMessage(
                        channel=channel_id,
                        thread_ts=thread_ts,
                        text="❌ 実行状態が見つかりません"
                    )
                    return
                
                current_step = state.current_step
                if not current_step:
                    await client.chat_postMessage(
                        channel=channel_id,
                        thread_ts=thread_ts,
                        text="❌ 実行ステップが見つかりません"
                    )
                    return
                
                # Update message to show execution
                await client.chat_update(
                    channel=channel_id,
                    ts=message_ts,
                    blocks=Messages.create_executing_blocks(),
                    text="実行中..."
                )
                
                # Execute the command
                if Config.DEBUG:
                    print(f"\n⚙️ Executing step {current_step.step_number}")
                    print(f"   Command: {current_step.command}\n")
                
                result = self.executor.execute_step(state.hostname, current_step)
                
                # Post result
                await client.chat_postMessage(
                    channel=channel_id,
                    thread_ts=thread_ts,
                    text=f"✅ ステップ {current_step.step_number} 完了\n```\n{result[:1000]}\n```"
                )
                
                # Move to next step
                state.advance_step()
                self.state_manager.save_state(thread_ts, state)
                
                next_step = state.current_step
                if next_step:
                    # Show next step
                    step_blocks = Messages.create_step_confirmation_blocks(
                        step_info={
                            "action": next_step.action,
                            "command": next_step.command,
                            "description": next_step.description
                        },
                        current_step=next_step.step_number,
                        total_steps=len(state.execution_plan),
                        previous_result=result
                    )
                    
                    await client.chat_update(
                        channel=channel_id,
                        ts=message_ts,
                        blocks=step_blocks,
                        text=f"ステップ {next_step.step_number}: {next_step.description}"
                    )
                else:
                    # All steps completed
                    await client.chat_update(
                        channel=channel_id,
                        ts=message_ts,
                        blocks=Messages.create_completed_blocks(),
                        text="完了"
                    )
                    
                    await client.chat_postMessage(
                        channel=channel_id,
                        thread_ts=thread_ts,
                        text=f"✅ **補丁修復完了**\n\n全 {len(state.execution_plan)} ステップが正常に実行されました。"
                    )
                    
                    # Clear state
                    self.state_manager.clear_state(thread_ts)
            
            except Exception as e:
                if Config.DEBUG:
                    print(f"❌ Step execution failed: {str(e)}")
                    import traceback
                    traceback.print_exc()
                
                await client.chat_postMessage(
                    channel=channel_id,
                    thread_ts=thread_ts,
                    text=f"❌ ステップ実行エラー: {str(e)}"
                )
        
        @self.app.action("skip_step")
        async def handle_skip_step(ack, body, client: AsyncWebClient):
            """Skip current step and move to next"""
            await ack()
            
            channel_id = body["channel"]["id"]
            thread_ts = body["message"]["thread_ts"]
            message_ts = body["message"]["ts"]
            
            try:
                state = self.state_manager.get_state(thread_ts)
                if not state:
                    return
                
                current_step = state.current_step
                if current_step:
                    await client.chat_postMessage(
                        channel=channel_id,
                        thread_ts=thread_ts,
                        text=f"⏭️ ステップ {current_step.step_number} をスキップしました"
                    )
                
                # Move to next step
                state.advance_step()
                self.state_manager.save_state(thread_ts, state)
                
                next_step = state.current_step
                if next_step:
                    step_blocks = Messages.create_step_confirmation_blocks(
                        step_info={
                            "action": next_step.action,
                            "command": next_step.command,
                            "description": next_step.description
                        },
                        current_step=next_step.step_number,
                        total_steps=len(state.execution_plan),
                        previous_result="(スキップ)"
                    )
                    
                    await client.chat_update(
                        channel=channel_id,
                        ts=message_ts,
                        blocks=step_blocks,
                        text=f"ステップ {next_step.step_number}"
                    )
                else:
                    await client.chat_update(
                        channel=channel_id,
                        ts=message_ts,
                        text="完了（一部スキップ）"
                    )
                    self.state_manager.clear_state(thread_ts)
            
            except Exception as e:
                if Config.DEBUG:
                    print(f"❌ Skip failed: {str(e)}")
        
        @self.app.action("abort_execution")
        async def handle_abort_execution(ack, body, client: AsyncWebClient):
            """Abort entire execution"""
            await ack()
            
            channel_id = body["channel"]["id"]
            thread_ts = body["message"]["thread_ts"]
            message_ts = body["message"]["ts"]
            
            # Clear state
            self.state_manager.clear_state(thread_ts)
            
            await client.chat_update(
                channel=channel_id,
                ts=message_ts,
                text="❌ 実行を中止しました"
            )
            
            await client.chat_postMessage(
                channel=channel_id,
                thread_ts=thread_ts,
                text="🛑 補丁修復を中止しました"
            )
        
        @self.app.action("cancel_patch")
        async def handle_cancel_patch(ack, body, client: AsyncWebClient):
            """Cancel patch before execution starts"""
            await ack()
            
            channel_id = body["channel"]["id"]
            message_ts = body["message"]["ts"]
            thread_ts = body["message"].get("thread_ts", message_ts)
            
            # Update original message to show cancelled status
            await client.chat_update(
                channel=channel_id,
                ts=message_ts,
                text="❌ キャンセルしました"
            )
            
            # Post cancellation confirmation in thread
            await client.chat_postMessage(
                channel=channel_id,
                thread_ts=thread_ts,
                text="❌ 補丁修復をキャンセルしました"
            )
