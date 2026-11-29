#!/usr/bin/env python3
"""Генератор системных звуков Northling (только стандартная библиотека). Мягкие «стеклянные» колокольчики.
Запуск:  python3 scripts/dev/gen-sounds.py   → assets/sounds/*.wav"""
import math, os, random, struct, wave

SR = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "sounds")
random.seed(7)


def bell(freq, dur, decay=7.0, amp=1.0, parts=((1.0, 1.0), (2.0, 0.28), (3.01, 0.10), (4.2, 0.04))):
    n = int(SR * dur)
    out = []
    for i in range(n):
        t = i / SR
        s = sum(a * math.sin(2 * math.pi * freq * m * t) * math.exp(-decay * m * 0.35 * t) for m, a in parts)
        out.append(amp * s * min(1.0, t / 0.004) * math.exp(-decay * 0.25 * t))
    return out


def mix(layers, total):
    buf = [0.0] * int(SR * total)
    for start, samples in layers:
        o = int(SR * start)
        for i, v in enumerate(samples):
            if o + i < len(buf):
                buf[o + i] += v
    return buf


def glide(f0, f1, dur, decay=9.0, amp=1.0):
    n, ph, out = int(SR * dur), 0.0, []
    for i in range(n):
        t = i / SR
        f = f0 + (f1 - f0) * (i / n)
        ph += 2 * math.pi * f / SR
        out.append(amp * math.sin(ph) * min(1.0, t / 0.004) * math.exp(-decay * t))
    return out


def click(dur=0.03, amp=1.0, tone=2200):
    n = int(SR * dur)
    return [amp * (0.6 * random.uniform(-1, 1) + 0.4 * math.sin(2 * math.pi * tone * i / SR)) * math.exp(-i / (n / 5)) for i in range(n)]


def save(name, buf, peak=0.5):
    m = max(abs(x) for x in buf) or 1.0
    k = peak / m
    fade = int(SR * 0.01)
    for i in range(min(fade, len(buf))):                      # плавное затухание в конце — без щелчка
        buf[-1 - i] *= i / fade
    os.makedirs(OUT, exist_ok=True)
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, x * k)) * 32767)) for x in buf))
    print(f"{name}.wav  {len(buf) / SR:.2f} c")


E6, B6, C6, G6, A6, E7 = 1318.5, 1975.5, 1046.5, 1568.0, 1760.0, 2637.0
C5, E5, G5, B5 = 523.25, 659.25, 783.99, 987.77

save("notify",     mix([(0, bell(E6, .8, 6)), (0.11, bell(B6, .9, 6, .8))], 1.0))
save("error",      mix([(0, glide(220, 150, .34, 10)), (0.17, glide(196, 130, .4, 9, .8))], 0.6), 0.45)
save("success",    mix([(0, bell(C6, .6, 8)), (0.07, bell(E6 * 1.0, .6, 8)), (0.14, bell(G6, .8, 7))], 1.0))
save("timer",      mix([(k * 0.55, bell(A6, .6, 6) if j == 0 else bell(E7, .6, 6, .7)) for k in range(3) for j in (0,)] +
                       [(k * 0.55 + 0.1, bell(E7, .6, 6, .7)) for k in range(3)], 1.9))
save("screenshot", mix([(0, click(.035, 1.0)), (0.06, click(.05, .7, 1500))], .2), 0.55)
save("volume",     [x for x in bell(1500, .05, 40, 1.0, ((1, 1),))], 0.35)
save("chirp",      glide(620, 1250, .13, 7), 0.4)
save("login",      mix([(i * 0.1, bell(f, 2.2, 2.4, 1.0 - i * 0.08)) for i, f in enumerate((C5, E5, G5, B5, C6 * 1.0))], 2.6), 0.5)
save("logout",     mix([(i * 0.12, bell(f, 1.3, 3.5)) for i, f in enumerate((C6, G5, E5, C5))], 1.8), 0.45)
save("unlock",     mix([(0, bell(G5, .5, 8)), (0.08, bell(C6, .7, 7))], .9), 0.45)
save("lock",       mix([(0, bell(C6, .5, 8)), (0.08, bell(G5, .7, 7))], .9), 0.45)
