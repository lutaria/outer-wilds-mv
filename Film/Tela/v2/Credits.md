# 《信号抵达之后》制作与素材说明

非官方同人动画，含《Outer Wilds》本篇与《Echoes of the Eye》剧透。仅供免费欣赏。原作归 Mobius Digital，原作音乐由 Andrew Prahlow 创作。本工程不包含可单独分发或出售的游戏素材包。

## 画面

- Mobius Digital 的《Outer Wilds》与 DLC，由 Annapurna Interactive 发行。角色设计资料及图稿署名含 Ian Jacobson。用户提供的 Reference/Tela 原图中的幽禁者、双角居民、挪麦人、所莱内姆和哈斯人用来核对形体、眼睛、手势、头盔、背包、手杖及灯。Expressions 与灰度面部图供表情校对。游戏截图和角色设计的权利归其原权利人。为同人短片重新构图、布光、设计动作。没有将带注释的设定表当作影片画面。
- 三眼雕像参考 Alex Beachum 提供的 [Outer Wilds – Nomai statue screenshot.jpg](https://commons.wikimedia.org/wiki/File:Outer_Wilds_-_Nomai_statue_screenshot.jpg)，来自 Wikimedia Commons，使用 [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)。工作室及木屋镜头参考了头部形态和三眼发光位置，重设场景、镜头、材质和照明。原截图没有直接剪入。相关雕像改编部分按同一许可共享。
- 读数和输入中的金色坐标来自 OmegaFallon 在 Wikimedia Commons 提供的 [Nomai Coordinates to the Eye of the Universe.svg](https://commons.wikimedia.org/wiki/File:Nomai_Coordinates_to_the_Eye_of_the_Universe.svg)，[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。保留三个 path 及原有变换，以暖金色分层等比栅格化，沿同一笔画加柔光后叠入显示器。没有翻转，也没有交给模型绘制。
- Preview/sky.jpg 仅用于背景星空的方向与光带参考。[NASA Scientific Visualization Studio 的星图](https://svs.gsfc.nasa.gov/4851/)，NASA/Goddard Space Flight Center Scientific Visualization Studio、Ernie Wright、Gaia DR2 — ESA/Gaia/DPAC。
- 原图哈希在 QA/inputs.sha256。生成与编辑使用内置 imagegen。每张最终图的提示词、父图和造型参考见 Prompts/Knnn.json，修订前的版本在 QA/Retakes。动画由 WSL 原生 Tela 与 MiniMax H3 Ref2VA 通过两张前后状态图生成，完整逐段指令为 Prompts/Knnn-Knnn.txt。

## 音乐和声音

原曲由 Andrew Prahlow 创作，翻奏和钢琴 MIDI 来自 [MikoWorks · Youtube.com/@miko-works](https://www.youtube.com/@miko-works)。遵循 Music/MikoWorks/mp3/22. READ ME.txt。允许个人使用、剪辑、改编及用于视频。公开分享必须保留 MikoWorks 的频道署名，禁止出售翻奏及其混音。作者欢迎通过文件中所列的邮箱获告发布情况。未代用户向外发送或发布。

|曲目|使用|改编|
|---|---|---|
|Echoes of the Eye|开场到灾变、梦境重逢与回信|MP3 长乐句分两部分，插入 16 小节主题延展。另按 MIDI 的音高与节奏设计四音短句、不同音色的传递及再航变奏。|
|Travelers’ Encore|记忆营火|依据 MIDI 编写七种乐器的合奏层，先后加入打击、拨弦、长笛、口琴、口哨、键盘和弓弦。后半与钢琴翻奏交接。|
|14.3 Billion Years|新生与片尾|原曲末段高音、终止式和自然余响。|

准确入出秒数、节拍、插入声部与有意留白在 Audio/Cues.csv，源曲波形包络和 MIDI 音符表见 QA/envelope*.csv 和 QA/notes*.csv。Cover.wav 是翻奏剪辑层，Voices.wav 是本片编写的合成声部，二者按 score-gain.txt 合成 Score.wav。上述声部使用合成器近似音色，没有使用额外商业采样。

[PagDev · Fireplace Sound Loop](https://opengameart.org/content/fireplace-sound-loop) 和 [xhunterko · Static](https://opengameart.org/content/static) 均为 CC0。火声分段截取交错，杂讯做带通、包络和电平调整。木料、机械扣锁、滤波风声、信号反射、投影、冲击与跃迁低频由合成脚本生成。Ambience.wav 与 Foley.wav 和配乐共同形成 Mix.wav，路由和最终增益见 Audio/Routing.json。所有 Tela 自带音轨仅保存在原片内。
