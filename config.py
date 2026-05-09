import os
from pathlib import Path

from dotenv import load_dotenv

_env_dir = Path(__file__).resolve().parent
load_dotenv(_env_dir / ".env")
load_dotenv(_env_dir / "bot.env")

BOT_TOKEN: str = (os.getenv("BOT_TOKEN") or "").strip()
if not BOT_TOKEN:
    raise RuntimeError(
        "BOT_TOKEN topilmadi. .env yoki bot.env da BOT_TOKEN=... qo'ying "
        "(serverda: docker-compose uchun loyiha ildizida .env fayl)."
    )

DATABASE_PATH: str = os.getenv("DATABASE_PATH", "bot_database.db")
TRIP_EXPIRY_HOURS: int = 24
ADMIN_IDS: list[int] = list(map(int, os.getenv("ADMIN_IDS", "0").split(","))) if os.getenv("ADMIN_IDS") else []
