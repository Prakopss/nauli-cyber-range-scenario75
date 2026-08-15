#!/usr/bin/env bash
set -e

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PATH=$PATH:/home/prakoso/.local/node/bin:~/.nvm/versions/node/$(ls ~/.nvm/versions/node 2>/dev/null | tail -n 1)/bin:/usr/local/bin:/usr/bin

echo "========================================================================"
echo "    PT NAULI MULA DATA - CYBER RANGE SCENARIO 75 AUTOMATED TEST SUITE   "
echo "========================================================================"

# 1. Generate & Inject Mock Telemetry Logs
echo -e "\n[1/3] Injecting Mock Telemetry Logs..."
python3 "$DIR/scripts/inject_mock_logs.py" --dir "$DIR/logs"

# 2. Run Blue Team Log Forensics Tests
echo -e "\n[2/3] Executing Blue Team Log Forensics Verification..."
python3 "$DIR/test/test_blue_team.py" "$DIR/logs"

# 3. Start Node.js Web Server & Run Red Team Exploit Tests
echo -e "\n[3/3] Launching Web Application & Executing Red Team Exploit Tests..."
PORT=3075 node "$DIR/app/server.js" > /tmp/ctf_server_test.log 2>&1 &
SERVER_PID=$!

sleep 2

python3 "$DIR/test/test_red_team.py" "http://127.0.0.1:3075"

kill $SERVER_PID 2>/dev/null || true

echo -e "\n========================================================================"
echo "    [✔] ALL AUTOMATED VALIDATION CHECKS PASSED SUCCESSFULLY!"
echo "========================================================================"
