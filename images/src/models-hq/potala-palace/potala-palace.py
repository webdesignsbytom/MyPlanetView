# The Potala Palace in the high-quality look (hq.py, parts.py), laid out in metres: the Dalai Lamas'
# palace on Marpo Ri, the Red Hill, over Lhasa, its south face to the front. The White Palace's battered
# whitewashed walls rise in great blocks along the hill, stepping up from the wings to the middle; the
# Red Palace stands over them in the middle, deep red. Every wall leans in as it rises, its top storey
# banded in the dark brown penbey frieze with gilt discs on it, a parapet over it; the windows in black
# trapezoid frames under little awnings (dark ones on the red walls), in rows that change storey by
# storey, small and few low down, larger, closer and paired up the walls. On the Red Palace's roof the gilded halls with their flared roofs and finials, and gyaltsen,
# the victory banners, gilt and black, on the parapets' corners. The great stairways zigzag up the
# front of both wings; the hill's rock shows at the foot and round the sides, boulders on its slopes.
# Below, the Shöl village of whitewashed houses inside its wall with corner towers and gates; in front,
# the patterned paving of the square, the white chorten with its gilt spire, the incense burners, the
# roofed galleries of prayer wheels along the wall, poplar groves to the sides, and pilgrims walking the
# kora. The palace is drawn about three quarters of its width, the Shöl narrower and the square shallower
# than they are, and the hill lower, ending well inside the tile; the people half as large again as life.
# Run: blender -b --factory-startup -P potala-palace.py -- potala-palace-1024.png 1024 potala-palace.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
import numpy as np

setup(base=False)
rng = random.Random(1645)
OX, OY = 0.0, 34.0
PL = Plan(0.0094, origin=(OX, OY))
S = PL.S
REACH = PL.reach
K = Kit(PL)
BAT = 0.1                                                     # how far the walls lean in, a metre in ten

MATS_K = {
    'white': cavity(material('ptWhite', '#efe9dc', 0.85, vary='#e5ddcd', vary_scale=60, bump=0.2, bump_scale=500), 0.008, 0.6),
    'red': cavity(material('ptRed', '#8b2c22', 0.85, vary='#7f271f', vary_scale=60, bump=0.2, bump_scale=500), 0.008, 0.6),
    'penbey': material('ptPenbey', '#4a3228', 0.95, vary='#3f2a22', vary_scale=300, bump=0.8, bump_scale=2500),
    'frame': material('ptFrame', '#1f1b1a', 0.7, emission=('#2a2422', 0.2)),
    'glass': material('ptWindow', '#3d2c22', 0.6, emission=('#3d2c22', 0.2)),
    'awning': material('ptAwning', '#efe7d8', 0.8),
    'gold': material('ptGold', '#d9a742', 0.3, metallic=0.9),
    'dark': material('ptGyaltsen', '#2c2725', 0.9, emission=('#2c2725', 0.15)),
    'hall': material('ptHall', '#7a2d22', 0.85),
    'ochre': cavity(material('ptOchre', '#d6c095', 0.85, vary='#cbb489', vary_scale=60), 0.008, 0.6),
    'stair': cavity(banded(material('ptStair', '#ece5d6', 0.85, vary='#e0d8c7', vary_scale=60), 'X', 0.314 / (0.9 * S), strength=0.3), 0.008, 0.6),
    'rock': material('ptRock', '#8a7f70', 0.9, vary='#776c5f', vary_scale=200, bump=0.8, bump_scale=900),
    'wheel': material('ptWheel', '#c99a3e', 0.35, metallic=0.7), 'post': material('ptPost', '#7a2d22', 0.8),
    'roof': material('ptGalleryRoof', '#5b4a3a', 0.8),
    'smoke': material('ptSmoke', '#e8e6e2', 0.9, emission=('#e8e6e2', 0.3)),
    'trunk': material('ptTrunk', '#6a5a48', 0.9),
}


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def hill(x, y):
    """Marpo Ri: rising steeply behind the Shöl, its ridge behind the palace, falling away to the sides and
    down to the plain well inside the tile's edge."""
    up = sstep(-50.0, 30.0, y) * (1.0 - 0.6 * sstep(70.0, 150.0, y))
    side = 1.0 - 0.7 * sstep(118.0, 150.0, np.abs(x))
    edge = 1.0 - sstep(REACH - 42.0, REACH - 10.0, np.hypot(x - OX, y - OY))
    return 52.0 * up * side * edge


