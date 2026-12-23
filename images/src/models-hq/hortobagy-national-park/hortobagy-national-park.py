# Hortobágy National Park, Hungary, in the high-quality look (hq.py, parts.py, scenery.py). The puszta,
# Central Europe's great grassland: the Nine-Arch Bridge, pale stone, its nine arches stepping up to the
# widest in the middle, cutwaters on its piers, over the reedy Hortobágy river; the old Csárda, the inn
# by its western end, whitewashed under a tall hipped roof with its arcaded porch; sweep wells (shadoofs)
# with their long beams; a herd of Hungarian grey cattle with lyre horns, a flock of racka sheep penned
# by the thatched sheepfold, a herd of horses with the csikós; haystacks, acacia groves, dusty tracks.
# Run: blender -b --factory-startup -P hortobagy-national-park.py -- hortobagy-national-park-1024.png 1024 hortobagy-national-park.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
rng = random.Random(4711)


class HPlan(Plan):
    """A Plan in metres from the tile's centre; set() puts a building's own frame (centre, turn, floor) in place."""

    def __init__(self, scale):
        super().__init__(scale)
        self.set()

    def set(self, cx=0.0, cy=0.0, a=0.0, z=0.0):
        self.cx, self.cy, self.c, self.s, self.zoff = cx, cy, math.cos(a), math.sin(a), z

    def xy(self, x, y):
        return ((self.cx + x * self.c - y * self.s) * self.S, (self.cy + x * self.s + y * self.c) * self.S)

    def p(self, x, y, z=0.0):
        X, Y = self.xy(x, y)
        return Vector((X, Y, G + (z + self.zoff) * self.S))

    def opening(self, lst, x, y, z, w, h, nx, ny, shape='rect'):
        q = self.p(x, y, z)
        lst.append((q.x, q.y, q.z, w * self.S, h * self.S, (nx * self.c - ny * self.s, nx * self.s + ny * self.c), shape))


PL = HPlan(0.0145)
S = PL.S
K = Kit(PL)


def nz(x, y, f=1.0, s=0.43):
    return mnoise.noise(Vector((x * f, y * f, s)))


def seg_dist(x, y, pts):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


BA = -math.pi / 4                      # the bridge runs back-left to front-right, its long side to the camera
BC, BSN = math.cos(BA), math.sin(BA)


def to_tile(x, y):
    """Bridge-frame metres to tile metres."""
    return x * BC - y * BSN, x * BSN + y * BC


# ------------------------------------------------------------------ the bridge's measures (metres, its own frame)
SPANS = [8.0, 8.5, 9.0, 10.0, 11.0, 10.0, 9.0, 8.5, 8.0]
PIER, BW, SPRING = 3.6, 8.0, 2.6
A = (sum(SPANS) + PIER * (len(SPANS) - 1)) / 2           # the arches' half-length
E = A + 4.0                                               # the abutments' ends
RAMP = 22.0
END = E + RAMP
DECK_MID, HUMP = 10.5, 1.6


def zdeck(x):
    ax = abs(x)
    if ax <= E:
        return DECK_MID - HUMP * (ax / A) ** 2
    ze = DECK_MID - HUMP * (E / A) ** 2
    return ze + (0.3 - ze) * min(1.0, (ax - E) / RAMP)


# ------------------------------------------------------------------ the ground: tracks, yards and what stands on it
FOOT = []                                                 # (cx, cy, cos, sin, half w, half d), tile units, kept clear
CX, CY = to_tile(-50.0, -36.0)                            # the Csárda
HX, HY, HA = 0.98 / S, -0.05 / S, BA + 0.15               # the sheepfold
W_END, E_END = to_tile(-END, 0.0), to_tile(END, 0.0)
TRACKS = [[(W_END[0] * S, W_END[1] * S), (-1.25, 1.25)], [(E_END[0] * S, E_END[1] * S), (1.25, -1.25)],
          [(-0.9, 0.9), (-0.55, 1.06), (-0.12, 1.12)],
          [(0.98, -0.98), (1.1, -0.55), (1.02, -0.26)]]
