import requests
import urllib3
from typing import List, Dict
from src.config import Config

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class LLMClient:
    def __init__(self, api_url: str = None, model_name: str = None):
        self.api_url = api_url or Config.LLM_API_URL
        self.model_name = model_name or Config.LLM_MODEL

        if Config.DEBUG:
            print(f"\n{'='*60}")
            print(f"🤖 LLMClient 初始化完成")
            print(f"   API URL: {self.api_url}")
            print(f"   Model: {self.model_name}")
            print(f"{'='*60}\n")

    def chat_completion(
        self,
        messages: List[Dict],
        temperature: float = None,
        max_tokens: int = 4096,
        enable_thinking: bool = None,
        top_p: float = None
    ) -> str:
        temperature = temperature if temperature is not None else Config.LLM_TEMPERATURE
        top_p = top_p if top_p is not None else Config.LLM_TOP_P
        enable_thinking = enable_thinking if enable_thinking is not None else Config.LLM_ENABLE_THINKING
        if Config.DEBUG:
            print(f"\n{'='*60}")
            print(f"🚀 开始调用 LLM API")
            print(f"   Model: {self.model_name}")
            print(f"   Temperature: {temperature}")
            print(f"   Max Tokens: {max_tokens}")
            print(f"   Enable Thinking: {enable_thinking}")
            print(f"   Messages Count: {len(messages)}")
            if messages:
                first_msg = messages[0] if messages else {}
                role = first_msg.get("role", "unknown")
                content_preview = first_msg.get("content", "")[:100] if first_msg.get("content") else "(empty)"
                print(f"   First Message Role: {role}")
                print(f"   First Message Preview: {content_preview}...")
            print(f"{'='*60}\n")

        payload = {
            "model": self.model_name,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "top_p": top_p,
            "enable_thinking": enable_thinking
        }

        if Config.DEBUG:
            print(f"📡 发送请求到 {self.api_url}...")

        resp = requests.post(self.api_url, json=payload, timeout=300, verify=False)
        resp.raise_for_status()
        data = resp.json()

        content = data.get("choices", [{}])[0].get("message", {}).get("content")
        if content is None:
            raise Exception("LLM API returned empty content")

        if Config.DEBUG:
            print(f"\n{'='*60}")
            print(f"✅ LLM API 调用成功")
            print(f"   Response Length: {len(content)} chars")
            print(f"   Response Preview: {content[:200] if len(content) > 200 else content}...")
            print(f"{'='*60}\n")

        return content
