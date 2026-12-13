# 中文旁白

十句普通话由 Dylan 预置音色合成。音源说明参见[项目署名](../CREDITS.md)。[台词](lines.tsv)、[剪辑点](timeline.tsv)、[字幕](narration.srt)与十段入选 WAV 可供剪辑和换录。beeps.wav 是录音提示音，只送耳机。

若已有复拍生成的可选字幕版，进入工程根目录并运行以下命令。新录音请命名为 01.wav 到 10.wav，推荐 48 kHz 单声道。缺少的句子会保留原有演绎。

```bash
bash scripts/redub.sh /path/to/recordings
```

命令写入独立的 tmp/voice-cut.* 目录。如需指定已经下载的无画内字幕影片，把其完整路径作为第二个参数。复配脚本使用可选字幕，不改变 .blend 文件。