FOOT.append((0.0, 0.0, BC, BSN, END * S, (BW / 2 + 2.6) * S))


def in_foot(x, y, m):
    for cx, cy, c, s_, hw, hd in FOOT:
        if abs(x - cx) < hw + hd + m and abs(y - cy) < hw + hd + m:
            u, v = (x - cx) * c + (y - cy) * s_, -(x - cx) * s_ + (y - cy) * c
            if abs(u) < hw + m and abs(v) < hd + m:
                return True
    return False


class Puszta:
    """Dusty tracks across the grass, the trodden yards in front of the Csárda and the sheepfold."""
    order = 0

    def __init__(self, land):
        self.i_track = land.mat(material('hoTrack', '#c4b58e', 0.95, vary='#b9aa83', vary_scale=60.0, bump=0.3, bump_scale=500.0))
        self.i_yard = land.mat(material('hoYard', '#ad9f78', 0.95, vary='#a39570', vary_scale=40.0, bump=0.3, bump_scale=400.0))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        for k, line in enumerate(TRACKS):
            w = 0.05 if k < 2 else 0.016
            if seg_dist(x, y, line) < w + 0.004 * nz(x, y, 30.0):
                return self.i_track
        for cx, cy, a, hw, hd in YARDS:
            u, v = (x - cx) * math.cos(a) + (y - cy) * math.sin(a), -(x - cx) * math.sin(a) + (y - cy) * math.cos(a)
            if (u / hw) ** 2 + (v / hd) ** 2 < 1.0 + 0.15 * nz(x, y, 18.0, 2.2):
                return self.i_yard
        return None

    def clear(self, x, y, r):
        return not in_foot(x, y, r + 0.6 * S) and all(seg_dist(x, y, line) > (0.05 if k < 2 else 0.016) + r for k, line in enumerate(TRACKS))

    def dress(self):
        pass


YARDS = [(CX * S + 0.07, CY * S - 0.07, BA, 0.3, 0.1), (HX * S - 0.05, HY * S - 0.1, HA, 0.3, 0.13)]

land = Land(base=lambda x, y: 0.002 * nz(x, y, 1.3) + 0.001 * nz(x, y, 5.0), grass=('#a2a45c', '#adab66'), earth='#909650', cut='#a2a45c')
land.add(Puszta(land))
riv = meander_river(land, [(1.6, 1.0), (0.6, 0.45), (0.0, 0.0), (-0.45, -0.55), (-0.72, -1.6)], width=0.085, wiggle=0.7, seed=12,
                    bar='sand', reeds=420, riffles=0, colour='#5f7f72')
land.mats[riv.i_bank] = material('hoBank', '#7f8a4a', 0.95, vary='#74803f', vary_scale=60.0, bump=0.4, bump_scale=260.0)   # grassy banks, never brown


def gz(X, Y):
    return land.z(X * S, Y * S) / S


def clear_at(X, Y, r):
    return land.clear(X * S, Y * S, r * S)


def occupy(X, Y, r):
    land.occupy(X * S, Y * S, r * S)


def pyramid(role, base, apex):
    bm = K.bm(role)
    vs = [bm.verts.new(PL.p(x, y, z)) for x, y, z in base]
    a = bm.verts.new(PL.p(*apex))
    bm.faces.new(list(reversed(vs)))
    for k in range(len(vs)):
        bm.faces.new((vs[k], vs[(k + 1) % len(vs)], a))


# ------------------------------------------------------------------ the Nine-Arch Bridge
PL.set(0.0, 0.0, BA, 0.0)
x = -A
ARCHES = []
for k, sp in enumerate(SPANS):
    ARCHES.append((x + sp / 2, sp / 2, 0.6 * sp))
    x += sp + PIER
