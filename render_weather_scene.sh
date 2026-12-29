#!/bin/zsh
set -e
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

if [[ -n "${BLENDER_BIN:-}" ]]; then
    BLENDER_EXECUTABLE="$BLENDER_BIN"
else
    BLENDER_EXECUTABLE="$(command -v blender 2>/dev/null || true)"
    if [[ -z "$BLENDER_EXECUTABLE" && -x "/Applications/Blender.app/Contents/MacOS/Blender" ]]; then
        BLENDER_EXECUTABLE="/Applications/Blender.app/Contents/MacOS/Blender"
    fi
    if [[ -z "$BLENDER_EXECUTABLE" && -x "$HOME/Applications/Blender.app/Contents/MacOS/Blender" ]]; then
        BLENDER_EXECUTABLE="$HOME/Applications/Blender.app/Contents/MacOS/Blender"
    fi
fi

if [[ -z "$BLENDER_EXECUTABLE" || ! -x "$BLENDER_EXECUTABLE" ]]; then
    echo "找不到 Blender。请先安装 Blender 3.6 或更新版本。"
    echo "macOS 可以执行：brew install --cask blender"
    echo "安装完成后重新运行：./render_weather_scene.sh"
    echo "如果 Blender 安装在其他路径，可以执行："
    echo "BLENDER_BIN='/你的路径/Blender.app/Contents/MacOS/Blender' ./render_weather_scene.sh"
    exit 127
fi

echo "使用 Blender：$BLENDER_EXECUTABLE"
"$BLENDER_EXECUTABLE" -b --python weather_ui_showcase.py
