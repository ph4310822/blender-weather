# Blender Weather — 中国 22 城 3D 实景天气微缩城市

<video src="assets/%E8%A7%82%E9%BB%98%20on%20X%20%E5%A6%82%E6%9E%9C%E5%A4%A9%E6%B0%94%E7%95%8C%E9%9D%A2%E9%83%BD%E9%95%BF%E8%BF%99%E6%A0%B7%E6%88%91%E6%AF%8F%E5%A4%A9%E6%B2%A1%E4%BA%8B%E9%83%BD%E8%A6%81%E6%BB%91%E5%8D%81%E9%81%8D%20httpst.coTV6guyvgae%20X.mp4" controls muted playsinline width="100%"></video>

> 🎬 **参考灵感视频**：[观默 on X 如果天气界面都长这样我每天没事都要滑十遍 httpst.coTV6guyvgae X.mp4](assets/%E8%A7%82%E9%BB%98%20on%20X%20%E5%A6%82%E6%9E%9C%E5%A4%A9%E6%B0%94%E7%95%8C%E9%9D%A2%E9%83%BD%E9%95%BF%E8%BF%99%E6%A0%B7%E6%88%91%E6%AF%8F%E5%A4%A9%E6%B2%A1%E4%BA%8B%E9%83%BD%E8%A6%81%E6%BB%91%E5%8D%81%E9%81%8D%20httpst.coTV6guyvgae%20X.mp4)
>
> Inspired by https://x.com/guanmo_ai/status/2137058395811443055 · 在线体验：https://blender-weather.netlify.app/

一款基于 **Blender 5.x 程序化建模** 与 **Three.js + Open-Meteo 实时逐小时气象** 打造的极简 3D 实景天气 WebApp，覆盖全国前 20 大城市及香港、澳门共 **22 座城市**。

## 特性亮点

- **22 座标志性城市微缩地标**：上海、北京、深圳、广州、香港、澳门、重庆、苏州、成都、杭州、武汉、南京、天津、宁波、青岛、无锡、长沙、郑州、福州、济南、合肥、西安，每座城市均包含专属双地标建筑、本土烟火街景、原生中文牌匾、本地地铁涂装与出租车、代表植物与 360° 完整背面立面。
- **真实 24 小时逐小时实景天气**：接入 Open-Meteo 实时天气与逐小时预报，拖动底部太阳弧或点击「预览全天」即可实时驱动 3D 城市的光照、太阳高度、阴晴雾霭、阵雨涟漪、雷暴闪电、3D 飘雪、行人弹伞与城市夜景灯光秀。
- **极简天气产品界面**：左上城市切换与实时智能预报摘要，右上大号实时温度，底部无缝悬浮 24 小时时间弧，支持桌面端与移动端自适应、地理位置就近匹配与 5 城 LRU 显存回收。
- **可复用建模规范与工具链**：查阅 [`CITY_DIORAMA_GUIDE.md`](CITY_DIORAMA_GUIDE.md) 配合 [`city_diorama_core.py`](city_diorama_core.py) 与 [`tools/render_sign_text.swift`](tools/render_sign_text.swift)，即可按同一质量标准继续扩展更多城市。

## 本地运行

```bash
python3 -m http.server 8000
# 浏览器打开 http://localhost:8000/
# 支持直达指定城市，例如 http://localhost:8000/?city=hongkong
```

## 目录说明

- `city_block_interactive.html` / `index.html`：22 城 3D 实景天气 WebApp
- `models/<city>.{glb,blend,_preview.png}`：22 座城市的自包含 GLB 模型、Blender 工程与高清 Cycles 预览图
- `build_city_<city>.py` & `city_block_model.py`：22 座城市的程序化 Blender 生成脚本
- `city_diorama_core.py`：共享基底、道路、高架、车流、行人、树木与原生中文招牌工具库
- `CITY_DIORAMA_GUIDE.md`：Agent / 创作者通用的微缩城市制作方法论文档
- `netlify.toml`：Netlify 静态部署与 `.glb` 缓存配置
- `xhs-minitool/`：小红书小工具离线版源码、压缩打包工具与发布产物（内置 22 城未来 14 天预报与 3.13 MiB 离线包）
