# 复现《宫阙四时》

[制作与建筑依据](SCENE.md) · [下载索引](DOWNLOADS.md) · [分镜表](tables/分镜表.csv) · [成片渲染参数](tables/成片渲染参数.csv) · [授权](../ASSETS.md)

## 先选一个入口

| 想做的事 | 需要的文件 | 从哪里开始 |
| --- | --- | --- |
| 播放影片或重新剪辑 | `film` 或 `silent` | 直接使用 MP4，原声素材见 `audio` |
| 在 Blender 里检查建筑与运镜 | `project` | `outputs/宫阙四时/宫阙四时_总装.blend` |
| 看殿内构造和陈设 | `project` | `殿内细览/细览.html` 和四个内檐工程 |
| 修改城门、殿堂或植物 | `project` | 在 `构件库` 编辑链接源，在分镜中重新载入 |
| 对照装配前后的模型 | `project originals construction` | `originals/`、`work/cleanlibs/`、`work/inner/` |
| 复用镜头或核查穿越间距 | 仓库内的表格与数据 | `docs/tables/相机轨迹.csv`、`work/flight.npy`、`work/collision/` |
| 重新混音 | `audio` 加制作依赖 | `work/mixfilm.py` |
| 重封装成片或核对全部帧 | `--all` 加制作依赖 | `work/footage/raw/`、`work/sourceaudit.py` |
| 修改两张封面 | `covers art project` | [封面创作记录](../outputs/宫阙四时_封面/封面提示词.md)、`cover-study/` |

## 获取文件

可从 [GitHub 版本页](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases) 手工下载。打开 Blender 只需解压 `gugong-complete.zip`，请保留中文文件名和目录层级。工程通过相对路径引用构件库和天光，复制单个总装文件会丢失这些依赖。

如需脚本和全部制作文件，在仓库根目录使用 Python 3.11 或更新版本。下载工具本身只用标准库。`--list` 与 `--plan` 不联网。

```sh
git clone https://github.com/albertgrinsticx2n/Gugong-Four-Seasons.git
cd Gugong-Four-Seasons
python tools/download.py --list
python tools/download.py --plan --all
python tools/download.py --all
python tools/download.py --verify --all
```

下载量约 24.31 GB，解压后的 7,861 个文件约占 24.31 GB，建议至少留出 30 GB 可用空间。默认每个包安装成功后会移除本次新下载的压缩包。`--keep` 会保留它们，需要额外空间。两个单独的 MP4 已包含在主工程包中，`--all` 会自动跳过这两次重复传输。初次下载中断后可重试同一命令，服务器支持范围请求时可从 `.part` 文件接续。如果临时下载文件的长度异常或 SHA-256 不符，工具会保留一份带 `.corrupt` 后缀的副本并尝试重新下载。对已有的完整缓存包，若校验失败，请先把相应文件移出缓存目录再重试。

只取特定资料时，运行对应的一行即可。`--frames` 两端都包含，帧号从 1 到 6960，每个 ZIP 跨 120 帧。

```sh
python tools/download.py project
python tools/download.py originals construction
python tools/download.py audio lighting
python tools/download.py covers art
python tools/download.py tests
python tools/download.py --frames 3162:3164
python tools/download.py --verify --frames 3162:3164
```

工具会保留不同于发布版的本地文件并报告冲突。使用 `--dest ./separate-copy` 可以另建副本。制作脚本默认从当前代码所在的工程树读取内容，若需运行制作脚本，建议为编辑单独克隆仓库，再在克隆目录内恢复资产。

## 验证 Blender 文件

