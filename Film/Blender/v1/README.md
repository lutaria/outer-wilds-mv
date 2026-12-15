# 信号抵达之后 · v1

[两版索引](../README.md)　·　[本地放映页](Output/Play.html)　·　[MP4](Output/out-wilds-mv-v1.mp4)　·　[WebM](Output/out-wilds-mv-v1.webm)　·　[WAV](Output/out-wilds-mv-v1.wav)　·　[总工程](out-wilds-mv-v1.blend)　·　[验收摘要](QA/Report.md)　·　[音乐与署名](Credits.md)

含《星际拓荒》与《Echoes of the Eye》结局剧透。片长 2 分 50 秒，1920 × 1080，30 fps。部分镜头有短暂强光。放映页可切换音频格式，点击“星河作答”可跳到幽禁者收到回信的段落。

[九段故事](Animation/Story.csv)　·　[逐镜时间表](Animation/Timeline.csv)　·　[选帧概览](Output/Overview.jpg)　·　[72 镜总览](Output/All-Shots.jpg)　·　[高清静帧](Output/Stills/)

## 打开与编辑

拉取 Git LFS 文件后，用 Blender 4.5 LTS 打开总工程。保持 Output、Audio 和项目根目录的 Sky 相对位置不变。输出新视频时请另取文件名，保留原 MP4 供剪辑读取。

| 轨道 | 内容 | 使用方式 |
| --- | --- | --- |
| 10 | 72 段成片画面 | 直接引用 MP4。剪辑取自已编码画面，重复压制会有损失。 |
| 9 | 45 组三维场景 | 默认静音。查看某段三维画面时，先关闭该段第 10 轨，再开启对应场景。 |
| 8 | [48 kHz、24 位立体声母带](Audio/Master.wav) | 默认启用。 |
| 1–7 | [拟音、环境、营火、钢琴、弦乐、管乐、竖琴和打击乐等分轨](Audio/) | 先静音第 8 轨，再开启要编辑的声部。七轨以单位增益相加可还原母带。 |

切换到对应的子场景，用 Layout 或 Animation 编辑相机、材质、灯光和角色。总工程和 [Scenes](Scenes/) 的独立文件各自保存修改。时间表中帧号从 1 开始，首尾均计入，时间码的出点不含。

[角色动作对照表](Animation/Bindings.csv)给出 64 份 VMD 的 PMX 与入点。PMX 路径相对项目根目录，VMD 路径相对本目录。MMD Tools 导入比例为 0.08，保留日文骨名。将动作第 0 帧对齐该组的全局入点。眼部缩放、物体级运动、约束和特效保存在 Blender 中。

[器乐 MIDI](Audio/The-answer.mid) 有 17 轨，使用两个 MIDI 端口。另附[逐音演奏表](Audio/Performance.csv)、[剪辑区间](Audio/edits.csv)和[配套音色库](../../../Music/FluidR3/)。

## 局部重渲

在独立工程中修改并保存后，可直接用 Blender 渲染。以下命令从本目录运行，以第 3796 帧为例。

```bash
blender -b Scenes/33-t.blend -o "$PWD/Renders/Raw/####" -F PNG -f 3796
uv run --script Scripts/finish.py --output Renders/Grade Renders/Raw/3796.png
```

[调色脚本](Scripts/finish.py)读取[光效参数](Animation/Grade.csv)，回信段的光晕在脚本内单独控制。可一次传入多张按全局帧号命名的 PNG。已有 NumPy、Pillow 和 OpenCV 的环境可用 python3 直接运行。带中文题注的镜头需用 OW_FONT 环境变量指定 Noto Sans SC 字体文件。将处理后的图像序列导入剪辑，替换相应帧段。若修改了构图，请同步调整光效参数中的 x、y 归一化坐标。
