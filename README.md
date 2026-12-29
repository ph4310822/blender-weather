# Blender Weather — 全球 72 城 3D 实景天气微缩城市

<video src="assets/%E8%A7%82%E9%BB%98%20on%20X%20%E5%A6%82%E6%9E%9C%E5%A4%A9%E6%B0%94%E7%95%8C%E9%9D%A2%E9%83%BD%E9%95%BF%E8%BF%99%E6%A0%B7%E6%88%91%E6%AF%8F%E5%A4%A9%E6%B2%A1%E4%BA%8B%E9%83%BD%E8%A6%81%E6%BB%91%E5%8D%81%E9%81%8D%20httpst.coTV6guyvgae%20X.mp4" controls muted playsinline width="100%"></video>

> 🎬 **参考灵感视频**：[观默 on X 如果天气界面都长这样我每天没事都要滑十遍 httpst.coTV6guyvgae X.mp4](assets/%E8%A7%82%E9%BB%98%20on%20X%20%E5%A6%82%E6%9E%9C%E5%A4%A9%E6%B0%94%E7%95%8C%E9%9D%A2%E9%83%BD%E9%95%BF%E8%BF%99%E6%A0%B7%E6%88%91%E6%AF%8F%E5%A4%A9%E6%B2%A1%E4%BA%8B%E9%83%BD%E8%A6%81%E6%BB%91%E5%8D%81%E9%81%8D%20httpst.coTV6guyvgae%20X.mp4)
>
> Inspired by https://x.com/guanmo_ai/status/2137058395811443055 · 在线体验：https://blender-weather.netlify.app/

一款基于 **Blender 5.x 程序化建模** 与 **Three.js + Open-Meteo 全球多时区实时气象** 打造的极简 3D 实景天气 WebApp，现已覆盖 **中国大陆城区常住人口前 50 大城市 + 香港、澳门 + 全球 20 大标志性国际城市，共 72 座 3D 微缩城市**。

## 特性亮点

- **72 座标志性微缩城市地标**：
  - **中国 52 城**（大陆前 50 人口大城 + 港澳）：上海、北京、深圳、广州、香港、澳门、重庆、成都、天津、武汉、东莞、杭州、西安、苏州、南京、郑州、青岛、济南、合肥、沈阳、长春、长沙、哈尔滨、佛山、昆明、大连、宁波、福州、无锡、石家庄、南宁、厦门、太原、南昌、贵阳、温州、常州、徐州、泉州、兰州、乌鲁木齐、南通、烟台、唐山、临沂、洛阳、珠海、惠州、中山、绍兴、呼和浩特、海口。
  - **国际 20 城**：东京、首尔、新加坡、纽约、洛杉矶、旧金山、伦敦、巴黎、悉尼、迪拜、罗马、巴塞罗那、阿姆斯特丹、柏林、苏黎世、曼谷、多伦多、芝加哥、伊斯坦布尔、里约热内卢。
- **全球多时区真实 24 小时逐小时实景天气**：按每座城市真实当地时区接入 Open-Meteo 实时天气与逐小时预报，切换纽约、伦敦、巴黎、东京、悉尼时自动呈现当地实时日出、正午或霓虹夜景，并实时驱动阴晴雾霭、阵雨涟漪、雷暴闪电、3D 飘雪、行人弹伞与城市灯光秀。
- **极简天气产品界面**：支持「全部 72 / 中国 52 / 国际 20」地区筛选与中英文搜索、地理位置就近匹配与 5 城 LRU 显存回收。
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
