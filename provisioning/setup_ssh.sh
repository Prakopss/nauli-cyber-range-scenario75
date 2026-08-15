#!/usr/bin/env bash
# ==============================================================================
# SSH Provisioning Script for Blue Team Cyber Range Access
# Target Port  : 2275
# Credentials  : analyst / blue_team_rocks
# ==============================================================================
set -euo pipefail

echo "[*] Configuring Blue Team SSH environment..."

# 1. Create user 'analyst' if not exists
if id "analyst" &>/dev/null; then
    echo "[!] User 'analyst' already exists. Updating password..."
else
    useradd -m -s /bin/bash analyst
    echo "[+] User 'analyst' created."
fi

# Set password
echo "analyst:blue_team_rocks" | chpasswd
echo "[+] Set credentials: analyst / blue_team_rocks"

# 2. Setup group and permissions for /opt/admin/logs
mkdir -p /opt/admin/logs
groupadd -f adminlogs
usermod -aG adminlogs analyst
chown -R root:adminlogs /opt/admin/logs
chmod 775 /opt/admin/logs
chmod 664 /opt/admin/logs/*.log 2>/dev/null || true

# 3. Configure SSH Daemon on Port 2275
SSHD_CONFIG="/etc/ssh/sshd_config"
SSHD_D_CONFIG="/etc/ssh/sshd_config.d/range_analyst.conf"

mkdir -p /etc/ssh/sshd_config.d/
cat << 'SSHEOF' > "$SSHD_D_CONFIG"
# Cyber Range Custom SSH Port for Blue Team
Port 2275
Port 22
PasswordAuthentication yes
PermitEmptyPasswords no
SSHEOF

# Ensure main sshd_config includes sshd_config.d or configure Port 2275 directly
if ! grep -q "Port 2275" "$SSHD_CONFIG"; then
    echo "Port 2275" >> "$SSHD_CONFIG"
    echo "PasswordAuthentication yes" >> "$SSHD_CONFIG"
fi

# Restart SSH service
if command -v systemctl &>/dev/null; then
    systemctl restart sshd || systemctl restart ssh
elif command -v service &>/dev/null; then
    service ssh restart || service sshd restart
fi

echo "[✔] SSH configuration completed successfully on port 2275 for user 'analyst'."