# ------------------------------------------------------------------ the ground: the hill, the Shöl, the square
STEP = 0.5
AXIS = np.arange(-REACH - 1.0, REACH + 1.0 + STEP / 2, STEP)
AXX, AXY = AXIS + OX, AXIS + OY
GX, GY = np.meshgrid(AXX, AXY)
PLAIN = 1.0 + 2.0 * sstep(-100.0, -46.0, GY)
HH = hill(GX, GY)
CRAG = (np.sin(GX / 7.0 + 1.3) * np.sin(GY / 5.5) + 0.6 * np.sin(GX / 2.9 + GY / 3.7)) * sstep(4.0, 14.0, HH)
H = np.maximum(PLAIN, HH + 2.2 * CRAG)
SW, WX = -80.0, 84.0                                          # the Shöl's front wall, its half width
SQ_X, SQ_Y = 0.0, -104.0                                     # the square's middle
DX, DY = np.abs(GX - SQ_X), np.abs(GY - SQ_Y)
RING = np.floor(np.maximum(DX / 1.5, DY) / 7.0).astype(int)
# 0 dry scrub, 1 rock, 2 the Shöl's earth, 3 lane paving, 4..6 the square's paving tones
ZONE = np.full(GX.shape, 0, np.int8)
ZONE[(HH > 5.0) & (CRAG > -0.3)] = 1
SHOL = (GY > SW) & (GY < -46.0) & (np.abs(GX) < WX)
ZONE[SHOL] = 2
ZONE[SHOL & ((np.abs(GX) < 4.0) | (np.abs(np.abs(GX) - 50.0) < 3.0) | (np.abs(GY + 64.0) < 2.6))] = 3
SQUARE = (GY < SW - 4.0)
ZONE[SQUARE] = np.where(RING % 2 == 0, 4, 5)[SQUARE]
ZONE[SQUARE & ((DX < 2.2) | (DY < 2.2) | (np.abs(DX / 1.5 - DY) < 1.6))] = 6
MED = np.hypot(DX, DY)
ZONE[SQUARE & (MED < 10.0)] = np.where((np.floor(MED / 2.4) % 2) == 0, 6, 4)[SQUARE & (MED < 10.0)]


def at(X, Y):
    return (min(len(AXIS) - 1, max(0, int(round((Y - AXY[0]) / STEP)))), min(len(AXIS) - 1, max(0, int(round((X - AXX[0]) / STEP)))))


def ground(X, Y):
    fx = min(max((X - AXX[0]) / STEP, 0.0), len(AXIS) - 1.001)
    fy = min(max((Y - AXY[0]) / STEP, 0.0), len(AXIS) - 1.001)
    i, j = int(fx), int(fy)
    a, b = fx - i, fy - j
    return float(H[j, i] * (1 - a) * (1 - b) + H[j, i + 1] * a * (1 - b) + H[j + 1, i] * (1 - a) * b + H[j + 1, i + 1] * a * b)


GROUND_MATS = [material('ptScrub', '#a69d72', 0.92, vary='#968f62', vary_scale=120, bump=0.4, bump_scale=900), MATS_K['rock'],
               material('ptEarth', '#c4b08c', 0.95, vary='#b8a382', vary_scale=120, bump=0.3, bump_scale=900),
               material('ptLane', '#bdb3a2', 0.9, vary='#b1a795', vary_scale=120),
               ashlar('ptPaveA', '#c9c3b6', '#a59e92', '#c1bbae', 1.2, 1.2, S), ashlar('ptPaveB', '#aea79b', '#8d877c', '#a59f93', 1.2, 1.2, S),
               ashlar('ptPaveC', '#ddd6c8', '#b4ad9f', '#d4cdbf', 0.8, 0.8, S)]


def pick(z, nz, x, y):
    j, i = at(x / S + OX, y / S + OY)
    zone = int(ZONE[j, i])
    return 1 if zone == 0 and nz < 0.8 else zone


land = ground_tile(lambda x, y: ground(x / S + OX, y / S + OY) * S, GROUND_MATS, pick, rings=440, segs=1400)
BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ helpers: lofted battered blocks, their windows, friezes, parapets
DRUMS = {}
FOOT = []                                                     # the blocks' footprints, kept clear of boulders


