# My Son in the high-quality look (hq.py, parts.py), laid out in metres: the Cham sanctuary's brick
# temple towers in their clearing in the jungle. The main kalan on its sandstone base and moulded
# brick plinth: its body divided by pilasters with capitals, a false door on each side with its
# projecting frame, dark panel, sandstone lintel and pointed tympanum with a deity in a niche; the
# vestibule on the east with its sandstone door frame, tympanum and pointed vaulted roof; the
# corbelled cornice; three diminishing tiers each with pilasters, false doors and little corner towers,
# and the curved crown with its finial. The repository (kosagrha) with its pilasters, windows with
# sandstone balusters, pointed tympana and boat-shaped roof rising at its ends; the gate tower with its
# passage; a smaller kalan; a ruined tower with a tree growing from it and fallen bricks; the brick
# platform of a lost hall with broken sandstone column bases and its linga on a yoni; fragments of the
# enclosure walls; a path through the gate; tufts of moss on the ledges; the jungle round the clearing;
# visitors. The brick is laid without visible joints, as the Cham laid it, weathered in streaks.
# Run: blender -b --factory-startup -P my-son.py -- my-son-1024.png 1024 my-son.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import window_outline

setup(base=False)
rng = random.Random(1969)
PL = Plan(0.068, origin=(2.0, 1.0))
S = PL.S
SIDES = [(1.0, 0.0), (0.0, 1.0), (-1.0, 0.0), (0.0, -1.0)]
KX0, KX1, KY0, KY1 = -16.5, -7.5, 3.6, 8.4       # the repository
GX = 13.0                                        # the gate tower, on the axis
SKX, SKY = 15.0, 9.0                             # the smaller kalan
RX, RY = -10.0, -10.0                            # the ruined tower
HX0, HY0, HX1, HY1 = 7.5, -11.6, 16.5, -6.4      # the platform of a lost hall
FOOT = [(-5.2, -5.2, 9.0, 5.2), (KX0 - 0.8, KY0 - 0.7, KX1 + 0.8, KY1 + 0.7), (GX - 3.2, -3.2, GX + 3.2, 3.2), (SKX - 3.6, SKY - 3.6, SKX + 3.6, SKY + 3.6),
        (RX - 2.8, RY - 2.8, RX + 2.8, RY + 2.8), (HX0, HY0, HX1, HY1)]          # the buildings' footprints, to keep the jungle off them

M['msBrick'] = cavity(material('msBrick', '#a6583c', 0.9, vary='#8f5c44', vary_scale=4, bump=0.3, bump_scale=70), 0.03, 0.55)
M['msRoof'] = cavity(material('msRoof', '#a2573b', 0.9, vary='#8a5039', vary_scale=7, bump=0.35, bump_scale=90), 0.03, 0.55)
M['msSand'] = cavity(material('msSand', '#b9ab8c', 0.85, vary='#a69878', vary_scale=10, bump=0.3, bump_scale=120), 0.03, 0.6)
M['msShade'] = material('msShade', '#3a2820', 0.9)
M['msMoss'] = material('msMoss', '#5f7d3a', 0.9, vary='#718c45', vary_scale=20, bump=0.5, bump_scale=200)
M['msLawn'] = material('msLawn', '#78a74a', 0.88, vary='#87b356', vary_scale=12, bump=0.35, bump_scale=200)
M['msFloor'] = material('msFloor', '#557f37', 0.9, vary='#4a7231', vary_scale=18, bump=0.45, bump_scale=220)
M['msPath'] = material('msPath', '#a98d68', 0.95, vary='#9a7e5b', vary_scale=50, bump=0.4, bump_scale=280)
M['msLeafA'] = material('msLeafA', '#3c7633', 0.8, vary='#4c8640', vary_scale=16, bump=0.5, bump_scale=200)
M['msLeafB'] = material('msLeafB', '#5a8e38', 0.8, vary='#6b9c44', vary_scale=16, bump=0.5, bump_scale=200)
M['msLeafC'] = material('msLeafC', '#2e5f2e', 0.8, vary='#3a6d36', vary_scale=16, bump=0.5, bump_scale=200)


# ------------------------------------------------------------------ the ground: the clearing, the path, the jungle floor
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def H(X, Y):
    return 0.12 * math.sin(X / 5.0 + 0.3) * math.sin(Y / 6.0 + 0.9)


