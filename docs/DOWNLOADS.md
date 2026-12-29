# 《宫阙四时》分包下载

[v1.0.0 版本页](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/tag/v1.0.0) · [所有包的 SHA-256](../SHA256SUMS.txt) · [逐文件索引](../tools/assets.json) · [复现说明](REPRODUCE.md) · [授权](../ASSETS.md)

## 工程、影片与源文件

直接打开场景只需下载第一项，解压后保留完整的目录层级。已包含有声和无声两版影片。六份源模型可以从三个 `models-*.zip` 中单独取回。制作版本和试剪素材用于追溯过程，部分中间场景需要主工程提供链接库。

下表的组名可用于下载脚本，例如从仓库根目录运行 `python tools/download.py originals audio`。使用 `python tools/download.py --all` 可以一次还原全部内容，包含下方 58 包逐帧图像。下载工具需要 Python 3.11 或更高版本，使用标准库。

| 直接下载 | 组名 | 大小 | 包含内容 |
| --- | --- | ---: | --- |
| [gugong-complete.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/gugong-complete.zip) | `project` | 2,099.20 MB | 可直接打开的工程、两个版本的成片、离线导览和说明 |
| [gugong-1080p60.mp4](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/gugong-1080p60.mp4) | `film` | 478.52 MB | 有声成片，含音乐与环境声 |
| [gugong-silent-1080p60.mp4](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/gugong-silent-1080p60.mp4) | `silent` | 473.91 MB | 无声成片，与有声版共用同一视频流 |
| [covers.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/covers.zip) | `covers` | 5.07 MB | 《霞映金阙》横版 4∶3 与《雪夜宫灯》竖版 3∶4 |
| [models-base.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/models-base.zip) | `originals` | 467.42 MB | 春景总模型 Gugong-Spring-03 |
| [models-east-west.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/models-east-west.zip) | `originals` | 264.94 MB | 东六宫、西六宫的源模型 |
| [models-three-halls.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/models-three-halls.zip) | `originals` | 292.31 MB | 太和殿、中和殿、保和殿的源模型 |
| [audio-sources.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/audio-sources.zip) | `audio` | 76.61 MB | 三条 WAV 素材和成片混音，48 kHz |
| [lighting-4k.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/lighting-4k.zip) | `lighting` | 199.78 MB | 制作期的十幅 4K HDR，含成片使用的六幅 |
| [construction-libraries.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/construction-libraries.zip) | `construction` | 851.86 MB | 清理阶段的构件库、城门原始版本 |
| [construction-stages.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/construction-stages.zip) | `construction` | 473.77 MB | 内檐、器物、城门和音轨检查场景的中间版本 |
| [cover-studies.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/cover-studies.zip) | `art` | 9.98 MB | 封面参考场景、俯瞰渲染图与两张候选稿 |
| [render-studies.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/render-studies.zip) | `tests` | 476.00 MB | 试渲图、调光、镜头衔接和细览检查图 |
| [edit-previews.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/edit-previews.zip) | `tests` | 303.96 MB | 六段试剪和封装检查视频 |

手动解压 ZIP 时，以仓库根目录作为解压位置。`covers.zip` 内直接放了两张图片，解压到 `outputs/宫阙四时_封面/` 即可。两个单独的 MP4 可以直接播放。

## 逐帧图像

共 6,960 张 PNG，1920 × 1080，画面编号从 1 开始。每包正好 120 帧，即两秒。总下载量约 18.78 GB。每包可以独立解压，文件落在 `work/footage/raw/`。跨越镜段的包会同时列出两个镜段名。

提取第 3162 至 3164 帧，可运行 `python tools/download.py --frames 3162:3164`。工具只获取覆盖该区间的包，只写入请求的帧。用 `--keep` 保留下载的 ZIP，便于随后从同一包中提取其他帧。

