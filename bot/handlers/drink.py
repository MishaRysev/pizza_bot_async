from typing import Any

from bot.handlers.base import Handler, HandlerStatus, has_callback_fields, run_concurrently
from bot.messenger import Messenger
from config import CATALOG


class DrinkHandler(Handler):
    def can_handle(self, update: dict[str, Any], state: str | None) -> bool:
        callback = update.get("callback_query")
        if not isinstance(callback, dict):
            return False
        if state != "drink":
            return False
        if callback.get("data") not in CATALOG["drink"]:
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

        storage.save_order(user_id, drink=code, step="done")
        final_order = storage.get_order(user_id)

        pizza = CATALOG["pizza"].get(final_order["pizza"], final_order["pizza"])
        size = CATALOG["size"].get(final_order["size"], final_order["size"])
        drink = CATALOG["drink"].get(final_order["drink"], final_order["drink"])
        summary = f"{pizza}, {size}, {drink}"

        storage.clear_order(user_id)

        run_concurrently(
            lambda: messenger.delete_message(chat_id, message_id),
            lambda: messenger.send_message(chat_id, summary),
            lambda: messenger.answer_callback_query(callback["id"]),
        )
        return HandlerStatus.STOP
