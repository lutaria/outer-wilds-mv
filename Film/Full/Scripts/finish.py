# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "Pillow", "opencv-python-headless"]
# ///
"""Apply the film's final grade to one or more four-digit Blender PNG frames."""

import argparse
import csv
import math
import os
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

cv2.setNumThreads(1)
with (Path(__file__).resolve().parents[1] / "Animation/Grade.csv").open() as table:
    grade = {int(row["frame"]): row for row in csv.DictReader(table)}


@lru_cache(None)
def face(size):
    font = os.getenv(
        "OW_FONT", str(Path.home() / ".local/share/fonts/NotoSansSC-Regular.otf")
    )
    return ImageFont.truetype(font, size)


def type_on(im, f):
    if 464 <= f <= 520:
        msg = "梦境里的故乡"
        alpha = np.interp(f, [464, 470, 512, 520], [0, 1, 1, 0])
        col = np.array([201, 251, 224])
    elif 1279 <= f <= 1364:
        msg = "黑棘星  ·  母舰失联"
        alpha = np.interp(f, [1279, 1288, 1356, 1364], [0, 1, 1, 0])
        col = np.array([202, 225, 255])
    elif 1812 <= f <= 1906:
        msg = "闯入者  ·  幽灵物质"
        alpha = np.interp(f, [1812, 1822, 1895, 1906], [0, 1, 1, 0])
        col = np.array([212, 255, 231])
    elif 2011 <= f <= 2073:
        msg = "约 二 十 八 万 年 后"
        alpha = np.interp(f, [2011, 2021, 2062, 2073], [0, 1, 1, 0])
        col = np.array([205, 228, 253])
    elif 2286 <= f <= 2382:
        z = int(
            np.interp(
                f, [2286, 2308, 2331, 2345, 2351], [1, 53942, 8391823, 9318050, 9318054]
            )
        )
        msg = "第  {:,}  次探测".format(z)
        alpha = np.interp(f, [2286, 2293, 2375, 2382], [0, 1, 1, 0])
        col = np.array([224, 244, 255]) if f < 2351 else np.array([135, 203, 255])
    else:
        return im
    h, w = im.shape[:2]
    size = round(h * 0.0324)
    width = round(w * 0.348)
    height = round(h * 0.081)
    plate = Image.new("L", (width, height))
    draw = ImageDraw.Draw(plate)
    draw.text((1, 0), msg, fill=240, font=face(size), anchor="lt")
    m = alpha * np.asarray(plate)[:, :, None] / 255
    x = round(w * 0.073)
    y = round(h * 0.853)
    a = im[y : y + height, x : x + width]
    blurred = cv2.GaussianBlur((m[:, :, 0].astype("f")), (0, 0), max(0.62, h * 0.00165))
    a[:] = a * (1 - 0.79 * np.minimum(1, blurred[:, :, None] * 2.4)) * (1 - m) + m * col
    return im


