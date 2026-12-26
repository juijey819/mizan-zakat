#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOG_DIR="${MIZAN_LOG_DIR:-$REPO_DIR/logs}"
mkdir -p "$LOG_DIR"

URL_FILE="$LOG_DIR/current_backend_url"
TUNNEL_LOG="$LOG_DIR/tunnel.log"
CLOUDFLARED_BIN="${CLOUDFLARED_BIN:-/usr/local/bin/cloudflared}"
PORT="${PORT:-8000}"
PYTHON_BIN="${MIZAN_PYTHON_BIN:-$REPO_DIR/.venv/bin/python}"
if [[ ! -x "$PYTHON_BIN" ]]; then
  PYTHON_BIN="python3"
fi

rm -f "$URL_FILE"

sync_vercel() {
  local backend_url="$1"
  local out
  out="$("$PYTHON_BIN" -m scripts.sync_vercel "$backend_url" 2>&1 || true)"
  printf '[%s] %s\n' "$(date -Iseconds)" "$out" >>"$TUNNEL_LOG"
}

synced_url=""
while IFS= read -r line; do
  printf '%s\n' "$line" >>"$TUNNEL_LOG"
  if [[ "$line" =~ (https://[a-z0-9-]+\.trycloudflare\.com) ]]; then
    found_url="${BASH_REMATCH[1]}"
    if [[ "$found_url" != "$synced_url" ]]; then
      synced_url="$found_url"
      printf '%s\n' "$found_url" >"${URL_FILE}.tmp"
      mv -f "${URL_FILE}.tmp" "$URL_FILE"
      sync_vercel "$found_url" &
    fi
  fi
done < <("$CLOUDFLARED_BIN" tunnel --no-autoupdate --url "http://127.0.0.1:${PORT}" 2>&1)
