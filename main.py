import logging

from bot.dispatcher import Dispatcher
from bot.long_polling import run_long_polling
from bot.telegram_messenger import TelegramMessenger
from config import TELEGRAM_TOKEN
from storage import sqlite_storage

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


def main() -> None:
    if not TELEGRAM_TOKEN:
        raise RuntimeError("TELEGRAM_TOKEN environment variable is required")
    sqlite_storage.init_db()
    messenger = TelegramMessenger()
    dispatcher = Dispatcher(messenger, sqlite_storage)
    run_long_polling(dispatcher, messenger)


if __name__ == "__main__":
    main()
