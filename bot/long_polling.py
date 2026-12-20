import logging
import threading
import time
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field

from bot.dispatcher import Dispatcher
from bot.messenger import Messenger
from bot.utils import telegram_user_id

logger = logging.getLogger(__name__)


@dataclass
class _UserQueue:
    items: deque = field(default_factory=deque)
    running: bool = False


class BotPoller:
    def __init__(self, dispatcher: Dispatcher, messenger: Messenger) -> None:
        self.dispatcher = dispatcher
        self.messenger = messenger
        self._user_queues: dict[int, _UserQueue] = {}
        self._guard = threading.Lock()
        self._executor = ThreadPoolExecutor(max_workers=256)

    def _enqueue(self, update: dict) -> None:
        user_id = telegram_user_id(update)
        if user_id is None:
            self._executor.submit(self._process_one, update)
            return

        with self._guard:
            uq = self._user_queues.get(user_id)
            if uq is None:
                uq = _UserQueue()
                self._user_queues[user_id] = uq
            uq.items.append(update)
            if not uq.running:
                uq.running = True
                self._executor.submit(self._drain_user, user_id)

    def _drain_user(self, user_id: int) -> None:
        while True:
            with self._guard:
                uq = self._user_queues.get(user_id)
                if uq is None or not uq.items:
                    if uq is not None:
                        uq.running = False
                    return
                update = uq.items.popleft()
            self._process_one(update)

    def _process_one(self, update: dict) -> None:
        try:
            self.dispatcher.dispatch(update)
        except Exception:
            logger.exception(
                "Ошибка при обработке обновления %s",
                update.get("update_id"),
            )

    def start(self) -> None:
        offset = 0
        logger.info("Бот запущен и ожидает обновлений...")
        while True:
            try:
                updates = self.messenger.get_updates(
                    offset=offset,
                    timeout=30,
                    limit=100,
                    allowed_updates=["message", "callback_query"],
                )
            except Exception:
                logger.exception("Ошибка getUpdates")
                time.sleep(0.5)
                continue

            if updates:
                offset = updates[-1]["update_id"] + 1

            for update in updates:
                self._enqueue(update)


def run_long_polling(dispatcher: Dispatcher, messenger: Messenger) -> None:
    BotPoller(dispatcher, messenger).start()
