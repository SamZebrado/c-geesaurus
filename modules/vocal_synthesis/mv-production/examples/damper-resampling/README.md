# 32 只猫和 64 个频段

这是「好奇心」声音实验的代码示例：一段音频一路从原声降到 64 个等宽频段，再换为 64 个不等宽频段。64 个按钮移到画面右侧，32 只程序绘制的猫各负责相邻两格。每个频段按合成后音轨的实际能量点亮，两只爪独立响应。圆环上的键宽做了视觉压缩，便于看清；迁移前的频带尺按 Hz 真正等比绘制。

## 在本地跑通

需要 Python 3.10+、带 libx264 的 FFmpeg、Noto Sans CJK 或另一套中文字库。此目录不提供音视频或下载功能。

```sh
python -m pip install numpy scipy pillow
python fixture.py ./demo
python render.py --config demo/fixture.json --out demo/output.mp4 --iterations 8
python cats.py
```

测试素材只有扫频、人工脉冲与色板，不是原片。需要复用自己的素材时，按示例 JSON 指定本地文件：`song` 为有权使用的参考音频，`tap_audio` 为真实敲击音频，`flat_video` 为主画面，`tap_video` 为已做所需脱敏的采样近景。近景与敲击需共用时间零点；可选 `subtitles` 是本地 SRT，`subtitle_offset` 用于平移字幕时间，`video_offset` 用于把主画面对准参考音频。所有时间单位均为秒。将 `stages` 放到乐句边界，最后以 `cats_at` 指定猫咪入场时间。生产模式默认迭代 66 次，长片会比较慢；可用 `--end` 截到指定时刻检查。传 `--font` 和 `--font-index` 可更换字库。把 `--mix-cache` 指向一个新的本地文件可保存中间结果，换素材或时间轴时不要复用旧缓存。

要加上源素材开场和片尾，可从上面的视频继续：

```sh
python finish.py --config demo/fixture.json --core demo/output.mp4 --intro-start 1 --intro-duration 2 --out demo/final.mp4
```

开场只播同步的原始敲击声，画面继续使用已脱敏的近景。可另传 `--art`，把你有权使用的本地原画做成片尾卡；图片不随本项目分发。

## 具体做了什么

- 参考音频用来提取短时频谱幅度和起音时刻；真实敲击用来初始化相位、调整频谱包络与叠加短瞬态。原曲只在标明的原曲对照段播放，之后不把它的 PCM 或原相位混入。
- 将 24 kHz 音频的 1,024 个正频率点按组取均方根，再在频段中心之间插值。等宽逐档合并，不等宽版用冻结的 64 段边界，低频更细；不是用 PCA 或 ICA 成分做最后的声轨。
- 每只猫分到相邻两格。按键动画是实际音轨驱动的可视化，不是声称猫或真人实际演奏了整首曲子。采样近景从合成实际使用过的敲击里挑代表，一次显示一格视频。
- 片尾注明双爪打拍的灵感来自 Bongo Cat（[StrayRogue 与 DitzyFlama](https://github.com/Externalizable/bongo.cat#about-the-meme)）；代码内的猫全为原创程序绘制，未复制原图、模型或 GIF。

[「好奇心」实验记录：一个缓降器能唱歌吗？](https://samzebrado.github.io/SamZebrado/curiosity/damper-sound/)

这里只开源代码，沿用仓库根目录 Apache-2.0 许可。原始录音、原始视频、字幕、衍生媒体和访问链接均不打包。

