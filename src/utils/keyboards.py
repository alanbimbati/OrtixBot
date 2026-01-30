from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

def create_keyboard(buttons_dict: dict, row_width=1, include_back=False, include_home=False, back_callback="main_menu") -> InlineKeyboardMarkup:
    """
    Creates an inline keyboard from a dictionary of callback_data: text.
    """
    markup = InlineKeyboardMarkup()
    markup.row_width = row_width
    
    buttons = []
    for callback, text in buttons_dict.items():
        buttons.append(InlineKeyboardButton(text, callback_data=callback))
    
    markup.add(*buttons)
    
    navigation_buttons = []
    if include_back:
        navigation_buttons.append(InlineKeyboardButton("↩️ Torna indietro", callback_data=back_callback))
    if include_home:
        navigation_buttons.append(InlineKeyboardButton("🏠 Menu Principale", callback_data="main_menu"))
    
    if navigation_buttons:
        markup.add(*navigation_buttons)
        
    return markup

def create_link_keyboard(text: str, url: str, include_back=True, back_callback="main_menu") -> InlineKeyboardMarkup:
    """
    Creates a keyboard with a URL button and navigation buttons.
    """
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton(text, url=url))
    
    if include_back:
        markup.add(InlineKeyboardButton("↩️ Torna indietro", callback_data=back_callback))
        markup.add(InlineKeyboardButton("🏠 Menu Principale", callback_data="main_menu"))
        
    return markup
