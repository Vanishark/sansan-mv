# 夏日残影 · 燦々 / Afterglow

用 Python、OpenGL 和 FFmpeg 制作的日中双语文字 MV。
以下内容，包括整个工程文件，都是GPT-6.3 Astra生成的。

![MV 间奏中的黄昏道口](docs/crossing.jpg)

**195.1 秒 · 1920 × 1080 · 60 fps · 11,706 帧**  
全片有 493 个非标点字符事件、16 种文字动效和 67 个镜头。场景和字形在本地绘制，无需 Adobe 软件或联网生成素材。

## 在 Windows 上跑起来

### 1. 安装环境

在项目根目录打开 PowerShell。已测试 Python 3.11.4、OpenGL 3.3 和 FFmpeg。显卡需支持至少 8192 × 8192 的纹理。导出视频需要 `ffmpeg`，视频校验还需要 `ffprobe`。将两个程序所在目录加入 PATH。

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

若 PowerShell 禁止激活脚本，可将后续命令中的 `python` 换成 `.\.venv\Scripts\python.exe`。

工程从 Windows 系统字体目录读取以下文件。在 PowerShell 中运行这段检查，输出的文件名就是需要补齐的字体。

```powershell
$fonts = @(
  'NotoSerifJP-VF.ttf', 'NotoSansJP-VF.ttf', 'NotoSansSC-VF.ttf',
  'UDDigiKyokashoN-R.ttc', 'UDDigiKyokashoN-B.ttc', 'BIZ-UDGothicB.ttc',
  'arialbd.ttf', 'timesi.ttf'
)
$fonts | Where-Object { -not (Test-Path -LiteralPath (Join-Path "$env:WINDIR\Fonts" $_)) }
```

### 2. 准备文字

**完整包直接跳到第 3 步。** 公开版运行以下命令，将 [示例文本](lyrics.example.tsv) 写入本地时间轴。

```powershell
python prepare.py
```

要换成自己的文本，复制 `lyrics.example.tsv` 为 `lyrics.tsv`，保留 52 行，每行用一个 Tab 分隔日文和简体中文。每行的日文字符数需匹配示例，导入时忽略空白，模板会自动补上 `「`、`」` 和 `、`。中文按整句显示。导入器会报告行号和所需字数。

```powershell
python prepare.py lyrics.tsv
```

已有时间轴时导入器会停止。先备份 `timeline/glyphs.json`，确认可以覆盖再追加 `--replace`。导入器只填入文字，保留逐字时刻和位置，不生成读音。若已有完整 V2 时间轴，直接将它放在 `timeline/glyphs.json` 即可。

### 3. 先渲染一张图

这一步不需要音频。先检查字体与调度，再查看 44.95 秒的四连音构图。

```powershell
python verify.py --timeline
python render.py --still 44.95 --out output/frame.png
```

运行 `python inspect_frames.py` 可在 `checks/` 生成多张分镜拼图。

### 4. 导出视频

将自备的对应录音放在 `assets/song.mp3`。原工程使用 48 kHz 立体声 MP3，解码长度 195.100 秒，保留开头约 0.56 秒静音。若字幕全程提前或滞后，先检查源音频的起始位置。

```powershell
ffmpeg -version
ffprobe -version
Get-FileHash -Algorithm SHA256 -LiteralPath assets/song.mp3
python render.py --start 43 --end 46 --width 960 --cpu --out output/test.mp4
python render.py --cpu
```

输出为 `output/燦々 - Afterglow V2.mp4`。支持 NVIDIA NVENC 时可去掉 `--cpu` 加速编码。两种编码方式都使用 OpenGL 绘图。输出重名时会覆盖，试改请指定新的 `--out`。

## 调整与校验

| 文件 | 用途 |
| --- | --- |
| [timeline/layout.json](timeline/layout.json) | 公开版的逐字位置、时间和动效模板 |
| `timeline/glyphs.json` | 本地实际渲染数据。调整单字入场可改 `at` 和前一字的 `until` |
| [timeline/scenes.json](timeline/scenes.json) | 镜头起点、色板、太阳位置和运镜方向 |
| [timeline/beats.json](timeline/beats.json) | 鼓点和瞬态时间，重渲染时可直接使用 |
| [src/movie.py](src/movie.py) | 文字动画、间奏、片头与段落切换 |
| [src/sky.glsl](src/sky.glsl) · [src/ink.glsl](src/ink.glsl) | 背景光照和字形效果 |

[编辑指南](docs/editing.md) 列出全部效果、字段和三个预览片段的渲染命令。生成三个预览和全曲后运行 `python verify.py`，检查编码规格、帧数和每段视频中 17 处音频对齐情况。

这套时间轴专为《燦々》编排。换歌时还需改动 `render.py` 的时长与元数据、`src/movie.py` 的人声区间和转场、节拍分析参数以及对应校验条件。

## 作品信息与发布

演唱 Afterglow，词曲 じん，编曲 廣澤優也（HANO）。可查看[官方曲目介绍](https://bang-dream.com/discographies/3499/)和[日文歌词核对页](https://www.uta-net.com/song/352454/)。

版权原因，项目的 `.gitignore` 已排除本地音频、歌词时间轴、视频、字体和检查文件。
