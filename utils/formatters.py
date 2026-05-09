def format_trip(trip: dict, show_driver: bool = True) -> str:
    direction_emoji = "🚀" if "Toshkent" in trip["direction"].split("→")[0] else "🏠"
    lines = [
        f"{direction_emoji} <b>{trip['direction']}</b>",
        f"📅 Sana: <b>{trip['trip_date']}</b>  🕐 Vaqt: <b>{trip['trip_time']}</b>",
        f"🚗 Mashina: <b>{trip['car_type']}</b>",
        f"💺 Bo'sh joylar: <b>{trip['seats_left']}/{trip['seats']}</b>",
        f"💵 Narx: <b>{trip['price']:,} so'm</b>",
    ]
    if trip.get("comment"):
        lines.append(f"💬 Izoh: {trip['comment']}")
    if show_driver and trip.get("driver_name"):
        lines.append(f"\n👤 Haydovchi: <b>{trip['driver_name']}</b>")
        lines.append(f"📞 Tel: <code>{trip['driver_phone']}</code>")
    return "\n".join(lines)


def format_user(user: dict) -> str:
    role_label = "🚗 Haydovchi" if user["role"] == "driver" else "🧳 Yo'lovchi"
    lines = [
        "👤 <b>Profil</b>\n",
        f"Ism: <b>{user['full_name']}</b>",
        f"Tel: <code>{user['phone']}</code>",
        f"Rol: {role_label}",
    ]
    if user.get("gender"):
        g = user["gender"]
        lines.append(f"Jins: {'👩 Ayol' if g == 'female' else '👨 Erkak'}")
    if user.get("location_lat") is not None and user.get("location_lon") is not None:
        lines.append("📍 Lokatsiya: saqlangan (xaritada ko'rsatish mumkin)")
    if user["role"] == "driver":
        if user.get("car_type"):
            lines.append(f"Mashina turi: <b>{user['car_type']}</b>")
        if user.get("car_plate"):
            lines.append(f"Davlat raqami: <code>{user['car_plate']}</code>")
        if user.get("car_photo_file_id"):
            lines.append("🖼 Mashina rasmi: yuklangan")
    lines.append(f"Ro'yxatdan o'tgan: {user['created_at'][:10]}")
    return "\n".join(lines)
