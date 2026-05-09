# 🚌 Toshkent–Andijon Hamroh Bot

Haydovchilar va yo'lovchilarni bog'laydigan Telegram bot.

---

## 🛠 Texnologiyalar

- Python 3.10+
- [aiogram 3.x](https://docs.aiogram.dev/)
- SQLite + aiosqlite
- APScheduler (e'lonlarni avtomatik arxivlash)

---

## 📁 Loyiha strukturasi

```
tashkent_andijon_bot/
├── main.py                  # Kirish nuqtasi
├── config.py                # Sozlamalar
├── requirements.txt
├── .env.example
│
├── database/
│   ├── __init__.py
│   └── db.py                # Barcha DB amallar
│
├── handlers/
│   ├── __init__.py          # Router'larni ro'yxatdan o'tkazish
│   ├── registration.py      # Ro'yxatdan o'tish, rol tanlash
│   ├── driver.py            # Safar e'lon qilish, o'chirish
│   ├── passenger.py         # Safar qidirish, bron qilish
│   └── common.py            # Noma'lum xabarlar
│
├── keyboards/
│   ├── __init__.py
│   └── keyboards.py         # Reply va Inline klaviaturalar
│
├── states/
│   ├── __init__.py
│   └── states.py            # FSM holatlari
│
├── middlewares/
│   ├── __init__.py
│   └── throttling.py        # So'rovlar tezligini cheklash
│
└── utils/
    ├── __init__.py
    ├── formatters.py         # Xabar formatlash
    └── scheduler.py          # Avtomatik arxivlash
```

---

## 🚀 Ishga tushirish

### 1. Reponi klonlash

```bash
git clone <repo_url>
cd tashkent_andijon_bot
```

### 2. Virtual muhit yaratish

```bash
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows
```

### 3. Kutubxonalarni o'rnatish

```bash
pip install -r requirements.txt
```

### 4. `.env` faylini sozlash

```bash
cp .env.example .env
nano .env   # yoki boshqa matn muharriri bilan oching
```

`BOT_TOKEN` ni [BotFather](https://t.me/BotFather) dan olgan tokeningiz bilan almashtiring.

### 5. Botni ishga tushirish

```bash
python main.py
```

---

## ✨ Asosiy funksiyalar

| Funksiya | Tavsif |
|----------|--------|
| 📱 Ro'yxatdan o'tish | Telefon raqami va ismi bilan |
| 🚗 Haydovchi | Safar e'lon qilish, boshqarish |
| 🧳 Yo'lovchi | Safar qidirish va joy band qilish |
| ⏰ Auto-arxiv | 24 soatdan keyin e'lon eskiradi |
| 🔄 Rol almashtirish | Haydovchi ↔ Yo'lovchi |

---

## 📝 Litsenziya

MIT
