# The Solovetsky Monastery on the Solovetsky Islands, Russia, in the high-quality look (hq.py, parts.py,
# scenery.py), laid out in metres: the kremlin of the White Sea between the Bay of Prosperity and the
# Holy Lake. Its walls of huge rounded boulders under their long plank roofs, loopholes in two rows; the
# round corner towers with their bell-cast wooden tents, lookouts and flagstaffs, the square towers with
# their pyramid tents, the Holy Gate facing the bay. Inside, white: the Transfiguration Cathedral on its
# gallery, its corner chapels and tall drum with silver shingled onion domes and Orthodox crosses; the
# bell tower in its tiers; the refectory with the Dormition Church; the Annunciation Church by the gate;
# the long ranges of monks' cells along the walls. Outside the shingle beaches, the bay with its pier and
# boats, the lake behind, groves of pine and birch, people.
# Run: blender -b --factory-startup -P solovetsky.py -- solovetsky-1024.png 1024 solovetsky.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import wood_material, loft
from scenery import Land, wood
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(1436)
PL = Plan(0.025, origin=(1.0, 1.0))
S = PL.S
M['slBoulder'] = cavity(rubble('slBoulder', '#8f8a83', '#c9c3b6', 8.0, 6.5, S, vary='#a5978d', joint=0.05), 0.03, 0.5)
M['slPlank'] = cavity(banded(material('slPlank', '#6c625a', 0.9, vary='#5d554e', vary_scale=40, bump=0.5, bump_scale=400), 'Z', 1.0 / (0.4 * S), 0.6), 0.02, 0.45)
M['slWhite'] = cavity(material('slWhite', '#f2eee6', 0.85, vary='#e8e3d8', vary_scale=15), 0.04, 0.5)
M['slTrim'] = cavity(material('slTrim', '#d8d0c0', 0.8, vary='#cdc4b2', vary_scale=20), 0.03, 0.5)
M['slDome'] = material('slDome', '#a3a49f', 0.55, vary='#8f908b', vary_scale=60, bump=0.5, bump_scale=700, metallic=0.25)
M['slDark'] = material('slDark', '#221d19', 0.95)
M['slWood'] = wood_material('slWood', '#8a6a48', '#5f4630')
M['slHull'] = material('slHull', '#eeebe3', 0.5)
M['slHullBlue'] = material('slHullBlue', '#2f5d86', 0.5)
M['slWater'] = material('slWater', '#3f7490', 0.06, vary='#4b84a0', vary_scale=3, bump=0.04, bump_scale=40, coat=0.8)
M['slShore'] = material('slShore', '#a9a08d', 0.92, vary='#958b79', vary_scale=60, bump=0.4, bump_scale=500)


# ------------------------------------------------------------------ the ground: the bay, the lake, the beaches
def shore_d(xm, ym):
    """How far into the water a point lies, in metres (above 0 in the bay or the lake)."""
    bay = (xm + 34.0) * -0.997 + (ym - 22.1) * 0.083 - 12.0 + 1.6 * math.sin(ym / 9.0) + 0.9 * math.sin(ym / 4.3 + 1.0)
    lake = (xm - 39.1) * 0.509 + (ym - 18.7) * 0.862 - 12.5 + 1.6 * math.sin(xm / 8.0) + 0.9 * math.sin(xm / 3.7 + 0.5)
    return max(bay, lake)


WL = -0.012                                          # the water's level above G, in tile units


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


def ground_h(x, y):
    d = shore_d(*to_m(x, y))
    land = 0.004 + 0.003 * mnoise.noise(Vector((x * 2.2, y * 2.2, 0.7)))
    if d >= 0.0:
        return WL
    return WL + (land - WL) * sst(0.0, 1.0, -d / 4.0)


