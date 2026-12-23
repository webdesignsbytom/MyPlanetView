# The Sacred Ensembles of the Hoysalas, India, in the high-quality look (hq.py, parts.py, scenery.py):
# the twin Hoysaleswara temple at Halebidu, 12th century. Two temples side by side, joined by a passage,
# each a pillared hall on a staggered square plan and a star-shaped shrine behind it, all of grey-green
# soapstone carved in bands (elephants, lions, scrolls, horsemen, stories) under a row of gods in their
# niches, pierced screens, and a deep sloping eave under the flat roofs their towers once stood on; the
# whole on a broad platform following the temple's many corners, its steps and little shrines at the east
# doors; before each temple the open pavilion of its great Nandi bull; the lawns, paths, clipped hedges and
# flower beds of the temple garden, trees and palms round it.
# Run: blender -b --factory-startup -P hoysala-temples.py -- hoysala-temples-1024.png 1024 hoysala-temples.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
rng = random.Random(1121)


class HPlan(Plan):
    """A Plan in metres from the tile's centre; set() puts a frame (centre, turn, floor) in place."""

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


PL = HPlan(0.034)
S = PL.S
K = Kit(PL)


def nz(x, y, f=1.0, s=0.43):
    return mnoise.noise(Vector((x * f, y * f, s)))


TA = -math.pi / 4                                         # the frame whose x runs across the picture, -y toward the camera
BA = TA + math.radians(10.0)                              # the temple's: its east fronts toward the camera, turned a little
CB, SB = math.cos(BA), math.sin(BA)
OV = 0.09                                                 # the temple's centre, set a little back (tile units)
CXm, CYm = -OV * math.sin(TA) / S, OV * math.cos(TA) / S


def T(x, y):
    """The temple's frame (metres) to tile units."""
    return (CXm + x * CB - y * SB) * S, (CYm + x * SB + y * CB) * S


def F(x, y):
    """Tile units to the temple's frame (metres)."""
    X, Y = x / S - CXm, y / S - CYm
    return X * CB + Y * SB, -X * SB + Y * CB


TX = (-16.0, 16.0)                                        # the two temples' centres, along x
NY = -28.5                                                # the Nandi pavilions
NW = 6.0                                                  # their half width
QY = -38.6                                                # the path across the garden, before them
FOOT = []                                                 # (x0, y0, x1, y1) in the frame, kept clear of trees and drifts


def in_foot(x, y, m):
    for x0, y0, x1, y1 in FOOT:
        if x0 - m < x < x1 + m and y0 - m < y < y1 + m:
            return True
    return False


def path_f(x, y):
    """The garden's paths: up to each Nandi pavilion and on to the temple's steps, and one across."""
    for tx in TX:
        if abs(x - tx) < 1.7 and y < -17.6:
            return True
    return abs(y - QY) < 1.4 and abs(x) < 50.0


class Garden:
    """Gravel paths fading before the rim; the rest lawn."""
    order = 0

    def __init__(self, land):
        self.i_gravel = land.mat(material('hyGravel', '#cdbf9e', 0.95, vary='#c3b593', vary_scale=60.0, bump=0.3, bump_scale=600.0))

    def shape(self, x, y, z):
        return z

    def path(self, x, y):
        if math.hypot(x, y) > 1.3 + 0.05 * nz(x, y, 9.0):
            return False
        return path_f(*F(x, y))

    def pick(self, z, nzv, x, y):
        return self.i_gravel if self.path(x, y) else None

    def clear(self, x, y, r):
        fx, fy = F(x, y)
        return not (self.path(x, y) or in_foot(fx, fy, r / S))

    def dress(self):
        pass


land = Land(base=lambda x, y: 0.0010 * nz(x, y, 1.3) + 0.0005 * nz(x, y, 6.0), grass=('#7fa24a', '#89ab52'), earth='#7fa24a', cut='#7fa24a')
GARDEN = Garden(land)
land.add(GARDEN)


def gz(X, Y):
    return land.z(X * S, Y * S) / S


ZC = gz(CXm, CYm)
PL.set(CXm, CYm, BA, ZC)


# ------------------------------------------------------------------ outlines: the staggered square of a hall, the star of a shrine
def stepped_diamond(cx, cy, H, k=4, tip=2.6):
    d = (H - tip / 2) / k
    edge = [(tip / 2, -H)]
    x, y = tip / 2, -H
    for i in range(k):
        y += d
        edge.append((x, y))
        x += d
        edge.append((x, y))
    pts = []
    for r in range(4):
        for ex, ey in edge:
            for _ in range(r):
                ex, ey = -ey, ex
            pts.append((cx + ex, cy + ey))
    return pts


