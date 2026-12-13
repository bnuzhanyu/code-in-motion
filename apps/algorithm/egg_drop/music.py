"""为《鸡蛋掉落》写的轻音乐。每章调整配器，配音期间缓慢压低伴奏。"""
from functools import lru_cache
import json
import wave

import numpy as np

SR = 24000

# D 大调。每个和弦包含独立的低音与四个电钢琴音。
VOICINGS = {
    "D": (38, 54, 57, 61, 64), "G": (43, 54, 57, 59, 62),
    "Bm": (35, 54, 57, 61, 62), "A": (40, 52, 57, 59, 61),
    "Em": (40, 55, 59, 62, 66), "F#m": (42, 52, 57, 61, 64),
    "Asus": (45, 52, 55, 59, 62), "D6": (38, 54, 57, 59, 62),
}
PHRASES = [
    "D G Bm A G F#m Em Asus", "Bm F#m G D Em G Asus A",
    "G A F#m Bm Em Asus D D6", "D6 F#m G A Bm F#m Em Asus",
]
# 短动机之间留白，长篇推导主要靠和声和低音维持节奏。
MOTIFS = [
    [(0, 69), (1.5, 73), (2, 76), (3.5, 73)],
    [(1, 71), (2.5, 69), (3, 66)],
    [(0.5, 66), (1, 69), (2.5, 73), (3.5, 71)],
    [(0, 69), (2, 64)],
]


@lru_cache(None)
def tone(note, instrument):
    t = np.arange(SR * 4, dtype=np.float32) / SR
    phase = t * (2 * np.pi * 440 * 2**((note-69) / 12))
    if instrument == "bass":
        wavelet = np.sin(phase) + .32*np.sin(2*phase) + .12*np.sin(3*phase)
        attack, decay = 45, 1.44
    elif instrument == "pluck":
        wavelet = np.sin(phase) + .24*np.sin(2.004*phase)*np.exp(-5*t)
        wavelet += .095*np.sin(3.011*phase)*np.exp(-8*t)
        attack, decay = 145, 2.93
    else:
        # 轻微的失谐和随时间减弱的泛音，避免长音听起来像提示音。
        wavelet = .55*np.sin(phase + .46*np.sin(phase)*np.exp(-2*t))
        wavelet += .45*np.sin(phase*1.0016) + .12*np.sin(3*phase)*np.exp(-4*t)
        wavelet += .145*np.sin(2*phase)*np.exp(-.75*t)
        attack, decay = 36, .78
    shape = (1-np.exp(-attack*t))*np.exp(-decay*t)*np.clip((4-t)*3,0,1)
    return (wavelet * shape).astype("float32")


def render(subs_dir, durations):
    rng = np.random.default_rng(887)
    seconds = sum(durations.values())
    music = np.zeros((round(seconds*SR), 2), np.float32)
    # 百分之一秒采样一次包络。给人声留一点提前量，短句间不抽动。
    activity = np.zeros(int(seconds*100)+1, np.float32)
    sections = np.cumsum(list(durations.values()))
    start = 0
    for name, duration in durations.items():
        for line in json.loads((subs_dir / f"{name}.json").read_text())["cues"]:
            a = int((start + line["start"])*100)
            b = int((start + line["end"])*100)
            activity[max(0,a-18):b+18] = 1
        start += duration

    def play(at, note, inst, velocity, pan):
        k = max(0, round(at*SR))
        sound = tone(note,inst)[:max(0,len(music)-k)]
        strength = velocity*rng.uniform(.94,1.04)
        for ch, weight in enumerate((1-pan,1+pan)):
            music[k:k+len(sound),ch] += sound * (strength*weight**.5)

    # 每八小节一个乐句。最后一小节落回主和弦。
    bars = round(seconds * 80 / 240)
    beat = seconds / (bars*4)
    for bar in range(bars):
        now = 4 * beat * bar
        section = int(np.searchsorted(sections, now))
        sparse = section in (1, 3, 5)
        chord = PHRASES[(bar//8)%len(PHRASES)].split()[bar%8]
        if bar == bars-2:
            chord = "Asus"
        if bar == bars-1:
            chord = "D6"
        root, *pitches = VOICINGS[chord]
        play(now,root,"bass",.46,0)
        for i,pitch in enumerate(pitches):
            play(now+.031*i,pitch,"keys",.39,(i-1.5)*.23)
        if bar == bars-1:
            continue
        if bar%4 != 3:
            play(now+beat*2.53,pitches[1],"keys",.26,-.25)
            play(now+beat*2.58,pitches[3],"keys",.22,.26)
        if bar%8 in ((0,5) if sparse else (0,1,3,5,6)):
            for pos,pitch in MOTIFS[(bar+bar//8)%4]:
                play(now+beat*pos+.026,pitch,"pluck",.32 if sparse else .40,.18)
        elif not sparse or bar%2 == 0:
            play(now+beat*1.56,pitches[0]+12,"pluck",.27,.2)
        if not sparse and bar%4 in (1,2):
            play(now+beat*2,root+7,"bass",.22,-.06)

    # 短反射和交叉延迟，留出中间声像给讲解。
    for delay, gain in ((.047,.13),(.081,.11),(.164,.075),(beat*.75,.085)):
        d = round(delay*SR)
        for ch in (0,1):
            music[d:,ch] += gain * music[:-d,1-ch]

    envelope = np.convolve(activity, np.hanning(81)/40, mode="same")
    # 旁白期间约 -35 dBFS，间隙最多回升 3 dB。
    gain = 10**((-32-3*envelope)/20) / np.sqrt(np.mean(music**2))
    gain[:140] *= np.linspace(0,1,140)
    gain[-300:] *= np.linspace(1,0,300)
    path = subs_dir / "background.wav"
    with wave.open(str(path),"wb") as out:
        out.setparams((2,2,SR,0,"NONE",""))
        for k in range(0,len(music),SR):
            chunk = music[k:k+SR]
            level = np.interp((k+np.arange(len(chunk)))*100/SR,np.arange(len(gain)),gain)
            samples = np.clip(chunk*level[:,None],-.23,.23)
            out.writeframes((samples*32767).astype("<i2").tobytes())
    return path
