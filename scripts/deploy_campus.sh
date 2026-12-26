#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_DIR"

if [[ "$(id -u)" -eq 0 ]]; then
  ENV_DIR="/etc/mizan"
  CLOUDFLARED_DEFAULT="/usr/local/bin/cloudflared"
  JDK_BASE="/opt/mizan-jdk8"
else
  ENV_DIR="$REPO_DIR/.campus"
  CLOUDFLARED_DEFAULT="$HOME/.local/bin/cloudflared"
  JDK_BASE="$HOME/.jdks/mizan-jdk8"
fi

ENV_FILE="${MIZAN_ENV_FILE:-$ENV_DIR/campus.env}"
LOG_DIR="${MIZAN_LOG_DIR:-$REPO_DIR/logs}"
DATA_DIR="${MIZAN_DATA_DIR:-$REPO_DIR/data}"
mkdir -p "$ENV_DIR" "$LOG_DIR" "$DATA_DIR" "$(dirname "$CLOUDFLARED_DEFAULT")"

# Preserve previous secret / Vercel sync settings when re-running deploy.
CLI_VERCEL_TOKEN="${VERCEL_TOKEN:-}"
CLI_VERCEL_EDGE_CONFIG_ID="${VERCEL_EDGE_CONFIG_ID:-}"
CLI_VERCEL_PROJECT_ID="${VERCEL_PROJECT_ID:-}"
CLI_VERCEL_PROJECT_NAME="${VERCEL_PROJECT_NAME:-}"
CLI_VERCEL_TEAM_ID="${VERCEL_TEAM_ID:-}"
CLI_ZAKAT_ORIGINS="${ZAKAT_ORIGINS:-}"
CLI_PROXY_SECRET="${MIZAN_PROXY_SECRET:-}"
CLI_CONFIG_KEY="${GLOBAL_CONFIG_BACKEND_KEY:-}"

if [[ -f "$ENV_FILE" ]]; then
  set -a
  # shellcheck disable=SC1090
  source "$ENV_FILE"
  set +a
fi

VERCEL_TOKEN="${CLI_VERCEL_TOKEN:-${VERCEL_TOKEN:-}}"
VERCEL_EDGE_CONFIG_ID="${CLI_VERCEL_EDGE_CONFIG_ID:-${VERCEL_EDGE_CONFIG_ID:-}}"
VERCEL_PROJECT_ID="${CLI_VERCEL_PROJECT_ID:-${VERCEL_PROJECT_ID:-prj_NWnXTUdGVRQKSHdrKdqqLixb1dIE}}"
VERCEL_PROJECT_NAME="${CLI_VERCEL_PROJECT_NAME:-${VERCEL_PROJECT_NAME:-mizan-zakat}}"
VERCEL_TEAM_ID="${CLI_VERCEL_TEAM_ID:-${VERCEL_TEAM_ID:-}}"
ZAKAT_ORIGINS="${CLI_ZAKAT_ORIGINS:-${ZAKAT_ORIGINS:-https://zakat-ahaf-132.ahaf-co-6219.chatgpt.site}}"
GLOBAL_CONFIG_BACKEND_KEY="${CLI_CONFIG_KEY:-${GLOBAL_CONFIG_BACKEND_KEY:-mizan_backend_url}}"
PORT="${PORT:-8000}"
CLOUDFLARED_BIN="${CLOUDFLARED_BIN:-$CLOUDFLARED_DEFAULT}"

if [[ -z "${CLI_PROXY_SECRET:-${MIZAN_PROXY_SECRET:-}}" ]]; then
  MIZAN_PROXY_SECRET="$(python3 -c 'import secrets; print(secrets.token_hex(24))')"
else
  MIZAN_PROXY_SECRET="${CLI_PROXY_SECRET:-${MIZAN_PROXY_SECRET}}"
fi

has_jdk8() {
  local bin="$1/bin"
  [[ -x "$bin/java" && -x "$bin/javac" ]] && "$bin/java" -version 2>&1 | grep -q '"1\.8\.'
}

