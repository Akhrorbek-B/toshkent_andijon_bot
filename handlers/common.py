from aiogram import Router, F
from aiogram.types import Message

from database.db import get_user
from keyboards import main_menu_driver, main_menu_passenger

router = Router()


@router.message()
async def unknown_message(message: Message):
    user = await get_user(message.from_user.id)
    if not user:
        await message.answer(
            "❓ Botdan foydalanish uchun /start ni bosing."
        )
        return

    kb = main_menu_driver() if user["role"] == "driver" else main_menu_passenger()
    await message.answer(
        "❓ Bunday buyruq mavjud emas.\n\nQuyidagi menyudan foydalaning:",
        reply_markup=kb,
    )