def fx(f, k, cx, cy, fw, fh, lens, peak, rgb):
    a = np.zeros((fh, fw, 3), np.float32)

    def gl(x, y, color, power, size, ray=0.12):
        if power > 0.002 and -0.75 < x < 1.75 and -0.75 < y < 1.75:
            a[:] += lens(fw, fh, x, y, color, power, size, ray)

    sun = (1, 0.512, 0.115)
    aqua = (0.163, 1, 0.81)
    ice = (0.21, 0.62, 1)
    indigo = (0.49, 0.38, 1)
    if k <= 3:
        gl(0.57, 0.27, aqua, 0.18 * peak(f, 184, 21), 0.281, 0.01)
    if k == 4:
        gl(0.23, 0.211, (0.54, 0.83, 1), 0.087, 0.33, 0.05)
    if k == 6:
        gl(0.48, 0.523, aqua, 0.27 * peak(f, 508, 22), 0.261)
    if k == 7:
        gl(0.43, 0.38, aqua, 0.13 * peak(f, 570, 15), 0.223)
    if k in (12, 13, 14):
        gl(0.71, 0.47, ice, 0.49 * peak(f, 1154, 6) + 0.53 * peak(f, 1235, 10), 0.359)
    if k == 15:
        gl(cx, cy, sun, 0.46 * peak(f, 1278, 5), 0.311)
    if k == 17:
        gl(cx, cy, sun, 0.38 * peak(f, 1441, 7), 0.111)
    if 18 <= k <= 20:
        gl(
            cx,
            cy,
            [ice, sun, sun][k - 18],
            0.286 * peak(f, [1491, 1562, 1643][k - 18], 12),
            0.174,
        )
    if k == 21:
        gl(cx, cy, sun, 0.346, 0.539, 0.041)
    if k == 22:
        gl(cx, cy, aqua, 0.18 * peak(f, 1849, 7) + 0.66 * peak(f, 1876, 16), 0.43)
    if k == 23:
        gl(0.38, 0.612, aqua, 0.18 * peak(f, 1939, 14) + 0.23 * peak(f, 1954, 5), 0.431)
    if k == 25:
        gl(cx, cy, sun, 0.23 * peak(f, 2044, 31), 0.24, 0.03)
        gl(cx, cy, ice, 0.61 * peak(f, 2081, 5), 0.286, 0.37)
    if k == 28:
        gl(cx, cy, sun, 0.46 * peak(f, 2355, 9) + 0.15 * peak(f, 2381, 8), 0.13)
    if k in (31, 32):
        gl(cx, cy, aqua, 0.11 * peak(f, 2643, 48), 0.114, 0.053)
    if k == 33:
        gl(0.43, 0.08, indigo, 0.113, 0.331, 0.032)
    if k == 34:
        gl(0.5, 0.53, sun, 0.17 * peak(f, 2852, 12), 0.11)
    if k == 36:
        gl(0.34, 0.138, indigo, 0.154, 0.414, 0.039)
    if k == 37:
        gl(0.5, 0.487, aqua, 0.19 * peak(f, 3114, 10), 0.24)
    if k == 41:
        gl(0.16, 0.68, sun, 0.17 * peak(f, 3447, 26), 0.16, 0.0)
    if k == 42:
        gl(cx, cy, sun, 0.19 * peak(f, 3511, 21), 0.16, 0.0)
    if k == 43:
        gl(cx, cy, sun, 0.12 * peak(f, 3595, 16), 0.261)
    if k in (44, 46):
        gl(cx, cy, ice, 0.19 * peak(f, 3676, 8) + 0.36 * peak(f, 3848, 8), 0.123)
    if k == 45:
        gl(cx, cy, ice, 0.12 * peak(f, 3771, 19), 0.134)
    if k == 49:
        gl(cx, cy, indigo, 0.51 * peak(f, 4005, 7) + 0.166, 0.541, 0.016)
    if k in (51, 52, 53, 55):
        gl(0.14, 0.936, sun, 0.19, 0.216, 0.011)
    return a


# Shot trims: density, saturation, local glare, print colour (RGB), optical falloff
trims = [
    (1.16, 1.08, 1.14, (0.94, 1.04, 1.1), 0.18),
    (1.045, 1.02, 0.91, (0.93, 1.015, 1.015), 0.28),
    (1.012, 1.02, 0.93, (0.97, 1, 1.035), 0.24),
    (1.115, 1.08, 1.41, (0.93, 1.06, 1.085), 0.18),
    (1.009, 1.035, 0.81, (1.02, 0.978, 1.016), 0.29),
    (1.018, 1.035, 0.84, (1.015, 0.98, 1.056), 0.26),
    (1.03, 0.97, 1.1, (1, 0.994, 1.042), 0.19),
    (0.978, 1.01, 0.73, (1.02, 0.975, 0.96), 0.29),
    (1.032, 1.02, 0.82, (1.025, 1.01, 0.973), 0.22),
    (1.055, 1.028, 1.03, (1.00, 0.999, 1.055), 0.23),
    (1.06, 0.975, 0.96, (0.95, 1, 1.03), 0.24),
    (1.027, 1.045, 0.84, (1.026, 1, 0.985), 0.247),
    (0.991, 1.015, 0.72, (0.99, 0.99, 1.028), 0.25),
    (0.959, 1.015, 0.82, (0.986, 0.977, 1.049), 0.23),
    (1.115, 1.05, 1.21, (1.042, 0.963, 1.037), 0.24),
    (0.998, 0.97, 0.71, (1.03, 0.988, 0.96), 0.21),
    (1.052, 1.031, 1.02, (1.036, 1.001, 0.99), 0.18),
    (1.022, 1.072, 1.25, (1.017, 1, 1.067), 0.214),
]


