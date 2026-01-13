import json
import re
from src.llm.client import LLMClient
from src.llm.prompts import EMAIL_PARSE_PROMPT
from src.models.email import EmailParseResult
from src.config import Config

class EmailParser:
    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client

        if Config.DEBUG:
            print(f"\n{'='*60}")
            print(f"📧 EmailParser 初始化完成")
            print(f"{'='*60}\n")

    def parse(self, email_content: str) -> EmailParseResult:
        if Config.DEBUG:
            print(f"\n{'='*60}")
            print(f"📧 开始解析邮件")
            print(f"   Content Length: {len(email_content)} chars")
            print(f"   Content Preview: {email_content[:200] if len(email_content) > 200 else email_content}...")
            print(f"{'='*60}\n")

        messages = [
            {
                "role": "system",
                "content": EMAIL_PARSE_PROMPT
            },
            {
                "role": "user",
                "content": f"请解析以下邮件内容，提取关键信息：\n\n{email_content}"
            }
        ]

        try:
            if Config.DEBUG:
                print(f"🔄 调用 LLM 进行解析...")

            response = self.llm.chat_completion(
                messages=messages,
                temperature=0.0,
                enable_thinking=True
            )

            if Config.DEBUG:
                print(f"📝 LLM 原始响应:")
                print(f"   {response[:500]}..." if len(response) > 500 else f"   {response}")

            json_str = self._extract_json(response)
            if Config.DEBUG:
                print(f"📋 提取的 JSON:")
                print(f"   {json_str[:300]}..." if len(json_str) > 300 else f"   {json_str}")

            data = json.loads(json_str)
            result = EmailParseResult(**data)

            if Config.DEBUG:
                print(f"\n{'='*60}")
                print(f"✅ メール解析成功！")
                print(f"   System: {result.system_name}")
                print(f"   Vulnerabilities: {len(result.vulnerabilities)}")
                for i, vuln in enumerate(result.vulnerabilities, 1):
                    print(f"   [{i}] ID: {vuln.vulnerability_id}, Risk: {vuln.risk_level}, Package: {vuln.package_name}")
                print(f"{'='*60}\n")

            return result
        except Exception as e:
            if Config.DEBUG:
                print(f"\n{'='*60}")
                print(f"❌ 邮件解析失败！")
                print(f"   Error: {str(e)}")
                print(f"{'='*60}\n")
            raise Exception(f"邮件解析失败: {str(e)}")

    def _extract_json(self, text: str) -> str:
        text = text.strip()

        json_pattern = r'\{[\s\S]*\}'
        match = re.search(json_pattern, text)

        if match:
            return match.group(0)

        if text.startswith('```json'):
            return text[7:-3]
        if text.startswith('```'):
            return text[3:-3]

        return text
