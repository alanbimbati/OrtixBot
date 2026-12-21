from telebot.types import InlineKeyboardButton

from ..bot_instance import bot
from ..content import texts
from ..utils.decorators import callback
from ..utils.keyboards import create_keyboard, deep_dive_keyboard, render


@bot.callback_query_handler(func=lambda call: call.data == "bitcoin")
@callback
def bitcoin_menu(call):
    keyboard = create_keyboard(
        texts.BITCOIN_MENU, row_width=2, include_back=True, back_callback="main_menu"
    )
    render(call, texts.BITCOIN_INTRO, reply_markup=keyboard, image_key="bitcoin")


@bot.callback_query_handler(func=lambda call: call.data == "bitcoin_start")
@callback
def start_flow_intro(call):
    buttons = {
        "custody_self": "🔑 Voglio controllarli io (Self-custody)",
        "custody_custodial": "🏦 Preferisco delegare (Custodial)",
    }
    keyboard = create_keyboard(buttons, row_width=1, include_back=True, back_callback="bitcoin")
    render(call, texts.BITCOIN_START_INTRO, reply_markup=keyboard)


@bot.callback_query_handler(func=lambda call: call.data in texts.BITCOIN_SECTIONS)
@callback
def bitcoin_subsections(call):
    text, link_key = texts.BITCOIN_SECTIONS[call.data]
    render(call, text, reply_markup=deep_dive_keyboard(link_key, back_callback="bitcoin"))


@bot.callback_query_handler(func=lambda call: call.data == "custody_self")
@callback
def start_flow_self(call):
    keyboard = create_keyboard({}, include_back=True, back_callback="bitcoin_start")
    keyboard.add(
        InlineKeyboardButton("📚 Guida alla Self-Custody", url=texts.LINKS["security"])
    )
    render(call, texts.CUSTODY_SELF, reply_markup=keyboard)


@bot.callback_query_handler(func=lambda call: call.data == "custody_custodial")
@callback
def start_flow_custodial(call):
    keyboard = create_keyboard({}, include_back=True, back_callback="bitcoin_start")
    keyboard.add(InlineKeyboardButton("🔍 Capire i rischi", url=texts.LINKS["mistakes"]))
    render(call, texts.CUSTODY_CUSTODIAL, reply_markup=keyboard)
