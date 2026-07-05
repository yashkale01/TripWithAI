"""
app/config.py
Central config. AWS Free Tier note:
  Bedrock itself isn't part of the "always free" tier, but Amazon Titan Text
  and Claude Instant-class / Llama models on Bedrock are the cheapest
  pay-per-token options and have no up-front cost — good for a free-tier AWS
  account. We default to Amazon Titan Text (cheap) and Claude 3 Haiku
  (also cheap) and make the model id fully configurable via .env.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # AWS_REGION: str = "ap-south-1"
    # AWS_ACCESS_KEY_ID: str = ""
    # AWS_SECRET_ACCESS_KEY: str = ""

    # # Bedrock model ids — change freely, code is model-agnostic via adapters
    # BEDROCK_TEXT_MODEL_ID: str = "anthropic.claude-3-haiku-20240307-v1:0"
    # BEDROCK_VISION_MODEL_ID: str = "anthropic.claude-3-haiku-20240307-v1:0"
    # BEDROCK_EMBED_MODEL_ID: str = "amazon.titan-embed-text-v2:0"

    # MAX_TOKENS: int = 2000

    # # Shared secret so only Django can call this internal service
    # INTERNAL_API_KEY: str = "change-me-internal-key"
    # Add these to your settings class
    GEMINI_API_KEY: str
    GEMINI_TEXT_MODEL_ID: str = "gemini-1.5-flash"
    MAX_TOKENS: int = 2048
    
    # Put this back so the application can authenticate internal requests
    INTERNAL_API_KEY: str
    
    # Add this configuration block to ignore extra .env variables
    model_config = SettingsConfigDict(
        env_file=".env", 
        extra="ignore" # <--- THIS FIXES THE ERROR
    )


settings = Settings()
