#!/usr/bin/env bash
set -e

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PATH=$PATH:/home/prakoso/.local/node/bin:~/.nvm/versions/node/$(ls ~/.nvm/versions/node 2>/dev/null | tail -n 1)/bin:/usr/local/bin:/usr/bin

echo "[*] Injecting telemetry logs..."
python3 "$DIR/scripts/inject_mock_logs.py" --dir "$DIR/logs"

echo "[*] Running Blue Team validation..."
python3 "$DIR/test/test_blue_team.py" "$DIR/logs"

echo "[*] Running Red Team validation..."
PORT=3075 node "$DIR/app/server.js" > /tmp/server.log 2>&1 &
SERVER_PID=$!
sleep 2

python3 "$DIR/test/test_red_team.py" "http://127.0.0.1:3075"

kill $SERVER_PID 2>/dev/null || true

echo "[✔] All tests executed successfully."
