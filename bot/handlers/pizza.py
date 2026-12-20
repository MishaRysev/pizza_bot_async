from typing import Any

from bot.handlers.base import Handler, HandlerStatus, has_callback_fields, run_concurrently
from bot.messenger import Messenger
from config import CATALOG


class PizzaHandler(Handler):
    def can_handle(self, update: dict[str, Any], state: str | None) -> bool:
        callback = update.get("callback_query")
        if not isinstance(callback, dict):
            return False
        if state != "pizza":
            return False
        if callback.get("data") not in CATALOG["pizza"]:
            return False
        return has_callback_fields(callback)

    def handle(
        self,
        update: dict[str, Any],
        state: str | None,
        messenger: Messenger,
        storage: Any,
    ) -> HandlerStatus:
        callback = update["callback_query"]
        user_id = callback["from"]["id"]
        chat_id = callback["message"]["chat"]["id"]
        message_id = callback["message"]["message_id"]
        code = callback["data"]

        storage.save_order(user_id, pizza=code, step="size")

        keyboard = {
            "inline_keyboard": [
                [{"text": label, "callback_data": c}]
                for c, label in CATALOG["size"].items()
            ]
        }
        run_concurrently(
            lambda: messenger.delete_message(chat_id, message_id),
            lambda: messenger.send_message(chat_id, "Выберите размер:", keyboard),
            lambda: messenger.answer_callback_query(callback["id"]),
        )
        return HandlerStatus.STOP
