"""
YouTube downloader: send a video or playlist link, pick a format, get files.

Downloads run on a dedicated thread pool so a long job never blocks the
polling thread (and therefore never freezes the rest of the bot).
"""
import html
import logging
import os
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor

from telebot.apihelper import ApiTelegramException

from ..bot_instance import bot
from ..config import Config
from ..content import texts
from ..services import youtube as yt
from ..utils.decorators import answer, callback, command
from ..utils.keyboards import create_keyboard, render

logger = logging.getLogger(__name__)

_executor = ThreadPoolExecutor(
    max_workers=max(1, Config.MAX_CONCURRENT_JOBS), thread_name_prefix="ytdl"
)

# token -> pending request; tokens keep callback_data under Telegram's 64 bytes.
_pending = {}
_pending_lock = threading.Lock()
PENDING_TTL = 30 * 60

# chat_id -> cancel Event for the job currently running in that chat.
_active = {}
_active_lock = threading.Lock()

PROGRESS_INTERVAL = 4  # seconds between status edits (Telegram rate limits edits)
UPLOAD_TIMEOUT = 600  # seconds; a 50 MB upload on a slow link takes a while


# --------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------
def esc(text) -> str:
    return html.escape(str(text or ""), quote=False)


def human_size(num_bytes) -> str:
    size = float(num_bytes or 0)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.0f} {unit}" if unit in ("B", "KB") else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} GB"


def human_duration(seconds) -> str:
    seconds = int(seconds or 0)
    if seconds <= 0:
        return ""
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def _put_pending(data) -> str:
    token = uuid.uuid4().hex[:12]
    now = time.time()
    with _pending_lock:
        # Opportunistic sweep so abandoned requests cannot grow without bound.
        for key, value in list(_pending.items()):
            if now - value["created"] > PENDING_TTL:
                _pending.pop(key, None)
        data["created"] = now
        _pending[token] = data
    return token


def _get_pending(token):
    with _pending_lock:
        data = _pending.get(token)
        if data and time.time() - data["created"] > PENDING_TTL:
            _pending.pop(token, None)
            return None
        return data


def _drop_pending(token):
    with _pending_lock:
        _pending.pop(token, None)


def _claim_chat(chat_id):
    """Register a cancel event for this chat, or None if a job is already running."""
    with _active_lock:
        if chat_id in _active:
            return None
        event = threading.Event()
        _active[chat_id] = event
        return event


def _release_chat(chat_id):
    with _active_lock:
        _active.pop(chat_id, None)


def _cancel_chat(chat_id) -> bool:
    with _active_lock:
        event = _active.get(chat_id)
    if event:
        event.set()
        return True
    return False


def _main_menu_keyboard():
    return create_keyboard(texts.MAIN_MENU_BUTTONS, row_width=2)


# --------------------------------------------------------------------------
# entry points
# --------------------------------------------------------------------------
@bot.callback_query_handler(func=lambda call: call.data == "youtube")
@callback
def youtube_menu(call):
    keyboard = create_keyboard({}, include_back=True, back_callback="main_menu")
    render(call, texts.YOUTUBE_INTRO, reply_markup=keyboard)


@bot.message_handler(commands=["yt", "youtube", "scarica"])
@command
def yt_command(message):
    parts = (message.text or "").split(maxsplit=1)
    argument = parts[1] if len(parts) > 1 else ""
    url = yt.find_url(argument)
    if not url:
        bot.send_message(message.chat.id, texts.YOUTUBE_INTRO)
        return
    _begin(message, url)


@bot.message_handler(func=lambda m: m.content_type == "text" and yt.find_url(m.text))
@command
def yt_link(message):
    _begin(message, yt.find_url(message.text))


