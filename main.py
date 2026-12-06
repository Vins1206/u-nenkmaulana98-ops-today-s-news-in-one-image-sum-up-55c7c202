#!/usr/bin/env python3
"""THE WORLD TODAY - Monday 7 December 2026, in one image.

A program that writes ONE newspaper-style front page (PNG, 1024x1024)
summing up the world news of Monday 7 December 2026.

Pure Python standard library only: no network, no clock, no randomness,
no third-party packages. The PNG is encoded by hand (zlib + struct) and
every letter is drawn from a small built-in 5x7 bitmap font, so the output
is byte-identical on every run.

Stories are the verified developments leading into Monday 7 December 2026
(Reko Diq, Gaza, Ukraine, Hormuz, the Fort Hood execution, AI cryptography
research), each named with its source and dated 7 December 2026 on the page,
as the competition requires.

Usage:
    python3 main.py
Writes /output/entry.png (or $OUTPUT_PATH when set).
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)
INK = (17, 17, 17)
INK_SOFT = (58, 52, 44)
RULE = (17, 17, 17)
RED = (168, 32, 26)
BLUE = (28, 68, 120)
TEAL = (18, 96, 104)
OCHRE = (176, 118, 44)
GREY = (120, 116, 108)
LIGHT = (232, 226, 212)
WHITE = (255, 255, 255)
SKY = (196, 216, 232)
SEA = (32, 110, 128)
SAND = (214, 182, 128)
MOUNTAIN = (122, 88, 58)
DARK = (38, 38, 38)
FLAME = (224, 110, 32)
PURPLE = (74, 52, 110)
GREEN = (46, 110, 62)

# ------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 characters ('#' = ink, '.' = empty).
FONT = {
    'A': ("#####", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    'a': (".....", ".....", ".###.", "....#", ".####", "#...#", ".###."),
    'b': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    'c': (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    'd': ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    'e': (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    'f': ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."),
    'g': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    'h': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'i': (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
    'j': (".....", "...#.", ".....", "..##.", "...#.", "...#.", ".##.."),
    'k': ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    'l': (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'm': (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    'n': (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    'p': (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    'q': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    'r': (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    's': (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    't': (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    'u': (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    'v': (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'w': (".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."),
    'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    'y': (".....", ".....", "#...#", "#...#", ".####", "....#", ".###."),
    'z': (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': (".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".....", ".##..", ".#..."),
    ';': (".....", ".##..", ".....", ".....", ".##..", ".##..", ".#..."),
    ':': (".....", ".##..", ".....", ".....", ".##..", ".##..", "....."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '\\': ("#....", "#....", ".#...", "..#..", "...#.", "....#", "....#"),
    '&': (".###.", "#...#", "#...#", ".#...", "#.#.#", "#..#.", ".##.#"),
    '%': ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '#': ("#.#.#", "#.#.#", "#####", "#.#.#", "#####", "#.#.#", "#.#.#"),
    '@': (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    '*': (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '<': ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    '>': (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
    '[': (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    ']': ("###..", "...#.", "...#.", "...#.", "...#.", "...#.", "###.."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    '•': (".....", ".....", ".###.", ".###.", ".###.", ".....", "....."),
}
UNKNOWN = ("#####", "#...#", "#...#", "#...#", "#...#", "#...#", "#####")


def clean(text):
    return (text.replace("\u2019", "'").replace("\u201c", '"')
                .replace("\u201d", '"').replace("\u2014", "-")
                .replace("\u2013", "-").replace("\u00a0", " "))


def text_width(text, scale):
    return len(clean(text)) * 6 * scale


def wrap(text, scale, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = clean(text).split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            row = bytes(color) * (x1 - x0)
            self.px[base:base + len(row)] = row

    def hline(self, x, y, w, color, t=1):
        self.rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.rect(x, y, t, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
        miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if d == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / d
                b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / d
                c = 1 - a - b
                if a >= 0 and b >= 0 and c >= 0:
                    self.set(xx, yy, color)

    def frame(self, x, y, w, h, color, t=2):
        self.hline(x, y, w, color, t)
        self.hline(x, y + h - t, w, color, t)
        self.vline(x, y, h, color, t)
        self.vline(x + w - t, y, h, color, t)

    def glyph(self, x, y, ch, scale, color):
        rows = FONT.get(ch, UNKNOWN)
        for r, row in enumerate(rows):
            for c, bit in enumerate(row):
                if bit == '#':
                    self.rect(x + c * scale, y + r * scale, scale, scale, color)

    def text(self, x, y, s, scale, color, align="left", box_w=None):
        s = clean(s)
        if align == "center" and box_w is not None:
            x = x + (box_w - text_width(s, scale)) // 2
        elif align == "right" and box_w is not None:
            x = x + box_w - text_width(s, scale)
        cx = x
        for ch in s:
            if ch == "\n":
                y += 7 * scale + 4
                cx = x
                continue
            self.glyph(cx, y, ch, scale, color)
            cx += 6 * scale
        return y + 7 * scale

    def para(self, x, y, s, scale, color, max_w, leading=4):
        for line in wrap(s, scale, max_w):
            self.text(x, y, line, scale, color)
            y += 7 * scale + leading
        return y


# --------------------------------------------------------------- scenes
def scene_mine(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + int(w * 0.82), y + int(h * 0.22), max(6, int(h * 0.16)),
              (240, 200, 90))
    cv.triangle(x, y + h, x + w // 3, y + int(h * 0.25), x + 2 * w // 3,
                y + h, MOUNTAIN)
    cv.triangle(x + w // 3, y + h, x + 2 * w // 3, y + int(h * 0.15),
                x + w, y + h, (96, 66, 42))
    cv.rect(x, y + int(h * 0.88), w, h - int(h * 0.88), SAND)
    # mine headframe
    bx = x + int(w * 0.10)
    top = y + int(h * 0.88) - int(h * 0.45)
    cv.rect(bx, top, 7, int(h * 0.45), DARK)
    cv.rect(bx + 40, top, 7, int(h * 0.45), DARK)
    cv.line(bx, top, bx + 47, top, DARK)
    cv.line(bx, y + int(h * 0.88), bx + 47, top, DARK)
    cv.line(bx + 47, y + int(h * 0.88), bx, top, DARK)
    cv.rect(bx + 13, top - 14, 20, 14, RED)
    cv.rect(x + int(w * 0.68), y + int(h * 0.78), int(w * 0.24),
            int(h * 0.08), OCHRE)
    cv.circle(x + int(w * 0.73), y + int(h * 0.88), max(4, int(h * 0.04)), DARK)
    cv.circle(x + int(w * 0.86), y + int(h * 0.88), max(4, int(h * 0.04)), DARK)


def scene_city(cv, x, y, w, h):
    cv.rect(x, y, w, h, (206, 208, 200))
    cv.circle(x + int(w * 0.12), y + int(h * 0.26), max(6, int(h * 0.18)),
              (240, 200, 90))
    fracs = [0.55, 0.85, 0.65, 0.95, 0.72, 0.58, 0.88, 0.66]
    bw = w // len(fracs)
    for i, fr in enumerate(fracs):
        hh = int(h * fr)
        cv.rect(x + i * bw + 2, y + h - hh, bw - 4, hh, (88, 90, 96))
        if hh > 24:
            cv.rect(x + i * bw + 6, y + h - hh + 8, 5, 6, (240, 210, 120))
            cv.rect(x + i * bw + 6, y + h - 22, 5, 6, (240, 210, 120))
    # smoke columns
    cv.circle(x + w // 3, y + int(h * 0.30), max(5, int(h * 0.12)),
              (150, 148, 142))
    cv.circle(x + w // 3 + 8, y + int(h * 0.16), max(6, int(h * 0.14)),
              (168, 166, 160))
    cv.circle(x + 2 * w // 3, y + int(h * 0.34), max(5, int(h * 0.10)),
              (150, 148, 142))
    cv.rect(x, y + h - 6, w, 6, (70, 70, 74))


def scene_dam(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + int(w * 0.85), y + int(h * 0.24), max(6, int(h * 0.18)),
              (240, 200, 90))
    cv.rect(x, y + int(h * 0.58), w, h - int(h * 0.58), SEA)
    cv.rect(x, y + int(h * 0.42), w, int(h * 0.16), (150, 152, 148))
    for i in range(7):
        cv.vline(x + 12 + i * (w // 7), y + int(h * 0.42), int(h * 0.16),
                 (110, 112, 108), 3)
    cv.rect(x, y + int(h * 0.38), w, 5, DARK)
    cv.hline(x + 14, y + int(h * 0.72), int(w * 0.30), WHITE, 2)
    cv.hline(x + int(w * 0.55), y + int(h * 0.80), int(w * 0.30), WHITE, 2)
    cv.hline(x + int(w * 0.30), y + int(h * 0.88), int(w * 0.34), WHITE, 2)


def scene_sea(cv, x, y, w, h):
    cv.rect(x, y, w, h, (238, 196, 130))
    cv.rect(x, y + h // 2, w, h - h // 2, SEA)
    cv.circle(x + int(w * 0.12), y + int(h * 0.26), max(6, int(h * 0.18)),
              (240, 200, 90))
    # two tankers
    for tx, tw in ((x + 12, 110), (x + w - 140, 122)):
        cv.rect(tx, y + int(h * 0.62), tw, int(h * 0.20), DARK)
        cv.rect(tx + tw - 30, y + int(h * 0.44), 16, int(h * 0.20), RED)
        cv.rect(tx + 8, y + int(h * 0.52), 24, int(h * 0.12), WHITE)
    # flames
    fx = x + w // 2
    cv.triangle(fx - 14, y + int(h * 0.82), fx, y + int(h * 0.25),
                fx + 14, y + int(h * 0.82), FLAME)
    cv.triangle(fx - 7, y + int(h * 0.82), fx, y + int(h * 0.42),
                fx + 7, y + int(h * 0.82), (250, 200, 60))
    cv.line(x + 8, y + int(h * 0.90), x + w - 8, y + int(h * 0.90), WHITE)


def scene_court(cv, x, y, w, h):
    cv.rect(x, y, w, h, (222, 226, 232))
    cv.triangle(x + int(w * 0.08), y + int(h * 0.30), x + w // 2,
                y + int(h * 0.08), x + int(w * 0.92), y + int(h * 0.30),
                (52, 62, 84))
    cv.circle(x + w // 2, y + int(h * 0.22), max(5, int(h * 0.09)), WHITE)
    for i in range(5):
        cx = x + int(w * 0.10) + i * int(w * 0.20)
        cv.rect(cx, y + int(h * 0.34), 11, int(h * 0.54), WHITE)
    cv.rect(x + 12, y + int(h * 0.88), w - 24, int(h * 0.08), (52, 62, 84))
    cv.rect(x, y, 8, h, RED)
    cv.rect(x + w - 8, y, 8, h, RED)


def scene_lock(cv, x, y, w, h):
    cv.rect(x, y, w, h, (226, 216, 240))
    for i in range(6):
        cv.circle(x + 22 + i * 16, y + 18, 4, PURPLE)
        cv.circle(x + 30 + i * 16, y + 34, 4, (150, 130, 190))
    # padlock
    lx, ly = x + w // 2 - 34, y + h // 2 - 18
    cv.rect(lx, ly + 22, 68, 52, PURPLE)
    cv.rect(lx + 12, ly, 44, 30, (150, 130, 190))
    cv.rect(lx + 20, ly + 8, 28, 22, (226, 216, 240))
    cv.circle(lx + 34, ly + 42, 8, WHITE)
    cv.rect(lx + 31, ly + 44, 6, 18, WHITE)
    cv.text(x + 12, y + h - 26, "0 1 0 1 1 0", 2, PURPLE)


# -------------------------------------------------------------- the page
def kicker(cv, x, y, label, color):
    cv.text(x, y, label, 2, color)
    cv.hline(x, y + 18, 64, color, 3)
    return y + 26


def source_line(cv, x, y, text):
    cv.text(x, y, text, 2, INK_SOFT)
    return y + 18


def story_card(cv, x, y, w, h, kick, headline, body, source, scene):
    cv.frame(x, y, w, h, INK, 2)
    pad = 14
    scene(cv, x + 2, y + 2, w - 4, 64)
    ty = kicker(cv, x + pad, y + 74, kick, RED)
    for line in headline:
        cv.text(x + pad, ty, line, 3, INK)
        ty += 22
    ty += 2
    cv.para(x + pad, ty, body, 2, INK_SOFT, w - 2 * pad, leading=2)
    source_line(cv, x + pad, y + h - 22, source)


def build():
    cv = Canvas(W, H, PAPER)
    mx = 28
    cw = W - 2 * mx  # 968

    # ---- masthead
    cv.text(mx, 20, "THE WORLD TODAY", 7, INK, align="center", box_w=cw)
    cv.hline(mx, 82, cw, RULE, 4)
    cv.text(mx, 92, "MONDAY, 7 DECEMBER 2026", 3, RED, align="center", box_w=cw)
    cv.text(mx, 92, "WORLD EDITION", 2, INK_SOFT)
    cv.text(mx, 92, "ONE PAGE, ONE DAY", 2, INK_SOFT, align="right", box_w=cw)
    cv.hline(mx, 124, cw, RULE, 2)

    # ---- lead story
    ly = 136
    lh = 246
    cv.frame(mx, ly, cw, lh, INK, 3)
    lx = mx + 16
    lw = 600
    ty = kicker(cv, lx, ly + 14, "PAKISTAN  •  LEAD STORY", RED)
    for line in ("EIGHT HOSTAGES KILLED", "IN ATTACK ON", "REKO DIQ MINE"):
        cv.text(lx, ty, line, 4, INK)
        ty += 32
    ty += 6
    ty = cv.para(lx, ty,
                 "Gunmen stormed the Reko Diq copper-and-gold mine in "
                 "Balochistan. Eight hostages were killed and all seven "
                 "attackers died, officials said. Work is suspended at "
                 "the huge undeveloped deposit.",
                 2, INK_SOFT, lw)
    source_line(cv, lx, ly + lh - 28, "Source: Dawn and AP  —  7 Dec 2026")
    scene_mine(cv, mx + 640, ly + 3, cw - 643, lh - 6)

    # ---- row 2: Gaza + Ukraine
    ry = 394
    rh = 220
    half = (cw - 16) // 2
    story_card(cv, mx, ry, half, rh,
               "GAZA  •  MIDDLE EAST",
               ("ISRAEL SAYS IT KILLED", "HAMAS MILITARY CHIEF"),
               "Nafiz Sobaih, 52, died in a Gaza City strike. Six "
               "were killed, including two children.",
               "Source: AP / Reuters — 7 Dec 2026", scene_city)
    story_card(cv, mx + half + 16, ry, half, rh,
               "UKRAINE  •  EUROPE",
               ("TWELVE KILLED AS RUSSIA", "HITS KYIV AND KANIV DAM"),
               "Missiles and drones struck Kyiv and the Kaniv dam. "
               "Ukraine counted 25 missiles and 123 drones launched.",
               "Source: Reuters  —  7 Dec 2026", scene_dam)

    # ---- row 3: Hormuz + United States
    ry2 = 626
    story_card(cv, mx, ry2, half, rh,
               "STRAIT OF HORMUZ  •  ENERGY",
               ("IRAN SAYS FIVE TANKERS", "CAUGHT FIRE NEAR HORMUZ"),
               "Iran said five tankers caught fire in a ship-to-ship "
               "transfer. A hit Indian tanker lost no crew.",
               "Source: Anadolu/Reuters — 7 Dec 2026", scene_sea)
    story_card(cv, mx + half + 16, ry2, half, rh,
               "UNITED STATES  •  JUSTICE",
               ("FIRST U.S. MILITARY", "EXECUTION SINCE 1961"),
               "Nidal Hasan, convicted of the 2009 Fort Hood shooting, "
               "was executed by firing squad in Texas.",
               "Source: Stars & Stripes — 7 Dec 2026", scene_court)

    # ---- bottom band: AI story + In brief
    by = 858
    bh = 110
    cv.frame(mx, by, 620, bh, INK, 2)
    cv.text(mx + 14, by + 10, "AI LABS FIND CRACKS IN WEB ENCRYPTION", 2, RED)
    cv.para(mx + 14, by + 34,
            "Anthropic and OpenAI independently found weaknesses in the "
            "maths behind internet encryption. Both labs said: no "
            "immediate threat.",
            2, INK_SOFT, 592, leading=2)
    source_line(cv, mx + 14, by + bh - 22,
                "Source: Anthropic / OpenAI  —  7 Dec 2026")
    bx = mx + 636
    bw = cw - 636
    cv.frame(bx, by, bw, bh, INK, 2)
    cv.text(bx + 12, by + 10, "IN BRIEF", 2, RED)
    cv.para(bx + 12, by + 32,
            "• Schumer to retire in 2028 (NYT)  • Fujian tunnel fire "
            "kills 26  • Australia under-16 ban: 1.5m accounts",
            2, INK_SOFT, bw - 24, leading=1)

    # ---- footer
    cv.hline(mx, 982, cw, RULE, 2)
    cv.text(mx, 988, "Every story on this page is dated Monday 7 December 2026.",
            2, INK_SOFT, align="center", box_w=cw)
    return cv


# -------------------------------------------------------------- PNG write
def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    cv = build()
    n = write_png(cv, out)
    print("wrote %s (%d bytes, %dx%d)" % (out, n, cv.w, cv.h))


if __name__ == "__main__":
    main()
