# 小哈斯 · 便服

参考第 5、7、8 张图。便服版保留上下两对眼睛、额头和手臂斑点、缺口耳与三指。翻领、三组交叉系带、卷袖、衣身及右膝补丁按站立截图制作。灰度近景用于校对眼间距和嘴形。

[正面](Hatchling.png) · [侧面](Preview/Side.png) · [背面](Preview/Back.png) · [特写](Preview/Detail.png) · [动作姿势](Preview/Pose.png) · [八格对照](Preview/Hatchling-Views.png) · [四秒视频](Preview/Hatchling-Motion.mp4)

## 使用

1. 在 MMD 中加载 [Hatchling.pmx](Hatchling.pmx)，选中该角色后导入 [Hatchling.vmd](Hatchling.vmd)，播放第 0 至 119 帧。动作每秒 30 帧。
2. 在 Blender 里打开 [Hatchling.blend](Hatchling.blend)，播放第 1 至 120 帧。单独并入其他场景时追加集合 `Hatchling | asset`。自带摄影棚在 `Hatchling | Lighting`。重做表演前可先备份动作 `Hatchling | A distant light`，再解除关联并清除姿势变换。
3. [Hatchling.glb](Hatchling.glb) 包含静止姿态、材质和蒙皮骨架，未嵌入动画。三种模型都无需外置贴图。

## 按镜头摆姿

示例动作中，小哈斯转动目光、抬起右掌、稍微低头，再收回手。适合检查雕像睁眼或接过石板之前的视线。

- 上排瞳孔由 `右目`、`左目` 控制，下排由 `右下目`、`左下目` 控制。参考示例中的小幅平移，视线大幅移动时检查眼眶边缘。`あご` 控制下唇的小幅变化。
- 每手三指，分别是 `親指`、`人指`、`中指`。左右手均分为近节和末节。持石板前先调手腕，再弯曲手指。
- 便服和宇航服的主干、手臂、腿部使用同一组关节位置。两套衣服的指尖、表情和装备另设控制。切换服装时再对齐抓握点。

## 检查范围

- 共 41 根骨骼、55,734 个三角面、26 种材质。初始姿态含装备总高约 1.73 米，按项目比例估算。
- 使用 Blender 4.5.17 LTS 回读工程和 GLB，通过 mmd_tools 重新导入 PMX 与 VMD。对比全部 120 帧的骨骼变换并抽检蒙皮顶点。在 Blender 工程逐帧检查脚底贴地和 41 组易穿插部件，未检出这些配对相交。详见 [QA.json](QA.json)。
- 采用 FK 骨架、BDEF1 与 BDEF2 蒙皮。没有脚部 IK、自动布料物理或口型变形。通用舞蹈需要按比例与初始姿势重定向。检查只覆盖随附动作，未在 Windows 原生 MMD 试播。
- MP4 使用回读后的 PMX 和 VMD，在 Blender 中重新套用同名材质与摄影棚灯光，以每秒 15 帧输出，无声音。原生 MMD 的光泽、阴影及发光表现会有差异。