def _begin(message, url):
    """Resolve the link and ask the user what they want."""
    if not Config.is_user_allowed(message.from_user.id):
        bot.send_message(message.chat.id, texts.YOUTUBE_NOT_ALLOWED)
        return

    status = bot.send_message(message.chat.id, "🔍 Sto leggendo il link…")

    try:
        # A watch?v=...&list=... link is resolved as a single video first; if it
        # also carries a playlist we offer the choice explicitly below.
        info = yt.resolve(url, force_playlist=False)
    except yt.YoutubeError as exc:
        _edit(status, f"❌ {esc(exc)}")
        return

    ambiguous = yt.has_playlist(url) and yt.is_single_video_url(url)
    token = _put_pending({"url": url, "chat_id": message.chat.id, "force_playlist": False})

    if ambiguous:
        buttons = {
            f"ytscope:{token}:one": "📹 Solo questo video",
            f"ytscope:{token}:all": "🎼 Tutta la playlist",
        }
        keyboard = create_keyboard(buttons, row_width=1)
        _edit(
            status,
            f"🔗 <b>{esc(info.title)}</b>\n\n"
            "Il link fa parte di una playlist. Cosa vuoi scaricare?",
            keyboard,
        )
        return

    _ask_format(status, token, info)


@bot.callback_query_handler(func=lambda call: call.data.startswith("ytscope:"))
@callback
def choose_scope(call):
    _, token, scope = call.data.split(":", 2)
    pending = _get_pending(token)
    if not pending:
        render(call, texts.YOUTUBE_EXPIRED, reply_markup=_main_menu_keyboard())
        return

    force_playlist = scope == "all"
    pending["force_playlist"] = force_playlist

    _edit_call(call, "🔍 Sto leggendo la playlist…" if force_playlist else "🔍 Un attimo…")
    try:
        info = yt.resolve(pending["url"], force_playlist=force_playlist)
    except yt.YoutubeError as exc:
        _drop_pending(token)
        _edit_call(call, f"❌ {esc(exc)}")
        return

    _ask_format(call.message, token, info)


def _ask_format(status_message, token, info):
    """Show the format keyboard for a resolved link."""
    pending = _get_pending(token)
    if pending is not None:
        pending["title"] = info.title
        pending["count"] = len(info.items)

    buttons = {
        f"ytdl:{token}:{yt.AUDIO}": "🎵 Audio (MP3)",
        f"ytdl:{token}:{yt.VIDEO}": "🎬 Video (MP4)",
        f"ytcancel:{token}": "✖️ Annulla",
    }
    keyboard = create_keyboard(buttons, row_width=2)

    header = f"🎬 <b>{esc(info.title)}</b>\n"
    if info.is_playlist:
        header += f"📂 {len(info.items)} video in coda\n"
        if info.truncated:
            header += (
                f"⚠️ La playlist ne contiene {info.total}: "
                f"scarico i primi {Config.MAX_PLAYLIST_ITEMS}.\n"
            )
    elif info.items and info.items[0].duration:
        header += f"⏱️ {human_duration(info.items[0].duration)}\n"

    _edit(status_message, header + "\nScegli il formato:", keyboard)


@bot.callback_query_handler(func=lambda call: call.data.startswith("ytcancel:"))
@callback
def cancel_pending(call):
    _drop_pending(call.data.split(":", 1)[1])
    _edit_call(call, texts.YOUTUBE_CANCELLED)


@bot.callback_query_handler(func=lambda call: call.data == "ytstop")
@callback
def stop_running(call):
    if not _cancel_chat(call.message.chat.id):
        answer(call, "Nessun download in corso.")


@bot.callback_query_handler(func=lambda call: call.data.startswith("ytdl:"))
@callback
def start_download(call):
    _, token, kind = call.data.split(":", 2)
    pending = _get_pending(token)
    if not pending:
        render(call, texts.YOUTUBE_EXPIRED, reply_markup=_main_menu_keyboard())
        return
    _drop_pending(token)

    chat_id = call.message.chat.id
    cancel_event = _claim_chat(chat_id)
    if cancel_event is None:
        answer(call, texts.YOUTUBE_BUSY, show_alert=True)
        return

    stop_keyboard = create_keyboard({"ytstop": "🛑 Interrompi"})
    _edit_call(call, "⏳ In coda…", stop_keyboard)

    try:
        _executor.submit(
            _run_job,
            chat_id=chat_id,
            status_message=call.message,
            url=pending["url"],
            force_playlist=pending.get("force_playlist", False),
            kind=kind,
            cancel_event=cancel_event,
        )
    except RuntimeError:
        # Executor already shut down (bot stopping).
        _release_chat(chat_id)
        _edit_call(call, texts.YOUTUBE_QUEUE_FULL)


