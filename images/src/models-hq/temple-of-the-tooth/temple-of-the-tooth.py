# The Temple of the Tooth (Sri Dalada Maligawa) at Kandy in the high-quality look (hq.py), laid out in
# metres (drawn nearer together): the white temple behind its moat under steep two-tiered Kandyan roofs of
# red tiles, the golden canopy over the relic shrine rising from the middle of the main hall; the
# octagonal Pattirippuwa standing out over the moat, white under its steep octagonal roof and gold
# pinnacle; the entrance gate and its bridge; the moat's white wall with its row of waves (Diya Agali)
# and, across the road, the cloud wall (Walakulu Bamma) along Kandy Lake, the little island out on the
# water; the Audience Hall's open pavilion of wooden pillars to the right and the palace to the left; the
# forest of Udawattakele on the hill behind, palms, three-wheelers on the road, pilgrims in white.
# Run: blender -b --factory-startup -P temple-of-the-tooth.py -- temple-of-the-tooth-1024.png 1024 temple-of-the-tooth.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='grass')
rng = random.Random(1271)
M['ktGrass'] = material('ktGrass', '#6f9e45', 0.85, vary='#5f8f3b', vary_scale=12, bump=0.3, bump_scale=120)
M['ktForest'] = material('ktForest', '#557f37', 0.85, vary='#4a7330', vary_scale=12, bump=0.3, bump_scale=120)
M['ktRoad'] = masonry('ktRoad', '#b9ae9c', '#948a7a', scale=150.0, vary='#ada290')
M['ktSand'] = material('ktSand', '#ebe3d1', 0.9, vary='#e0d7c3', vary_scale=18, bump=0.15, bump_scale=200)
M['ktStone'] = masonry('ktStone', '#8d877c', '#6e695f', scale=120.0, vary='#807a6f')
M['ktWhite'] = material('ktWhite', '#f4f1e8', 0.8, vary='#ebe7dc', vary_scale=20, bump=0.08, bump_scale=200)
M['ktRoof'] = banded(material('ktRoof', '#b4532f', 0.75, vary='#9f4628', vary_scale=9, bump=0.2, bump_scale=220), 'Z', 34.0, 0.6)
M['ktWood'] = material('ktWood', '#6b4027', 0.7, vary='#5c3620', vary_scale=20, bump=0.2, bump_scale=150)
M['ktBlack'] = material('ktBlack', '#262422', 0.5)
M['ktPalm'] = material('ktPalm', '#5d8f36', 0.8, vary='#4d7f2d', vary_scale=14, bump=0.3, bump_scale=90)
M['ktTree'] = material('ktTree', '#3f6e2e', 0.85, vary='#335f27', vary_scale=14, bump=0.4, bump_scale=90)
M['ktTreeLight'] = material('ktTreeLight', '#5a8a3a', 0.85, vary='#4c7c32', vary_scale=14, bump=0.4, bump_scale=90)
TUKS = [material(f'ktTuk{k}', c, 0.45, coat=0.4) for k, c in enumerate(('#8c1f2a', '#2f6b3d', '#c9a227'))]

S = 0.034               # metres to the tile's units
CX0, CY0 = -3.0, 3.0
RC = (PLINTH_R - 0.006) / S
L = 2.6                 # the temple's ground
WL = 0.3                # the lake's water
WM = 1.6                # the moat's water
YL = -21.5              # the lake's shore, under the cloud wall
YM0, YM1, XM = -14.5, -6.3, 30.0   # the moat
IX, IY = 16.0, -31.0    # the island


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def H0(x, y):
    z = L + 6.0 * smoothstep(12.0, 40.0, y)                          # the forest's hill behind
    if y < YL:                                                          # the lake, its bank under the cloud wall
        z = L + (WL - L) * smoothstep(YL, YL - 0.7, y)
        z = max(z, WL + (L - 1.4 - WL) * smoothstep(3.6, 2.6, math.hypot(x - IX, y - IY)))
    if YM0 < y < YM1 and abs(x) < XM:
        k = smoothstep(YM0, YM0 + 0.4, y) * smoothstep(YM1, YM1 - 0.4, y) * smoothstep(XM, XM - 0.4, abs(x))
        z = L + (WM - L) * k
    return z