| 帧号（两端都包含） | 对应镜段 | 文件 | 大小 |
| ---: | --- | --- | ---: |
| 1–120 | 春明午门 | [frames-00001-00120.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-00001-00120.zip) | 389.29 MB |
| 121–240 | 春明午门 | [frames-00121-00240.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-00121-00240.zip) | 300.17 MB |
| 241–360 | 春明午门 | [frames-00241-00360.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-00241-00360.zip) | 295.46 MB |
| 361–480 | 春明午门 | [frames-00361-00480.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-00361-00480.zip) | 304.62 MB |
| 481–600 | 春明午门 | [frames-00481-00600.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-00481-00600.zip) | 313.53 MB |
| 601–720 | 春明午门 | [frames-00601-00720.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-00601-00720.zip) | 255.86 MB |
| 721–840 | 春明午门、金水晴虹 | [frames-00721-00840.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-00721-00840.zip) | 250.04 MB |
| 841–960 | 金水晴虹 | [frames-00841-00960.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-00841-00960.zip) | 293.78 MB |
| 961–1080 | 金水晴虹 | [frames-00961-01080.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-00961-01080.zip) | 283.59 MB |
| 1081–1200 | 金水晴虹 | [frames-01081-01200.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-01081-01200.zip) | 307.28 MB |
| 1201–1320 | 金水晴虹 | [frames-01201-01320.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-01201-01320.zip) | 318.95 MB |
| 1321–1440 | 金水晴虹、太和丹陛 | [frames-01321-01440.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-01321-01440.zip) | 265.56 MB |
| 1441–1560 | 太和丹陛 | [frames-01441-01560.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-01441-01560.zip) | 284.43 MB |
| 1561–1680 | 太和丹陛 | [frames-01561-01680.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-01561-01680.zip) | 320.12 MB |
| 1681–1800 | 太和丹陛 | [frames-01681-01800.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-01681-01800.zip) | 315.22 MB |
| 1801–1920 | 太和丹陛 | [frames-01801-01920.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-01801-01920.zip) | 288.59 MB |
| 1921–2040 | 太和丹陛 | [frames-01921-02040.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-01921-02040.zip) | 332.02 MB |
| 2041–2160 | 太和丹陛、金殿仰观 | [frames-02041-02160.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-02041-02160.zip) | 343.81 MB |
| 2161–2280 | 金殿仰观 | [frames-02161-02280.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-02161-02280.zip) | 350.93 MB |
| 2281–2400 | 金殿仰观 | [frames-02281-02400.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-02281-02400.zip) | 362.72 MB |
| 2401–2520 | 金殿仰观 | [frames-02401-02520.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-02401-02520.zip) | 361.77 MB |
| 2521–2640 | 金殿仰观 | [frames-02521-02640.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-02521-02640.zip) | 364.43 MB |
| 2641–2760 | 金殿仰观 | [frames-02641-02760.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-02641-02760.zip) | 447.30 MB |
| 2761–2880 | 金殿仰观、三殿秋声 | [frames-02761-02880.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-02761-02880.zip) | 434.25 MB |
| 2881–3000 | 三殿秋声 | [frames-02881-03000.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-02881-03000.zip) | 343.75 MB |
| 3001–3120 | 三殿秋声 | [frames-03001-03120.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-03001-03120.zip) | 280.28 MB |
| 3121–3240 | 三殿秋声 | [frames-03121-03240.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-03121-03240.zip) | 308.62 MB |
| 3241–3360 | 三殿秋声 | [frames-03241-03360.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-03241-03360.zip) | 298.33 MB |
| 3361–3480 | 三殿秋声 | [frames-03361-03480.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-03361-03480.zip) | 320.39 MB |
| 3481–3600 | 三殿秋声 | [frames-03481-03600.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-03481-03600.zip) | 370.11 MB |
| 3601–3720 | 三殿秋声、凌空入苑 | [frames-03601-03720.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-03601-03720.zip) | 312.63 MB |
| 3721–3840 | 凌空入苑 | [frames-03721-03840.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-03721-03840.zip) | 339.58 MB |
| 3841–3960 | 凌空入苑 | [frames-03841-03960.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-03841-03960.zip) | 371.88 MB |
| 3961–4080 | 凌空入苑 | [frames-03961-04080.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-03961-04080.zip) | 369.15 MB |
| 4081–4200 | 凌空入苑、长街银杏 | [frames-04081-04200.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-04081-04200.zip) | 293.94 MB |
| 4201–4320 | 长街银杏 | [frames-04201-04320.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-04201-04320.zip) | 268.92 MB |
| 4321–4440 | 长街银杏 | [frames-04321-04440.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-04321-04440.zip) | 282.78 MB |
| 4441–4560 | 长街银杏、霞染金阙 | [frames-04441-04560.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-04441-04560.zip) | 347.17 MB |
| 4561–4680 | 霞染金阙 | [frames-04561-04680.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-04561-04680.zip) | 363.79 MB |
| 4681–4800 | 霞染金阙 | [frames-04681-04800.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-04681-04800.zip) | 343.29 MB |
| 4801–4920 | 霞染金阙 | [frames-04801-04920.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-04801-04920.zip) | 285.06 MB |
| 4921–5040 | 霞染金阙 | [frames-04921-05040.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-04921-05040.zip) | 287.93 MB |
| 5041–5160 | 霞染金阙 | [frames-05041-05160.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-05041-05160.zip) | 300.75 MB |
| 5161–5280 | 霞染金阙 | [frames-05161-05280.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-05161-05280.zip) | 334.29 MB |
| 5281–5400 | 霞染金阙 | [frames-05281-05400.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-05281-05400.zip) | 391.81 MB |
| 5401–5520 | 霞染金阙 | [frames-05401-05520.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-05401-05520.zip) | 333.65 MB |
| 5521–5640 | 霞染金阙、庭院初雪 | [frames-05521-05640.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-05521-05640.zip) | 303.02 MB |
| 5641–5760 | 庭院初雪 | [frames-05641-05760.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-05641-05760.zip) | 333.66 MB |
| 5761–5880 | 庭院初雪 | [frames-05761-05880.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-05761-05880.zip) | 314.05 MB |
| 5881–6000 | 庭院初雪 | [frames-05881-06000.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-05881-06000.zip) | 300.88 MB |
| 6001–6120 | 庭院初雪、灯照西苑 | [frames-06001-06120.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-06001-06120.zip) | 300.32 MB |
| 6121–6240 | 灯照西苑 | [frames-06121-06240.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-06121-06240.zip) | 342.26 MB |
| 6241–6360 | 灯照西苑 | [frames-06241-06360.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-06241-06360.zip) | 343.25 MB |
| 6361–6480 | 灯照西苑 | [frames-06361-06480.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-06361-06480.zip) | 332.27 MB |
| 6481–6600 | 灯照西苑、万家灯火 | [frames-06481-06600.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-06481-06600.zip) | 326.39 MB |
| 6601–6720 | 万家灯火 | [frames-06601-06720.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-06601-06720.zip) | 321.42 MB |
| 6721–6840 | 万家灯火 | [frames-06721-06840.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-06721-06840.zip) | 321.83 MB |
| 6841–6960 | 万家灯火 | [frames-06841-06960.zip](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/frames-06841-06960.zip) | 313.48 MB |

## 校验与离线安装

`SHA256SUMS.txt` 列出所有 72 个内容包的摘要。`tools/assets.json` 列出包内各文件的路径、大小和 SHA-256。两份清单也放在版本页，可单独下载 [SHA256SUMS.txt](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/SHA256SUMS.txt) 和 [assets.json](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/assets.json)。

如果已经手工下载了所有包，保留文件名并放在同一目录，运行下面两条命令。可把 `./downloads` 换成自己的存放目录。

```sh
python tools/download.py --all --offline --cache ./downloads
python tools/download.py --all --verify
```

工具校验每个新下载的包和解出的每个文件。相同文件会跳过，发现本地改动时会停止并保留原文件。可用 `--dest` 指定空目录来获取独立副本。
