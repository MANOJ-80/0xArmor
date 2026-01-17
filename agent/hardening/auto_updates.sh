#!/bin/bash
echo "[*] Configuring Auto-Updates..."

if ! command -v unattended-upgrade &> /dev/null; then
    echo "[!] unattended-upgrades not found. Installing..."
    apt-get update -qq && apt-get install -y unattended-upgrades
fi

# Enable it
echo "unattended-upgrades unattended-upgrades/enable_auto_updates boolean true" | debconf-set-selections
dpkg-reconfigure -f noninteractive unattended-upgrades

echo "[+] Auto-Updates Enabled."
exit 0
