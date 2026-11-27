#!/usr/bin/env python3
"""Рисует партитуру «часа» — один из возможных экземпляров пьесы.

Пьеса генеративна, поэтому партитура фиксирует один конкретный прогон:
кривую энергии, пульс гармоний и россыпь нот, выбранных с тем же тяготением,
что и в index.html. Файл детерминирован: seed задаёт «этот» час.
"""

import math
import random
from pathlib import Path

W, H = 840, 1188
M = 72
CENTER = 420
TOP, BOTTOM = 300, 1080
SPAN = BOTTOM - TOP
HOUR = 3600

INK = "#171310"
PAPER = "#f3eee4"
ACCENT = "#a8642a"
MONO = "Noto Sans Mono, ui-monospace, monospace"
SERIF = "Noto Serif, Georgia, serif"

ARC = [
    (0, 0.05), (180, 0.10), (420, 0.22), (900, 0.40),
    (1500, 0.58), (2100, 0.80), (2520, 0.92), (2880, 0.70),
    (3210, 0.38), (3440, 0.14), (3600, 0.0),
]

SCALE = [57, 59, 62, 64, 66, 69, 71, 73, 74, 76, 78, 81, 83, 86]
CHORDS = ["Dmaj9", "Bm9", "Gmaj7", "A6/9", "F#m11", "Em9"]


def smooth(t):
    return t * t * (3 - 2 * t)


def energy(t):
    if t <= 0:
        return ARC[0][1]
    for i in range(1, len(ARC)):
        if t <= ARC[i][0]:
            t0, e0 = ARC[i - 1]
            t1, e1 = ARC[i]
            return e0 + (e1 - e0) * smooth((t - t0) / (t1 - t0))
    return 0.0


def y_of(t):
    return TOP + SPAN * min(1.0, max(0.0, t / HOUR))


def half_at(t):
    return 26 + 219 * energy(t)


def envelope_path():
    pts = []
    steps = 240
    for i in range(steps + 1):
        t = HOUR * i / steps
        y = y_of(t)
        pts.append((CENTER + half_at(t), y))
    for i in range(steps, -1, -1):
        t = HOUR * i / steps
        y = y_of(t)
        pts.append((CENTER - half_at(t), y))
    d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"
    return d


def text(x, y, s, size=11, family=MONO, fill=INK, opacity=1.0, anchor="start",
         spacing=0, style="normal", weight="400"):
    esc = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" '
            f'font-size="{size}" fill="{fill}" fill-opacity="{opacity}" '
            f'text-anchor="{anchor}" letter-spacing="{spacing}" '
            f'font-style="{style}" font-weight="{weight}">{esc}</text>')


