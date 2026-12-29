# Gugong Four Seasons

A 116-second FPV flight through Beijing’s Forbidden City. The camera enters through the Meridian Gate, crosses the Inner Golden Water Bridges, rises toward the ceiling of the Hall of Supreme Harmony, and follows the autumn light into the Inner Court. Snow and lantern light close the flight.

[中文首页](../README.md) · [Releases](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons/releases) · [Download index](DOWNLOADS.md) · [Shot list](tables/分镜表.csv) · [Gallery](gallery) · [Attribution](../ASSETS.md)

![Sunset over the palace](gallery/暮色·宫墙晚霞.png)

## Open the project

- **Watch the film.** Choose `gugong-1080p60.mp4` or `gugong-silent-1080p60.mp4` from the release. Both use the same H.264 video stream, 1920 × 1080 at 60 fps.
- **Explore the scene.** Download `gugong-complete.zip` (2.10 GB). Preserve the entire folder tree, including the Chinese filenames, and open `outputs/宫阙四时/宫阙四时_总装.blend` in Blender 5.2 LTS. The package includes the two movies, the Cycles master scene, 11 shots, 10 linked libraries, four interior scenes, six sky maps and two offline HTML viewers.
- **Visit the interiors.** In `殿内细览`, open one of the four Blender scenes and select frames 1, 2 and 3 to switch viewpoints. The animated interior flight is in `分镜/04_金殿仰观.blend`.
- **Get the full production tree.** Use the commands below. Git contains the scripts, tables and previews. Release assets include all six input models, 20 intermediate Blender files, cover studies, audio, lighting, test renders, video previews and all 6,960 source PNGs.

```sh
git clone https://github.com/albertgrinsticx2n/Gugong-Four-Seasons.git
cd Gugong-Four-Seasons
python tools/download.py --all
python tools/download.py --verify --all
```

The downloader needs only Python 3.11+ and the standard library. Plan for 30 GB of free space. Installation transfers about 24.31 GB and checks SHA-256 hashes before placing files. Existing edits are preserved. Re-run an interrupted transfer to resume where possible. Use `--list` or `--plan --all` to inspect the catalog without downloading. To install only the master project, use `python tools/download.py project`. For a short range, use `python tools/download.py --frames 2129:2131`. Each source archive covers 120 frames.

To check the master scene without rendering, run this from the checkout after installing the `project` group.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P tools/check_blender.py -- --scope main
```

The [production guide](REPRODUCE.md) describes the Windows and Python 3.12 workflow, NVIDIA OptiX rendering, sound mix, encoding and validation. The [per-shot table](tables/成片渲染参数.csv) distinguishes the final sample counts from the saved scene defaults.

## Scale and credits

One Blender unit is one metre. The model combines source geometry, architectural references and artistic reconstruction. Some interiors, distant buildings, seasonal vegetation and lighting are interpretive. The project is an independent animation with no claim to survey accuracy or institutional endorsement. See the [architectural sources](SCENE.md).

Code uses the [MIT License](../LICENSE). Project-owned models, video, audio, covers, documentation and production data use [CC BY 4.0](../ASSETS.md). Credit **Gugong Four Seasons by albertgrinsticx2n and contributors**, link to [the repository](https://github.com/albertgrinsticx2n/Gugong-Four-Seasons) and [the license](https://creativecommons.org/licenses/by/4.0/), and indicate your changes. Poly Haven HDRIs retain their CC0 terms. Third-party materials retain their original licenses.