# --------------------------------------------------------------------------
# the actual job (runs off the polling thread)
# --------------------------------------------------------------------------
def _run_job(chat_id, status_message, url, force_playlist, kind, cancel_event):
    status = _Status(status_message)
    try:
        try:
            info = yt.resolve(url, force_playlist=force_playlist)
        except yt.YoutubeError as exc:
            status.edit(f"\u274c {esc(exc)}")
            return

        total = len(info.items)
        sent = 0
        failures = []

        for index, item in enumerate(info.items, start=1):
            if cancel_event.is_set():
                break
            label = f"[{index}/{total}] " if total > 1 else ""
            if _process_item(chat_id, status, item, kind, cancel_event, label, failures):
                sent += 1
            if cancel_event.is_set():
                break

        _finish(status, info, kind, sent, total, failures, cancel_event.is_set())

    except Exception:
        logger.exception("Download job crashed")
        status.edit(texts.GENERIC_ERROR)
    finally:
        _release_chat(chat_id)


def _process_item(chat_id, status, item, kind, cancel_event, label, failures):
    """
    Download and send one item. Returns True when it was delivered.

    The scratch directory is always removed, on every exit path.
    """
    workdir = yt.new_workdir()
    try:
        progress = _Progress(status, label, item.title)
        progress.update_text("\u2b07\ufe0f Avvio download\u2026")

        try:
            media = yt.download(
                item,
                kind,
                workdir,
                progress_cb=progress.on_status,
                cancelled=cancel_event.is_set,
            )
        except yt.DownloadCancelled:
            return False
        except yt.YoutubeError as exc:
            logger.warning("Download failed for %s: %s", item.url, exc)
            failures.append((item.title, str(exc)))
            return False

        if cancel_event.is_set():
            return False

        limit = Config.MAX_UPLOAD_MB * 1024 * 1024
        if media.size > limit:
            failures.append(
                (
                    item.title,
                    f"file troppo grande ({human_size(media.size)}, "
                    f"limite Telegram {Config.MAX_UPLOAD_MB} MB)",
                )
            )
            return False

        progress.update_text(f"\U0001f4e4 Invio\u2026 ({human_size(media.size)})")
        try:
            _send_media(chat_id, media, kind)
            return True
        except Exception as exc:  # noqa: BLE001
            # Any upload problem (API refusal, socket timeout on a slow link)
            # must cost only this item, never the rest of the playlist.
            logger.warning("Upload failed for %s: %s", item.title, exc)
            failures.append((item.title, "invio a Telegram non riuscito"))
            return False
    finally:
        yt.cleanup(workdir)


def _send_media(chat_id, media, kind):
    thumb = None
    try:
        thumb_path = media.thumbnail_path
        # Telegram only accepts JPEG thumbnails smaller than 200 kB.
        if (
            thumb_path
            and thumb_path.lower().endswith((".jpg", ".jpeg"))
            and os.path.isfile(thumb_path)
            and os.path.getsize(thumb_path) < 200 * 1024
        ):
            thumb = open(thumb_path, "rb")

        caption = f"<b>{esc(media.title)}</b>"
        if media.uploader:
            caption += f"\n<i>{esc(media.uploader)}</i>"

        with open(media.path, "rb") as handle:
            if kind == yt.AUDIO:
                bot.send_audio(
                    chat_id,
                    handle,
                    caption=caption,
                    title=media.title[:64],
                    performer=(media.uploader[:64] or None),
                    duration=media.duration or None,
                    thumbnail=thumb,
                    timeout=UPLOAD_TIMEOUT,
                )
            else:
                bot.send_video(
                    chat_id,
                    handle,
                    caption=caption,
                    duration=media.duration or None,
                    width=media.width or None,
                    height=media.height or None,
                    supports_streaming=True,
                    thumbnail=thumb,
                    timeout=UPLOAD_TIMEOUT,
                )
    finally:
        if thumb:
            thumb.close()


