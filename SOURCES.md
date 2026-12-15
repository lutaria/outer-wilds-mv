# 星际拓荒 MV · 仅免费素材

[Blender 制作指令](outer-wilds-mv.md) · [Tela 制作指令](outer-wilds-mv-tela.md) · [九段合场与模型](Production/index.html) · [造型与取帧出处](Production/References.md) · [离线选材册](index.html) · [文件与校验值](assets.csv)

**个人工作目录，含本篇和 DLC 剧透。请勿把整包转发或上传。**

本版本仅采用免费取得的文件。原下载目录有 11 个 GLB，其中最初 6 件另附作者原包。新增 6 组打印道具单独保存在 Props 中。已移除付费的所莱内姆模型、雕塑合集和需要付费购买的官方原声。下载免费不代表可以再分发。各项商用、二次创作和署名条件分别以作者声明为准。

## 项目模型与检查范围

[幽禁者与小哈斯操作对照](Characters/Prisoner-Hatchling.md) · [同场工程](Characters/Prisoner-Hatchling.blend) · [并排动作](Preview/Prisoner-Hatchling.mp4) · [所莱内姆操作说明](Characters/Solanum/README.md)

[模型表](Production/Assets.csv)收录 4 套主角、17 件角色和场景道具、18 件拆分布景与道具。九份合场各有 4 秒示范。主角和群演使用 FK。Bridge、Crypt、Return 为静态场景。GLB 保留静止姿态，PMX 的基础材质与 Blender 灯光、程序纹理和辉光效果有差异。通用动作需重定向。

制作时使用 Blender 4.5.17 LTS 与 MMD Tools 4.5.14。17 件新增模型经过 GLB、工程和 PMX 加 VMD 回读，核对 120 帧骨骼变换并在 35 个时刻抽检变形顶点。主角另有各自的 QA 记录。合场核对了骨骼、人物、机位和外部依赖。未在 Windows 原生 MMD 试播。五名旅行者以坐姿中景和群像为主，背面和部分乐器细节按已知视角补全。埃斯科为口哨姿态，所莱内姆持杖，实际演奏节拍和手部接触需按镜头校准。

[主角及新增模型检查](Production/QA.csv) · [拆分布景检查](Production/Library/QA.csv) · [合场检查](Production/Scenes/SceneChecks.csv) · [工程校验值](Production/SHA256SUMS.txt) · [九段预览](Production/Overview.jpg)

## 第三方下载与使用说明

- [幽禁者人物 STL](Characters/Prisoner/Prisoner%20Model.stl) 和独立底座由 Repcon 发布。已核对两份 STL 的文件结构并分别在 Blender 导入。详见文末检查记录。
- 角色原件保存在 `Characters` 中。小哈斯原压缩包内为 Maya ASCII 场景。已解压 MA 场景，保留原压缩包和配套控制面板。未转格式、执行场景脚本或在 Maya 中试摆。
- 配乐已保存在 `Music/MikoWorks`。MP3 与 MIDI 各 19 份，附专辑封面、封底和原作者说明。所有 MP3 已通过完整解码，MIDI 已解析并检查音符。选材册默认从本地加载第 13 轨。
- `Motions` 中的两个动作原包也已解压，包含 207 个 VMD 和 30 个 VPD。PAC_MMD 的 205 个 VMD 需要匹配全亲与上半身 2 骨骼。日文文件名已按原编码处理。DiSK 的两个 VMD 分别控制眼神与呼吸。
- [动作索引](motion-index.csv)列出各 VMD 的末帧和关键帧数。25 个文件的附加骨骼名在 15 字节边界被截断，可能影响背包带或脚踝控制。保留原文件，具体影响需在目标人物上试用。
- `Motions/Quaternius` 中有 120 段人形动作。已在 Blender 4.5.17 中导入。GLB 和 Maya 绑定都需要适配才能用于 MMD。
- `Reference` 只存放造型参考。其中两个原包为 Minecraft 模组或皮肤文件，未当作可直接套用动作的人物。

**幽禁者让信号穿过黑暗，挪麦人把寻找变成一项能跨越世代的工程，小哈斯让那艘第一次收到信号的飞船终于抵达。** 故事按主角已经见过所莱内姆和幽禁者的路线构思。

## 三位主角与角色模型

### 外星站居民 · 鹿人 · 幽禁者 / The Prisoner

族人曾耗尽故乡的资源去寻眼，又因害怕失去一切封锁信号。幽禁者独自解除屏蔽，付出的代价是终身幽禁。

**本地持灯版**　[幽禁者持灯版](Characters/Prisoner/MMD/Prisoner.pmx) · [动作](Characters/Prisoner/MMD/Prisoner.vmd) · [使用说明](Characters/Prisoner/MMD/README.md)。依据用户给出的第 1 至 4 张截图与设定图重建，断角和提灯以持灯截图为准。

