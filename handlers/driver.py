import re
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from database.db import get_user, create_trip, get_driver_trips, deactivate_trip
from keyboards import (
    main_menu_driver, directions_keyboard,
    date_keyboard, car_type_keyboard,
    seats_keyboard, confirm_keyboard,
    skip_keyboard, driver_trip_inline,
    confirm_delete_inline, DIRECTIONS, CAR_TYPES,
)
from states import TripCreationStates
from utils.formatters import format_trip, format_user

router = Router()

TIME_RE = re.compile(r"^\d{1,2}:\d{2}$")
PRICE_RE = re.compile(r"^\d{4,7}$")


async def _check_driver(message: Message) -> bool:
    user = await get_user(message.from_user.id)
    if not user:
        await message.answer("❌ Avval /start orqali ro'yxatdan o'ting.")
        return False
    if user["role"] != "driver":
        await message.answer("🚫 Bu funksiya faqat haydovchilar uchun.")
        return False
    return True


# ── PROFIL ─────────────────────────────────────────────────────────────────

@router.message(F.text == "👤 Profilim")
async def show_profile(message: Message):
    user = await get_user(message.from_user.id)
    if not user:
        await message.answer("❌ Avval /start orqali ro'yxatdan o'ting.")
        return
    await message.answer(format_user(user))
    if user.get("car_photo_file_id"):
        await message.answer_photo(
            user["car_photo_file_id"],
            caption="🖼 Mashina rasmi",
        )


# ── START TRIP CREATION ────────────────────────────────────────────────────

@router.message(F.text == "➕ Yangi safar e'lon qilish")
async def start_trip_creation(message: Message, state: FSMContext):
    if not await _check_driver(message):
        return
    await state.clear()
    await message.answer(
        "📍 <b>Yo'nalishni tanlang:</b>",
        reply_markup=directions_keyboard(),
    )
    await state.set_state(TripCreationStates.waiting_for_direction)


@router.message(TripCreationStates.waiting_for_direction, F.text.in_(DIRECTIONS))
async def process_direction(message: Message, state: FSMContext):
    await state.update_data(direction=message.text)
    await message.answer(
        "📅 <b>Sana tanlang yoki kiriting</b> (masalan: 25.05.2025):",
        reply_markup=date_keyboard(),
    )
    await state.set_state(TripCreationStates.waiting_for_date)


