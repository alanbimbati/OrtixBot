import logging
import signal
import time

from .bot_instance import bot
from .config import Config
from .handlers import youtube as youtube_handler
from . import handlers  # noqa: F401  (importing registers every handler)
from .services import youtube as yt_service

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)
# yt-dlp is chatty on stderr; our own progress reporting covers the user side.
logging.getLogger("yt_dlp").setLevel(logging.WARNING)

_stopping = False


def _handle_signal(signum, _frame):
    global _stopping
    _stopping = True
    logger.info("Received signal %s, shutting down...", signum)
    youtube_handler.shutdown()
    try:
        bot.stop_polling()
    except Exception:  # noqa: BLE001
        logger.debug("stop_polling failed", exc_info=True)


def _register_commands():
    """Publish the command list so Telegram shows a menu in the chat."""
    from telebot.types import BotCommand

    try:
        bot.set_my_commands(
            [
                BotCommand("start", "Apri il menu principale"),
                BotCommand("yt", "Scarica un video o una playlist YouTube"),
                BotCommand("help", "Come funziona Ortix"),
            ]
        )
    except Exception as exc:  # noqa: BLE001 - never block startup on this
        logger.warning("Could not register bot commands: %s", exc)


def main():
    logger.info("OrtixBot starting...")
    logger.info("Images path: %s", Config.IMAGES_PATH)
    logger.info("Download dir: %s", Config.DOWNLOAD_DIR)

    # Clear anything left behind by a previous run that was killed mid-job.
    yt_service.purge_downloads()

    signal.signal(signal.SIGTERM, _handle_signal)
    signal.signal(signal.SIGINT, _handle_signal)

    _register_commands()

    while not _stopping:
        try:
            logger.info("Polling started.")
            bot.infinity_polling(timeout=30, long_polling_timeout=30)
        except Exception as exc:  # noqa: BLE001
            logger.error("Bot crashed: %s", exc, exc_info=True)
        if _stopping:
            break
        time.sleep(5)
        logger.info("Restarting bot...")

    youtube_handler.shutdown()
    logger.info("OrtixBot stopped.")


if __name__ == "__main__":
    main()
