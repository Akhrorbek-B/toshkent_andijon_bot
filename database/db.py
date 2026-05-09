import aiosqlite
from datetime import datetime, timedelta
from config import DATABASE_PATH, TRIP_EXPIRY_HOURS

DB = DATABASE_PATH


async def _migrate_users_table(conn):
    async with conn.execute("PRAGMA table_info(users)") as cur:
        cols = {row[1] for row in await cur.fetchall()}
    for name, typ in (
        ("gender", "TEXT"),
        ("location_lat", "REAL"),
        ("location_lon", "REAL"),
        ("car_type", "TEXT"),
        ("car_plate", "TEXT"),
        ("car_photo_file_id", "TEXT"),
    ):
        if name not in cols:
            await conn.execute(f"ALTER TABLE users ADD COLUMN {name} {typ}")


async def init_db():
    async with aiosqlite.connect(DB) as conn:
        await conn.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id          INTEGER PRIMARY KEY,
                telegram_id INTEGER UNIQUE NOT NULL,
                full_name   TEXT    NOT NULL,
                phone       TEXT    NOT NULL,
                role        TEXT    NOT NULL DEFAULT 'passenger',
                created_at  TEXT    NOT NULL DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS trips (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                driver_id     INTEGER NOT NULL,
                direction     TEXT    NOT NULL,
                trip_date     TEXT    NOT NULL,
                trip_time     TEXT    NOT NULL,
                car_type      TEXT    NOT NULL,
                seats         INTEGER NOT NULL,
                seats_left    INTEGER NOT NULL,
                price         INTEGER NOT NULL,
                comment       TEXT,
                is_active     INTEGER NOT NULL DEFAULT 1,
                created_at    TEXT    NOT NULL DEFAULT (datetime('now')),
                expires_at    TEXT    NOT NULL,
                FOREIGN KEY (driver_id) REFERENCES users(telegram_id)
            );

            CREATE TABLE IF NOT EXISTS bookings (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                trip_id      INTEGER NOT NULL,
                passenger_id INTEGER NOT NULL,
                seats_booked INTEGER NOT NULL DEFAULT 1,
                booked_at    TEXT    NOT NULL DEFAULT (datetime('now')),
                FOREIGN KEY (trip_id)      REFERENCES trips(id),
                FOREIGN KEY (passenger_id) REFERENCES users(telegram_id)
            );
        """)
        await _migrate_users_table(conn)
        await conn.commit()


# ── USERS ──────────────────────────────────────────────────────────────────

async def get_user(telegram_id: int) -> dict | None:
    async with aiosqlite.connect(DB) as conn:
        conn.row_factory = aiosqlite.Row
        async with conn.execute(
            "SELECT * FROM users WHERE telegram_id = ?", (telegram_id,)
        ) as cur:
            row = await cur.fetchone()
            return dict(row) if row else None


async def create_user(
    telegram_id: int,
    full_name: str,
    phone: str,
    role: str = "passenger",
    *,
    gender: str | None = None,
    location_lat: float | None = None,
    location_lon: float | None = None,
    car_type: str | None = None,
    car_plate: str | None = None,
    car_photo_file_id: str | None = None,
):
    async with aiosqlite.connect(DB) as conn:
        await conn.execute(
            """
            INSERT INTO users (
                telegram_id, full_name, phone, role,
                gender, location_lat, location_lon,
                car_type, car_plate, car_photo_file_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(telegram_id) DO UPDATE SET
                full_name = excluded.full_name,
                phone = excluded.phone,
                role = excluded.role,
                gender = excluded.gender,
                location_lat = excluded.location_lat,
                location_lon = excluded.location_lon,
                car_type = excluded.car_type,
                car_plate = excluded.car_plate,
                car_photo_file_id = excluded.car_photo_file_id
            """,
            (
                telegram_id,
                full_name,
                phone,
                role,
                gender,
                location_lat,
                location_lon,
                car_type,
                car_plate,
                car_photo_file_id,
            ),
        )
        await conn.commit()


async def patch_user(telegram_id: int, **kwargs):
    allowed = {
        "full_name",
        "phone",
        "role",
        "gender",
        "location_lat",
        "location_lon",
        "car_type",
        "car_plate",
        "car_photo_file_id",
    }
    updates = {k: v for k, v in kwargs.items() if k in allowed and v is not None}
    if not updates:
        return
    sets = ", ".join(f"{k} = ?" for k in updates)
    vals = list(updates.values()) + [telegram_id]
    async with aiosqlite.connect(DB) as conn:
        await conn.execute(f"UPDATE users SET {sets} WHERE telegram_id = ?", vals)
        await conn.commit()


async def update_user_role(telegram_id: int, role: str):
    async with aiosqlite.connect(DB) as conn:
        await conn.execute(
            "UPDATE users SET role = ? WHERE telegram_id = ?", (role, telegram_id)
        )
        await conn.commit()


# ── TRIPS ──────────────────────────────────────────────────────────────────

async def create_trip(
    driver_id: int,
    direction: str,
    trip_date: str,
    trip_time: str,
    car_type: str,
    seats: int,
    price: int,
    comment: str = "",
) -> int:
    expires_at = (datetime.now() + timedelta(hours=TRIP_EXPIRY_HOURS)).strftime(
        "%Y-%m-%d %H:%M:%S"
    )
    async with aiosqlite.connect(DB) as conn:
        cur = await conn.execute(
            """INSERT INTO trips
               (driver_id, direction, trip_date, trip_time, car_type, seats, seats_left, price, comment, expires_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (driver_id, direction, trip_date, trip_time, car_type, seats, seats, price, comment, expires_at),
        )
        await conn.commit()
        return cur.lastrowid


async def get_active_trips(direction: str) -> list[dict]:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    async with aiosqlite.connect(DB) as conn:
        conn.row_factory = aiosqlite.Row
        async with conn.execute(
            """SELECT t.*, u.full_name AS driver_name, u.phone AS driver_phone
               FROM trips t
               JOIN users u ON t.driver_id = u.telegram_id
               WHERE t.direction = ?
                 AND t.is_active = 1
                 AND t.seats_left > 0
                 AND t.expires_at > ?
               ORDER BY t.trip_date, t.trip_time""",
            (direction, now),
        ) as cur:
            rows = await cur.fetchall()
            return [dict(r) for r in rows]


async def get_driver_trips(driver_id: int) -> list[dict]:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    async with aiosqlite.connect(DB) as conn:
        conn.row_factory = aiosqlite.Row
        async with conn.execute(
            """SELECT * FROM trips
               WHERE driver_id = ?
                 AND is_active = 1
                 AND expires_at > ?
               ORDER BY created_at DESC""",
            (driver_id, now),
        ) as cur:
            rows = await cur.fetchall()
            return [dict(r) for r in rows]


async def get_trip_by_id(trip_id: int) -> dict | None:
    async with aiosqlite.connect(DB) as conn:
        conn.row_factory = aiosqlite.Row
        async with conn.execute("SELECT * FROM trips WHERE id = ?", (trip_id,)) as cur:
            row = await cur.fetchone()
            return dict(row) if row else None


async def deactivate_trip(trip_id: int):
    async with aiosqlite.connect(DB) as conn:
        await conn.execute("UPDATE trips SET is_active = 0 WHERE id = ?", (trip_id,))
        await conn.commit()


async def expire_old_trips():
    """Scheduler tomonidan chaqiriladi — muddati o'tgan e'lonlarni o'chiradi."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    async with aiosqlite.connect(DB) as conn:
        await conn.execute(
            "UPDATE trips SET is_active = 0 WHERE expires_at <= ? AND is_active = 1",
            (now,),
        )
        await conn.commit()


# ── BOOKINGS ───────────────────────────────────────────────────────────────

async def book_trip(trip_id: int, passenger_id: int) -> bool:
    """Joy band qilish. Muvaffaqiyatli bo'lsa True qaytaradi."""
    async with aiosqlite.connect(DB) as conn:
        async with conn.execute(
            "SELECT seats_left FROM trips WHERE id = ? AND is_active = 1", (trip_id,)
        ) as cur:
            row = await cur.fetchone()
            if not row or row[0] < 1:
                return False

        await conn.execute(
            "UPDATE trips SET seats_left = seats_left - 1 WHERE id = ?", (trip_id,)
        )
        await conn.execute(
            "INSERT INTO bookings (trip_id, passenger_id) VALUES (?, ?)",
            (trip_id, passenger_id),
        )
        await conn.commit()
        return True


async def get_passenger_bookings(passenger_id: int) -> list[dict]:
    async with aiosqlite.connect(DB) as conn:
        conn.row_factory = aiosqlite.Row
        async with conn.execute(
            """SELECT b.id AS booking_id, b.booked_at,
                      t.direction, t.trip_date, t.trip_time,
                      t.car_type, t.price, t.is_active,
                      u.full_name AS driver_name, u.phone AS driver_phone
               FROM bookings b
               JOIN trips t ON b.trip_id = t.id
               JOIN users u ON t.driver_id = u.telegram_id
               WHERE b.passenger_id = ?
               ORDER BY b.booked_at DESC""",
            (passenger_id,),
        ) as cur:
            rows = await cur.fetchall()
            return [dict(r) for r in rows]