def star(cx, cy, R, r, n=16):
    pts = []
    for i in range(n):
        for rad, off in ((R, 0.0), (r, 0.5)):
            a = -math.pi / 2 + 2 * math.pi * (i + off) / n
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    return pts


VZ = 1.2                                                  # the walls drawn a little taller than they are
FRIEZE = ((0.0, 0.35, 0.28), (0.35, 0.62, 0.08), (0.62, 0.98, 0.22), (0.98, 1.22, 0.06),
          (1.22, 1.58, 0.2), (1.58, 1.82, 0.06), (1.82, 2.16, 0.18), (2.16, 2.42, 0.1))
ZB = 1.7                                                  # the walls stand on the platform here


def walls(outline, top, screens):
    """A wall of the temple: the carved bands, the gods in their niches, the screens (or a second row of
    niches on a shrine), the deep sloping eave."""
    K.solid('wall', outline, ZB - 0.6, ZB + top)
    for a, b, out in FRIEZE:
        K.band('frieze', outline, ZB + a * VZ, ZB + b * VZ, out)
    K.band('wall', outline, ZB + 4.55 * VZ, ZB + 4.85 * VZ, 0.4)
    n = len(outline)
    for i in range(n):
        (x0, y0), (x1, y1) = outline[i], outline[(i + 1) % n]
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 1.1:
            continue
        m = max(1, int(L / 1.5))
        K.row('niche', x0, y0, x1, y1, m, ZB + 2.65 * VZ, 0.8, 1.75 * VZ, 'round', 0.24)
        if screens:
            K.row('screen', x0, y0, x1, y1, m, ZB + 5.15 * VZ, 1.0, 1.45 * VZ, 'rect', 0.24)
        else:
            K.row('niche', x0, y0, x1, y1, m, ZB + 5.15 * VZ, 0.7, 1.45 * VZ, 'round', 0.24)
    K.band('wall', outline, ZB + top - 0.75, ZB + top - 0.35, 1.45)
    K.band('wall', outline, ZB + top - 0.35, ZB + top, 0.7)


