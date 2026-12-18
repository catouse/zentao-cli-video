# ZenTao CLI · 湖畔小镇

这支像素动画用一座湖畔小镇的建造过程，演示项目负责人如何通过 AI 助手查询禅道任务、读取施工图并同步验收结果。全片 55.8 秒，60 fps。横竖版共用对话和配乐，各自设计了镜头、帆船航线和文字布局。

https://github.com/user-attachments/assets/8675cfe1-8fd3-4c1b-9cbb-1c826f095612

<details>
<summary>观看竖版</summary>

https://github.com/user-attachments/assets/d18897b9-5267-4aaa-9db8-293a0e438d65

</details>

| 画幅 | 成片 | 封面 | 单独导出 |
| --- | --- | --- | --- |
| 横版 1920 × 1080 | [MP4](promo/ZenTao-CLI.mp4) | [PNG](promo/ZenTao-CLI-cover.png) | `sh build.sh landscape` |
| 竖版 1080 × 1920 | [MP4](promo/ZenTao-CLI-vertical.mp4) | [PNG](promo/ZenTao-CLI-vertical-cover.png) | `sh build.sh portrait` |

[配乐《湖畔起风了》](promo/ZenTao-CLI-8bit.m4a) · [小镇建设过程](promo/ZenTao-CLI-progress.png) · [分镜与制作说明](docs/production.md)

两支 MP4 由 Git LFS 管理。如果克隆后拿到的是指针文件，安装 Git LFS 后在仓库内运行 `git lfs pull`。重新渲染只需要源码和素材。

## 重新渲染

准备 Python 3.12 和支持 `libx264`、`aac`、`h264_metadata` 的 FFmpeg，在仓库根目录运行以下命令。

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
sh build.sh
```

默认导出两个画幅。每次运行都会新建 `build/render.XXXXXXXX/`，终端首行会打印实际路径。`ZenTao-CLI` 开头的文件是成片、封面和独立配乐。原有的 [promo/](promo/) 文件保持不变。

## 修改影片

- [src/timing.py](src/timing.py) 定义对话、任务和关键时间点。[src/film.py](src/film.py) 与 [src/portrait.py](src/portrait.py) 分别组织横竖版画面。
- [src/music.py](src/music.py) 合成配乐和音效。[src/render.py](src/render.py) 逐帧绘制并编码画面，[scripts/mux.sh](scripts/mux.sh) 合并音视频。
- [assets/art/](assets/art/) 和 [assets/fonts/](assets/fonts/) 保存图像、字体和对应的许可文件。改写中文对白时，请留意[字体子集的字符范围](docs/production.md#修改内容)。

片中需求和任务均为虚构示例。渲染过程完全离线，无需连接禅道。