def H(x, y):
    return H0(x, y) * (1.0 - smoothstep(1.30, 1.49, rad(x, y) * S))


def ground(z, nz, x, y):
    x, y, zm = x / S + CX0, y / S + CY0, z / S
    if y < YL - 0.4 and zm < WL + 0.05:
        return 1
    if YM0 + 0.2 < y < YM1 - 0.2 and abs(x) < XM - 0.2 and zm < WM + 0.05:
        return 1
    if nz < 0.75 and y < YM1 + 0.5:
        return 2
    if y < YL:
        return 0 if zm > WL + 0.45 else 4
    if y < YM0:
        return 3
    if y < 12.0 and abs(x) < XM:
        return 4
    return 5 if y > 15.0 else 0


land = terrain('ground', lambda xs, ys: H(xs / S + CX0, ys / S + CY0) * S,
               [M['ktGrass'], M['water'], M['ktStone'], M['ktRoad'], M['ktSand'], M['ktForest']], ground, rings=160, segs=520)
BEFORE = set(bpy.data.objects)
WHITE, ROOF, STONE, WOOD, GOLD, BLACK = (bmesh.new() for _ in range(6))
TUKBM = [bmesh.new() for _ in TUKS]
DARK = []


class Frame:
    """Local axes: u along, v across, z up."""
    def __init__(self, cx, cy, ang):
        self.cx, self.cy, self.ang = cx, cy, ang
        self.c, self.s = math.cos(ang), math.sin(ang)

    def xy(self, u, v):
        return (self.cx + u * self.c - v * self.s, self.cy + u * self.s + v * self.c)

    def __call__(self, u, v, z):
        return P(*self.xy(u, v), z)


F0 = Frame(0.0, 0.0, 0.0)


def fbox(bm, F, u0, v0, u1, v1, z0, z1):
    pts = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    add_prism(bm, [bm.verts.new(F(u, v, z0)) for u, v in pts], [bm.verts.new(F(u, v, z1)) for u, v in pts])


def box3(bm, x0, y0, x1, y1, z0, z1):
    fbox(bm, F0, x0, y0, x1, y1, z0, z1)


def fextv(bm, F, v0, v1, pts):
    add_prism(bm, [bm.verts.new(F(u, v0, z)) for u, z in pts], [bm.verts.new(F(u, v1, z)) for u, z in pts])


def fextu(bm, F, u0, u1, pts):
    add_prism(bm, [bm.verts.new(F(u0, v, z)) for v, z in pts], [bm.verts.new(F(u1, v, z)) for v, z in pts])