def loft(role, rings):
    bm = K.bm(role)
    vs = [[bm.verts.new(PL.p(x, y, z)) for x, y in pts] for pts, z in rings]
    bm.faces.new(list(reversed(vs[0])))
    bm.faces.new(vs[-1])
    for a, b in zip(vs, vs[1:]):
        for k in range(len(a)):
            j = (k + 1) % len(a)
            bm.faces.new((a[k], a[j], b[j], b[k]))


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def drum(role, x, y, r, z0, z1, segs=16):
    bm = DRUMS.setdefault(role, bmesh.new())
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r * S, radius2=r * S, depth=(z1 - z0) * S, matrix=Matrix.Translation(PL.p(x, y, (z0 + z1) / 2)))


def gyaltsen(x, y, z, gilt=True):
    """A victory banner: a gilt cylinder under its little dome and spike, or a black one of yak hair."""
    if gilt:
        drum('gold', x, y, 0.75, z, z + 2.6)
        K.blob('gold', x, y, z + 2.8, 0.7, 0.8)
        K.box('gold', x - 0.08, y - 0.08, x + 0.08, y + 0.08, z + 2.8, z + 4.2)
    else:
        drum('dark', x, y, 0.95, z, z + 3.2)
        K.blob('gold', x, y, z + 3.5, 0.45, 1.2)


def block(role, x0, x1, yf, zt, frieze_gold=False, banners=True, zmin=0.0, clear_mid=0.0):
    """A battered block of the palace from deep in the hill up to zt, its front at yf at the hill: its
    windows storey by storey, the penbey frieze and the parapet round its top."""
    z0 = ground((x0 + x1) / 2, yf - 1.0)
    yb = yf + 4.0
    while yb < 46.0 and float(hill(0.0, yb + 2.0)) < zt - 4.0:
        yb += 2.0
    zl = z0 - 14.0
    FOOT.append((x0 - 4.0, yf - 4.0, x1 + 4.0, yb + 2.0))
    dz_lo, dz_hi = z0 - zl, zt - z0
    loft(role, [(rect(x0 - BAT * dz_lo, yf - BAT * dz_lo, x1 + BAT * dz_lo, yb), zl), (rect(x0 + BAT * dz_hi, yf + BAT * dz_hi, x1 - BAT * dz_hi, yb), zt)])
    top = rect(x0 + BAT * dz_hi, yf + BAT * dz_hi, x1 - BAT * dz_hi, yb)
    K.band('penbey', top, zt - 3.3, zt - 0.9, 0.22)
    K.band(role, offset_outline(top, -0.5), zt, zt + 0.9, 0.5)
    face = lambda z: yf + BAT * (z - z0) - 0.06
    if frieze_gold:
        for k in range(int((top[1][0] - top[0][0]) / 4.0)):
            x = top[0][0] + 2.0 + 4.0 * k
            K.blob('gold', x, face(zt - 2.1) - 0.25, zt - 2.1, 0.55, 1.0)
    awning = 'penbey' if role == 'red' else 'awning'               # dark awnings on the red walls, white on the white
    zs = max(z0 + 1.5, zmin)
    n_st = int((zt - 4.6 - zs) / 3.4)
    for f in range(n_st):
        z = zs + 3.4 * f
        up = (f + 1) / max(1, n_st)                      # 0 low down to 1 at the top
        w, h = 0.9 + 1.3 * up, 1.2 + 1.2 * up
        pitch = (8.5 - 4.6 * up) * rng.uniform(0.85, 1.15)
        skip = 0.5 - 0.45 * up
        pairs = up > 0.5 and rng.random() < 0.4
        xl, xr = x0 + BAT * (z - z0) + 2.2, x1 - BAT * (z - z0) - 2.2
        n = max(1, int((xr - xl) / pitch))
        for k in range(n):
            xc = xl + (k + 0.5) * (xr - xl) / n
            if rng.random() < skip or abs(xc) < clear_mid:
                continue
            for xx in ((xc - (w + 1.4) / 2, xc + (w + 1.4) / 2) if pairs else (xc,)):
                yy = face(z + h / 2)
                K.opening('frame', xx, yy, z - 0.25, w + 1.0, h + 0.5, 0.0, -1.0, 'trap', 0.45)
                K.opening('glass', xx, yy, z, w, h, 0.0, -1.0, 'rect', 0.55)
                K.side_prism(awning, xx, face(z + h + 0.3), 0.0, -1.0, w + 0.8, [(-0.1, z + h + 0.55), (0.7, z + h + 0.05), (0.7, z + h - 0.15), (-0.1, z + h + 0.3)])
    if banners:
        for cx in (top[0][0] + 0.8, top[1][0] - 0.8):
            gyaltsen(cx, top[0][1] + 0.8, zt + 0.9, gilt=True)
    return top


