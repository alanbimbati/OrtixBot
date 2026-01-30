import time
import logging
from .bot_instance import bot
from .handlers import menu, sovereignty, bitcoin

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    logger.info("OrtixBot starting...")
    
    # Handlers are automatically registered when imported if they use decorators on 'bot'
    # Currently handled:
    # - menu (Start command, Main Menu)
    # - sovereignty (Digital Sovereignty section)
    # - bitcoin (Bitcoin section)

    while True:
        try:
            logger.info("Polling started.")
            bot.infinity_polling()
        except Exception as e:
            logger.error(f"Bot crashed: {e}")
            time.sleep(5)
            logger.info("Restarting bot...")

if __name__ == "__main__":
    main()
