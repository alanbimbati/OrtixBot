from ..bot_instance import bot
from ..content import texts
from ..utils.keyboards import create_keyboard

@bot.callback_query_handler(func=lambda call: call.data == "bitcoin")
def bitcoin_menu(call):
    keyboard = create_keyboard(texts.BITCOIN_MENU, row_width=2, include_back=True, back_callback="main_menu")
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=texts.BITCOIN_INTRO,
        reply_markup=keyboard,
        parse_mode="Markdown"
    )

@bot.callback_query_handler(func=lambda call: call.data == "start")
def start_flow_intro(call):
    text = texts.BITCOIN_START_INTRO
    buttons = {
        "custody_self": "🔑 Voglio controllarli io (Self-custody)",
        "custody_custodial": "🏦 Preferisco delegare (Custodial)"
    }
    keyboard = create_keyboard(buttons, row_width=1, include_back=True, back_callback="bitcoin")
    
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=text,
        reply_markup=keyboard,
        parse_mode="Markdown"
    )


@bot.callback_query_handler(func=lambda call: call.data in ["wallet", "exchange", "security", "mistakes"])
def bitcoin_subsections(call):
    # Mapping callback to text and link key
    content_map = {
        "wallet": (
            "👛 **Wallet**\n\n"
            "Il wallet non contiene i tuoi bitcoin, ma le chiavi per spenderli. "
            "Sceglilo con cura: non sono tutti uguali.", 
            "wallet"
        ),
        "exchange": (
            "🏦 **Exchange**\n\n"
            "Gli exchange sono cambiavalute, non banche. "
            "Usali per comprare, ma non lasciarci mai i tuoi fondi.",
            "exchange"
        ),
        "security": (
            "🔑 **Custodia & Sicurezza**\n\n"
            "La sicurezza non è un prodotto, è un processo. "
            "Impara a gestire seed, passphrase e backup.",
            "security"
        ),
        "mistakes": (
            "📉 **Errori Comuni**\n\n"
            "Tutti sbagliano all'inizio. "
            "Ecco cosa evitare per non perdere i tuoi satoshi.",
            "mistakes"
        )
    }
    
    text, link_key = content_map.get(call.data)
    
    from telebot.types import InlineKeyboardButton
    buttons = {}
    keyboard = create_keyboard(buttons, include_back=True, back_callback="bitcoin")
    keyboard.add(InlineKeyboardButton("🔗 Approfondisci", url=texts.LINKS[link_key]))
    
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=text,
        reply_markup=keyboard,
        parse_mode="Markdown"
    )

@bot.callback_query_handler(func=lambda call: call.data == "custody_self")
def start_flow_self(call):
    text = (
        "🧡 **Ottima scelta! La vera sovranità.**\n\n"
        "Sei disposto ad imparare a gestire 12 o 24 parole segrete (Seed)?\n"
        "Se le perdi, perdi i fondi. Se te le rubano, ti rubano i fondi."
    )
    # Redirect to wallet section or show guide
    buttons = {}
    keyboard = create_keyboard(buttons, include_back=True, back_callback="start")
    from telebot.types import InlineKeyboardButton
    keyboard.add(InlineKeyboardButton("📚 Guida alla Self-Custody", url=texts.LINKS["security"]))
    
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=text,
        reply_markup=keyboard,
        parse_mode="Markdown"
    )

@bot.callback_query_handler(func=lambda call: call.data == "custody_custodial")
def start_flow_custodial(call):
    text = (
        "🏦 **Custodial: Comodo ma rischioso.**\n\n"
        "Stai affidando i tuoi soldi a qualcun altro. "
        "Se vuoi iniziare così, fallo con piccole cifre e usa servizi affidabili."
    )
    buttons = {}
    keyboard = create_keyboard(buttons, include_back=True, back_callback="start")
    from telebot.types import InlineKeyboardButton
    keyboard.add(InlineKeyboardButton("🔍 Capire i rischi", url=texts.LINKS["mistakes"]))
    
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=text,
        reply_markup=keyboard,
        parse_mode="Markdown"
    )

@bot.callback_query_handler(func=lambda call: call.data in ["seed_yes", "seed_no"])
def seed_choice(call):
    # Handling loose ends from previous plan
    start_flow_self(call)
