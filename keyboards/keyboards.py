from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardRemove,
)
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder

# ── DIRECTIONS ─────────────────────────────────────────────────────────────
DIRECTIONS = [
    "Toshkent → Andijon",
    "Andijon → Toshkent",
]

# ── REMOVE KEYBOARD ────────────────────────────────────────────────────────
def remove_keyboard() -> ReplyKeyboardRemove:
    return ReplyKeyboardRemove()


# ── CONTACT ────────────────────────────────────────────────────────────────
def contact_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text="📱 Telefon raqamimni yuborish", request_contact=True))
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)


# ── ROLE SELECTION ─────────────────────────────────────────────────────────
def role_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.add(
        KeyboardButton(text="🚗 Haydovchi"),
        KeyboardButton(text="🧳 Yo'lovchi"),
    )
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)


def gender_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.add(
        KeyboardButton(text="👩 Ayol"),
        KeyboardButton(text="👨 Erkak"),
    )
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)


def passenger_location_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.row(
        KeyboardButton(text="📍 Lokatsiyamni yuborish", request_location=True),
    )
    builder.row(KeyboardButton(text="⏭ O'tkazib yuborish"))
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)


def registration_car_type_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    for ct in CAR_TYPES:
        builder.add(KeyboardButton(text=ct))
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)


# ── MAIN MENU ──────────────────────────────────────────────────────────────
def main_menu_driver() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.row(KeyboardButton(text="➕ Yangi safar e'lon qilish"))
    builder.row(
        KeyboardButton(text="📋 Mening e'lonlarim"),
        KeyboardButton(text="👤 Profilim"),
    )
    builder.row(KeyboardButton(text="🔄 Rolni o'zgartirish"))
    return builder.as_markup(resize_keyboard=True)


def main_menu_passenger() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.row(KeyboardButton(text="🔍 Safar qidirish"))
    builder.row(
        KeyboardButton(text="📌 Mening bronlarim"),
        KeyboardButton(text="👤 Profilim"),
    )
    builder.row(KeyboardButton(text="🔄 Rolni o'zgartirish"))
    return builder.as_markup(resize_keyboard=True)


# ── DIRECTIONS ─────────────────────────────────────────────────────────────
def directions_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    for d in DIRECTIONS:
        builder.add(KeyboardButton(text=d))
    builder.add(KeyboardButton(text="🔙 Orqaga"))
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True)


# ── DATE QUICK PICK ────────────────────────────────────────────────────────
def date_keyboard() -> ReplyKeyboardMarkup:
    from datetime import date, timedelta
    builder = ReplyKeyboardBuilder()
    today = date.today()
    for i in range(5):
        d = today + timedelta(days=i)
        label = d.strftime("%d.%m.%Y")
        if i == 0:
            label += " (Bugun)"
        elif i == 1:
            label += " (Ertaga)"
        builder.add(KeyboardButton(text=label))
    builder.add(KeyboardButton(text="🔙 Orqaga"))
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)


# ── CAR TYPES ──────────────────────────────────────────────────────────────
# 1 — Start, 2 — Comfort, 3 — Electro, 4 — Biznes (tugma matni = DB/safarda saqlanadi)
CAR_TYPES = [
    "1 Start · Nexia 2",
    "1 Start · Nexia 3",
    "2 Comfort · Cobalt",
    "2 Comfort · Gentra",
    "3 Electro",
    "4 Biznes",
]

def car_type_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    for ct in CAR_TYPES:
        builder.add(KeyboardButton(text=ct))
    builder.add(KeyboardButton(text="🔙 Orqaga"))
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)


# ── SEATS ──────────────────────────────────────────────────────────────────
def seats_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    for n in range(1, 9):
        builder.add(KeyboardButton(text=str(n)))
    builder.add(KeyboardButton(text="🔙 Orqaga"))
    builder.adjust(4)
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)


# ── CONFIRM / CANCEL ───────────────────────────────────────────────────────
def confirm_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.add(
        KeyboardButton(text="✅ Tasdiqlash"),
        KeyboardButton(text="❌ Bekor qilish"),
    )
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)


def skip_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.add(
        KeyboardButton(text="⏭ O'tkazib yuborish"),
        KeyboardButton(text="🔙 Orqaga"),
    )
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)


# ── TRIP INLINE ────────────────────────────────────────────────────────────
def trip_inline(trip_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="✅ Joy band qilish", callback_data=f"book:{trip_id}"
        )
    )
    return builder.as_markup()


def driver_trip_inline(trip_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="🗑 E'lonni o'chirish", callback_data=f"del_trip:{trip_id}"
        )
    )
    return builder.as_markup()


def confirm_delete_inline(trip_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ Ha, o'chirish", callback_data=f"confirm_del:{trip_id}"),
        InlineKeyboardButton(text="❌ Yo'q", callback_data="cancel_del"),
    )
    return builder.as_markup()
