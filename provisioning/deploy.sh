#!/usr/bin/env bash
set -e

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if command -v docker &>/dev/null && command -v docker compose &>/dev/null; then
    mkdir -p "$DIR/logs"
    cd "$DIR"
    docker compose -f docker/docker-compose.yml up -d --build
    echo "App running on http://localhost:3075 via Docker"
else
    export PATH=$PATH:/home/prakoso/.local/node/bin:~/.nvm/versions/node/$(ls ~/.nvm/versions/node 2>/dev/null | tail -n 1)/bin:/usr/local/bin:/usr/bin
    python3 "$DIR/scripts/inject_mock_logs.py" --dir "$DIR/logs"
    cd "$DIR/app"
    PORT=3075 LOG_DIR="$DIR/logs" node server.js
fi
