#!/bin/bash
echo "[*] Applying Sysctl Kernel Hardening..."

CONF_FILE="/etc/sysctl.d/99-0xarmor.conf"

cat > $CONF_FILE <<EOF
# 0xArmor Kernel Hardening
net.ipv4.ip_forward = 0
net.ipv4.conf.all.accept_redirects = 0
net.ipv4.conf.all.send_redirects = 0
net.ipv4.conf.all.accept_source_route = 0
net.ipv4.icmp_echo_ignore_broadcasts = 1
EOF

# Apply
sysctl -p $CONF_FILE

echo "[+] Sysctl params applied from $CONF_FILE"
exit 0
