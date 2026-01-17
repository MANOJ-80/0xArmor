#!/bin/bash
echo "[*] Starting Password Policy Hardening..."

# Install libpam-pwquality
if ! dpkg -s libpam-pwquality &> /dev/null; then
    echo "[!] libpam-pwquality not found. Installing..."
    apt-get update -qq && apt-get install -y libpam-pwquality
fi

CONF_FILE="/etc/security/pwquality.conf"

# Backup
cp $CONF_FILE "$CONF_FILE.bak.$(date +%F_%T)"

# Configure
# We use sed to replace or append if missing. For MVP simplicity, we overwrite knowing it's a fresh container
# In prod, we should be more surgical.
cat > $CONF_FILE <<EOF
# 0xArmor Managed Policy
minlen = 12
dcredit = -1
ucredit = -1
lcredit = -1
ocredit = -1
retry = 3
enforce_for_root
EOF

echo "[+] Password Policy Configured in $CONF_FILE"
cat $CONF_FILE
exit 0