class Shores(Land):
    def pick(self, z, nzv, x, y):
        if z < WL + 0.0008:
            return IW
        if shore_d(*to_m(x, y)) > -4.5 and math.hypot(x, y) < PLINTH_R - 0.03:
            return IS
        return Land.pick(self, z, nzv, x, y)


land = Shores(base=ground_h, grass=('#6f9447', '#7a9e4f'))
IW = land.mat(M['slWater'])
IS = land.mat(M['slShore'])
land.build()
K = Kit(PL)
LEVEL = WL / S                                       # the water's level in metres


# ------------------------------------------------------------------ small parts
def lookout(x, y, z):
    K.box('plank', x - 0.75, y - 0.75, x + 0.75, y + 0.75, z, z + 1.5)
    for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (0.0, 1.0), (1.0, 0.0)):
        K.opening('dark', x + nx * 0.75, y + ny * 0.75, z + 0.4, 0.6, 0.7, nx, ny, 'rect', 0.2)
    K.hip('plank', x - 0.75, y - 0.75, x + 0.75, y + 0.75, z + 1.45, 1.6, over=0.35)
    tube(f'flag{x:.0f}_{y:.0f}', M['iron'], [PL.p(x, y, z + 2.9), PL.p(x, y, z + 5.0)], 0.06 * S)


def tower_roof(x, y, r, z, name):
    """A round tower's bell-cast wooden tent, its lookout and flagstaff."""
    prof = [(r + 0.9, 0.0), (r + 0.1, 0.9), (1.0, 8.6), (0.0, 8.6)]
    lathe(name, M['slPlank'], [(a * S, b * S) for a, b in prof], PL.p(x, y, z), segs=20)
    lookout(x, y, z + 8.2)


def drum(x, y, z0, z1, r, wins=8, name='drum'):
    lathe(name, M['slWhite'], [(r * S, 0.0), (r * S, (z1 - z0) * S), (0.0, (z1 - z0) * S)], PL.p(x, y, z0), segs=32)
    cx, cy = PL.xy(x, y)
    annulus(name + 'Cornice', M['slTrim'], (r + 0.3) * S, (r - 0.1) * S, PL.p(0, 0, z1 - 0.45).z, PL.p(0, 0, z1).z, segs=32, center=(cx, cy))
    annulus(name + 'Base', M['slTrim'], (r + 0.2) * S, (r - 0.1) * S, PL.p(0, 0, z0).z, PL.p(0, 0, z0 + 0.4).z, segs=32, center=(cx, cy))
    for k in range(wins):
        a = 2 * math.pi * (k + 0.5) / wins
        K.window(x + r * math.cos(a), y + r * math.sin(a), z0 + 0.9, 0.55, min(2.2, z1 - z0 - 1.8), math.cos(a), math.sin(a), shape='round',
                 frame='trim', glass='glass', sill=False, bars=False, depth=0.3)


def onion(x, y, z0, r, name):
    r0 = r * 0.8
    prof = [(r0, 0.0), (1.22 * r0, 0.3 * r0), (1.3 * r0, 0.7 * r0), (1.08 * r0, 1.15 * r0), (0.55 * r0, 1.62 * r0), (0.14 * r0, 2.0 * r0), (0.07 * r0, 2.35 * r0), (0.0, 2.4 * r0)]
    lathe(name, M['slDome'], [(a * S, b * S) for a, b in prof], PL.p(x, y, z0), segs=32, smooth=True)
    return z0 + 2.35 * r0


def ocross(x, y, z, h, name):
    """An Orthodox cross: its post, the long bar, the short bar above, the slanted foot bar."""
    g = M['gold']
    tube(name + 'P', g, [PL.p(x, y, z), PL.p(x, y, z + h)], 0.07 * S)
    tube(name + 'L', g, [PL.p(x, y - 0.32 * h, z + 0.72 * h), PL.p(x, y + 0.32 * h, z + 0.72 * h)], 0.06 * S)
    tube(name + 'T', g, [PL.p(x, y - 0.17 * h, z + 0.88 * h), PL.p(x, y + 0.17 * h, z + 0.88 * h)], 0.05 * S)
    tube(name + 'F', g, [PL.p(x, y - 0.22 * h, z + 0.42 * h), PL.p(x, y + 0.22 * h, z + 0.3 * h)], 0.05 * S)


