#!/usr/bin/env bash
# ==============================================================================
# Proxmox Linux VM Automated Provisioning Script
# PT Nauli Mula Data - Cyber Range Scenario 75
# ==============================================================================
set -euo pipefail

echo "========================================================================"
echo "    PROXMOX VM PROVISIONING - CYBER RANGE SCENARIO 75 (RED vs. BLUE)    "
echo "========================================================================"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

# 1. Update Hostname
echo "[1/6] Configuring Hostname & Local DNS..."
hostnamectl set-hostname feedback.admin.local || echo "feedback.admin.local" > /etc/hostname
if ! grep -q "feedback.admin.local" /etc/hosts; then
    echo "127.0.0.1 feedback.admin.local" >> /etc/hosts
fi

# 2. Install Required Packages
echo "[2/6] Updating APT Repositories & Installing System Packages..."
export DEBIAN_FRONTEND=noninteractive
apt-get update -y
apt-get install -y \
    curl \
    wget \
    git \
    python3 \
    python3-pip \
    openssh-server \
    ca-certificates \
    gnupg \
    lsb-release

# 3. Install Docker & Docker Compose if missing
echo "[3/6] Setting up Docker Engine..."
if ! command -v docker &>/dev/null; then
    install -m 0755 -d /etc/apt/keyrings
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg --yes || \
    curl -fsSL https://download.docker.com/linux/debian/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg --yes
    
    chmod a+r /etc/apt/keyrings/docker.gpg

    echo \
      "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
      $(lsb_release -cs 2>/dev/null || echo 'jammy') stable" | tee /etc/apt/sources.list.d/docker.list > /dev/null

    apt-get update -y || true
    apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin || apt-get install -y docker.io docker-compose
fi

systemctl enable --now docker || service docker start

# 4. Configure Blue Team SSH User & Custom Port 2275
echo "[4/6] Configuring SSH User & Port 2275..."
bash "$SCRIPT_DIR/setup_ssh.sh"

# 5. Inject Telemetry & Forensic Logs into /opt/admin/logs
echo "[5/6] Generating Forensic Log Baseline into /opt/admin/logs..."
python3 "$BASE_DIR/scripts/inject_mock_logs.py" --dir /opt/admin/logs
chmod 664 /opt/admin/logs/*.log || true

# 6. Deploy & Start Cyber Range Container
echo "[6/6] Launching Docker Compose Stack..."
cd "$BASE_DIR"
docker compose -f docker/docker-compose.yml up -d --build

echo "========================================================================"
echo "    [✔] LAB PROVISIONING COMPLETED SUCCESSFULLY!                        "
echo "    - Target Web Portal : http://feedback.admin.local:3075              "
echo "    - Blue Team SSH     : ssh -p 2275 analyst@<VM_IP> (blue_team_rocks) "
echo "    - Forensic Logs     : /opt/admin/logs/{access.log, error.log}       "
echo "========================================================================"
