import os
from dotenv import load_dotenv
from typing import Dict

load_dotenv()

class Config:
    SLACK_BOT_TOKEN: str = os.getenv("SLACK_BOT_TOKEN")
    SLACK_APP_TOKEN: str = os.getenv("SLACK_APP_TOKEN")
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    
    LLM_API_URL: str = os.getenv("LLM_API_URL")
    LLM_MODEL: str = os.getenv("LLM_MODEL")
    LLM_ENABLE_THINKING: bool = os.getenv("LLM_ENABLE_THINKING", "true").lower() == "true"
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.0"))
    LLM_TOP_P: float = float(os.getenv("LLM_TOP_P", "1.0"))
    
    SSH_USERNAME: str = os.getenv("SSH_USERNAME")
    SSH_PASSWORD: str = os.getenv("SSH_PASSWORD")
    
    @classmethod
    def validate(cls) -> None:
        required = [
            "SLACK_BOT_TOKEN",
            "SLACK_APP_TOKEN",
            "LLM_API_URL",
            "LLM_MODEL"
        ]
        missing = [attr for attr in required if not getattr(cls, attr)]
        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")
