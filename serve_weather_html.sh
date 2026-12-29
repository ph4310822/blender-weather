#!/bin/zsh
set -e
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"
echo "在浏览器打开 http://localhost:8000/weather_ui_showcase.html"
python3 -m http.server 8000
