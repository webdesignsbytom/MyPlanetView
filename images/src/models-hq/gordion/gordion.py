# Gordion, Turkey, in the high-quality look (hq.py, parts.py), laid out in metres: the capital of Phrygia,
# King Midas's city, its parts drawn near each other. The Midas Mound, the great tumulus, rising smooth and
# grassy from the steppe, drawn far smaller than it is, the modern way in cut into its foot between stone
# retaining walls to the tunnel's framed door; two small tumuli. On the citadel's terrace, faced with its
# stone glacis, the Early Phrygian Gate: its two courts with tall battered walls of polychrome rubble,
# broken along their tops, the cross walls inside them, the paved passage between and the ramp climbing to
# it between low walls; beyond it Megaron 2 with its porch, its pebble mosaic floor of diamonds and its
# round hearth, and the footings of the Polychrome House. Paths across the steppe, poplars and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P gordion.py -- gordion-1024.png 1024 gordion.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.056, origin=(1.0, 1.0))
S = PL.S
M['gdPlain'] = material('gdPlain', '#c2b677', 0.95, vary='#b1a566', vary_scale=8, bump=0.4, bump_scale=300)
M['gdMound'] = material('gdMound', '#a3ad5f', 0.95, vary='#939d52', vary_scale=7, bump=0.4, bump_scale=300)
M['gdEarth'] = material('gdEarth', '#cdb994', 0.95, vary='#bfab86', vary_scale=12, bump=0.5, bump_scale=420)
M['gdGlacis'] = cavity(material('gdGlacis', '#d3c7ad', 0.9, vary='#c3b597', vary_scale=18, bump=0.7, bump_scale=260), 0.03, 0.45)
M['gdPath'] = material('gdPath', '#dccfa9', 0.95, vary='#cfc29c', vary_scale=12, bump=0.5, bump_scale=500)
M['gdStone'] = cavity(rubble('gdStone', '#d7cbb1', '#a79a82', 0.7, 0.42, S, vary='#cbb58f'), 0.03, 0.45)
M['gdTrim'] = cavity(material('gdTrim', '#e3dac6', 0.8, vary='#d6ccb6', vary_scale=14, bump=0.2, bump_scale=200), 0.02, 0.4)
M['gdBandA'] = cavity(rubble('gdBandA', '#aba89f', '#8c897f', 0.6, 0.45, S, vary='#9c9a93'), 0.03, 0.45)
M['gdBandB'] = cavity(rubble('gdBandB', '#d2b67f', '#a08a60', 0.6, 0.45, S, vary='#c4a873'), 0.03, 0.45)
M['gdMosA'] = material('gdMosA', '#e6dcc6', 0.8, vary='#dbd0b8', vary_scale=30)
M['gdMosB'] = material('gdMosB', '#5f6872', 0.8, vary='#68717b', vary_scale=30)
M['gdMosC'] = material('gdMosC', '#b88f5a', 0.8, vary='#ad8551', vary_scale=30)
Z0 = 0.05
MC, RM, HM = (-12.0, 6.0), 14.0, 8.5        # the Midas Mound: its middle, its radius and its height
SMALL = [(-20.0, -9.0, 3.5, 2.0), (4.0, 17.0, 4.0, 2.6), (-3.0, 20.0, 3.5, 2.2), (14.0, 18.0, 3.5, 2.0)]
T = 3.0                                      # the citadel's terrace
TER = [(-1.0, -8.0), (1.0, -8.0), (1.0, -10.0), (15.0, -10.0), (15.0, -8.0), (22.5, -8.0), (23.5, -3.0), (22.5, 9.0), (10.0, 12.0),
       (0.0, 8.0)]
GLACIS = 3.0                                 # the glacis's width, from the terrace's edge to its foot
TX = -12.0                                   # the cutting to the tomb's tunnel
GX, GW = 8.0, 1.8                            # the gate's passage: its middle and half its width
PATHS = [((-5.0, -30.0), (TX, -7.0), 1.1), ((-7.5, -17.8), (GX, -17.6), 1.0), ((GX, -17.6), (10.0, -30.0), 1.0)]


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def inside(px, py, poly):
    c = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > py) != (by > py) and px < ax + (py - ay) * (bx - ax) / (by - ay):
            c = not c
    return c


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def mound_h(px, py):
    """The tumuli: the Midas Mound's smooth dome, faint runnels down it, and the two small ones."""
    r = math.hypot(px - MC[0], py - MC[1])
    a = math.atan2(py - MC[1], px - MC[0])
    h = HM * (1.0 - min(r / RM, 1.0) ** 2) ** 1.5 * (1.0 + 0.025 * math.sin(11 * a) * r / RM)
    for x, y, rr, hh in SMALL:
        h = max(h, hh * math.cos(0.5 * math.pi * min(math.hypot(px - x, py - y) / rr, 1.0)) ** 1.2)
    return h


