# 信号抵达之后 · Tela v1

[返回版本目录](../README.md)

[播放入口](Output/Play.html)　[主片 MP4](Output/out-wilds-mv-v1.mp4)　[兼容版 WebM](Output/out-wilds-mv-v1.webm)　[独立混音 MP3](Output/out-wilds-mv-v1.mp3)　[无损混音 WAV](Audio/Mix.wav)　[高清帧](Output/Stills/)

这部非官方同人动画包含《星际拓荒》本篇与《眼之回响》的关键剧透。片长 2 分 50 秒。请一并保留[原作、音乐与参考资料署名](Credits.md)。[验收记录](QA/Report.md)和[制作日志](QA/Worklog.md)说明了实测规格、返修和放映检查的范围。

双击 `Output/Play.html`，选择“有声播放”。主片采用 H.264 与 AAC-LC，兼容版采用 VP9 与 Opus。点另一版本可从当前播放位置切换，点“仅听混音”可听独立 MP3。也可用本机播放器直接打开对应文件。页面不依赖网络服务。

## 从工程重新打开

工作目录为 `Film/Tela/v1/`。原始 run.json 与放映日志保留制作时的路径，剪辑脚本会从当前版本的 `Refs/` 加载定妆图。在新检出目录中先用 Git LFS 还原本工程和 QA/inputs.sha256 所列的源素材。下文命令均在此目录以 Bash 执行。[完整镜头表](Edit/Cuts.csv)可直接用表格软件按 UTF-8 导入。每行是一段成片，含动作目标、视线、机位、声音、衔接、参考图次序、实际指令、种子、原片路径、裁切与调色。表中的导演设计保留表演意图，实际选择见 reason 栏和原片。[候选表](Edit/Candidates.csv)含弃用镜头与理由。表格与脚本构成可编辑工程。

- [导演表](Edit/Director.psv)采用竖线分栏，out_s 为该段成片出点的秒数。B9、D3、D6、R5、V2 等由 [timeline.py](Scripts/timeline.py) 的 loadrows 进一步切成手部、装置与记忆片段。
- [选片表](Edit/Select.csv)按 id 选种子、原生首帧、画幅方案、调色和理由。[弃用表](Edit/Rejected.csv)记未选用的版本。片内帧号与源片帧号都从 1 开始并包含尾帧。tc_in 包含，tc_out 不含。成片第 1 帧时间码为 00:00:00:00，最后一个出点为 00:02:50:00。
- [参考记录](Refs/Continuity.jsonl)含每个本次造型参考的原片和帧号。[参考组](Edit/Groups.csv)按输入顺序记录，代号由 [batch.py](Scripts/batch.py) 解析。原始指令见 [Prompts](Prompts/)，真实调用清单与原片见 [Runs](Runs/)，最终对应关系以各批 run.json 和 Cuts.csv 为准。run.json 中模型请求包含生成端预留的帧，实际选片使用技能交付的 120 帧 MP4。
- [Grade.json](Edit/Grade.json)控制色阶、饱和度和色调，[Titles.json](Edit/Titles.json)控制片名、短题注及片尾，[Screens.json](Edit/Screens.json)保存玻璃四角与坐标显现时刻。三条坐标统一从原始 SVG 读取。画面与光效由 [picture.py](Scripts/picture.py) 根据源帧和成片时间处理。
- 原始输入不重复打包。保留相对于本目录的 `../../../Reference/`、`../../../Music/`、`../../../Sound/` 及指定的 `../../../Preview/sky.jpg`。可执行 `sha256sum -c QA/inputs.sha256` 核验。重剪只需选中的原片、工程参数、坐标 SVG、字体与混音，无需再跑模型。

## 调整单镜

例如，替换回信特写时，在 Select.csv 找到 R6，将 seed 改成已存在的另一候选，在 in24 设定起点。现有 R6 用种子 714500 的第 1 至 117 帧。另一个候选为 714501，该段需要 117 个连续源帧，起点只能选 1 至 4，修改后检查 Cuts.csv 中的 src_n 与 src_last。需要调整段长时，改 Director.psv 的出点，连带检查下一镜、题注、屏幕跟踪及声音。把弃用原因同步写入 Rejected.csv。若只修改生成后的 Cuts.csv，下一次执行 timeline.py 会以源表重新生成它。

```bash
export OPENBLAS_NUM_THREADS=1
python3 Scripts/timeline.py
python3 Scripts/picture.py --range R4 R7 --output Edit/Review-change.mp4
```

重新加载后会检验源片长度、重复取帧及总时间。以 `--range` 指定的首尾镜号均含，音频按同一帧区间切出。替换镜头时优先局部导出，复查前后切点、角色动作与声音。若有新原片，用原技能另存一批至本项目 Runs，保留其 run.json，确定使用未出现过的种子后再选片。

## 声音与全片导出

