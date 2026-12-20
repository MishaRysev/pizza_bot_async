import logging
import threading
from abc import ABC, abstractmethod
from concurrent.futures import ThreadPoolExecutor
from enum import Enum
from typing import Any, Callable

from bot.messenger import Messenger

logger = logging.getLogger(__name__)


class HandlerStatus(Enum):
    CONTINUE = "continue"
    STOP = "stop"


def _safe_call(fn: Callable[[], Any]) -> None:
    try:
        fn()
    except Exception:
        logger.exception("Ошибка вызова Telegram API")


def run_concurrently(*callables: Callable[[], Any]) -> None:
    if not callables:
        return
    barrier = threading.Barrier(len(callables))

    def worker(fn: Callable[[], Any]) -> None:
        try:
            barrier.wait(timeout=5)
        except threading.BrokenBarrierError:
            pass
        _safe_call(fn)

    with ThreadPoolExecutor(max_workers=len(callables)) as executor:
        futures = [executor.submit(worker, fn) for fn in callables]
        for fut in futures:
            fut.result()


def has_callback_fields(callback: dict[str, Any]) -> bool:
    if not callback.get("id"):
        return False

    user = callback.get("from")
    if not (isinstance(user, dict) and user.get("id") is not None):
        return False

    message = callback.get("message")
    if not isinstance(message, dict):
        return False

    chat = message.get("chat")
    if not (isinstance(chat, dict) and chat.get("id") is not None):
        return False

    if message.get("message_id") is None:
        return False

    return True


class Handler(ABC):
    @abstractmethod
    def can_handle(self, update: dict[str, Any], state: str | None) -> bool:
        pass

    @abstractmethod
    def handle(
        self,
        update: dict[str, Any],
        state: str | None,
        messenger: Messenger,
        storage: Any,
    ) -> HandlerStatus:
        pass
