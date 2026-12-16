# SPDX-License-Identifier: MIT
"""Snowman ice-cream seller melting bravely on his first beach shift (day one).
Pure stdlib: draws a 1024x1024 RGB scene and encodes PNG via zlib/struct."""
import os, zlib, struct, math, random

W = H = 1024
buf = bytearray(W * H * 3)
INK = (46, 52, 84)          # deep navy outline
SNOW = (250, 252, 255)
SNOW_SH = (196, 222, 246)   # blue shadow on snow
SNOW_MID = (226, 240, 252)

def setp(x, y, c, a=255):
    x = int(x); y = int(y)
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 255:
            buf[i], buf[i+1], buf[i+2] = c
        else:
            t = a / 255.0
            buf[i]   = int(buf[i]   * (1-t) + c[0] * t)
            buf[i+1] = int(buf[i+1] * (1-t) + c[1] * t)
            buf[i+2] = int(buf[i+2] * (1-t) + c[2] * t)

def hline(x0, x1, y, c, a=255):
    y = int(y); x0 = max(0, int(x0)); x1 = min(W-1, int(x1))
    if x1 < x0 or not (0 <= y < H):
        return
    if a >= 255:
        i = (y * W + x0) * 3
        buf[i:i + (x1-x0+1)*3] = bytes(c) * (x1-x0+1)
    else:
        for x in range(x0, x1+1):
            setp(x, y, c, a)

def ellipse(cx, cy, rx, ry, c, a=255):
    for y in range(int(cy-ry), int(cy+ry)+1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t*t)
        hline(cx-dx, cx+dx, y, c, a)

def ell_o(cx, cy, rx, ry, c, oc=INK, w=6, a=255):
    ellipse(cx, cy, rx+w, ry+w, oc, a)
    ellipse(cx, cy, rx, ry, c, a)

def rrect(x0, y0, x1, y1, r, c, a=255):
    for y in range(int(y0), int(y1)+1):
        dy = max(y0+r-y, 0, y-(y1-r))
        if dy > r:
            continue
        dx = r - math.sqrt(max(0, r*r - dy*dy)) if dy else 0
        hline(x0+dx, x1-dx, y, c, a)

def rrect_o(x0, y0, x1, y1, r, c, oc=INK, w=6):
    rrect(x0-w, y0-w, x1+w, y1+w, r+w, oc)
    rrect(x0, y0, x1, y1, r, c)

def poly(pts, c, a=255):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys))+1):
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]; x2, y2 = pts[(i+1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y-y1) * (x2-x1) / (y2-y1))
        xs.sort()
        for i in range(0, len(xs)-1, 2):
            hline(xs[i], xs[i+1], y, c, a)

def line(x1, y1, x2, y2, w, c, a=255):
    L = max(1.0, math.hypot(x2-x1, y2-y1))
    steps = int(L * 2) + 1
    for i in range(steps+1):
        t = i / steps
        ellipse(x1+(x2-x1)*t, y1+(y2-y1)*t, w/2, w/2, c, a)

def poly_o(pts, c, oc=INK, w=6, a=255):
    poly(pts, c, a)
    for i in range(len(pts)):
        line(pts[i][0], pts[i][1], pts[(i+1) % len(pts)][0],
             pts[(i+1) % len(pts)][1], w, oc, a)

def curve(p0, p1, p2, w, c, a=255):
    steps = 90
    for i in range(steps+1):
        t = i / steps
        x = (1-t)**2*p0[0] + 2*(1-t)*t*p1[0] + t*t*p2[0]
        y = (1-t)**2*p0[1] + 2*(1-t)*t*p1[1] + t*t*p2[1]
        ellipse(x, y, w/2, w/2, c, a)

def drop(x, y, s, c=(96, 196, 248), a=255):
    """Teardrop: round bottom, pointed top."""
    poly([(x, y-s*1.7), (x-s*0.72, y+s*0.25), (x+s*0.72, y+s*0.25)], c, a)
    ellipse(x, y+s*0.28, s*0.72, s*0.72, c, a)
    ellipse(x-s*0.26, y+s*0.05, s*0.2, s*0.34, (255, 255, 255), min(a, 210))

def spark(x, y, s, c=(255, 222, 92)):
    poly([(x, y-s), (x+s*0.22, y-s*0.22), (x+s, y), (x+s*0.22, y+s*0.22),
          (x, y+s), (x-s*0.22, y+s*0.22), (x-s, y), (x-s*0.22, y-s*0.22)], c)

