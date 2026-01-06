import os
from dotenv import load_dotenv
from langfuse import Langfuse

load_dotenv()

class LLMConfig:
    MODEL_NAME: str = "gemini-2.5-flash"

class LangfuseConfig:
    LANGFUSE_SECRET_KEY: str = os.getenv("LANGFUSE_SECRET_KEY", "")
    LANGFUSE_PUBLIC_KEY: str = os.getenv("LANGFUSE_PUBLIC_KEY", "")
    LANGFUSE_HOST: str = os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com")

class SessionConfig:
    APP_NAME = "agents"
    USER_ID = "user_001"

def get_langfuse_client():
    return Langfuse(
        secret_key=LangfuseConfig.LANGFUSE_SECRET_KEY,
        public_key=LangfuseConfig.LANGFUSE_PUBLIC_KEY,
        host=LangfuseConfig.LANGFUSE_HOST
    )