ensure_jdk8() {
  if command -v java >/dev/null 2>&1 && command -v javac >/dev/null 2>&1; then
    if java -version 2>&1 | grep -q '"1\.8\.'; then
      JAVA_HOME="$(dirname "$(dirname "$(readlink -f "$(command -v java)")")")"
      export JAVA_HOME
      return 0
    fi
  fi

  local candidate
  for candidate in /usr/lib/jvm/java-8-* /usr/lib/jvm/*temurin-8* "$JDK_BASE" "$REPO_DIR/.jdks/jdk8"*; do
    if [[ -d "$candidate" ]] && has_jdk8 "$candidate"; then
      JAVA_HOME="$candidate"
      export JAVA_HOME PATH="$JAVA_HOME/bin:$PATH"
      return 0
    fi
  done

  if [[ "$(id -u)" -eq 0 ]] && command -v apt-get >/dev/null 2>&1; then
    if apt-cache show openjdk-8-jdk >/dev/null 2>&1; then
      DEBIAN_FRONTEND=noninteractive apt-get update -qq
      DEBIAN_FRONTEND=noninteractive apt-get install -y -qq openjdk-8-jdk
      for candidate in /usr/lib/jvm/java-8-*; do
        if [[ -d "$candidate" ]] && has_jdk8 "$candidate"; then
          JAVA_HOME="$candidate"
          export JAVA_HOME PATH="$JAVA_HOME/bin:$PATH"
          return 0
        fi
      done
    fi
  fi

  local arch url tmp_tgz extracted
  case "$(uname -m)" in
    x86_64|amd64) arch="x64" ;;
    aarch64|arm64) arch="aarch64" ;;
    *) echo "Arsitektur $(uname -m) tidak didukung untuk unduh JDK 8 otomatis." >&2; exit 1 ;;
  esac
  echo "Mengunduh Eclipse Temurin JDK 8 ($arch) ke $JDK_BASE..."
  mkdir -p "$JDK_BASE"
  tmp_tgz="${JDK_BASE}.tar.gz"
  url="https://api.adoptium.net/v3/binary/latest/8/ga/linux/${arch}/jdk/hotspot/normal/eclipse"
  curl -fsSL "$url" -o "$tmp_tgz"
  tar -xzf "$tmp_tgz" -C "$JDK_BASE" --strip-components=1
  rm -f "$tmp_tgz"
  has_jdk8 "$JDK_BASE" || { echo "Instalasi JDK 8 gagal di $JDK_BASE" >&2; exit 1; }
  JAVA_HOME="$JDK_BASE"
  export JAVA_HOME PATH="$JAVA_HOME/bin:$PATH"
}

ensure_cloudflared() {
  if [[ -x "$CLOUDFLARED_BIN" ]] || command -v cloudflared >/dev/null 2>&1; then
    if [[ ! -x "$CLOUDFLARED_BIN" ]]; then
      CLOUDFLARED_BIN="$(command -v cloudflared)"
    fi
    return 0
  fi

  local arch url
  case "$(uname -m)" in
    x86_64|amd64) arch="amd64" ;;
    aarch64|arm64) arch="arm64" ;;
    *) echo "Arsitektur $(uname -m) tidak didukung cloudflared." >&2; exit 1 ;;
  esac
  url="https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-${arch}"
  echo "Mengunduh cloudflared ke $CLOUDFLARED_BIN..."
  curl -fsSL "$url" -o "${CLOUDFLARED_BIN}.tmp"
  chmod +x "${CLOUDFLARED_BIN}.tmp"
  mv -f "${CLOUDFLARED_BIN}.tmp" "$CLOUDFLARED_BIN"
}

ensure_jdk8
ensure_cloudflared
export PATH="$JAVA_HOME/bin:$PATH"

# Prepare Python virtualenv, Java 8 Pellet classes, and initial prices cleanly.
source scripts/bootstrap
ZAKAT_DB="$DATA_DIR/zakat.sqlite3" "$REPO_DIR/.venv/bin/python" -m scripts.seed_prices --if-empty >/dev/null

chmod +x "$REPO_DIR/scripts/tunnel_watch.sh" "$REPO_DIR/scripts/deploy_campus.sh"

umask 077
cat >"$ENV_FILE" <<EOF
HOST=127.0.0.1
PORT=${PORT}
JAVA_HOME=${JAVA_HOME}
PATH=${JAVA_HOME}/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
ZAKAT_DB=${DATA_DIR}/zakat.sqlite3
ZAKAT_PREWARM=1
ZAKAT_PELLET_WORKERS=1
ZAKAT_ORIGINS=${ZAKAT_ORIGINS}
MIZAN_PROXY_SECRET=${MIZAN_PROXY_SECRET}
MIZAN_LOG_DIR=${LOG_DIR}
CLOUDFLARED_BIN=${CLOUDFLARED_BIN}
GLOBAL_CONFIG_BACKEND_KEY=${GLOBAL_CONFIG_BACKEND_KEY}
VERCEL_TOKEN=${VERCEL_TOKEN}
VERCEL_EDGE_CONFIG_ID=${VERCEL_EDGE_CONFIG_ID}
VERCEL_PROJECT_ID=${VERCEL_PROJECT_ID}
VERCEL_PROJECT_NAME=${VERCEL_PROJECT_NAME}
VERCEL_TEAM_ID=${VERCEL_TEAM_ID}
EOF
chmod 600 "$ENV_FILE"

USE_SYSTEMD=0
if [[ "$(id -u)" -eq 0 ]] && command -v systemctl >/dev/null 2>&1 && [[ -d /run/systemd/system ]]; then
  USE_SYSTEMD=1
fi

if [[ "$USE_SYSTEMD" -eq 1 ]]; then
  cat >/etc/systemd/system/mizan-backend.service <<EOF
[Unit]
Description=Mizan Zakat FastAPI + Pellet Backend
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
WorkingDirectory=${REPO_DIR}
EnvironmentFile=${ENV_FILE}
ExecStart=${REPO_DIR}/.venv/bin/python -m uvicorn zakat.api:APP --host 127.0.0.1 --port ${PORT} --proxy-headers
Restart=always
RestartSec=3
StandardOutput=append:${LOG_DIR}/backend.log
StandardError=append:${LOG_DIR}/backend.log

[Install]
WantedBy=multi-user.target
EOF

  cat >/etc/systemd/system/mizan-tunnel.service <<EOF
[Unit]
Description=Mizan Cloudflare Quick Tunnel + Vercel Global Config Sync
After=network-online.target mizan-backend.service
Wants=network-online.target mizan-backend.service

[Service]
Type=simple
WorkingDirectory=${REPO_DIR}
EnvironmentFile=${ENV_FILE}
ExecStart=/usr/bin/env bash ${REPO_DIR}/scripts/tunnel_watch.sh
Restart=always
RestartSec=5
StandardOutput=append:${LOG_DIR}/tunnel.log
StandardError=append:${LOG_DIR}/tunnel.log

[Install]
WantedBy=multi-user.target
EOF

  pkill -f "uvicorn zakat\.api:APP" >/dev/null 2>&1 || true
  pkill -f "scripts/tunnel_watch\.sh" >/dev/null 2>&1 || true
  systemctl daemon-reload
  systemctl enable mizan-backend.service mizan-tunnel.service >/dev/null
  systemctl restart mizan-backend.service
else
  pkill -f "uvicorn zakat\.api:APP" >/dev/null 2>&1 || true
  pkill -f "scripts/tunnel_watch\.sh" >/dev/null 2>&1 || true
  pkill -f "cloudflared tunnel.*127\.0\.0\.1:${PORT}" >/dev/null 2>&1 || true
  set -a
  source "$ENV_FILE"
  set +a
  nohup "$REPO_DIR/.venv/bin/python" -m uvicorn zakat.api:APP --host 127.0.0.1 --port "$PORT" --proxy-headers >"$LOG_DIR/backend.log" 2>&1 &
fi

# Wait for local backend health (including Pellet worker pool init).
ready=0
for _ in $(seq 1 45); do
  if curl -sf -H "X-Mizan-Proxy-Secret: ${MIZAN_PROXY_SECRET}" "http://127.0.0.1:${PORT}/v1/health" | grep -q '"engine":"Pellet"'; then
    ready=1
    break
  fi
  sleep 1
done
if [[ "$ready" -ne 1 ]]; then
  echo "Backend Mizan gagal siap dalam 45 detik. Cek $LOG_DIR/backend.log" >&2
  exit 1
fi

rm -f "$LOG_DIR/current_backend_url"
if [[ "$USE_SYSTEMD" -eq 1 ]]; then
  systemctl restart mizan-tunnel.service
else
  set -a
  source "$ENV_FILE"
  set +a
  nohup /usr/bin/env bash "$REPO_DIR/scripts/tunnel_watch.sh" >/dev/null 2>&1 &
fi

BACKEND_URL=""
for _ in $(seq 1 40); do
  if [[ -s "$LOG_DIR/current_backend_url" ]]; then
    BACKEND_URL="$(tr -d '\r\n' <"$LOG_DIR/current_backend_url")"
    if [[ -n "$BACKEND_URL" ]]; then
      break
    fi
  fi
  sleep 1
done

if [[ -z "$BACKEND_URL" ]]; then
  echo "URL Quick Tunnel tidak muncul dalam 40 detik. Cek $LOG_DIR/tunnel.log" >&2
  exit 1
fi

# Verify public tunnel reaches backend cleanly.
public_ok="TIDAK"
for _ in $(seq 1 15); do
  if curl -sf -H "X-Mizan-Proxy-Secret: ${MIZAN_PROXY_SECRET}" "${BACKEND_URL}/v1/health" | grep -q '"engine":"Pellet"'; then
    public_ok="YA"
    break
  fi
  sleep 1
done

SYNC_STATUS="Manual (VERCEL_TOKEN belum diisi)"
if [[ -n "$VERCEL_TOKEN" && ( -n "$VERCEL_EDGE_CONFIG_ID" || -n "$VERCEL_PROJECT_ID" ) ]]; then
  for _ in $(seq 1 8); do
    if grep -q "SYNC_OK .*${BACKEND_URL}" "$LOG_DIR/tunnel.log" 2>/dev/null; then
      SYNC_STATUS="$(grep "SYNC_OK .*${BACKEND_URL}" "$LOG_DIR/tunnel.log" | tail -n1)"
      break
    fi
    sleep 1
  done
  if [[ "$SYNC_STATUS" == Manual* ]]; then
    SYNC_STATUS="Dicek di log ($LOG_DIR/tunnel.log)"
  fi
fi

cat <<EOF
================================================================
Mizan Campus Backend AKTIF
================================================================
Mode Supervisor    : $([[ "$USE_SYSTEMD" -eq 1 ]] && echo "systemd (auto-restart aktif)" || echo "nohup fallback")
Status Publik      : ${public_ok} (${BACKEND_URL}/v1/health)
Status Sync Vercel : ${SYNC_STATUS}
BACKEND_URL        : ${BACKEND_URL}
MIZAN_PROXY_SECRET : ${MIZAN_PROXY_SECRET}
ENV File           : ${ENV_FILE}
Logs               : ${LOG_DIR}/{backend,tunnel}.log
================================================================
EOF