def domed(x, y, z0, z1, r, name, wins=8):
    drum(x, y, z0, z1, r, wins, name + 'Drum')
    top = onion(x, y, z1 - 0.1, r * 1.12, name + 'Onion')
    ocross(x, y, top - 0.1, 2.6 + r * 0.25, name + 'Cross')


def skirt(role, pts, z, out, drop, th=0.25):
    """A lean-to roof round a block (a gallery's), from its walls at z out `out` metres and down `drop`."""
    bm = K.bm(role)
    o = offset_outline(pts, out)
    inner = [bm.verts.new(PL.p(x, y, z)) for x, y in pts]
    outer = [bm.verts.new(PL.p(x, y, z - drop)) for x, y in o]
    outer_lo = [bm.verts.new(PL.p(x, y, z - drop - th)) for x, y in o]
    inner_lo = [bm.verts.new(PL.p(x, y, z - th)) for x, y in offset_outline(pts, -0.05)]
    n = len(pts)
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((inner[k], outer[k], outer[j], inner[j]))
        bm.faces.new((outer[k], outer_lo[k], outer_lo[j], outer[j]))
        bm.faces.new((outer_lo[k], inner_lo[k], inner_lo[j], outer_lo[j]))
        bm.faces.new((inner_lo[k], inner[k], inner[j], inner_lo[j]))


def frame(P, Q):
    L = math.hypot(Q[0] - P[0], Q[1] - P[1])
    ux, uy = (Q[0] - P[0]) / L, (Q[1] - P[1]) / L
    return L, ux, uy, uy, -ux                        # length, along, and the normal to the right


def along(P, Q, off, t0, t1, prof, role):
    """A prism of (across, z) points run along the line P-Q, set `off` metres to its right, from t0 to
    t1 metres along it."""
    L, ux, uy, nx, ny = frame(P, Q)
    bm = K.bm(role)
    ends = []
    for t in (t0, t1):
        bx, by = P[0] + ux * t + nx * off, P[1] + uy * t + ny * off
        ends.append([bm.verts.new(PL.p(bx + nx * d, by + ny * d, z)) for d, z in prof])
    add_prism(bm, ends[0], ends[1])


# ------------------------------------------------------------------ the kremlin's walls and towers
A, B, C, D, E, F = (-37.4, -18.7), (-8.5, -39.1), (34.0, -25.5), (39.1, 18.7), (1.7, 40.8), (-34.0, 22.1)
LOOP = [A, B, C, D, E, F]                            # anticlockwise, so the right of each wall is outside
GATE = ((F[0] + A[0]) / 2, (F[1] + A[1]) / 2)
M1 = ((B[0] + C[0]) / 2, (B[1] + C[1]) / 2)
M2 = ((D[0] + E[0]) / 2, (D[1] + E[1]) / 2)
ZW, RT = 8.0, 6.0
for k, P in enumerate(LOOP):
    Q = LOOP[(k + 1) % len(LOOP)]
    L, ux, uy, nx, ny = frame(P, Q)
    along(P, Q, 0.0, 0.0, L, [(-3.0, -0.6), (3.0, -0.6), (2.3, ZW), (-2.3, ZW)], 'boulder')
    along(P, Q, 0.0, 0.0, L, [(-2.95, ZW - 0.35), (2.95, ZW - 0.35), (0.0, ZW + 2.7)], 'plank')
    m = max(2, int((L - 2 * RT - 4.0) / 6.5))
    for i in range(m):
        t = RT + 2.0 + (L - 2 * RT - 4.0) * (i + 0.5) / m
        for z in (5.0,):
            d = 3.0 - 0.7 * (z + 0.6) / (ZW + 0.6)
            K.opening('dark', P[0] + ux * t + nx * d, P[1] + uy * t + ny * d, z, 0.45, 0.75, nx, ny, 'rect', 0.7)
