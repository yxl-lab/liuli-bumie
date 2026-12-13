# 琉璃不灭 · Blender 开放工程

南京大报恩寺琉璃塔｜150 秒｜3840 × 2160｜24 fps

## 打开场景

[下载含 .blend 的完整工程包](https://github.com/yxl-lab/liuli-bumie/releases/download/v8.0.0/liuli-blender-v8.zip)。完整解压，保留文件夹的相对位置。用 Blender 5.3.1 打开 `blender/琉璃不灭.blend`。直接查看和编辑模型、灯光与摄影机，无需安装外部插件。编辑前建议另存工作副本。

| 场景 | Blender 帧号 | 主要内容 |
|---|---|---|
| 00 剪辑母版 | 1–3600 | 切换至视频序列编辑器，可查看四段场景、片名、字幕、旁白和环境声 |
| 01 博物馆 | 1–360 | 象纹琉璃、展灯与玻璃 |
| 02 金陵作坊 | 361–840 | 窑火、釉料、工匠骨架与手部形变 |
| 03–04 长干里 | 841–3336 | 门券、九层塔、风铎、树木、河道和灯火 |
| 05 今日 | 3241–3600 | 钢架、玻璃幕墙、内筒与当代城市 |

画面时间从零开始，程序帧号加一对应 Blender 时间线。日檐从第 1921 帧开始，夜檐从第 2353 帧开始。第 2617 帧至片尾沿同一条轨迹后退。第 3241–3336 帧为古今叠化的 96 帧，改动机位时请同步调整两场的主相机。场景 05 另有「镜头 B · 玻璃幕墙检视」，可在副本中将其设为活动镜头，查看第 3241–3528 帧。

## 从仓库重建

Git 仓库的 production 目录含脚本、烘焙前的几何数据、HDR 环境、配音和字幕。若已下载工程包，请直接使用其中的工程。若只克隆了源码，可在 production 下执行 `bash scripts/rebuild.sh`。构建结束时会打印一个新的工程文件路径。完整保留构建副本的目录结构，或把生成的 .blend 复制到本目录下新建的 blender 文件夹，和 assets 同级。

## 复拍正片

Blender 原生 Cycles 能单独检查模型和构图。电影使用 Blender 求值的几何、变形与相机轨迹，再以 Apple Metal 计算玻璃、光影、景深和调色。水面使用 Cycles 烘焙的 600 帧微波法线。F12 的结果与电影存在差异。自定义 Cycles 节点不会自动转译为电影材质。

复拍环境为 Apple Silicon、macOS、Blender 5.3.1、Xcode Command Line Tools、Python 3.11 或以上，以及支持 VideoToolbox 的 FFmpeg。推荐使用非系统 Python 和独立虚拟环境。在本目录副本内运行以下命令。可用 B、FF 环境变量指定 Blender 和 FFmpeg 路径。下列命令会重建缓存并覆盖同名输出。

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r scripts/dependencies.txt
source env.sh
"$B" -b --disable-autoexec blender/琉璃不灭.blend --python-exit-code 1 -P scripts/portable.py
bash scripts/recapture.sh
```

完成后，deliverables 下有画内字幕版和可选字幕版，音轨一为普通话混音，音轨二为环境声。全片复拍会写入大体积缓存和中间影片。可传入另存的 .blend 路径，例如 `bash scripts/recapture.sh blender/my-cut.blend`。FFmpeg 需支持 h264_videotoolbox、xfade、overlay 及 mov_text。校验入口为 `python3 scripts/verify.py`、`python3 scripts/verify_clean.py` 和 `python3 scripts/audio_check.py`。

## 进一步编辑

- 在同一副本运行 `bash scripts/rebuild.sh` 可以从程序化建模脚本和配套数据另建一份 .blend，路径打印在最后一行。该过程不会包含手工改模结果。
- scripts/develop8.py 按 scripts/base7 和 glass8、canopy8、figure8 等模块重新生成 Metal 源码。若要持久修改着色逻辑，需编辑相应源模块。
- 完成复拍后可用 `bash scripts/inspect8.sh` 单拍幕墙，或运行 `python3 scripts/cadence8.py` 生成 24 与 60 fps 的日檐小样。后者需要支持写时复制的本地 APFS 卷。
- 第 894 帧右手指甲与砖缘约有 2.21 毫米的局部交叠，主机位下被遮挡。另拍反打时，可在工程副本中生成带五帧指尖避让的备选工程。

```bash
"$B" -b --disable-autoexec blender/琉璃不灭.blend --python-exit-code 1 -P scripts/clearance8.py -- --save-copy
```

见[旁白换录](dubbing/README.md)和[署名与许可](CREDITS.md)。自有代码采用 MIT，作品中作者有权授权的原创素材采用 CC BY 4.0，第三方素材各自保留原有许可。