TOP_H, TOP_S = 7.2 * VZ, 7.7 * VZ
for i, tx in enumerate(TX):
    # the platform, its corners following the temple's, a moulding along its top and foot
    for j, (outline, h) in enumerate(((stepped_diamond(tx, 0.0, 17.5, 4, 3.4), 1.5 + 0.03 * i), (star(tx, 19.0, 11.6, 10.0), 1.57 + 0.04 * i))):
        dz = 0.013 * (2 * i + j)                           # every piece's mouldings at their own height, so none lies on another's
        K.solid('plat', outline, -0.5, h)
        K.band('platDark', outline, -0.2, 0.3 + dz, 0.3)
        K.band('platDark', outline, 0.62 + dz, 0.82 + dz, 0.14)
        K.band('plat', outline, h - 0.34, h - 0.09, 0.3)
    ha = 1.5 + 0.03 * i + 0.02
    K.box('plat', tx - 4.4, -17.6, tx + 4.4, -12.0, -0.5, ha)                    # the apron before the east door
    apron = [(tx - 4.4, -17.6), (tx + 4.4, -17.6), (tx + 4.4, -12.0), (tx - 4.4, -12.0)]
    K.band('platDark', apron, -0.2, 0.37, 0.3)
    K.band('plat', apron, ha - 0.33, ha - 0.1, 0.3)
    for a, za, zb_ in ((-21.6, -0.5, 0.5), (-20.1, 0.5, 1.0), (-18.6, 1.0, 1.45)):   # the east steps
        K.box('plat', tx - 3.2, a, tx + 3.2, -17.6, za, zb_)
    # the hall, the vestibule, the shrine
    hall = stepped_diamond(tx, 0.0, 13.0)
    walls(hall, TOP_H, True)
    shrine = star(tx, 19.0, 8.0, 6.8)
    walls(shrine, TOP_S, False)
    K.box('wall', tx - 4.2, 8.0, tx + 4.2, 12.6, ZB - 0.6, ZB + 6.6 * VZ)
    vest = [(tx - 4.2, 8.0), (tx + 4.2, 8.0), (tx + 4.2, 12.6), (tx - 4.2, 12.6)]
    for a, b, out in FRIEZE:
        K.band('frieze', vest, ZB + a * VZ + 0.024, ZB + b * VZ + 0.024, out)
    K.band('wall', vest, ZB + 6.6 * VZ - 0.5, ZB + 6.6 * VZ, 1.2)
    # the flat roofs, stepping in
    K.solid('roof', stepped_diamond(tx, 0.0, 12.1), ZB + TOP_H - 0.2, ZB + TOP_H + 0.45)
    K.solid('roof', stepped_diamond(tx, 0.0, 10.2), ZB + TOP_H + 0.45, ZB + TOP_H + 0.9)
    K.solid('roof', star(tx, 19.0, 7.1, 5.9), ZB + TOP_S - 0.2, ZB + TOP_S + 0.5)
    K.solid('roof', star(tx, 19.0, 5.2, 4.3), ZB + TOP_S + 0.5, ZB + TOP_S + 1.1)
    K.box('roof', tx - 3.4, 8.4, tx + 3.4, 12.2, ZB + 6.6 * VZ - 0.2, ZB + 6.6 * VZ + 0.4)
    # the east porch and its door, a little shrine either side of the steps
    K.box('wall', tx - 3.4, -16.6, tx + 3.4, -11.0, ZB - 0.6, ZB + 5.4 * VZ)
    porch = [(tx - 3.4, -16.6), (tx + 3.4, -16.6), (tx + 3.4, -11.0), (tx - 3.4, -11.0)]
    for a, b, out in FRIEZE[:4]:
        K.band('frieze', porch, ZB + a * VZ + 0.012, ZB + b * VZ + 0.012, out)
    K.band('wall', porch, ZB + 5.4 * VZ - 0.45, ZB + 5.4 * VZ, 1.2)
    K.box('roof', tx - 2.8, -16.0, tx + 2.8, -11.6, ZB + 5.4 * VZ - 0.2, ZB + 5.4 * VZ + 0.4)
    K.opening('dark', tx, -16.6, ZB, 2.2, 3.8 * VZ, 0.0, -1.0, 'rect', 0.3)
    for sx in (-1.0, 1.0):                                 # on the ground either side of the steps
        x0 = tx + sx * 4.4
        K.box('wall', x0 - 0.9, -20.6, x0 + 0.9, -18.8, -0.2, 3.4)
        K.band('wall', [(x0 - 0.9, -20.6), (x0 + 0.9, -20.6), (x0 + 0.9, -18.8), (x0 - 0.9, -18.8)], 3.0, 3.4, 0.3)
        K.hip('roof', x0 - 1.0, -20.7, x0 + 1.0, -18.7, 3.4, 1.5, over=0.1)
    FOOT.append((tx - 18.5, -22.0, tx + 18.5, 31.0))

# the passage joining the two halls
PASS = [(-3.8, -3.2), (3.8, -3.2), (3.8, 3.2), (-3.8, 3.2)]
K.box('wall', -3.8, -3.2, 3.8, 3.2, ZB - 0.6, ZB + 6.0 * VZ)
K.band('wall', PASS, ZB + 6.0 * VZ - 0.45, ZB + 6.0 * VZ, 1.0)
K.box('roof', -3.2, -2.6, 3.2, 2.6, ZB + 6.0 * VZ - 0.2, ZB + 6.0 * VZ + 0.4)
for a, b, out in FRIEZE[:4]:
    K.band('frieze', PASS, ZB + a * VZ + 0.036, ZB + b * VZ + 0.036, out)


# ------------------------------------------------------------------ the Nandi pavilions, each bull facing its temple
def pillar(x, y, z0, h):
    K.box('wall', x - 0.55, y - 0.55, x + 0.55, y + 0.55, z0, z0 + 0.5)
    ring = lambda r: [(x + r * math.cos(2 * math.pi * k / 12), y + r * math.sin(2 * math.pi * k / 12)) for k in range(12)]
    K.solid('wall', ring(0.38), z0 + 0.5, z0 + h - 0.5)
    for zr in (0.3, 0.55, 0.78):
        K.solid('wall', ring(0.5), z0 + h * zr, z0 + h * zr + 0.25)
    K.box('wall', x - 0.6, y - 0.6, x + 0.6, y + 0.6, z0 + h - 0.5, z0 + h)


