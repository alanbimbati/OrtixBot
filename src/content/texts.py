"""
This module contains all the text content for the bot.
"""

VERCEL_BASE_URL = "https://ortix.vercel.app"

WELCOME_MESSAGE = (
    "🌱 **Benvenuto in Ortix**\n\n"
    "Ortix è una pianta digitale, il seme da cui tutto il giardino creativo può germogliare. "
    "Sono qui per accompagnarti nel percorso verso la tua **Sovranità Digitale e Monetaria**.\n\n"
    "Non ti imporrò nulla. Ti mostrerò strade, strumenti e radici.\n"
    "Sta a te decidere dove piantare il tuo seme.\n\n"
    "Da dove vuoi iniziare?"
)

MAIN_MENU_BUTTONS = {
    "sovereignty": "🔐 Sovranità Digitale",
    "bitcoin": "₿ Bitcoin & Denaro",
    "privacy": "🛡️ Privacy & Sicurezza",
    "tools": "🛠️ Strumenti Consigliati",
    "guide": "🗺️ Percorso Guidato",
    "garden": "📖 Digital Garden"
}

# --- SEZIONE SOVRANITÀ DIGITALE ---
SOVEREIGNTY_INTRO = (
    "🔐 **Sovranità Digitale**\n\n"
    "Essere sovrani digitali significa riprendere il controllo dei propri dati, "
    "delle proprie comunicazioni e della propria identità online.\n\n"
    "Esplora le radici della tua presenza digitale:"
)

SOVEREIGNTY_MENU = {
    "browser": "🌐 Navigazione Consapevole",
    "email": "📧 Email & Comunicazione",
    "mobile": "📱 Smartphone & OS",
    "search": "🧭 Motori di Ricerca",
    "cloud": "☁️ Cloud & Backup"
}

# Navigazione Consapevole Flow
BROWSER_INTRO = (
    "🌐 **Navigazione Consapevole**\n\n"
    "Il browser è la tua finestra sul web, ma è anche il principale strumento di tracciamento. "
    "Scegliere il browser giusto è un atto politico.\n\n"
    "Dimmi, come navighi abitualmente?"
)

# --- SEZIONE BITCOIN ---
BITCOIN_INTRO = (
    "₿ **Bitcoin & Denaro**\n\n"
    "Bitcoin non è solo moneta, è un sistema per riprendere il possesso del tuo valore. "
    "Senza intermediari, senza permessi.\n\n"
    "Cosa vuoi approfondire?"
)

BITCOIN_MENU = {
    "start": "🌱 Da dove iniziare",
    "wallet": "👛 Wallet",
    "exchange": "🏦 Exchange",
    "security": "🔑 Custodia & Sicurezza",
    "mistakes": "📉 Errori comuni"
}

# Da dove iniziare Flow
BITCOIN_START_INTRO = (
    "🌱 **Da dove iniziare con Bitcoin**\n\n"
    "Il primo passo non è comprare, è capire. "
    "Ogni bivio rappresenta una scelta di responsabilità e fiducia.\n\n"
    "Qual è il tuo approccio alla custodia dei fondi?"
)

# --- LINKS ---
# --- LINKS ---
LINKS = {
    "sovereignty": f"{VERCEL_BASE_URL}/ortix/filosofia/sovranita-digitale/",
    "bitcoin": f"{VERCEL_BASE_URL}/bitcoin/bitcoin/",
    "browser": f"{VERCEL_BASE_URL}/ortix/navigazione/",   
    "philosophy": f"{VERCEL_BASE_URL}/ortix/filosofia/ortix-la-sintesi-della-sovranita/",
    "welcome": f"{VERCEL_BASE_URL}#benvenuto-in-ortix",
    "wallet": f"{VERCEL_BASE_URL}/bitcoin/wallet/", 
    "exchange": f"{VERCEL_BASE_URL}/bitcoin/exchange/",
    "security": f"{VERCEL_BASE_URL}/bitcoin/guide-e-consigli/custodia-e-sicurezza/", 
    "mistakes": f"{VERCEL_BASE_URL}/bitcoin/guide-e-consigli/errori-comuni/",
    "email": f"{VERCEL_BASE_URL}/ortix/privacy/", # Fallback or specific if known
    "mobile": f"{VERCEL_BASE_URL}/ortix/smartphone/",
    "search": f"{VERCEL_BASE_URL}/ortix/navigazione/", # Often grouped
    "cloud": f"{VERCEL_BASE_URL}/ortix/privacy/" # Fallback
}

# --- GENERICI ---
BACK_BUTTON = "↩️ Torna indietro"
HOME_BUTTON = "🏠 Menu Principale"
READ_MORE = "🔗 Approfondisci nel Digital Garden"
