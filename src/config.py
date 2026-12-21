import os
import tempfile

from dotenv import load_dotenv

load_dotenv()


def _get_int(name: str, default: int) -> int:
    """Read an integer env var, falling back to `default` when unset/invalid."""
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    try:
        return int(raw.strip())
    except ValueError:
        return default


def _get_id_set(name: str) -> set:
    """Read a comma/space separated list of Telegram user ids."""
    raw = os.getenv(name, "")
    ids = set()
    for chunk in raw.replace(",", " ").split():
        try:
            ids.add(int(chunk))
        except ValueError:
            continue
    return ids


class Config:
    BOT_TOKEN = os.getenv("BOT_TOKEN")

    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN is not set in environment variables.")

    # --- Paths ---
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    CONTENT_DIR = os.path.join(BASE_DIR, "content")

    # Inside Docker the Obsidian vault is mounted at /app/obsidian, but the bot
    # must also be runnable from a plain checkout, so the path is overridable.
    OBSIDIAN_PATH = os.getenv("OBSIDIAN_PATH", "/app/obsidian")
    IMAGES_PATH = os.getenv("IMAGES_PATH") or os.path.join(OBSIDIAN_PATH, "Immagini")

    # --- YouTube downloader ---
    # Scratch space for downloads; everything is deleted once a job finishes.
    DOWNLOAD_DIR = os.getenv("DOWNLOAD_DIR") or os.path.join(
        tempfile.gettempdir(), "ortixbot-downloads"
    )
    # Telegram caps bot uploads at 50 MB (unless a local Bot API server is used).
    MAX_UPLOAD_MB = _get_int("MAX_UPLOAD_MB", 50)
    # Safety rails so a 500-video playlist cannot wedge the bot.
    MAX_PLAYLIST_ITEMS = _get_int("MAX_PLAYLIST_ITEMS", 25)
    # Simultaneous download jobs across all users.
    MAX_CONCURRENT_JOBS = _get_int("MAX_CONCURRENT_JOBS", 2)
    # Optional allow-list. Empty means "everyone can use the downloader".
    ALLOWED_USER_IDS = _get_id_set("ALLOWED_USER_IDS")
    # Optional cookies file for age restricted / members-only videos.
    YTDLP_COOKIES_FILE = os.getenv("YTDLP_COOKIES_FILE") or None

    @classmethod
    def is_user_allowed(cls, user_id) -> bool:
        if not cls.ALLOWED_USER_IDS:
            return True
        return user_id in cls.ALLOWED_USER_IDS
