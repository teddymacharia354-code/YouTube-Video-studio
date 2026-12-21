"""An original, frame-scored hotel waltz that runs out of gravity."""

from pathlib import Path
import wave
import numpy as np

# Each cue starts on a playback frame. The descending lift chime inverts on launch.
bass = [
    (0, 43),
    (11, 50),
    (22, 47),
    (33, 50),
    (44, 48),
    (55, 45),
    (65, 50),
    (87, 43),
    (96, 48),
    (118, 52),
    (139, 53),
    (150, 50),
    (162, 47),
    (176, 43),
    (203, 35),
    (205, 36),
    (252, 38),
    (342, 43),
]
pluck = [
    (0, 71),
    (6, 74),
    (11, 79),
    (19, 78),
    (22, 76),
    (28, 74),
    (33, 71),
    (39, 74),
    (44, 72),
    (50, 76),
    (54, 75),
    (58, 74),
    (62, 69),
    (66, 71),
    (84, 74),
    (88, 76),
    (91, 79),
    (96, 72),
    (101, 76),
    (112, 79),
    (124, 76),
    (129, 72),
    (133, 68),
    (139, 69),
    (146, 72),
    (152, 74),
    (159, 75),
    (166, 76),
    (187, 67),
    (228, 55),
    (231, 62),
    (233, 67),
    (235, 74),
    (237, 79),
    (239, 86),
    (260, 76),
    (271, 74),
    (277, 71),
    (286, 69),
    (291, 66),
    (343, 67),
    (345, 71),
    (347, 74),
    (350, 79),
]
chimes = [
    (176, 83, 1),
    (187, 79, 0.85),
    (217, 78, 0.42),
    (231, 91, 0.42),
    (265, 90, 0.4),
    (278, 86, 0.33),
    (299, 78, 0.32),
    (349, 83, 0.53),
]
rate = 24000
out = np.zeros(360000)


def note(frame, pitch, level, decay, part):
    target = out[frame * 1000 : frame * 1000 + rate * 2]
    t = np.arange(len(target)) / rate
    p = 2 * np.pi * 440 * 2 ** ((pitch - 69) / 12) * t
    signal = (
        np.sin(p)
        + 0.32 * np.sin(p * part) * np.exp(-t * 7)
        + 0.14 * np.sin(3.99 * p) * np.exp(-t * 20)
    )
    target += level * signal * (1 - np.exp(-t * 270)) * np.exp(-t * decay)


for n, p in bass:
    note(n, p, 0.57, 7, 2)
for n, p in pluck:
    note(n, p, 0.40 if 63 < n < 129 else 0.55, 10, 2.01)
for n, p, a in chimes:
    note(n, p, 0.55 * a, 2.3, 2.69)
out[-4400:] *= np.linspace(1, 0, 4400)
with wave.open(str(Path(__file__).with_name("score.wav")), "wb") as f:
    f.setparams((1, 2, rate, 0, "NONE", ""))
    f.writeframes((out * 11200).astype("<i2").tobytes())
