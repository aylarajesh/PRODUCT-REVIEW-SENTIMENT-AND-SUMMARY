# Block 1: Setup
import os
from dotenv import load_dotenv

# Read the .env file and put its values into environment variables
load_dotenv()

# Secrets the app uses: {name the code expects: name it is stored under}
SECRETS = {
    "GEMINI_API_KEY": "GEMINI_API_KEY",
    "LANGFUSE_PUBLIC_KEY": "LANGFUSE_PUBLIC_KEY",
    "LANGFUSE_SECRET_KEY": "LANGFUSE_SECRET_KEY",
    "LANGFUSE_BASE_URL": "LANGFUSE_BASE_URL"
}

# Copy each secret to the expected name.
# A missing one is reported, and the app carries on.
try:
    for env_name, secret_name in SECRETS.items():
        try:
            os.environ[env_name] = os.getenv(secret_name)
        except Exception:
            print("Secret not found:", secret_name)
except Exception:
    pass  


# Models, written as "provider:model name"
MAIN_MODEL = "google_genai:gemini-3.5-flash-lite"
FALLBACK_MODEL = "google_genai:gemini-3.1-flash-lite"
MAX_RETRIES = 5

# Redis cache
REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379")
CACHE_SECONDS = 24 * 60 * 60  # keep answers for one day
