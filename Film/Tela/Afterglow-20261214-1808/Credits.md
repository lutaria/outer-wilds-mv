# 《信号抵达之后》　After the Signal

**非官方同人动画，含《星际拓荒》本篇和《眼之回响》的关键剧透。**

原作《Outer Wilds》与《Echoes of the Eye》归 **Mobius Digital**。角色、服装与世界观美术参考署名 **Mobius Digital、Ian Jacobson**。原作音乐由 **Andrew Prahlow** 创作，钢琴翻奏、编配与 MIDI 来自 [**MikoWorks**](https://www.youtube.com/@miko-works)。请随公开使用保留原作、作曲与翻奏署名和频道链接，**不得出售这些翻奏或其混音**。

## 声音

片中使用三个本地翻奏录音。音乐以原速截取、交叠、做淡入淡出和音量包络。开头与回信用《Echoes of the Eye》，中间把旋律让给海空、脚步、转轴和锁扣。重建、第二次跃迁与片尾用《14.3 Billion Years》。火边用《Travelers’ Encore》，将 MIDI 中的节奏、低音和高音旋律分配给各自声部，叠入重新合成的拨弦、手鼓、长笛、簧片、口哨、石琴与弓弦。三音信号经过管声、金属、拨弦和弓弦传递。

| 本地翻奏录音 | 对应演奏数据 | 用途 |
| --- | --- | --- |
| [Echoes of the Eye](../../../Music/MikoWorks/mp3/13.%20Echoes%20of%20the%20Eye.mp3) | [MIDI](../../../Music/MikoWorks/midi/13.%20Echoes%20of%20the%20Eye.mid) | 离乡、放行前后、接收、遗产与回信 |
| [Travelers’ Encore](../../../Music/MikoWorks/mp3/15.%20Travelers%27%20Encore.mp3) | [MIDI](../../../Music/MikoWorks/midi/15.%20Travelers%27%20Encore.mid) | 火边的合奏和声部进场 |
| [14.3 Billion Years](../../../Music/MikoWorks/mp3/6.%2014.3%20Billion%20Years.mp3) | [MIDI](../../../Music/MikoWorks/midi/6.%2014.3%20billion%20years.mid) | 重建、抵达和新生 |

[声音剪辑单](Audio/Notes.md)说明信号和合奏的处理。[录音剪辑清单](Audio/Cues.csv)列出每一段原曲入出秒数、成片时间码、增益和包络。音频按采样对齐，时间码取最接近的 30 fps 帧。三份 MIDI 均作了速度、起音与乐句分析，另以合奏 MIDI 第 112.60691 秒起的音符重编七声部。按 [MikoWorks 随附说明](../../../Music/MikoWorks/mp3/22.%20READ%20ME.txt)使用本地 MP3 和编辑后的 MIDI。

- 火焰来自 PagDev 的 [Fireplace sound loop](https://opengameart.org/content/fireplace-sound-loop)，[本地 WAV](../../../Sound/fire.wav)。分段取样、调增益和淡化，用于入梦、囚室和围火。
- 无线电杂讯来自 xhunterko 的 [Static](https://opengameart.org/content/static)，[本地 MP3](../../../Sound/ScatterNoise1.mp3)。截取短片段，压低电平，用于信号、断电及仪表。两项均为 [CC0](https://creativecommons.org/publicdomain/zero/1.0/)。
- 木质冲击、金属锁扣、能量充放、呼吸、跃迁、信号与空间尾响由本次工程合成。未混入原片模型附带的音轨。[配乐与环境脚本](Scripts/score.py)及[拟音与母带脚本](Scripts/mix.py)保留具体参数。

## 图像与造型

本次剧情镜头在本机用 Tela 和 MiniMax H3 Ref2VA 逐镜生成，经取段、等比取景、调色、坐标投影、局部反光及标题合成。参考图用于角色造型、材质或空间校准。逐镜的实际引图顺序、处理和源帧见[剪辑表](Edit/Cuts.csv)，追溯本次生成的延续参考见[参考记录](Refs/Continuity.jsonl)。

- 用户提供的角色资料包括[幽禁者](../../../Reference/Tela/Prisoner.png)、[神情](../../../Reference/Tela/Expressions.png)、[居民](../../../Reference/Tela/Resident.png)、[所莱内姆](../../../Reference/Tela/Solanum.png)、[挪麦人](../../../Reference/Tela/Nomai.png)、[小哈斯便服](../../../Reference/Tela/Hatchling.png)、[面部](../../../Reference/Tela/HatchlingFace.png)、[宇航服](../../../Reference/Tela/HatchlingSuit.png)。其中神情与面部图仅作观察，居民、挪麦人按单一视向或披肩局部裁切。原角色、设计与相关权利归原权利人。
- [雕像截图](https://commons.wikimedia.org/wiki/File:Outer_Wilds_-_Nomai_statue_screenshot.jpg)由 **Alex Beachum** 提供，选用 [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)。[本地截图](../../../Reference/Shot-References/Nomai-Statue.jpg)用于工坊 D3、回信中的工坊及雕像 E4。改变了构图、光色、视角、运动与时长，延伸到以该工坊核心为参考的镜头。上述截图的改编部分依同一 CC BY-SA 3.0 许可共享。该说明只涉及相应改编部分。
- [坐标 SVG](https://commons.wikimedia.org/wiki/File:Nomai_Coordinates_to_the_Eye_of_the_Universe.svg)由 **OmegaFallon** 以 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) 提供。[本地原图](../../../Reference/Shot-References/Nomai-Coordinates.svg)保留原序与方向，解析三条折线，按显示面作透视投射、描线、着色与反射。没有将坐标图交给生成模型。两份资料的[随附说明](../../../Reference/Shot-References/SOURCES.md)与散列均予保留。
- 唯一的深空图参考来自 [NASA/Goddard Space Flight Center Scientific Visualization Studio](https://svs.gsfc.nasa.gov/4851/)，**Ernie Wright**，**Gaia DR2 — ESA/Gaia/DPAC**。[本地星图](../../../Preview/sky.jpg)用于星空方位和深空镜头的视觉参考。

以上所列许可各自适用。工程保留对用户本地输入的引用，没有上传或另行分发素材包。所有输入文件的校验值见 [QA/inputs.sha256](QA/inputs.sha256)。
