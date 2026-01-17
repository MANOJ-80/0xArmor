#!/bin/bash
set -e

# Configuration
INSTALL_DIR="/opt/0xarmor-agent"
SERVICE_NAME="0xarmor-agent"
BACKEND_URL="${1:-http://localhost:8000}" # Default or arg 1

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${GREEN}[*] 0xArmor Agent Installer${NC}"

# 1. Check Root
if [ "$EUID" -ne 0 ]; then
  echo -e "${RED}[!] Please run as root (sudo ./install.sh)${NC}"
  exit 1
fi

# 2. Install Dependencies
echo "[*] Installing dependencies..."
if command -v apt-get &> /dev/null; then
    apt-get update -qq
    apt-get install -y -qq python3 python3-pip curl openssh-server
elif command -v yum &> /dev/null; then
    yum install -y python3 python3-pip curl openssh-server
else
    echo -e "${RED}[!] Unsupported Package Manager. Install Python3 manually.${NC}"
    exit 1
fi

# 3. Setup Directory
echo "[*] Setting up directories..."
mkdir -p "$INSTALL_DIR/hardening"

# 4. Copy Code (In a real 'curl' flow, this would download files)
# For now, we assume this script is run where the files are, OR we write them here.
# Let's copy if adjacent, explicitly warn if not.
if [ -f "agent.py" ]; then
    cp agent.py "$INSTALL_DIR/"
    cp requirements.txt "$INSTALL_DIR/"
    cp hardening/*.sh "$INSTALL_DIR/hardening/"
else
    echo -e "${RED}[!] agent.py not found in current directory!${NC}"
    echo "    (In a real release, this script would curl the python code from the server)"
    exit 1
fi

# 5. Install Python Libs
echo "[*] Installing Python requirements..."
pip3 install -r "$INSTALL_DIR/requirements.txt" --break-system-packages 2>/dev/null || pip3 install -r "$INSTALL_DIR/requirements.txt"

# 6. Create Agent ID (if not exists)
if [ ! -f "$INSTALL_DIR/agent_id.txt" ]; then
    # Generate UUID using python
    python3 -c "import uuid; print(str(uuid.uuid4()))" > "$INSTALL_DIR/agent_id.txt"
fi

# 7. Create Systemd Service
echo "[*] Creating Systemd Service..."
cat > /etc/systemd/system/$SERVICE_NAME.service <<EOF
[Unit]
Description=0xArmor Security Hardening Agent
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=$INSTALL_DIR
ExecStart=/usr/bin/python3 $INSTALL_DIR/agent.py
Restart=always
Environment="AGENT_BACKEND_URL=$BACKEND_URL"
Environment="AGENT_POLL_INTERVAL=10"

[Install]
WantedBy=multi-user.target
EOF

# 8. Start Service
echo "[*] Starting Agent..."
systemctl daemon-reload
systemctl enable $SERVICE_NAME
systemctl restart $SERVICE_NAME

echo -e "${GREEN}[+] Installation Complete!${NC}"
echo "    Agent ID: $(cat $INSTALL_DIR/agent_id.txt)"
echo "    Status: systemctl status $SERVICE_NAME"