正式工程在 Blender 5.2 LTS 制作。使用带有 `blender` 命令的终端，从仓库根目录执行下列命令。若可执行文件没有加入 PATH，请换成实际路径。检查器会禁用自动脚本执行，逐个打开文件，不出图也不保存场景。

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P tools/check_blender.py -- --scope main shots gallery libraries
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P tools/check_blender.py -- --scope originals covers
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P tools/check_blender.py -- --scope construction
```

第一条检查 `project` 提供的 26 个文件，第二条需要 `originals`、`art` 和 `project`，第三条检查 `construction` 中的 20 个制作中间版，建议与 `project` 一同安装。低内存机器可按 `--scope shots` 或 `--scope gallery` 分组执行。验证包括链接、镜头关键帧、焦距、时间范围、混音和内檐机位，具体项目随文件类型而定。三条命令合计检查 53 个 Blender 文件。`work/checks/audio_check.blend` 用于验证音轨，场景没有几何物体。

## 重走制作流程

浏览已完成的场景无需额外 Python 软件包。复核逐帧图像、混音和编码的参考环境是 Windows、CPython 3.12、Blender 5.2 LTS。先单独创建环境。下面使用 PowerShell，其他系统可改用相应的虚拟环境激活命令。

```powershell
$env:PYTHONUTF8 = '1'
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Set-Location work
```

下面的命令均在 `work/` 下运行。制作程序会更新报告、混音、图表或视频，请先保存自己的修改。`python ../tools/download.py --verify --all` 适合在制作前复核原始发布版。不要给 Python 传入 `-O`，部分制作检查使用了断言。

| 可选环境变量 | 用途 |
| --- | --- |
| `GUGONG_SOURCE_DIR` | 改用另一个包含六个源模型的目录，默认在仓库的 `originals/` |
| `GUGONG_BLENDER` | 制作队列调用的 Blender 可执行文件路径 |
| `GUGONG_FFMPEG` | FFmpeg 可执行文件路径，默认依次查找 PATH 和 imageio-ffmpeg |
| `GUGONG_FONT` | 重做匾额、铭文等时使用的本地中文字体 |
| `GUGONG_CHROME` | 检查离线网页时使用的 Chromium 或 Chrome 可执行文件 |

### 源文件与静帧

```sh
python sourceaudit.py locked originals 6960
python dataset.py
python selected.py index
```

第一行检查 28 个工程和天光文件、混音、轨迹、采样设置、六份源模型与全部原始 PNG。它会按镜段检查帧号、采样数及图像数据摘要。后两行根据已有数据生成轨迹、基址、距离和剧照索引。`dataset.py` 使用已保存的碰撞检查记录。移动建筑或镜头后，要通过 `clearance.py` 和 `dynamiccheck.py` 重新计算对应数据。

### 混音、影片与导览

```sh
python mixfilm.py
python releaseaudit.py
```

第一行从三份原始 WAV 重建双声道混音。第二行完整解码两版成片，并把有声版画面与原始序列作逐帧比较，记录 SSIM、PSNR、响度、峰值和近黑段。FFmpeg 需要包含这些滤镜。若要从现有原始帧重新编码，在工作副本中执行以下命令，输出会更新到 `outputs/宫阙四时/`。

```sh
python longrun.py master
python releaseaudit.py
python atlas.py
python exhibit.py
python certificate.py
```

`atlas.py` 和 `exhibit.py` 分别生成飞行导览与殿内细览。可选的 `python webproof.py release` 还需 Node.js、Playwright 及可用的 Chromium 浏览器。它通过本地测试页检查交互。播放导览中的影片需要支持 H.264 的浏览器。

### 重新渲染

成片由 11 个分镜按绝对帧号衔接，检查相机运动时可直接使用总装。出图时建议按 [成片渲染参数](tables/成片渲染参数.csv) 选择分镜对应的采样数。表格同时保留了工程初设值。原制作队列 `expose.py` 使用 NVIDIA OptiX 设备与 GPU 合成。其他硬件可在 Blender 中另选可用的 Cycles 设备与降噪器。

`sourceaudit.py` 和 `selected.py index` 核对发布版的图像与制作记录。只需补回原图时，从仓库根目录执行 `python tools/download.py --frames 3163`，把帧号换成所需编号即可。重新渲染的记录写入 `run-local-*.jsonl`，不会改动原始 `run-*.jsonl`。

已有全部 PNG 时可直接编码。需要渲染缺失帧时，在工作副本中运行 `python longrun.py footage`。它会按 `sample_choices.json` 及默认设置处理未完成区间。`python longrun.py` 不带参数时还会执行衔接检查和编码，可能耗时很长。渲染器、硬件、字体与编解码器版本的变化都会影响再次生成的文件。发布包的哈希值用于核验下载副本。

## 源码地图

| 制作环节 | 入口文件 |
| --- | --- |
| 工程坐标、位移、分镜取舍 | [job.py](../work/job.py)、[shotdefs.py](../work/shotdefs.py) |
| 原件清理、城台与建筑补建 | [parts.py](../work/parts.py)、[architecture.py](../work/architecture.py)、[gates.py](../work/gates.py)、[make_city.py](../work/make_city.py) |
| 内檐、钟漏、穹顶与屏心 | [innercourt.py](../work/innercourt.py)、[precision_time.py](../work/precision_time.py)、[waterclock.py](../work/waterclock.py)、[rooms.py](../work/rooms.py) |
| 四季、灯彩、天光 | [atmosphere.py](../work/atmosphere.py)、[arbor.py](../work/arbor.py)、[festive.py](../work/festive.py)、[filmlight.py](../work/filmlight.py) |
| 轨迹、相机与净空 | [pathplan.py](../work/pathplan.py)、[flying.py](../work/flying.py)、[clearance.py](../work/clearance.py)、[dynamiccheck.py](../work/dynamiccheck.py) |
| 装配、检查与出图 | [assembly.py](../work/assembly.py)、[verifyassembly.py](../work/verifyassembly.py)、[expose.py](../work/expose.py)、[production.py](../work/production.py) |
| 混音、封装与核验 | [mixfilm.py](../work/mixfilm.py)、[deliver.py](../work/deliver.py)、[releaseaudit.py](../work/releaseaudit.py) |
| 离线导览与封面参考 | [atlas.py](../work/atlas.py)、[exhibit.py](../work/exhibit.py)、[scene-cover.py](../cover-study/scene-cover.py) |

制作脚本保留了各阶段的独立入口。部分脚本要求先存在上一步编辑过的场景，完整的制作状态和正式工程均在发布包内。公开副本清理了机器目录与部分图片元数据，保留画面、相机数据和音频。自动生成的运行日志、试听切片、缓存、重复解压副本、私有服务记录、系统程序、字体和第三方资料页未随工程分发。参考来源见 [制作与建筑依据](SCENE.md)。