# ================= BACKGROUND: sky / sea / sand =================
for y in range(H):
    if y < 470:        # sky: warm turquoise to pale horizon
        t = y / 470
        c = (int(84+120*t), int(196+34*t), int(238-6*t))
    elif y < 640:      # sea
        t = (y-470) / 170
        c = (int(24+30*t), int(150+44*t), int(196+26*t))
    else:              # sand
        t = (y-640) / 384
        c = (int(252-16*t), int(224-26*t), int(160-30*t))
    hline(0, W-1, y, c)

# sun, top-left, blazing right at our hero (heat is the villain)
for r, a in [(210, 46), (168, 62), (132, 84)]:
    ellipse(138, 138, r, r, (255, 236, 150), a)
for k in range(12):
    ang = k * math.pi / 6 + 0.26
    line(138+104*math.cos(ang), 138+104*math.sin(ang),
         138+150*math.cos(ang), 138+150*math.sin(ang), 15, (255, 196, 64))
ell_o(138, 138, 92, 92, (255, 214, 74), (232, 150, 40), 6)
ellipse(108, 104, 34, 26, (255, 240, 170), 200)
# sun's smug grin (it knows)
for ex in (106, 168):
    curve((ex-17, 128), (ex, 142), (ex+17, 128), 8, (176, 96, 24))
curve((104, 158), (138, 186), (174, 156), 9, (176, 96, 24))
ellipse(88, 156, 15, 10, (255, 170, 90), 170)
ellipse(190, 156, 15, 10, (255, 170, 90), 170)

# clouds
def cloud(cx, cy, s):
    for dx, dy, rx, ry in [(0, 0, 1.0, 0.42), (-0.62, 0.14, 0.6, 0.34),
                           (0.62, 0.14, 0.64, 0.36), (-0.2, -0.26, 0.55, 0.4),
                           (0.3, -0.22, 0.5, 0.36)]:
        ellipse(cx+dx*s, cy+dy*s+6, rx*s, ry*s, (190, 224, 244), 160)
    for dx, dy, rx, ry in [(0, 0, 1.0, 0.42), (-0.62, 0.14, 0.6, 0.34),
                           (0.62, 0.14, 0.64, 0.36), (-0.2, -0.26, 0.55, 0.4),
                           (0.3, -0.22, 0.5, 0.36)]:
        ellipse(cx+dx*s, cy+dy*s, rx*s, ry*s, (255, 255, 255), 238)
cloud(560, 108, 96)
cloud(884, 76, 74)
cloud(392, 196, 58)
# gulls
for gx, gy, s in [(330, 92, 26), (700, 176, 20), (790, 128, 16)]:
    curve((gx-s, gy), (gx-s*0.4, gy-s*0.55), (gx, gy), 6, (52, 84, 120))
    curve((gx, gy), (gx+s*0.4, gy-s*0.55), (gx+s, gy), 6, (52, 84, 120))

# distant sailboat on the sea (left, small)
poly([(96, 540), (96, 468), (140, 540)], (255, 255, 255))
poly([(88, 540), (88, 486), (58, 540)], (255, 120, 130))
poly_o([(46, 546), (152, 546), (132, 572), (64, 572)], (150, 84, 52), INK, 5)
# sea sparkles + foam wave bands
rnd = random.Random(11)
for _ in range(70):
    x = rnd.randint(10, 1010); y = rnd.randint(482, 622)
    line(x, y, x+rnd.randint(14, 40), y, 4, (255, 255, 255), rnd.randint(70, 170))
for wy, amp in [(566, 7), (604, 9)]:
    for x in range(0, W, 8):
        ellipse(x, wy + amp*math.sin(x/58.0), 12, 5, (255, 255, 255), 120)
# shoreline foam scallops
for x in range(-20, W+40, 64):
    ellipse(x, 642, 44, 15, (255, 255, 255), 235)
    ellipse(x+32, 656, 36, 12, (255, 252, 240), 200)
# sand speckle + a few shells / starfish away from the action
for _ in range(260):
    x = rnd.randint(6, 1018); y = rnd.randint(668, 1016)
    ellipse(x, y, rnd.randint(2, 5), 2, (226, 182, 116), 150)
def starfish(cx, cy, s, c=(255, 138, 92)):
    pts = []
    for k in range(10):
        ang = -math.pi/2 + k*math.pi/5
        r = s if k % 2 == 0 else s*0.48
        pts.append((cx+r*math.cos(ang), cy+r*math.sin(ang)))
    poly_o(pts, c, (196, 92, 52), 4)
    ellipse(cx, cy, s*0.2, s*0.2, (255, 190, 140))