for k, (x, y) in enumerate((A, B, C, D, E)):         # the round towers
    lathe(f'slTower{k}', M['slBoulder'], [(RT * S, -0.6 * S), ((RT - 0.6) * S, 13.0 * S), (0.0, 13.0 * S)], PL.p(x, y, 0.0), segs=40)
    tower_roof(x, y, RT - 0.55, 12.6, f'slTent{k}')
    for z in (4.0, 9.0):
        r = RT - 0.6 * (z + 0.6) / 13.6
        for j in range(7):
            a = 2 * math.pi * (j + (0.5 if z > 5 else 0.0)) / 7
            K.opening('dark', x + r * math.cos(a), y + r * math.sin(a), z, 0.45, 0.75, math.cos(a), math.sin(a), 'rect', 0.7)
H0, H1, ZT = 6.2, 5.6, 14.0                          # the square towers: half-widths at foot and top, the top
for k, (x, y) in enumerate((F, GATE, M1, M2)):
    bm = K.bm('boulder')
    sq = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    add_prism(bm, [bm.verts.new(PL.p(x + H0 * a, y + H0 * b, -0.6)) for a, b in sq], [bm.verts.new(PL.p(x + H1 * a, y + H1 * b, ZT)) for a, b in sq])
    K.hip('plank', x - H1, y - H1, x + H1, y + H1, ZT - 0.3, 7.0, over=0.8)
    lookout(x, y, ZT + 6.0)
    for z in (4.0, 9.0):
        hz = H0 - (H0 - H1) * (z + 0.6) / (ZT + 0.6)
        for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (0.0, 1.0), (1.0, 0.0)):
            for u in ((-2.6, 2.6) if z > 5 else (0.0,)):
                K.opening('dark', x + nx * hz - ny * u, y + ny * hz + nx * u, z, 0.45, 0.75, nx, ny, 'rect', 0.7)
gx, gy = GATE                                        # the Holy Gate's arch, facing the bay
K.opening('dark', gx - 6.1, gy, -0.6, 3.6, 5.4, -1.0, 0.0, 'round', 1.0)
K.relief('trim', gx - 6.1, gy, -1.0, 0.0, -0.3, 0.25, [(u, z - 0.6) for u, z in Kit.arch_band(4.8, 6.2, 3.6, 5.4, 'round')])

# ------------------------------------------------------------------ the Transfiguration Cathedral on its gallery
GAL = [(-9.0, -9.0), (17.0, -9.0), (17.0, 13.0), (-9.0, 13.0)]
MAIN = [(-5.0, -5.0), (13.0, -5.0), (13.0, 9.0), (-5.0, 9.0)]
K.solid('white', GAL, -0.6, 7.0)
K.plinth('trim', GAL, h=0.8, out=0.2)
K.cornice('trim', GAL, 7.0, out=0.4, h=0.6)
skirt('plank', MAIN, 10.0, 4.5, 3.2)
for (x0, y0), (x1, y1) in zip(GAL, GAL[1:] + GAL[:1]):     # the gallery's arched windows
    L, _, _, nx, ny = frame((x0, y0), (x1, y1))
    n = int(L / 3.2)
    for i in range(n):
        t = (i + 0.5) / n
        K.window(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 2.0, 1.3, 3.2, nx, ny, shape='round', frame='trim', glass='glass', sill=False, bars=False, depth=0.3)