for xc, h, rise in ARCHES:                                    # the spandrels over each arch, strip by strip
    N = 12
    for k in range(N):
        t0, t1 = math.pi * k / N, math.pi * (k + 1) / N
        xa, za = xc - h * math.cos(t0), SPRING + rise * math.sin(t0)
        xb, zb = xc - h * math.cos(t1), SPRING + rise * math.sin(t1)
        K.prism_y('stone', -BW / 2, BW / 2, [(xa, za), (xb, zb), (xb, zdeck(xb)), (xa, zdeck(xa))])
        for y0, y1 in ((-BW / 2 - 0.14, -BW / 2 + 0.1), (BW / 2 - 0.1, BW / 2 + 0.14)):       # the voussoir rings, both faces
            ra, rb = 0.85, 0.85
            xo, zo = xc - (h + ra) * math.cos(t0), SPRING + (rise + ra) * math.sin(t0)
            xp, zp = xc - (h + rb) * math.cos(t1), SPRING + (rise + rb) * math.sin(t1)
            K.prism_y('ring', y0, y1, [(xa, za), (xb, zb), (xp, zp), (xo, zo)])
for k in range(len(SPANS) - 1):                               # the piers and their cutwaters
    p0 = ARCHES[k][0] + ARCHES[k][1]
    p1 = p0 + PIER
    pm = (p0 + p1) / 2
    K.prism_y('stone', -BW / 2, BW / 2, [(p0, -3.5), (p1, -3.5), (p1, zdeck(p1)), (p0, zdeck(p0))])
    for sy in (-1.0, 1.0):
        y_in, y_out = sy * (BW / 2 - 0.4), sy * (BW / 2 + 2.2)
        tri = [(p0 + 0.1, y_in), (pm, y_out), (p1 - 0.1, y_in)] if sy < 0 else [(p0 + 0.1, y_in), (p1 - 0.1, y_in), (pm, y_out)]
        K.solid('stone', tri, -3.5, SPRING + 1.0)
        pyramid('coping', [(tx, ty, SPRING + 1.0) for tx, ty in tri], (pm, sy * (BW / 2 - 0.3), SPRING + 2.9))
for sx in (-1.0, 1.0):                                        # the abutments and the ramps down to the road
    a0, a1 = sx * A, sx * E
    lo, hi = min(a0, a1), max(a0, a1)
    K.prism_y('stone', -BW / 2, BW / 2, [(lo, -3.5), (hi, -3.5), (hi, zdeck(hi)), (lo, zdeck(lo))])
    r0, r1 = sx * E, sx * END
    lo, hi = min(r0, r1), max(r0, r1)
    K.prism_y('stone', -BW / 2, BW / 2, [(lo, -1.0), (hi, -1.0), (hi, zdeck(hi)), (lo, zdeck(lo))])
XS = sorted(set([round(-END + 2.0 * k, 3) for k in range(int(2 * END / 2.0) + 1)] + [-E, E, END, -END]))
XS = [v for v in XS if -END <= v <= END]
for xa, xb in zip(XS, XS[1:]):                                # the road, the parapets and their coping, the cornice
    za, zb = zdeck(xa), zdeck(xb)
    K.prism_y('deck', -BW / 2 + 0.55, BW / 2 - 0.55, [(xa, za), (xb, zb), (xb, zb + 0.12), (xa, za + 0.12)])
    for y0, y1 in ((-BW / 2, -BW / 2 + 0.55), (BW / 2 - 0.55, BW / 2)):
        K.prism_y('stone', y0, y1, [(xa, za), (xb, zb), (xb, zb + 1.05), (xa, za + 1.05)])
    for y0, y1 in ((-BW / 2 - 0.12, -BW / 2 + 0.67), (BW / 2 - 0.67, BW / 2 + 0.12)):
        K.prism_y('coping', y0, y1, [(xa, za + 1.0), (xb, zb + 1.0), (xb, zb + 1.27), (xa, za + 1.27)])
    if abs(xa) < E and abs(xb) <= E:
        for y0, y1 in ((-BW / 2 - 0.32, -BW / 2 + 0.1), (BW / 2 - 0.1, BW / 2 + 0.32)):
            K.prism_y('coping', y0, y1, [(xa, za - 0.6), (xb, zb - 0.6), (xb, zb - 0.22), (xa, za - 0.22)])
