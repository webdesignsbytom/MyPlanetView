# The Sacred Ensembles of the Hoysalas, India, in the high-quality look (hq.py, parts.py, scenery.py): the
# Keshava temple at Somanathapura, 1268, the one of the three whose towers still stand. Three shrines round
# one pillared hall, each a sixteen-pointed star in plan, carved in bands (elephants, horsemen, scrolls,
# stories, beasts, swans) under a row of gods in their niches and a deep sloping eave, and above it a tower
# of star-shaped tiers, each with its own little eave and shrines, under a bell-shaped cap and finial; a
# nose of the tower reaching out over each shrine's vestibule toward the hall; the east porch and its door.
# All of grey soapstone, on a broad platform whose corners follow the temple's star; a paved walk round
# it, the courtyard's lawn, a few trees.
# Run: blender -b --factory-startup -P hoysala-temples.py -- hoysala-temples-1024.png 1024 hoysala-temples.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
rng = random.Random(1268)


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


PL = HPlan(0.068)
S = PL.S
K = Kit(PL)


def nz(x, y, f=1.0, s=0.43):
    return mnoise.noise(Vector((x * f, y * f, s)))


TA = -math.pi / 4                                         # the frame whose x runs across the picture, -y toward the camera
BA = TA + math.radians(8.0)                               # the temple's: its east porch toward the camera, turned a little
CB, SB = math.cos(BA), math.sin(BA)


def T(x, y):
    """The temple's frame (metres) to tile units."""
    return (x * CB - y * SB) * S, (x * SB + y * CB) * S


def F(x, y):
    """Tile units to the temple's frame (metres)."""
    X, Y = x / S, y / S
    return X * CB + Y * SB, -X * SB + Y * CB


# ------------------------------------------------------------------ outlines
def star(cx, cy, R, r, n=16):
    pts = []
    for i in range(n):
        for rad, off in ((R, 0.0), (r, 0.5)):
            a = -math.pi / 2 + 2 * math.pi * (i + off) / n
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    return pts


def notched(cx, cy, h, step):
    """A square with each corner stepped in once."""
    q = [(h, h - step), (h - step, h - step), (h - step, h)]
    pts = []
    for r in range(4):
        for x, y in q:
            for _ in range(r):
                x, y = -y, x
            pts.append((cx + x, cy + y))
    return pts