def flight(xa, za, xb, zb, yf, z0, solid=False):
    """A flight of the great stairway, climbing across a wing's front from (xa, za) to (xb, zb), on its
    wall or on the ground, its parapet along the outer edge."""
    zr = min(za, zb)
    yr = yf + BAT * (zr - z0)
    d0 = -(BAT * abs(zb - za) + 2.0)
    base = [(xb, zb - 3.4), (xa, za - 3.4)] if not solid else [(xb, zr - 8.0), (xa, zr - 8.0)]
    K.relief('stair', 0.0, yr, 0.0, -1.0, d0, 5.0, [(xa, za), (xb, zb)] + base)
    K.relief('white', 0.0, yr, 0.0, -1.0, 4.4, 5.1, [(xa, za - 0.5), (xb, zb - 0.5), (xb, zb + 1.1), (xa, za + 1.1)])
    return [(xa + (xb - xa) * t + rng.uniform(-0.5, 0.5), yr - rng.uniform(1.0, 3.5), za + (zb - za) * t) for t in (0.2, 0.45, 0.7, 0.9)]


# ------------------------------------------------------------------ the palace, block by block, wings to the middle
STAIR_PEOPLE = []
block('white', -142.0, -120.0, -4.0, 40.0)
W1 = -16.0
block('white', -120.0, -50.0, W1, 50.0)
block('white', -100.0, -50.0, 4.0, 62.0, zmin=51.5)
C_TOP = block('white', -50.0, 50.0, -28.0, 52.0)
block('white', -50.0, -36.0, 8.0, 68.0, zmin=53.5)
block('white', 36.0, 50.0, 8.0, 68.0, zmin=53.5)
E1 = -14.0
block('white', 50.0, 124.0, E1, 54.0)
EB = block('white', 54.0, 106.0, 4.0, 74.0, frieze_gold=True, zmin=55.5)
block('white', 124.0, 142.0, -4.0, 42.0)
RT = block('red', -36.0, 36.0, 2.0, 96.0, frieze_gold=True, banners=False, zmin=53.5, clear_mid=10.0)
for x in range(-30, 34, 8):
    gyaltsen(x, RT[0][1] + 0.8, 96.9, gilt=False)
for cx in (RT[0][0] + 0.9, RT[1][0] - 0.9):
    gyaltsen(cx, RT[0][1] + 0.9, 96.9, gilt=True)
RZ0 = ground(0.0, 1.0)
for zw in (62.0, 69.0, 76.0, 83.0):                                                                # the Red Palace's great windows in the middle
    for x in (-5.5, 0.0, 5.5):
        yy = 2.0 + BAT * (zw + 1.6 - RZ0) - 0.06
        K.opening('frame', x, yy, zw - 0.3, 3.6, 3.8, 0.0, -1.0, 'trap', 0.5)
        K.opening('glass', x, yy, zw, 2.6, 3.2, 0.0, -1.0, 'rect', 0.6)


def golden_hall(cx, cy, w, d, z, rise):
    """A gilded hall on the roof: its red walls, the dark brackets, the gilt roof flaring out at its eaves
    with finials on its ridge and its corners turned up."""
    K.box('hall', cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2, z, z + 3.0)
    K.box('penbey', cx - w / 2 - 0.4, cy - d / 2 - 0.4, cx + w / 2 + 0.4, cy + d / 2 + 0.4, z + 3.0, z + 3.7)
    hw, hd, over = w / 2 + 1.6, d / 2 + 1.6, min(w, d) / 2 + 1.6 - 0.3
    rings = []
    for k in range(7):
        t = k / 6
        i = over * t
        rings.append((rect(cx - hw + i, cy - hd + i, cx + hw - i, cy + hd - i), z + 3.7 + rise * t ** 1.8))
    loft('gold', rings)
    zr = z + 3.7 + rise
    for sx in (-1, 1):
        K.blob('gold', cx + sx * (hw - over), cy, zr + 0.35, 0.45, 1.3)
        for sy in (-1, 1):
            K.blob('gold', cx + sx * (hw - 0.2), cy + sy * (hd - 0.2), z + 4.3, 0.35, 1.6)
    K.blob('gold', cx, cy, zr + 0.8, 0.8, 1.6)
    K.box('gold', cx - 0.1, cy - 0.1, cx + 0.1, cy + 0.1, zr, zr + 2.6)


