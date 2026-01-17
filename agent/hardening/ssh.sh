#!/bin/bash
echo "[*] Starting SSH Hardening..."

CONFIG_FILE="/etc/ssh/sshd_config"

# Create dummy config if not exists (for testing in scratch container)
if [ ! -f "$CONFIG_FILE" ]; then
    mkdir -p /etc/ssh
    echo "PermitRootLogin yes" > $CONFIG_FILE
    echo "PasswordAuthentication yes" >> $CONFIG_FILE
    echo "[!] Created dummy sshd_config for testing."
fi

# Backup
cp $CONFIG_FILE "$CONFIG_FILE.bak.$(date +%F_%T)"
echo "[+] Backup created."

# Harden: Disable Root Login
# Harden: Disable Root Login
# 1. Replace existing (commented or not) with "PermitRootLogin no"
if grep -q "PermitRootLogin" "$CONFIG_FILE"; then
    sed -i 's/^#*PermitRootLogin.*/PermitRootLogin no/g' "$CONFIG_FILE"
    echo "[+] Updated PermitRootLogin to no."
else
    # 2. If not found at all, append it
    echo "PermitRootLogin no" >> "$CONFIG_FILE"
    echo "[+] Appended PermitRootLogin no."
fi

# Restart SSH (Check if systemctl exists, else just echo)
if command -v systemctl &> /dev/null; then
    systemctl reload sshd || echo "[!] Failed to reload sshd (expected in docker)"
else
    echo "[!] specific systemctl command skipped in container."
fi

echo "[*] Hardening Complete."
exit 0