for sx in (-1.0, 1.0):                                        # the posts at the parapets' ends
    for sy in (-1.0, 1.0):
        x0 = sx * END
        K.box('coping', x0 - 0.5, sy * (BW / 2 - 0.62), x0 + 0.5, sy * (BW / 2 + 0.1), -0.3, 1.9)
PL.set()

# ------------------------------------------------------------------ the Csárda, the old inn by the bridge
PL.set(CX, CY, BA, gz(CX, CY))
CL, CD, CH = 17.0, 5.5, 3.8
K.box('wall', -CL, -CD + 2.6, CL, CD, -0.3, CH)                  # the house behind its porch
K.box('wall', -CL, -CD, CL, -CD + 0.7, -0.3, CH)                 # the porch's arcade
for x0 in (-CL, CL - 0.7):
    K.box('wall', x0, -CD, x0 + 0.7, -CD + 2.6, -0.3, CH)
K.box('trim', -CL - 0.12, -CD - 0.12, CL + 0.12, CD + 0.12, -0.3, 0.5)
K.row('dark', -CL + 0.9, -CD, CL - 0.9, -CD, 11, 0.5, 2.0, 2.7, 'round', 0.3)
K.hip('roof', -CL, -CD, CL, CD, CH, 6.4, over=0.9)
for x0 in (-9.0, 2.0, 11.0):
    K.chimney(x0, 1.6, CH, 7.4, 0.9, 'wall', 'trim')
K.opening('door', -CL, 1.5, 0.5, 1.4, 2.4, -1.0, 0.0, 'rect', 0.25)
PL.set()
FOOT.append((CX * S, CY * S, BC, BSN, (CL + 2.0) * S, (CD + 2.0) * S))

# ------------------------------------------------------------------ the sheepfold and its pen
PL.set(HX, HY, HA, gz(HX, HY))
K.house(-14.0, -4.5, 14.0, 4.5, 2.6, wall='wall', roof='thatch', trim='trim', front=(0.0, -1.0), roof_kind='hip', shutters=None,
        door='door', storey=3.3, glass='dark')
PEN = [(-12.0, -6.5), (-12.0, -17.0), (12.0, -17.0), (12.0, -6.5)]
for (ax, ay), (bx, by) in zip(PEN, PEN[1:]):                    # a wattle fence round the pen
    L = math.hypot(bx - ax, by - ay)
    K.turned_box('wood', (ax + bx) / 2, (ay + by) / 2, L, 0.22, -0.2, 1.1, math.atan2(by - ay, bx - ax))
    for k in range(int(L / 2.5) + 1):
        t = k / max(1, int(L / 2.5))
        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
        K.box('wood', px - 0.15, py - 0.15, px + 0.15, py + 0.15, -0.2, 1.45)
PL.set()
FOOT.append((HX * S, HY * S, math.cos(HA), math.sin(HA), 16.0 * S, 6.5 * S))
PEN_C = (HX + 11.75 * math.sin(HA), HY - 11.75 * math.cos(HA))     # the pen's centre, 11.75 m in front of the fold


