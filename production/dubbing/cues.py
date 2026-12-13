"""Generate the ADR cue sheet and optional 3-beep headphone track."""
from pathlib import Path
import csv
import numpy as np
from scipy.io import wavfile
from edit import HERE, SR, FPS

def tc(seconds):
    t,fr=divmod(round(seconds*FPS), FPS)
    m,t=divmod(t,60)
    return f'00:{m:02d}:{t:02d}:{fr:02d}'

notes=[
    '像刚发现象身上的一处细节，轻轻带出六百年。',
    '语气平实，把目光从白象移向窑场。',
    '说熟悉的手艺，坯读 pēi，釉读 yòu。',
    '心里惦记颜色，话尾不用扬得太高。',
    '琉璃砖连着念。稍停，手松开以后才说拱门。',
    '先说出塔名。停半拍，看一眼塔，再说层数和形状。',
    '让一百二十八盏一口气说完，落在亮字上。',
    '望过去后换气。灯与塔一近一远，分别说清。',
    '收一点音量。在塔毁了后稍停，想起开头那头白象。',
    '看着钢梁抬高视线。玻璃塔轻轻收声，留给片名。'
]
if __name__=='__main__':
    cues=list(csv.DictReader((HERE/'lines.tsv').open(encoding='utf-8'),delimiter='\t'))
    show=list(csv.DictReader((HERE/'timeline.tsv').open(encoding='utf-8'),delimiter='\t'))
    track=np.zeros(150*SR)
    n=round(.055*SR)
    beep=.11*np.sin(2*np.pi*880*np.arange(n)/SR)*np.hanning(n)**.45
    lines=['# 琉璃不灭 · 录音台本','',
           '画面自 00:00:00:00 开始，每秒 24 格。先通读一遍，再逐条试录。讲给一个站在身旁的人听，句子之间把注意力让给画面。全片自然保留呼吸。','',
           '[耳机提示轨](beeps.wav)与画面对齐。每句前三秒每秒一次短音，第四拍没有声音，在这一拍开口。正式混音静音此轨。每句单录时按编号保存，从入点保留约半帧底噪，去掉末尾多余空白。','',
           '| 文件 | 起音时码 | 参考秒数 | 最长秒数 | 台词 | 表演提示 |',
           '|---|---|---:|---:|---|---|']
    for r,s,note in zip(cues,show,notes,strict=True):
        start=float(r['start'])
        for delta in (3,2,1):
            j=round((start-delta)*SR)
            assert j>=0 and (track[j:j+n]==0).all()
            track[j:j+n]=beep
        duration=float(s['out_s'])-start
        lines.append(f"| {r['cue']}.wav | {tc(start)} | {duration:.2f} | {float(r['deadline'])-start:.2f} | {r['text']} | {note} |")
    lines+=['','原音频建议录成 WAV、48 kHz、24 位单声道。提示音只进耳机。替换方法见[配音说明](README.md)。','']
    (HERE/'录音台本.md').write_text('\n'.join(lines),encoding='utf-8')
    wavfile.write(HERE/'beeps.wav',SR,np.int16(track*32767))
