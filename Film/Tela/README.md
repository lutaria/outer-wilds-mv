# 信号抵达之后 · Tela

非官方《星际拓荒》同人动画，含本篇和《Echoes of the Eye》结局剧透。两版主片均为 1920 × 1080、30 fps、H.264，带默认 AAC-LC 立体声。

| 版本 | 观看和独立音频 | 制作文件 |
| --- | --- | --- |
| **v2 · 04:40** | [有声播放](v2/Output/Play.html) · [MP4](v2/Output/out-wilds-mv-v2.mp4) · [MOV · PCM](v2/Output/out-wilds-mv-v2-PCM.mov) · [MP3](v2/Output/out-wilds-mv-v2.mp3) · [WAV](v2/Audio/Mix.wav) | [剪辑表](v2/Edit/Cuts.csv) · [编辑说明](v2/README.md) · [静帧](v2/Output/Stills/) · [验收](v2/QA/Report.md) · [署名](v2/Credits.md) |
| **v1 · 02:50** | [有声播放](v1/Output/Play.html) · [MP4](v1/Output/out-wilds-mv-v1.mp4) · [WebM · Opus](v1/Output/out-wilds-mv-v1.webm) · [MP3](v1/Output/out-wilds-mv-v1.mp3) · [WAV](v1/Audio/Mix.wav) | [剪辑表](v1/Edit/Cuts.csv) · [编辑说明](v1/README.md) · [静帧](v1/Output/Stills/) · [验收](v1/QA/Report.md) · [署名](v1/Credits.md) |

打开相应版本的 `Output/Play.html` 即可本地播放。单独观看主片只需对应的 MP4。v2 兼容版使用未压缩 PCM 音轨，可在支持 MOV 的桌面播放器中打开。

- **v2** 由 156 张关键帧规划 80 段动作。剪辑以 `Edit/Cuts.csv` 为准。原片帧号从 0 开始，含入点、不含出点。
- **v1** 的 63 段剪辑由 `Edit/Director.psv` 和 `Edit/Select.csv` 生成。原片帧号从 1 开始，含首尾帧。

两个版本各自保留原片、候选、指令、分轨和验收记录。重剪时保留项目内的原始素材目录，使用 Git LFS 还原媒体后，在相应版本目录运行 `sha256sum -c QA/inputs.sha256` 和 `sha256sum -c QA/delivered.sha256` 可分别核对输入与交付文件。

原作 Mobius Digital，作曲 Andrew Prahlow，翻奏 [MikoWorks](https://www.youtube.com/@miko-works)。请保留署名，不得出售翻奏或混音。