for cx, cy, w, d, rise in ((-15.0, 30.0, 10.0, 8.0, 4.2), (0.0, 33.0, 12.0, 9.0, 4.8), (15.0, 30.0, 10.0, 8.0, 4.2), (-24.0, 18.0, 7.0, 6.0, 3.2), (24.0, 18.0, 7.0, 6.0, 3.2)):
    golden_hall(cx, cy, w, d, 96.9, rise)
golden_hall(80.0, 30.0, 9.0, 7.0, 74.9, 3.6)
for sx, yf, zt in ((1, E1, 54.0), (-1, W1, 50.0)):                                                 # the great stairways, zigzagging up both wings
    z0w = ground(sx * 88.0, yf - 1.0)
    lv = [z0w + 1.0 + (zt - 7.0 - z0w) * t for t in (0.0, 0.34, 0.67, 1.0)]
    STAIR_PEOPLE += flight(sx * 118.0, lv[0], sx * 62.0, lv[1], yf, z0w, solid=True)
    STAIR_PEOPLE += flight(sx * 64.0, lv[1], sx * 115.0, lv[2], yf, z0w)
    STAIR_PEOPLE += flight(sx * 113.0, lv[2], sx * 68.0, lv[3], yf, z0w)

# ------------------------------------------------------------------ boulders on the hill's slopes
ROCKS = bmesh.new()
n_rocks = 0
for _ in range(900):
    x, y = rng.uniform(-158.0, 158.0), rng.uniform(-50.0, 190.0)
    if PL.r(x, y) > REACH - 8.0 or any(a <= x <= c and b <= y <= d for a, b, c, d in FOOT):
        continue
    z = ground(x, y)
    if z < 3.5:
        continue
    r = rng.uniform(1.5, 4.2)
    geom = bmesh.ops.create_icosphere(ROCKS, subdivisions=1, radius=r * S, matrix=Matrix.Translation(PL.p(x, y, z + r * 0.2)) @ Matrix.Rotation(rng.uniform(0, 6.3), 4, 'Z'))
    for v in geom['verts']:
        v.co.x += rng.uniform(-0.3, 0.3) * r * S
        v.co.y += rng.uniform(-0.3, 0.3) * r * S
        v.co.z = PL.p(0, 0, z).z + (v.co.z - PL.p(0, 0, z).z) * 0.55
    n_rocks += 1
    if n_rocks >= 140:
        break
finish('ptBoulders', ROCKS, MATS_K['rock'], smooth_sides=False)

# ------------------------------------------------------------------ the Shöl: its wall, corner towers and gates, its houses
for x0, y0, x1, y1 in ((-WX, SW - 3.0, WX, SW), (-WX, SW - 3.0, -WX + 3.0, -44.0), (WX - 3.0, SW - 3.0, WX, -44.0)):
    K.box('white', x0, y0, x1, y1, -0.5, 9.0)
    K.band('penbey', rect(x0, y0, x1, y1), 7.6, 8.6, 0.15)
for sx in (-1, 1):
    loft('white', [(rect(sx * WX - 6.0, SW - 7.5, sx * WX + 6.0, SW + 4.5), -0.5), (rect(sx * WX - 4.8, SW - 6.3, sx * WX + 4.8, SW + 3.3), 12.0)])
    K.band('penbey', rect(sx * WX - 4.8, SW - 6.3, sx * WX + 4.8, SW + 3.3), 10.0, 11.4, 0.2)