for i, tx in enumerate(TX):
    hw = NW
    K.box('plat', tx - hw, NY - hw, tx + hw, NY + hw, -0.5, 1.3)
    sq = [(tx - hw, NY - hw), (tx + hw, NY - hw), (tx + hw, NY + hw), (tx - hw, NY + hw)]
    K.band('platDark', sq, -0.2, 0.3, 0.3)
    K.band('plat', sq, 1.0, 1.28, 0.25)
    e = hw - 1.4
    for px in (-e, -e / 3, e / 3, e):
        for py in (-e, -e / 3, e / 3, e):
            if abs(px) < e - 0.1 and abs(py) < e - 0.1:
                continue
            pillar(tx + px, NY + py, 1.3, 4.6)
    K.box('wall', tx - e - 0.8, NY - e - 0.8, tx + e + 0.8, NY + e + 0.8, 5.9, 6.5)
    roof_sq = [(tx - e - 0.8, NY - e - 0.8), (tx + e + 0.8, NY - e - 0.8), (tx + e + 0.8, NY + e + 0.8), (tx - e - 0.8, NY + e + 0.8)]
    K.band('wall', roof_sq, 5.5, 5.9, 1.1)
    K.box('roof', tx - e + 0.4, NY - e + 0.4, tx + e - 0.4, NY + e - 0.4, 6.5, 7.0)
    K.box('plat', tx - 1.5, NY - 3.0, tx + 1.5, NY + 3.0, 1.2, 1.9)                 # the bull's plinth, and the bull
    for by, bz, br, sq_ in ((-2.0, 1.15, 1.25, 0.85), (-0.7, 1.25, 1.35, 0.85), (0.6, 1.6, 1.1, 0.9), (1.7, 1.95, 0.72, 1.0), (2.2, 1.55, 0.45, 1.0)):
        K.blob('nandi', tx, NY + by, 1.9 + bz, br, sq_)
    for sx in (-1.0, 1.0):
        K.blob('nandi', tx + sx * 1.0, NY + 0.9, 1.9 + 0.4, 0.55, 0.6)
    FOOT.append((tx - hw - 0.5, NY - hw - 0.5, tx + hw + 0.5, NY + hw + 0.5))


# ------------------------------------------------------------------ the garden: clipped hedges along the paths, flower beds, round topiary
def hedge(x0, y0, x1, y1, h=1.0, t=0.8):
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(L / 3.0))
    for k in range(n):
        a, b = k / n, (k + 1) / n
        xa, ya, xb, yb = x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b
        if max(math.hypot(*T(xa, ya)), math.hypot(*T(xb, yb))) > 1.38 or in_foot((xa + xb) / 2, (ya + yb) / 2, 0.3):
            continue
        K.turned_box('hedge', (xa + xb) / 2, (ya + yb) / 2, L / n + 0.15, t, -0.2, h, math.atan2(yb - ya, xb - xa))


def bed(x0, y0, x1, y1, role):
    x0, x1 = min(x0, x1), max(x0, x1)
    if max(math.hypot(*T(x, y)) for x in (x0, x1) for y in (y0, y1)) > 1.36:
        return
    K.box('hedge', x0, y0, x1, y1, -0.2, 0.55)
    K.box(role, x0 + 0.5, y0 + 0.5, x1 - 0.5, y1 - 0.5, 0.0, 0.8)
    FOOT.append((x0, y0, x1, y1))


for tx in TX:
    for sx in (-1.0, 1.0):                                                     # along the paths to the pavilions
        hedge(tx + sx * 2.4, -48.0, tx + sx * 2.4, QY - 1.8)
        hedge(tx + sx * 2.4, QY + 1.8, tx + sx * 2.4, NY - NW - 0.6)
for sy in (-1.0, 1.0):                                                         # along the path across
    for x0, x1 in ((-50.0, -18.6), (-13.4, 13.4), (18.6, 50.0)):
        hedge(x0, QY + sy * 1.8, x1, QY + sy * 1.8)
for sx in (-1.0, 1.0):                                                         # flower beds between the pavilions, and before the passage
    bed(sx * 2.2, -34.0, sx * 8.0, -28.6, 'flowerY')
    bed(sx * 2.2, -27.2, sx * 8.0, -23.0, 'flowerW')
    bed(sx * 3.8, -21.2, sx * 11.0, -18.6, 'flowerY')
for x, y in ((-8.8, -35.3), (-1.1, -35.3), (1.1, -35.3), (8.8, -35.3)):           # round clipped bushes before them
    if math.hypot(*T(x, y)) < 1.36:
        K.blob('topiary', x, y, 1.0, 1.0, 1.0)
        FOOT.append((x - 1.1, y - 1.1, x + 1.1, y + 1.1))

land.build()

