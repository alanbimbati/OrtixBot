"""
This module contains all the text content for the bot.

Formatting note: the bot sends everything with parse_mode="HTML"
(see bot_instance.py), so markup here uses <b>/<i>/<code> and never
Markdown asterisks. Telegram's legacy Markdown does not support "**bold**"
at all, which is why the whole content set is HTML.
"""

VERCEL_BASE_URL = "https://ortix.vercel.app"

WELCOME_MESSAGE = (
    "🌱 <b>Benvenuto in Ortix</b>\n\n"
    "Ortix è una pianta digitale, il seme da cui tutto il giardino creativo può germogliare. "
    "Sono qui per accompagnarti nel percorso verso la tua <b>Sovranità Digitale e Monetaria</b>.\n\n"
    "Non ti imporrò nulla. Ti mostrerò strade, strumenti e radici.\n"
    "Sta a te decidere dove piantare il tuo seme.\n\n"
    "Da dove vuoi iniziare?"
)

# --- CONFIGURAZIONE IMMAGINI ---
# Map keys to filenames in the Immagini folder
IMAGES = {
    "welcome": "Ortix_Benvenuto.png",
    "philosophy": "Ortix_Struttura.jpg",  # The pillars diagram
    "apnea": "1756912669137.jpg",         # From Apnea Digitale note
    "tools": "Ortix.jpg",                 # Generic Ortix
    "bitcoin": "Ortix_BitcoinIniziare.png",
}

# NOTE: inline-keyboard button labels are plain text, never HTML-parsed, so a
# literal "&" is correct there. Message bodies below must use &amp; instead.

# --- MENU PRINCIPALE ---
MAIN_MENU_BUTTONS = {
    "philosophy": "🧠 Filosofia Ortix",
    "sovereignty": "🛡️ Sovranità Digitale",
    "bitcoin": "₿ Bitcoin & Denaro",
    "tools": "🛠️ Alternative Libere",
    "youtube": "🎬 Scarica da YouTube",
    "garden": "📖 Digital Garden",
}

# --- SEZIONE FILOSOFIA (Ex Sovranità Intro) ---
PHILOSOPHY_INTRO = (
    "🧠 <b>Ortix: La Sintesi della Sovranità</b>\n\n"
    "La filosofia di Ortix non è un elenco di app, ma un percorso verso la <b>Sovranità Individuale</b>.\n"
    "I tre pilastri sono interconnessi:\n\n"
    "1. <b>🧠 Mente (Interno)</b>: Igiene digitale, CBT, difendersi dall'ingegneria del pensiero.\n"
    "2. <b>🛠️ Azione (Digitale)</b>: Strumenti open source per agire senza permessi.\n"
    "3. <b>💰 Asset (Economico)</b>: Bitcoin come unica vera proprietà privata.\n\n"
    "Da dove vuoi approfondire?"
)

PHILOSOPHY_MENU = {
    "mind": "🧠 Mente & Igiene Digitale",
    "action": "🛠️ Azione (Vedi Sovranità)",
    "asset": "💰 Asset (Vedi Bitcoin)",
}

# --- IGIENE DIGITALE (APNEA) ---
MIND_INTRO = (
    "🧠 <b>Mente &amp; Igiene Digitale</b>\n\n"
    "<b>Apnea Digitale</b>: Viviamo trattenendo il fiato, sommersi dalle notifiche.\n"
    "Non sei il cliente, sei il prodotto. La tua attenzione viene venduta.\n\n"
    "<b>Strategie di difesa:</b>\n"
    "- 🌑 <b>Minimalismo</b>: Rimuovi il superfluo.\n"
    "- 📵 <b>Apnea</b>: Disconnettiti per riconnetterti.\n"
    "- 🥬 <b>Dieta</b>: Scegli cosa consumare (Feeder RSS), non farti imboccare dall'algoritmo."
)

# --- SEZIONE SOVRANITÀ (Technical) ---
SOVEREIGNTY_INTRO = (
    "🛡️ <b>Sovranità Digitale (Azione)</b>\n\n"
    "Qui passiamo dalla teoria alla pratica.\n"
    "Sostituisci i servizi che ti spiano con strumenti che ti servono.\n\n"
    "Esplora:"
)

# Referenced by handlers/sovereignty.py — every key must have a handler.
SOVEREIGNTY_MENU = {
    "browser": "🌐 Navigazione",
    "email": "📧 Email",
    "search": "🔍 Ricerca",
    "cloud": "☁️ Cloud & Backup",
    "mobile": "📱 Smartphone",
    "android": "🤖 GrapheneOS",
    "maps": "🗺️ Mappe",
}