@router.message(TripCreationStates.waiting_for_direction, F.text == "🔙 Orqaga")
async def direction_back(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("🏠 Asosiy menyu:", reply_markup=main_menu_driver())


@router.message(TripCreationStates.waiting_for_date)
async def process_date(message: Message, state: FSMContext):
    if message.text == "🔙 Orqaga":
        await message.answer("📍 Yo'nalishni tanlang:", reply_markup=directions_keyboard())
        await state.set_state(TripCreationStates.waiting_for_direction)
        return

    raw = message.text.replace(" (Bugun)", "").replace(" (Ertaga)", "").strip()
    try:
        from datetime import datetime
        datetime.strptime(raw, "%d.%m.%Y")
    except ValueError:
        await message.answer("❌ Noto'g'ri format. Masalan: <b>25.05.2025</b>")
        return

    await state.update_data(trip_date=raw)
    await message.answer(
        "🕐 <b>Vaqtni kiriting</b> (masalan: <b>08:00</b> yoki <b>14:30</b>):",
        reply_markup=skip_keyboard(),
    )
    await state.set_state(TripCreationStates.waiting_for_time)


@router.message(TripCreationStates.waiting_for_time)
async def process_time(message: Message, state: FSMContext):
    if message.text == "🔙 Orqaga":
        await message.answer("📅 Sana tanlang:", reply_markup=date_keyboard())
        await state.set_state(TripCreationStates.waiting_for_date)
        return

    if not TIME_RE.match(message.text.strip()):
        await message.answer("❌ Noto'g'ri format. Masalan: <b>08:00</b>")
        return

    await state.update_data(trip_time=message.text.strip())
    await message.answer(
        "🚗 <b>Mashina turini tanlang:</b>",
        reply_markup=car_type_keyboard(),
    )
    await state.set_state(TripCreationStates.waiting_for_car_type)


@router.message(TripCreationStates.waiting_for_car_type, F.text.in_(CAR_TYPES))
async def process_car_type(message: Message, state: FSMContext):
    await state.update_data(car_type=message.text)
    await message.answer(
        "💺 <b>Bo'sh joylar sonini tanlang:</b>",
        reply_markup=seats_keyboard(),
    )
    await state.set_state(TripCreationStates.waiting_for_seats)


@router.message(TripCreationStates.waiting_for_car_type, F.text == "🔙 Orqaga")
async def car_type_back(message: Message, state: FSMContext):
    await message.answer("🕐 Vaqtni kiriting:", reply_markup=skip_keyboard())
    await state.set_state(TripCreationStates.waiting_for_time)


@router.message(TripCreationStates.waiting_for_seats, F.text.regexp(r"^\d+$"))
async def process_seats(message: Message, state: FSMContext):
    if message.text == "🔙 Orqaga":
        await message.answer("🚗 Mashina turini tanlang:", reply_markup=car_type_keyboard())
        await state.set_state(TripCreationStates.waiting_for_car_type)
        return

    seats = int(message.text)
    if not 1 <= seats <= 8:
        await message.answer("❌ 1 dan 8 gacha son kiriting.")
        return

    await state.update_data(seats=seats)
    await message.answer(
        "💵 <b>Narxni kiriting</b> (so'mda, masalan: <b>50000</b>):",
        reply_markup=skip_keyboard(),
    )
    await state.set_state(TripCreationStates.waiting_for_price)


@router.message(TripCreationStates.waiting_for_seats, F.text == "🔙 Orqaga")
async def seats_back(message: Message, state: FSMContext):
    await message.answer("🚗 Mashina turini tanlang:", reply_markup=car_type_keyboard())
    await state.set_state(TripCreationStates.waiting_for_car_type)


@router.message(TripCreationStates.waiting_for_price)
async def process_price(message: Message, state: FSMContext):
    if message.text == "🔙 Orqaga":
        await message.answer("💺 Bo'sh joylar sonini tanlang:", reply_markup=seats_keyboard())
        await state.set_state(TripCreationStates.waiting_for_seats)
        return

    if not PRICE_RE.match(message.text.strip()):
        await message.answer("❌ Narxni to'g'ri kiriting (masalan: <b>50000</b>).")
        return

    await state.update_data(price=int(message.text.strip()))
    await message.answer(
        "💬 <b>Qo'shimcha izoh yozing</b> (ixtiyoriy):",
        reply_markup=skip_keyboard(),
    )
    await state.set_state(TripCreationStates.waiting_for_comment)


@router.message(TripCreationStates.waiting_for_comment)
async def process_comment(message: Message, state: FSMContext):
    if message.text == "🔙 Orqaga":
        await message.answer("💵 Narxni kiriting:", reply_markup=skip_keyboard())
        await state.set_state(TripCreationStates.waiting_for_price)
        return

    comment = "" if message.text == "⏭ O'tkazib yuborish" else message.text
    await state.update_data(comment=comment)

    data = await state.get_data()
    preview = (
        f"📋 <b>E'lon ma'lumotlari:</b>\n\n"
        f"📍 Yo'nalish: <b>{data['direction']}</b>\n"
        f"📅 Sana: <b>{data['trip_date']}</b>  🕐 Vaqt: <b>{data['trip_time']}</b>\n"
        f"🚗 Mashina: <b>{data['car_type']}</b>\n"
        f"💺 Joylar: <b>{data['seats']}</b>\n"
        f"💵 Narx: <b>{data['price']:,} so'm</b>\n"
    )
    if comment:
        preview += f"💬 Izoh: {comment}\n"
    preview += "\n✅ Tasdiqlaysizmi?"

    await message.answer(preview, reply_markup=confirm_keyboard())
    await state.set_state(TripCreationStates.confirming)


@router.message(TripCreationStates.confirming, F.text == "✅ Tasdiqlash")
async def confirm_trip(message: Message, state: FSMContext):
    data = await state.get_data()
    trip_id = await create_trip(
        driver_id=message.from_user.id,
        direction=data["direction"],
        trip_date=data["trip_date"],
        trip_time=data["trip_time"],
        car_type=data["car_type"],
        seats=data["seats"],
        price=data["price"],
        comment=data.get("comment", ""),
    )
    await state.clear()
    await message.answer(
        f"🎉 <b>E'lon #{trip_id} muvaffaqiyatli joylashtirildi!</b>\n\n"
        "E'lon 24 soat davomida faol bo'ladi.",
        reply_markup=main_menu_driver(),
    )


@router.message(TripCreationStates.confirming, F.text == "❌ Bekor qilish")
async def cancel_trip(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("❌ E'lon bekor qilindi.", reply_markup=main_menu_driver())


# ── MY TRIPS ───────────────────────────────────────────────────────────────

@router.message(F.text == "📋 Mening e'lonlarim")
async def my_trips(message: Message):
    if not await _check_driver(message):
        return

    trips = await get_driver_trips(message.from_user.id)
    if not trips:
        await message.answer(
            "📭 Hozirda faol e'lonlaringiz yo'q.\n\n"
            "Yangi safar e'lon qilish uchun tugmani bosing.",
            reply_markup=main_menu_driver(),
        )
        return

    await message.answer(f"📋 <b>Faol e'lonlaringiz ({len(trips)} ta):</b>")
    for trip in trips:
        text = format_trip(trip, show_driver=False)
        await message.answer(text, reply_markup=driver_trip_inline(trip["id"]))


# ── DELETE TRIP ────────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("del_trip:"))
async def ask_delete(callback: CallbackQuery):
    trip_id = int(callback.data.split(":")[1])
    await callback.message.edit_reply_markup(reply_markup=confirm_delete_inline(trip_id))
    await callback.answer()


@router.callback_query(F.data.startswith("confirm_del:"))
async def do_delete(callback: CallbackQuery):
    trip_id = int(callback.data.split(":")[1])
    await deactivate_trip(trip_id)
    await callback.message.edit_text(f"🗑 E'lon #{trip_id} o'chirildi.")
    await callback.answer("✅ O'chirildi")


@router.callback_query(F.data == "cancel_del")
async def cancel_delete(callback: CallbackQuery):
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.answer("❌ Bekor qilindi")