for gx, gw, gh in ((0.0, 16.0, 15.0), (-50.0, 9.0, 11.0), (50.0, 9.0, 11.0)):
    loft('white', [(rect(gx - gw / 2 - 1.0, SW - 9.0, gx + gw / 2 + 1.0, SW + 3.0), -0.5), (rect(gx - gw / 2, SW - 8.0, gx + gw / 2, SW + 2.0), gh)])
    K.band('penbey', rect(gx - gw / 2, SW - 8.0, gx + gw / 2, SW + 2.0), gh - 2.6, gh - 0.8, 0.2)
    K.band('white', offset_outline(rect(gx - gw / 2, SW - 8.0, gx + gw / 2, SW + 2.0), -0.5), gh, gh + 0.8, 0.5)
    K.opening('frame', gx, SW - 8.78, 0.0, gw * 0.32 + 1.0, gh * 0.42 + 0.6, 0.0, -1.0, 'rect', 0.5)
    K.opening('glass', gx, SW - 8.78, 0.0, gw * 0.32, gh * 0.42, 0.0, -1.0, 'rect', 0.6)
    for sx in (-1, 1):
        gyaltsen(gx + sx * (gw / 2 - 0.8), SW - 7.2, gh + 0.8)
    if gx == 0.0:
        golden_hall(0.0, SW - 3.0, 7.0, 5.0, gh + 0.8, 2.6)
OCC = []
for _ in range(900):
    w, d = rng.uniform(8.0, 15.0), rng.uniform(7.0, 9.4)
    cx, cy = rng.uniform(-WX + 4.0 + w / 2, WX - 4.0 - w / 2), rng.uniform(SW + 3.5 + d / 2, -46.0 - d / 2)
    if abs(cx) < 6.0 + w / 2 or abs(abs(cx) - 50.0) < 5.0 + w / 2 or abs(cy + 64.0) < 3.6 + d / 2 or ground(cx, cy + d / 2 + 2.0) > 6.0:
        continue
    if any(abs(cx - ox) < (w + ow) / 2 + 1.4 and abs(cy - oy) < (d + od) / 2 + 1.4 for ox, oy, ow, od in OCC):
        continue
    OCC.append((cx, cy, w, d))
    if len(OCC) >= 40:
        break
for cx, cy, w, d in OCC:
    h, role = rng.uniform(6.0, 10.0), rng.choice(('white', 'white', 'white', 'ochre'))
    zg = ground(cx, cy - d / 2)
    K.box(role, cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2, zg - 1.5, zg + h)
    K.band('penbey', rect(cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2), zg + h - 0.9, zg + h - 0.2, 0.12)
    K.band(role, offset_outline(rect(cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2), -0.35), zg + h, zg + h + 0.6, 0.35)
    for k in range(rng.randint(1, 3)):
        for f in range(int(h / 3.3)):
            xx = cx - w / 2 + w * (k + 0.5) / 3 + rng.uniform(-0.6, 0.6)
            K.opening('frame', xx, cy - d / 2, zg + 1.2 + 3.3 * f, 1.8, 1.9, 0.0, -1.0, 'trap', 0.35)
            K.opening('glass', xx, cy - d / 2, zg + 1.45 + 3.3 * f, 1.0, 1.4, 0.0, -1.0, 'rect', 0.45)

# ------------------------------------------------------------------ the square: the chorten, the incense burners, the prayer wheel galleries, poplars
CX, CY = -34.0, -104.0                                                                              # the white chorten
K.box('white', CX - 6.5, CY - 6.5, CX + 6.5, CY + 6.5, -0.3, 1.4)
K.box('white', CX - 5.2, CY - 5.2, CX + 5.2, CY + 5.2, 1.4, 2.8)
K.box('white', CX - 4.0, CY - 4.0, CX + 4.0, CY + 4.0, 2.8, 4.1)
bm = DRUMS.setdefault('whiteR', bmesh.new())
for r0, r1, z0, z1 in ((3.6, 3.9, 4.1, 4.7), (3.9, 3.0, 4.7, 9.0)):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=r0 * S, radius2=r1 * S, depth=(z1 - z0) * S, matrix=Matrix.Translation(PL.p(CX, CY, (z0 + z1) / 2)))
K.blob('white', CX, CY, 9.0, 3.0, 0.55)
K.box('white', CX - 1.4, CY - 1.4, CX + 1.4, CY + 1.4, 10.0, 11.4)
for k in range(9):
    drum('gold', CX, CY, 1.25 - 0.1 * k, 11.4 + 0.62 * k, 11.4 + 0.62 * k + 0.5)
