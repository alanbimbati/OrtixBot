"""
YouTube download service built on yt-dlp.

Keeps every yt-dlp detail out of the Telegram handlers: the handler asks for
metadata, then for each item, and gets back plain dataclasses.
"""
import logging
import os
import re
import shutil
import tempfile
from dataclasses import dataclass, field

from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError

from ..config import Config

logger = logging.getLogger(__name__)

# Matches youtube.com / youtu.be / music.youtube.com links anywhere in a message.
URL_RE = re.compile(
    r"https?://(?:www\.|m\.|music\.)?(?:youtube\.com/\S+|youtu\.be/\S+)",
    re.IGNORECASE,
)

AUDIO = "audio"
VIDEO = "video"


class DownloadCancelled(Exception):
    """Raised from the progress hook when the user taps 'Annulla'."""


class YoutubeError(Exception):
    """A user-facing download failure."""


@dataclass
class Item:
    """One video to download."""
    video_id: str
    title: str
    url: str
    duration: float = 0.0


@dataclass
class Playlist:
    """What a link resolved to."""
    title: str
    items: list = field(default_factory=list)
    is_playlist: bool = False
    truncated: bool = False
    total: int = 0


@dataclass
class Media:
    """A downloaded file ready to be uploaded."""
    path: str
    title: str
    ext: str
    duration: int = 0
    uploader: str = ""
    width: int = 0
    height: int = 0
    thumbnail_path: str = ""

    @property
    def size(self) -> int:
        try:
            return os.path.getsize(self.path)
        except OSError:
            return 0


def find_url(text: str):
    """Return the first YouTube URL in `text`, or None."""
    if not text:
        return None
    match = URL_RE.search(text)
    if not match:
        return None
    # Strip trailing punctuation that often follows a pasted link.
    return match.group(0).rstrip(".,;)!\u201d\"'")


def has_playlist(url: str) -> bool:
    """True when the URL carries a playlist id."""
    return bool(re.search(r"[?&]list=", url or ""))


def is_single_video_url(url: str) -> bool:
    """True when the URL points at one specific video (even inside a playlist)."""
    return bool(re.search(r"[?&]v=", url or "")) or "youtu.be/" in (url or "")


def _base_opts():
    opts = {
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
        "ignoreerrors": False,
        "nocheckcertificate": False,
        "retries": 3,
        "socket_timeout": 30,
        # Avoid yt-dlp trying to read a config file from the host.
        "ignoreconfig": True,
    }
    if Config.YTDLP_COOKIES_FILE and os.path.isfile(Config.YTDLP_COOKIES_FILE):
        opts["cookiefile"] = Config.YTDLP_COOKIES_FILE
    return opts


def _watch_url(entry):
    """Build a canonical watch URL for a (possibly flat) playlist entry."""
    video_id = entry.get("id")
    if video_id:
        return f"https://www.youtube.com/watch?v={video_id}"
    return entry.get("url") or entry.get("webpage_url")


def resolve(url: str, force_playlist: bool = False) -> Playlist:
    """
    Inspect a URL without downloading anything.

    `force_playlist=False` on a `watch?v=...&list=...` URL resolves to just
    that one video, which is what a user pasting a link from a playlist
    almost always means.
    """
    noplaylist = not force_playlist
    opts = _base_opts()
    opts.update(
        {
            "skip_download": True,
            "extract_flat": "in_playlist",
            "noplaylist": noplaylist,
            # +1 so we can tell the user the list was longer than the cap.
            "playlistend": Config.MAX_PLAYLIST_ITEMS + 1,
        }
    )

    try:
        with YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)
    except DownloadError as exc:
        raise YoutubeError(_clean_error(exc)) from exc

    if not info:
        raise YoutubeError("Nessun contenuto trovato a questo link.")

    if info.get("_type") == "playlist":
        entries = [e for e in (info.get("entries") or []) if e]
        total = info.get("playlist_count") or len(entries)
        truncated = len(entries) > Config.MAX_PLAYLIST_ITEMS
        entries = entries[: Config.MAX_PLAYLIST_ITEMS]
        items = [
            Item(
                video_id=e.get("id") or "",
                title=e.get("title") or "Senza titolo",
                url=_watch_url(e),
                duration=e.get("duration") or 0,
            )
            for e in entries
            if _watch_url(e)
        ]
        if not items:
            raise YoutubeError("La playlist è vuota o non è accessibile.")
        return Playlist(
            title=info.get("title") or "Playlist",
            items=items,
            is_playlist=True,
            truncated=truncated,
            total=total,
        )

    item = Item(
        video_id=info.get("id") or "",
        title=info.get("title") or "Senza titolo",
        url=info.get("webpage_url") or url,
        duration=info.get("duration") or 0,
    )
    return Playlist(title=item.title, items=[item], is_playlist=False, total=1)


def _format_opts(kind: str, outtmpl: str):
    opts = _base_opts()
    opts.update({"outtmpl": outtmpl, "noplaylist": True, "writethumbnail": True})

    if kind == AUDIO:
        opts.update(
            {
                "format": "bestaudio/best",
                "postprocessors": [
                    {
                        "key": "FFmpegExtractAudio",
                        "preferredcodec": "mp3",
                        "preferredquality": "192",
                    },
                    {"key": "FFmpegMetadata", "add_metadata": True},
                    {"key": "EmbedThumbnail", "already_have_thumbnail": False},
                ],
            }
        )
    else:
        # Cap the resolution: Telegram refuses bot uploads above 50 MB, and
        # 720p mp4 is the sweet spot that still fits for most videos.
        opts.update(
            {
                "format": (
                    "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/"
                    "best[height<=720][ext=mp4]/"
                    "bestvideo[height<=720]+bestaudio/best[height<=720]/best"
                ),
                "merge_output_format": "mp4",
                "postprocessors": [{"key": "FFmpegMetadata", "add_metadata": True}],
            }
        )
    return opts