# ------------------------------------------------------------------ the people, on the paths and the platform
SC = PL.people_scale(exaggerate=1.5)
spots = []
for tx in TX:
    for k in range(3):
        spots.append((tx + rng.uniform(-0.8, 0.8), rng.uniform(-42.0, -38.5), 0.0))
        spots.append((tx + rng.uniform(-0.8, 0.8), rng.uniform(-24.0, -22.0), 0.0))
    for k in range(3):
        spots.append((tx + rng.uniform(-3.0, 3.0), rng.uniform(-16.8, -15.6), 1.5))
for k in range(4):
    spots.append((rng.uniform(-30.0, 30.0), -23.2 + rng.uniform(-0.6, 0.6), 0.0))
pts = []
for x, y, z in spots:
    X, Y = T(x, y)
    if math.hypot(X, Y) < 1.3:
        pts.append((X / S, Y / S, gz(X / S, Y / S) + z))
PL.set()
K.people(pts, SC, seed=23)
PL.set(CXm, CYm, BA, ZC)

# ------------------------------------------------------------------ the palms and the trees round the garden
placed = []
for k in range(36):                                                            # a few palms round the garden, where there's room
    t = 2 * math.pi * k / 36 + 0.3
    X, Y = 1.2 * math.cos(t), 1.2 * math.sin(t)
    fx, fy = F(X, Y)
    if len(placed) >= 6 or in_foot(fx, fy, 3.5) or path_f(fx, fy) or any(math.hypot(X - px, Y - py) < 0.55 for px, py in placed):
        continue
    placed.append((X, Y))
    K.palm(fx, fy, 10.0 + rng.uniform(-1.0, 1.5), z=gz(X / S, Y / S) - ZC, name=f'palm{k}')
    FOOT.append((fx - 2.5, fy - 2.5, fx + 2.5, fy + 2.5))
print('HOYSALA palms', len(placed))


def round_garden(x, y):
    """Clumps of trees in the corners left round the temple and its garden, broken up so they never ring the tile."""
    return 5.0 * (math.hypot(x, y) - 1.0) + 1.1 * nz(x, y, 2.6, 4.4) - 0.25


wood(land, round_garden, kind='broadleaf', size=0.055, density=2.2, cap=220, seed=29, gaps=0.08, colours=('#3f6a2c', '#4b7532', '#5a8238'),
     avoid=lambda x, y, r: in_foot(*F(x, y), r / S + 0.5))


def keep_off(x, y, r):
    return GARDEN.path(x, y) or in_foot(*F(x, y), r / S + 0.3)


grass_drifts(land, None, size=0.026, density=1.4, cap=380, seed=31, colours=('#6f9a42', '#7fa44c', '#66903d'), avoid=keep_off)

MATS = {'wall': cavity(material('hyStone', '#8f8a7d', 0.85, vary='#857f71', vary_scale=40.0, bump=0.7, bump_scale=900.0), 0.03, 0.55),
        'frieze': cavity(material('hyFrieze', '#8a8478', 0.88, vary='#7f796c', vary_scale=60.0, bump=1.0, bump_scale=1400.0), 0.03, 0.5),
        'niche': material('hyNiche', '#5f5b52', 0.9, bump=0.8, bump_scale=900.0),
        'screen': material('hyScreen', '#3c3934', 0.9),
        'roof': material('hyRoof', '#a39d90', 0.9, vary='#9a9488', vary_scale=40.0, bump=0.3, bump_scale=500.0),
        'plat': material('hyPlat', '#aaa395', 0.9, vary='#a0998b', vary_scale=40.0, bump=0.3, bump_scale=500.0),
        'platDark': material('hyPlatDark', '#8f897c', 0.9),
        'dark': material('hyDark', '#2c2a26', 0.9),
        'nandi': material('hyNandi', '#3d3b36', 0.35, coat=0.3),
        'hedge': material('hyHedge', '#46702f', 0.9, vary='#3e662a', vary_scale=40.0, bump=0.6, bump_scale=500.0),
        'topiary': material('hyTopiary', '#4f7a33', 0.9, vary='#47712e', vary_scale=40.0),
        'flowerY': material('hyMarigold', '#e0b83e', 0.85, vary='#d6a836', vary_scale=60.0, bump=0.8, bump_scale=700.0),
        'flowerW': material('hyJasmine', '#ece6cf', 0.85, vary='#e1dbc2', vary_scale=60.0, bump=0.8, bump_scale=700.0),
        'palm': material('hyPalm', '#4d7a30', 0.85, vary='#44702b', vary_scale=30.0)}
K.build(MATS)
render('hoysala-temples')