def curve(t, pts):
    return float(np.interp(t, *zip(*pts)))


def peak(t, a, s):
    return math.exp(-(((t - a) / s) ** 2))


def rgb(t):
    return np.array(t[::-1], np.float32)


@lru_cache(None)
def coords(w, h):
    y, x = np.ogrid[:h, :w]
    x = (x.astype("f") + 0.5) / w
    y = (y.astype("f") + 0.5) / h
    return x, y, ((x - 0.5) ** 2 * 2.45 + (y - 0.5) ** 2 * 1.84) ** 1.18


def resize(a, w, h):
    return cv2.resize(a, (w, h), interpolation=cv2.INTER_LINEAR)


def glow(a, sigma, ry=None):
    return cv2.GaussianBlur(
        a, (0, 0), sigma, sigmaY=ry or sigma, borderType=cv2.BORDER_REFLECT
    )


def lens(w, h, xx, yy, col, power, rad, ray=0.15, bloom=1, burst=0):
    x, y, _ = coords(w, h)
    dx = (x - xx) * 1.77778
    dy = y - yy
    dd = dx * dx + dy * dy
    # Approximate the two spatial scales of scattering in the lens plus the narrow streak.
    intensity = (
        0.51 / (1 + dd / (rad * 0.32) ** 2) + 0.19 * np.exp(-dd / (rad * 1.95) ** 2)
    ) * bloom
    if ray > 0:
        intensity += (
            np.exp(-np.abs(dy) * 125 - np.abs(dx) * 3.36)
            + 0.54 * np.exp(-np.abs(dy) * 27 - np.abs(dx) * 3.85)
        ) * ray
    if burst > 0:
        a = np.arctan2(dy, dx)
        intensity += (
            burst
            * np.exp(-dd / (rad * 1.1) ** 2)
            * (0.41 + 0.59 * np.abs(np.cos(a * 6 + 0.12)) ** 20)
        )
    return (intensity * power)[:, :, None] * rgb(col)