def ter_sd(px, py):
    d = min(seg_dist(px, py, *a, *b) for a, b in zip(TER, TER[1:] + TER[:1]))
    return -d if inside(px, py, TER) else d


def gh(px, py):
    """The ground's height in metres: the steppe, the tumuli, the terrace and its glacis, the cutting into
    the mound's foot; brought down to nothing at the rim."""
    g = 0.08 * math.sin(px * 0.27) * math.sin(py * 0.21)
    sd = ter_sd(px, py)
    if sd < GLACIS:
        g = max(g, T * (1.0 - ease(sd / GLACIS)) if sd > 0.0 else T)
    g = max(g, mound_h(px, py))
    if abs(px - TX) < 2.3 and -8.4 < py < -0.6:
        g = 0.05
    return g * ease((PL.reach - 0.6 - PL.r(px, py)) / 4.0)


def height(x, y):
    return (Z0 + gh(x / S + PL.ox, y / S + PL.oy)) * S


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    zm = z / S - Z0
    if any(seg_dist(mx, my, *a, *b) < w for a, b, w in PATHS) and nz > 0.85 and zm < 0.4:
        return 4
    if mound_h(mx, my) > 0.25 and mound_h(mx, my) >= zm - 0.1:
        return 1
    sd = ter_sd(mx, my)
    if sd <= 0.0 and zm > T - 0.3:
        return 2
    if 0.0 < sd < GLACIS + 0.3 and zm > 0.12:
        return 3
    return 0


