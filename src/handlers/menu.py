import logging

from telebot.types import InlineKeyboardButton

from ..bot_instance import bot
from ..content import texts
from ..utils.decorators import callback, command
from ..utils.keyboards import create_keyboard, render, send_image_message

logger = logging.getLogger(__name__)


def main_menu_keyboard():
    return create_keyboard(texts.MAIN_MENU_BUTTONS, row_width=2)


@bot.message_handler(commands=["start", "help"])
@command
def send_welcome(message):
    send_image_message(
        message.chat.id,
        texts.WELCOME_MESSAGE,
        image_key="welcome",
        reply_markup=main_menu_keyboard(),
    )


@bot.callback_query_handler(func=lambda call: call.data == "main_menu")
@callback
def main_menu_callback(call):
    render(call, texts.WELCOME_MESSAGE, reply_markup=main_menu_keyboard())


@bot.callback_query_handler(func=lambda call: call.data == "garden")
@callback
def garden_callback(call):
    keyboard = create_keyboard({}, include_back=True, back_callback="main_menu")
    keyboard.add(InlineKeyboardButton(texts.GARDEN_BUTTON, url=texts.VERCEL_BASE_URL))
    render(call, texts.GARDEN_INTRO, reply_markup=keyboard)
