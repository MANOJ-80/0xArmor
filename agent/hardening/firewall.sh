#!/bin/bash
echo "[*] Starting Firewall Hardening (UFW)..."

# Check if UFW is installed
if ! command -v ufw &> /dev/null; then
    echo "[!] UFW not found. Installing..."
    if command -v apt-get &> /dev/null; then
        apt-get update -qq && apt-get install -y ufw
    else
        echo "[-] Package manager not supported for auto-install (apt-get only for MVP)."
        exit 1
    fi
fi

# Reset to defaults (safety first)
# ufw --force reset 

# Default Policies
ufw default deny incoming
ufw default allow outgoing

# Allow SSH (Critical!)
# In a real scenario, we should detect the actual SSH port from sshd_config
SSH_PORT=$(grep "^Port " /etc/ssh/sshd_config | awk '{print $2}')
if [ -z "$SSH_PORT" ]; then
    SSH_PORT=22
fi

echo "[*] Detecting SSH Port: $SSH_PORT"
ufw allow $SSH_PORT/tcp

# Log
ufw logging on

# Enable
# We use --force to avoid the "Command may disrupt existing ssh connections" prompt
echo "y" | ufw enable

echo "[+] Firewall Enabled."
ufw status verbose
exit 0
