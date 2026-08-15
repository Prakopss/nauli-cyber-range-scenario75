#!/usr/bin/env bash
set -e

if id "analyst" &>/dev/null; then
    echo "User analyst already exists."
else
    useradd -m -s /bin/bash analyst
fi

echo "analyst:blue_team_rocks" | chpasswd

mkdir -p /opt/admin/logs
groupadd -f adminlogs
usermod -aG adminlogs analyst
chown -R root:adminlogs /opt/admin/logs
chmod 775 /opt/admin/logs
chmod 664 /opt/admin/logs/*.log 2>/dev/null || true

mkdir -p /etc/ssh/sshd_config.d/
cat << 'SSHEOF' > /etc/ssh/sshd_config.d/range_analyst.conf
Port 2275
Port 22
PasswordAuthentication yes
PermitEmptyPasswords no
SSHEOF

if ! grep -q "Port 2275" /etc/ssh/sshd_config; then
    echo "Port 2275" >> /etc/ssh/sshd_config
fi

systemctl restart sshd 2>/dev/null || service ssh restart 2>/dev/null || true
echo "SSH configured on port 2275 for analyst."
