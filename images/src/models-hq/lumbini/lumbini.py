# Lumbini in the high-quality look (hq.py, parts.py), laid out in metres: the Buddha's birthplace in Nepal.
# The white Maya Devi Temple over the ruins: its moulded plinth, corner pilasters, string course, dentils,
# cornice and parapet, every window a real recess with its frame, sill, hood, glass set back and glazing
# bars; the porch with its deep doorway, panelled doors and stepped frame, steps up between cheek walls;
# the stage on its roof and the little tower with niches, crowned by a gilded dome, harmika and umbrellas.
# The paved precinct filling the tile, the sacred pool (Puskarini) before the temple, its brick steps going
# down on every side to the water; the Ashoka pillar on its brick platform in its iron railing; the Bodhi
# tree on its round platform, strings of prayer flags running out from it to their poles; the brick bases
# of old stupas and monastery cells built course by course, broken off at the top; and pilgrims.
# Run: blender -b --factory-startup -P lumbini.py -- lumbini-1024.png 1024 lumbini.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import window_outline

setup(top='grass')
rng = random.Random(249)
OX, OY = 0.0, -2.0
PL = Plan(0.068, origin=(OX, OY))
S = PL.S
M['lbWhite'] = cavity(material('lbWhite', '#f3f0e8', 0.6, vary='#e8e4da', vary_scale=12, bump=0.05, bump_scale=120), 0.03, 0.55)
M['lbWhiteShade'] = cavity(material('lbWhiteShade', '#e2ddd1', 0.65, vary='#d6d1c4', vary_scale=12, bump=0.05, bump_scale=120), 0.03, 0.5)
M['lbGold'] = material('lbGold', '#e0b24a', 0.25, vary='#cf9f3a', vary_scale=20, metallic=1.0)
M['lbPaving'] = masonry('lbPaving', '#bdb3a1', '#9c9282', scale=60, rough=0.85, vary='#b0a693')
M['lbBrick'] = cavity(masonry('lbBrick', '#a95a40', '#8c7b6c', scale=200, rough=0.88, vary='#904a33'), 0.03, 0.4)
M['lbPillar'] = cavity(material('lbPillar', '#c8b08e', 0.55, vary='#b89f7d', vary_scale=10, bump=0.08, bump_scale=160), 0.03, 0.5)
M['lbKerb'] = cavity(material('lbKerb', '#a39a8a', 0.85, vary='#968d7d', vary_scale=20, bump=0.1, bump_scale=120), 0.03, 0.5)
M['lbIron'] = material('lbIron', '#3b4540', 0.5, metallic=0.6)
M['lbPole'] = material('lbPole', '#7a5a3c', 0.7)
M['lbGlass'] = material('lbGlass', '#4d6370', 0.15, vary='#5a7280', vary_scale=6)
M['lbWood'] = material('lbWood', '#6e4a2c', 0.6, vary='#5f3f25', vary_scale=40)
M['lbDoor'] = material('lbDoor', '#8a5630', 0.55, vary='#7a4a28', vary_scale=30, bump=0.1, bump_scale=200)
M['lbLeaf'] = material('lbLeaf', '#3f7d34', 0.8, vary='#356d2b', vary_scale=14, bump=0.4, bump_scale=90)
M['lbBark'] = material('lbBark', '#8a7d6c', 0.85, vary='#75695a', vary_scale=30, bump=0.4, bump_scale=120)
M['lbPond'] = material('lbPond', '#4f7d6a', 0.08, vary='#5d8c78', vary_scale=3, bump=0.04, bump_scale=40, coat=0.8)
FLAGS = {'flagBlue': '#2f5fb8', 'flagWhite': '#f2f0ea', 'flagRed': '#c8322d', 'flagGreen': '#2f9a4f', 'flagYellow': '#e8c22c'}
for k, c in FLAGS.items():
    M[k] = material(k, c, 0.6)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

ZP = 0.6                                                                                           # the precinct's paving


