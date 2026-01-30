import telebot
from .config import Config

# Initialize bot instance
bot = telebot.TeleBot(Config.BOT_TOKEN)

# Set common parse mode to HTML
bot.parse_mode = "HTML"
