import re
from slack_bolt.app.async_app import AsyncApp
from slack_sdk.web.async_client import AsyncWebClient
from src.parser.email_parser import EmailParser
from src.skills.executor import AgentExecutor
from src.config import Config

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
            """Handle incoming security email messages"""
            print(f"\n{'='*60}")
            print(f"🚨 Security email detected")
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

                # Filter vulnerabilities based on keywords and risk level
                filtered_vulns = []
                for vuln in email_result.vulnerabilities:
                    title = vuln.title
                    risk = vuln.risk_level
                    
                    # 1. Ignore if title contains "更新"
                    if "更新" in title:
                        if Config.DEBUG:
                            print(f"⏩ Ignoring vulnerability (Keyword: 更新): {title}")
                        continue
                    
                    # 2. Ignore if title contains "初報" and risk is 1-4
                    if "初報" in title and risk < 5:
                        if Config.DEBUG:
                            print(f"⏩ Ignoring vulnerability (Keyword: 初報, Risk: {risk}): {title}")
                        continue
                    
                    filtered_vulns.append(vuln)

                if not filtered_vulns:
                    if Config.DEBUG:
                        print("ℹ️ No vulnerabilities remaining after filtering.")
                    return

                if Config.DEBUG:
                    print(f"✅ {len(filtered_vulns)} vulnerabilities remaining after filtering")

                # Filter for risk level 5
                risk_5_vulns = [v for v in filtered_vulns if v.risk_level >= 5]
                
                if risk_5_vulns:
                    # If there's at least one risk 5, only process risk 5s
                    if Config.DEBUG:
                        print(f"🚨 Risk level 5 detected. Processing {len(risk_5_vulns)} vulnerabilities.")

                    # Add red emoji once
                    await client.reactions_add(
                        channel=channel_id,
                        timestamp=ts,
                        name="red_circle"
                    )

                    # Post advice for each risk 5 vulnerability
                    for vuln in risk_5_vulns:
                        advice_message = await self._generate_advice(vuln)
                        await client.chat_postMessage(
                            channel=channel_id,
                            thread_ts=ts,
                            text=advice_message
                        )
                else:
                    # Only low risk vulnerabilities
                    if Config.DEBUG:
                        print(f"🔵 No risk level 5 detected. Processing all {len(email_result.vulnerabilities)} low-risk vulnerabilities.")

                    # Add blue emoji once
                    await client.reactions_add(
                        channel=channel_id,
                        timestamp=ts,
                        name="large_blue_circle"
                    )

                    # Post skip message for each
                    for vuln in filtered_vulns:
                        skip_message = self._create_skip_message(vuln)
                        await client.chat_postMessage(
                            channel=channel_id,
                            thread_ts=ts,
                            text=skip_message
                        )

            except Exception as e:
                # Handle "already_reacted" separately if it somehow occurs
                if "already_reacted" in str(e):
                    if Config.DEBUG:
                        print("⚠️ Already reacted to this message.")
                    return

                if Config.DEBUG:
                    print(f"❌ Email parsing failed: {str(e)}")
                    import traceback
                    traceback.print_exc()

                await client.chat_postMessage(
                    channel=channel_id,
                    thread_ts=ts,
                    text=f"❌ メール解析エラー: {str(e)}"
                )
    
    def _create_skip_message(self, vuln) -> str:
        """Create message for low-risk vulnerabilities"""
        return (
            f"🔵 **リスクレベル {vuln.risk_level} - 対応不要**\n\n"
            f"脆弱性ID: {vuln.vulnerability_id}\n"
            f"タイトル: {vuln.title}\n\n"
            f"リスクレベル{vuln.risk_level}は無視できます。"
        )
    
    async def _generate_advice(self, vuln) -> str:
        """Generate command suggestions for high-risk vulnerabilities"""
        # Build advice message header
        advice = f"🔴 **リスクレベル {vuln.risk_level} - 緊急対応が必要**\n\n"
        advice += f"**脆弱性情報:**\n"
        advice += f"- ID: {vuln.vulnerability_id}\n"
        advice += f"- タイトル: {vuln.title}\n"
        advice += f"- CVE: {vuln.cve_id}\n"
        advice += f"- 対象ホスト: {', '.join(vuln.target_hosts)}\n"
        advice += f"- パッケージ: {vuln.package_name}\n"
        advice += f"- 対策期限: {vuln.deadline}\n"
        advice += f"- CVSS: {vuln.cvss_score}\n\n"
        
        # Generate command suggestions for each host
        advice += "**推奨される対応手順:**\n\n"
        
        for host in vuln.target_hosts:
            try:
                # Check if host exists in configuration
                if host not in self.executor.ssh.hosts:
                    advice += f"⚠️ {host}: ホスト設定が見つかりません\n\n"
                    continue
                
                host_info = self.executor.ssh.get_host_info(host)
                
                # Generate execution plan
                execution_plan = self.executor.plan_execution(
                    hostname=host,
                    package_name=vuln.package_name,
                    task_description=f"{vuln.package_name} のセキュリティパッチ適用"
                )
                
                advice += f"**{host}** (OS: {host_info.os_type}):\n"
                for step in execution_plan:
                    advice += f"{step.step_number}. {step.description}\n"
                    advice += f"   ```\n   {step.command}\n   ```\n"
                advice += "\n"
                
            except Exception as e:
                if Config.DEBUG:
                    print(f"❌ Failed to generate advice for {host}: {e}")
                advice += f"⚠️ {host}: コマンド生成エラー - {str(e)}\n\n"
        
        advice += "---\n"
        advice += "⚠️ **注意**: 上記コマンドは参考です。実行前に内容を確認してください。"
        
        return advice