starfish(96, 916, 40)
starfish(948, 962, 30, (255, 168, 110))
for sx, sy in [(180, 976), (880, 700), (70, 760)]:
    ell_o(sx, sy, 22, 16, (255, 214, 220), (208, 140, 150), 4)
    curve((sx-16, sy+6), (sx, sy-12), (sx+16, sy+6), 4, (208, 140, 150))

# ================= ICE-CREAM CART + UMBRELLA (right) =================
def cone(cx, cy, s, scoops):
    """Waffle cone with stacked scoops; (cx,cy) = top rim centre, s = half-width."""
    tip = (cx, cy + s*2.5)
    poly_o([(cx-s, cy), (cx+s, cy), tip], (226, 164, 92), INK, 5)
    # waffle crosshatch, clipped roughly by shrinking rows
    for k in range(1, 5):
        t = k / 5
        y = cy + s*2.5*t
        hw = s*(1-t)
        line(cx-hw, y, cx+hw, y, 4, (178, 118, 58), 200)
    for k in (-2, -1, 0, 1, 2):
        line(cx+k*s*0.42, cy+4, cx+k*s*0.1, cy+s*2.1, 4, (178, 118, 58), 170)
    rrect_o(cx-s-4, cy-12, cx+s+4, cy+8, 8, (240, 184, 108), INK, 5)
    y = cy - 8
    for c in scoops:
        r = s * 1.02
        ell_o(cx, y-r*0.62, r, r*0.92, c, INK, 5)
        # melting drips over the rim
        for dx in (-0.62, -0.18, 0.3, 0.68):
            ellipse(cx+dx*r, y-r*0.1, r*0.17, r*0.3, c)
            ellipse(cx+dx*r, y+r*0.16, r*0.13, r*0.13, c)
        ellipse(cx-r*0.38, y-r*1.05, r*0.3, r*0.18, (255, 255, 255), 150)
        y -= r * 1.28
    return y  # top of stack

# cart shadow + body
ellipse(806, 908, 196, 34, (196, 150, 96), 130)
rrect_o(648, 618, 966, 852, 26, (255, 250, 240), INK, 7)
# red/white side stripes on lower body
for i, sx in enumerate(range(656, 952, 42)):
    if i % 2 == 0:
        rrect(sx, 748, min(sx+42, 958), 844, 4, (238, 84, 96))
for _x0,_y0,_x1,_y1 in [(648,748,966,748),(648,852,966,852)]: line(_x0,_y0,_x1,_y1,7,INK)
line(648,640,648,830,7,INK); line(966,640,966,830,7,INK)
# glass display case with colourful tubs
rrect_o(668, 636, 946, 736, 16, (206, 240, 250), INK, 6)
tubs = [(255, 138, 168), (140, 230, 190), (255, 214, 110), (170, 160, 255)]
for i, c in enumerate(tubs):
    tx = 690 + i*66
    rrect_o(tx, 664, tx+56, 726, 8, c, INK, 4)
    ellipse(tx+28, 664, 28, 12, c)
    ellipse(tx+16, 656, 10, 5, (255, 255, 255), 170)
    line(tx+8, 694, tx+48, 694, 4, (255, 255, 255), 130)
line(690, 640, 760, 730, 16, (255, 255, 255), 90)   # glass glare
line(790, 640, 832, 730, 10, (255, 255, 255), 70)
# big cone sign on the front (no text needed)
ell_o(806, 800, 56, 56, (255, 255, 255), INK, 6)
cone(806, 798, 20, [(255, 138, 168)])
# counter top + a spare cone in a holder
rrect_o(636, 596, 978, 626, 12, (150, 96, 60), INK, 6)
cone(706, 560, 26, [(140, 230, 190)])
# push handle (left side, toward snowman) + wheels
line(648, 700, 600, 668, 12, INK); line(648, 760, 600, 668, 12, INK)
ellipse(600, 668, 13, 13, (238, 84, 96))
for wx in (716, 898):
    ell_o(wx, 872, 42, 42, (70, 74, 96), INK, 6)
    ell_o(wx, 872, 17, 17, (220, 226, 238), INK, 4)
    for k in range(4):
        ang = k*math.pi/4
        line(wx-30*math.cos(ang), 872-30*math.sin(ang),
             wx+30*math.cos(ang), 872+30*math.sin(ang), 5, (160, 168, 190))