def _finish(status, info, kind, sent, total, failures, cancelled):
    label = "audio" if kind == yt.AUDIO else "video"
    if cancelled:
        head = f"\U0001f6d1 Interrotto. {sent}/{total} file inviati."
    elif sent == 0:
        head = "\u274c Non sono riuscito a scaricare nulla."
    elif total == 1:
        head = f"\u2705 Fatto! {label.capitalize()} inviato."
    else:
        head = f"\u2705 Fatto! {sent}/{total} {label} inviati."

    lines = [head]
    if failures:
        lines.append("\n<b>Non riusciti:</b>")
        for title, reason in failures[:10]:
            lines.append(f"\u2022 {esc(title)} \u2014 {esc(reason)}")
        if len(failures) > 10:
            lines.append(f"\u2022 \u2026e altri {len(failures) - 10}")

    status.edit("\n".join(lines), create_keyboard({}, include_home=True))


# --------------------------------------------------------------------------
# status message + progress reporting
# --------------------------------------------------------------------------
class _Status:
    """
    A status message the job keeps rewriting.

    If an edit fails for good (message deleted by the user, too old), a new
    message is sent and becomes the one we edit from then on - otherwise every
    later update would spam the chat with a fresh message.
    """

    def __init__(self, message):
        self.message = message

    def edit(self, text, reply_markup=None):
        updated = _edit(self.message, text, reply_markup)
        if updated is not None:
            self.message = updated
        return self.message


class _Progress:
    """Throttled progress updates on a single status message."""

    def __init__(self, status, label, title):
        self.status = status
        self.label = label
        self.title = title
        self.last_edit = 0.0
        self.last_text = ""

    def _header(self):
        return f"{self.label}<b>{esc(self.title)}</b>\n"

    def update_text(self, body, force=True):
        text = self._header() + body
        if text == self.last_text:
            return
        now = time.time()
        if not force and now - self.last_edit < PROGRESS_INTERVAL:
            return
        self.last_text = text
        self.last_edit = now
        self.status.edit(text, create_keyboard({"ytstop": "\U0001f6d1 Interrompi"}))

    def on_status(self, info):
        state = info.get("status")
        if state == "downloading":
            done = info.get("downloaded_bytes") or 0
            total = info.get("total_bytes") or info.get("total_bytes_estimate") or 0
            speed = info.get("speed")
            if total:
                pct = min(100, int(done * 100 // total))
                filled = pct // 10
                bar = "\u2588" * filled + "\u2591" * (10 - filled)
                body = f"\u2b07\ufe0f {bar} {pct}%\n{human_size(done)} / {human_size(total)}"
            else:
                body = f"\u2b07\ufe0f {human_size(done)} scaricati"
            if speed:
                body += f" \u00b7 {human_size(speed)}/s"
            self.update_text(body, force=False)
        elif state == "finished":
            self.update_text("\u2699\ufe0f Conversione in corso\u2026")


# --------------------------------------------------------------------------
# message editing helpers
# --------------------------------------------------------------------------
def _edit(message, text, reply_markup=None):
    """Edit a message, falling back to sending a new one. Returns the live message."""
    try:
        return bot.edit_message_text(
            chat_id=message.chat.id,
            message_id=message.message_id,
            text=text,
            reply_markup=reply_markup,
        )
    except ApiTelegramException as exc:
        if "message is not modified" in str(exc):
            return message
        logger.debug("Status edit failed (%s), sending a new message", exc)
        try:
            return bot.send_message(message.chat.id, text, reply_markup=reply_markup)
        except ApiTelegramException:
            logger.warning("Could not deliver status message to %s", message.chat.id)
            return message


def _edit_call(call, text, reply_markup=None):
    return _edit(call.message, text, reply_markup)


def shutdown():
    """Stop accepting new jobs and let running ones finish (called on exit)."""
    with _active_lock:
        for event in _active.values():
            event.set()
    _executor.shutdown(wait=False)
