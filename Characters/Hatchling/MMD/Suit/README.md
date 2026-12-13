# 小哈斯 · 宇航服

参考第 6、8、9 张图。围巾、反光面罩、三指手套和靴子按穿着状态制作。背面以斜侧图为主，补全了睡垫、支架、气瓶和喷口之间的连接。宇航服为独立模型，面罩后没有另藏一颗可切换的便服头。

[正面](HatchlingSuit.png) · [侧面](Preview/Side.png) · [背面](Preview/Back.png) · [特写](Preview/Detail.png) · [动作姿势](Preview/Pose.png) · [八格对照](Preview/HatchlingSuit-Views.png) · [四秒视频](Preview/HatchlingSuit-Motion.mp4)

## 使用

1. 在 MMD 中加载 [HatchlingSuit.pmx](HatchlingSuit.pmx)，选中该角色后导入 [HatchlingSuit.vmd](HatchlingSuit.vmd)，播放第 0 至 119 帧。动作每秒 30 帧。
2. 在 Blender 里打开 [HatchlingSuit.blend](HatchlingSuit.blend)，播放第 1 至 120 帧。单独并入其他场景时追加集合 `HatchlingSuit | asset`。自带摄影棚在 `HatchlingSuit | Lighting`。重做表演前可先备份动作 `HatchlingSuit | A distant light`，再解除关联并清除姿势变换。
3. [HatchlingSuit.glb](HatchlingSuit.glb) 包含静止姿态、材质和蒙皮骨架，未嵌入动画。三种模型都无需外置贴图。

## 按镜头摆姿

示例动作保持便服版的转头与抬掌节奏，同时让腰包和红旗轻微摆动。可用来检查戴手套操作坐标台时的轮廓。

- `頭` 控制整顶头盔，侧面气管在头盔与背包之间做了混合蒙皮。转头过大时留意围巾和气管。
- `襟巻` 控制围巾，`腰袋` 控制系绳小包，`背負具` 控制外架和气瓶，`三角旗` 控制红旗。喷口不含粒子特效。
- 手套沿用三指结构。戴手套后的指尖更厚，抓取核心或按下开关前需校准位置。需要露脸时改用便服版。

## 检查范围

- 共 40 根骨骼、81,514 个三角面、36 种材质。初始姿态含装备总高约 1.83 米，按项目比例估算。
- 使用 Blender 4.5.17 LTS 回读工程和 GLB，通过 mmd_tools 重新导入 PMX 与 VMD。对比全部 120 帧的骨骼变换并抽检蒙皮顶点。在 Blender 工程逐帧检查脚底贴地和 86 组易穿插部件，未检出这些配对相交。详见 [QA.json](QA.json)。
- 采用 FK 骨架、BDEF1 与 BDEF2 蒙皮。没有脚部 IK、自动布料物理或口型变形。通用舞蹈需要按比例与初始姿势重定向。检查只覆盖随附动作，未在 Windows 原生 MMD 试播。
- MP4 使用回读后的 PMX 和 VMD，在 Blender 中重新套用同名材质与摄影棚灯光，以每秒 15 帧输出，无声音。原生 MMD 的光泽、阴影及发光表现会有差异。