K.solid('white', MAIN, 6.5, 20.0)
K.cornice('trim', MAIN, 20.0, out=0.5, h=0.8)
K.string_course('trim', MAIN, 14.5, out=0.25)
for (x0, y0), (x1, y1) in zip(MAIN, MAIN[1:] + MAIN[:1]):
    L, _, _, nx, ny = frame((x0, y0), (x1, y1))
    K.pilasters(x0, y0, x1, y1, 4, 10.0, 19.2, w=0.8, out=0.25, role='trim')
    for i in range(3):
        t = (i + 0.5) / 3
        for z in (11.0, 15.6):
            K.window(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z, 0.9, 2.4, nx, ny, shape='round', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)
K.hip('plank', -5.0, -5.0, 13.0, 9.0, 19.9, 3.2, over=0.6)
for k, (cx, cy) in enumerate(((-3.0, -3.0), (11.0, -3.0), (11.0, 7.0), (-3.0, 7.0))):    # the corner chapels
    K.box('white', cx - 2.3, cy - 2.3, cx + 2.3, cy + 2.3, 18.0, 23.5)
    K.band('trim', [(cx - 2.3, cy - 2.3), (cx + 2.3, cy - 2.3), (cx + 2.3, cy + 2.3), (cx - 2.3, cy + 2.3)], 23.0, 23.5, 0.3)
    K.hip('plank', cx - 2.3, cy - 2.3, cx + 2.3, cy + 2.3, 23.4, 0.8, over=0.3)
    domed(cx, cy, 23.7, 26.6, 1.5, f'slChapel{k}', wins=4)
domed(4.0, 2.0, 22.4, 29.0, 3.2, 'slMain', wins=8)

# ------------------------------------------------------------------ the bell tower
BX, BY = -13.0, 21.0
for h, z0, z1 in ((4.2, -0.6, 15.0), (3.3, 15.0, 22.0)):
    out = [(BX - h, BY - h), (BX + h, BY - h), (BX + h, BY + h), (BX - h, BY + h)]
    K.solid('white', out, z0, z1)
    K.cornice('trim', out, z1, out=0.45, h=0.7)
    for (x0, y0), (x1, y1) in zip(out, out[1:] + out[:1]):
        L, _, _, nx, ny = frame((x0, y0), (x1, y1))
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        if z0 < 0:
            K.window(mx, my, 4.0, 1.0, 2.6, nx, ny, shape='round', frame='trim', glass='glass', bars=False, depth=0.3)
            K.window(mx, my, 9.5, 1.0, 2.6, nx, ny, shape='round', frame='trim', glass='glass', bars=False, depth=0.3)
        else:
            K.opening('dark', mx, my, 16.6, 2.4, 4.0, nx, ny, 'round', 0.5)
            K.relief('trim', mx, my, nx, ny, -0.2, 0.2, [(u, 16.6 + z) for u, z in Kit.arch_band(3.0, 4.4, 2.4, 4.0, 'round')])
domed(BX, BY, 22.0, 26.5, 2.4, 'slBell', wins=8)

# ------------------------------------------------------------------ the refectory and the Dormition Church
REF = [(-14.0, -25.0), (10.0, -25.0), (10.0, -16.0), (-14.0, -16.0)]
K.solid('white', REF, -0.6, 9.0)
K.plinth('trim', REF, h=0.8, out=0.2)
K.cornice('trim', REF, 9.0, out=0.4, h=0.6)
K.hip('plank', -14.0, -25.0, 10.0, -16.0, 8.9, 3.4, over=0.6)
for i in range(6):
    x = -12.0 + i * 4.0
    for z in (2.0, 5.4):
        K.window(x, -25.0, z, 1.0, 2.1, 0.0, -1.0, shape='round', frame='trim', glass='glass', bars=False, depth=0.3)