# --- SEZIONE STRUMENTI (Alternative) ---
TOOLS_INTRO = (
    "🛠️ <b>Alternative Libere</b>\n\n"
    "Spostare la tua vita digitale su strumenti etici è potere.\n"
    "Ecco le alternative ai giganti del web:"
)

TOOLS_MENU = {
    "maps": "🗺️ Google Maps → CoMaps/OsmAnd",
    "cloud": "☁️ GDrive → Syncthing/Nextcloud",
    "browser": "🌐 Chrome → Brave/Mullvad",
    "search": "🔍 Google → Startpage/Brave",
    "android": "📱 Android → GrapheneOS",
}

# Generic deep-dive button label (used by several sections).
DEEP_DIVE_BUTTON = "🔗 Approfondisci"

# Navigazione Consapevole Flow
BROWSER_INTRO = (
    "🌐 <b>Navigazione Consapevole</b>\n\n"
    "Il browser è la tua finestra sul web, ma è anche il principale strumento di tracciamento. "
    "Scegliere il browser giusto è un atto politico.\n\n"
    "Dimmi, come navighi abitualmente?"
)

BROWSER_DESKTOP = (
    "🖥️ <b>Browser Desktop Consigliati</b>\n\n"
    "1. <b>Mullvad Browser</b>: Privacy out-of-the-box.\n"
    "2. <b>LibreWolf</b>: Un Firefox ripulito e blindato.\n"
    "3. <b>Brave</b>: Facile, ma disattiva le crypto-reward."
)

BROWSER_MOBILE = (
    "📱 <b>Browser Mobile Consigliati</b>\n\n"
    "1. <b>Mullvad Browser</b> (iOS/Android)\n"
    "2. <b>Brave</b> (iOS/Android)\n"
    "3. <b>Tor Browser</b> (Per anonimato vero)"
)

# Sottosezioni Sovranità: callback -> (testo, chiave link)
SOVEREIGNTY_SECTIONS = {
    "email": ("📧 <b>Email &amp; Comunicazione</b>\n\nProteggi la tua corrispondenza.", "email"),
    "mobile": ("📱 <b>Smartphone &amp; OS</b>\n\nIl tuo telefono sa tutto di te. Riprendine il controllo.", "mobile"),
    "search": ("🧭 <b>Motori di Ricerca</b>\n\nSmetti di regalare le tue ricerche a Big Tech.", "search"),
    "cloud": ("☁️ <b>Cloud &amp; Backup</b>\n\nNon esiste il Cloud, è solo il computer di qualcun altro.", "cloud"),
    "maps": ("🗺️ <b>Mappe</b>\n\nGoogle Maps ti guida dove conviene a loro. CoMaps e OsmAnd lavorano per te.", "maps"),
    "android": ("📱 <b>Android senza Google</b>\n\nGrapheneOS: un telefono che risponde solo a te.", "android"),
}

GARDEN_INTRO = (
    "📖 <b>Il Digital Garden di Ortix</b>\n\n"
    "Qui puoi navigare liberamente tra tutti i contenuti."
)

GARDEN_BUTTON = "🔗 Visita Ortix.vercel.app"

# --- SEZIONE BITCOIN ---
BITCOIN_INTRO = (
    "₿ <b>Bitcoin &amp; Denaro</b>\n\n"
    "Bitcoin non è solo moneta, è un sistema per riprendere il possesso del tuo valore. "
    "Senza intermediari, senza permessi.\n\n"
    "Cosa vuoi approfondire?"
)

BITCOIN_MENU = {
    "bitcoin_start": "🌱 Da dove iniziare",
    "wallet": "👛 Wallet",
    "exchange": "🏦 Exchange",
    "security": "🔑 Custodia & Sicurezza",
    "mistakes": "📉 Errori comuni",
}

# Da dove iniziare Flow
BITCOIN_START_INTRO = (
    "🌱 <b>Da dove iniziare con Bitcoin</b>\n\n"
    "Il primo passo non è comprare, è capire. "
    "Ogni bivio rappresenta una scelta di responsabilità e fiducia.\n\n"
    "Qual è il tuo approccio alla custodia dei fondi?"
)

BITCOIN_SECTIONS = {
    "wallet": (
        "👛 <b>Wallet</b>\n\n"
        "Il wallet non contiene i tuoi bitcoin, ma le chiavi per spenderli. "
        "Sceglilo con cura: non sono tutti uguali.",
        "wallet",
    ),
    "exchange": (
        "🏦 <b>Exchange</b>\n\n"
        "Gli exchange sono cambiavalute, non banche. "
        "Usali per comprare, ma non lasciarci mai i tuoi fondi.",
        "exchange",
    ),
    "security": (
        "🔑 <b>Custodia &amp; Sicurezza</b>\n\n"
        "La sicurezza non è un prodotto, è un processo. "
        "Impara a gestire seed, passphrase e backup.",
        "security",
    ),
    "mistakes": (
        "📉 <b>Errori Comuni</b>\n\n"
        "Tutti sbagliano all'inizio. "
        "Ecco cosa evitare per non perdere i tuoi satoshi.",
        "mistakes",
    ),
}