def build():
    rng = random.Random(26112026)
    out = []
    add = out.append

    add(f'<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" '
        f'viewBox="0 0 {W} {H}">')
    add(f'<rect width="{W}" height="{H}" fill="{PAPER}"/>')

    # Заголовок.
    add(text(M, 176, "час", size=82, family=SERIF, spacing=18))
    add(text(M, 214, "партитура одного часа", size=11.5, spacing=3.6, opacity=0.62))
    add(text(W - M, 214, "для тишины и электроники", size=13, family=SERIF,
             opacity=0.55, anchor="end", style="italic"))
    add(f'<line x1="{M}" y1="244" x2="{W - M}" y2="244" stroke="{INK}" '
        f'stroke-opacity="0.35" stroke-width="0.8"/>')

    # Тело: огибающая часа.
    add(f'<path d="{envelope_path()}" fill="{INK}" fill-opacity="0.035" '
        f'stroke="{INK}" stroke-opacity="0.45" stroke-width="0.7"/>')
    add(f'<line x1="{CENTER}" y1="{TOP}" x2="{CENTER}" y2="{BOTTOM}" '
        f'stroke="{INK}" stroke-opacity="0.14" stroke-width="0.6"/>')

    # Минутная шкала.
    for minute in range(0, 61, 5):
        y = y_of(minute * 60)
        major = minute % 10 == 0
        add(f'<line x1="{M}" y1="{y:.1f}" x2="{M + (14 if major else 7)}" y2="{y:.1f}" '
            f'stroke="{INK}" stroke-opacity="{0.45 if major else 0.22}" stroke-width="0.7"/>')
        if major:
            add(text(M + 20, y + 3.4, f"{minute}", size=9.5, opacity=0.5))
        # Римские секции каждые пять минут.
        numeral = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]
        if minute < 60:
            add(text(700, y + 3.2, numeral[minute // 5], size=8.5, opacity=0.38,
                     spacing=0.8))

    # Пульс гармонии: аккорд каждые 54 секунды.
    t = 54
    while t < HOUR:
        y = y_of(t)
        add(f'<line x1="{CENTER - 9}" y1="{y:.1f}" x2="{CENTER + 9}" y2="{y:.1f}" '
            f'stroke="{INK}" stroke-opacity="0.22" stroke-width="0.6"/>')
        t += 54

    # Ноты: время выбирается с весом энергии, высота — из звукоряда.
    times = []
    for _ in range(720):
        t = rng.uniform(0, HOUR - 90)
        if rng.random() < 0.055 + 0.5 * energy(t):
            times.append(t)
    times.sort()

    for t in times:
        e = energy(t)
        idx = min(len(SCALE) - 1, max(0, int(rng.triangular(2, 13, 4 + 6 * e))))
        pitch_pos = idx / (len(SCALE) - 1) - 0.5
        x = CENTER + pitch_pos * 2 * half_at(t) * 0.86
        x += rng.uniform(-4, 4)
        y = y_of(t) + rng.uniform(-2.5, 2.5)
        r = 0.9 + 2.4 * (idx / (len(SCALE) - 1)) * (0.5 + 0.5 * e)
        if rng.random() < 0.16:
            add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r + 1.2:.1f}" fill="none" '
                f'stroke="{ACCENT}" stroke-opacity="0.55" stroke-width="0.6"/>')
        fill = ACCENT if rng.random() < 0.14 else INK
        op = 0.5 + 0.4 * min(1, e * 1.4)
        add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" '
            f'fill-opacity="{op:.2f}"/>')

    # Колокольчики — редкие крупные кольца.
    for _ in range(14):
        t = rng.uniform(120, HOUR - 120)
        if energy(t) < 0.3:
            continue
        y = y_of(t)
        x = CENTER + rng.choice([-1, 1]) * rng.uniform(0.25, 0.8) * half_at(t)
        add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rng.uniform(4.5, 8):.1f}" fill="none" '
            f'stroke="{ACCENT}" stroke-opacity="0.4" stroke-width="0.55"/>')

    # Слова вдоль правого поля.
    for t, word in [(430, "начало"), (1900, "расцвет"), (3250, "угасание")]:
        y = y_of(t)
        add(f'<text x="748" y="{y:.1f}" font-family="{SERIF}" font-size="12.5" '
            f'fill="{INK}" fill-opacity="0.42" font-style="italic" '
            f'letter-spacing="1.6" text-anchor="middle" '
            f'transform="rotate(-90 748 {y:.1f})">{word}</text>')

    # Подвал.
    add(f'<line x1="{M}" y1="1108" x2="{W - M}" y2="1108" stroke="{INK}" '
        f'stroke-opacity="0.3" stroke-width="0.8"/>')
    add(text(M, 1134, " · ".join(CHORDS), size=10.5, spacing=1.4, opacity=0.75))
    add(text(W - M, 1134, "один из возможных часов", size=9,
             opacity=0.45, anchor="end", spacing=0.6))
    add(text(M, 1158,
             "смена гармонии каждые 54 секунды · щипки в ре-мажорной пентатонике",
             size=8.6, opacity=0.5, spacing=0.5))
    add(text(W - M, 1158, "xxvi.xi.mmxxvi", size=8.4, opacity=0.42,
             anchor="end", spacing=0.6))

    add("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    target = Path(__file__).resolve().parent.parent / "score.svg"
    target.write_text(build(), encoding="utf-8")
    print(f"written {target}")