DOR = [(9.8, -26.0), (18.0, -26.0), (18.0, -15.0), (9.8, -15.0)]
K.solid('white', DOR, -0.6, 13.0)
K.plinth('trim', DOR, h=0.8, out=0.2)
K.cornice('trim', DOR, 13.0, out=0.45, h=0.7)
K.hip('plank', 9.8, -26.0, 18.0, -15.0, 12.9, 2.4, over=0.5)
for x in (12.0, 16.0):
    for z in (3.0, 8.0):
        K.window(x, -26.0, z, 1.0, 2.6, 0.0, -1.0, shape='round', frame='trim', glass='glass', bars=False, depth=0.3)
domed(13.9, -20.5, 14.6, 17.6, 1.8, 'slDorm', wins=6)

# ------------------------------------------------------------------ the Annunciation Church by the Holy Gate
ANN = [(-27.5, -2.5), (-20.0, -2.5), (-20.0, 6.0), (-27.5, 6.0)]
K.solid('white', ANN, -0.6, 10.0)
K.plinth('trim', ANN, h=0.8, out=0.2)
K.cornice('trim', ANN, 10.0, out=0.4, h=0.6)
K.hip('plank', -27.5, -2.5, -20.0, 6.0, 9.9, 1.6, over=0.5)
for y in (-0.4, 3.9):
    K.window(-27.5, y, 3.5, 0.9, 2.4, -1.0, 0.0, shape='round', frame='trim', glass='glass', bars=False, depth=0.3)
K.window(-23.75, -2.5, 3.5, 0.9, 2.4, 0.0, -1.0, shape='round', frame='trim', glass='glass', bars=False, depth=0.3)
domed(-23.75, 1.75, 11.2, 14.2, 1.6, 'slAnn', wins=6)

# ------------------------------------------------------------------ the ranges of monks' cells along the east and north walls
for P, Q in ((C, D), (D, E)):
    L, ux, uy, nx, ny = frame(P, Q)
    off = -10.5
    along(P, Q, off, 9.0, L - 9.0, [(-4.0, -0.6), (4.0, -0.6), (4.0, 7.5), (-4.0, 7.5)], 'white')
    along(P, Q, off, 8.6, L - 8.6, [(-4.6, 7.2), (4.6, 7.2), (0.0, 10.4)], 'plank')
    along(P, Q, off, 9.0, L - 9.0, [(-4.25, 7.0), (4.25, 7.0), (4.25, 7.5), (-4.25, 7.5)], 'trim')
    n = int((L - 18.0) / 3.4)
    for i in range(n):
        t = 9.0 + (L - 18.0) * (i + 0.5) / n
        bx, by = P[0] + ux * t + nx * (off - 4.0), P[1] + uy * t + ny * (off - 4.0)
        for z in (1.6, 4.6):
            K.window(bx, by, z, 0.9, 1.7, -nx, -ny, frame='trim', glass='glass', depth=0.25)

# ------------------------------------------------------------------ the pier, the boats
BN = (-0.997, 0.083)                                 # out into the bay, square to the west wall
ANG = math.atan2(BN[1], BN[0])
P0 = (gx + BN[0] * 10.0, gy + BN[1] * 10.0)
for k in range(5):                                   # its posts
    t = 1.5 + k * 1.9
    for s in (-1, 1):
        px, py = P0[0] + BN[0] * t - BN[1] * s * 1.3, P0[1] + BN[1] * t + BN[0] * s * 1.3
        K.box('wood', px - 0.15, py - 0.15, px + 0.15, py + 0.15, LEVEL - 1.0, 0.5)
K.turned_box('wood', P0[0] + BN[0] * 5.0, P0[1] + BN[1] * 5.0, 10.0, 3.0, 0.5, 0.8, ANG)


