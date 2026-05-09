import asyncio
import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from database.db import expire_old_trips

logger = logging.getLogger(__name__)


async def _expire_job():
    logger.info("Muddati o'tgan e'lonlar tekshirilmoqda...")
    await expire_old_trips()
    logger.info("Muddati o'tgan e'lonlar arxivlandi.")


def start_scheduler(bot=None) -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler(timezone="Asia/Tashkent")
    scheduler.add_job(_expire_job, "interval", minutes=30, id="expire_trips")
    scheduler.start()
    logger.info("Scheduler ishga tushdi (har 30 daqiqada).")
    return scheduler
