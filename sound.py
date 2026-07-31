# -*- coding: utf-8 -*-
"""Генерація простих неонових звукових ефектів (WAV) — без зовнішніх файлів.

Кладе snd_*.wav у підпапку assets/. ursina знаходить їх за іменем (рекурсивно).
"""

import os
import wave
import struct
import math

from paths import resource_path

ASSETS = resource_path("assets")
SR = 44100


def _write(path, samples):
    with wave.open(path, "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        frames = bytearray()
        for s in samples:
            v = int(max(-1.0, min(1.0, s)) * 32767)
            frames += struct.pack("<h", v)
        w.writeframes(bytes(frames))


def _tone(freq, dur, vol=0.5, shape="sine"):
    n = int(SR * dur)
    out = []
    atk = max(1, int(0.008 * SR))
    for i in range(n):
        t = i / SR
        if shape == "square":
            v = 1.0 if math.sin(2 * math.pi * freq * t) >= 0 else -1.0
        else:
            v = math.sin(2 * math.pi * freq * t)
        env = min(1.0, i / atk) * max(0.0, 1.0 - i / n)   # атака + лінійний спад
        out.append(v * vol * env)
    return out


def _seq(notes, shape="sine", vol=0.5):
    out = []
    for f, d in notes:
        out += _tone(f, d, vol, shape)
    return out


# Опис звуків (генеруються ліниво)
_SPECS = {
    "click":  lambda: _tone(1100, 0.05, 0.35, "square"),
    "yes":    lambda: _seq([(660, 0.09), (880, 0.13)], "sine", 0.5),
    "no":     lambda: _seq([(220, 0.10), (160, 0.17)], "square", 0.4),
    "idk":    lambda: _tone(440, 0.12, 0.4, "sine"),
    "guess":  lambda: _seq([(523, 0.08), (659, 0.08), (784, 0.08), (1046, 0.20)],
                           "sine", 0.5),
    "win":    lambda: _seq([(523, 0.10), (659, 0.10), (784, 0.10),
                            (1046, 0.12), (1318, 0.32)], "sine", 0.55),
    "lose":   lambda: _seq([(440, 0.14), (392, 0.14), (330, 0.16), (262, 0.32)],
                           "sine", 0.45),
    "start":  lambda: _seq([(330, 0.07), (495, 0.07), (660, 0.13)], "sine", 0.5),
}


def ensure_sounds():
    """Створює відсутні WAV і повертає {назва: ім'я_для_ursina}."""
    names = {}
    try:
        os.makedirs(ASSETS, exist_ok=True)
        for name, fn in _SPECS.items():
            path = os.path.join(ASSETS, f"snd_{name}.wav")
            if not os.path.exists(path):
                _write(path, fn())
            names[name] = f"snd_{name}"
    except Exception:
        pass
    return names