K.blob('gold', CX, CY, 17.4, 0.55, 1.0)
K.blob('gold', CX, CY, 18.2, 0.35, 1.6)
for sx in (-1, 1):                                                                                 # incense burners, their smoke
    bx, by = sx * 17.0, -92.0
    drum('whiteR', bx, by, 1.6, -0.2, 1.4)
    K.blob('white', bx, by, 2.4, 1.5, 1.0)
    drum('whiteR', bx, by, 0.5, 3.4, 4.4)
    for k in range(5):
        K.blob('smoke', bx + 0.6 * k, by + 0.3 * k, 5.2 + 1.5 * k, 0.9 + 0.35 * k, 1.2)
GY0 = SW - 5.0
for xa, xb in ((12.0, 43.0), (57.0, 76.0), (-43.0, -12.0), (-76.0, -57.0)):                                                     # the galleries of prayer wheels along the wall
    K.box('roof', xa - 0.6, GY0 - 3.6, xb + 0.6, SW - 3.0, 3.2, 3.7)
    for k in range(int((xb - xa) / 3.0) + 1):
        x = xa + 3.0 * k
        K.box('post', x - 0.2, GY0 - 3.0, x + 0.2, GY0 - 2.6, -0.2, 3.2)
    for k in range(int((xb - xa) / 1.5)):
        drum('wheel', xa + 0.75 + 1.5 * k, GY0 - 0.6, 0.52, 0.6, 2.0, segs=10)
TREES = []
for cx, cy, n in ((-104.0, -66.0, 5), (106.0, -64.0, 5), (-114.0, -46.0, 4), (116.0, -44.0, 4), (-124.0, -28.0, 3), (126.0, -26.0, 3)):
    for _ in range(n):
        x, y = cx + rng.uniform(-8.0, 8.0), cy + rng.uniform(-8.0, 8.0)
        if PL.r(x, y) < REACH - 7.0:
            TREES.append((x, y, rng.uniform(11.0, 15.0)))
mb = bpy.data.metaballs.new('ptPoplars')
mb.resolution = mb.render_resolution = 0.0022
for x, y, h in TREES:
    z = ground(x, y)
    K.box('trunk', x - 0.3, y - 0.3, x + 0.3, y + 0.3, z - 0.3, z + h * 0.3)
    for f, rf in ((0.3, 0.8), (0.45, 1.0), (0.6, 0.95), (0.75, 0.75), (0.9, 0.45)):
        for _ in range(2):
            el = mb.elements.new(type='ELLIPSOID')
            el.co = PL.p(x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.6, 0.6), z + h * f)
            el.radius = 1.6 * 2.0 * rf * S
            el.size_z = 1.8
mb.materials.append(material('ptPoplarLeaf', '#7d9a45', 0.85, vary='#8aa64f', vary_scale=300, bump=0.6, bump_scale=2000, emission=('#7d9a45', 0.15)))
bpy.context.collection.objects.link(bpy.data.objects.new('ptPoplars', mb))

# ------------------------------------------------------------------ build; pilgrims
finish('ptWhiteRound', DRUMS.pop('whiteR'), MATS_K['white'], smooth_sides=True)
for role, bm in DRUMS.items():
    finish(f'ptDrum{role}', bm, MATS_K[role], smooth_sides=True)
K.build(MATS_K, 'pt')
spots = [s_ for s_ in STAIR_PEOPLE]
for _ in range(70):                                                                                # walking the kora along the wall and through the square
    x, y = rng.uniform(-WX, WX), rng.uniform(SW - 12.0, SW - 9.0)
    spots.append((x, y, ground(x, y)))
for _ in range(110):
    x, y = rng.uniform(-100.0, 100.0), rng.uniform(-125.0, SW - 12.0)
    if math.hypot(x - CX, y - CY) > 9.0 and PL.r(x, y) < REACH - 5.0:
        spots.append((x, y, ground(x, y)))
for _ in range(40):
    x, y = rng.choice((0.0, -50.0, 50.0)) + rng.uniform(-2.5, 2.5), rng.uniform(SW + 2.0, -46.0)
    spots.append((x, y, ground(x, y)))
for _ in range(16):
    x, y = rng.uniform(-WX + 4.0, WX - 4.0), rng.uniform(-66.0, -62.0)
    spots.append((x, y, ground(x, y)))
K.people(spots, PL.people_scale(1.5), seed=1645)

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('potala-palace')
