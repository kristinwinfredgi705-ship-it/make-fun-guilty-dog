#!/usr/bin/env python3
"""Caught Red-Pawed: one square picture, drawn entirely by code.

A dog sits up very straight beside the wreckage of Christmas dinner,
paws raised in surrender and eyes fixed innocently on the ceiling.
The evidence disagrees: cranberry-red paw prints march from the
toppled table straight to its one scarlet paw, gravy is smeared
across its muzzle and chest, a sausage link hangs from one ear,
and the turkey platter in front of it holds nothing but a bone.

Standard library only, no network, deterministic output.  The scene
is rasterised at twice final size and averaged down for smooth
edges, then written as a hand-encoded PNG.
"""

import math
import os
import struct
import zlib

W = H = 1024
SS = 2                      # supersampling factor
CW, CH = W * SS, H * SS    # canvas size


# ---------------------------------------------------------------- canvas

class Canvas:
    def __init__(self):
        self.px = bytearray(CW * CH * 3)

    def set(self, x, y, rgb, alpha=255):
        if 0 <= x < CW and 0 <= y < CH:
            i = (y * CW + x) * 3
            if alpha >= 255:
                self.px[i:i + 3] = bytes(rgb)
            elif alpha > 0:
                a = alpha / 255.0
                for k in range(3):
                    self.px[i + k] = int(self.px[i + k] * (1 - a) + rgb[k] * a)

    def rect(self, x0, y0, x1, y1, rgb, alpha=255):
        for y in range(int(y0 * SS), int(y1 * SS)):
            for x in range(int(x0 * SS), int(x1 * SS)):
                self.set(x, y, rgb, alpha)

    def ellipse(self, cx, cy, rx, ry, rgb, alpha=255, rot=0.0):
        ca, sa = math.cos(rot), math.sin(rot)
        ext = max(rx, ry) + 2
        for y in range(int((cy - ext) * SS), int((cy + ext) * SS)):
            for x in range(int((cx - ext) * SS), int((cx + ext) * SS)):
                dx, dy = x / SS - cx, y / SS - cy
                u = (dx * ca + dy * sa) / rx
                v = (-dx * sa + dy * ca) / ry
                if u * u + v * v <= 1.0:
                    self.set(x, y, rgb, alpha)

    def ring(self, cx, cy, rx, ry, width, rgb, alpha=255, rot=0.0,
             a0=0.0, a1=2 * math.pi):
        steps = max(24, int(max(rx, ry) * SS))
        for s in range(steps + 1):
            t = a0 + (a1 - a0) * s / steps
            x = cx + rx * math.cos(t) * math.cos(rot) - ry * math.sin(t) * math.sin(rot)
            y = cy + rx * math.cos(t) * math.sin(rot) + ry * math.sin(t) * math.cos(rot)
            self.ellipse(x, y, width / 2, width / 2, rgb, alpha)

    def poly(self, pts, rgb, alpha=255):
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
            y = yy / SS
            nodes = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for j in range(0, len(nodes) - 1, 2):
                for xx in range(int(nodes[j] * SS), int(nodes[j + 1] * SS) + 1):
                    self.set(xx, yy, rgb, alpha)

    def line(self, x0, y0, x1, y1, width, rgb, alpha=255):
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(2, int(dist * SS))
        for s in range(steps + 1):
            t = s / steps
            self.ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                         width / 2, width / 2, rgb, alpha)

    def curve(self, pts, width, rgb, alpha=255):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            self.line(x0, y0, x1, y1, width, rgb, alpha)


