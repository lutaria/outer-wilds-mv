# 信号抵达之后 · v2

非官方《Outer Wilds》同人动画，含本篇与 DLC《Echoes of the Eye》完整剧情剧透。原作 Mobius Digital，原作音乐 Andrew Prahlow，钢琴翻奏与 MIDI [MikoWorks](https://www.youtube.com/@miko-works)。

[两版索引](../README.md)　[本地放映](Output/Play.html)　[主片 MP4](Output/out-wilds-mv-v2.mp4)　[兼容版 WebM](Output/out-wilds-mv-v2.webm)　[独立 MP3](Output/out-wilds-mv-v2.mp3)　[无损 WAV](Audio/Answer.wav)　[高清静帧](Output/Stills/)　[代表镜头](Output/Highlights.jpg)

建议用桌面浏览器打开 `Output/Play.html`，点击「有声播放」。下拉菜单可以在 AAC 和 Opus 间切换。展开「按章节观看」即可跳至九章起点。播放页读取同一目录的文件，无需联网。独立音频包含电影完整混音。

影片长 4 分 38 秒。三道封印关上时，短句随之消失。漫长岁月后，一只手套把同一束光递回囚室。第 46 至 53 镜先停在幽禁者的脸上，循他看见的记忆回到第一次放行，再回到眼前，给两个人留出七秒钟的凝望。

## 时间线

计帧从 1 开始，首尾帧均计入。时间码是 `时:分:秒:帧`，出点及所有音频区间右端均不计入。画面每秒 30 帧，声音每帧 1,600 个采样点，每声道共 13,344,000 个采样点。总长 8,340 帧，无抽帧、补帧或拉伸。

| 章节 | 起点 | 镜号 | 全片帧段 |
| --- | --- | --- | --- |
| 看见与离乡 | 00:00:00:00 | 01–05 | 1–600 |
| 梦境、放行与囚禁 | 00:00:20:00 | 06–16 | 601–1650 |
| 接收与失船 | 00:00:55:00 | 17–22 | 1651–2250 |
| 重建与覆灭 | 00:01:15:00 | 23–30 | 2251–3060 |
| 遗产启动 | 00:01:42:00 | 31–37 | 3061–3705 |
| 读懂过去 | 00:02:03:15 | 38–41 | 3706–4170 |
| 回信 | 00:02:19:00 | 42–53 | 4171–5610 |
| 抵达 | 00:03:07:00 | 54–61 | 5611–6540 |
| 合奏与新生 | 00:03:38:00 | 62–72 | 6541–8340 |

[逐镜表](Animation/Cut.csv)包含工程名、来源、逐镜动作、机位、光效、转场和音乐。程序用 [cut.py](Scripts/cut.py) 中的同一时间表，[shots.json](Animation/shots.json) 可供其他剪辑工具读取。每个独立场景内的第 1 帧对应该镜的首帧。全片第 5,186 帧例如落在第 51 镜 `release.blend` 的第 86 帧。

## 打开工程

1. 用 **Blender 4.5.17 LTS** 打开 [out-wilds-mv-v2.blend](out-wilds-mv-v2.blend)。载入文件中的界面后，默认 Layout 工作区内已设置序列编辑器与预览，按空格播放。若使用自己的界面布局，把一个区域切换到「视频序列编辑器」，选择「序列编辑器与预览」，按 Home 查看全部片段。第 2 轨是 72 段已经合成的逐帧画面，第 1 轨是 48 kHz、24 位立体声母带。标记对应各镜首帧。手动跳至第 1441、5186、6127、7675 或 8236 帧可检查门内、回信、坐标、运弓和片尾。
2. 编辑三维内容时在 [Scenes](Scenes/) 打开对应的单镜，例如 [release.blend](Scenes/release.blend)、[input.blend](Scenes/input.blend) 或 [cello.blend](Scenes/cello.blend)。按小键盘 0 进入摄影机视角，在动画摄影表和曲线编辑器调整角色、摄影机和发光道具。每个镜头保留自己的骨架、相机、灯和特效。总工程中的镜头条通过自定义属性 `source` 指示对应场景。
3. 整体移动时同时保留 `out-wilds-mv-v2.blend`、`Scenes/`、`Renders/grade/` 和 `Audio/Answer.wav` 的相对层级。播放最终工程只需要已合成的序列与母带。独立镜头已存入所用网格。脚本重建镜头、回读 PMX 和重做音乐还要保持本任务目录相对项目根的三级层级，使用项目自带的原始素材。外部输入路径与哈希在 [Inputs.csv](QA/Inputs.csv)。
4. 原始合场位于 [Production/Scenes](../../../Production/Scenes/)。重建单镜时，脚本按需把所用合场复制到 `Working/`。`Scripts/build.py` 清除示范动作后，调用 `owls.py`、`crew.py`、`cosmos.py`、`musicstage.py` 和 `refine.py` 生成独立镜头。`Scripts/job.sh build release` 会按脚本重建该场景，手工修改过的镜头请保留原文件并跳过重建。

## 替换单镜并重新导出

下面以第 51 镜为例。请在本任务的**工作副本**根目录执行，保留同名的 180 帧和原入点。标准导出命令会写回副本的同名输出文件。本机脚本从 `Scripts/lib` 加载 OpenCV、SoundFile 和 Mido，本地依赖不纳入版本控制。跨机器时使用 [requirements.txt](Scripts/requirements.txt) 在独立 Python 3.12 环境中安装依赖，另备 Blender、MMD Tools、FFmpeg 和字体，详见[工具实测](QA/toolchain.txt)。`Scripts/device.py` 选择 CUDA，`Scripts/finish.py` 顶部声明 Noto Sans SC 与 DejaVu 路径。

1. 先保存修改后的 `Scenes/release.blend`。将旧序列移出渲染目录，避免断点续跑跳过旧帧。以下命令在 Bash 中执行。

```bash
set -e
mkdir -p Temp
archive=$(mktemp -d Temp/release-backup.XXXXXX)
if [ -d Renders/raw/release ]; then mv Renders/raw/release "$archive/raw"; fi
mv Renders/grade/release "$archive/grade"
Scripts/job.sh raw release
python3 Scripts/finish.py raw release
blender -b -t 4 --python-exit-code 1 -P Scripts/master.py -- --check
```

2. 关闭再打开总工程以刷新序列缓存，查看镜头前后切点。`--check` 只核对现有时间线并生成测试帧。所有合成图像都在 `Renders/grade/<镜头名>/0001.jpg` 等路径。再次渲染时脚本会创建 `Renders/raw/` 存放 Cycles 原始输出。预演可生成在 `Renders/pre/`。`Scripts/queue_render.py` 可按镜名续跑渲染和合成。
3. 在工作副本中备份需要保留的旧输出，然后按镜头表导出。`encode.py` 验证每个镜头的帧数，按顺序在 `Renders/cut/` 建立相对符号链接，再从所有画面和同一母带编码。此处需要支持符号链接的文件系统。输出文件名与播放入口一致。

```bash
python3 Scripts/encode.py main alt audio
python3 Scripts/audit.py final
python3 Scripts/audit.py alt
python3 Scripts/check_sound.py main alt music
python3 Scripts/stills.py
```

如果只在 Blender 序列编辑器内重排剪辑，可从总工程「渲染动画」导出 `Output/VSE_review` 预览。上述 FFmpeg 导出以镜头表为准，无法读取任意手工 VSE 效果。改变镜长时需同时更新 `Scripts/cut.py`、动作区间、音乐和题注时间、`Renders/cut` 顺序及相关检查窗口，再执行 `python3 Scripts/cut.py` 和 `blender -b --python-exit-code 1 -P Scripts/master.py` 重建总工程。重建会覆盖副本中原有时间线。

## 动作交换和音频

- [Motions.csv](Animation/Motions.csv) 的 `PMX` 与 `VMD` 两列相对 `Animation/`。加载对应 PMX 时启用 MMD Tools 4.5.14，缩放 0.08，保留日文骨名，关闭镜像与改名。再以相同倍率、前置空帧 0 导入对应 VMD。VMD 第 0 帧即单镜 Blender 第 1 帧及全片 `GlobalIn`。第 16 镜重做后，共有 133 份角色动作，多个同种角色以编号区分。
- VMD 烘焙骨骼位移和四元数旋转。`X/Y/Z/YawDeg/Scale` 用于给出角色布置参考。整物体轨迹、眼部缩放、发光、修形、实体握把、弓毛和独立道具动画保存在场景中。完整构图以 Blender 场景为准。
- 修改表演后在副本中运行下面两条命令，先完整导出再逐个 PMX 回读。导出脚本会在 `Temp/` 下生成 9 个抽查时点的参考姿态。回读完成后可以删除这些 `.npz` 文件。[回读记录](QA/VMD.csv)给出动作范围与误差。

```bash
blender -b -t 4 --python-exit-code 1 -P Scripts/motions.py -- export
blender -b -t 4 --python-exit-code 1 -P Scripts/motions.py -- verify
```

- [Audio](Audio/) 下 `01_Piano`、`02_Signal`、`03_Ensemble`、`04_Mechanics`、`05_Air_Fire` 五条浮点 WAV 均从 0 秒开始。七条 `*_221s.wav` 是合奏的独立干声，从全片第 221 秒即第 6,631 帧对齐，已混入第 03 轨。请勿重复叠加。`Answer.wav` 是经过总线滤波、包络和软限幅的混音。
- 在副本中依次运行 `python3 Scripts/music_scan.py`、`python3 Scripts/ensemble.py`、`python3 Scripts/score.py`、`python3 Scripts/sound_map.py` 可按原始翻奏和参数重建分轨、母带与演奏表。若改变演奏事件，还要重做受影响的角色动作。鼓和石键的触点微调在 `Animation/StrikeFit.csv` 中，使用全片帧定位。`Scripts/strike.py` 可检查实际指尖与敲击面的高度。
- 画面从 Cycles 的 AgX Medium High Contrast 输出，使用 [finish.py](Scripts/finish.py) 完成分章颜色查表、高光扩散、暗角、记忆段降饱和、匹配闪光和中文题注。总工程用 Standard 显示已合成画面。发行编码使用 [encode.py](Scripts/encode.py) 中的 BT.709、H.264 High 与 VP9 参数，制作时通过 `encode_stream.py` 按相同镜序边合成边送入编码器。

## 交付文件校验

在本次制作目录执行以下命令，可以核对成片、独立音频、静帧、总工程、所有场景、合成帧、分轨、动作、剪辑表、脚本和使用说明。正常时返回码为 0。此次交付的校验表只适用于未编辑的版本。

```bash
sha256sum --check --quiet QA/checksums.sha256
```

[音乐、来源及许可](Credits.md)　[预演与返修](QA/Previs.md)　[成片验收](QA/Report.md)　[校验值](QA/checksums.sha256)