def optical(f, k, cx, cy, w, h):
    a = np.zeros((h, w, 3), np.float32)

    def flare(c, p, r, v=0.15, b=1, burst=0, x=cx, y=cy):
        if p > 1e-3:
            a[:] += lens(w, h, x, y, c, p, r, v, b, burst)

    cyan = (0.36, 0.87, 1)
    sun = (1, 0.58, 0.22)
    indigo = (0.44, 0.42, 1)
    if k == 1:
        flare((0.52, 0.79, 1), 0.52 + 0.49 * peak(f, 34, 10), 0.116, 0.32, 1.11, 0.27)
    if k == 3:
        flare(
            (0.26, 1, 0.84), curve(f, [(116, 0), (124, 0.13), (130, 0.86)]), 0.25, 0.145
        )
    if k == 4:
        flare(
            (0.32, 1, 0.87),
            0.66 + 0.51 * peak(f, 132, 4) + 0.19 * peak(f, 162, 5),
            0.13,
            0.27,
            1.05,
            0.11,
        )
    if k == 5:
        flare(cyan, 0.57 * peak(f, 177, 5), 0.139, 0.23)
    if k == 6:
        flare((0.76, 0.55, 1), 0.21 + 0.37 * peak(f, 244, 4), 0.148)
    if k == 7:
        flare(
            (0.43, 0.6, 1),
            0.62 * peak(f, 272, 6)
            + curve(f, [(267, 0), (279, 0.59), (299, 0.79), (304, 1.65)]),
            0.194,
            0.21,
            1.1,
        )
    if k == 8:
        flare((1, 0.46, 0.152), 0.42 * peak(f, 342, 11), 0.16, 0.2)
    if k == 9:
        flare(sun, 0.27 * peak(f, 351, 11), 0.28, 0.0, x=0.15, y=0.52)
    if k == 10:
        flare((0.29, 0.47, 1), 0.117, 0.37, 0.07, x=0.46, y=0.048)
    if k == 11:
        flare(
            sun,
            curve(f, [(466, 0), (478, 0.15), (491, 0.37), (506, 0.19)]),
            0.195,
            0.18,
        )
    if k == 12:
        flare(
            sun,
            0.22 * peak(f, 535, 10) + 0.166 * peak(f, 580, 15),
            0.166,
            0.0,
            x=0.17,
            y=0.66,
        )
    if k == 13:
        flare(
            (1, 0.55, 0.15),
            0.43 * sum(peak(f, n, 3.8) for n in (623, 634, 645)),
            0.132,
            0.131,
        )
    if k == 14:
        flare(
            (0.54, 0.77, 1),
            curve(f, [(662, 0.014), (679, 0.13), (688, 0.48), (694, 2.16)]),
            0.25,
            0.267,
        )
    if k == 15:
        flare(indigo, 0.13 + 0.53 * peak(f, 696, 4), 0.52, 0.0, x=0.5, y=0.283)
        if f > 725:
            flare(
                (0.56, 0.51, 1),
                0.165 + 0.41 * peak(f, 746, 7) + 1.56 * peak(f, 751, 3.2),
                0.246,
                0.115,
            )
    if k == 16:
        flare(
            (1, 0.465, 0.091), 0.43 + 0.32 * peak(f, 752, 6), 0.24, 0.0, x=0.145, y=1.05
        )
    if k == 17:
        if f < 834:
            flare(
                (1, 0.375, 0.055),
                (0.47 + 0.045 * math.sin(0.424 * f))
                * curve(f, [(820, 1), (826, 0.82), (831, 0.21), (834, 0)]),
                0.134,
                0.079,
            )
        else:
            flare(
                (1, 0.695, 0.364),
                curve(f, [(834, 0.006), (839, 0.1), (846, 0.37), (854, 1.02)]),
                0.17,
                0.16,
            )
    if k == 18:
        pulse = curve(
            f,
            [
                (855, 1.02),
                (865, 0.45),
                (870, 2.32),
                (879, 1.89),
                (889, 0.84),
                (898, 0.54),
                (900, 0.48),
            ],
        )
        flare(
            (1, 0.758, 0.444),
            pulse,
            0.17 + 0.098 * peak(f, 877, 10),
            0.218,
            1.12,
            0.214,
        )
        flare((0.88, 0.63, 0.41), 1.2 * peak(f, 872, 5.1), 0.41, 0.07, 0.8, 0.08)
    return a


