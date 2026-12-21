import telebot
from telebot import apihelper

from .config import Config

# Uploading a 50 MB video over a slow link easily exceeds the library default,
# which would otherwise abort the request mid-upload.
apihelper.CONNECT_TIMEOUT = 30
apihelper.READ_TIMEOUT = 600

# Initialize bot instance
bot = telebot.TeleBot(Config.BOT_TOKEN, num_threads=4)

# All content in src/content/texts.py is written in HTML, so this is the
# parse mode for every send/edit unless a call overrides it.
bot.parse_mode = "HTML"