land = ground_tile(height, [M['gdPlain'], M['gdMound'], M['gdEarth'], M['gdGlacis'], M['gdPath']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def floor_under(cx, cy, r):
    return min([gh(cx, cy)] + [gh(cx + r * math.cos(2 * math.pi * k / 12), cy + r * math.sin(2 * math.pi * k / 12)) for k in range(12)]) - 0.6


def rect_floor(x0, y0, x1, y1):
    return min(gh(x0 + (x1 - x0) * i / 4, y0 + (y1 - y0) * j / 4) for i in range(5) for j in range(5)) - 0.6


def ragged(pts, thick, lo, hi, seed, skip=None, breach=0.12, base=None):
    """A ruined wall along a line of points (anticlockwise round a building, so its outer face is on the
    left of the way): its top ragged, standing between lo and hi above the ground (or above `base`) as a
    slow wave runs along it, sloping down into the breaches where the wave falls below `breach`."""
    r_ = random.Random(seed)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        dx, dy = (bx - ax) / L, (by - ay) / L
        e = thick / 2
        n = max(2, int((L + 2 * e) / 0.5))
        run, cut_before = [], False
        for i in range(n + 1):
            u = -e + (L + 2 * e) * i / n
            x, y = ax + dx * u, ay + dy * u
            wave = min(1.0, max(0.0, 0.5 + 0.35 * math.sin(x * 0.37 + y * 0.29 + seed) + 0.2 * math.sin(x * 1.1 - y * 0.8 + 2 * seed)))
            gone = wave < breach or (skip is not None and skip(x, y))
            if not gone:
                if not run:
                    cut_before = i > 0
                run.append((u, x, y, lo + (hi - lo) * wave))
            if run and (gone or i == n):
                k = len(run)
                if k > 1:
                    tops = []
                    for j, (u_, x_, y_, h_) in enumerate(run):
                        fall = min(j if cut_before else 99, k - 1 - j if gone else 99)
                        g = gh(x_, y_) if base is None else base
                        tops.append((u_, g + h_ * min(1.0, 0.45 + 0.28 * fall) + r_.uniform(-0.18, 0.18)))
                    floor = min(floor_under(x_, y_, thick * 0.7) for _, x_, y_, _ in run) if base is None else base - 0.6
                    K.relief('stone', ax, ay, dy, -dx, -thick / 2, thick / 2, [(run[0][0], floor), (run[-1][0], floor)] + tops[::-1])
                run = []


# ------------------------------------------------------------------ the way into the Midas Mound: the cutting, its walls, the tunnel's door
for side in (-1.0, 1.0):
    x = TX + 1.9 * side
    tops = [(u, mound_h(x, -8.5 + u) + 0.35) for u in [7.7 * i / 16 for i in range(17)]]
    K.relief('stone', x, -8.5, 1.0, 0.0, -0.4, 0.4, [(0.0, -0.5), (7.7, -0.5)] + tops[::-1])
    K.relief('trim', x, -8.5, 1.0, 0.0, -0.46, 0.46, [(u, z - 0.12) for u, z in tops] + [(u, z + 0.1) for u, z in reversed(tops)])
K.box('stone', TX - 2.3, -1.0, TX + 2.3, -0.2, -0.5, mound_h(TX, -0.6) + 0.35)
K.opening('shade', TX, -1.0, 0.05, 1.8, 2.5, 0.0, -1.0, 'rect', 0.3)
K.relief('trim', TX, -1.0, 0.0, -1.0, -0.1, 0.14, Kit.arch_band(2.6, 2.9, 1.8, 2.5, 'rect'))

# ------------------------------------------------------------------ the Early Phrygian Gate: two courts of battered walls, the passage, the ramp
H1 = T + 6.0                                  # the battered walls' height; their broken tops stand above
BAT, WT = 0.9, 2.2


def ring(role, rect, z0, z1, outer, inner):
    """A rectangular ring of wall from z0 to z1, its outer face set in from the rectangle by outer[0] at
    the foot and outer[1] at the top (battered), its inner face by inner[0] and inner[1]."""
    x0, y0, x1, y1 = rect
    bm = K.bm(role)

    def loop(i, z):
        return [bm.verts.new(PL.p(x, y, z)) for x, y in ((x0 + i, y0 + i), (x1 - i, y0 + i), (x1 - i, y1 - i), (x0 + i, y1 - i))]
    ob, ot, ib, it = loop(outer[0], z0), loop(outer[1], z1), loop(inner[0], z0), loop(inner[1], z1)
    for k in range(4):
        j = (k + 1) % 4
        bm.faces.new((ob[k], ob[j], ot[j], ot[k]))
        bm.faces.new((ib[j], ib[k], it[k], it[j]))
        bm.faces.new((ot[k], ot[j], it[j], it[k]))
        bm.faces.new((ob[j], ob[k], ib[k], ib[j]))


def court(x0, y0, x1, y1, seed):
    """One of the gate's courts: four thick walls battered outside, upright inside, two courses of coloured
    stone running round them, their broken tops, a cross wall inside."""
    fl = rect_floor(x0 - 1.0, y0 - 1.0, x1 + 1.0, y1 + 1.0)

    def face(z):
        return BAT * (z - fl) / (H1 - fl)
    ring('stone', (x0, y0, x1, y1), fl, H1, (0.0, BAT), (WT, WT))
    for role, za, zb in (('bandA', T + 1.5, T + 2.0), ('bandB', T + 3.7, T + 4.1)):
        ring(role, (x0, y0, x1, y1), za, zb, (face(za) - 0.05, face(zb) - 0.05), (face(za) + 0.3, face(zb) + 0.3))
    i = BAT + (WT - BAT) / 2
    ragged([(x0 + i, y0 + i), (x1 - i, y0 + i), (x1 - i, y1 - i), (x0 + i, y1 - i), (x0 + i, y0 + i)], WT - BAT, 0.8, 2.4, seed, breach=0.05, base=H1)
    ragged([(x0 + WT - 0.2, (y0 + y1) / 2), (x1 - WT + 0.2, (y0 + y1) / 2)], 1.1, 1.2, 3.8, seed + 1, breach=0.1, base=T)
    K.box('earth', x0 + WT - 0.05, y0 + WT - 0.05, x1 - WT + 0.05, y1 - WT + 0.05, fl, T + 0.02)


court(1.0, -10.0, GX - GW, -1.0, 11)
court(GX + GW, -10.0, 15.0, -1.0, 13)
K.box('trim', GX - GW - 0.05, -10.0, GX + GW + 0.05, -0.5, T - 0.4, T + 0.08)
RY0, RY1 = -17.4, -10.0                                                # the ramp, from the steppe up to the passage
K.prism_x('trim', GX - GW, GX + GW, [(RY0, -0.3), (RY1, -0.3), (RY1, T + 0.08), (RY0, 0.1)])
for x0, x1 in ((GX - GW - 0.45, GX - GW), (GX + GW, GX + GW + 0.45)):
    K.prism_x('stone', x0, x1, [(RY0, -0.3), (RY1, -0.3), (RY1, T + 1.0), (RY0, 1.0)])
for k in range(12):                                                    # the ramp's cross ribs, for footing
    y = RY0 + 0.4 + (RY1 - RY0 - 0.6) * k / 11
    K.box('stone', GX - GW, y - 0.08, GX + GW, y + 0.08, 0.0, 0.1 + (T - 0.02) * (y - RY0) / (RY1 - RY0) + 0.07)

# ------------------------------------------------------------------ Megaron 2: its walls, its porch, its mosaic floor, its hearth; the Polychrome House
MX0, MY0, MX1, MY1 = 17.0, -7.0, 22.0, 6.0                            # Megaron 2's walls' lines
ragged([(MX1, MY0), (MX1, MY1), (MX0, MY1), (MX0, MY0)], 1.0, 0.9, 2.3, 21)
ragged([(MX0 + 0.5, -2.6), (MX1 - 0.5, -2.6)], 0.9, 0.7, 1.7, 22, skip=lambda x, y: abs(x - (MX0 + MX1) / 2) < 0.7)
MOS = ['mosA', 'mosB', 'mosC', 'mosA']
NI, NJ = 8, 15
for i in range(NI):
    for j in range(NJ):
        x, y = MX0 + 0.5 + 0.5 * i, -2.15 + 0.5 * j
        edge = i in (0, NI - 1) or j in (0, NJ - 1)
        role = 'mosB' if edge else MOS[(abs(i - NI // 2) + abs(j - NJ // 2)) % 4]
        K.box(role, x + 0.02, y + 0.02, x + 0.48, y + 0.48, T - 0.1, T + 0.05)
HX, HY = (MX0 + MX1) / 2, 2.4
annulus('hearthRing', M['gdTrim'], 1.0 * S, 0.68 * S, PL.p(0, 0, T).z, PL.p(0, 0, T + 0.25).z, segs=32, center=PL.xy(HX, HY))
cylinder('hearthFloor', M['gdEarth'], 0.69 * S, 0.17 * S, PL.p(HX, HY, T), segs=32)
ragged([(15.0, 4.5), (15.0, 8.5), (8.5, 8.5), (8.5, 4.5), (15.0, 4.5)], 0.9, 0.3, 1.3, 31, breach=0.2)


# ------------------------------------------------------------------ poplars, a few shade trees, people
def shade_tree(name, x, y, h, spread, seed):
    r = random.Random(seed)
    g = gh(x, y)
    fork = PL.p(x, y, Z0 + g + h * 0.42)
    tube(name + 'Trunk', M['trunk'], [PL.p(x, y, Z0 + g - 0.3).to_tuple(), fork.to_tuple()], 0.28 * S)
    crowns = [bmesh.new(), bmesh.new()]
    for j in range(4):
        a = 2 * math.pi * j / 4 + r.uniform(-0.4, 0.4)
        ex, ey, ez = x + math.cos(a) * spread * 0.5, y + math.sin(a) * spread * 0.5, Z0 + g + h * r.uniform(0.62, 0.72)
        tube(f'{name}Branch{j}', M['trunk'], [fork.to_tuple(), PL.p(ex, ey, ez - 0.4).to_tuple()], 0.11 * S)
        for i in range(3):
            q = PL.p(ex + r.uniform(-0.6, 0.6), ey + r.uniform(-0.6, 0.6), ez + r.uniform(-0.3, 0.8))
            bmesh.ops.create_icosphere(crowns[(i + j) % 2], subdivisions=2, radius=spread * r.uniform(0.32, 0.4) * S, matrix=Matrix.Translation(q))
    for i in range(3):
        q = PL.p(x + r.uniform(-0.7, 0.7), y + r.uniform(-0.7, 0.7), Z0 + g + h * r.uniform(0.82, 0.9))
        bmesh.ops.create_icosphere(crowns[i % 2], subdivisions=2, radius=spread * 0.42 * S, matrix=Matrix.Translation(q))
    finish(name + 'Leaf', crowns[0], M['leaf'], smooth_all=True)
    finish(name + 'LeafDark', crowns[1], M['leafDark'], smooth_all=True)


for k, (x, y, h) in enumerate(((-2.0, -17.0, 8.0), (0.0, -19.5, 9.0), (18.0, -14.0, 8.0), (-22.0, 12.0, 8.5))):
    p = PL.p(x, y, Z0 + gh(x, y) - 0.2)
    cypress(f'poplar{k}', p.x, p.y, h * S, 0.7 * S, z=p.z)
for k, (x, y, h, sp) in enumerate(((-17.0, -14.0, 5.0, 2.4), (14.0, -15.0, 4.8, 2.3))):
    shade_tree(f'tree{k}', x, y, h, sp, 740 + k)
SPOTS = [(TX + 0.6, -5.0, Z0), (TX - 0.5, -9.5, Z0), (-6.0, -15.0, Z0), (GX - 0.6, -14.0, Z0 + 0.1 + T * 3.4 / 7.4), (GX + 0.7, -5.0, Z0 + T + 0.08),
          (18.5, -5.0, Z0 + T), (12.0, 2.0, Z0 + T), (3.0, 3.0, Z0 + T), (2.0, -22.0, Z0)]
K.people(SPOTS, PL.people_scale() * 0.95, seed=740)
K.build({'stone': M['gdStone'], 'bandA': M['gdBandA'], 'bandB': M['gdBandB'], 'trim': M['gdTrim'], 'shade': M['shadow'], 'earth': M['gdEarth'], 'mosA': M['gdMosA'], 'mosB': M['gdMosB'],
         'mosC': M['gdMosC']})

# turned so the mound's way in and the gate's ramp face the camera
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('gordion')
