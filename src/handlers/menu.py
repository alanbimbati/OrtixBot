from ..bot_instance import bot
from ..content import texts
from ..utils.keyboards import create_keyboard

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    keyboard = create_keyboard(texts.MAIN_MENU_BUTTONS, row_width=2)
    bot.send_message(
        message.chat.id,
        texts.WELCOME_MESSAGE,
        reply_markup=keyboard
    )

@bot.callback_query_handler(func=lambda call: call.data == "main_menu")
def main_menu_callback(call):
    keyboard = create_keyboard(texts.MAIN_MENU_BUTTONS, row_width=2)
    # Edit the message to avoid clutter
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=texts.WELCOME_MESSAGE,
        reply_markup=keyboard,
        parse_mode="Markdown"
    )

# Placeholder handlers for other main menu items not yet implemented
@bot.callback_query_handler(func=lambda call: call.data in ["privacy", "tools", "guide", "garden"])
def placeholder_callback(call):
    if call.data == "garden":
        # Direct link to home or help
        keyboard = create_keyboard({}, include_back=True)
        from telebot.types import InlineKeyboardButton
        keyboard.add(InlineKeyboardButton("🔗 Visita Ortix.vercel.app", url=texts.VERCEL_BASE_URL))
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text="📖 **Il Digital Garden di Ortix**\n\nQui puoi navigare liberamente tra tutti i contenuti.",
            reply_markup=keyboard,
            parse_mode="Markdown"
        )
    else:
        bot.answer_callback_query(call.id, "🚧 Sezione in costruzione!")
