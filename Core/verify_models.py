
import os
import sys
import asyncio
import logging
from openai import AsyncOpenAI
from dotenv import load_dotenv

# Load Env
import os
script_dir = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(script_dir, '..', 'Dashboard', 'backend', '.env')
load_dotenv(env_path)

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    # Try reading from config.py location if env failed
    sys.path.append(script_dir)
    try:
        from config import config
        # config loads env, so we might need to verify
    except:
        pass

# Force API Key if missing (Fallback logic or user provided)
# Assuming it's in env from previous steps.

client = AsyncOpenAI(
    api_key=api_key,
    base_url="https://openrouter.ai/api/v1",
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ModelTester")

MODELS_TO_TEST = [
    "anthropic/claude-3.5-sonnet",
    "google/gemini-pro-1.5",
    "google/gemini-2.0-flash-001"
]

async def test_model(model_id):
    logger.info(f"Testing model: {model_id}...")
    try:
        response = await client.chat.completions.create(
            model=model_id,
            messages=[{"role": "user", "content": "Test connection. Reply 'OK'."}],
            max_tokens=10
        )
        content = response.choices[0].message.content
        logger.info(f"SUCCESS: {model_id} | Response: {content}")
        return True
    except Exception as e:
        logger.error(f"FAILED: {model_id} | Error: {e}")
        return False

async def main():
    if not api_key:
        logger.error("No API Key found in env!")
        return

    for model in MODELS_TO_TEST:
        if await test_model(model):
            print(f"LOCKED_MODEL={model}")
            return
            
    print("ALL_MODELS_FAILED")

if __name__ == "__main__":
    asyncio.run(main())
