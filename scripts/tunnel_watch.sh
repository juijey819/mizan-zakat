#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOG_DIR="${MIZAN_LOG_DIR:-$REPO_DIR/logs}"
mkdir -p "$LOG_DIR"

URL_FILE="$LOG_DIR/current_backend_url"
TUNNEL_LOG="$LOG_DIR/tunnel.log"
CLOUDFLARED_BIN="${CLOUDFLARED_BIN:-/usr/local/bin/cloudflared}"
PORT="${PORT:-8000}"
CONFIG_KEY="${GLOBAL_CONFIG_BACKEND_KEY:-mizan_backend_url}"

rm -f "$URL_FILE"

sync_vercel_global_config() {
  local backend_url="$1"
  if [[ -z "${VERCEL_TOKEN:-}" || -z "${VERCEL_EDGE_CONFIG_ID:-}" ]]; then
    printf '[%s] SKIP_SYNC VERCEL_TOKEN atau VERCEL_EDGE_CONFIG_ID belum diisi. URL=%s\n' "$(date -Iseconds)" "$backend_url" >>"$TUNNEL_LOG"
    return 0
  fi

  local api_url="https://api.vercel.com/v1/edge-config/${VERCEL_EDGE_CONFIG_ID}/items"
  if [[ -n "${VERCEL_TEAM_ID:-}" ]]; then
    api_url="${api_url}?teamId=${VERCEL_TEAM_ID}"
  fi

  local payload
  payload=$(printf '{"items":[{"operation":"upsert","key":"%s","value":"%s"}]}' "$CONFIG_KEY" "$backend_url")

  local attempt resp code
  for attempt in 1 2 3; do
    resp=$(curl -sS -w '\n%{http_code}' -X PATCH "$api_url" \
      -H "Authorization: Bearer ${VERCEL_TOKEN}" \
      -H "Content-Type: application/json" \
      -d "$payload" 2>&1 || true)
    code=$(printf '%s\n' "$resp" | tail -n1)
    if [[ "$code" == "200" || "$code" == "201" ]]; then
      printf '[%s] SYNC_OK %s -> %s=%s\n' "$(date -Iseconds)" "$VERCEL_EDGE_CONFIG_ID" "$CONFIG_KEY" "$backend_url" >>"$TUNNEL_LOG"
      return 0
    fi
    sleep 2
  done

  printf '[%s] SYNC_ERR code=%s body=%s\n' "$(date -Iseconds)" "$code" "$resp" >>"$TUNNEL_LOG"
  return 0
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
      sync_vercel_global_config "$found_url" &
    fi
  fi
done < <("$CLOUDFLARED_BIN" tunnel --no-autoupdate --url "http://127.0.0.1:${PORT}" 2>&1)