line(716, 872, 898, 872, 10, (70, 74, 96))
# umbrella: pole through cart, striped canopy shading the CART only
line(806, 620, 806, 238, 13, INK)
line(806, 620, 806, 238, 7, (150, 96, 60))
UCX, UCY, URX, URY = 806, 316, 196, 92
for k in range(8):  # alternating wedges fanning from apex
    a0 = math.pi + k*math.pi/8
    a1 = math.pi + (k+1)*math.pi/8
    pts = [(UCX, UCY)]
    for j in range(7):
        a = a0 + (a1-a0)*j/6
        pts.append((UCX+URX*math.cos(a), UCY+URY*math.sin(a)))
    poly(pts, (238, 84, 96) if k % 2 == 0 else (255, 250, 240))
# scalloped valance + outline arc
_prev = None
for j in range(65):
    a = math.pi + math.pi*j/64
    _p = (UCX+URX*math.cos(a), UCY+URY*math.sin(a))
    if _prev: line(_prev[0], _prev[1], _p[0], _p[1], 6, INK)
    _prev = _p
for k in range(8):  # scalloped valance hanging below the rim
    ellipse(UCX-URX+(k+0.5)*2*URX/8, UCY+8, 24, 13,
            (238, 84, 96) if k % 2 == 0 else (255, 250, 240))
line(UCX-URX, UCY, UCX+URX, UCY, 6, INK)
ellipse(UCX, UCY-URY-16, 11, 11, (255, 214, 74))
line(UCX, UCY-URY-6, UCX, UCY-URY+8, 7, INK)

# ================= THE SNOWMAN (hero, centre-left, in full sun) =================
CX = 392
# melting puddle first (under everything of him)
ellipse(CX+6, 934, 268, 52, (120, 200, 240), 150)
ellipse(CX, 926, 238, 44, (168, 224, 250), 190)
ellipse(CX-30, 918, 170, 30, (214, 242, 255), 200)
for rx, ry in [(196, 34), (140, 24), (84, 15)]:
    for j in range(49):
        a = math.pi * j / 48            # front ripple arcs
        ellipse(CX+rx*math.cos(a), 926+ry*math.sin(a), 3.5, 3.5,
                (255, 255, 255), 200)
# stick arms (behind body): left raised high, right serving toward cart
BROWN = (110, 70, 40)
def stick_arm(pts):
    for i in range(len(pts)-1):
        line(pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1], 17, INK)
    for i in range(len(pts)-1):
        line(pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1], 10, BROWN)
stick_arm([(272, 528), (196, 452), (152, 396)])          # left, up
stick_arm([(512, 548), (584, 522), (640, 500)])          # right, out
# twig fingers at both hands
for hx, hy, angs in [(152, 396, (-2.4, -1.7, -1.0)), (640, 500, (-0.9, -0.2, 0.5))]:
    for a in angs:
        line(hx, hy, hx+34*math.cos(a), hy+34*math.sin(a), 8, BROWN)

def snowball(cx, cy, rx, ry):
    ell_o(cx, cy, rx, ry, SNOW, INK, 7)
    # blue shade crescent bottom-right + soft top-left light
    ellipse(cx+rx*0.34, cy+ry*0.42, rx*0.62, ry*0.52, SNOW_SH, 120)
    ellipse(cx+rx*0.44, cy+ry*0.52, rx*0.46, ry*0.38, SNOW_SH, 110)
    ellipse(cx-rx*0.36, cy-ry*0.42, rx*0.44, ry*0.34, (255, 255, 255), 235)
    # sparkle flecks
    r2 = random.Random(int(cx+cy))
    for _ in range(26):
        a = r2.uniform(0, 6.28); rr = r2.uniform(0.15, 0.85)
        ellipse(cx+rx*rr*math.cos(a), cy+ry*rr*math.sin(a), 3, 3,
                (255, 255, 255), 220)

# base ball: wide and slumping (already half puddle)
snowball(CX, 772, 224, 156)
ellipse(CX-196, 856, 62, 44, SNOW)          # slump blobs spilling sideways
ellipse(CX+202, 862, 58, 40, SNOW)
ellipse(CX-196, 856, 62, 44, SNOW_SH, 90)
ellipse(CX+202, 862, 58, 40, SNOW_SH, 90)
_prev = None
for j in range(61):                          # re-ink the slumped silhouette
    a = math.pi * (0.06 + 0.88*j/60)
    _p = (CX+224*math.cos(a), 772+156*math.sin(a))
    if _prev: line(_prev[0], _prev[1], _p[0], _p[1], 7, INK)
    _prev = _p
