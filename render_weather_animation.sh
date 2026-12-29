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
    exit 127
fi

mkdir -p renders
echo "使用 Blender：$BLENDER_EXECUTABLE"
echo "开始输出 180 帧 MP4，CPU 渲染可能需要一段时间。"
"$BLENDER_EXECUTABLE" -b weather_ui_showcase.blend \
    -o "$SCRIPT_DIR/renders/weather_ui_" \
    -F FFMPEG \
    -a

echo "视频输出完成：$SCRIPT_DIR/renders/weather_ui_0001-0180.mp4"
