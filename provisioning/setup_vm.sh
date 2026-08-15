#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

echo "[*] Setting up Proxmox Target VM..."

hostnamectl set-hostname feedback.admin.local 2>/dev/null || echo "feedback.admin.local" > /etc/hostname
grep -q "feedback.admin.local" /etc/hosts || echo "127.0.0.1 feedback.admin.local" >> /etc/hosts

export DEBIAN_FRONTEND=noninteractive
apt-get update -y
apt-get install -y curl wget git python3 python3-pip openssh-server docker.io docker-compose

systemctl enable --now docker 2>/dev/null || true

bash "$SCRIPT_DIR/setup_ssh.sh"

python3 "$BASE_DIR/scripts/inject_mock_logs.py" --dir /opt/admin/logs
chmod 664 /opt/admin/logs/*.log 2>/dev/null || true

cd "$BASE_DIR"
docker compose -f docker/docker-compose.yml up -d --build 2>/dev/null || docker-compose -f docker/docker-compose.yml up -d --build

echo "[✔] VM setup complete."
echo "Web Service : http://feedback.admin.local:3075"
echo "Blue Team   : ssh -p 2275 analyst@<IP> (blue_team_rocks)"