[声音剪辑单](Audio/Notes.md)说明七个角色的进场与声音设计。[录音清单](Audio/Cues.csv)保存原曲与成片入出时间。Music、Signal、Ambience、Foley 和七个角色声部均为从片头起的等长、48 kHz、24 bit 双声道 WAV，可置于任意音频工作站同一零点。[Bus.json](Audio/Bus.json)记录分轨增益与母线设置。原片附声全部关闭。重做音频可依次运行以下命令。若使用现有 Mix.wav，可跳过整个音频重建步骤。

```bash
python3 Scripts/music_map.py
python3 Scripts/score.py
python3 Scripts/mix.py
```

若在音频工作站编辑了分轨，保持原名与规格，以 `python3 Scripts/mix.py --master-only` 合成。全片重建会覆盖同名导出文件，保留旧版时先将其复制到另一个文件名。

```bash
python3 Scripts/timeline.py
python3 Scripts/picture.py --preview
python3 Scripts/picture.py
bash Scripts/encode.sh
bash Scripts/stills.sh
```

预演文件为 Edit/Preview.mp4。正式导出从原片逐帧处理，使用源帧中心时间附近的采样，按每秒 30 帧输出。crop 上下各裁 6 像素，fit 保留全高并在左右各反射补 24 像素，left 是 F2 的 752×423 局部取景，core 是 V2 握紧核心时的 592×333 特写。escort 取 B9 的 640×360 手掌与肩背。sky 取 E3t 的 800×450 星野。六种方案都等比缩放。WebM 采用已导出的主片画面和无损混音，MP3 由同一份无损混音编码。音频和视频均未变速。

## 复验

```bash
python3 Scripts/verify_edit.py
python3 Scripts/recut.py
python3 Scripts/delivery_check.py Output/out-wilds-mv-v1.mp4 master
python3 Scripts/delivery_check.py Output/out-wilds-mv-v1.webm compatibility
python3 Scripts/delivery_check.py Output/out-wilds-mv-v1.mp3 soundtrack
python3 Scripts/sound_review.py
python3 Scripts/audio_continuity.py
python3 Scripts/compare.py
python3 Scripts/still_check.py
bash Scripts/listen.sh Output/out-wilds-mv-v1.mp4 replay --watch
python3 Scripts/playback_audit.py replay
bash Scripts/listen.sh Output/out-wilds-mv-v1.mp3 solo-final --audio
python3 Scripts/playback_audit.py solo-final
dbus-run-session -- bash Scripts/listen.sh Audio/Cues.csv piano --cues
```

verify_edit 使用现存逐源素材的校验和播放记录。recut 比对 R4 至 R7 的画面散列和音频相关性。listen 使用本项目单独的 PulseAudio 数字输出和本机 Chromium，须逐次运行，播放器仅在本机回环地址读取白名单文件。QA/Checks 含播放日志、播放器实际画面、双声道输出录音及分析。用 `--mute`、`--audio` 或 `--webm` 分别复查静音画面、独立混音或兼容版。`--cues` 按 Cues.csv 回放三个本地 MP3 中实际使用的九段原曲。

最终交付的校验值见 [delivered.sha256](QA/delivered.sha256)。在原始交付目录执行 `sha256sum -c QA/delivered.sha256` 可检查媒体和入口文件。独立导出改版后，需对改版重新核验。

本机编辑环境包括 WSL2、Python 3.12、FFmpeg 与 FFprobe 6.1.1、NumPy 2.1.2、SciPy 1.17.1、Pillow 12.2.0、OpenCV headless 5.1.0、mido 1.3.3、Noto Sans SC 和 DejaVu Serif。播放检查另用 Playwright 1.65.2 及 Chromium 156。生成端使用 WSL 原生 Tela 0.5.20 与 MiniMax H3 Ref2VA。编辑和检查无需加载模型。迁移机器时须匹配字体和编解码器。Scripts/lib 和 Scripts/playback 是本机依赖目录，未纳入版本控制。安装 Python 包时可使用独立虚拟环境。播放器优先使用 CHROME_BIN 指定的可执行文件，本机录制版本可用时沿用该版本，否则使用 Playwright 默认的 Chromium。

如需在另一台 Ubuntu 24.04 x86-64 机器上复核浏览器的数字输出，在工程目录执行以下命令准备私有 PulseAudio 环境。只打开播放页或重剪影片无需这一步。

```bash
mkdir -p Scripts/playback
(
  cd Scripts/playback
  apt-get download pulseaudio pulseaudio-utils libltdl7 libspeexdsp1 libtdb1
  for package in ./*.deb; do dpkg-deb -x "$package" .; done
)
```

预演、临时混音和局部重剪视频已清理。保留预演时的测量记录。运行 `bash Scripts/preview.sh` 会使用当前剪辑和 Mix.wav 生成新预演并重新测量。运行 `python3 Scripts/recut.py` 可重建回信段验证样片。