# coal buttons + melt streaks on the big base ball
ellipse(CX, 742, 13, 13, (52, 56, 80)); ellipse(CX-4, 738, 4, 4, (255,255,255))
ellipse(CX, 812, 13, 13, (52, 56, 80)); ellipse(CX-4, 808, 4, 4, (255,255,255))
for _sx, _sy, _ln in [(CX-140, 760, 90), (CX+150, 748, 110), (CX-84, 830, 60)]:
    curve((_sx, _sy), (_sx+8, _sy+_ln//2), (_sx-4, _sy+_ln), 12, (168, 224, 250), 110)
# middle ball
snowball(CX, 562, 170, 154)
# head, slightly drooping to his left (viewer right)
snowball(CX, 340, 140, 132)
ellipse(CX+122, 410, 38, 54, SNOW)           # droopy melting cheek
ellipse(CX+122, 428, 34, 38, SNOW_SH, 80)
curve((CX+96, 352), (CX+158, 402), (CX+128, 462), 7, INK)

# vendor apron (red/white stripes to match the cart) on the middle ball
poly([(CX-88, 478), (CX+88, 478), (CX+118, 682), (CX-118, 682)], (255, 250, 240))
for i in range(6):
    x0 = CX-118 + i*40
    poly([(x0+18, 478), (x0+38, 478), (x0+44, 682), (x0+24, 682)], (238, 84, 96))
poly_o([(CX-88, 478), (CX+88, 478), (CX+118, 682), (CX-118, 682)],
       (255, 250, 240), INK, 6)
for i in range(6):                            # stripes again over the fill
    x0 = CX-118 + i*40
    poly([(x0+18, 484), (x0+38, 484), (x0+44, 676), (x0+24, 676)], (238, 84, 96))
curve((CX-70, 478), (CX, 438), (CX+70, 478), 10, (238, 84, 96))  # neck strap
rrect_o(CX-44, 606, CX+44, 668, 10, (255, 250, 240), INK, 5)     # pocket
line(CX-44, 626, CX+44, 626, 5, (238, 84, 96))
# first-day badge: gold rosette with a bold "1"
for k in range(10):
    a = k*math.pi/5
    ellipse(CX-96+30*math.cos(a), 520+30*math.sin(a), 13, 13, (255, 196, 64))
ell_o(CX-96, 520, 30, 30, (255, 222, 110), (196, 140, 32), 4)
line(CX-104, 502, CX-94, 494, 9, (196, 96, 24))
line(CX-94, 494, CX-94, 544, 10, (196, 96, 24))
line(CX-106, 544, CX-82, 544, 9, (196, 96, 24))
poly([(CX-108, 548), (CX-88, 548), (CX-98, 592)], (96, 196, 248))
poly([(CX-84, 548), (CX-64, 548), (CX-74, 592)], (255, 138, 168))
# coal buttons peeking above the apron + bow tie
ellipse(CX, 462, 11, 11, (52, 56, 80))
poly_o([(CX, 448), (CX-44, 428), (CX-44, 468)], (238, 84, 96), INK, 4)
poly_o([(CX, 448), (CX+44, 428), (CX+44, 468)], (238, 84, 96), INK, 4)
ell_o(CX, 448, 13, 13, (200, 52, 72), INK, 4)

# ---- face: brave gritted grin, eyes glancing up at the sun ----
for ex in (CX-52, CX+52):
    ell_o(ex, 322, 27, 33, (255, 255, 255), INK, 5)
    ellipse(ex-5, 314, 15, 18, (52, 56, 80))          # pupils up-left, at sun
    ellipse(ex-12, 304, 5, 6, (255, 255, 255))
    curve((ex-26, 288), (ex, 264), (ex+26, 288), 8, INK)   # worried brows
# carrot nose, long and proud, pointing right
poly_o([(CX-12, 326), (CX+126, 380), (CX-4, 390)], (250, 128, 40), INK, 5)
for t in (0.3, 0.55, 0.78):
    x = CX-2 + 120*t; y = 342 + 32*t
    line(x, y-8, x+4, y+10, 5, (208, 92, 24))
ellipse(CX+10, 350, 16, 8, (255, 178, 110), 200)
# gritted brave grin: wide white teeth, clenched
curve((CX-72, 404), (CX-4, 446), (CX+60, 402), 30, INK)
curve((CX-72, 404), (CX-4, 446), (CX+60, 402), 21, (255, 255, 255))
for tx in range(-58, 62, 20):                  # tooth divisions
    line(CX+tx, 414+abs(tx)*0.28, CX+tx, 434-abs(tx)*0.1, 4, (170, 186, 210))
curve((CX-72, 404), (CX-4, 424), (CX+60, 402), 5, (170, 186, 210))
# rosy overheated cheeks
ellipse(CX-96, 384, 30, 19, (255, 150, 150), 165)
ellipse(CX+92, 392, 28, 18, (255, 150, 150), 165)

# vendor cap: striped dome sliding sideways off the melting head
CAPX, CAPY = CX-26, 246
ellipse(CAPX, CAPY, 98, 66, INK)
ellipse(CAPX, CAPY, 92, 60, (255, 250, 240))
for sx in range(-72, 80, 36):                    # red stripes, clipped to dome
    for yy in range(CAPY-58, CAPY+2):
        t = (yy-CAPY)/60
        hw = 92*math.sqrt(max(0, 1-t*t))
        if abs(sx) < hw-8:
            hline(CAPX+sx, CAPX+sx+17, yy, (238, 84, 96))
ellipse(CAPX-34, CAPY-34, 34, 18, (255, 255, 255), 160)
ell_o(CAPX, CAPY+8, 102, 17, (238, 84, 96), INK, 5)   # brim
ellipse(CAPX, CAPY-62, 13, 13, (255, 214, 74))        # cap button
ellipse(CAPX, CAPY-62, 13, 13, (255, 214, 74))

# melting drips: chin, head side, torso side, base
for dx, dy, s in [(CX+44, 486, 17), (CX-128, 420, 15), (CX+150, 600, 18),
                  (CX-168, 640, 14), (CX+196, 806, 16), (CX-206, 790, 13)]:
    drop(dx, dy, s, (168, 224, 250))
    line(dx, dy-s*1.6, dx, dy-s*2.6, 7, (168, 224, 250), 200)
# sweat drops flying off (he is NOT fine)
for dx, dy, s in [(CX-172, 300, 20), (CX-196, 392, 15), (CX+178, 286, 18),
                  (CX+196, 392, 13), (CX-140, 216, 14), (CX+150, 196, 12)]:
    drop(dx, dy, s)

# cones in both stick hands (the job must go on)
cone(152, 368, 36, [(255, 138, 168), (140, 230, 190), (150, 96, 64)])
ell_o(152, 368-8-3*46-34, 15, 15, (228, 40, 72), INK, 4)   # cherry on top
curve((152, 190), (172, 164), (192, 166), 6, (110, 70, 40))
cone(640, 474, 31, [(255, 214, 110), (255, 138, 168)])
ell_o(640, 474-8-2*40-30, 13, 13, (228, 40, 72), INK, 4)

# beach props: bucket + spade left, beach ball right of puddle
poly_o([(58, 842), (142, 842), (130, 930), (70, 930)], (96, 196, 248), INK, 6)
rrect_o(50, 826, 150, 850, 8, (64, 164, 224), INK, 5)
curve((62, 832), (100, 782), (138, 832), 7, INK)
line(126, 850, 168, 772, 11, (255, 196, 64))
poly_o([(168, 772), (196, 796), (158, 812), (140, 788)], (255, 138, 168), INK, 5)
ell_o(664, 952, 46, 46, (255, 255, 255), INK, 6)
for k, c in enumerate([(238, 84, 96), (255, 214, 74), (96, 196, 248)]):
    for j in range(25):
        a = -math.pi/2 + (k*2*math.pi/3) + (2*math.pi/3)*j/24
        ellipse(664+30*math.cos(a), 952+30*math.sin(a), 17, 17, c)
ell_o(664, 952, 46, 46, (255, 255, 255), INK, 6, a=0)
ellipse(664, 952, 12, 12, (255, 255, 255))
spark(238, 150, 20); spark(596, 128, 15); spark(88, 620, 14)

# ================= WRITE PNG =================
out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out, exist_ok=True)
raw = b"".join(b"\x00" + bytes(buf[y*W*3:(y+1)*W*3]) for y in range(H))
def chunk(t, d):
    return (struct.pack(">I", len(d)) + t + d +
            struct.pack(">I", zlib.crc32(t+d) & 0xffffffff))
png = (b"\x89PNG\r\n\x1a\n" +
       chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
       chunk(b"IDAT", zlib.compress(raw, 9)) +
       chunk(b"IEND", b""))
path = os.path.join(out, "entry.png")
open(path, "wb").write(png)
print("wrote", path, len(png))
