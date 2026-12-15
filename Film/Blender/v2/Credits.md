# 《信号抵达之后》音乐与制作署名

非官方、非商业同人动画，含《Outer Wilds（星际拓荒）》及 DLC《Echoes of the Eye》的完整剧情与结局剧透。

**原作　Mobius Digital**　　**原作音乐　Andrew Prahlow**　　**钢琴翻奏、编配与 MIDI　[MikoWorks](https://www.youtube.com/@miko-works)**

本片的分镜、三维镜头、骨骼表演、剪辑、合成、声音设计和混音在本次任务中独立制作。角色、设定及音乐权利归原作者。以上署名与频道链接须随公开展示保留。依[翻奏者随附说明](../../../Music/MikoWorks/mp3/22.%20READ%20ME.txt)，可剪辑、改编并用于视频，不得销售翻奏或混音。请保留剧透提示、非官方声明及各项署名，不转传素材包。项目提供的[来源说明](../../../SOURCES.md)与[原作同人政策入口](https://www.mobiusdigitalgames.com/fan-content-policy.html)可供追溯。

## 九次录音剪接

三首录音和对应的 MIDI 均来自本地 `Music/MikoWorks/`。录音的原始截取区间以秒表示。成片时间码为 30 fps，按最近一帧列出，出点不含。交叉淡化使一部分区间重叠。[剪辑表](Audio/Cues.csv)另列线性增益和各自的淡入、淡出秒数，[采样位置](Audio/CueSamples.csv)给出 48 kHz 时间线的精确起止。

| 曲名 | 原录音区间（秒） | 成片入点至出点 | 处理和叙事落点 |
| --- | --- | --- | --- |
| 13 · Echoes of the Eye | 0.000–39.000 | 00:00:00:00 – 00:00:39:00 | 水面入场，稀疏起音延伸到开关前，逐步退去让出信号 |
| 13 · Echoes of the Eye | 40.480–53.940 | 00:00:54:28 – 00:01:08:12 | 钟音接续鹿人的短句，黑棘撞击后切去钢琴 |
| 6 · 14.3 Billion Years | 21.818–41.068 | 00:01:14:18 – 00:01:33:26 | 两地重建，乐句在点火失败后退去 |
| 13 · Echoes of the Eye | 60.720–82.180 | 00:01:42:05 – 00:02:03:19 | 废墟的停顿后，轨迹和脉冲一起累积 |
| 6 · 14.3 Billion Years | 189.090–206.070 | 00:02:02:16 – 00:02:19:15 | 从四眼切到文字，给月面问句让出空间 |
| 13 · Echoes of the Eye | 86.747–146.847 | 00:02:22:22 – 00:03:22:26 | 开锁时渐入，回忆后半抬高，幽禁者仰首后退至凝望 |
| 6 · 14.3 Billion Years | 164.500–187.620 | 00:03:14:27 – 00:03:38:01 | 从残骸进入舰桥，低频跃迁后展开，接回营火 |
| 15 · Travelers’ Encore | 0.000–45.120 | 00:03:41:00 – 00:04:26:04 | 保留钢琴，以同段 MIDI 和新增节拍逐层合奏 |
| 6 · 14.3 Billion Years | 311.980–326.180 | 00:04:23:24 – 00:04:38:00 | 从最后一轮合奏交叠进入新生，保留延音，尾部渐隐 |

[翻奏录音来源](https://drive.google.com/drive/folders/1rNNbTWx2MqC6nPVpZePOPSLWWCdlET-R?usp=sharing) · [MIDI 来源](https://drive.google.com/drive/folders/1FN7ZoEBkxMw0CwSM_fsnTT53cwycDXoD?usp=sharing) · [三首录音与 MIDI 实测](QA/music.log) · [每镜分轨电平](QA/SoundByShot.csv)

## 音乐设计

《Echoes of the Eye》的 83 BPM 和《14.3 Billion Years》的 66 BPM 用于判断句尾、空隙与强弱，前两次文明交接由一个三音短句串联。以首音为基准，依次升 0、5、7 个半音。39.75 秒用气声吹出，51.14 秒随封印中断。55.24 秒在挪麦仪器上改为金属敲击，120.75 秒交给小哈斯的拨弦。171.56 秒让风声、钟声和低弦重合。260.64 秒在火边重新听到这三个音。

《Travelers’ Encore》开头约 85 BPM。第 221 秒起，选用前 45.12 秒的 MIDI 旋律，做分句、移调、力度和发音长度处理。鼓点和低弦另编。七条表演轨按[同一演奏表](Audio/Performances.csv)生成声音与动作，记录 353 个发音事件。班卓琴、鼓、长笛、口琴、口哨、石键和弓弦首次起音约在 221.000、226.640、232.290、238.638、244.278、249.916、254.840 秒。部分特写先出现抬腕或换气，再发声。音色使用加法合成、衰减包络、滤波噪声和轻微颤音，原钢琴保留在独立分轨。没有使用原声专辑母带或第三方音色库。

五条整片分轨的命名和起点见[工程说明](README.md)。信号、合奏与机械分轨加入短反射及扩散混响，总线作 27 Hz 高通、自动化和软限幅。第 30 镜的近静音为幽灵物质扫过后的刻意停顿。精确声像、包络、合成与随机数种子在 [score.py](Scripts/score.py)。

## 音效、画面与字形

| 来源与署名 | 本片使用及处理 |
| --- | --- |
| PagDev · [Fireplace Sound loop](https://opengameart.org/content/fireplace-sound-loop) · CC0 | `Sound/fire.wav`，重采样后将火声单独作 6.05 kHz 四阶低通和柔和限幅，再分段淡入淡出，用于青焰、木屋、回忆和营火 |
| xhunterko · [Static](https://opengameart.org/content/static) · CC0 | `Sound/ScatterNoise1.mp3`，从 2.32 秒起截取多个短片段，混入开关、失船、探测与投影 |
| 本次制作 | 以正弦波、瞬态噪声、分音和低频扫动合成机械落锁、木响、投影、充能、跃迁和星体诞生。火声和杂讯各次使用时刻见 `score.py` 的 `source` 调用 |
| 项目提供的九份合场与 39 件本地重建模型 | [逐项来源、PMX 和出现镜号](Animation/UsedAssets.csv)及[文件校验](QA/Inputs.csv)。工作副本重新编排动作、人物位置、焦点和灯光，修正门洞、手套握把及弓毛。源表未分别标出每个网格的个人制作署名。保留项目资料和原作署名，限本片非商业使用 |
| 原作人物与布景资料 | [造型记录](../../../Production/References.md)列有 Ian Jacobson、Gus Lambrechtsen、角色截图与用户提供的重建依据。Thomas Godechot 的小哈斯资料属参考记录。片中使用项目重建的便服、宇航服、所莱内姆、持灯与持琴两套幽禁者等，不含 Maya 工程、雕塑、截图或原视频片段 |
| OmegaFallon · [Nomai Coordinates](../../../Reference/Shot-References/Nomai-Coordinates.svg) | 对照项目注明的三条原路径，核对深巨星和母舰两个读数的顺序与朝向。沿用项目中的三维字形。坐标与放射状的信号徽记分开使用 |
| 本次补建的三维元素 | 母舰外壳及断翼、黑棘、探测轨迹、逃生舱、冰屑、岩门、火星、星场和电弧均为场景几何、曲线、材质或灯光动画。星空来自程序星点和节点背景 |
| Noto Sans SC、DejaVu Serif、DejaVu Sans Mono | 本机字体用于片名、题注、计数和署名。Noto 项目采用 SIL Open Font License，DejaVu 字体按其随附许可使用。仅渲染文字，未打包字体 |

以上链接只作来源追溯。成片、播放器与总工程均可在本地使用。
