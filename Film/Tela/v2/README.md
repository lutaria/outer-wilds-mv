# 信号抵达之后 · Tela v2

[返回版本目录](../README.md)

非官方《星际拓荒》同人叙事 MV。含本篇与《Echoes of the Eye》完整剧透。

一只手把信号送出了黑暗。二十八万年后，另一只手把回答带回牢门。

[本地放映页](Output/Play.html)　[主片](Output/out-wilds-mv-v2.mp4)　[PCM 兼容版](Output/out-wilds-mv-v2-PCM.mov)　[独立音频](Output/out-wilds-mv-v2.mp3)　[无损总混音](Audio/Mix.wav)　[高清静帧](Output/Stills/)

在本地打开 `Output/Play.html`，点击“播放影片”。页面直接读同目录的 MP4，音量与全屏由播放器控制。可以单独复制 MP4。若需要另一种音频格式，用支持 MOV 和 PCM 的桌面播放器打开兼容版。MP3 和 WAV 供单独播放，看片时无需另开音轨。

## 打开工程

在 `Film/Tela/v2/` 中执行下列命令。运行 `sha256sum -c QA/inputs.sha256` 核对指定的原始输入，运行 `sha256sum -c QA/delivered.sha256` 核对交付文件。保留项目根目录下指定的原素材及相对目录。首选 [剪辑表](Edit/Cuts.csv)，它是当前剪辑的唯一依据。使用 UTF-8 表格查看，保留首行列名和字段中的英文逗号。CSV 加 Python 脚本构成这个项目的可编辑时间线。

- [关键帧表](Edit/Keyframes.csv) 对应 `Keyframes/` 的 156 张 PNG。[场景记录](Edit/Continuity.md) 说明光向、姿态、同一地点与道具。单张图的图像指令和父图路径均相对于版本目录，记录在 `Prompts/Knnn.json`，动作指令在 `Prompts/Knnn-Knnn.txt`。同镜接续共用中间图。旧图与版本对照在 `QA/Retakes/`。
- [候选表](Edit/Selections.csv) 按实际种子记录取舍。[批次索引](QA/SourceIndex.csv) 保留首尾图顺序、完整动作文本、耗时、缓存与原片 SHA-256。各次实际调用、输入路径、渲染参数和完整版本分别在 `QA/Batches/` 和 `Runs/*/run.json`。迁移工程时使用相对路径，保留的原始 run.json、批次记录和播放日志中的绝对路径对应拍摄时的目录。复剪和校验使用当前版本目录定位文件。
- [调色与合成](Edit/Finish.json) 中的 `grade` 选择逐镜色彩曲线，`localized` 是门锁的局部高光调整，`coordinates` 是三处显示面位置与逐层显现时间，`titles` 是题注样式与位置。坐标由原 SVG 逐条分离，在 1920×1080 画布上等比叠入。
- [音乐时间线](Audio/Cues.csv) 列出翻奏取段、重拍、改编、交接与留白。[配乐](Audio/Score.wav) 来自 Cover 和 Voices。它与环境分轨 Ambience、拟音分轨 Foley 形成 Mix。各轨均为 48 kHz、24 位、双声道 WAV，路由见 [Routing.json](Audio/Routing.json)。其中 events 每行依次为镜号、镜头起点、拟音类型和该镜内各声响的全片秒数。持续气流等没有独立击点。Cues 中相交区间表示重叠的乐句，响度包络以 Scripts/score.py 为准。原片自带声音不进入时间线。
- `Edit/plan.json` 和 `Edit/Beats.psv` 记录场面与声效设计。`Edit/Assembly.csv` 记录最初锁乐后的静帧预排，早于运动返修。重剪使用 Cuts.csv。无需运行用于建表的 prep.py、adjust.py 或 boards.py。

## 怎么换一条

时间线 `in24`、`out24` 以及原片 `in_src`、`out_src` 均从 0 开始，含入不含出，单位为 24 fps 原生帧。每条原片恰有 120 帧，两套区间的长度相等。交付帧号 `first30`、`last30` 从 1 起且两端都含。镜头切点先在整条 24 fps 时间线上确定，再统一换算。字幕与音画事件的单位是秒。

先保留 Cuts.csv 和 Selections.csv 副本。从候选表查找同镜其他种子，把对应条目的 `raw`、`run`、`seed` 和取舍写入剪辑表，另改 `in_src` 并按原长度计算 `out_src`。也可以优先使用下方的选择命令，它会同时更新两张表。若上下各裁 6 像素伤及轮廓，将 `fit` 一列从 `crop` 改为 `fit`。该模式先在边缘补足 16∶9，再等比缩放。

举例，保留已验过的 S46 第二版第二条，原生第 22 帧起使用 96 帧。改选时先核对相邻两镜各 12 帧及动作落点。若曾改变起帧，局部调光、按钮时刻与拟音也应跟着确认。

```bash
printf '%s\n' '{"S46":["S46v02_2",22,"保留提灯与抬眼动作",{"fit":"fit"}]}' > Edit/Alternative.json
python3 Scripts/inspect_takes.py choose Edit/Alternative.json
python3 Scripts/inspect_takes.py seams
```

## 重建和复查

在本机 WSL 工作目录运行下列命令。使用 Python 3.12、FFmpeg 与 FFprobe，需有 libass、libx264、FFV1、lame、Noto Sans SC，以及 NumPy、SciPy、Pillow、SoundFile、OpenCV、CairoSVG、PyAV 和 mido。本机依赖目录 `Scripts/deps/` 不纳入 Git。只重剪不需加载模型，已有配乐也无需重新生成。修改拟音后先运行 `OPENBLAS_NUM_THREADS=1 python3 Scripts/mix.py`。

```bash
python3 Scripts/verify_edit.py
python3 Scripts/conform.py review
python3 Scripts/conform.py publish
python3 Scripts/conform.py reload S46
python3 Scripts/conform.py reload S59
python3 Scripts/conform.py reload S80
python3 Scripts/evidence.py Edit/Master24.mkv QA/Motion-review.mp4 Output/out-wilds-mv-v2.mp4 Output/out-wilds-mv-v2-PCM.mov
python3 Scripts/checksound.py Audio/Score.wav Audio/Mix.wav Output/out-wilds-mv-v2.mp4 Output/out-wilds-mv-v2-PCM.mov Output/out-wilds-mv-v2.mp3
python3 Scripts/avmatch.py Output/out-wilds-mv-v2.mp4 Output/out-wilds-mv-v2-PCM.mov Output/out-wilds-mv-v2.mp3
```

临时母版、缓存片段、候选对比视频、试混与预演已清理。可以直接运行 `python3 Scripts/conform.py reload S46`，仅重剪这一段并对照留存的逐帧校验值。

`review` 生成完整 24 fps 有声工作样片 `QA/Motion-review.mp4`。`publish` 会更新同名成片、备用版、独立声音及剧照，请在需要保留旧导出时先备份。`Edit/Reels/` 的 FFV1 片段按原片内容、入出点和滤镜摘要复用，`Edit/sequence.ffconcat` 和 `Edit/Master24.mkv` 是合成前的顺序表与无声母版。导出只读取 Mix.wav。时长 4 分 40 秒，24 fps 共 6720 帧，整片一次转换为 30 fps 共 8400 帧。

[署名与素材使用条件](Credits.md)　[制作与验收记录](QA/Report.md)

Mobius Digital 原作，Andrew Prahlow 作曲，[MikoWorks](https://www.youtube.com/@miko-works) 翻奏。仅供免费欣赏，禁止出售翻奏或混音。