def _clean_error(exc) -> str:
    """Turn a noisy yt-dlp error into something worth showing a user."""
    message = str(exc)
    message = re.sub(r"\x1b\[[0-9;]*m", "", message)
    message = message.replace("ERROR: ", "").strip()
    lowered = message.lower()
    if "private" in lowered:
        return "Il video è privato."
    if "age" in lowered and "confirm" in lowered:
        return "Il video ha restrizioni di età."
    if "unavailable" in lowered or "removed" in lowered:
        return "Il video non è più disponibile."
    if "sign in" in lowered or "bot" in lowered and "confirm" in lowered:
        return "YouTube chiede un login per questo contenuto."
    if "copyright" in lowered:
        return "Il video è bloccato per copyright."
    return message[:200] or "Errore sconosciuto."


def download(item: Item, kind: str, workdir: str, progress_cb=None, cancelled=None) -> Media:
    """
    Download one item into `workdir` and return the resulting Media.

    `cancelled` is a zero-arg callable polled during the download; when it
    returns True the download aborts with DownloadCancelled.
    """
    os.makedirs(workdir, exist_ok=True)
    outtmpl = os.path.join(workdir, "%(title).80B [%(id)s].%(ext)s")
    opts = _format_opts(kind, outtmpl)

    def hook(status):
        if cancelled is not None and cancelled():
            raise DownloadCancelled()
        if progress_cb is not None:
            progress_cb(status)

    def pp_hook(status):
        # Post-processing (ffmpeg) can take a while on long audio; keep the
        # cancel button responsive there too.
        if cancelled is not None and cancelled():
            raise DownloadCancelled()

    opts["progress_hooks"] = [hook]
    opts["postprocessor_hooks"] = [pp_hook]

    try:
        with YoutubeDL(opts) as ydl:
            info = ydl.extract_info(item.url, download=True)
    except DownloadCancelled:
        raise
    except DownloadError as exc:
        raise YoutubeError(_clean_error(exc)) from exc
    except Exception as exc:  # noqa: BLE001 - yt-dlp raises a wide variety
        logger.exception("Unexpected yt-dlp failure for %s", item.url)
        raise YoutubeError(_clean_error(exc)) from exc

    if not info:
        raise YoutubeError("Download non riuscito.")

    path = _resulting_path(info, workdir, kind)
    if not path:
        raise YoutubeError("Il file scaricato non è stato trovato.")

    return Media(
        path=path,
        title=info.get("title") or item.title,
        ext=os.path.splitext(path)[1].lstrip(".").lower(),
        duration=int(info.get("duration") or item.duration or 0),
        uploader=info.get("uploader") or info.get("channel") or "",
        width=int(info.get("width") or 0),
        height=int(info.get("height") or 0),
        thumbnail_path=_find_thumbnail(workdir),
    )


_MEDIA_EXT = {
    AUDIO: (".mp3", ".m4a", ".opus", ".ogg", ".webm", ".aac", ".flac", ".wav"),
    VIDEO: (".mp4", ".mkv", ".webm", ".mov"),
}


def _resulting_path(info, workdir, kind):
    """
    Locate the final file.

    yt-dlp reports the post-processed path in requested_downloads[].filepath;
    the fallbacks cover older/edge cases where only the pre-processing name is
    available (e.g. the .webm before the mp3 extraction).
    """
    for entry in info.get("requested_downloads") or []:
        path = entry.get("filepath") or entry.get("_filename")
        if path and os.path.isfile(path):
            return path

    path = info.get("filepath") or info.get("_filename")
    if path and os.path.isfile(path):
        return path

    # Last resort: newest matching file in the job directory.
    wanted = _MEDIA_EXT[kind]
    candidates = [
        os.path.join(workdir, name)
        for name in os.listdir(workdir)
        if name.lower().endswith(wanted)
    ]
    if candidates:
        return max(candidates, key=os.path.getmtime)
    return None


_THUMB_EXT = (".jpg", ".jpeg", ".png", ".webp")


def _find_thumbnail(workdir):
    for name in os.listdir(workdir):
        if name.lower().endswith(_THUMB_EXT):
            return os.path.join(workdir, name)
    return ""


def new_workdir(prefix="job") -> str:
    """Create an isolated scratch directory for one download job."""
    os.makedirs(Config.DOWNLOAD_DIR, exist_ok=True)
    return tempfile.mkdtemp(prefix=f"{prefix}-", dir=Config.DOWNLOAD_DIR)


def cleanup(path):
    """Remove a job directory; downloads are never kept around."""
    if path and os.path.isdir(path):
        shutil.rmtree(path, ignore_errors=True)


def purge_downloads():
    """
    Empty the scratch root without removing it.

    DOWNLOAD_DIR is a bind/volume mount under Docker, so it must survive; only
    leftovers from a run that was killed mid-job are deleted.
    """
    root = Config.DOWNLOAD_DIR
    if not os.path.isdir(root):
        return
    for name in os.listdir(root):
        target = os.path.join(root, name)
        try:
            if os.path.isdir(target):
                shutil.rmtree(target, ignore_errors=True)
            else:
                os.remove(target)
        except OSError as exc:
            logger.warning("Could not remove leftover %s: %s", target, exc)
