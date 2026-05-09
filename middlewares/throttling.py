import time
from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message

RATE_LIMIT = 0.5  # soniyada bir marta


class ThrottlingMiddleware(BaseMiddleware):
    def __init__(self, rate_limit: float = RATE_LIMIT):
        self.rate_limit = rate_limit
        self._timestamps: Dict[int, float] = {}

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        user = data.get("event_from_user")
        if user:
            uid = user.id
            now = time.monotonic()
            last = self._timestamps.get(uid, 0)
            if now - last < self.rate_limit:
                if isinstance(event, Message):
                    await event.answer("⏳ Iltimos, biroz kutib turing...")
                return None
            self._timestamps[uid] = now
        return await handler(event, data)