# ------------------------------------------------------------------ the sweep wells
def shadoof(X, Y, a, w=1.4):
    PL.set(X, Y, a, gz(X, Y))
    K.box('wood', -0.2 * w, -0.2 * w, 0.2 * w, 0.2 * w, -0.3, 5.0 * w)                 # the forked post
    for sy in (-1.0, 1.0):
        K.box('wood', -0.12 * w, sy * 0.12 * w, 0.12 * w, sy * 0.3 * w, 5.0 * w, 5.75 * w)
    K.side_prism('wood', 0.0, 0.0, 1.0, 0.0, 0.26 * w, [(-3.4 * w, 2.9 * w), (5.6 * w, 8.5 * w), (5.6 * w, 8.72 * w), (-3.4 * w, 3.32 * w)])
    K.box('woodDark', -3.6 * w, -0.3 * w, -2.6 * w, 0.3 * w, 2.4 * w, 3.0 * w)            # the counterweight
    K.box('wood', 5.5 * w - 0.08 * w, -0.08 * w, 5.5 * w + 0.08 * w, 0.08 * w, 1.1 * w, 8.6 * w)   # the hanging pole
    K.box('wood', 4.8 * w, -0.7 * w, 6.2 * w, 0.7 * w, -0.3, 1.0 * w)                    # the well's curb
    K.box('dark', 5.0 * w, -0.5 * w, 6.0 * w, 0.5 * w, 0.9 * w, 1.03 * w)
    K.box('wood', 6.6 * w, -0.38 * w, 10.6 * w, 0.38 * w, -0.2, 0.6 * w)                # the trough
    K.box('water', 6.8 * w, -0.24 * w, 10.4 * w, 0.24 * w, 0.45 * w, 0.63 * w)
    PL.set()
    c, s_ = math.cos(a), math.sin(a)
    for d in (0.0, 3.0, 6.0, 8.6):
        occupy(X + c * d * w, Y + s_ * d * w, 1.6 * w)


WELLS = [(-0.66 / S, -0.22 / S, 0.6), (-0.12 / S, 1.12 / S, -0.4), (0.28 / S, -0.98 / S, 0.25)]
for X, Y, a in WELLS:
    shadoof(X, Y, a)


# ------------------------------------------------------------------ the animals, in tight herds
def cow(X, Y, a, c=1.7):
    PL.set(X, Y, a, gz(X, Y))
    K.blob('cow', -0.42 * c, 0.0, 1.12 * c, 0.6 * c, 0.78)
    K.blob('cow', 0.38 * c, 0.0, 1.16 * c, 0.62 * c, 0.8)
    K.blob('cowDark', 1.15 * c, 0.0, 1.2 * c, 0.3 * c, 0.9)
    for lx in (-0.72, 0.66):
        for ly in (-0.22, 0.22):
            K.box('leg', (lx - 0.09) * c, (ly - 0.09) * c, (lx + 0.09) * c, (ly + 0.09) * c, -0.1, 0.8 * c)
    for sy in (-1.0, 1.0):                                    # the lyre horns, out and up
        K.box('horn', 1.12 * c, sy * 0.16 * c, 1.24 * c, sy * 0.6 * c, 1.44 * c, 1.56 * c)
        K.box('horn', 1.12 * c, sy * 0.5 * c, 1.24 * c, sy * 0.62 * c, 1.5 * c, 1.95 * c)
    PL.set()


def horse(X, Y, a, c=1.7, tone='horse'):
    PL.set(X, Y, a, gz(X, Y))
    K.blob(tone, -0.4 * c, 0.0, 1.3 * c, 0.5 * c, 0.85)
    K.blob(tone, 0.35 * c, 0.0, 1.35 * c, 0.52 * c, 0.85)
    K.turned_box(tone, 0.95 * c, 0.0, 0.5 * c, 0.3 * c, 1.4 * c, 2.0 * c, 0.0)      # the neck
    K.blob(tone, 1.2 * c, 0.0, 2.0 * c, 0.26 * c, 1.1)
    K.box('horseDark', 0.85 * c, -0.06 * c, 1.0 * c, 0.06 * c, 1.8 * c, 2.2 * c)      # the mane
    for lx in (-0.7, 0.62):
        for ly in (-0.18, 0.18):
            K.box('horseDark' if lx < 0 else tone, (lx - 0.08) * c, (ly - 0.08) * c, (lx + 0.08) * c, (ly + 0.08) * c, -0.1, 1.0 * c)
    K.box('horseDark', -1.05 * c, -0.07 * c, -0.85 * c, 0.07 * c, 0.6 * c, 1.4 * c)  # the tail
    PL.set()


