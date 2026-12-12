# 夏日残影 V2 编辑指南

请先按照 [README](../README.md) 配好环境和输入素材。全长 195.1 秒，1920 × 1080，60 fps，H.264 配 48 kHz 立体声 AAC。片名只在开场出现，吉他间奏和尾奏不排文字。中文保持固定基线。

## 重建视频

在本目录打开 PowerShell。工程按当前 Windows 环境配置，使用 Python 3.11、OpenGL 3.3、FFmpeg 和 ffprobe。默认使用 NVENC 编码，若无 NVIDIA 显卡可在渲染命令后追加 `--cpu` 使用 libx264。画面绘制仍需 OpenGL。换机可用 `python -m pip install -r requirements.txt` 安装 Python 依赖。

```powershell
python verify.py --timeline
python render.py --still 44.95 --out output/frame.png
python render.py --start 37 --end 62 --out output/preview_01.mp4
python render.py --start 73 --end 105 --out output/preview_02.mp4
python render.py --start 133 --end 168 --out output/preview_03.mp4
python render.py
python verify.py
```

命令会替换 V2 中的同名输出。试改建议使用 `--width 960 --out output/test.mp4`。没有 NVENC 时，请在四条视频导出命令末尾分别加上 `--cpu`。

## 修改字和卡点

- `timeline/glyphs.json` 保留 52 个中文显示区间。日文使用独立字符事件。每个字的 at 和 until 都是从原始音频零点开始的秒数。at 决定入场，until 控制唱音持续和重音释放，字形可以在发声结束后继续留在画面中。排版不会重设时间。
- ch 是画面文字，reading 为听辨辅助。歌词按原始录音分段慢放校准，长音和共用读音的汉字按发声走势标记，小假名和促音沿用相应音节，标点附在相邻字上。连唱中相邻字的边界存在听辨误差。改入点时同步修改前一个字的 until 及关联标点，首字和末字还须对齐该行的 start 和 end。
- x、y 为 1920 × 1080 坐标系内的落点，size 为字高参考值，angle 为弧度，stretch 控制横向比例。layout 控制构图，cut 仅用于空间分区。fx 和 font 可以在同一句内逐字更换，accent 标记强调字。rush 布局使用当前发音位置推动旧字后退。
- 字体代码 s、l 对应粗细两款 Noto Serif JP，b 是 Noto Sans JP，n 是 BIZ UD Gothic，h、k 是两款 UD Digi Kyokasho，z 是 Noto Sans SC。Windows Fonts 还需安装 Arial Bold、Times New Roman Italic。实际文件名见 `src/stage.py`，字体文件未打包。
- 动效包括 beam 光切、trace 笔触遮罩、soar 透视移入、fall 坠落、push 推移、ring 环绕、ripple 波纹、slice 切片、glitch 错位、zoom 冲近、part 分离、echo 残像、ash 灼蚀、squash 挤压、fold 翻折和 smear 拖影。手写感由字形遮罩渐次显现生成，并未录制真实书写笔顺。

## 场景和节奏

`timeline/scenes.json` 每条镜头依次为开始秒数、场景、色板、太阳相对横纵坐标、半径和移动方向。室内、道口及列车由 `src/sets.py` 绘制，远景和城市轮廓由 `src/landscape.py` 生成。镜头推移、旋转、缩放由时间曲线控制。背景只用平滑后的音频包络改变局部高光，拨弦只作用于弦线。保持背景稳定时可将镜头最后一项调为 0，停止横移。

`timeline/beats.json` 来自这版原曲。运行 `python src/analyze.py` 可重算鼓点和声音起点，既有逐字标记会保留。换录音需重新检查人声及镜头时间。

## 质检

`verify.py` 检查时间顺序、字体覆盖、间奏文字调用、成片编码规格及 17 处音频相关性。调度误差指从给定标记到视频帧的取整误差，音频相关性用于检查编码偏移，两者均不能直接测出听辨误差。可用 `python inspect_frames.py` 抽看各行排版。

演唱 Afterglow，词曲 じん，编曲 廣澤優也（HANO）。[官方曲目信息](https://bang-dream.com/discographies/3499/)和[日文歌词核对页](https://www.uta-net.com/song/352454/)。