def clip(poly, a, b, c):
    """The part of a convex polygon where a x + b y <= c."""
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        fp, fq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if fp <= 0:
            out.append(p)
        if (fp < 0 < fq) or (fq < 0 < fp):
            t = fp / (fp - fq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def rect(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


# ------------------------------------------------------------------ the precinct, filling the tile, with the pool sunk in it
RX0, RY0, RX1, RY1, RC = -19.6, -21.0, 19.6, 18.4, 20.4


def rect_r(a):
    c, s_ = math.cos(a), math.sin(a)
    ts = []
    if c > 1e-9:
        ts.append((RX1 - OX) / c)
    if c < -1e-9:
        ts.append((RX0 - OX) / c)
    if s_ > 1e-9:
        ts.append((RY1 - OY) / s_)
    if s_ < -1e-9:
        ts.append((RY0 - OY) / s_)
    return min(ts)


TERR = []
for k in range(180):
    a = 2 * math.pi * k / 180
    rr = min(rect_r(a), RC)
    TERR.append((OX + rr * math.cos(a), OY + rr * math.sin(a)))
HX0, HY0, HX1, HY1 = -7.5, -18.0, 7.5, -9.5                                                        # the pool's top edge
MID = clip(clip(TERR, 0.0, -1.0, -HY0), 0.0, 1.0, HY1)
for poly in (clip(TERR, 0.0, 1.0, HY0), clip(TERR, 0.0, -1.0, -HY1), clip(MID, 1.0, 0.0, HX0), clip(MID, -1.0, 0.0, -HX1)):
    K.solid('paving', poly, -0.2, ZP)
K.band('kerb', TERR, -0.2, ZP + 0.06, 0.4)                                                       # the stone kerb round it
for j in range(3):                                                                                 # steps down to the lawn at the front
    y1 = RY0 - 0.4 - j * 0.45
    K.box('paving', -3.2, y1 - 0.45, 3.2, y1 + 0.02, -0.2, ZP - (j + 1) * 0.15)
POOL = [(HX0, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1)]
K.band('kerb', POOL, ZP - 0.06, ZP + 0.05, 0.35)                                                   # the pool's stone coping
for k in range(4):                                                                                 # its steps, ring inside ring, course by course
    inner = offset_outline(POOL, -(k + 1) * 0.55)
    K.band('brick', inner, -0.2, ZP - (k + 1) * 0.13, 0.55)
K.box('pond', HX0 + 2.2, HY0 + 2.2, HX1 - 2.2, HY1 - 2.2, -0.2, ZP - 4 * 0.13 - 0.04)


# ------------------------------------------------------------------ walls with real openings
def shell(role, x0, y0, x1, y1, z0, z1, D, holes):
    """A block's walls with real openings: a core set D metres in and the walls' outer D metres built round
    the holes, so every opening is a recess D deep. holes: side ('S', 'N', 'W', 'E') -> [(c, w, za, zb)], c
    along the side (x on S and N, y on W and E)."""
    K.box(role, x0 + D, y0 + D, x1 - D, y1 - D, z0, z1)
    for side in 'SNWE':
        a0, a1 = (x0, x1) if side in 'SN' else (y0 + D, y1 - D)
        hs = sorted(holes.get(side, []))
        cuts = [a0] + [v for (c, w, za, zb) in hs for v in (c - w / 2, c + w / 2)] + [a1]
        pieces = []
        for i in range(len(cuts) - 1):
            s0, s1 = cuts[i], cuts[i + 1]
            if i % 2 == 0:
                pieces.append((s0, s1, z0, z1))
            else:
                c, w, za, zb = hs[i // 2]
                pieces += [(s0, s1, z0, za), (s0, s1, zb, z1)]
        for (s0, s1, za, zb) in pieces:
            if s1 - s0 < 1e-6 or zb - za < 1e-6:
                continue
            if side == 'S':
                K.box(role, s0, y0, s1, y0 + D, za, zb)
            elif side == 'N':
                K.box(role, s0, y1 - D, s1, y1, za, zb)
            elif side == 'W':
                K.box(role, x0, s0, x0 + D, s1, za, zb)
            else:
                K.box(role, x1 - D, s0, x1, s1, za, zb)


def face_point(x0, y0, x1, y1, side, c):
    """The point on a block's outer face at c along the side, and the face's outward normal."""
    return {'S': (c, y0, 0.0, -1.0), 'N': (c, y1, 0.0, 1.0), 'W': (x0, c, -1.0, 0.0), 'E': (x1, c, 1.0, 0.0)}[side]


def window_dressing(x, y, nx, ny, w, za, zb, D, frame='whiteShade', hood=True):
    """A window in its recess: the glass set back on the recess's back wall, a mullion and transoms
    across it, the moulded frame round it on the wall's face, a sill and a little cornice over it."""
    K.relief('glass', x, y, nx, ny, -D - 0.06, -D + 0.03, rect(-w / 2 - 0.05, za - 0.05, w / 2 + 0.05, zb + 0.05))
    K.relief('wood', x, y, nx, ny, -D - 0.02, -D + 0.1, rect(-0.04, za - 0.05, 0.04, zb + 0.05))
    for t in (0.25, 0.5, 0.75):
        zt = za + (zb - za) * t
        K.relief('wood', x, y, nx, ny, -D - 0.02, -D + 0.1, rect(-w / 2 - 0.03, zt - 0.035, w / 2 + 0.03, zt + 0.035))
    h = zb - za
    K.relief(frame, x, y, nx, ny, -0.05, 0.12, [(u, za + v) for u, v in Kit.arch_band(w + 0.44, h + 0.22, w - 0.06, h - 0.03, 'rect')])
    K.relief(frame, x, y, nx, ny, -0.05, 0.26, rect(-w / 2 - 0.3, za - 0.2, w / 2 + 0.3, za + 0.02))
    if hood:
        K.relief(frame, x, y, nx, ny, -0.05, 0.22, rect(-w / 2 - 0.36, zb + 0.19, w / 2 + 0.36, zb + 0.32))
        K.relief(frame, x, y, nx, ny, -0.05, 0.32, rect(-w / 2 - 0.42, zb + 0.32, w / 2 + 0.42, zb + 0.45))


def block(role, x0, y0, x1, y1, z0, z1, D, holes, frame='whiteShade', hood=True):
    shell(role, x0, y0, x1, y1, z0, z1, D, holes)
    for side, hs in holes.items():
        for (c, w, za, zb) in hs:
            x, y, nx, ny = face_point(x0, y0, x1, y1, side, c)
            window_dressing(x, y, nx, ny, w, za, zb, D, frame, hood)


def corner_pilasters(x0, y0, x1, y1, z0, z1, w=0.9, out=0.15, role='white'):
    for (cx, cy, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)):
        K.box(role, cx - sx * out, cy - sy * out, cx + sx * w, cy + sy * w, z0, z1)


def dentils(outline, z0, z1, out, step=0.55, w=0.22, skip=1.2, role='whiteShade'):
    n = len(outline)
    for k in range(n):
        (ax, ay), (bx, by) = outline[k], outline[(k + 1) % n]
        L = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / L, (by - ay) / L
        nx, ny = uy, -ux
        m = int((L - 2 * skip) / step)
        for i in range(m + 1):
            t = skip + (L - 2 * skip) * i / m
            K.relief(role, ax + ux * t, ay + uy * t, nx, ny, -0.05, out, rect(-w / 2, z0, w / 2, z1))


# ------------------------------------------------------------------ the Maya Devi Temple
TX0, TY0, TX1, TY1 = -10.0, -2.0, 10.0, 14.0
T = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
Z0, ZW = ZP - 0.05, 8.4
WA, WB, WW, WD = 3.0, 6.2, 0.75, 0.5
HOLES = {'S': [(c, WW, WA, WB) for c in (-7.6, -5.3, 5.3, 7.6)],
         'N': [(c, WW, WA, WB) for c in (-7.5, -5.0, -2.5, 0.0, 2.5, 5.0, 7.5)],
         'W': [(c, WW, WA, WB) for c in (0.6, 3.3, 6.0, 8.7, 11.4)],
         'E': [(c, WW, WA, WB) for c in (0.6, 3.3, 6.0, 8.7, 11.4)]}
block('white', TX0, TY0, TX1, TY1, Z0, ZW, WD, HOLES)
K.band('whiteShade', T, Z0, ZP + 0.25, 0.8)                                                        # the plinth's foot
K.band('whiteShade', T, Z0, ZP + 0.85, 0.6)                                                        # the plinth
K.band('whiteShade', T, ZP + 0.75, ZP + 0.97, 0.72)                                                # its capping moulding
corner_pilasters(TX0, TY0, TX1, TY1, ZP + 0.93, 7.55)
K.string_course('whiteShade', T, ZP + 1.9, out=0.24, h=0.22)
dentils(T, 7.12, 7.42, 0.24)
K.cornice('whiteShade', T, ZW, out=0.7, h=0.9)
K.band('white', offset_outline(T, -0.45), ZW - 0.02, 9.3, 0.45)                                   # the parapet round the roof
K.band('whiteShade', offset_outline(T, -0.55), 9.26, 9.45, 0.65)                                   # its coping
K.box('whiteShade', TX0 + 0.3, TY0 + 0.3, TX1 - 0.3, TY1 - 0.3, 8.0, 8.5)

# the porch, its deep doorway with panelled doors, and the steps up to it between cheek walls
PX0, PY0, PX1, PY1, PZ = -3.6, -5.2, 3.6, -1.9, 6.3
DW, DA, DB, DD = 2.4, ZP + 0.95, ZP + 4.4, 1.0
shell('white', PX0, PY0, PX1, PY1, Z0, PZ, DD, {'S': [(0.0, DW, DA, DB)], 'W': [(-3.55, 0.6, 3.0, 4.6)], 'E': [(-3.55, 0.6, 3.0, 4.6)]})
for sd in 'WE':                                                                                    # the porch's side windows
    x, y, nx, ny = face_point(PX0, PY0, PX1, PY1, sd, -3.55)
    window_dressing(x, y, nx, ny, 0.6, 3.0, 4.6, DD, hood=False)
P = [(PX0, PY0), (PX1, PY0), (PX1, PY1), (PX0, PY1)]
K.band('whiteShade', P, Z0, ZP + 0.835, 0.45)                                                     # a hair under the temple's, never in its plane
K.band('whiteShade', P, ZP + 0.74, ZP + 0.955, 0.57)
corner_pilasters(PX0, PY0, PX1, PY1, ZP + 0.93, PZ - 0.55, w=0.7)
K.cornice('whiteShade', P, PZ, out=0.5, h=0.6)
K.band('white', offset_outline(P, -0.35), PZ - 0.02, PZ + 0.6, 0.35)
K.band('whiteShade', offset_outline(P, -0.43), PZ + 0.56, PZ + 0.72, 0.51)
K.box('whiteShade', PX0 + 0.3, PY0 + 0.3, PX1 - 0.3, PY1 - 0.3, PZ - 0.3, PZ + 0.1)
DH = DB - DA
K.relief('whiteShade', 0.0, PY0, 0.0, -1.0, -0.05, 0.16, [(u, DA + v) for u, v in Kit.arch_band(DW + 0.6, DH + 0.3, DW - 0.06, DH - 0.03, 'rect')])
K.relief('white', 0.0, PY0, 0.0, -1.0, -0.05, 0.08, [(u, DA + v) for u, v in Kit.arch_band(DW + 1.2, DH + 0.6, DW + 0.5, DH + 0.25, 'rect')])
K.relief('whiteShade', 0.0, PY0, 0.0, -1.0, -0.05, 0.3, rect(-DW / 2 - 0.75, DB + 0.6, DW / 2 + 0.75, DB + 0.8))
K.relief('door', 0.0, PY0, 0.0, -1.0, -DD - 0.05, -DD + 0.05, rect(-DW / 2 - 0.05, DA - 0.05, DW / 2 + 0.05, DB + 0.05))
for (u0, u1) in ((-DW / 2 + 0.15, -0.15), (0.15, DW / 2 - 0.15)):                                 # each leaf's raised panels
    for (za, zb) in ((DA + 0.3, DA + 1.4), (DA + 1.65, DA + 3.1)):
        K.relief('wood', 0.0, PY0, 0.0, -1.0, -DD - 0.02, -DD + 0.1, rect(u0, za, u1, zb))
K.relief('wood', 0.0, PY0, 0.0, -1.0, -DD - 0.02, -DD + 0.12, rect(-0.04, DA - 0.05, 0.04, DB + 0.05))
for s in (-1, 1):
    K.blob('gilt', s * 0.22, PY0 + DD - 0.14, DA + 1.55, 0.09)
for j in range(4):                                                                                 # the steps up to the plinth's capping
    yf = PY0 - 0.55 - (j + 1) * 0.4
    K.box('whiteShade', -1.92, yf, 1.92, yf + 0.42, Z0, ZP + 0.95 - (j + 1) * 0.19)
YC = PY0 - 2.25
for (xa, xb) in ((-2.4, -1.9), (1.9, 2.4)):                                                       # the cheek walls beside them
    K.prism_x('white', xa, xb, [(YC, Z0), (PY0 + 0.05, Z0), (PY0 + 0.05, ZP + 1.95), (YC, ZP + 0.7)])
    K.prism_x('whiteShade', xa - 0.06, xb + 0.06, [(YC - 0.07, ZP + 0.62), (PY0 + 0.05, ZP + 1.87), (PY0 + 0.05, ZP + 2.05), (YC - 0.07, ZP + 0.8)])

# the stage on the roof and the little tower, with the gilded crown
UX0, UY0, UX1, UY1, UZ = -5.5, 1.5, 5.5, 10.5, 11.4
U = [(UX0, UY0), (UX1, UY0), (UX1, UY1), (UX0, UY1)]
block('white', UX0, UY0, UX1, UY1, 8.45, UZ, 0.35,
      {'S': [(c, 0.55, 9.2, 10.4) for c in (-3.3, -1.1, 1.1, 3.3)], 'N': [(c, 0.55, 9.2, 10.4) for c in (-3.3, -1.1, 1.1, 3.3)],
       'W': [(c, 0.55, 9.2, 10.4) for c in (3.3, 6.0, 8.7)], 'E': [(c, 0.55, 9.2, 10.4) for c in (3.3, 6.0, 8.7)]}, hood=False)
K.band('whiteShade', U, 8.45, 8.85, 0.3)
corner_pilasters(UX0, UY0, UX1, UY1, 8.8, UZ - 0.45, w=0.6, out=0.12)
K.cornice('whiteShade', U, UZ, out=0.5, h=0.6)
K.band('white', offset_outline(U, -0.3), UZ - 0.02, UZ + 0.5, 0.3)
K.band('whiteShade', offset_outline(U, -0.38), UZ + 0.46, UZ + 0.6, 0.44)
K.box('whiteShade', UX0 + 0.2, UY0 + 0.2, UX1 - 0.2, UY1 - 0.2, UZ - 0.3, UZ + 0.1)
VX, VY, VR, VZ = 0.0, 6.0, 2.4, 14.0
V = [(VX - VR, VY - VR), (VX + VR, VY - VR), (VX + VR, VY + VR), (VX - VR, VY + VR)]
shell('white', VX - VR, VY - VR, VX + VR, VY + VR, UZ - 0.2, VZ, 0.45,
      {sd: [((VX if sd in 'SN' else VY), 1.0, 12.0, 13.3)] for sd in 'SNWE'})
for sd in 'SNWE':                                                                                  # the niches' frames and sills
    x, y, nx, ny = face_point(VX - VR, VY - VR, VX + VR, VY + VR, sd, VX if sd in 'SN' else VY)
    K.relief('whiteShade', x, y, nx, ny, -0.05, 0.12, [(u, 12.0 + v) for u, v in Kit.arch_band(1.4, 1.5, 0.94, 1.27, 'round')])
    K.relief('whiteShade', x, y, nx, ny, -0.05, 0.22, rect(-0.85, 11.8, 0.85, 12.02))
    K.relief('gilt', x, y, nx, ny, -0.5, -0.38, [(u, 12.0 + v) for u, v in window_outline(0.5, 0.9, 'round')])
K.band('whiteShade', V, UZ + 0.55, UZ + 0.8, 0.15)
K.cornice('whiteShade', V, VZ, out=0.4, h=0.5)
K.box('gilt', VX - 1.2, VY - 1.2, VX + 1.2, VY + 1.2, VZ - 0.02, VZ + 0.35)
K.box('gilt', VX - 0.95, VY - 0.95, VX + 0.95, VY + 0.95, VZ + 0.33, VZ + 0.62)
lathe('crownDome', M['lbGold'], [(0.9 * S, 0.0), (0.92 * S, 0.12 * S), (0.86 * S, 0.45 * S), (0.7 * S, 0.78 * S), (0.45 * S, 0.98 * S), (0.0, 1.06 * S)],
      PL.p(VX, VY, VZ + 0.6), segs=32, smooth=True)
K.box('gilt', VX - 0.42, VY - 0.42, VX + 0.42, VY + 0.42, VZ + 1.55, VZ + 1.95)                    # the harmika
K.box('gilt', VX - 0.52, VY - 0.52, VX + 0.52, VY + 0.52, VZ + 1.92, VZ + 2.04)
for i in range(5):                                                                                 # the umbrellas, one over another
    r0, zc = 0.5 - 0.06 * i, VZ + 2.1 + 0.26 * i
    cylinder(f'chhatra{i}', M['lbGold'], r0 * S, 0.09 * S, PL.p(VX, VY, zc), segs=24)
    cylinder(f'chhatraStem{i}', M['lbGold'], 0.13 * S, 0.2 * S, PL.p(VX, VY, zc + 0.08), segs=12)
lathe('crownTip', M['lbGold'], [(0.2 * S, 0.0), (0.26 * S, 0.12 * S), (0.2 * S, 0.3 * S), (0.08 * S, 0.42 * S), (0.1 * S, 0.5 * S), (0.0, 0.72 * S)],
      PL.p(VX, VY, VZ + 3.38), segs=16, smooth=True)

# ------------------------------------------------------------------ the Ashoka pillar on its platform, in its railing
AX, AY = -13.6, 8.0
K.box('brick', AX - 2.0, AY - 2.0, AX + 2.0, AY + 2.0, ZP - 0.05, ZP + 0.25)
K.box('brick', AX - 1.9, AY - 1.9, AX + 1.9, AY + 1.9, ZP + 0.25, ZP + 0.5)
K.box('brick', AX - 1.8, AY - 1.8, AX + 1.8, AY + 1.8, ZP + 0.5, ZP + 0.72)
lathe('ashokaPillar', M['lbPillar'], [(0.5 * S, 0.0), (0.47 * S, 2.6 * S), (0.5 * S, 2.62 * S), (0.5 * S, 2.72 * S), (0.46 * S, 2.74 * S), (0.43 * S, 5.4 * S),
                                      (0.45 * S, 5.42 * S), (0.45 * S, 5.5 * S), (0.42 * S, 5.52 * S), (0.4 * S, 6.25 * S), (0.3 * S, 6.32 * S), (0.0, 6.36 * S)],
      PL.p(AX, AY, ZP + 0.7), segs=24, smooth=True)
for i in range(7):                                                                                 # the railing's posts with their spear tips
    for j in range(7):
        if 0 < i < 6 and 0 < j < 6:
            continue
        x, y = AX - 1.5 + 0.5 * i, AY - 1.5 + 0.5 * j
        K.box('iron', x - 0.04, y - 0.04, x + 0.04, y + 0.04, ZP + 0.7, ZP + 2.05)
        K.blob('iron', x, y, ZP + 2.1, 0.07, 1.6)
RAIL = [(AX - 1.5, AY - 1.5), (AX + 1.5, AY - 1.5), (AX + 1.5, AY + 1.5), (AX - 1.5, AY + 1.5)]
for z in (ZP + 1.0, ZP + 1.85):
    K.band('iron', offset_outline(RAIL, -0.04), z, z + 0.06, 0.08)

# ------------------------------------------------------------------ the brick ruins, course by course, broken off at the top
CH = 0.24


def square_ruin(x, y, w, courses, tier=3, seed=1):
    """A stupa's or a shrine's square base: brick courses, every other one set back so each casts a line
    of shadow, stepping in every `tier` courses, its top course broken."""
    lr = random.Random(seed)
    z = ZP - 0.03
    for i in range(courses):
        wi = w - 0.5 * (i // tier) - (0.12 if i % 2 else 0.0)
        za, zb = z + i * CH, z + (i + 1) * CH
        if i < courses - 1:
            K.box('brick', x - wi / 2, y - wi / 2, x + wi / 2, y + wi / 2, za, zb)
            continue
        for (qx, qy) in ((0, 0), (1, 0), (0, 1), (1, 1)):
            if lr.random() < 0.72:
                K.box('brick', x - wi / 2 + qx * wi / 2, y - wi / 2 + qy * wi / 2, x + qx * wi / 2, y + qy * wi / 2, za, za + CH * lr.choice((0.5, 1.0, 1.5)))


def round_ruin(x, y, r, courses, name, seed=1, z=ZP - 0.03):
    """A round stupa's drum: brick rings, every other one set back, the top one broken."""
    lr = random.Random(seed)
    for i in range(courses):
        ri = r - 0.25 * (i // 3) - (0.07 if i % 2 else 0.0)
        cylinder(f'{name}{i}', M['lbBrick'], ri * S, CH * S, PL.p(x, y, z + i * CH), segs=32)
    zt = z + courses * CH
    i = courses - 1
    ri = r - 0.25 * (i // 3) - (0.07 if i % 2 else 0.0) - 0.3                                       # a ring of broken blocks inside the top course's edge
    seg = min(0.8, 0.7 * 2 * math.pi * ri / 7)                                                     # each shorter than its share, so none meet
    for k in range(7):
        if lr.random() < 0.6:
            a = 2 * math.pi * k / 7
            K.turned_box('brick', x + ri * math.cos(a), y + ri * math.sin(a), seg, 0.4, zt - 0.02, zt + CH * lr.choice((1.0, 2.0)), a + math.pi / 2)


def cells(x0, y0, x1, y1, nx, ny, t=0.5, courses=3, seed=1):
    """A monastery's cells laid out in brick walls, broken off at different courses: the long walls run
    whole, the cross walls stop against them (never through them, so no two tops share a plane)."""
    lr = random.Random(seed)
    ys = [y0 + (y1 - y0) * j / ny for j in range(ny + 1)]
    xs = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]
    for y in ys:
        n = courses - lr.choice((0, 0, 1))
        for i in range(n):
            h = t / 2 - (0.04 if i % 2 else 0.0)
            K.box('brick', x0 - h, y - h, x1 + h, y + h, ZP - 0.03 + i * CH, ZP - 0.03 + (i + 1) * CH)
    for x in xs:
        for (ya, yb) in zip(ys, ys[1:]):
            n = courses - lr.choice((0, 0, 1))
            for i in range(n):
                h = t / 2 - (0.04 if i % 2 else 0.0)
                K.box('brick', x - h, ya + h, x + h, yb - h, ZP - 0.03 + i * CH, ZP - 0.03 + (i + 1) * CH)


square_ruin(-14.0, -0.6, 3.4, 6, seed=3)
round_ruin(-14.0, -0.6, 1.05, 3, 'ruinDrumA', seed=5, z=ZP - 0.03 + 5 * CH)
square_ruin(-12.0, -6.0, 1.6, 4, seed=7)
square_ruin(-12.2, -12.6, 2.6, 5, seed=11)
square_ruin(-14.8, -15.4, 1.8, 4, seed=13)
round_ruin(-10.6, -16.8, 1.2, 4, 'ruinDrumB', seed=17)
square_ruin(-9.6, -9.6, 1.3, 3, seed=19)
cells(-16.2, 3.0, -12.4, 5.2, 2, 1, seed=23)
round_ruin(-17.2, -9.4, 1.0, 3, 'ruinDrumD', seed=47)
square_ruin(-17.4, 5.4, 1.5, 3, seed=53)
square_ruin(-15.6, -6.8, 1.2, 3, seed=59)
square_ruin(14.0, 1.6, 3.2, 6, seed=29)
round_ruin(14.0, 7.6, 1.5, 5, 'ruinDrumC', seed=31)
square_ruin(13.2, 12.2, 1.8, 4, seed=37)
square_ruin(14.6, -4.4, 1.4, 3, seed=41)
cells(-7.0, 15.0, 7.0, 16.6, 4, 1, t=0.45, courses=2, seed=43)

# ------------------------------------------------------------------ the Bodhi tree and its prayer flags
BX, BY = 11.5, -12.5
for i in range(3):                                                                                 # its round platform, in brick courses
    rr = 3.0 - 0.12 * i - (0.06 if i % 2 else 0.0)
    cylinder(f'treeRing{i}', M['lbBrick'], rr * S, CH * S, PL.p(BX, BY, ZP - 0.03 + i * CH), segs=48)
cylinder('treeSoil', M['lbBark'], 2.55 * S, 0.06 * S, PL.p(BX, BY, ZP - 0.03 + 3 * CH - 0.02), segs=48)
tube('bodhiTrunk', M['lbBark'], [PL.p(BX, BY, ZP + 0.6), PL.p(BX + 0.1, BY + 0.05, ZP + 2.6), PL.p(BX + 0.2, BY, ZP + 3.4)], 0.7 * S)
for b in range(6):                                                                                 # the great limbs
    a = b * 1.05 + 0.3
    tube(f'bodhiLimb{b}', M['lbBark'], [PL.p(BX + 0.1, BY, ZP + 2.6), PL.p(BX + 1.2 * math.cos(a), BY + 1.2 * math.sin(a), ZP + 4.4),
                                        PL.p(BX + 2.8 * math.cos(a), BY + 2.8 * math.sin(a), ZP + 6.0)], 0.32 * S)
LEAVES = []
for lobe in range(7):                                                                              # the crown in lobes of soft blobs
    if lobe < 6:
        a = lobe * 1.05 + 0.3
        cx, cy, cz = BX + 3.0 * math.cos(a), BY + 3.0 * math.sin(a), ZP + 6.9 + rng.uniform(-0.3, 0.5)
    else:
        cx, cy, cz = BX, BY, ZP + 8.4
    for j in range(7):
        LEAVES.append((PL.p(cx + rng.uniform(-1.0, 1.0), cy + rng.uniform(-1.0, 1.0), cz + rng.uniform(-0.5, 0.6)).to_tuple(), rng.uniform(1.4, 1.9) * S, 0.8))
blob_cloud('bodhiLeaves', M['lbLeaf'], LEAVES, subdivisions=3)
COLOURS = list(FLAGS)
POLES = {'p1': (5.4, -20.0), 'p2': (16.4, -8.0), 'p3': (14.8, -15.4), 'p4': (16.2, -0.5), 'p5': (-1.0, -20.2), 'p6': (9.6, -20.0), 'p7': (17.6, -12.0), 'p8': (-8.2, -20.0)}
PH = 4.0
for k, (x, y) in POLES.items():
    cylinder(f'flagPole{k}', M['lbPole'], 0.07 * S, PH * S, PL.p(x, y, ZP), segs=8)
    K.blob('gilt', x, y, ZP + PH + 0.05, 0.12)
HUB = (BX + 0.2, BY, ZP + 6.0)
STRINGS = [(HUB, (*POLES[p], ZP + PH - 0.1)) for p in ('p1', 'p2', 'p3', 'p4', 'p6', 'p7')]
STRINGS += [((*POLES['p1'], ZP + PH - 0.1), (*POLES['p5'], ZP + PH - 0.1)), ((*POLES['p2'], ZP + PH - 0.3), (*POLES['p4'], ZP + PH - 0.3)),
            ((*POLES['p3'], ZP + PH - 0.3), (*POLES['p6'], ZP + PH - 0.3)), ((*POLES['p7'], ZP + PH - 0.3), (*POLES['p2'], ZP + PH - 0.5)),
            ((*POLES['p5'], ZP + PH - 0.1), (*POLES['p8'], ZP + PH - 0.1)), ((*POLES['p6'], ZP + PH - 0.1), (*POLES['p1'], ZP + PH - 0.2)),
            (HUB, (TX1 - 0.2, TY0 + 0.2, 9.3)), (HUB, (TX1 + 0.2, 4.0, 9.3))]
for k, (a, b) in enumerate(STRINGS):
    p0, p1 = Vector(a), Vector(b)
    L = (p1 - p0).length
    sag = 0.06 * L

    def at(t):
        q = p0.lerp(p1, t)
        q.z -= sag * 4 * t * (1 - t)
        return q
    tube(f'flagString{k}', M['lbIron'], [PL.p(*at(i / 16)) for i in range(17)], 0.03 * S)
    ang = math.atan2(p1.y - p0.y, p1.x - p0.x)
    n = int(L / 0.56)
    for i in range(1, n):
        q = at(i / n)
        if (q - Vector(HUB)).length < 4.2:                                                         # none inside the crown
            continue
        K.turned_box(COLOURS[i % 5], q.x, q.y, 0.5, 0.03, q.z - 0.6, q.z - 0.03, ang)

# ------------------------------------------------------------------ pilgrims
SPOTS = [(-3.4, -8.4), (4.6, -8.0), (-5.6, -19.3), (2.6, -19.2), (9.0, -17.2), (13.8, -9.4), (-11.2, 5.2), (-16.4, -4.2), (12.2, 4.8),
         (-9.4, -15.0)]
K.people([(s[0], s[1], ZP if len(s) == 2 else s[2]) for s in SPOTS], PL.people_scale(1.5), seed=249)

K.build({'paving': M['lbPaving'], 'brick': M['lbBrick'], 'white': M['lbWhite'], 'whiteShade': M['lbWhiteShade'], 'iron': M['lbIron'], 'pond': M['lbPond'], 'kerb': M['lbKerb'],
         'glass': M['lbGlass'], 'wood': M['lbWood'], 'door': M['lbDoor'], 'gilt': M['lbGold'], **{k: M[k] for k in FLAGS}})

TURN = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('lumbini')
