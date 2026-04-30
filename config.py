import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

CLAUDE_MODEL = "claude-sonnet-4-6"

SOLODIT_BASE_URL = "https://solodit.xyz"

SEVERITY_ORDER = ["CRITICAL", "HIGH", "MEDIUM", "LOW", "INFORMATIONAL"]

PLATFORMS = ["code4rena", "sherlock", "immunefi", "cantina", "generic"]


def require_api_key() -> str:
    if not ANTHROPIC_API_KEY or ANTHROPIC_API_KEY.startswith("sk-ant-api03-your"):
        raise SystemExit(
            "\n[ERROR] ANTHROPIC_API_KEY is not set.\n"
            "1. Copy .env.example to .env\n"
            "2. Add your API key from https://console.anthropic.com\n"
        )
    return ANTHROPIC_API_KEY
