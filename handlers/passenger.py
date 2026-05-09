from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from database.db import get_user, get_active_trips, book_trip, get_passenger_bookings
from keyboards import (
    main_menu_passenger, directions_keyboard,
    trip_inline, DIRECTIONS,
)
from states import SearchStates
from utils.formatters import format_trip, format_user

router = Router()


async def _check_passenger(message: Message) -> bool:
    user = await get_user(message.from_user.id)
    if not user:
        await message.answer("❌ Avval /start orqali ro'yxatdan o'ting.")
        return False
    return True


# ── PROFIL ─────────────────────────────────────────────────────────────────

@router.message(F.text == "👤 Profilim")
async def show_passenger_profile(message: Message):
    if not await _check_passenger(message):
        return
    user = await get_user(message.from_user.id)
    await message.answer(format_user(user))


# ── SEARCH TRIPS ───────────────────────────────────────────────────────────

@router.message(F.text == "🔍 Safar qidirish")
async def start_search(message: Message, state: FSMContext):
    if not await _check_passenger(message):
        return
    await state.clear()
    await message.answer(
        "📍 <b>Yo'nalishni tanlang:</b>",
        reply_markup=directions_keyboard(),
    )
    await state.set_state(SearchStates.waiting_for_direction)


@router.message(SearchStates.waiting_for_direction, F.text.in_(DIRECTIONS))
async def show_trips(message: Message, state: FSMContext):
    await state.clear()
    direction = message.text
    trips = await get_active_trips(direction)

    if not trips:
        await message.answer(
            f"😔 <b>{direction}</b> yo'nalishida hozirda mavjud safarlar yo'q.\n\n"
            "Keyinroq tekshiring yoki boshqa yo'nalishni tanlang.",
            reply_markup=main_menu_passenger(),
        )
        return

    await message.answer(
        f"🚌 <b>{direction}</b> — {len(trips)} ta safar topildi:\n",
        reply_markup=main_menu_passenger(),
    )
    for trip in trips:
        text = format_trip(trip, show_driver=True)
        await message.answer(text, reply_markup=trip_inline(trip["id"]))


@router.message(SearchStates.waiting_for_direction, F.text == "🔙 Orqaga")
async def search_back(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("🏠 Asosiy menyu:", reply_markup=main_menu_passenger())


# ── BOOK TRIP ──────────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("book:"))
async def process_booking(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    if not user:
        await callback.answer("❌ Avval ro'yxatdan o'ting.", show_alert=True)
        return

    trip_id = int(callback.data.split(":")[1])
    success = await book_trip(trip_id, callback.from_user.id)

    if success:
        await callback.answer("✅ Joy muvaffaqiyatli band qilindi!", show_alert=True)
        await callback.message.edit_reply_markup(reply_markup=None)
        await callback.message.answer(
            "🎟 <b>Bron tasdiqlandi!</b>\n\n"
            "Haydovchi bilan bog'laning va xavfsiz sayohat qiling! 🚀"
        )
    else:
        await callback.answer("😔 Kechirasiz, joy qolmadi.", show_alert=True)


# ── MY BOOKINGS ────────────────────────────────────────────────────────────

@router.message(F.text == "📌 Mening bronlarim")
async def my_bookings(message: Message):
    if not await _check_passenger(message):
        return

    bookings = await get_passenger_bookings(message.from_user.id)
    if not bookings:
        await message.answer(
            "📭 Hozirda band qilingan safarlaringiz yo'q.",
            reply_markup=main_menu_passenger(),
        )
        return

    await message.answer(f"📌 <b>Bronlaringiz ({len(bookings)} ta):</b>")
    for b in bookings:
        status = "✅ Faol" if b["is_active"] else "⌛ Tugagan"
        text = (
            f"{status}\n"
            f"📍 <b>{b['direction']}</b>\n"
            f"📅 {b['trip_date']}  🕐 {b['trip_time']}\n"
            f"🚗 {b['car_type']} | 💵 {b['price']:,} so'm\n"
            f"👤 Haydovchi: <b>{b['driver_name']}</b>\n"
            f"📞 Tel: <code>{b['driver_phone']}</code>\n"
            f"🗓 Bron sanasi: {b['booked_at'][:16]}"
        )
        await message.answer(text)