def rect_verts(bm, x0, y0, x1, y1, z):
    return [bm.verts.new(P(x, y, z)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]


def hipcap(bm, x0, y0, x1, y1, z0, z1):
    """A hipped roof from the rectangle at z0 to its ridge at z1."""
    w, d = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    r, e = max(0.03, abs(w - d) / 2), 0.03
    top = ((cx - r, cy - e), (cx + r, cy - e), (cx + r, cy + e), (cx - r, cy + e)) if w >= d else \
          ((cx - e, cy - r), (cx + e, cy - r), (cx + e, cy + r), (cx - e, cy + r))
    add_prism(bm, rect_verts(bm, x0, y0, x1, y1, z0), [bm.verts.new(P(x, y, z1)) for x, y in top])


def kroof(bm, x0, y0, x1, y1, z0, rise, over=1.1):
    """A Kandyan roof over walls whose top is at z0: a lower tier hanging out over the walls, a step,
    and a steeper hipped tier to the ridge."""
    h = min(x1 - x0, y1 - y0) / 2
    k = 0.42 * h
    z1 = z0 + 0.38 * rise
    add_prism(bm, rect_verts(bm, x0 - over, y0 - over, x1 + over, y1 + over, z0 - 0.45), rect_verts(bm, x0 + k, y0 + k, x1 - k, y1 - k, z1))
    j = k - 0.55
    hipcap(bm, x0 + j, y0 + j, x1 - j, y1 - j, z1 - 0.25, z0 + rise)


def dark(x, y, z, w, h, nx, ny, shape='rect'):
    q = P(x, y, z)
    DARK.append((q.x, q.y, q.z, w * S, h * S, (nx, ny), shape))


def framed_x(x, y, z, w, h, ny):
    """A window with a wooden frame on a wall running along x, facing ny."""
    y0, y1 = (y - 0.14, y + 0.02) if ny < 0 else (y - 0.02, y + 0.14)
    for a, b, c, d in ((x - w / 2 - 0.18, x - w / 2, z - 0.15, z + h + 0.15), (x + w / 2, x + w / 2 + 0.18, z - 0.15, z + h + 0.15),
                       (x - w / 2 - 0.25, x + w / 2 + 0.25, z - 0.25, z), (x - w / 2 - 0.25, x + w / 2 + 0.25, z + h, z + h + 0.25)):
        box3(WOOD, a, y0, b, y1, c, d)
    dark(x, y, z, w, h, 0.0, ny)


def block(x0, y0, x1, y1, z0, z1, rows, step=2.6, w=1.1, frame_front=True):
    """A white building: windows in rows (z, h) on each wall, framed in wood on the front (y0)."""
    box3(WHITE, x0, y0, x1, y1, z0, z1)
    for zc, hh in rows:
        n = int((x1 - x0 - 1.0) / step)
        for i in range(n):
            x = x0 + (x1 - x0) / 2 + (i - (n - 1) / 2) * step
            if frame_front:
                framed_x(x, y0, zc, w, hh, -1.0)
            else:
                dark(x, y0, zc, w, hh, 0.0, -1.0)
            dark(x, y1, zc, w, hh, 0.0, 1.0)
        n = int((y1 - y0 - 1.0) / step)
        for i in range(n):
            y = y0 + (y1 - y0) / 2 + (i - (n - 1) / 2) * step
            dark(x0, y, zc, w, hh, -1.0, 0.0)
            dark(x1, y, zc, w, hh, 1.0, 0.0)


def veranda(x0, x1, y, z, depth=2.4, step=2.4, avoid=()):
    """A lean-to roof on white pillars along a front at y (facing -y)."""
    fextu(ROOF, F0, x0, x1, [(y - depth - 0.4, L + z - 0.9), (y + 0.05, L + z), (y + 0.05, L + z + 0.3), (y - depth - 0.4, L + z - 0.6)])
    n = int((x1 - x0) / step)
    for i in range(n + 1):
        x = x0 + 0.3 + (x1 - x0 - 0.6) * i / n
        if any(a < x < b for a, b in avoid):
            continue
        box3(WHITE, x - 0.2, y - depth - 0.2, x + 0.2, y - depth + 0.2, L, L + z - 0.7)


# ------------------------------------------------------------------ the lake's cloud wall and the road
yw0, yw1 = YL - 0.05, YL + 0.4
half = math.sqrt((RC - 1.0) ** 2 - ((yw0 + yw1) / 2 - CY0) ** 2)
xa, xb = CX0 - half, CX0 + half
box3(WHITE, xa, yw0, xb, yw1, L - 0.6, L + 0.95)
box3(WHITE, xa, yw0 - 0.08, xb, yw1 + 0.08, L + 0.92, L + 1.08)
x = xa + 0.5
while x < xb - 0.5:
    dark(x, yw0, L + 0.28, 0.3, 0.46, 0.0, -1.0, 'pointed')
    dark(x, yw1, L + 0.28, 0.3, 0.46, 0.0, 1.0, 'pointed')
    x += 0.62
for x in (-24.0, -12.0, 4.0, 16.0, 26.0):                               # lamp posts along the lake
    box3(BLACK, x - 0.08, YL + 0.9, x + 0.08, YL + 1.06, L, L + 3.6)
    lathe(f'lamp{x:.0f}', M['ktBlack'], [(0.0, 0.0), (0.22 * S, 0.05 * S), (0.3 * S, 0.5 * S), (0.36 * S, 0.62 * S), (0.0, 0.95 * S)], P(x, YL + 0.98, L + 3.6), segs=6)

# ------------------------------------------------------------------ the moat: the wave wall, the inner wall, the bridge
def wave_wall(F, u0, u1):
    """The moat's white wall (Diya Agali): its top a row of waves."""
    fbox(WHITE, F, u0, -0.25, u1, 0.25, L - 0.4, L + 0.55)
    u = u0 + 0.32
    while u < u1 - 0.26:
        pts = [(u + 0.28 * math.cos(math.pi * t / 8), L + 0.52 + 0.28 * math.sin(math.pi * t / 8)) for t in range(9)]
        fextv(WHITE, F, -0.25, 0.25, pts)
        u += 0.62


wave_wall(Frame(0.0, YM0 - 0.25, 0.0), -XM - 0.5, -12.4)
wave_wall(Frame(0.0, YM0 - 0.25, 0.0), -7.6, XM + 0.5)
for s in (-1, 1):
    wave_wall(Frame(s * (XM + 0.25), 0.0, math.pi / 2), YM0, YM1)
for xa_, xb_ in ((-XM - 0.5, -13.0), (-7.0, 2.0), (10.0, XM + 0.5)):    # the temple's front wall, from the water
    box3(WHITE, xa_, YM1, xb_, YM1 + 0.6, WM - 0.3, L + 3.4)
    fextu(ROOF, F0, xa_ - 0.1, xb_ + 0.1, [(YM1 - 0.25, L + 3.32), (YM1 + 0.85, L + 3.32), (YM1 + 0.3, L + 3.9)])
for s in (-1, 1):
    box3(WHITE, s * (XM + 0.5) - 0.3, YM1, s * (XM + 0.5) + 0.3, -1.5, L - 0.3, L + 3.4)
    fextv(ROOF, Frame(s * (XM + 0.5), 0.0, 0.0), YM1, -1.5, [(-0.55, L + 3.32), (0.55, L + 3.32), (0.0, L + 3.9)])
BX0, BX1 = -12.2, -7.8                                                    # the bridge to the gate
pts = [(YM0 - 0.6, L + 0.15), (-8.5, L + 0.15), (-8.5, WM - 0.3), (-9.3, WM - 0.3)]
for t in range(1, 12):
    a = math.pi * t / 12
    pts.append((-11.7 - 2.4 * math.cos(a), WM - 0.3 + 1.0 * math.sin(a)))
pts += [(YM0 + 0.4, WM - 0.3), (YM0 - 0.6, WM - 0.3)]
fextu(STONE, F0, BX0, BX1, pts)
for x0 in (BX0, BX1 - 0.3):
    box3(WHITE, x0, YM0 - 0.6, x0 + 0.3, -8.5, L + 0.1, L + 1.0)

# ------------------------------------------------------------------ the gate and the Pattirippuwa
box3(WHITE, -13.0, -8.5, -7.0, -4.0, WM - 0.3, L + 5.2)
dark(-10.0, -8.5, L + 0.15, 2.6, 3.6, 0.0, -1.0, 'round')
box3(WHITE, -13.3, -8.75, -6.7, -3.75, L + 4.6, L + 5.0)
kroof(ROOF, -13.0, -8.5, -7.0, -4.0, L + 5.2, 3.6, over=0.9)
PX, PY = 6.0, -6.8
b = P(PX, PY, 0.0)


def octo(name, mat, prof):
    lathe(name, M[mat], [(r * S, z * S) for r, z in prof], b, segs=8)


octo('pattiPlinth', 'ktStone', [(5.0, WM - 0.3), (5.0, L + 0.5), (0.0, L + 0.5)])
octo('pattiWalls', 'ktWhite', [(4.5, L + 0.4), (4.5, L + 5.2), (4.85, L + 5.2), (4.85, L + 5.7), (4.3, L + 5.7), (4.3, L + 9.4), (0.0, L + 9.4)])
octo('pattiRoof', 'ktRoof', [(6.0, L + 9.0), (6.0, L + 9.2), (4.5, L + 10.3), (2.9, L + 11.9), (1.4, L + 13.6), (0.0, L + 14.6)])
lathe('pattiPinnacle', M['gold'], [(0.0, 0.0), (0.45 * S, 0.15 * S), (0.55 * S, 0.5 * S), (0.3 * S, 0.9 * S), (0.18 * S, 1.3 * S), (0.0, 2.0 * S)], P(PX, PY, L + 14.4), segs=10, smooth=True)
for k in range(8):
    ca = 2 * math.pi * (k + 0.5) / 8
    nx, ny = math.cos(ca), math.sin(ca)
    a1, a2 = 4.3 * math.cos(math.pi / 8), 4.5 * math.cos(math.pi / 8)
    tx, ty = -ny, nx
    for off in (-0.8, 0.8):                                                # the upper storey's arched openings
        dark(PX + nx * a1 + tx * off, PY + ny * a1 + ty * off, L + 6.3, 1.0, 2.3, nx, ny, 'round')
    dark(PX + nx * a2, PY + ny * a2, L + 2.2, 0.9, 1.3, nx, ny)

# ------------------------------------------------------------------ the main hall, its veranda and the golden canopy
block(-22.0, -1.0, 4.0, 9.0, L, L + 8.4, [(L + 1.0, 2.2), (L + 4.9, 2.0)])
box3(WHITE, -22.15, -1.15, 4.15, 9.15, L + 4.1, L + 4.4)
kroof(ROOF, -22.0, -1.0, 4.0, 9.0, L + 8.4, 4.6, over=1.2)
veranda(-21.6, 3.6, -1.0, 4.4, avoid=())
box3(WHITE, -12.5, 0.5, -5.5, 7.5, L + 9.0, L + 15.6)
for x, y, nx, ny in ((-9.0, 0.5, 0.0, -1.0), (-9.0, 7.5, 0.0, 1.0), (-12.5, 4.0, -1.0, 0.0), (-5.5, 4.0, 1.0, 0.0)):
    for off in (-1.3, 0.0, 1.3):
        dark(x + off * abs(ny) * 1.15, y + off * abs(nx) * 1.15, L + 12.6, 0.8, 1.8, nx, ny, 'round')
box3(WOOD, -12.65, 0.35, -5.35, 7.65, L + 15.0, L + 15.4)
add_prism(GOLD, rect_verts(GOLD, -13.7, -0.7, -4.3, 8.7, L + 15.2), rect_verts(GOLD, -10.9, 2.1, -7.1, 5.9, L + 17.0))
hipcap(GOLD, -11.5, 1.5, -6.5, 6.5, L + 16.7, L + 20.4)
lathe('canopyFinial', M['gold'], [(0.0, 0.0), (0.5 * S, 0.2 * S), (0.6 * S, 0.6 * S), (0.3 * S, 1.0 * S), (0.18 * S, 1.5 * S), (0.0, 2.2 * S)], P(-9.0, 4.0, L + 20.2), segs=10, smooth=True)

# ------------------------------------------------------------------ the palace to the left, the Audience Hall to the right
block(-38.0, 0.0, -27.0, 9.0, L, L + 5.2, [(L + 1.2, 2.2)], step=2.5)
kroof(ROOF, -38.0, 0.0, -27.0, 9.0, L + 5.2, 4.0, over=1.1)
veranda(-37.6, -27.4, 0.0, 3.6)
HX0, HY0, HX1, HY1 = 13.0, 1.0, 27.0, 9.0
box3(STONE, HX0, HY0, HX1, HY1, L - 0.3, L + 0.9)
box3(STONE, 17.5, HY0 - 1.2, 22.5, HY0, L - 0.3, L + 0.3)                 # its steps
box3(STONE, 17.5, HY0 - 0.6, 22.5, HY0, L + 0.3, L + 0.6)
for i in range(8):
    for j in range(3):
        x, y = HX0 + 0.6 + i * (HX1 - HX0 - 1.2) / 7, HY0 + 0.6 + j * (HY1 - HY0 - 1.2) / 2
        box3(WOOD, x - 0.19, y - 0.19, x + 0.19, y + 0.19, L + 0.9, L + 4.5)
        box3(WOOD, x - 0.3, y - 0.3, x + 0.3, y + 0.3, L + 4.3, L + 4.6)
        box3(WOOD, x - 0.27, y - 0.27, x + 0.27, y + 0.27, L + 2.6, L + 2.9)
box3(WOOD, HX0 + 0.3, HY0 + 0.3, HX1 - 0.3, HY1 - 0.3, L + 4.6, L + 5.1)
kroof(ROOF, HX0, HY0, HX1, HY1, L + 5.1, 4.2, over=1.3)

# ------------------------------------------------------------------ three-wheelers on the road
def tuk(x, y, ang, k):
    F = Frame(x, y, ang)
    bm = TUKBM[k]
    fbox(bm, F, -1.15, -0.65, 1.1, 0.65, L + 0.4, L + 1.1)
    fextv(bm, F, -0.45, 0.45, [(1.0, L + 0.4), (1.6, L + 0.45), (1.55, L + 1.25), (1.0, L + 1.25)])
    fbox(BLACK, F, -1.25, -0.72, 1.45, 0.72, L + 1.85, L + 2.02)
    for u, v in ((-1.1, -0.6), (-1.1, 0.6), (1.35, -0.4), (1.35, 0.4)):
        fbox(BLACK, F, u - 0.05, v - 0.05, u + 0.05, v + 0.05, L + 1.05, L + 1.88)
    for u, v in ((-0.7, -0.72), (-0.7, 0.72), (1.35, 0.0)):
        fbox(BLACK, F, u - 0.28, v - 0.1, u + 0.28, v + 0.1, L + 0.05, L + 0.6)
    q = F(1.5, 0.0, L + 1.25)
    a = F.ang
    DARK.append((q.x, q.y, q.z, 0.9 * S, 0.6 * S, (math.cos(a), math.sin(a)), 'rect'))


tuk(-20.0, -19.2, 0.0, 0)
tuk(8.0, -16.6, math.pi, 1)
tuk(20.0, -19.0, 0.05, 2)

# ------------------------------------------------------------------ palms, the island, the forest behind
PALMS = [(IX + 0.8, IY + 0.4, 6.0), (IX - 1.3, IY - 0.9, 4.8), (33.0, -8.0, 9.0), (34.0, 2.0, 10.0), (31.0, 12.0, 9.5),
         (-26.0, 12.0, 10.0), (-33.0, 13.0, 9.0), (-18.0, 14.0, 10.5), (7.0, 12.0, 9.5), (10.5, 14.5, 10.0), (28.0, 15.0, 9.0)]
FRONDBM = bmesh.new()
for x, y, h in PALMS:
    lean = (rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7))
    z0 = H0(x, y) - 0.2
    q0, q1 = P(x, y, z0), P(x + lean[0], y + lean[1], z0 + h)
    bar(f'palm{x:.1f}{y:.1f}', M['trunk'], q0, q1, 0.42 * S)
    for j in range(11):
        a = 2 * math.pi * j / 11 + rng.uniform(-0.2, 0.2)
        up = rng.uniform(-0.2, 0.5)
        ln = rng.uniform(3.0, 3.8)
        d = Vector((math.cos(a), math.sin(a), 0.0))
        side = Vector((-math.sin(a), math.cos(a), 0.0))
        mid = q1 + d * ln * 0.5 * S + Vector((0, 0, (0.7 + up) * S))
        tip = q1 + d * ln * S + Vector((0, 0, (-0.9 + up * 2.0) * S))
        vs = [FRONDBM.verts.new(v) for v in (q1, mid - side * 0.5 * S, tip, mid + side * 0.5 * S)]
        FRONDBM.faces.new(vs)
    bmesh.ops.create_cone(FRONDBM, cap_ends=True, segments=8, radius1=0.55 * S, radius2=0.2 * S, depth=0.9 * S, matrix=Matrix.Translation(q1))
