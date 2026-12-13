# 《星际拓荒》幽禁者与小哈斯

[打开同场 Blender 工程](Prisoner-Hatchling.blend) · [按工程比例查看](../Preview/Prisoner-Hatchling.png) · [正面对照](../Preview/Prisoner-Hatchling-Front.png) · [并排播放示例动作](../Preview/Prisoner-Hatchling.mp4)

![三套模型按工程比例同场](../Preview/Prisoner-Hatchling.png)

| 模型与操作说明 | MMD 模型 | 4 秒 VMD | Blender | 交换格式 | 预览 | 骨骼 | 三角面 | 含装备高度 |
| --- | --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [幽禁者 · 持灯](Prisoner/MMD/README.md) | [Prisoner.pmx](Prisoner/MMD/Prisoner.pmx) | [动作](Prisoner/MMD/Prisoner.vmd) | [工程](Prisoner/MMD/Prisoner.blend) | [骨架 GLB](Prisoner/MMD/Prisoner.glb) | [视频](Prisoner/MMD/Preview/Prisoner-Motion.mp4) | 57 | 111,760 | 2.69 m |
| [小哈斯 · 便服](Hatchling/MMD/Casual/README.md) | [Hatchling.pmx](Hatchling/MMD/Casual/Hatchling.pmx) | [动作](Hatchling/MMD/Casual/Hatchling.vmd) | [工程](Hatchling/MMD/Casual/Hatchling.blend) | [骨架 GLB](Hatchling/MMD/Casual/Hatchling.glb) | [视频](Hatchling/MMD/Casual/Preview/Hatchling-Motion.mp4) | 41 | 55,734 | 1.73 m |
| [小哈斯 · 宇航服](Hatchling/MMD/Suit/README.md) | [HatchlingSuit.pmx](Hatchling/MMD/Suit/HatchlingSuit.pmx) | [动作](Hatchling/MMD/Suit/HatchlingSuit.vmd) | [工程](Hatchling/MMD/Suit/HatchlingSuit.blend) | [骨架 GLB](Hatchling/MMD/Suit/HatchlingSuit.glb) | [视频](Hatchling/MMD/Suit/Preview/HatchlingSuit-Motion.mp4) | 40 | 81,514 | 1.83 m |

## 开始摆姿

- MMD 加载一份 PMX 后选择同名 VMD，播放第 0 至 119 帧，每秒 30 帧。优先用每个模型自己的动作。全身和重心由 `全ての親`、`センター`、`グルーブ` 控制。
- Blender 工程可直接播放第 1 至 120 帧。同场工程包含三个独立角色集合，便服、宇航服是小哈斯的两个版本。制作单个镜头时保留所需的服装。使用单体工程追加 `角色名 | asset` 集合可避开摄影棚。模型采用材质分色与立体纹饰，无外部贴图依赖。
- 幽禁者可调眉羽、眼睛、十指、披肩和投影提灯。小哈斯便服版可调四眼，宇航服版可调头盔、围巾和背包。逐项操作与检查结果见各角色目录中的 README.md 与 QA.json。

## 适用范围

参考用户提供的 9 张截图、角色设定图和绑定演示图重新建模。角色设计来自 Mobius Digital 的《Outer Wilds》及《Echoes of the Eye》。鹿人设定参考 Ian Jacobson 的转面和表情图，小哈斯服装及背包另参考 Thomas Godechot 的 Maya 绑定展示图。未提取游戏文件，未转换现有 Maya 或 STL 网格，未使用付费模型。原图未展示的结构、游戏内暗部配色和人物实际身高按参考补全，表内数字为本工程尺寸。供本次个人同人项目使用，包内不附带原作或参考图的商用、再分发授权。

三套角色均为 FK 绑定，无脚部 IK 和自动布料模拟。样例检查了指定动作中的骨骼、部分易穿插部件及足底位置。未在 Windows 原生 MikuMikuDance 中试播。预览使用 Blender 灯光，合并视频各栏独立取景。通用舞蹈、握持其他道具和 150 秒分镜表演仍需另行调整。
