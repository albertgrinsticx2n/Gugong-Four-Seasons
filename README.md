# 宫阙四时 · Gugong Four Seasons

从春晨的海棠下起飞，穿午门，掠过内金水桥，沿丹陛进入太和殿。抬头看过蟠龙藻井，再飞出殿门。越过银杏和夕阳里的琉璃瓦，雪已落在储秀宫的窗前。

[下载 Blender 主工程 · 2.10 GB](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/gugong-complete.zip)　[观看版 MP4 · 479 MB](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/gugong-1080p60.mp4)　[无声版](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/gugong-silent-1080p60.mp4)　[两张封面](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/download/v1.0.0/covers.zip)

[![宫阙四时 · 霞映金阙](outputs/宫阙四时_封面/故宫_霞映金阙_横版4x3.png)](outputs/宫阙四时_封面/故宫_霞映金阙_横版4x3.png)

**1 分 56 秒**　·　1920 × 1080　·　60 fps　·　6,960 帧　·　约 1,984 米　·　Blender 5.2 LTS / Cycles

[竖版封面《雪夜宫灯》](outputs/宫阙四时_封面/故宫_雪夜宫灯_竖版3x4.png) · [封面制作记录](outputs/宫阙四时_封面/封面提示词.md) · [成片剧照](docs/gallery) · [English](docs/ENGLISH.md)

## 从哪里开始

完整制作资料见 [v1.0.0 版本页](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases/tag/v1.0.0) 和 [逐包下载索引](docs/DOWNLOADS.md)。

- **直接看成片**　有声和无声两版使用相同的 H.264 视频流，适合观看或重新配音。
- **打开 Blender**　解压 `gugong-complete.zip`，保留目录结构，打开 `outputs/宫阙四时/宫阙四时_总装.blend`。包里有 11 个分镜、10 个构件库、4 个内檐工程、6 幅天光、两版影片和离线导览。
- **查看殿内**　打开 `分镜/04_金殿仰观.blend`，或在 `殿内细览` 的太和殿、中和殿、保和殿、交泰殿工程中切换第 1、2、3 帧，浏览 12 个固定机位。
- **取得全部制作资料**　Git 保存代码、参数、校验记录、表格和美术预览。大型文件放在 Releases。GitHub 的 `Download ZIP` 仅下载仓库内容。使用下方命令可将全部文件还原到同一目录。

```sh
git clone https://github.com/albertgrinsticx2n/Gugong-Four-Seasons.git
cd Gugong-Four-Seasons
python tools/download.py --all
python tools/download.py --verify --all
```

下载工具只依赖 Python 3.11 及以上版本的标准库。全量安装约 24.31 GB，建议留出 30 GB 空间。已验证的本地文件会跳过，有修改的文件会保留。按需下载可改用 `python tools/download.py project`、`python tools/download.py originals` 或 `python tools/download.py --frames 2129:2131`。

[所有下载项](docs/DOWNLOADS.md) · [复现与渲染](docs/REPRODUCE.md) · [成片校验报告](docs/VERIFICATION.md) · [文件索引](tools/assets.json) · [SHA-256 校验表](SHA256SUMS.txt)

## 沿途四时

| 春 · 海棠与红墙 | 夏 · 内金水桥 |
| --- | --- |
| ![午门前的海棠](docs/gallery/春·海棠与红墙.png) | ![夏日内金水桥](docs/gallery/夏·内金水桥.png) |
| **秋 · 长街落叶** | **冬 · 储秀宫** |
| ![长街秋叶](docs/gallery/秋·长街落叶.png) | ![储秀宫初雪](docs/gallery/雪·储秀宫.png) |

[![雪夜的中轴](docs/gallery/夜·中轴.png)](docs/gallery/夜·中轴.png)

## 工程内容

| 内容 | 索引和入口 |
| --- | --- |
| 六份源模型、装配坐标和 392 处基址 | [装配记录](docs/tables/原件装配记录.csv) · [补建索引](docs/tables/补建索引.csv) · [建筑依据](docs/SCENE.md) |
| 11 个镜段与逐帧相机数据 | [分镜表](docs/tables/分镜表.csv) · [相机轨迹](docs/tables/相机轨迹.csv) · [成片采样](docs/tables/成片渲染参数.csv) |
| 53 个 Blender 文件，含源模型、正式工程、制作中间版与封面参考场景 | [工程依赖](docs/tables/工程依赖.csv) · [Blender 检查工具](tools/check_blender.py) |
| 6,960 张原始 PNG、试渲图、试剪与剧照 | [逐帧分包](docs/DOWNLOADS.md) · [剧照索引](docs/tables/剧照索引.csv) |
| 原始 WAV、混音、编码和离线导览 | [制作代码](work) · [源文件与复现方法](docs/REPRODUCE.md) |

工程以一米为一个 Blender 单位。补建的柱距、屋面、器物和远景含推定，四季、灯彩与雪景是为影片设计的光景。精度和适用范围见 [制作说明](docs/SCENE.md)。本项目为独立动画创作，与故宫博物院无隶属关系。

## 使用和署名

代码采用 [MIT](LICENSE)。本项目有权许可的模型、影片、封面、声音和图文采用 [CC BY 4.0](ASSETS.md)，允许商用及改编，请按许可署名、附来源与许可链接并注明改动。第三方素材保持原许可，Poly Haven 环境图采用 CC0。

> 《宫阙四时》／Gugong Four Seasons · albertgrinsticx2n 与贡献者 · [项目来源](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
