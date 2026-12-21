# OrtixBot

Bot Telegram del progetto **Ortix**: accompagna l'utente nel percorso verso la
sovranità digitale e monetaria, e include un downloader per video e playlist
YouTube.

## Avvio

```bash
cp .env.example .env     # inserisci il BOT_TOKEN di @BotFather
docker compose up -d --build
```

Senza Docker:

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
BOT_TOKEN=... .venv/bin/python -m src.main
```

> `ffmpeg` è obbligatorio per la conversione MP3 e per unire video/audio sopra
> i 360p. L'immagine Docker lo include già; in locale va installato a parte
> (`sudo apt install ffmpeg`).

## Comandi

| Comando | Cosa fa |
|---|---|
| `/start`, `/help` | Menu principale |
| `/yt <link>` | Scarica un video o una playlist YouTube |

Il bot riconosce anche un link YouTube incollato da solo in chat, senza comando.

## Downloader YouTube

1. Mandi un link (video, playlist, o video dentro una playlist).
2. Se il link è dentro una playlist, il bot chiede se vuoi **solo quel video**
   o **tutta la playlist**.
3. Scegli il formato: **🎵 MP3** (192 kbps, con copertina e metadati) oppure
   **🎬 MP4** (fino a 720p).
4. Il bot mostra una barra di avanzamento e invia i file uno a uno. Il
   pulsante **🛑 Interrompi** ferma il lavoro in corso.

Note:

- I download girano su un thread pool dedicato: il resto del bot resta
  reattivo anche durante una playlist lunga.
- Un solo download alla volta per chat.
- I file temporanei vengono cancellati sempre, anche in caso di errore o
  interruzione.
- **Limite Telegram: 50 MB per file.** I file più grandi vengono scartati e
  segnalati nel riepilogo finale. Per superarlo serve un Bot API server locale
  e `MAX_UPLOAD_MB` più alto.
- Se un video della playlist fallisce, gli altri proseguono e alla fine ricevi
  l'elenco di quelli non riusciti con il motivo.

## Configurazione

Tutte le variabili sono opzionali tranne `BOT_TOKEN` (vedi `.env.example`).

| Variabile | Default | Descrizione |
|---|---|---|
| `BOT_TOKEN` | — | **Obbligatorio.** Token di @BotFather |
| `OBSIDIAN_DIR` | `./obsidian` | Path host del vault Obsidian (immagini) |
| `OBSIDIAN_PATH` | `/app/obsidian` | Path del vault dentro il container |
| `DOWNLOAD_DIR` | temp di sistema | Scratch space per i download |
| `MAX_PLAYLIST_ITEMS` | `25` | Numero massimo di video presi da una playlist |
| `MAX_UPLOAD_MB` | `50` | Limite di upload Telegram |
| `MAX_CONCURRENT_JOBS` | `2` | Download simultanei totali |
| `ALLOWED_USER_IDS` | vuoto | Lista di user id autorizzati al downloader; vuoto = tutti |
| `YTDLP_COOKIES_FILE` | — | `cookies.txt` per contenuti che richiedono login |

## Struttura

```
src/
├── main.py              # avvio, polling, shutdown pulito
├── config.py            # configurazione da env
├── bot_instance.py      # istanza TeleBot (parse_mode HTML)
├── content/texts.py     # tutti i testi, in HTML
├── services/youtube.py  # wrapper yt-dlp (nessuna dipendenza da Telegram)
├── handlers/            # menu, sovereignty, bitcoin, youtube, fallback
└── utils/               # tastiere, rendering messaggi, decoratori
```

`handlers/__init__.py` definisce l'ordine di registrazione: pyTelegramBotAPI
assegna l'update al **primo** handler che matcha, quindi `fallback` (catch-all)
deve restare per ultimo.
