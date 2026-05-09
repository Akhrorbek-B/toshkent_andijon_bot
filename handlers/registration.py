from aiogram import Router, F
from aiogram.filters import CommandStart, StateFilter
from aiogram.types import Message, Contact
from aiogram.fsm.context import FSMContext

from database.db import get_user, create_user, update_user_role, patch_user
from keyboards import (
    contact_keyboard,
    role_keyboard,
    gender_keyboard,
    passenger_location_keyboard,
    registration_car_type_keyboard,
    main_menu_driver,
    main_menu_passenger,
    remove_keyboard,
    CAR_TYPES,
)
from states import RegistrationStates

router = Router()

GENDER_LABELS = frozenset({"👩 Ayol", "👨 Erkak"})
ROLE_LABELS = frozenset({"🚗 Haydovchi", "🧳 Yo'lovchi"})


async def _finish_passenger_registration(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    tid = message.from_user.id
    gender = data["gender"]
    lat = data.get("location_lat")
    lon = data.get("location_lon")

    if data.get("profile_completion"):
        await patch_user(
            tid,
            gender=gender,
            location_lat=lat,
            location_lon=lon,
        )
    else:
        await create_user(
            telegram_id=tid,
            full_name=data["full_name"],
            phone=data["phone"],
            role="passenger",
            gender=gender,
            location_lat=lat,
            location_lon=lon,
        )

    await state.clear()
    await message.answer(
        "🎉 <b>Ro'yxatdan muvaffaqiyatli o'tdingiz!</b>\n\n"
        "Siz <b>yo'lovchi</b> sifatida ro'yxatdan o'tdingiz.\n"
        "Quyidagi menyudan foydalaning:",
        reply_markup=main_menu_passenger(),
    )


async def _finish_driver_registration(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    tid = message.from_user.id
    phone = data["driver_phone"]
    car_type = data["car_type"]
    car_plate = data["car_plate"]
    car_photo_file_id = data["car_photo_file_id"]

    if data.get("profile_completion"):
        await patch_user(
            tid,
            phone=phone,
            car_type=car_type,
            car_plate=car_plate,
            car_photo_file_id=car_photo_file_id,
        )
    else:
        await create_user(
            telegram_id=tid,
            full_name=data["full_name"],
            phone=phone,
            role="driver",
            car_type=car_type,
            car_plate=car_plate,
            car_photo_file_id=car_photo_file_id,
        )

    await state.clear()
    await message.answer(
        "🎉 <b>Ro'yxatdan muvaffaqiyatli o'tdingiz!</b>\n\n"
        "Siz <b>haydovchi</b> sifatida ro'yxatdan o'tdingiz.\n"
        "Quyidagi menyudan foydalaning:",
        reply_markup=main_menu_driver(),
    )


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    user = await get_user(message.from_user.id)

    if user:
        kb = main_menu_driver() if user["role"] == "driver" else main_menu_passenger()
        await message.answer(
            f"👋 Xush kelibsiz, <b>{user['full_name']}</b>!\n\n"
            "Quyidagi menyudan foydalaning:",
            reply_markup=kb,
        )
        return

    await message.answer(
        "🚌 <b>Toshkent–Andijon Hamroh</b>\n\n"
        "Botdan foydalanish uchun ro'yxatdan o'tishingiz kerak.\n\n"
        "📱 Telefon raqamingizni yuboring:",
        reply_markup=contact_keyboard(),
    )
    await state.set_state(RegistrationStates.waiting_for_contact)


@router.message(RegistrationStates.waiting_for_contact, F.contact)
async def process_contact(message: Message, state: FSMContext):
    contact: Contact = message.contact
    if contact.user_id != message.from_user.id:
        await message.answer("❌ Iltimos, o'z telefon raqamingizni yuboring.")
        return

    await state.update_data(
        full_name=message.from_user.full_name or message.from_user.first_name or "Foydalanuvchi",
        phone=contact.phone_number,
    )
    await message.answer(
        "✅ <b>Ajoyib!</b>\n\nRo'lingizni tanlang:",
        reply_markup=role_keyboard(),
    )
    await state.set_state(RegistrationStates.waiting_for_role)


@router.message(RegistrationStates.waiting_for_contact)
async def process_contact_wrong(message: Message):
    await message.answer(
        "📱 Iltimos, tugma orqali telefon raqamingizni yuboring:",
        reply_markup=contact_keyboard(),
    )


@router.message(RegistrationStates.waiting_for_role, F.text.in_(ROLE_LABELS))
async def process_role(message: Message, state: FSMContext):
    data = await state.get_data()
    if "full_name" not in data or "phone" not in data:
        await message.answer(
            "Ro'yxatdan o'tish ma'lumotlari saqlanmagan. Qaytadan boshlang: /start",
        )
        await state.clear()
        return

    role = "driver" if message.text == "🚗 Haydovchi" else "passenger"
    await state.update_data(role=role)

    if role == "passenger":
        await message.answer(
            "Tanlang: siz ayolmisiz yoki erkak?",
            reply_markup=gender_keyboard(),
        )
        await state.set_state(RegistrationStates.waiting_for_gender)
        return

    await message.answer(
        "📱 Haydovchi kabinetida ko'rsatiladigan telefon raqamingizni yuboring:\n\n"
        "«📱 Telefon raqamimni yuborish» tugmasi yoki raqamni matn shaklida yozing.",
        reply_markup=contact_keyboard(),
    )
    await state.set_state(RegistrationStates.waiting_for_driver_phone)


@router.message(RegistrationStates.waiting_for_role)
async def process_role_wrong(message: Message):
    await message.answer(
        "Iltimos, pastdagi tugmalardan rolni tanlang:",
        reply_markup=role_keyboard(),
    )


@router.message(RegistrationStates.waiting_for_gender, F.text.in_(GENDER_LABELS))
async def process_gender(message: Message, state: FSMContext):
    gender = "female" if message.text == "👩 Ayol" else "male"
    await state.update_data(gender=gender)
    await message.answer(
        "📍 <b>Ixtiyoriy:</b> joylashuvingizni yuborishingiz mumkin "
        "(«📍 Lokatsiyamni yuborish»).\n\n"
        "Agar kerak bo'lmasa — «⏭ O'tkazib yuborish» ni bosing.",
        reply_markup=passenger_location_keyboard(),
    )
    await state.set_state(RegistrationStates.waiting_for_passenger_location)


@router.message(RegistrationStates.waiting_for_gender)
async def process_gender_wrong(message: Message):
    await message.answer(
        "Iltimos, tugmalardan tanlang:",
        reply_markup=gender_keyboard(),
    )


@router.message(RegistrationStates.waiting_for_passenger_location, F.location)
async def process_passenger_location(message: Message, state: FSMContext):
    loc = message.location
    await state.update_data(location_lat=loc.latitude, location_lon=loc.longitude)
    await _finish_passenger_registration(message, state)


@router.message(
    RegistrationStates.waiting_for_passenger_location,
    F.text == "⏭ O'tkazib yuborish",
)
async def process_passenger_location_skip(message: Message, state: FSMContext):
    await _finish_passenger_registration(message, state)


@router.message(RegistrationStates.waiting_for_passenger_location)
async def process_passenger_location_wrong(message: Message):
    await message.answer(
        "📍 Lokatsiya yuboring yoki «⏭ O'tkazib yuborish» ni bosing.",
        reply_markup=passenger_location_keyboard(),
    )


@router.message(RegistrationStates.waiting_for_driver_phone, F.contact)
async def driver_phone_contact(message: Message, state: FSMContext):
    contact = message.contact
    if contact.user_id != message.from_user.id:
        await message.answer("❌ O'z telefon raqamingizni yuboring.")
        return

    await state.update_data(driver_phone=contact.phone_number)
    await message.answer(
        "Mashina turini tanlang:",
        reply_markup=registration_car_type_keyboard(),
    )
    await state.set_state(RegistrationStates.waiting_for_driver_car_type)


@router.message(RegistrationStates.waiting_for_driver_phone, F.text)
async def driver_phone_text(message: Message, state: FSMContext):
    raw = message.text.strip()
    digits = "".join(ch for ch in raw if ch.isdigit())
    if len(digits) < 9:
        await message.answer(
            "Telefon raqamini tekshiring (kamida 9 ta raqam). "
            "Yana urinib ko'ring yoki tugma orqali yuboring.",
            reply_markup=contact_keyboard(),
        )
        return

    await state.update_data(driver_phone=raw)
    await message.answer(
        "Mashina turini tanlang:",
        reply_markup=registration_car_type_keyboard(),
    )
    await state.set_state(RegistrationStates.waiting_for_driver_car_type)


@router.message(RegistrationStates.waiting_for_driver_phone)
async def driver_phone_wrong(message: Message):
    await message.answer(
        "Telefon raqamini yuboring (tugma yoki matn).",
        reply_markup=contact_keyboard(),
    )


@router.message(RegistrationStates.waiting_for_driver_car_type, F.text.in_(CAR_TYPES))
async def driver_car_type(message: Message, state: FSMContext):
    await state.update_data(car_type=message.text)
    await message.answer(
        "Avtomobil davlat raqamini yozing (masalan: <code>01 A 123 AA</code>):",
        reply_markup=remove_keyboard(),
    )
    await state.set_state(RegistrationStates.waiting_for_driver_plate)


@router.message(RegistrationStates.waiting_for_driver_car_type)
async def driver_car_type_wrong(message: Message):
    await message.answer(
        "Pastdagi tugmalardan mashina turini tanlang:",
        reply_markup=registration_car_type_keyboard(),
    )


@router.message(RegistrationStates.waiting_for_driver_plate, F.text)
async def driver_plate(message: Message, state: FSMContext):
    plate = message.text.strip()
    if len(plate) < 4 or len(plate) > 40:
        await message.answer("Raqam uzunligini tekshiring (4–40 belgi) va qaytadan yozing.")
        return

    await state.update_data(car_plate=plate)
    await message.answer("Mashina rasmini yuboring (bitta rasm, foto sifatida):")
    await state.set_state(RegistrationStates.waiting_for_driver_photo)


@router.message(RegistrationStates.waiting_for_driver_plate)
async def driver_plate_wrong(message: Message):
    await message.answer("Davlat raqamini matn shaklida yuboring.")


@router.message(RegistrationStates.waiting_for_driver_photo, F.photo)
async def driver_photo(message: Message, state: FSMContext):
    file_id = message.photo[-1].file_id
    await state.update_data(car_photo_file_id=file_id)
    await _finish_driver_registration(message, state)


@router.message(RegistrationStates.waiting_for_driver_photo)
async def driver_photo_wrong(message: Message):
    await message.answer("Iltimos, mashina rasmini <b>foto</b> sifatida yuboring.")


@router.message(F.text == "🔄 Rolni o'zgartirish")
async def change_role_start(message: Message, state: FSMContext):
    await state.set_state(RegistrationStates.waiting_for_role_change)
    await message.answer(
        "Yangi rolingizni tanlang:",
        reply_markup=role_keyboard(),
    )


@router.message(
    RegistrationStates.waiting_for_role_change,
    F.text.in_(ROLE_LABELS),
)
async def process_role_change(message: Message, state: FSMContext):
    user = await get_user(message.from_user.id)
    if not user:
        await state.clear()
        return

    role = "driver" if message.text == "🚗 Haydovchi" else "passenger"
    await update_user_role(message.from_user.id, role)

    if role == "driver" and not user.get("car_plate"):
        await state.update_data(
            profile_completion=True,
            full_name=user["full_name"],
            phone=user["phone"],
        )
        await message.answer(
            "Haydovchi ma'lumotlarini to'ldiring.\n\n"
            "📱 Telefon raqamingizni yuboring (tugma yoki matn):",
            reply_markup=contact_keyboard(),
        )
        await state.set_state(RegistrationStates.waiting_for_driver_phone)
        return

    if role == "passenger" and not user.get("gender"):
        await state.update_data(
            profile_completion=True,
            full_name=user["full_name"],
            phone=user["phone"],
        )
        await message.answer(
            "Yo'lovchi profili uchun jinsingizni tanlang:",
            reply_markup=gender_keyboard(),
        )
        await state.set_state(RegistrationStates.waiting_for_gender)
        return

    await state.clear()
    kb = main_menu_driver() if role == "driver" else main_menu_passenger()
    role_label = "Haydovchi" if role == "driver" else "Yo'lovchi"
    await message.answer(
        f"✅ Rolingiz <b>{role_label}</b> ga o'zgartirildi!",
        reply_markup=kb,
    )


@router.message(RegistrationStates.waiting_for_role_change)
async def process_role_change_wrong(message: Message):
    await message.answer(
        "Iltimos, pastdagi tugmalardan rolni tanlang:",
        reply_markup=role_keyboard(),
    )


@router.message(StateFilter(RegistrationStates))
async def registration_fallback(message: Message):
    await message.answer(
        "❓ Bu xabar ro'yxatdan o'tish bosqichiga mos kelmaydi.\n"
        "Ko'rsatmaga amal qiling yoki /start",
    )
