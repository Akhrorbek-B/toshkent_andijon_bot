from aiogram import Dispatcher

from .registration import router as registration_router
from .driver import router as driver_router
from .passenger import router as passenger_router
from .common import router as common_router


def register_all_handlers(dp: Dispatcher):
    # Tartib muhim: avval aniq handler'lar, oxirda umumiy
    dp.include_router(registration_router)
    dp.include_router(driver_router)
    dp.include_router(passenger_router)
    dp.include_router(common_router)


__all__ = ["register_all_handlers"]