CUSTODY_SELF = (
    "🧡 <b>Ottima scelta! La vera sovranità.</b>\n\n"
    "Sei disposto ad imparare a gestire 12 o 24 parole segrete (Seed)?\n"
    "Se le perdi, perdi i fondi. Se te le rubano, ti rubano i fondi."
)

CUSTODY_CUSTODIAL = (
    "🏦 <b>Custodial: Comodo ma rischioso.</b>\n\n"
    "Stai affidando i tuoi soldi a qualcun altro. "
    "Se vuoi iniziare così, fallo con piccole cifre e usa servizi affidabili."
)

# --- SEZIONE YOUTUBE ---
YOUTUBE_INTRO = (
    "🎬 <b>Scarica da YouTube</b>\n\n"
    "Niente pubblicità, niente tracciamento, niente algoritmo: "
    "i contenuti che scegli, salvati sul tuo dispositivo.\n\n"
    "Mandami il link di un <b>video</b> o di una <b>playlist</b> YouTube "
    "e ti chiederò in che formato lo vuoi.\n\n"
    "Puoi anche usare il comando:\n"
    "<code>/yt &lt;link&gt;</code>"
)

YOUTUBE_ASK_FORMAT = "In che formato vuoi <b>{title}</b>?"
YOUTUBE_NOT_A_LINK = (
    "🤔 Non ho riconosciuto un link YouTube valido.\n\n"
    "Esempi validi:\n"
    "<code>https://www.youtube.com/watch?v=...</code>\n"
    "<code>https://youtu.be/...</code>\n"
    "<code>https://www.youtube.com/playlist?list=...</code>"
)
YOUTUBE_NOT_ALLOWED = "🔒 Il downloader è riservato agli utenti autorizzati."
YOUTUBE_BUSY = "⏳ Hai già un download in corso. Aspetta che finisca."
YOUTUBE_QUEUE_FULL = "🚦 Troppi download in corso in questo momento. Riprova tra poco."
YOUTUBE_EXPIRED = "⌛ Questa richiesta è scaduta. Rimandami il link."
YOUTUBE_CANCELLED = "🛑 Download annullato."

# --- LINKS ---
LINKS = {
    "sovereignty": f"{VERCEL_BASE_URL}/ortix/filosofia/sovranita-digitale/",
    "bitcoin": f"{VERCEL_BASE_URL}/bitcoin/bitcoin/",
    "browser": f"{VERCEL_BASE_URL}/ortix/navigazione/web/adblocker/",
    "philosophy": f"{VERCEL_BASE_URL}/ortix/filosofia/ortix-la-sintesi-della-sovranita/",
    "welcome": f"{VERCEL_BASE_URL}#benvenuto-in-ortix",
    "wallet": f"{VERCEL_BASE_URL}/bitcoin/wallet/wallet-index/",
    "exchange": f"{VERCEL_BASE_URL}/bitcoin/filosofia/evita-gli-exchange/",
    "security": f"{VERCEL_BASE_URL}/bitcoin/definizioni/blockchain/self-custody/",
    "mistakes": f"{VERCEL_BASE_URL}/bitcoin/come-non-acquistare-bitcoin/",
    "email": f"{VERCEL_BASE_URL}/ortix/filosofia/sovranita-digitale/",
    "mobile": f"{VERCEL_BASE_URL}/ortix/smartphone/vivere-senza-google-sul-proprio-telefono/",
    "search": f"{VERCEL_BASE_URL}/ortix/navigazione/web/adblocker/",
    "cloud": f"{VERCEL_BASE_URL}/ortix/storage/syncthing-lite/",
    "maps": f"{VERCEL_BASE_URL}/ortix/navigazione/co-maps/",
    "android": f"{VERCEL_BASE_URL}/ortix/smartphone/graphene-os/",
    "apnea": f"{VERCEL_BASE_URL}/ortix/filosofia/apnea-digitale/",
}

# --- GENERICI ---
BACK_BUTTON = "↩️ Torna indietro"
HOME_BUTTON = "🏠 Menu Principale"
READ_MORE = "🔗 Approfondisci nel Digital Garden"
GENERIC_ERROR = "⚠️ Qualcosa è andato storto. Riprova con /start."