**本地 STL · 人物与底座。** Repcon 的静态雕塑与底座已分开保存。人物约 172 万个三角面，无骨骼。领取页标注 CC BY-NC，使用时须署名，限非商业用途。

[人物 STL](Characters/Prisoner/Prisoner%20Model.stl) · [底座 STL](Characters/Prisoner/Prisoner%20Model%20Basic%20Base.stl) · [原包](Characters/Prisoner/The-Prisoner.zip) · [作者原页](https://cults3d.com/en/3d-model/art/the-prisoner-repcon)

### 挪麦人 · 所莱内姆 / Solanum

在量子卫星第六个位置，她向主角提出有关观察者的问题。收到最初信号的是艾斯科尔所在的一代，定位眼的是后代留下的工程。

**已按两张用户提供的图重建。** 三枚目镜、袍摆和手杖按用户上传的截图与设定图重建。41 根骨骼，采用 FK 绑定，通用舞蹈动作需要重定向。 未使用原先收集的第三方肖像、面具或 STL 来制作角色。

[所莱内姆 PMX](Characters/Solanum/Solanum.pmx) · [动作 VMD](Characters/Solanum/Solanum.vmd) · [使用说明](Characters/Solanum/README.md) · [预览](Characters/Solanum/Preview/Solanum-Motion.mp4) · [Blender 工程](Characters/Solanum/Solanum.blend)

以下单独收录的参考素材继续沿用各自的使用条件。

 [整根手杖](Props/Solanum-Staff/nomai_staff_full_p2stl.stl) · [挪麦面具](Models/Nomai-Mask-Tribute.glb) · [肖像](Reference/Solanum-DavidBurt.jpg) · [DavidBurt](https://www.newgrounds.com/art/view/davidburt/solanum-outer-wilds) · [CC BY-NC-ND 3.0](https://creativecommons.org/licenses/by-nc-nd/3.0/)

[挪麦人皮肤](Reference/outer_wilds_travelers.mcpack) · [量子卫星问答](https://wiki.biligame.com/outerwilds/%E6%89%80%E8%8E%B1%E5%86%85%E5%A7%86%E7%9A%84%E5%9B%9E%E7%AD%94)

### 哈斯人 · 小哈斯 / The Hatchling

主角和哈尔共同开发的翻译工具让前人的文字重新可读。小哈斯把坐标和高级跃迁核心带回那艘最早收到信号的飞船。

**本地 MMD 工程**　[小哈斯便服版](Characters/Hatchling/MMD/Casual/Hatchling.pmx) · [小哈斯宇航服版](Characters/Hatchling/MMD/Suit/HatchlingSuit.pmx)。依据用户给出的第 5 至 9 张游戏截图与同人绑定展示图重建。[参考图来源与作者](Production/References.md)。新模型均未调用下载的 Maya 或 STL 网格。

**原 Maya 绑定。** Thomas Godechot 的 Maya 2020+ 测试版含便服与宇航服。已验证 MA 文件与配套 JSON。仅供个人非商业项目，禁止转发模型源文件。

[MA 场景](Characters/Hatchling/hatchling_26.12.01.ma) · [控制面板](Characters/Hatchling/hatchling_picker_26.12.02.json) · [原包](Characters/Hatchling/hatchling_26.12.01.zip) · [作者授权](https://thomasgodechot.gumroad.com/l/hatchling)

## 其他关键人物

- **鹿人群像 · 先行者与守卫**　保留两次集体反应。先聚到望远镜前，再退到光圈以外。给屏蔽信号的决定留出恐惧和失去家园的背景。项目已备有[双角鹿人群演](Production/Resident/Resident.pmx)和[挪麦群演](Production/Nomai/Nomai.pmx)。　[族群史](https://wiki.biligame.com/outerwilds/%E5%A4%96%E6%98%9F%E7%AB%99%E5%B1%85%E6%B0%91) · [外星站空间设计](https://ghostygus.artstation.com/projects/NxnkA5) · [密封库造型](https://sketchfab.com/3d-models/outer-wilds-echoes-of-the-eye-vault-861be98042494f009d594c53b280a6df)

- **艾斯科尔与费利克斯 · Escall / Filix**　在收到信号时，舰长决定立刻跃迁，费利克斯还想留时间发出消息。可借舰桥录音文字和未发出的联络表现二人的分歧。没有确认独立人物模型。　[舰桥记录](https://wiki.biligame.com/outerwilds/%E9%A3%9E%E8%88%B9%E4%B8%8B%E5%B1%82%E7%9A%84%E5%BD%95%E9%9F%B3%E5%86%85) · [挪麦飞船](https://sketchfab.com/3d-models/nomai-vessel-ef9b9ecb73fc4722b47df297d3de69a4)

- **珀克与普利维特 · Poke / Privet**　珀克复现高级跃迁核心。普利维特负责跟踪探测器。让后来的主角依次看到两人的工作成果，保留一个无人应答的控制台。没有确认独立人物模型。　[核心来历](https://wiki.biligame.com/outerwilds/%E9%AB%98%E7%BA%A7%E8%B7%83%E8%BF%81%E6%A0%B8%E5%BF%83) · [跟踪模块职责](https://wiki.biligame.com/outerwilds/%E6%99%AE%E5%88%A9%E7%BB%B4%E7%89%B9) · [定位记录](https://wiki.biligame.com/outerwilds/%E6%8E%A2%E6%B5%8B%E5%99%A8%E8%B7%9F%E8%B8%AA%E6%A8%A1%E5%9D%97)

- **哈尔与加布罗 · Hal / Gabbro**　哈尔与主角共同开发翻译工具。加布罗同样保留了循环记忆。一个负责让古代文字变得可读，一个让主角知道自己并非独自经历循环。加布罗另有[坐姿演奏版](Production/Gabbro/Gabbro.pmx)，哈尔只有形象参考。[头部装备](Models/Gabbro-Portrait.glb)　[翻译工具](https://wiki.biligame.com/outerwilds/%E5%93%88%E5%B0%94%E7%9A%84%E5%AF%B9%E8%AF%9D) · [加布罗](https://wiki.biligame.com/outerwilds/%E5%8A%A0%E5%B8%83%E7%BD%97) · [村民原画](https://skings.artstation.com/projects/VdYDYb)

- **瑞拜克与探险队 · Riebeck**　让瑞拜克的班卓琴代表仍在旅途中的同伴。lzyassoul 的同人模型标注含骨架，作者建议用 GLB 或 glTF，另注非商业同人。本地皮肤包收录 Chert、Esker、Feldspar、Gabbro 及 Riebeck。　[本地 GLB](Models/Riebeck.glb) · [GLB 原包](Models/Originals/Riebeck.zip) · [绑定原页](https://sketchfab.com/3d-models/outer-wilds-riebeck-fully-riggedarmature-1b2246ee89c24ba587773d43e8975a1f) · [本地皮肤包](Reference/outer_wilds_travelers.mcpack) · [瑞拜克资料](https://wiki.biligame.com/outerwilds/%E7%91%9E%E6%8B%9C%E5%85%8B)

## 配乐

- **器乐音色库 · FluidR3 GM**　[SoundFont 文件](Music/FluidR3/FluidR3_GM.sf2)由 Frank Wen 制作，取自 Ubuntu 的 `fluid-soundfont-gm` 3.1-5.3 包。可用 FluidSynth 演奏 MIDI。音色库按 MIT 许可使用，见[原作者署名和许可文本](Music/FluidR3/LICENSE.txt)。

- **本地配乐 · Echoes of the Eye**　MikoWorks 钢琴翻奏，实测 153.31 秒。原文件未裁剪。成片按目标时长在片内收尾。　[播放文件 MP3](Music/MikoWorks/mp3/13.%20Echoes%20of%20the%20Eye.mp3) · [MIDI](Music/MikoWorks/midi/13.%20Echoes%20of%20the%20Eye.mid) · [作者说明](https://www.youtube.com/watch?v=hi87-ewkY-w&t=1940s)

- **群像参考 · Travelers’ Encore**　同一专辑的第 15 首，约 3 分 59 秒，包含幽禁者的主题。整曲超出片长，作为群像段落的选曲参考。　[MP3](Music/MikoWorks/mp3/15.%20Travelers%27%20Encore.mp3) · [MIDI](Music/MikoWorks/midi/15.%20Travelers%27%20Encore.mid)

- **使用前请看随附说明**　翻奏者允许在公开视频中使用这些录音，须署名 MikoWorks 并附其频道。不得售卖翻奏或其混音。原曲作者为 Andrew Prahlow，原作相关权利独立。　[原始说明](Music/MikoWorks/mp3/22.%20READ%20ME.txt) · [MikoWorks](https://www.youtube.com/@miko-works) · [专辑来源](https://drive.google.com/drive/folders/1rNNbTWx2MqC6nPVpZePOPSLWWCdlET-R?usp=sharing) · [MIDI 来源](https://drive.google.com/drive/folders/1FN7ZoEBkxMw0CwSM_fsnTT53cwycDXoD?usp=sharing)

## 分镜与剧情来源

[150 秒分镜](shots-150s.csv)与[九段场景时间表](Production/Timeline.csv)按 30 fps 编排，首帧为 1，末帧为 4,500。秒数出点不含，帧号首尾均含。

**剧情依据**　[事件顺序与自然超新星](https://wiki.biligame.com/outerwilds/%E5%AE%87%E5%AE%99%E4%B9%8B%E7%9C%BC) · [第 9,318,054 次探测](https://wiki.biligame.com/outerwilds/%E6%8E%A2%E6%B5%8B%E5%99%A8%E8%B7%9F%E8%B8%AA%E6%A8%A1%E5%9D%97) · [观察者之问](https://wiki.biligame.com/outerwilds/%E6%89%80%E8%8E%B1%E5%86%85%E5%A7%86%E7%9A%84%E5%9B%9E%E7%AD%94) · [最后的跃迁](https://wiki.biligame.com/outerwilds/%E9%A3%9E%E8%88%B9) · [游戏同人政策](https://www.mobiusdigitalgames.com/fan-content-policy.html)

## 美术与配布入口

- **外星站 · 绿火与投影**　用成排的灯和巨大的环形建筑衬出幽禁者独自行动时的尺度。以下为制作团队作品展示或在线造型参考。　[环境美术](https://jonoppenheimer.artstation.com/projects/8wkkZm) · [道具设计](https://kindradantone.artstation.com/projects/rAxJyL) · [提灯参考](https://sketchfab.com/3d-models/outer-wilds-echoes-of-the-eye-artifact-960532beeda643228d0b9609733cb418) · [放映装置](https://sketchfab.com/3d-models/cinematographe-echoes-of-the-eye-outer-wilds-f6d0ad6c4cee4b2388abe7d536361e16)

- **挪麦 · 遗址与记录**　区分舰桥那一代和本地出生的所莱内姆。舰桥从整洁、破损到重新点亮，保持相同视角。　[遗迹道具](https://ghostygus.artstation.com/projects/5Lqw8) · [星球环境](https://laracolson.artstation.com/projects/8l32Pw) · [所莱内姆同人画](https://aceiestartist.artstation.com/projects/18aGlo) · [舰桥与坐标](https://wiki.biligame.com/outerwilds/%E9%A3%9E%E8%88%B9)

- **哈斯 · 手工工具**　把主角的手套、翻译工具、飞船日志和同伴的乐器放在近景里。原画与在线预览只用于核对造型。　[道具原画](https://skings.artstation.com/projects/qAB6Xz) · [翻译器参考](https://sketchfab.com/3d-models/text-translator-009799dbf91a4642a572777f82f0221f) · [飞船日志](https://sketchfab.com/3d-models/outer-wilds-shiplog-bcae6f8235df4f13a8930669862440d0) · [埃斯克造型](https://sketchfab.com/3d-models/esker-outer-wilds-8e26554f9e7b4f05805b8b632df5ddd6)

- **两包造型参考 · 已下载**　Greenpixl 皮肤的社区基岩版收录八种造型，包括幽禁者、挪麦人和小哈斯。中微子夹心饼干的模组包另含普通鹿人和主角的不同服装。两者用于个人造型参考，未核实跨平台动画使用许可。　[八种皮肤](Reference/outer_wilds_travelers.mcpack) · [模组原包](Reference/outer_wilds-1.0.0.zip) · [皮肤原帖](https://www.reddit.com/r/outerwilds/comments/qi1ods/i_made_outer_wilds_characters_as_minecraft_skins/) · [模组原页](https://github.com/NeutrinoBiscuit/outerwilds_mc_tlm_mod_pack/releases/tag/v1.0.0)

- **通用动作库 · 已下载**　Quaternius 的 CC0 无根位移版。Blender 实测有 120 段动作，包括环视、坐下、起身和步行。适配角色需要骨骼重定向。　[下载 GLB](Motions/Quaternius/UAL1.glb) · [作者页面](https://quaternius.com/packs/universalanimationlibrary.html)

- **MMD 辅助动作**　PAC_MMD 的日常动作和 DiSK 的眼动与呼吸。25 个文件有附加骨骼名截断，详见动作索引。原包内共 207 个 VMD 与 30 个 VPD，已检查压缩包和文件头。日常动作需全亲与上半身 2 骨骼。　[Eyedart_Breath_motion_v1.1.zip](Motions/Eyedart_Breath_motion_v1.1.zip) · [汎用モーション集.zip](Motions/%E6%B1%8E%E7%94%A8%E3%83%A2%E3%83%BC%E3%82%B7%E3%83%A7%E3%83%B3%E9%9B%86.zip) · [日常动作](https://bowlroll.net/file/106905) · [眼动与呼吸](https://bowlroll.net/file/231043)

## 首批六件主题模型

Sketchfab 缩略图由各位作者发布，保留原貌，作品和许可以卡片所列页面为准。下方列出逐项导入结果与本地路径。原画、打印文件和在线展示不等于获得模型的动画使用许可。对角色资料的检索结果与实测过的本地素材请分开看。

- [Nomai vessel](https://sketchfab.com/3d-models/nomai-vessel-ef9b9ecb73fc4722b47df297d3de69a4) · [IroDemi](https://sketchfab.com/IroDemi) · [CC Attribution 4.0](https://creativecommons.org/licenses/by/4.0/)　两次跃迁共用同一艘母舰。原件含船体、玻璃和金属三组网格。内景另见[初航舰桥](Production/Library/Bridge/Bridge.blend)和[重返舰桥](Production/Library/Return/Return.blend)。

- [Outer Wilds – Riebeck (Fully Rigged/Armature)](https://sketchfab.com/3d-models/outer-wilds-riebeck-fully-riggedarmature-1b2246ee89c24ba587773d43e8975a1f) · [lzyassoul](https://sketchfab.com/lzyassoul) · [CC Attribution 4.0](https://creativecommons.org/licenses/by/4.0/)　原包内的 GLB 有 53 根骨骼，站点转换版多一个根节点。身体有蒙皮，班卓琴独立。两版均无内置动作，套用 VMD 需另做骨骼映射。仅用于非商业同人。

- [Outer Wilds | Hearthians Space Ship](https://sketchfab.com/3d-models/outer-wilds-hearthians-space-ship-9b023a12014540d38e077aaba09d204e) · [IroDemi](https://sketchfab.com/IroDemi) · [CC Attribution 4.0](https://creativecommons.org/licenses/by/4.0/)　哈斯人日常航行用。GLB 内嵌 4 张图像，原始 FBX 的贴图路径需重连。最后的跃迁使用挪麦飞船。

- [Outer Wilds – Golden Nomai Mask (Fan Art)](https://sketchfab.com/3d-models/outer-wilds-golden-nomai-mask-fan-art-416da42617044e859bae08b677c42c39) · [lzyassoul](https://sketchfab.com/lzyassoul) · [CC Attribution 4.0](https://creativecommons.org/licenses/by/4.0/)　作者原包内是静态 GLB，使用金色材质，无外部贴图。它是道具，不能替代所莱内姆全身模型。

- [Signalscope](https://sketchfab.com/3d-models/signalscope-8274601a61e74be681b778d76fc38b6f) · [aguzin](https://sketchfab.com/aguzin) · [CC Attribution 4.0](https://creativecommons.org/licenses/by/4.0/)　适合表现同伴的乐声。GLB 内嵌 5 张贴图，原始 FBX 的 Maya 材质连接在 Blender 中需复核。

- [Eastman EBJ-WL banjo](https://sketchfab.com/3d-models/eastman-ebj-wl-banjo-49f4e93d6d0f4253a257c0391abe7d0f) · [AndreuMartiBas](https://sketchfab.com/AndreuMartiBas) · [CC Attribution 4.0](https://creativecommons.org/licenses/by/4.0/)　GLB 内嵌 3 张 4K 贴图。原包的 OBJ 在第二层压缩包里，需另接贴图。瑞拜克也自带一把琴。

## 第三方模型、打印道具与肖像

[查看道具图册](index.html#new)

媒体文件保留作者版本。5 份 GLB 和 39 份 STL 已在 Blender 4.5.17 中逐个导入，2 份 BLEND 只读取了网格。6 个打印原包通过 ZIP 校验。F3D 尚未在 Fusion 中打开。未在原生 MMD 中验证这些新增模型。

[DavidBurt 的所莱内姆肖像，保留原始 JPG。仅供署名、非商业、原样参考。请勿裁改、贴到模型上或用它生成角色。](https://www.newgrounds.com/art/view/davidburt/solanum-outer-wilds) · [CC BY-NC-ND 3.0](https://creativecommons.org/licenses/by-nc-nd/3.0/)

- **所莱内姆的手杖**　[L1arParadox](https://www.printables.com/model/1434671-solanums-staff-outer-wilds) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 5 份 STL · 无绑定。整件和四个分件均已导入。整件有 5,606 个三角面，作者按缩小比例制作。入镜前需缩放、上材质并与手部对位。　[整件 STL](Props/Solanum-Staff/nomai_staff_full_p2stl.stl) · [原包](Props/Solanum-Staff/solanums-staff-outer-wilds-model_files.zip) · [说明 PDF](Props/Solanum-Staff/Creator-sheet.pdf)
- **挪麦面具 · 旅行装束参考**　[Meleagors（GLB 署名 artikora）](https://sketchfab.com/3d-models/nomai-mask-outer-wilds-tribute-292a4f79b9514f0ca02fe4d1679ed528) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · 1,241,114 三角面 · 4 张内嵌图像 · 无骨骼。带贴图和星空背景，面具网格名为 SM_NomaiMask。该文件不含所莱内姆的身体和骨架。　[GLB](Models/Nomai-Mask-Tribute.glb)
- **哈斯人的挪麦翻译器**　[Andrew_Cyber_Nerd](https://www.printables.com/model/113150-nomai-translator-outer-wilds) · [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) · 23 份 STL · 无绑定。23 个 STL 含机身、显示器、手柄和墙架。各部件分散排放，需要组装和上材质。原包未附说明中提到的屏幕文字 PDF。　[面板 STL](Props/Translator/main_faceplate.stl) · [原包](Props/Translator/nomai-translator-outer-wilds-model_files.zip) · [说明 PDF](Props/Translator/Creator-sheet.pdf)
- **幽禁者的封印舱**　[HaughtyGrayAlien](https://www.printables.com/model/407192-outer-wilds-echoes-of-the-eye-sealed-vault) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · 4 份 STL · 无绑定。作者重新设计了舱体和三枚封印。四个网格独立，导入后封印与舱体相隔一段距离，需对位。未附绿光材质和开合动作。　[舱体 STL](Props/Sealed-Vault/Vault.stl) · [原包](Props/Sealed-Vault/outer-wilds-echoes-of-the-eye-sealed-vault-model_files.zip) · [说明 PDF](Props/Sealed-Vault/Creator-sheet.pdf)
- **跃迁核心 · 外壳**　[L1arParadox](https://www.printables.com/model/1700029-warp-core-outer-wilds) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 2 份 STL · 无绑定。主体和顶部分成两个文件，需对位。作者未提供内部构造。原件只含外壳。取芯镜头可用[灰烬双星计划内部](Production/AshTwin/AshTwin.blend)。　[主体 STL](Props/Warp-Core/warp_core_main.stl) · [原包](Props/Warp-Core/warp-core-outer-wilds-model_files.zip) · [说明 PDF](Props/Warp-Core/Creator-sheet.pdf)
- **挪麦壁灯**　[L1arParadox](https://www.printables.com/model/1440283-nomai-torch-wall-mount-outer-wilds) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 1 份 STL · 2 份 BLEND · 无绑定。有壁挂件 STL 及灯体和底座两份 Blender 文件。检查了两个文件的网格。场景灯光需另设。　[灯体 BLEND](Props/Nomai-Torch/nomai_torch_full_p1.blend) · [原包](Props/Nomai-Torch/nomai-torch-wall-mount-outer-wilds-model_files.zip) · [说明 PDF](Props/Nomai-Torch/Creator-sheet.pdf)
- **宇宙之眼坐标挂件**　[Bart](https://www.printables.com/model/1045757-outer-wilds-coordinates) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · 4 份 STL · 1 份 F3D · 无绑定。含两种大小、两种底面的 4 个 STL 及 Fusion 设计文件。挂件用于核对符号。输入台见[舰桥坐标工程](Production/Coordinates/Coordinates.blend)。　[平底版 STL](Props/Coordinates/ow-coords_flat_bottom.stl) · [原包](Props/Coordinates/outer-wilds-coordinates-model_files.zip) · [说明 PDF](Props/Coordinates/Creator-sheet.pdf)
- **加布罗的头盔和围巾**　[Pyraraptor](https://sketchfab.com/3d-models/gabbro-portrait-34440b52fc63415cb689a69541b851dd) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · 19,318 三角面 · 9 张内嵌图像 · 无骨骼。只有头部装备。可核对配色和材质，另有[本项目演奏版](Production/Gabbro/Gabbro.pmx)。　[GLB](Models/Gabbro-Portrait.glb)
- **月面营地**　[Kirren](https://sketchfab.com/3d-models/outer-wilds-moon-camp-3e328ec0ce5442978a640cc77140ca58) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · 23,330 三角面 · 7 张内嵌图像 · 无骨骼。包括木板、窗户和管道等 143 个网格。可作哈斯营地布景参考。第六段另用[月岸布景](Production/Scenes/S06.blend)。　[GLB](Models/Moon-Camp.glb)
- **烤棉花糖的树枝**　[Maxitaxx](https://sketchfab.com/3d-models/marshmallow-stick-5b52a3e2c43044619f221777b9342ea2) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · 999,666 三角面 · 0 张内嵌图像 · 无骨骼。独立的树枝与棉花糖网格。原作按概念图雕刻，接近一百万个三角面，远景可先用简化物体预演。　[GLB](Models/Marshmallow-Stick.glb)
- **黑棘星鮟鱇鱼**　[lzyassoul](https://sketchfab.com/3d-models/outer-wilds-angler-fish-bf8b033488ba4d54b61d3856f25493d5) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · 31,764 三角面 · 3 张内嵌图像 · 无骨骼。单一网格，无追逐动画。发布页没有说明原网格的制作来源，暂作造型参考，不计入可直接使用的镜头。　[GLB](Models/Anglerfish.glb)

Sketchfab 预览取自各作品的公开缩略图。打印件照片取自各自原包中的 Creator-sheet.pdf，未对模型和预览图重新制作或修改。CC BY 需署名，BY-NC 限非商业，BY-SA 要求改作按相同条件分享。各项以原作者链接为准。

## 本地通用道具与测试

这些通用模型可以用来预演镜头距离或补景。这些道具不含角色。角色和翻奏另见上方本地目录。

14 件通用静物均有 GLB 和 PMX 版本，采用 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。太空道具来自 Quaternius 的 [Ultimate Space Kit](https://quaternius.com/packs/ultimatespacekit.html) 及[其公开镜像](https://github.com/tilakpatell/tilakverse-assets/tree/main/quaternius/ultimate-space-kit)，其余道具来自 Poly Pizza。静态 PMX 以单根骨骼「全ての親」控制移动和旋转，部分材质读取同目录 PNG。柴堆不含火焰。

逐件用 Blender 4.5.17 LTS 和 MMD Tools 导入 PMX，并用 Blender glTF 导入器读取 GLB。28 个文件的三角面数均符合预期，贴图未缺失。14 个 PMX 都有根骨骼。声音和星图经 FFmpeg 解码验证。尚未在原生 MMD 里播放，未验证站外角色绑定或音乐使用许可。

| 文件名 | 内容 | 作者与来源 | 三角面 |
| --- | --- | --- | --- |
| Bonfire | 石圈与柴堆 | [Quaternius](https://poly.pizza/m/Azj9hJwwwG) | 602 |
| Log | 圆木 | [Quaternius](https://poly.pizza/m/L4E32Wee6C) | 202 |
| Lantern | 提灯 | [Kay Lousberg](https://poly.pizza/m/CtHBJ1ufeW) | 264 |
| Tent | 帐篷 | [Quaternius](https://poly.pizza/m/5Q7qIrfDxA) | 784 |
| Pines | 松林 | [Quaternius](https://poly.pizza/m/oYtDty0fR6) | 3,666 |
| Campfire | 野营锅架 | [Kenney](https://poly.pizza/m/i6UFAevfcu) | 641 |
| Roof_Radar | 碟形天线 | [Quaternius](https://quaternius.com/packs/ultimatespacekit.html) | 972 |
| Rock_Large_1 | 岩石 | [Quaternius](https://quaternius.com/packs/ultimatespacekit.html) | 222 |
| Planet_1 | 蓝绿星 | [Quaternius](https://quaternius.com/packs/ultimatespacekit.html) | 2,672 |
| Planet_2 | 河谷星 | [Quaternius](https://quaternius.com/packs/ultimatespacekit.html) | 2,720 |
| Planet_3 | 环坑卫星 | [Quaternius](https://quaternius.com/packs/ultimatespacekit.html) | 2,400 |
| Planet_7 | 双环行星 | [Quaternius](https://quaternius.com/packs/ultimatespacekit.html) | 2,010 |
| Planet_10 | 红环星 | [Quaternius](https://quaternius.com/packs/ultimatespacekit.html) | 2,586 |
| Planet_11 | 熔岩星 | [Quaternius](https://quaternius.com/packs/ultimatespacekit.html) | 2,178 |

## 星空和声音

- [Deep Star Maps 2020](https://svs.gsfc.nasa.gov/4851/) 的 starmap_2020_4k.exr，4096 × 2048，适合 Blender 环境纹理。选材册使用同一来源的 JPG 预览。建议署名 NASA/Goddard Space Flight Center Scientific Visualization Studio · Ernie Wright · Gaia DR2 — ESA/Gaia/DPAC。参见 [NASA 媒体指南](https://www.nasa.gov/nasa-brand-center/images-and-media/)。
- [Fireplace Sound loop](https://opengameart.org/content/fireplace-sound-loop) / PagDev / CC0，fire.wav，44.1 kHz 双声道，约 29.26 秒。
- [Static](https://opengameart.org/content/static) / xhunterko / CC0，ScatterNoise1.mp3，44.1 kHz 单声道，约 30.04 秒。
- [Mobius Digital 同人政策](https://www.mobiusdigitalgames.com/fan-content-policy.html)鼓励免费非官方作品，发布时标明非官方，涉及剧情请标注剧透。曲目、翻奏、人物模型和舞蹈分别核对权利。不要将选材页面或他人的配布包作为自制素材二次发布。

## 首批六件主题模型的导入检查

首批 6 件模型都有可直接导入的 GLB，Models/Originals 保留 6 份作者原包。12 份文件均通过压缩或格式检查，模型均已在 Blender 4.5.17 试导入。下表按直接导入版统计，GLB 的内嵌图像可读，未发现丢失纹理。面数根据文件导入后统计，可能和站点摘要略有差异。没有改写 GLB 内的几何、材质或骨骼。模型需要在 Blender 中使用或另作格式适配。

| 模型 | 文件 | Blender 三角面 | 内嵌图像 | 骨骼 |
| --- | --- | ---: | ---: | ---: |
| 挪麦飞船 · 船体外观 | [本地 GLB](Models/Nomai-Vessel.glb) · [FBX 原包](Models/Originals/Nomai-Vessel.zip) | 20,942 | 1 | 0 |
| 瑞拜克 · 哈斯人 | [本地 GLB](Models/Riebeck.glb) · [GLB 原包](Models/Originals/Riebeck.zip) | 15,079 | 7 | 54 |
| 木炉星飞船 | [本地 GLB](Models/Hearthian-Ship.glb) · [FBX 原包](Models/Originals/Hearthian-Ship.zip) | 109,863 | 4 | 0 |
| 挪麦面具 | [本地 GLB](Models/Golden-Nomai-Mask.glb) · [GLB 原包](Models/Originals/Golden-Nomai-Mask.zip) | 8,181 | 0 | 0 |
| 信号镜 | [本地 GLB](Models/Signalscope.glb) · [FBX 原包](Models/Originals/Signalscope.zip) | 57,292 | 5 | 0 |
| 班卓琴 | [本地 GLB](Models/Banjo.glb) · [OBJ 原包](Models/Originals/Banjo.zip) | 25,400 | 3 | 0 |

原包保留作者的目录结构。木炉星飞船的 FBX 需要重新连接 textures 下的贴图。班卓琴原包有两层压缩，OBJ 单独导入时不会带入同包图像。信号镜 FBX 中部分 Maya 颜色连接未被 Blender 导入。建议优先使用对应的本地 GLB。

瑞拜克的身体网格有 7,941 个顶点带蒙皮权重。作者原包中的 source/RiebeckModel.glb 有 53 根骨骼，保留原骨骼名与独立的 Banjo 网格。站点转换版 Riebeck.glb 额外包含一个根节点，合计 54 根。两版均已用 Blender 检查，未进行 VMD 重定向或动作播放测试。建议绑定时从作者原包开始。

## 幽禁者的本地 STL 文件

- [人物](Characters/Prisoner/Prisoner%20Model.stl) · [独立底座](Characters/Prisoner/Prisoner%20Model%20Basic%20Base.stl) · [原始压缩包](Characters/Prisoner/The-Prisoner.zip) · [Repcon 作者页](https://cults3d.com/en/3d-model/art/the-prisoner-repcon)
- 领取金额为 0 欧元。Cults3D 领取页标注 CC BY-NC，限非商业使用并署名 Repcon。建议片尾注明 The Prisoner / Repcon / Cults3D / CC BY-NC，并附作者页。如有改动请注明。游戏相关权利另按原作方规定核对。
- 压缩包内是独立的人物和底座。人物原文件含 1,715,494 个三角面，Blender 4.5.17 在导入时自动忽略了 365 个重复三角面，导入后剩 1,715,129 个。底座有 572 个三角面。两个 STL 均按作者原文件保存，没有写回修改。它们是静态打印件，不含材质贴图、骨骼或 VMD 动作。


## 未收录的候选

[所莱内姆全身雕塑](https://www.crealitycloud.com/model-detail/solanum-nomai-figure-stl)和[群像包](https://cults3d.com/en/3d-model/game/outer-wilds-explorers)在检索时需要付费，未购买。[DLC 灯具](https://www.thingiverse.com/thing:7209037/files)未取得可验证的本地模型。

## 来源补充

- [Greenpixl 皮肤原帖](https://www.reddit.com/r/outerwilds/comments/qi1ods/i_made_outer_wilds_characters_as_minecraft_skins/) · [基岩版社区打包下载](https://www.mediafire.com/file/gdzre7wvk8z5puj/outer_wilds_travelers.mcpack/file)
- [Quaternius 动作库原页](https://quaternius.com/packs/universalanimationlibrary.html) · [CC0 公开镜像](https://github.com/tilakpatell/tilakverse-assets/tree/main/quaternius/universal-animation-library)
