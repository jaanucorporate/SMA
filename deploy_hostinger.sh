#!/usr/bin/env bash
# Hostinger Linux Server Deployment Script
# Automates environment setup, dependency installation, and cron configuration.

set -e

echo "=========================================================="
echo " HOSTINGER SERVER DEPLOYMENT - DIGITAL MARKETING ENGINE   "
echo "=========================================================="

# 1. Update and install system dependencies if on Ubuntu/Debian VPS
if command -v apt-get &> /dev/null; then
    echo "[+] Updating apt packages..."
    sudo apt-get update -y && sudo apt-get install -y python3 python3-venv python3-pip ffmpeg git
fi

# 2. Set up Python virtual environment
echo "[+] Creating Python virtual environment..."
python3 -m venv .venv
source .venv/bin/activate

echo "[+] Installing requirements..."
pip install --upgrade pip
pip install -r requirements.txt

# 3. Create required directories
mkdir -p output assets

# 4. Verify .env file exists
if [ ! -f .env ]; then
    echo "[!] Warning: .env file not found."
    echo "[+] Creating .env from template. Please update with your BUFFER_ACCESS_TOKEN and GEMINI_API_KEY."
    cat <<EOT > .env
BUFFER_ACCESS_TOKEN=YOUR_BUFFER_TOKEN_HERE
GEMINI_API_KEY=YOUR_GEMINI_KEY_HERE
EOT
fi

echo "=========================================================="
echo "[SUCCESS] Environment ready on Hostinger server!"
echo "=========================================================="
echo "To schedule automated execution every day at 8:30 AM IST (03:00 UTC):"
echo ""
echo "1. Run: crontab -e"
echo "2. Add the following line at the bottom:"
echo ""
echo "0 3 * * * cd $(pwd) && $(pwd)/.venv/bin/python main.py --publish --live >> $(pwd)/cron.log 2>&1"
echo ""
echo "=========================================================="