def hull(x, y, a, length, width, depth, name, cabin=False):
    """A boat's hull, pointed at both ends, its sheer rising to bow and stern, a blue band under the
    gunwale, sitting in the water."""
    c, s_ = math.cos(a), math.sin(a)
    rings, band = [], []
    for i in range(11):
        t = -0.96 + 1.92 * i / 10
        w = width / 2 * (1 - t * t) ** 0.55
        top = LEVEL + 0.45 + 0.35 * t * t
        u = t * length / 2
        sec = [(-w, top), (-0.9 * w, top - 0.55 * depth), (-0.55 * w, top - 0.9 * depth), (0.0, top - depth), (0.55 * w, top - 0.9 * depth), (0.9 * w, top - 0.55 * depth), (w, top)]
        rings.append([PL.p(x + c * u - s_ * v, y + s_ * u + c * v, z) for v, z in sec])
        wb = w + 0.03
        band.append([PL.p(x + c * u - s_ * v, y + s_ * u + c * v, z) for v, z in ((-wb, top - 0.12), (-wb * 0.98, top - 0.3), (wb * 0.98, top - 0.3), (wb, top - 0.12))])
    loft(name, M['slHull'], rings, cap=True, smooth=False)
    loft(name + 'Band', M['slHullBlue'], band, cap=True, smooth=False)
    if cabin:
        K.turned_box('wood', x - c * length * 0.08, y - s_ * length * 0.08, length * 0.32, width * 0.55, LEVEL + 0.5, LEVEL + 2.2, a)
        K.turned_box('plank', x - c * length * 0.08, y - s_ * length * 0.08, length * 0.38, width * 0.65, LEVEL + 2.2, LEVEL + 2.45, a)


SIDE = (-BN[1], BN[0])
hull(P0[0] + BN[0] * 6.5 + SIDE[0] * 3.6, P0[1] + BN[1] * 6.5 + SIDE[1] * 3.6, ANG, 8.0, 2.6, 1.0, 'slBoat0', cabin=True)
hull(P0[0] + BN[0] * 6.0 - SIDE[0] * 3.2, P0[1] + BN[1] * 6.0 - SIDE[1] * 3.2, ANG + 0.1, 5.0, 1.6, 0.6, 'slBoat1')
hull(gx + BN[0] * 17.0 - SIDE[0] * 10.0, gy + BN[1] * 17.0 - SIDE[1] * 10.0, ANG + 0.9, 4.6, 1.5, 0.6, 'slBoat2')

# ------------------------------------------------------------------ woods of pine and birch, people
INSIDE = offset_outline(LOOP, 9.0)


def in_poly(xm, ym, poly):
    inside = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > ym) != (by > ym) and xm < ax + (ym - ay) * (bx - ax) / (by - ay):
            inside = not inside
    return inside


def keep_clear(x, y, r):
    xm, ym = to_m(x, y)
    return in_poly(xm, ym, INSIDE) or shore_d(xm, ym) > -5.0 - r / S


for k, area in enumerate(([(40.0, -50.0), (62.0, -50.0), (62.0, -8.0), (44.0, -8.0)], [(-30.0, -62.0), (14.0, -62.0), (14.0, -47.0), (-30.0, -47.0)],
                          [(-48.0, 36.0), (-14.0, 36.0), (-14.0, 62.0), (-48.0, 62.0)])):
    wood(land, [PL.xy(x, y) for x, y in area], kind='mixed', size=0.045, cap=70, seed=23 + k, avoid=keep_clear, gaps=0.15, density=1.3)
SPOTS = [(-44.6, 4.0), (-45.0, 7.0), (-44.2, -4.0), (-40.0, 12.0), (-30.0, -9.0), (-16.0, -6.0), (-15.0, -10.5), (2.0, -13.0), (20.0, -6.0), (-6.0, 17.0), (24.0, 4.0),
         (-44.0, -32.0), (-12.0, -12.0)]
K.people(SPOTS, PL.people_scale(exaggerate=1.5), seed=1436)

K.build({'boulder': M['slBoulder'], 'plank': M['slPlank'], 'white': M['slWhite'], 'trim': M['slTrim'], 'dark': M['slDark'], 'glass': M['window'],
         'wood': M['slWood'], 'iron': M['iron']})

R = Matrix.Rotation(math.radians(30.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('solovetsky')