def back_side(X, Y):
    """How far a point lies on the far side of the tile from the camera (towards the north-west)."""
    return math.cos(math.atan2(Y - PL.oy, X - PL.ox) - math.radians(127.0))


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    r = PL.r(X, Y)
    if abs(Y) < 1.3 and X > 8.0:
        return 2
    if r > PL.reach - 2.6 or (r > PL.reach - 5.5 and back_side(X, Y) > 0.0):
        return 1
    return 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['msLawn'], M['msFloor'], M['msPath']], pick, rings=300, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ shared pieces
def circle(x, y, r, n=10):
    return [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def square(cx, cy, h):
    return [(cx - h, cy - h), (cx + h, cy - h), (cx + h, cy + h), (cx - h, cy + h)]


def sq_loft(role, cx, cy, prof):
    """A square solid through (half-width, z) sections, bottom to top, ending in a point at half-width 0."""
    bm = K.bm(role)
    rings = []
    for h, z in prof:
        if h <= 1e-6:
            rings.append([bm.verts.new(PL.p(cx, cy, z))])
        else:
            rings.append([bm.verts.new(PL.p(cx + h * i, cy + h * j, z)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    bm.faces.new(list(reversed(rings[0])))
    for a, b in zip(rings, rings[1:]):
        for k in range(4):
            if len(b) == 1:
                bm.faces.new((a[k], a[(k + 1) % 4], b[0]))
            else:
                bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    if len(rings[-1]) == 4:
        bm.faces.new(rings[-1])


def box_rel(x, y, nx, ny, u0, u1, z0, z1, d0, d1, role='brick'):
    K.relief(role, x, y, nx, ny, d0, d1, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)])


def pilaster(x, y, nx, ny, z0, z1, w=0.7):
    box_rel(x, y, nx, ny, -w / 2, w / 2, z0, z1, -0.2, 0.25)
    box_rel(x, y, nx, ny, -w / 2 - 0.12, w / 2 + 0.12, z1 - 0.45, z1, -0.2, 0.38)
    box_rel(x, y, nx, ny, -w / 2 - 0.08, w / 2 + 0.08, z0, z0 + 0.35, -0.2, 0.34)


def tympanum(x, y, nx, ny, z, w, h, d):
    """A pointed Cham tympanum standing d out from the wall, a niche with a figure in it."""
    K.relief('brick', x, y, nx, ny, -0.2, d, [(u, z + v) for u, v in window_outline(w, h, 'pointed')])
    K.relief('brick', x, y, nx, ny, -0.2, d + 0.14, [(u, z + 0.15 + v) for u, v in window_outline(w * 0.72, h * 0.8, 'pointed')])
    K.opening('shade', x + nx * (d + 0.14), y + ny * (d + 0.14), z + 0.35, w * 0.34, h * 0.48, nx, ny, 'pointed', 0.1)
    K.blob('sand', x + nx * (d + 0.2), y + ny * (d + 0.2), z + 0.35 + h * 0.2, 0.16 * w, 1.6)


def false_door(x, y, nx, ny, z0, h, w):
    """A false door: its projecting frame with colonnettes, the dark panel, the sandstone lintel and the tympanum over it."""
    box_rel(x, y, nx, ny, -w / 2, w / 2, z0, z0 + h, -0.2, 0.5)
    for s in (-1, 1):
        box_rel(x, y, nx, ny, s * (w / 2 - 0.22) - 0.12, s * (w / 2 - 0.22) + 0.12, z0, z0 + h * 0.86, 0.4, 0.66, 'sand')
    K.opening('shade', x + nx * 0.5, y + ny * 0.5, z0 + 0.3, w * 0.5, h * 0.66, nx, ny, 'rect', 0.14)
    box_rel(x, y, nx, ny, -w / 2 + 0.05, w / 2 - 0.05, z0 + h * 0.66 + 0.32, z0 + h * 0.66 + 0.62, 0.4, 0.68, 'sand')
    tympanum(x, y, nx, ny, z0 + h * 0.66 + 0.62, w * 1.02, h * 0.5, 0.56)


def moss(x0, y0, x1, y1, z, n, seed):
    """Tufts of moss along the edges of a ledge."""
    mr = random.Random(seed)
    for k in range(n):
        side = mr.randrange(4)
        t = mr.uniform(0.1, 0.9)
        x, y = ((x0 + (x1 - x0) * t, y0) if side == 0 else (x1, y0 + (y1 - y0) * t) if side == 1 else
                (x0 + (x1 - x0) * t, y1) if side == 2 else (x0, y0 + (y1 - y0) * t))
        K.blob('moss', x, y, z + 0.05, mr.uniform(0.18, 0.32), 0.55)


def mini(x, y, z, s):
    """A little corner tower, a kalan in small."""
    K.box('brick', x - s, y - s, x + s, y + s, z - 0.1, z + 2.0 * s)
    K.box('brick', x - s * 1.2, y - s * 1.2, x + s * 1.2, y + s * 1.2, z + 2.0 * s, z + 2.3 * s)
    sq_loft('brick', x, y, [(s * 0.95, z + 2.3 * s), (s * 0.8, z + 2.9 * s), (s * 0.45, z + 3.5 * s), (0.0, z + 4.1 * s)])


def kalan(cx, cy, half, body_h, tiers, door, seed):
    """A kalan: the sandstone base and brick plinth, the body with pilasters and false doors (a door on
    the east when `door`), the cornice, diminishing tiers with corner towers, the crown and finial."""
    K.box('sand', cx - half - 1.0, cy - half - 1.0, cx + half + 1.0, cy + half + 1.0, -0.6, 0.45)
    K.box('brick', cx - half - 0.7, cy - half - 0.7, cx + half + 0.7, cy + half + 0.7, 0.4, 1.4)
    K.band('brick', square(cx, cy, half + 0.7), 1.25, 1.5, 0.15)
    zb, zt = 1.4, 1.4 + body_h
    K.box('brick', cx - half, cy - half, cx + half, cy + half, zb - 0.1, zt)
    w = min(2.2, half * 0.62)
    for nx, ny in SIDES:
        fx, fy = cx + nx * half, cy + ny * half
        for u in (-(half - 0.38), -half * 0.5, half * 0.5, half - 0.38):
            pilaster(fx - ny * u, fy + nx * u, nx, ny, zb, zt - 0.1, 0.7 if half > 3 else 0.5)
        if door and nx > 0:
            continue
        false_door(fx, fy, nx, ny, zb + 0.2, body_h * 0.56, w)
    K.cornice('brick', square(cx, cy, half), zt + 1.1, out=0.65, h=1.1)
    moss(cx - half - 0.6, cy - half - 0.6, cx + half + 0.6, cy + half + 0.6, zt + 1.1, 7, seed)
    hc, zc = half, zt + 1.1
    for i, (hi, th) in enumerate(tiers):
        K.box('brick', cx - hi, cy - hi, cx + hi, cy + hi, zc - 0.1, zc + th)
        for nx, ny in SIDES:
            fx, fy = cx + nx * hi, cy + ny * hi
            for u in (-(hi - 0.3), hi - 0.3):
                pilaster(fx - ny * u, fy + nx * u, nx, ny, zc, zc + th - 0.1, 0.45)
            false_door(fx, fy, nx, ny, zc + 0.1, th * 0.5, min(1.4, hi * 0.6))
        s = min(0.18 * hc, (hc - hi - 0.2) / 2)
        for i_, j_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            mini(cx + i_ * (hc - 0.15 - s), cy + j_ * (hc - 0.15 - s), zc, s)
        K.cornice('brick', square(cx, cy, hi), zc + th + 0.6, out=0.42, h=0.6)
        moss(cx - hi - 0.4, cy - hi - 0.4, cx + hi + 0.4, cy + hi + 0.4, zc + th + 0.6, 4, seed + i + 1)
        hc, zc = hi, zc + th + 0.6
    sq_loft('brick', cx, cy, [(hc * 0.88, zc - 0.05), (hc * 0.8, zc + 1.0 * hc / 1.5), (hc * 0.58, zc + 2.0 * hc / 1.5), (hc * 0.3, zc + 2.7 * hc / 1.5),
                              (0.0, zc + 3.2 * hc / 1.5)])
    K.blob('sand', cx, cy, zc + 3.2 * hc / 1.5, 0.22 * hc, 1.5)


# ------------------------------------------------------------------ the main kalan and its vestibule
kalan(0.0, 0.0, 4.2, 9.5, [(3.2, 4.0), (2.3, 3.0), (1.5, 2.2)], True, 1)
VX0, VX1 = 4.0, 8.0
K.box('sand', VX0, -3.2, VX1 + 1.0, 3.2, -0.6, 0.45)
K.box('brick', VX0, -2.9, VX1 + 0.7, 2.9, 0.4, 1.4)
K.box('brick', VX0, -2.2, VX1, 2.2, 1.3, 7.9)
K.band('brick', [(VX0, -2.2), (VX1, -2.2), (VX1, 2.2), (VX0, 2.2)], 7.4, 7.9, 0.3)
for ny in (-1.0, 1.0):
    for x in (VX0 + 0.9, (VX0 + VX1) / 2, VX1 - 0.35):
        pilaster(x, 2.2 * ny, 0.0, ny, 1.4, 7.4, 0.55)
for u in (-1.85, 1.85):
    pilaster(VX1, u, 1.0, 0.0, 1.4, 7.4, 0.55)
K.opening('shade', VX1, 0.0, 1.45, 1.3, 2.9, 1.0, 0.0, 'rect', 0.5)
for u in (-0.95, 0.95):
    box_rel(VX1, 0.0, 1.0, 0.0, u - 0.18, u + 0.18, 1.4, 4.5, -0.1, 0.42, 'sand')
box_rel(VX1, 0.0, 1.0, 0.0, -1.3, 1.3, 4.35, 4.75, -0.1, 0.48, 'sand')
tympanum(VX1, 0.0, 1.0, 0.0, 4.75, 3.4, 4.6, 0.45)
K.prism_x('brick', VX0 - 0.2, VX1 + 0.1, [(-2.55, 7.85), (2.55, 7.85), (2.15, 8.9), (1.2, 9.9), (0.0, 10.7), (-1.2, 9.9), (-2.15, 8.9)])
moss(VX0, -2.5, VX1 + 0.3, 2.5, 7.9, 4, 11)

# ------------------------------------------------------------------ the repository with its boat-shaped roof
def boat_roof(role, x0, x1, yc, hw, z0, rise, horn, n=24):
    """A saddle roof like a boat upside down: its ridge sagging in the middle and rising at both ends."""
    bm = K.bm(role)
    rings = []
    for k in range(n + 1):
        t = 2.0 * k / n - 1.0
        x = x0 + (x1 - x0) * k / n
        ridge = rise + horn * t ** 4
        w = hw * (1.0 + 0.08 * t ** 4)
        sec = [(-w, 0.0), (-w * 0.93, ridge * 0.42), (-w * 0.66, ridge * 0.8), (-w * 0.3, ridge * 0.96), (0.0, ridge), (w * 0.3, ridge * 0.96),
               (w * 0.66, ridge * 0.8), (w * 0.93, ridge * 0.42), (w, 0.0)]
        rings.append([bm.verts.new(PL.p(x, yc + u, z0 + v)) for u, v in sec])
    m = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for j in range(m):
            bm.faces.new((a[j], a[(j + 1) % m], b[(j + 1) % m], b[j]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))


KCY = (KY0 + KY1) / 2
K.box('sand', KX0 - 0.7, KY0 - 0.7, KX1 + 0.7, KY1 + 0.7, -0.6, 0.4)
K.box('brick', KX0 - 0.4, KY0 - 0.4, KX1 + 0.4, KY1 + 0.4, 0.35, 1.1)
K.box('brick', KX0, KY0, KX1, KY1, 1.0, 6.4)
for k in range(5):
    x = KX0 + 0.35 + (KX1 - KX0 - 0.7) * k / 4
    for ny, y in ((-1.0, KY0), (1.0, KY1)):
        pilaster(x, y, 0.0, ny, 1.1, 6.3, 0.55)
    if k < 4:
        xm = x + (KX1 - KX0 - 0.7) / 8
        K.opening('shade', xm, KY0, 2.6, 0.95, 1.6, 0.0, -1.0, 'rect', 0.4)
        for u in (-0.24, 0.0, 0.24):
            box_rel(xm + u, KY0, 0.0, -1.0, -0.06, 0.06, 2.6, 4.2, -0.1, 0.12, 'sand')
        box_rel(xm, KY0, 0.0, -1.0, -0.65, 0.65, 2.4, 2.6, -0.1, 0.3, 'sand')
        box_rel(xm, KY0, 0.0, -1.0, -0.65, 0.65, 4.2, 4.45, -0.1, 0.3, 'sand')
        tympanum(xm, KY0, 0.0, -1.0, 4.45, 1.5, 1.5, 0.3)
for u in (-1.9, 1.9):
    pilaster(KX1, KCY + u, 1.0, 0.0, 1.1, 6.3, 0.55)
K.opening('shade', KX1, KCY, 1.15, 1.1, 2.4, 1.0, 0.0, 'rect', 0.5)
for u in (-0.75, 0.75):
    box_rel(KX1, KCY, 1.0, 0.0, u - 0.14, u + 0.14, 1.1, 3.7, -0.1, 0.36, 'sand')
box_rel(KX1, KCY, 1.0, 0.0, -1.0, 1.0, 3.55, 3.9, -0.1, 0.42, 'sand')
tympanum(KX1, KCY, 1.0, 0.0, 3.9, 2.2, 2.3, 0.4)
K.cornice('brick', [(KX0, KY0), (KX1, KY0), (KX1, KY1), (KX0, KY1)], 7.2, out=0.5, h=0.8)
boat_roof('roofBrick', KX0 - 0.8, KX1 + 0.8, KCY, 2.75, 7.15, 3.6, 1.3)
moss(KX0 - 0.45, KY0 - 0.45, KX1 + 0.45, KY1 + 0.45, 7.2, 6, 21)

# ------------------------------------------------------------------ the gate tower
K.box('sand', GX - 3.2, -3.2, GX + 3.2, 3.2, -0.6, 0.4)
K.box('brick', GX - 2.9, -2.9, GX + 2.9, 2.9, 0.35, 1.0)
K.box('brick', GX - 2.4, -2.4, GX + 2.4, 2.4, 0.9, 6.6)
for nx, ny in SIDES:
    fx, fy = GX + nx * 2.4, ny * 2.4
    for u in (-2.0, 2.0):
        pilaster(fx - ny * u, fy + nx * u, nx, ny, 1.0, 6.5, 0.55)
    if nx:
        K.opening('shade', fx, fy, 1.0, 1.8, 3.6, nx, ny, 'pointed', 0.5)
        for u in (-1.05, 1.05):
            box_rel(fx, fy, nx, ny, u - 0.15, u + 0.15, 1.0, 3.4, -0.1, 0.38, 'sand')
        tympanum(fx, fy, nx, ny, 4.8, 2.6, 2.0, 0.42)
    else:
        false_door(fx, fy, nx, ny, 1.2, 3.6, 1.8)
K.cornice('brick', square(GX, 0.0, 2.4), 7.4, out=0.5, h=0.8)
K.box('brick', GX - 1.7, -1.7, GX + 1.7, 1.7, 7.3, 9.2)
for nx, ny in SIDES:
    false_door(GX + nx * 1.7, ny * 1.7, nx, ny, 7.4, 1.0, 1.0)
for i_, j_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
    mini(GX + i_ * 2.05, j_ * 2.05, 7.4, 0.35)
K.cornice('brick', square(GX, 0.0, 1.7), 9.7, out=0.35, h=0.5)
sq_loft('brick', GX, 0.0, [(1.5, 9.65), (1.3, 10.4), (0.85, 11.2), (0.4, 11.7), (0.0, 12.1)])
K.blob('sand', GX, 0.0, 12.1, 0.3, 1.5)
moss(GX - 2.9, -2.9, GX + 2.9, 2.9, 7.4, 4, 31)

# ------------------------------------------------------------------ the smaller kalan
kalan(SKX, SKY, 2.6, 6.0, [(2.0, 2.4), (1.4, 1.8)], True, 41)
K.opening('shade', SKX + 2.6, SKY, 1.5, 0.9, 2.2, 1.0, 0.0, 'rect', 0.5)
for u in (-0.62, 0.62):
    box_rel(SKX + 2.6, SKY, 1.0, 0.0, u - 0.12, u + 0.12, 1.4, 3.8, -0.1, 0.34, 'sand')
box_rel(SKX + 2.6, SKY, 1.0, 0.0, -0.85, 0.85, 3.7, 4.0, -0.1, 0.4, 'sand')
tympanum(SKX + 2.6, SKY, 1.0, 0.0, 4.0, 1.9, 2.6, 0.4)

# ------------------------------------------------------------------ the ruined tower, its tree and fallen bricks
K.box('sand', RX - 2.8, RY - 2.8, RX + 2.8, RY + 2.8, -0.6, 0.4)
K.box('brick', RX - 2.5, RY - 2.5, RX + 2.5, RY + 2.5, 0.35, 1.2)
for nx, ny, tops in ((0.0, -1.0, (3.8, 2.6, 4.4, 1.8)), (1.0, 0.0, (2.2, 3.6, 3.0, 4.6)), (0.0, 1.0, (4.8, 3.9, 2.4, 3.2)), (-1.0, 0.0, (3.4, 4.2, 2.9, 2.0))):
    for k, top in enumerate(tops):
        u0, u1 = -2.2 + 1.1 * k, -1.1 + 1.1 * k
        if nx:
            K.box('brick', RX + nx * 2.2 - 0.45, RY + u0, RX + nx * 2.2 + 0.45, RY + u1, 1.1, top)
        else:
            K.box('brick', RX + u0, RY + ny * 2.2 - 0.45, RX + u1, RY + ny * 2.2 + 0.45, 1.1, top)
        if k % 2 == 0:
            K.blob('moss', RX + (nx * 2.2 if nx else (u0 + u1) / 2), RY + (ny * 2.2 if ny else (u0 + u1) / 2), top + 0.05, 0.3, 0.5)
pilaster(RX, RY - 2.65, 0.0, -1.0, 1.2, 2.4, 0.5)
pilaster(RX + 2.65, RY, 1.0, 0.0, 1.2, 2.1, 0.5)
tube('ruinTrunk', M['trunk'], [PL.p(RX - 0.3, RY + 0.4, 1.2), PL.p(RX + 0.2, RY + 0.1, 4.2), PL.p(RX + 0.6, RY - 0.3, 6.6)], 0.28 * S)
for k in range(6):
    a = 2 * math.pi * k / 6 + 0.4
    K.blob('leafB', RX + 0.6 + 1.2 * math.cos(a), RY - 0.3 + 1.2 * math.sin(a), 6.6 + rng.uniform(-0.3, 0.4), rng.uniform(1.0, 1.4), 0.8)
K.blob('leafB', RX + 0.6, RY - 0.3, 7.5, 1.3, 0.8)
for k in range(22):
    a = rng.uniform(0, 2 * math.pi)
    d = rng.uniform(3.2, 5.0)
    x, y = RX + d * math.cos(a), RY + d * math.sin(a)
    K.turned_box('brick', x, y, rng.uniform(0.4, 0.8), rng.uniform(0.25, 0.45), H(x, y) - 0.1, H(x, y) + rng.uniform(0.15, 0.35), rng.uniform(0, math.pi))

# ------------------------------------------------------------------ the platform of a lost hall, its column bases and the linga
HCX, HCY = (HX0 + HX1) / 2, (HY0 + HY1) / 2
K.box('brick', HX0, HY0, HX1, HY1, -0.5, 0.9)
K.band('brick', [(HX0, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1)], 0.65, 0.9, 0.15)
for i, x in enumerate((HX0 + 1.3, HX0 + 3.3, HX1 - 3.3, HX1 - 1.3)):
    for j, y in enumerate((HY0 + 1.2, HY1 - 1.2)):
        K.box('sand', x - 0.42, y - 0.42, x + 0.42, y + 0.42, 0.9, 1.15)
        K.box('sand', x - 0.28, y - 0.28, x + 0.28, y + 0.28, 1.15, 1.6 + 0.9 * ((i * 3 + j * 5) % 4) / 3)
K.box('sand', HCX - 0.8, HCY - 0.8, HCX + 0.8, HCY + 0.8, 0.9, 1.45)
K.box('sand', HCX - 1.0, HCY - 1.0, HCX + 1.0, HCY + 1.0, 0.9, 1.1)
K.box('sand', HCX + 0.8, HCY - 0.15, HCX + 1.45, HCY + 0.15, 1.2, 1.4)
K.solid('sand', circle(HCX, HCY, 0.32, 12), 1.45, 2.3)
K.blob('sand', HCX, HCY, 2.3, 0.32, 0.6)

# ------------------------------------------------------------------ fragments of the enclosure walls
def broken_wall(x0, y0, x1, y1, gaps, seed):
    """A low ruined wall a metre thick in one run from (x0, y0) to (x1, y1): its top uneven and worn
    down at its broken ends, gaps where it has fallen (fractions along it), grass and moss along its top."""
    wr = random.Random(seed)
    length = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    cuts = [0.0] + [f for gap in gaps for f in gap] + [1.0]
    for a, b in zip(cuts[::2], cuts[1::2]):
        n = max(2, int((b - a) * length / 0.5))
        us = [(a + (b - a) * k / n - 0.5) * length for k in range(n + 1)]
        tops = []
        for u in us:
            worn = min(1.0, min(u - us[0], us[-1] - u) / 1.2)
            tops.append((0.8 + 0.3 * math.sin(u * 0.8 + seed) + 0.18 * math.sin(u * 2.3 + 1.7 * seed)) * (0.45 + 0.55 * worn))
        K.relief('brick', cx, cy, uy, -ux, -0.5, 0.5, [(us[0], -0.4), (us[-1], -0.4)] + [(u, t) for u, t in reversed(list(zip(us, tops)))])
        for u, t in zip(us, tops):
            if wr.random() < 0.6:
                K.blob('moss', cx + ux * u + wr.uniform(-0.3, 0.3) * uy, cy + uy * u - wr.uniform(-0.3, 0.3) * ux, t - 0.06, wr.uniform(0.28, 0.5), 0.45)


broken_wall(-6.0, -15.0, 14.0, -15.0, [(0.22, 0.29), (0.63, 0.7)], 3)
broken_wall(GX, 3.4, GX, 5.4, [], 5)
broken_wall(GX, -5.4, GX, -3.4, [], 7)


# ------------------------------------------------------------------ the jungle round the clearing, visitors
def clear_of_buildings(x, y, gap):
    return all(not (x0 - gap < x < x1 + gap and y0 - gap < y < y1 + gap) for x0, y0, x1, y1 in FOOT)


def jungle_tree(x, y, h, seed):
    lr = random.Random(seed)
    z = H(x, y)
    role = ('leafA', 'leafB', 'leafC')[seed % 3]
    tube(f'jungleTrunk{seed}', M['trunk'], [PL.p(x, y, z - 0.3), PL.p(x + lr.uniform(-0.4, 0.4), y + lr.uniform(-0.4, 0.4), z + h * 0.62)], 0.3 * S)
    for j in range(7):
        a = 2 * math.pi * j / 7 + lr.uniform(-0.3, 0.3)
        K.blob(role, x + 1.3 * math.cos(a), y + 1.3 * math.sin(a), z + h * lr.uniform(0.62, 0.78), lr.uniform(1.2, 1.7), 0.85)
    K.blob(role, x, y, z + h * 0.88, 1.7, 0.85)


seed = 0
for ring_r, a0, a1, step in ((PL.reach - 3.4, 34.0, 222.0, 8.5), (PL.reach - 7.2, 85.0, 175.0, 12.0)):
    a = a0
    while a <= a1:
        x = PL.ox + ring_r * math.cos(math.radians(a))
        y = PL.oy + ring_r * math.sin(math.radians(a))
        if clear_of_buildings(x, y, 2.6):
            jungle_tree(x, y, rng.uniform(8.0, 13.0), seed)
            seed += 1
        a += step

spots = [(9.5, -1.6), (10.0, 1.7), (17.5, 0.6), (5.0, -8.0), (-3.0, -8.0), (-7.0, -1.0), (2.0, 8.0), (12.0, -4.6)]
K.people([(x, y, H(x, y)) for x, y in spots], PL.people_scale(1.3), seed=1969)

K.build({'brick': M['msBrick'], 'roofBrick': M['msRoof'], 'sand': M['msSand'], 'shade': M['msShade'], 'moss': M['msMoss'], 'leafA': M['msLeafA'], 'leafB': M['msLeafB'],
         'leafC': M['msLeafC']})

R = Matrix.Rotation(math.radians(-69.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('my-son')
