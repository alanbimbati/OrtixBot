import logging
import os

from telebot.apihelper import ApiTelegramException
from telebot.types import InlineKeyboardButton, InlineKeyboardMarkup

from ..bot_instance import bot
from ..config import Config
from ..content import texts

logger = logging.getLogger(__name__)

# Telegram limits
CAPTION_LIMIT = 1024
MESSAGE_LIMIT = 4096


def create_keyboard(
    buttons_dict: dict,
    row_width=1,
    include_back=False,
    include_home=False,
    back_callback="main_menu",
) -> InlineKeyboardMarkup:
    """
    Creates an inline keyboard from a dictionary of {callback_data: text}.
    """
    markup = InlineKeyboardMarkup()
    markup.row_width = row_width

    buttons = [
        InlineKeyboardButton(text, callback_data=callback)
        for callback, text in (buttons_dict or {}).items()
    ]
    if buttons:
        markup.add(*buttons)

    navigation_buttons = []
    if include_back:
        navigation_buttons.append(
            InlineKeyboardButton(texts.BACK_BUTTON, callback_data=back_callback)
        )
    if include_home:
        navigation_buttons.append(
            InlineKeyboardButton(texts.HOME_BUTTON, callback_data="main_menu")
        )

    if navigation_buttons:
        markup.add(*navigation_buttons)

    return markup


def create_link_keyboard(
    text: str, url: str, include_back=True, back_callback="main_menu"
) -> InlineKeyboardMarkup:
    """
    Creates a keyboard with a URL button plus navigation buttons.
    """
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton(text, url=url))

    if include_back:
        markup.add(InlineKeyboardButton(texts.BACK_BUTTON, callback_data=back_callback))
        markup.add(InlineKeyboardButton(texts.HOME_BUTTON, callback_data="main_menu"))

    return markup


def _image_path(image_key):
    """Absolute path of a configured image, or None when unavailable."""
    if not image_key:
        return None
    image_name = texts.IMAGES.get(image_key)
    if not image_name:
        return None
    path = os.path.join(Config.IMAGES_PATH, image_name)
    return path if os.path.isfile(path) else None


def safe_delete(chat_id, message_id):
    """Delete a message, ignoring the usual 'too old / already gone' errors."""
    try:
        bot.delete_message(chat_id, message_id)
        return True
    except ApiTelegramException as exc:
        logger.debug("Could not delete message %s: %s", message_id, exc)
        return False


def send_image_message(chat_id, text, image_key=None, reply_markup=None):
    """
    Sends a message with an image when the image exists, otherwise plain text.
    Falls back to text if Telegram rejects the upload for any reason.
    """
    path = _image_path(image_key)
    if path:
        try:
            with open(path, "rb") as photo:
                if len(text) <= CAPTION_LIMIT:
                    return bot.send_photo(
                        chat_id, photo, caption=text, reply_markup=reply_markup
                    )
                # Caption too long: photo first, then the full text.
                bot.send_photo(chat_id, photo)
            return bot.send_message(chat_id, text, reply_markup=reply_markup)
        except (ApiTelegramException, OSError) as exc:
            logger.warning("Image '%s' could not be sent (%s), falling back to text", image_key, exc)

    return bot.send_message(chat_id, text, reply_markup=reply_markup)


def render(call, text, reply_markup=None, image_key=None):
    """
    Show `text` in place of the message the callback came from.

    Telegram refuses edit_message_text on a photo message ("there is no text in
    the message to edit"), and refuses a photo edit on a text message, so the
    previous navigation broke whenever a section with an image was followed by
    one without. This picks the right strategy for each combination:

      text  -> text   : edit in place (no flicker)
      photo -> any    : delete the old message and send a fresh one
      text  -> photo  : delete the old message and send the photo
    """
    message = call.message
    chat_id = message.chat.id
    had_photo = bool(getattr(message, "photo", None))
    wants_photo = _image_path(image_key) is not None

    if not had_photo and not wants_photo:
        try:
            return bot.edit_message_text(
                chat_id=chat_id,
                message_id=message.message_id,
                text=text,
                reply_markup=reply_markup,
            )
        except ApiTelegramException as exc:
            # "message is not modified" is harmless; anything else -> resend.
            if "message is not modified" in str(exc):
                return message
            logger.debug("Edit failed (%s), resending", exc)

    safe_delete(chat_id, message.message_id)
    return send_image_message(chat_id, text, image_key=image_key, reply_markup=reply_markup)


def deep_dive_keyboard(link_key, back_callback="main_menu", label=None):
    """Keyboard with an 'Approfondisci' external link plus navigation."""
    keyboard = create_keyboard({}, include_back=True, back_callback=back_callback)
    url = texts.LINKS.get(link_key)
    if url:
        keyboard.add(InlineKeyboardButton(label or texts.DEEP_DIVE_BUTTON, url=url))
    return keyboard