finish('fronds', FRONDBM, M['ktPalm'], smooth_sides=False)
blob_cloud('islandBush', M['ktTreeLight'], [(P(IX + 0.5, IY - 1.0, WL + 1.0).to_tuple(), 1.3 * S, 0.7), (P(IX - 1.0, IY + 0.8, WL + 0.8).to_tuple(), 1.0 * S, 0.7)], subdivisions=2)
CROWNS, LIGHT = [], []
TRUNKS = bmesh.new()
SPOTS = []
for _ in range(900):
    x, y = rng.uniform(-44.0, 38.0), rng.uniform(13.5, 47.0)
    if rad(x, y) > RC - 5.2 or any(math.hypot(x - a, y - b_) < 4.3 for a, b_ in SPOTS):
        continue
    if any(math.hypot(x - a, y - b_) < 3.5 for a, b_, _ in PALMS):
        continue
    SPOTS.append((x, y))
for x, y in SPOTS:
    z0 = H0(x, y)
    h = rng.uniform(4.0, 6.5)
    q0, q1 = P(x, y, z0 - 0.2), P(x, y, z0 + h * 0.6)
    bmesh.ops.create_cone(TRUNKS, cap_ends=True, segments=7, radius1=0.35 * S, radius2=0.25 * S, depth=q1.z - q0.z, matrix=Matrix.Translation((q0.x, q0.y, (q0.z + q1.z) / 2)))
    group = LIGHT if rng.random() < 0.35 else CROWNS
    for j in range(4):
        group.append((P(x + rng.uniform(-1.8, 1.8), y + rng.uniform(-1.8, 1.8), z0 + h + rng.uniform(-0.8, 1.0)).to_tuple(), rng.uniform(2.0, 2.9) * S, 0.75))