def memory(a, f):
    h, w = a.shape[:2]
    x = a.astype(np.float32) / 255
    st = 3585 <= f <= 3906
    sky = 3585 <= f < 3830
    sw = w // 3
    sh = h // 3
    small = cv2.resize(x, (sw, sh), interpolation=cv2.INTER_AREA)

    def glow(m, q, z):
        return cv2.GaussianBlur(m, (0, 0), q, sigmaY=z, borderType=cv2.BORDER_REFLECT)

    def peak(mid, t):
        return np.exp(-(((f - mid) / t) ** 2))

    p = small.max(axis=2)
    hi = small * np.clip((p - 0.203) * 1.34, 0, 1)[:, :, None] ** 1.34
    v = (
        0.319 * glow(hi, 1.83, 1.83)
        + 0.266 * glow(hi, 6.6, 6.6)
        + 0.091 * glow(hi, 8.9, 0.621)
    )
    q = cv2.resize(hi, (sw // 4, sh // 4), interpolation=cv2.INTER_AREA)
    v += cv2.resize(0.329 * glow(q, 3.41, 3.41) + 0.312 * glow(q, 10, 10), (sw, sh))
    y, z = np.ogrid[:h, :w]
    edge = ((y / h - 0.5) ** 2 * 1.7 + (z / w - 0.5) ** 2 * 2.38) ** 1.26
    spill = (
        (1.132 if sky else 0.77 if st else 0.536)
        + 0.19 * peak(3786, 32)
        + 0.386 * peak(3963, 21)
    )
    x *= np.array(([1.074, 1.032, 1.027] if st else [1.084, 1.049, 1.011]), np.float32)
    x *= 1 - (0.32 if sky else 0.236) * edge.astype("f")[:, :, None]
    x += cv2.resize(v, (w, h)) * spill * (1 - 0.866 * x)
    x += np.array([0.024, 0.007, 0.008] if sky else [0.013, 0.006, 0.005], "f")
    for mid, t, col, pow0 in [
        (3584.5, 3.3, [0.74, 0.987, 0.64], 0.118),
        (3653.5, 4.2, [0.31, 0.69, 1], 0.105),
        (3725.5, 3.87, [0.73, 0.86, 1], 0.174),
        (3906.5, 3.88, [0.22, 0.64, 1], 0.123),
        (3964, 15, [0.279, 0.596, 1], 0.061),
    ]:
        if abs(mid - f) < 3.4 * t:
            b = pow0 * peak(mid, t)
            x = x * (1 - b) + np.array(col, "f") * b
    high = np.maximum(x.max(axis=2) - 0.836, 0)
    x *= ((0.836 + 0.163 * (1 - np.exp(-high / 0.172))) / (0.836 + high))[:, :, None]
    return np.uint8(np.clip(x * 255 + 0.5, 0, 255))


def comp(a, frame):
    if 3441 <= frame <= 4040:
        return memory(a, frame)
    # Cue curves outside the memory pause for the twenty-second interlude.
    f = frame if frame <= 3440 else frame - 600
    h, w = a.shape[:2]
    curr = grade[frame]
    k, old, swatch = map(int, (curr["effect"], curr["optical"], curr["look"]))
    cx, cy, t0 = map(float, (curr["x"], curr["y"], curr["cue"]))
    ex, sat, amount, balance, falloff = trims[swatch - 1]
    if curr["group"] == "m":
        ex *= 0.942
        amount *= 0.78
    if curr["group"] == "k":
        ex *= 1.047
        amount *= 0.97
    if curr["group"] == "o":
        ex *= 1.067
        amount *= 0.941
    if curr["group"] in ("j", "n"):
        ex *= 1.043
        amount *= 0.87
    if k == 24:
        balance = (0.796, 0.937, 1.076)
        falloff = 0.29
        ex *= curve(f, [(1954, 0.946), (1984, 0.811), (2010, 0.653)])
    if k == 25:
        # Keep the turbulent surface of the wave visible as it fills the lens.
        frac = curve(f, [(2078, 0), (2096, 0.21), (2105, 1), (2119, 1)])
        ex *= 1 - 0.15 * frac
        amount *= 1 - 0.72 * frac
        falloff += 0.103 * frac
    fw, fh = w // 4, h // 4
    small = cv2.resize(a, (fw, fh), interpolation=cv2.INTER_AREA).astype("f") / 255
    br = small.max(axis=2)
    highlights = small * np.clip((br - 0.39) * 1.64, 0, 1)[:, :, None] ** 1.65
    haze = glow(highlights, 1.96) * 0.26 + glow(highlights, 5.8) * 0.157
    tiny = cv2.resize(highlights, (fw // 4, fh // 4), interpolation=cv2.INTER_AREA)
    haze += resize(
        0.156 * glow(tiny, 4.3)
        + 0.17 * glow(tiny, 12.1)
        + 0.071 * glow(tiny, 9.7, 0.48),
        fw,
        fh,
    )
    haze *= amount
    if old:
        haze += optical(t0, old, cx, cy, fw, fh) * (
            1 - curve(f, [(941, 0), (955, 1)]) if k == 11 else 1
        )
    elif k:
        haze += fx(t0, k, cx, cy, fw, fh, lens, peak, rgb)
    if swatch in (1, 4, 7, 15, 18):
        haze += rgb((0.003, 0.008, 0.02))
    else:
        haze += rgb((0.004, 0.007, 0.012))
    # Subtle split tone at the lower end. Add the scattered light with highlight rolloff.
    img = a.astype("f") * (1.0 / 255)
    luma = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    img = cv2.addWeighted(img, sat, cv2.cvtColor(luma, cv2.COLOR_GRAY2BGR), 1 - sat, 0)
    img *= rgb(balance) * ex
    edge = coords(w, h)[2]
    img *= (1 - falloff * edge)[:, :, None]
    spill = resize(haze, w, h)
    img += spill * (1 - img * 0.842)
    soak = sum(
        v * peak(f, t, s)
        for t, s, v in [
            (465.5, 3.4, 0.14),
            (520.5, 2.4, 0.088),
            (653.5, 2.8, 0.081),
            (758, 2.1, 0.03),
            (1154.5, 3.5, 0.23),
            (1236.5, 3.1, 0.29),
            (1278, 2.32, 0.09),
            (1829.5, 2.76, 0.234),
            (1879.5, 3.7, 0.114),
            (1943, 3.2, 0.127),
            (2078, 2.3, 0.26),
            (2119.5, 3.94, 0.278),
            (2285.5, 2.9, 0.193),
            (4005.5, 4, 0.38),
            (4170.5, 4.6, 0.174),
            (4448, 6.53, 0.23),
        ]
    )
    if soak > 0.0004:
        img = (
            img * (1 - soak)
            + rgb(
                (0.72, 1, 0.881)
                if 1830 < f < 1990
                else ((0.87, 0.93, 1) if f < 4220 else (1, 0.866, 0.73))
            )
            * soak
        )
    if k == 25:
        u = curve(f, [(2074, 0), (2095, 0.65), (2103, 1)])
        soft = np.minimum(img, 0.73) + 0.26 * (
            1 - np.exp(-np.maximum(img - 0.73, 0) / 0.29)
        )
        img += u * (soft - img)
        img *= 1 + u * rgb((-0.027, -0.003, 0.061))
    if f < 16:
        img *= 0.23 + 0.77 * math.sin(f * math.pi / 32)
    if f > 4480:
        img *= 1 - 0.188 * (1 - math.cos((f - 4480) * math.pi / 20))
    return type_on(np.clip(img * 255 + 0.5, 0, 255).astype("uint8"), f)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frames", nargs="+", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(exist_ok=True, parents=True)
    for path in args.frames:
        frame = int(path.stem)
        if not (1 <= frame <= 5100) or path.suffix.lower() != ".png":
            parser.error(f"Expected a frame from 0001.png through 5100.png, got {path}")
        result = args.output / path.name
        if result.resolve() == path.resolve():
            parser.error("Choose a separate output directory for graded frames.")
        im = cv2.imread(str(path))
        if im is None:
            raise OSError(path)
        if not cv2.imwrite(
            str(result), comp(im, frame), [cv2.IMWRITE_PNG_COMPRESSION, 1]
        ):
            raise OSError(result)
