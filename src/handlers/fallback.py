"""
Catch-all handlers.

This module MUST be imported last (see handlers/__init__.py): pyTelegramBotAPI
dispatches a callback to the FIRST handler whose filter matches, so a
``func=lambda call: True`` handler registered earlier would swallow every
button in the bot.
"""
import logging

from ..bot_instance import bot
from ..content import texts
from ..utils.decorators import callback
from ..utils.keyboards import create_keyboard, render

logger = logging.getLogger(__name__)


@bot.callback_query_handler(func=lambda call: True)
@callback
def unknown_callback(call):
    """
    Stale buttons (e.g. from a keyboard sent before a restart/redeploy) used to
    do nothing at all, leaving a dead menu on screen. Send the user home.
    """
    logger.info("Unhandled callback data: %r", call.data)
    render(
        call,
        texts.WELCOME_MESSAGE,
        reply_markup=create_keyboard(texts.MAIN_MENU_BUTTONS, row_width=2),
    )