blob_cloud('forest', M['ktTree'], CROWNS, subdivisions=2)
blob_cloud('forestLight', M['ktTreeLight'], LIGHT, subdivisions=2)
finish('trunks', TRUNKS, M['trunk'], smooth_sides=False)

# ------------------------------------------------------------------ pilgrims in white
SC = 1.75 * S / 0.075 * 1.5
SHIRTS = ('white', 'white', 'white', 'white', 'red', 'blue', 'yellow', 'green')
SPOTS = [(rng.uniform(-30.0, 30.0), rng.uniform(-20.6, -15.3)) for _ in range(22)] + \
        [(rng.uniform(-26.0, 10.0), rng.uniform(-5.4, -3.6)) for _ in range(9)] + \
        [(rng.uniform(-11.6, -8.4), rng.uniform(-14.4, -9.0)) for _ in range(3)] + \
        [(rng.uniform(-26.0, -23.0), rng.uniform(-1.0, 9.0)) for _ in range(3)] + \
        [(rng.uniform(5.0, 12.0), rng.uniform(-1.0, 9.0)) for _ in range(3)]
for k, (x, y) in enumerate(SPOTS):
    if rad(x, y) > RC - 6.0 or any(abs(x - tx) < 2.2 and abs(y - ty) < 1.4 for tx, ty in ((-20.0, -19.2), (8.0, -16.6), (20.0, -19.0))):
        continue
    z = L + 0.15 if BX0 < x < BX1 and y < -8.5 else L
    q = P(x, y, z)
    person(f'pilgrim{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(SHIRTS), scale=SC, z=q.z)

for k, bm in enumerate(TUKBM):
    finish(f'tuk{k}', bm, TUKS[k], smooth_sides=False)
for bm, name, mat in ((WHITE, 'white', 'ktWhite'), (ROOF, 'roofs', 'ktRoof'), (STONE, 'stone', 'ktStone'), (WOOD, 'wood', 'ktWood'),
                      (GOLD, 'goldRoof', 'gold'), (BLACK, 'black', 'ktBlack')):
    finish(name, bm, M[mat], smooth_sides=False)
windows('openings', M['shadow'], DARK, depth=0.3 * S)

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('temple-of-the-tooth')