def bez(p0, p1, p2, n=28):
    out = []
    for i in range(n + 1):
        t = i / n
        out.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                    (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
    return out


# ---------------------------------------------------------------- palette

WALL = (38, 74, 72)
WALL_D = (29, 58, 58)
CREAM = (250, 238, 214)
FLOOR = (146, 94, 58)
FLOOR_D = (122, 76, 46)
RUG = (150, 42, 44)
RUG_D = (124, 32, 38)
GREEN = (34, 96, 54)
GREEN_D = (24, 72, 42)
GREEN_L = (52, 128, 70)
RED = (196, 38, 44)
RED_D = (154, 26, 34)
SAUCE = (176, 24, 46)       # cranberry, the incriminating red
GOLD = (240, 184, 64)
BROWN = (122, 76, 44)
DOG = (196, 138, 82)        # warm tan coat
DOG_D = (158, 102, 58)
DOG_L = (238, 204, 158)
EAR = (110, 66, 38)
INK = (38, 28, 24)
WHITE = (255, 252, 246)
GREY = (176, 182, 188)
GREY_D = (128, 136, 144)
GRAVY = (128, 82, 40)
PEA = (86, 158, 66)
CARROT = (232, 122, 44)
PINK = (244, 164, 150)


def pawprint(c, cx, cy, scale, rot, rgb, alpha=235):
    """One paw print: a pad plus four toes, rotated as a group."""
    ca, sa = math.cos(rot), math.sin(rot)

    def place(dx, dy, rx, ry):
        c.ellipse(cx + dx * ca - dy * sa, cy + dx * sa + dy * ca,
                  rx, ry, rgb, alpha, rot=rot)

    place(0, 8 * scale, 17 * scale, 13 * scale)
    for dx, dy in ((-20, -8), (-7, -15), (7, -15), (20, -8)):
        place(dx * scale, dy * scale, 7 * scale, 9 * scale)


def bone(c, cx, cy, length, rot):
    ca, sa = math.cos(rot), math.sin(rot)
    x0, y0 = cx - length / 2 * ca, cy - length / 2 * sa
    x1, y1 = cx + length / 2 * ca, cy + length / 2 * sa
    c.line(x0, y0, x1, y1, 17, WHITE)
    for ex, ey in ((x0, y0), (x1, y1)):
        for s in (-1, 1):
            c.ellipse(ex - sa * 11 * s, ey + ca * 11 * s, 14, 14, WHITE)
    c.line(x0, y0, x1, y1, 6, (232, 222, 200))


# ---------------------------------------------------------------- scene

def draw():
    c = Canvas()

    # --- room ------------------------------------------------------
    c.rect(0, 0, W, 724, WALL)
    c.rect(0, 0, W, 96, WALL_D)
    for x in range(0, W, 128):                      # faint wall panels
        c.rect(x, 96, x + 4, 724, WALL_D, 90)
    c.rect(0, 700, W, 728, CREAM)                   # skirting board
    c.rect(0, 728, W, H, FLOOR)
    for i, y in enumerate(range(760, H, 52)):       # floor boards
        c.rect(0, y, W, y + 5, FLOOR_D)
        c.rect((i * 317) % W, y - 48, (i * 317) % W + 5, y, FLOOR_D)
    # warm lamplight pooling behind the suspect, like a spotlight
    for rx, ry, a in ((430, 400, 9), (350, 326, 11), (268, 252, 13)):
        c.ellipse(500, 470, rx, ry, (255, 214, 150), a)
    # rug, askew
    c.poly([(96, 806), (936, 772), (986, 1002), (52, 1006)], RUG)
    c.poly([(128, 826), (910, 794), (950, 982), (88, 986)], RUG_D)
    c.poly([(160, 844), (884, 814), (918, 964), (124, 966)], RUG)

    # garland with lights across the top
    for seg in range(4):
        x0 = seg * 256
        pts = bez((x0, 26), (x0 + 128, 118), (x0 + 256, 26))
        c.curve(pts, 15, GREEN_D)
        c.curve([(x, y - 4) for x, y in pts], 8, GREEN)
        for i in range(1, 8):
            x, y = pts[i * 3]
            col = (RED, GOLD, (96, 170, 230), PINK)[(seg + i) % 4]
            c.ellipse(x, y + 13, 15, 15, col, 60)   # glow
            c.ellipse(x, y + 13, 8, 10, col)
            c.ellipse(x - 3, y + 9, 3, 3, WHITE, 200)

    # --- Christmas tree, left --------------------------------------
    c.rect(150, 640, 196, 712, BROWN)               # trunk
    c.poly([(104, 712), (242, 712), (224, 664), (122, 664)], RED_D)  # pot
    for cx, cy, rx, ry, col in (
            (173, 596, 168, 118, GREEN_D), (173, 478, 138, 108, GREEN),
            (173, 368, 106, 96, GREEN_D), (173, 272, 72, 82, GREEN)):
        c.ellipse(cx, cy, rx, ry, col)
        for k in range(9):                          # branch scallops
            a = math.pi * (0.08 + 0.105 * k)
            c.ellipse(cx + rx * 0.92 * math.cos(a), cy + ry * 0.86 * math.sin(a),
                      30, 22, col)
    for i, (x, y) in enumerate(((110, 560), (232, 540), (168, 612), (96, 452),
                                (246, 438), (176, 500), (128, 348), (222, 330),
                                (172, 402), (150, 262), (206, 252))):
        col = (RED, GOLD, (96, 170, 230), PINK)[i % 4]
        c.ellipse(x, y, 14, 14, col)
        c.ellipse(x - 4, y - 5, 4, 4, WHITE, 210)
    # star, knocked crooked
    star = []
    for i in range(10):
        a = -math.pi / 2 + 0.42 + i * math.pi / 5
        r = 40 if i % 2 == 0 else 17
        star.append((173 + r * math.cos(a), 168 + r * math.sin(a)))
    c.poly(star, GOLD)
    c.ellipse(173, 168, 8, 8, (255, 220, 130))
    # one bauble escaped onto the floor
    c.ellipse(300, 742, 17, 17, RED)
    c.ellipse(294, 736, 5, 5, WHITE, 210)
    c.line(300, 726, 322, 706, 3, GOLD)

    # --- ruined dinner table, right --------------------------------
    # tipped chair behind the table
    c.line(902, 700, 968, 596, 17, BROWN)
    c.line(902, 700, 838, 612, 17, BROWN)
    c.line(838, 612, 968, 596, 15, BROWN)
    c.line(868, 660, 942, 646, 12, BROWN)
    c.line(902, 700, 884, 762, 15, BROWN)
    c.line(902, 700, 946, 756, 15, BROWN)

    # table legs, one splayed
    c.line(566, 486, 552, 700, 20, BROWN)
    c.line(934, 486, 962, 692, 20, BROWN)
    c.line(700, 486, 700, 676, 16, (104, 64, 38))
    # tablecloth dragged halfway off toward the dog
    c.poly([(520, 452), (976, 438), (976, 500), (700, 512),
            (596, 612), (512, 540)], WHITE)
    c.poly([(520, 452), (976, 438), (976, 500), (700, 512),
            (596, 612), (512, 540)], (0, 0, 0), 0)  # no-op keeps order clear
    for i in range(6):                              # red check stripes
        x = 560 + i * 74
        c.line(x, 452, x - 26, 556 - abs(i - 2) * 16, 9, RED, 150)
    c.line(520, 452, 976, 438, 8, RED)
    # tabletop edge showing where the cloth slid away
    c.poly([(520, 452), (700, 446), (660, 428), (540, 430)], (160, 104, 62))

    # wreckage on the table: tilted plates, fallen candle, spilt peas
    c.ellipse(828, 428, 86, 24, WHITE)
    c.ellipse(828, 426, 62, 16, (238, 232, 218))
    c.ellipse(818, 420, 34, 12, GRAVY, 220)         # gravy slick
    c.ellipse(660, 438, 56, 17, WHITE, rot=-0.16)
    c.ellipse(660, 436, 38, 11, SAUCE, 200, rot=-0.16)
    c.line(724, 404, 782, 430, 15, CREAM)           # candle, fallen
    c.ellipse(716, 402, 9, 13, GOLD)
    c.ellipse(716, 402, 4, 7, (255, 226, 150))
    c.ellipse(742, 438, 30, 9, GRAVY, 170)          # wax / gravy pool
    for x, y in ((760, 452), (796, 446), (884, 448), (920, 440),
                 (700, 458), (640, 466), (606, 500), (578, 548)):
        c.ellipse(x, y, 9, 9, PEA)
        c.ellipse(x - 3, y - 3, 3, 3, (170, 220, 140))
    for x, y, r in ((866, 452, 0.5), (730, 466, -0.4), (612, 524, 0.9)):
        c.ellipse(x, y, 22, 10, CARROT, rot=r)      # stray carrots
    # gravy boat upended, still dripping off the cloth corner
    c.ellipse(566, 520, 34, 20, GREY, rot=0.7)
    c.ellipse(552, 536, 22, 12, GRAVY, rot=0.7)
    c.curve(bez((540, 552), (528, 592), (536, 636)), 7, GRAVY, 220)
    c.ellipse(538, 648, 16, 8, GRAVY, 220)
    # far end of the table, clear of the raised paw: a stack of plates
    # sliding apart, a torn Christmas cracker, and the cranberry bowl
    # tipped on its side, still spilling down the cloth
    for i, (px, py, tilt) in enumerate(((924, 432, 0.08), (930, 418, -0.12),
                                        (920, 404, 0.18))):
        c.ellipse(px, py, 54, 14, WHITE, rot=tilt)
        c.ellipse(px, py - 2, 37, 9, (238, 232, 218), rot=tilt)
    # torn Christmas cracker lying across the cloth's front edge
    c.line(872, 458, 928, 446, 17, RED)
    c.line(872, 458, 928, 446, 7, GOLD)
    c.poly([(856, 446), (874, 450), (870, 468), (852, 464)], GOLD)
    c.poly([(926, 434), (944, 440), (938, 456), (922, 452)], GOLD)
    # cranberry bowl tipped against the plate stack, spilling sauce
    c.ellipse(862, 420, 34, 24, GREY, rot=-0.9)
    c.ellipse(850, 434, 24, 14, SAUCE, rot=-0.9)
    c.curve(bez((842, 446), (838, 470), (846, 488)), 9, SAUCE, 225)
    c.ellipse(848, 496, 17, 9, SAUCE, 225)
    # and one scarlet paw print stamped right on the white cloth
    pawprint(c, 908, 490, 0.8, 0.35, SAUCE, 235)

    # --- the suspect -----------------------------------------------
    # soft shadow grounding the suspect on the rug
    c.ellipse(492, 916, 300, 52, (70, 24, 26), 110)
    # tail thumping guiltily out to the left, tip blurred with motion
    # arcs: the one part of the dog that refuses to play innocent
    c.curve(bez((348, 848), (228, 908), (152, 852)), 38, DOG_D)
    c.curve(bez((348, 848), (228, 908), (152, 852)), 20, DOG)
    c.ellipse(146, 844, 28, 28, DOG_L)
    c.ring(138, 838, 54, 54, 7, CREAM, 150, a0=2.2, a1=4.4)
    c.ring(138, 838, 80, 80, 7, CREAM, 90, a0=2.35, a1=4.25)

    # haunches and upright body
    c.ellipse(348, 812, 104, 92, DOG_D, rot=0.35)
    c.ellipse(636, 812, 104, 92, DOG_D, rot=-0.35)
    c.ellipse(492, 676, 178, 208, DOG)
    c.ellipse(492, 712, 118, 158, DOG_L)           # cream chest
    # gravy handprint of shame on the chest
    pawprint(c, 452, 668, 1.15, 0.5, GRAVY, 210)
    pawprint(c, 556, 700, 0.8, -0.7, SAUCE, 215)
    c.ellipse(548, 752, 26, 15, SAUCE, 190, rot=-0.4)
    c.ellipse(420, 792, 18, 11, GRAVY, 200, rot=0.3)

    # hind paws splayed at the base
    for cx, rot in ((330, 0.5), (654, -0.5)):
        c.ellipse(cx, 896, 62, 34, DOG, rot=rot)
        for k in (-1, 0, 1):
            c.line(cx + k * 26 - 6, 884, cx + k * 26 - 6, 906, 5, DOG_D)

    # front legs: one planted at its side, one raised in surrender
    c.curve(bez((372, 690), (306, 796), (282, 880)), 52, DOG)
    c.ellipse(278, 894, 46, 30, DOG_L)
    for k in (-1, 0, 1):
        c.line(278 + k * 24, 882, 278 + k * 24, 904, 5, DOG_D)
    c.curve(bez((606, 650), (742, 612), (800, 522)), 50, DOG)   # raised arm
    c.curve(bez((606, 650), (742, 612), (800, 522)), 50, DOG)
    # THE red paw, held up clear of ear and table for all to see
    c.ellipse(812, 486, 56, 62, SAUCE, rot=0.25)
    for dx, dy in ((-42, -46), (-14, -62), (15, -62), (42, -44)):
        c.ellipse(812 + dx, 486 + dy, 17, 21, SAUCE, rot=dx / 90.0)
    c.ellipse(812, 500, 32, 36, (140, 16, 36), rot=0.25)        # pad shading
    c.ellipse(792, 462, 13, 19, (226, 92, 104), 200, rot=0.4)   # wet shine
    c.curve(bez((796, 542), (790, 578), (798, 602)), 8, SAUCE, 230)  # drip
    c.ellipse(800, 614, 10, 13, SAUCE, 230)

    # collar and bell
    c.ring(492, 540, 128, 62, 30, RED, a0=0.15 * math.pi, a1=0.85 * math.pi)
    c.ellipse(492, 604, 24, 24, GOLD)
    c.line(474, 610, 510, 610, 5, (176, 128, 32))
    c.ellipse(492, 620, 6, 6, (140, 98, 24))

    # ears: long, drooping, one wearing a sausage link
    c.ellipse(330, 420, 62, 148, EAR, rot=0.28)
    c.ellipse(338, 436, 36, 112, (138, 90, 54), rot=0.28)
    c.ellipse(654, 420, 62, 148, EAR, rot=-0.28)
    c.ellipse(646, 436, 36, 112, (138, 90, 54), rot=-0.28)
    # a whole string of sausages draped over the ear like a necklace,
    # still joined link to link: it dragged them off the table whole
    c.curve(bez((624, 486), (676, 540), (664, 622)), 5, (214, 180, 140))
    for sx, sy, sr in ((648, 522, -0.55), (672, 568, -0.25), (662, 616, 0.15)):
        c.ellipse(sx, sy, 21, 36, (168, 84, 52), rot=sr)
        c.ellipse(sx - 7, sy - 12, 8, 15, (214, 140, 96), 220, rot=sr)
        c.ellipse(sx, sy - 34, 6, 6, (140, 66, 40))

    # head, chin up in wounded dignity
    c.ellipse(492, 392, 186, 168, DOG)
    c.ellipse(492, 300, 150, 84, DOG)               # brow dome
    c.ellipse(404, 452, 66, 58, DOG_L, alpha=160)  # cheek patches
    c.ellipse(580, 452, 66, 58, DOG_L, alpha=160)
    # muzzle
    c.ellipse(492, 486, 104, 74, DOG_L)
    # gravy beard: the whole muzzle is evidence
    c.ellipse(492, 528, 84, 40, GRAVY, 235)
    c.ellipse(438, 500, 40, 30, GRAVY, 220, rot=0.5)
    c.ellipse(550, 502, 38, 28, GRAVY, 220, rot=-0.5)
    c.curve(bez((452, 556), (448, 586), (456, 606)), 9, GRAVY, 230)
    c.curve(bez((528, 558), (534, 584), (528, 600)), 8, SAUCE, 230)
    # nose
    c.ellipse(492, 448, 42, 30, INK)
    c.ellipse(478, 438, 13, 8, (120, 104, 96))
    c.line(492, 476, 492, 496, 7, INK)
    # tiny wavy guilty mouth under the gravy
    mouth = [(452 + i * 10, 512 + (7 if i % 2 else -7)) for i in range(9)]
    c.curve(mouth, 7, (90, 52, 34))
    # and the tongue, caught mid-lick, curling out to steal one last
    # taste of cranberry off the corner of its mouth
    c.curve(bez((524, 522), (572, 540), (584, 500)), 30, (238, 128, 140))
    c.curve(bez((524, 522), (572, 540), (584, 500)), 12, (248, 168, 176))
    c.ellipse(586, 494, 13, 11, SAUCE, 235, rot=-0.4)
    # one crumb stuck to the chin, for the close-up
    c.ellipse(540, 548, 10, 8, (214, 164, 96))

    # eyes: huge, wet, staring hard at the ceiling corner
    for cx in (414, 570):
        c.ellipse(cx, 372, 52, 60, WHITE)
        # iris shoved hard into the top corner, away from the mess:
        # it is looking at anything in the room except the table
        c.ellipse(cx - 24, 340, 30, 34, (92, 54, 30))
        c.ellipse(cx - 24, 340, 16, 19, INK)
        c.ellipse(cx - 32, 328, 9, 9, WHITE)
        c.ellipse(cx - 14, 352, 5, 5, WHITE, 220)
        c.ring(cx, 372, 52, 60, 7, INK, a0=math.pi * 1.02, a1=math.pi * 1.98)
        # wet lower lid, brimming
        c.ring(cx, 372, 50, 58, 5, (150, 190, 220), 170,
               a0=math.pi * 0.18, a1=math.pi * 0.82)
    # brows hoisted inner-end-first, the classic guilty-dog slope
    c.curve(bez((358, 302), (408, 258), (470, 276)), 14, EAR)
    c.curve(bez((514, 276), (576, 258), (626, 302)), 14, EAR)
    # blush of shame
    c.ellipse(356, 470, 34, 20, PINK, 150, rot=0.3)
    c.ellipse(628, 470, 34, 20, PINK, 150, rot=-0.3)
    # sweat drops flying off
    for x, y, s in ((300, 300, 1.0), (688, 286, 1.15), (726, 368, 0.8)):
        c.poly([(x, y - 26 * s), (x - 14 * s, y + 8 * s), (x + 14 * s, y + 8 * s)],
               (120, 196, 236))
        c.ellipse(x, y + 10 * s, 15 * s, 13 * s, (120, 196, 236))
        c.ellipse(x - 5 * s, y + 4 * s, 4 * s, 5 * s, WHITE, 220)

    # Santa hat, slipped sideways in the struggle
    c.poly([(404, 252), (560, 196), (648, 120), (612, 236), (520, 282)],
           RED, )
    c.curve(bez((404, 252), (500, 292), (612, 236)), 44, WHITE)  # brim
    # one small cranberry paw print stamped on the white brim, too
    pawprint(c, 566, 252, 0.55, 0.45, SAUCE, 235)
    c.ellipse(652, 112, 34, 34, WHITE)                            # pompom
    c.ellipse(640, 100, 12, 12, (238, 232, 220))

    # --- foreground evidence ---------------------------------------
    # the empty turkey platter, licked clean but for one bone
    c.ellipse(492, 928, 238, 62, GREY_D)
    c.ellipse(492, 920, 238, 62, GREY)
    c.ellipse(492, 918, 196, 48, (206, 212, 218))
    c.ellipse(430, 922, 90, 26, GRAVY, 160, rot=-0.08)   # lick marks
    c.ellipse(566, 912, 70, 20, SAUCE, 150, rot=0.1)
    bone(c, 500, 916, 150, -0.32)
    for x, y in ((352, 930), (640, 936), (600, 892), (386, 894)):
        c.ellipse(x, y, 10, 10, PEA)
    # smashed Christmas pudding with holly, still wearing its dignity
    c.ellipse(836, 916, 78, 30, GREY)
    c.ellipse(836, 900, 66, 40, (92, 54, 34))
    c.ellipse(812, 884, 34, 20, (116, 72, 44), rot=-0.3)
    c.ellipse(862, 890, 28, 16, (116, 72, 44), rot=0.4)
    for dx, dy, r in ((-16, -38, -0.7), (16, -38, 0.7)):
        c.ellipse(836 + dx, 862 + dy + 38, 22, 10, GREEN, rot=r)
    c.ellipse(836, 856, 11, 11, RED)
    c.ellipse(820, 866, 9, 9, RED)
    c.ellipse(852, 866, 9, 9, RED)
    # fork, bent in the fray
    c.line(150, 940, 252, 896, 9, GREY_D)
    for k in (-1, 0, 1):
        c.line(252, 896, 282, 884 + k * 14, 6, GREY_D)

    # cranberry paw-print trail: one clear alternating line of prints
    # marching from under the table, across the rug, to the platter
    trail = ((936, 724, 1.05, 2.7), (858, 788, 1.1, 3.0), (782, 740, 1.05, 3.35),
             (714, 812, 1.15, 3.65), (762, 922, 1.1, 3.95))
    for x, y, s, r in trail:
        pawprint(c, x, y, s, r, SAUCE, 235)
    # gravy splats for good measure
    for x, y, rx, ry in ((880, 664, 34, 14), (168, 660, 28, 12),
                         (756, 664, 22, 10), (268, 956, 40, 14)):
        c.ellipse(x, y, rx, ry, GRAVY, 180)
        c.ellipse(x + rx + 12, y + 6, 8, 6, GRAVY, 180)
        c.ellipse(x - rx - 10, y - 4, 6, 5, GRAVY, 180)

    return c


# ---------------------------------------------------------------- output

def downsample(c):
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            i = (y * W + x) * 3
            base = ((2 * y) * CW + 2 * x) * 3
            for k in range(3):
                out[i + k] = (c.px[base + k] + c.px[base + 3 + k] +
                              c.px[base + CW * 3 + k] +
                              c.px[base + CW * 3 + 3 + k] + 2) // 4
    return out


def encode_png(rgb):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def main():
    png = encode_png(downsample(draw()))
    targets = [os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "entry.png")]
    extra = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(extra, exist_ok=True)
        targets.append(os.path.join(extra, "entry.png"))
    except OSError:
        pass
    for path in targets:
        with open(path, "wb") as fh:
            fh.write(png)
    print(f"wrote entry.png {W}x{H} {len(png)} bytes")


if __name__ == "__main__":
    main()
