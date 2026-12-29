# 天气 App 三卡片 Blender 复刻

这个工程复刻参考视频里的三张悬浮天气界面卡片。视频画面中的左、中、右三个手机屏幕已经分别裁切成动画纹理，并保存在 `assets/` 目录。Blender 脚本会在这些纹理外面搭建圆角手机外壳、柔光、地面阴影和循环漂浮动画。

## 文件

- `weather_ui_showcase.py` 负责创建场景并保存 `.blend`
- `render_weather_animation.sh` 把已经生成的动画场景输出为 MP4
- `city_block_model.py` 完全使用 Blender 几何体创建城市街区
- `city_block_model.blend` 城市街区 Blender 工程
- `city_block_preview.png` 城市街区渲染图
- `city_block_preview.html` 在浏览器里查看城市街区渲染图
- `city_block_model.glb` 用于网页交互式 3D 查看
- `city_block_interactive.html` 可拖动旋转和缩放城市模型
- `assets/weather_left.mp4` 左侧动画屏幕
- `assets/weather_center.mp4` 中间动画屏幕
- `assets/weather_right.mp4` 右侧动画屏幕
- 同名 `.png` 文件用于静态预览

## 运行

在这个目录执行下面的命令。需要 Blender 3.6 或更新版本。

如果终端提示 `command not found: blender`，说明 Blender 尚未安装，或者没有加入 PATH。macOS 使用 Homebrew 时可以执行：

```bash
brew install --cask blender
```

安装完成后重新打开终端，再运行下面的命令。脚本会自动查找 `blender`、`/Applications/Blender.app` 和用户目录下的 Blender 应用。

```bash
blender -b --python weather_ui_showcase.py
```

脚本会生成以下文件：

- `weather_ui_showcase.blend`
- `preview.png`

动画总长为 180 帧，帧率为 30 fps。打开生成的 `.blend` 后可以直接播放，也可以把 `USE_MOVIE_TEXTURES` 改成 `False`，使用第一帧 PNG 做更快的静态测试。

`weather_ui_showcase.py` 会渲染第 1 帧作为 `preview.png`，同时保存包含完整动画的 `.blend`。如果需要导出视频，在生成 `.blend` 后执行：

```bash
./render_weather_animation.sh
```

视频会输出到 `renders/` 目录。当前场景使用 Cycles CPU 渲染，180 帧视频的导出时间会明显长于单张预览图。

## 调整位置

脚本里 `build_phone_card` 调用处可以调整三张卡片的横向位置和旋转角度。`animate_float` 控制上下浮动和轻微旋转。灯光、相机和输出分辨率集中在 `setup_world_and_lights`、`setup_camera` 与 `configure_render` 中。

## 说明

当前工程已经在 Blender 5.3.1 的后台模式下成功生成 `.blend` 和 `preview.png`。渲染使用 Cycles CPU，以适配后台环境没有可用 Metal GPU 的情况。第一次打开后可以先渲染第 1 帧确认视频纹理加载正常。

## 交互式网页查看

启动本地服务器：

```bash
python3 -m http.server 8000
```

然后打开：

```text
http://localhost:8000/city_block_interactive.html
```

网页使用 `city_block_model.glb`。可以拖动鼠标旋转模型，滚轮缩放，页面默认自动旋转。网页加载了 `model-viewer` 的 CDN 脚本，因此首次打开需要网络连接。
