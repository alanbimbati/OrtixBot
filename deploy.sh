#!/usr/bin/env bash
# Deploy di OrtixBot sul Raspberry.
#
# Nessun token qui dentro: il .env di produzione sta solo sul Pi (chmod 600) e
# l'autenticazione a GitHub passa da `gh`.
set -euo pipefail

HOST="${ORTIX_HOST:-dietpi@192.168.1.21}"
DIR="${ORTIX_DIR:-/home/dietpi/Bot/OrtixBot}"
PERSONAL_ACCOUNT="alanbimbati"

say() { printf '\n\033[1m==> %s\033[0m\n' "$1"; }

# --- 1. push -----------------------------------------------------------------
# Su questa macchina `gh` è attivo sull'account di lavoro, che sui repo
# personali prende 403: si passa al personale e si ripristina all'uscita.
# La riga è "✓ Logged in to github.com account <nome> (keyring)": il nome è il
# penultimo campo, non l'ultimo.
PREV_ACCOUNT="$(gh auth status 2>/dev/null | awk '/Logged in to/{a=$(NF-1)} /Active account: true/{print a; exit}' || true)"
restore_account() {
  if [ -n "${PREV_ACCOUNT:-}" ] && [ "$PREV_ACCOUNT" != "$PERSONAL_ACCOUNT" ]; then
    gh auth switch -u "$PREV_ACCOUNT" >/dev/null 2>&1 || true
  fi
}
trap restore_account EXIT

if [ -n "$(git status --porcelain)" ]; then
  echo "Ci sono modifiche non committate. Committa prima di deployare." >&2
  git status --short >&2
  exit 1
fi

say "Push su GitHub"
gh auth switch -u "$PERSONAL_ACCOUNT" >/dev/null 2>&1 || true
git push origin main

# --- 2. deploy ---------------------------------------------------------------
say "Deploy su $HOST"
COMMIT="$(git rev-parse HEAD)"
ssh "$HOST" bash -s -- "$DIR" "$COMMIT" <<'REMOTE'
set -euo pipefail
DIR="$1"; WANT="$2"
cd "$DIR"
git pull --ff-only origin main
GOT="$(git rev-parse HEAD)"
if [ "$GOT" != "$WANT" ]; then
  echo "Il Pi è su $GOT invece di $WANT" >&2
  exit 1
fi
docker compose up -d --build
REMOTE

# --- 3. verifica -------------------------------------------------------------
say "Verifica"
sleep 15
ssh "$HOST" "cd '$DIR' && docker compose ps --format '{{.Name}}: {{.Status}}' && echo '--- log ---' && docker compose logs --tail=15"

if ssh "$HOST" "cd '$DIR' && docker compose logs --tail=50 2>&1 | grep -qiE 'conflict|traceback'"; then
  echo "ATTENZIONE: errori nei log, controlla sopra." >&2
  exit 1
fi
say "Deploy completato: $(git log --oneline -1)"