def box_pts(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


SH = ((0.0, 11.5), (-11.5, 0.0), (11.5, 0.0))            # the three shrines: west (behind), north, south
SR, Sr = 4.6, 3.9                                         # a shrine's star

# ------------------------------------------------------------------ the platform: one outline following every piece's corners
PIECES = [notched(0.0, 0.0, 8.4, 1.6), box_pts(-5.4, -12.0, 5.4, -4.0)] + [star(cx, cy, SR + 2.8, Sr + 2.8) for cx, cy in SH]


def ray(theta, poly):
    dx, dy = math.cos(theta), math.sin(theta)
    best = 0.0
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        ex, ey = bx - ax, by - ay
        den = dx * ey - dy * ex
        if abs(den) < 1e-12:
            continue
        t = (ax * ey - ay * ex) / den
        u = (ax * dy - ay * dx) / den
        if t > 0.0 and -1e-9 <= u <= 1.0 + 1e-9:
            best = max(best, t)
    return best


NA = 720
RP = [max(ray(2 * math.pi * k / NA, pc) for pc in PIECES) for k in range(NA)]
PLAT = [(RP[k] * math.cos(2 * math.pi * k / NA), RP[k] * math.sin(2 * math.pi * k / NA)) for k in range(NA)]
PH = 1.2


def plat_r(fx, fy):
    k = int(round(math.atan2(fy, fx) / (2 * math.pi) * NA)) % NA
    return RP[k]


print('HOYSALA platform reach (tile units)', round(max(math.hypot(*T(x, y)) for x, y in PLAT), 3))


def walk_f(fx, fy):
    """The paved walk round the platform's foot, and the path from the east steps."""
    d = math.hypot(fx, fy) - plat_r(fx, fy)
    if -0.5 < d < 1.3:
        return True
    return abs(fx) < 2.2 and fy < -12.0


class Court:
    """The courtyard: the paved walk and path (fading before the rim), the lawn."""
    order = 0

    def __init__(self, land):
        self.i_pave = land.mat(material('hyPave', '#c4b493', 0.9, vary='#b9a988', vary_scale=50.0, bump=0.4, bump_scale=300.0))

    def shape(self, x, y, z):
        return z

    def walk(self, x, y):
        if math.hypot(x, y) > 1.36 + 0.04 * nz(x, y, 9.0):
            return False
        return walk_f(*F(x, y))

    def pick(self, z, nzv, x, y):
        return self.i_pave if self.walk(x, y) else None

    def clear(self, x, y, r):
        fx, fy = F(x, y)
        return not (self.walk(x, y) or math.hypot(fx, fy) - r / S < plat_r(fx, fy) + 0.5)

    def dress(self):
        pass


MATS = {'wall': cavity(material('hyStone', '#9a9486', 0.85, vary='#8f897b', vary_scale=40.0, bump=0.7, bump_scale=900.0), 0.03, 0.55),
        'frieze': cavity(material('hyFrieze', '#958f81', 0.88, vary='#8a8476', vary_scale=60.0, bump=1.0, bump_scale=1400.0), 0.03, 0.5),
        'niche': material('hyNiche', '#5f5b52', 0.9, bump=0.8, bump_scale=900.0),
        'roof': material('hyRoof', '#857f73', 0.9, vary='#7d786c', vary_scale=40.0, bump=0.3, bump_scale=500.0),
        'plat': material('hyPlat', '#aaa395', 0.9, vary='#a0998b', vary_scale=40.0, bump=0.3, bump_scale=500.0),
        'platDark': material('hyPlatDark', '#8f897c', 0.9),
        'dark': material('hyDark', '#2c2a26', 0.9)}

land = Land(base=lambda x, y: 0.0008 * nz(x, y, 1.3) + 0.0004 * nz(x, y, 6.0), grass=('#7fa24a', '#89ab52'), earth='#7fa24a', cut='#7fa24a')
COURT = Court(land)
land.add(COURT)
ZC = land.z(0.0, 0.0) / S
PL.set(0.0, 0.0, BA, ZC)

K.solid('plat', PLAT, -0.5, PH)
K.band('platDark', PLAT, -0.2, 0.3, 0.25)
K.band('platDark', PLAT, 0.55, 0.72, 0.12)
K.band('plat', PLAT, PH - 0.34, PH - 0.08, 0.28)
for y0, z0, z1 in ((-14.4, -0.5, 0.4), (-13.6, 0.4, 0.8), (-12.8, 0.8, 1.15)):     # the east steps
    K.box('plat', -2.4, y0, 2.4, -11.7, z0, z1)

# ------------------------------------------------------------------ the walls: carved bands, gods in niches, eaves
VZ = 1.1
ZB = PH + 0.05
FRIEZE = ((0.0, 0.3, 0.22), (0.3, 0.5, 0.06), (0.5, 0.78, 0.18), (0.78, 0.98, 0.05), (0.98, 1.26, 0.16), (1.26, 1.6, 0.1))


def walls(outline, top, dz, gods=True, upper=True, every=1.0):
    """A wall: the carved bands, the gods in their niches under a little eave, the upper wall's small
    shrines, the deep sloping eave at `top` (dz keeps each piece's mouldings off its neighbours')."""
    K.solid('wall', outline, ZB - 0.6, ZB + top)
    for a, b, out in FRIEZE:
        K.band('frieze', outline, ZB + a * VZ + dz, ZB + b * VZ + dz, out)
    K.band('wall', outline, ZB + 3.4 * VZ + dz, ZB + 3.6 * VZ + dz, 0.3)
    n = len(outline)
    for i in range(n):
        (x0, y0), (x1, y1) = outline[i], outline[(i + 1) % n]
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 0.8:
            continue
        m = max(1, int(L / every))
        if gods:
            K.row('niche', x0, y0, x1, y1, m, ZB + 1.75 * VZ, 0.5, 1.5 * VZ, 'round', 0.2)
        if upper and top > 4.0 * VZ:
            K.row('niche', x0, y0, x1, y1, m, ZB + 3.75 * VZ, 0.36, 0.7 * VZ, 'round', 0.2)
    K.band('wall', outline, ZB + top - 0.5 + dz, ZB + top - 0.22 + dz, 0.95)
    K.band('wall', outline, ZB + top - 0.22 + dz, ZB + top, 0.45)


TOP_S = 5.0 * VZ                                          # the shrines' eave
TOP_H = 4.3 * VZ                                          # the hall's
T0 = ZB + TOP_S

walls(notched(0.0, 0.0, 5.4, 1.0), TOP_H, 0.0, every=1.3)                       # the hall
K.solid('roof', notched(0.0, 0.0, 4.9, 0.9), ZB + TOP_H - 0.2, ZB + TOP_H + 0.4)
K.box('roof', -2.6, -2.6, 2.6, 2.6, ZB + TOP_H + 0.4, ZB + TOP_H + 0.9)
walls(box_pts(-3.0, -8.6, 3.0, -4.6), 3.6 * VZ, 0.012, gods=False, upper=False)   # the east porch, its door
K.box('roof', -2.6, -8.2, 2.6, -5.0, ZB + 3.6 * VZ - 0.2, ZB + 3.6 * VZ + 0.35)
K.opening('dark', 0.0, -8.6, ZB, 1.6, 2.6 * VZ, 0.0, -1.0, 'rect', 0.3)
for j, (cx, cy) in enumerate(SH):
    ux, uy = (0.0, 1.0) if cy > 0 else ((-1.0 if cx < 0 else 1.0), 0.0)     # from the hall out to the shrine
    px, py = -uy, ux
    # the vestibule between hall and shrine
    v0, v1 = 4.8, 7.6
    vest = [(ux * v0 + px * 2.1, uy * v0 + py * 2.1), (ux * v1 + px * 2.1, uy * v1 + py * 2.1), (ux * v1 - px * 2.1, uy * v1 - py * 2.1), (ux * v0 - px * 2.1, uy * v0 - py * 2.1)][::-1]   # counterclockwise, so its niches face out
    walls(vest, TOP_H + 0.3, 0.024 + 0.006 * j, upper=False, every=1.2)
    # the shrine
    walls(star(cx, cy, SR, Sr), TOP_S, 0.036 + 0.006 * j)
    # its tower: star-shaped tiers, each with its little eave and small shrines, the bell cap and finial
    z = T0
    for k in range(4):
        R, hk = 4.0 * 0.8 ** k, 1.5 * 0.9 ** k
        tier = star(cx, cy, R, R * 0.86)
        K.solid('wall', tier, z - 0.3, z + hk)
        K.band('wall', tier, z + hk - 0.28, z + hk, 0.3)
        for i in range(0, len(tier), 2):
            (x0, y0), (x1, y1) = tier[i], tier[(i + 1) % len(tier)]
            K.row('niche', x0, y0, x1, y1, 1, z + 0.2, min(0.42, 0.45 * R / 4.0 + 0.1), hk - 0.65, 'round', 0.16)
        z += hk
    K.solid('wall', star(cx, cy, 1.75, 1.5), z - 0.2, z + 0.35)
    bx, by = PL.xy(cx, cy)
    cap = [(2.15, 0.0), (2.35, 0.35), (2.25, 0.85), (1.85, 1.35), (1.2, 1.7), (0.55, 1.88), (0.0, 1.92)]
    lathe(f'hyCap{j}', MATS['wall'], [(r * S, h * S * VZ) for r, h in cap], PL.p(cx, cy, z + 0.3), segs=32, smooth=True)
    fin = [(0.4, 0.0), (0.5, 0.25), (0.34, 0.55), (0.13, 0.75), (0.2, 0.9), (0.0, 1.25)]
    lathe(f'hyFinial{j}', MATS['wall'], [(r * S, h * S * VZ) for r, h in fin], PL.p(cx, cy, z + 0.3 + 1.9 * VZ), segs=24, smooth=True)
    # the tower's nose, reaching out over the vestibule toward the hall, a big medallion on its face
    a0, a1 = 4.6, 8.4
    prof = [(-1.9, ZB + TOP_H + 0.1), (1.9, ZB + TOP_H + 0.1), (1.9, T0 + 1.5), (0.0, T0 + 2.6), (-1.9, T0 + 1.5)]
    if cy > 0:
        K.prism_y('wall', a0, a1, prof)
    else:
        K.prism_x('wall', ux * a0, ux * a1, prof)
        K.opening('niche', ux * 6.5, -1.9, ZB + TOP_H + 0.5, 1.2, 1.4, 0.0, -1.0, 'round', 0.2)   # a medallion on its side toward the camera
    K.opening('niche', ux * a0, uy * a0, T0 + 0.1, 1.7, 1.9, -ux, -uy, 'round', 0.2)
print('HOYSALA tower top', round(z + 0.3 + 3.15 * VZ, 2), 'm')

# ------------------------------------------------------------------ the courtyard: trees in the corners, grass, people
land.build()


def corners(x, y):
    fx, fy = F(x, y)
    d = math.hypot(fx, fy) - plat_r(fx, fy)
    return (d - 3.4) / 2.5 + 0.7 * nz(x, y, 2.8, 6.1) - 0.1


wood(land, corners, kind='broadleaf', size=0.06, density=2.0, cap=120, seed=29, gaps=0.08, colours=('#3f6a2c', '#4b7532', '#5a8238'))


def keep_off(x, y, r):
    return COURT.walk(x, y)


grass_drifts(land, None, size=0.03, density=1.6, cap=360, seed=31, colours=('#6f9a42', '#7fa44c', '#66903d'), avoid=keep_off)

SC = PL.people_scale(exaggerate=1.5)
spots = []
for k in range(4):
    spots.append((rng.uniform(-1.4, 1.4), rng.uniform(-19.0, -15.0), 0.0))
for k in range(4):
    t = rng.uniform(0.0, 2 * math.pi)
    rr = RP[int(t / (2 * math.pi) * NA) % NA] + 0.8
    spots.append((rr * math.cos(t), rr * math.sin(t), 0.0))
for k in range(3):
    spots.append((rng.choice((-1.0, 1.0)) * rng.uniform(3.8, 5.0), rng.uniform(-10.5, -9.2), PH))
pts = []
for x, y, z in spots:
    X, Y = T(x, y)
    if math.hypot(X, Y) < 1.3:
        pts.append((X / S, Y / S, land.z(X, Y) / S + z))
PL.set()
K.people(pts, SC, seed=23)

K.build(MATS)
render('hoysala-temples')
