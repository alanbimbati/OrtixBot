from telebot.types import InlineKeyboardButton

from ..bot_instance import bot
from ..content import texts
from ..utils.decorators import callback
from ..utils.keyboards import create_keyboard, deep_dive_keyboard, render


@bot.callback_query_handler(func=lambda call: call.data == "philosophy")
@callback
def philosophy_menu(call):
    keyboard = create_keyboard(
        texts.PHILOSOPHY_MENU, row_width=1, include_back=True, back_callback="main_menu"
    )
    render(call, texts.PHILOSOPHY_INTRO, reply_markup=keyboard, image_key="philosophy")


@bot.callback_query_handler(func=lambda call: call.data == "mind")
@callback
def mind_menu(call):
    keyboard = create_keyboard({}, include_back=True, back_callback="philosophy")
    keyboard.add(InlineKeyboardButton(texts.DEEP_DIVE_BUTTON, url=texts.LINKS["apnea"]))
    render(call, texts.MIND_INTRO, reply_markup=keyboard, image_key="apnea")


@bot.callback_query_handler(func=lambda call: call.data == "sovereignty")
@callback
def sovereignty_menu(call):
    keyboard = create_keyboard(
        texts.SOVEREIGNTY_MENU, row_width=2, include_back=True, back_callback="main_menu"
    )
    render(call, texts.SOVEREIGNTY_INTRO, reply_markup=keyboard)


@bot.callback_query_handler(func=lambda call: call.data == "action")
@callback
def action_redirect(call):
    # "Azione" in the philosophy menu is just an alias for the sovereignty section.
    sovereignty_menu(call)


@bot.callback_query_handler(func=lambda call: call.data == "asset")
@callback
def asset_redirect(call):
    # Imported lazily: bitcoin.py imports nothing from here, but keeping the
    # import local documents that this is a cross-section jump.
    from .bitcoin import bitcoin_menu

    bitcoin_menu(call)


@bot.callback_query_handler(func=lambda call: call.data == "tools")
@callback
def tools_menu(call):
    keyboard = create_keyboard(
        texts.TOOLS_MENU, row_width=1, include_back=True, back_callback="main_menu"
    )
    render(call, texts.TOOLS_INTRO, reply_markup=keyboard, image_key="tools")


@bot.callback_query_handler(func=lambda call: call.data == "browser")
@callback
def browser_flow(call):
    buttons = {
        "browser_desktop": "🖥️ Desktop",
        "browser_mobile": "📱 Mobile",
    }
    keyboard = create_keyboard(buttons, row_width=2, include_back=True, back_callback="sovereignty")
    render(call, texts.BROWSER_INTRO, reply_markup=keyboard)


@bot.callback_query_handler(func=lambda call: call.data in ("browser_desktop", "browser_mobile"))
@callback
def browser_suggestion(call):
    suggestion = (
        texts.BROWSER_DESKTOP if call.data == "browser_desktop" else texts.BROWSER_MOBILE
    )
    render(call, suggestion, reply_markup=deep_dive_keyboard("browser", back_callback="browser"))


@bot.callback_query_handler(func=lambda call: call.data in texts.SOVEREIGNTY_SECTIONS)
@callback
def sovereignty_subsections(call):
    text, link_key = texts.SOVEREIGNTY_SECTIONS[call.data]
    render(call, text, reply_markup=deep_dive_keyboard(link_key, back_callback="sovereignty"))