def sheep(X, Y, a, c=1.7, tone='sheep'):
    PL.set(X, Y, a, gz(X, Y))
    K.blob(tone, 0.0, 0.0, 0.62 * c, 0.5 * c, 0.85)
    K.blob('sheepDark', 0.52 * c, 0.0, 0.72 * c, 0.2 * c, 1.0)
    for lx in (-0.25, 0.25):
        for ly in (-0.15, 0.15):
            K.box('sheepDark', (lx - 0.06) * c, (ly - 0.06) * c, (lx + 0.06) * c, (ly + 0.06) * c, -0.1, 0.3 * c)
    PL.set()


def herd(cx, cy, rx, ry, n, gap, a0, seed, draw, r_occ, rot=0.0):
    """n animals packed close in an ellipse (tile units), all grazing roughly one way."""
    hr = random.Random(seed)
    got, tries = [], 0
    while len(got) < n and tries < n * 400:
        tries += 1
        u, v = hr.uniform(-1.0, 1.0), hr.uniform(-1.0, 1.0)
        if u * u + v * v > 1.0:
            continue
        X, Y = (cx + rx * u * math.cos(rot) - ry * v * math.sin(rot)) / S, (cy + rx * u * math.sin(rot) + ry * v * math.cos(rot)) / S
        if any(math.hypot(X - ox, Y - oy) < gap for ox, oy in got) or not clear_at(X, Y, 1.0):
            continue
        got.append((X, Y))
    for X, Y in got:
        draw(X, Y, a0 + hr.uniform(-0.6, 0.6))
    for X, Y in got:
        occupy(X, Y, r_occ)
    return got


COWS = herd(-0.42, 0.9, 0.26, 0.13, 34, 4.6, 0.9, 5, lambda X, Y, a: cow(X, Y, a, c=2.0), 2.6, rot=-0.25)
COWS += herd(0.3, 0.98, 0.2, 0.1, 20, 4.6, 2.4, 6, lambda X, Y, a: cow(X, Y, a, c=2.0), 2.6, rot=0.3)
HORSES = herd(0.3, -0.75, 0.22, 0.12, 22, 4.8, 0.3, 7, lambda X, Y, a: horse(X, Y, a, c=2.0, tone='horse' if rng.random() < 0.6 else 'horseBay'), 2.8, rot=0.4)
SHEEP = herd(PEN_C[0] * S, PEN_C[1] * S, 0.165, 0.07, 50, 2.1, HA + 1.4, 9, lambda X, Y, a: sheep(X, Y, a, c=1.9, tone='sheep' if rng.random() < 0.8 else 'sheepBlack'), 1.1, rot=HA)
SHEEP += herd(-0.9, -0.5, 0.18, 0.1, 40, 2.3, -0.8, 11, lambda X, Y, a: sheep(X, Y, a, c=1.9, tone='sheep' if rng.random() < 0.8 else 'sheepBlack'), 1.1, rot=-0.6)
print('HORTOBAGY cows', len(COWS), 'horses', len(HORSES), 'sheep', len(SHEEP))

# ------------------------------------------------------------------ haystacks
for X, Y, r in ((1.25, -0.12, 2.8), (1.2, 0.12, 2.5), (1.32, 0.05, 2.3), (1.05, 0.42, 2.4), (1.16, 0.32, 2.2), (-1.18, -0.3, 2.4)):
    X, Y = X / S, Y / S
    if clear_at(X, Y, r):
        K.blob('hay', X, Y, gz(X, Y) + r * 1.3 * 0.82, r, 1.3)
        occupy(X, Y, r + 1.0)

land.build()

# ------------------------------------------------------------------ acacia groves, the steppe's tussocks
wood(land, (-1.12, 0.52, 0.24), kind='broadleaf', size=0.055, density=1.5, cap=40, seed=21, gaps=0.1,
     colours=('#5d7a35', '#6a8540', '#56702f'))
wood(land, (0.78, 1.06, 0.17), kind='broadleaf', size=0.05, density=1.5, cap=30, seed=22, gaps=0.1,
     colours=('#5d7a35', '#6a8540', '#56702f'))
