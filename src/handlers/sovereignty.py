from ..bot_instance import bot
from ..content import texts
from ..utils.keyboards import create_keyboard

@bot.callback_query_handler(func=lambda call: call.data == "sovereignty")
def sovereignty_menu(call):
    keyboard = create_keyboard(texts.SOVEREIGNTY_MENU, row_width=2, include_back=True, back_callback="main_menu")
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=texts.SOVEREIGNTY_INTRO,
        reply_markup=keyboard,
        parse_mode="Markdown"
    )

@bot.callback_query_handler(func=lambda call: call.data == "browser")
def browser_flow(call):
    # This matches the user request example for "Navigazione Consapevole"
    # Step 1: Explanation
    text = texts.BROWSER_INTRO
    
    # We create a specific flow keyboard here. 
    # For simplicity in this first pass, we'll straight to suggestions or further sub-menus
    # In a full impl, we'd have a question state. Here I'll put direct choices.
    
    buttons = {
        "browser_desktop": "🖥️ Desktop",
        "browser_mobile": "📱 Mobile"
    }
    keyboard = create_keyboard(buttons, include_back=True, back_callback="sovereignty")
    
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=text,
        reply_markup=keyboard,
        parse_mode="Markdown"
    )

@bot.callback_query_handler(func=lambda call: call.data in ["browser_desktop", "browser_mobile"])
def browser_suggestion(call):
    if call.data == "browser_desktop":
        suggestion = (
            "🖥️ **Browser Desktop Consigliati**\n\n"
            "1. **Mullvad Browser**: Privacy out-of-the-box.\n"
            "2. **LibreWolf**: Un Firefox ripulito e blindato.\n"
            "3. **Brave**: Facile, ma disattiva le crypto-reward."
        )
    else:
        suggestion = (
            "📱 **Browser Mobile Consigliati**\n\n"
            "1. **Mullvad Browser** (iOS/Android)\n"
            "2. **Brave** (iOS/Android)\n"
            "3. **Tor Browser** (Per anonimato vero)"
        )
    
    # Link to deep dive
    from telebot.types import InlineKeyboardButton
    # Create empty keyboard first
    buttons = {}
    keyboard = create_keyboard(buttons, include_back=True, back_callback="browser") 
    
    # Add external link
    keyboard.add(InlineKeyboardButton("🔗 Approfondisci", url=texts.LINKS["browser"]))
    
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=suggestion,
        reply_markup=keyboard,
        parse_mode="Markdown"
    )

@bot.callback_query_handler(func=lambda call: call.data in ["email", "mobile", "search", "cloud"])
def sovereignty_subsections(call):
    # Map to links
    content_map = {
        "email": ("📧 **Email & Comunicazione**\n\nProteggi la tua corrispondenza.", "email"),
        "mobile": ("📱 **Smartphone & OS**\n\nIl tuo telefono sa tutto di te. Riprendine il controllo.", "mobile"),
        "search": ("🧭 **Motori di Ricerca**\n\nSmetti di regalare le tue ricerche a Big Tech.", "search"),
        "cloud": ("☁️ **Cloud & Backup**\n\nNon esiste il Cloud, è solo il computer di qualcun altro.", "cloud")
    }
    
    text, link_key = content_map.get(call.data)
    
    from telebot.types import InlineKeyboardButton
    buttons = {}
    keyboard = create_keyboard(buttons, include_back=True, back_callback="sovereignty")
    keyboard.add(InlineKeyboardButton("🔗 Approfondisci", url=texts.LINKS[link_key]))
    
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=text,
        reply_markup=keyboard,
        parse_mode="Markdown"
    )
