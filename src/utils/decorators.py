import functools
import logging

from telebot.apihelper import ApiTelegramException

from ..bot_instance import bot
from ..content import texts

logger = logging.getLogger(__name__)


def answer(call, text=None, show_alert=False):
    """
    Acknowledge a callback query.

    Without this Telegram keeps a loading spinner on the tapped button for
    several seconds. The call is best-effort: a query older than ~60s can no
    longer be answered and raises, which must not kill the handler.
    """
    try:
        bot.answer_callback_query(call.id, text=text, show_alert=show_alert)
    except ApiTelegramException as exc:
        logger.debug("answer_callback_query failed: %s", exc)


def callback(func):
    """
    Wrap a callback handler: always acknowledge, never let it die silently.
    """

    @functools.wraps(func)
    def wrapper(call, *args, **kwargs):
        answer(call)
        try:
            return func(call, *args, **kwargs)
        except Exception:
            logger.exception("Handler %s failed for data=%r", func.__name__, call.data)
            try:
                bot.send_message(call.message.chat.id, texts.GENERIC_ERROR)
            except ApiTelegramException:
                pass

    return wrapper


def command(func):
    """Wrap a message handler so an exception is reported instead of swallowed."""

    @functools.wraps(func)
    def wrapper(message, *args, **kwargs):
        try:
            return func(message, *args, **kwargs)
        except Exception:
            logger.exception("Handler %s failed", func.__name__)
            try:
                bot.send_message(message.chat.id, texts.GENERIC_ERROR)
            except ApiTelegramException:
                pass

    return wrapper