wood(land, lambda x, y: 1.0 - seg_dist(x, y, [(0.5, 0.36), (1.0, 0.62), (1.6, 1.0)]) / 0.15, kind='broadleaf', size=0.045, density=1.4,
     cap=60, seed=24, gaps=0.1, colours=('#7d9a52', '#6f8c48', '#88a35c'))       # willows along the river upstream
grass_drifts(land, None, size=0.032, density=1.4, cap=850, seed=31, colours=('#949a4e', '#a7a35c', '#878f46'))

# ------------------------------------------------------------------ people: on the bridge, at the inn, with the herds
SC = PL.people_scale(exaggerate=1.5)
spots = []
for bx, by in ((-24.0, -1.8), (-20.0, 1.5), (6.0, -2.0), (30.0, 0.8), (33.0, -1.2)):
    X, Y = to_tile(bx, by)
    spots.append((X, Y, zdeck(bx) + 0.12))
for k in range(4):
    X, Y = to_tile(-50.0 + rng.uniform(-12.0, 12.0), -36.0 - 7.5)
    spots.append((X, Y, gz(X, Y)))
for gx_, gy_ in ((-0.1, 0.82), (0.32, -0.7), (0.2, -0.94), (PEN_C[0] * S - 0.1, PEN_C[1] * S - 0.12), (-0.7, -0.3)):
    X, Y = gx_ / S, gy_ / S
    spots.append((X, Y, gz(X, Y)))
K.people(spots, SC, seed=19)

K.build({'stone': cavity(rubble('hoStone', '#e8e2d3', '#cdc5b3', 1.2, 0.5, S, vary='#ddd6c6'), 0.02, 0.5),
         'ring': cavity(material('hoRing', '#ddd5c2', 0.85, vary='#d2cab7', vary_scale=40.0, bump=0.3, bump_scale=400.0), 0.02, 0.5),
         'coping': material('hoCoping', '#d6cfbf', 0.8, vary='#cdc6b5', vary_scale=40.0),
         'deck': material('hoDeck', '#958d80', 0.95, vary='#8a8276', vary_scale=80.0, bump=0.5, bump_scale=600.0),
         'wall': material('hoWall', '#f1ece0', 0.9, vary='#e8e2d4', vary_scale=30.0),
         'trim': material('hoTrim', '#cfc8b8', 0.85),
         'roof': material('hoRoof', '#7b5440', 0.85, vary='#6f4a37', vary_scale=60.0, bump=0.4, bump_scale=500.0),
         'thatch': material('hoThatch', '#a88c5a', 0.95, vary='#9a7f50', vary_scale=50.0, bump=0.8, bump_scale=300.0),
         'dark': material('hoDark', '#2f2a25', 0.9),
         'door': material('hoDoor', '#5a4230', 0.8),
         'wood': material('hoWood', '#6b5238', 0.85, vary='#5f4830', vary_scale=40.0),
         'woodDark': material('hoWoodDark', '#4a3a2a', 0.9),
         'water': material('hoWater', '#5f7f72', 0.1, coat=0.5),
         'cow': material('hoCow', '#d2cfc6', 0.9, vary='#c5c2b9', vary_scale=40.0),
         'cowDark': material('hoCowDark', '#9a968e', 0.9),
         'leg': material('hoLeg', '#4a4540', 0.9),
         'horn': material('hoHorn', '#eee8da', 0.6),
         'horse': material('hoHorse', '#6a4a32', 0.75, vary='#5c3f2a', vary_scale=30.0),
         'horseBay': material('hoHorseBay', '#8a5d38', 0.75),
         'horseDark': material('hoHorseDark', '#2e2620', 0.8),
         'sheep': material('hoSheep', '#eee9dc', 0.95, bump=0.6, bump_scale=900.0),
         'sheepBlack': material('hoSheepBlack', '#3f3934', 0.95, bump=0.6, bump_scale=900.0),
         'sheepDark': material('hoSheepDark', '#3a3430', 0.9),
         'hay': material('hoHay', '#c9a95a', 0.95, vary='#b89a50', vary_scale=60.0, bump=0.8, bump_scale=300.0)})
render('hortobagy-national-park')
