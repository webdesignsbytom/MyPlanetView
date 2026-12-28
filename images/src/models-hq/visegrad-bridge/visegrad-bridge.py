# The Mehmed Paša Sokolović Bridge at Višegrad in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres
# and seen from upstream, the bridge drawn across the whole tile: Sinan's eleven pointed Ottoman arches of pale stone over
# the emerald Drina, each ring of voussoirs standing proud with its keystone, the soffits lined; the piers' pointed
# cutwaters upstream with their footings, string courses and sloped hoods, polygonal buttresses downstream; a small
# pointed relieving opening right through the spandrel over every pier in its stone surround; the cornice, the road and
# the parapets in coursed ashlar with their coping. At mid-span the kapija over the sixth pier: on the camera's side the
# sofa, a terrace raised two steps on its corbelled projection over the cutwater, its stone benches round three sides;
# across the road on its polygonal buttress the portal wall with the tarih, the marble inscription in its pointed niche
# and the second plaque above. On the left bank the ramp turning at a right angle on its four arches down to its little
# square. The Drina is the ground's own level surface, matte at the rim, between real banks of shingle with pebbles and
# stone with boulders. On the right bank the mosque: real recessed windows with their grilles, lintels and tympana, the
# portal in its orders and frame, the tiled pyramid roof in courses, the minaret's polygonal shaft with its slits, the
# šerefe on its corbelled rings with its balustrade and door, the lead pencil cap in courses and the gilt alem; its
# graveyard of nišani among cypresses. Ottoman houses up the bank: stone ground floors with barred windows and doors,
# whitewashed upper floors overhanging on joists and struts, real recessed windows with shutters, hipped roofs of tiles
# in courses with chimneys. The valley's wooded slopes rise behind on both banks; poplars and cypresses as grouped
# columnar crowns. People on the bridge, the sofa, the ramp and the banks.
# Run: blender -b --factory-startup -P visegrad-bridge.py -- visegrad-bridge-1024.png 1024 visegrad-bridge.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood

setup(base=False)
S = 0.0185
TH = math.radians(-4.0)                    # the bridge's line on the tile: 28 degrees off the screen's level, the ramp's end nearer
CT, ST = math.cos(TH), math.sin(TH)
UC, VC = -2.6, -12.8                       # the tile's middle in the bridge's frame (metres)
PL = Plan(S, (UC, VC))
K = Kit(PL)
rng = random.Random(1577)


def to_tile(u, v):
    """A point in the bridge's frame (u along it from the left bank, v across it, downstream positive) on the tile."""
    x, y = (u - UC) * S, (v - VC) * S
    return x * CT - y * ST, x * ST + y * CT


def to_local(x, y):
    return (x * CT + y * ST) / S + UC, (-x * ST + y * CT) / S + VC


def r_tile(u, v):
    return math.hypot(u - UC, v - VC) * S


# ------------------------------------------------------------------ materials
STONE = cavity(ashlar('vbStone', '#dad2bf', '#b4ab97', '#cec5b1', 1.3, 0.55, S), 0.02, 0.45)
TRIM = cavity(material('vbTrim', '#e4ddcc', 0.8, vary='#d8d0bd', vary_scale=1.0 / (0.6 * S), bump=0.2, bump_scale=1.0 / (0.08 * S)), 0.02, 0.5)
VOUSS = [cavity(material(f'vbVoussoir{k}', c, 0.82, vary=v, vary_scale=1.0 / (0.5 * S), bump=0.25, bump_scale=1.0 / (0.06 * S)), 0.02, 0.5)
         for k, (c, v) in enumerate((('#cdc4ae', '#c2b9a3'), ('#e2dbc9', '#d7cfbc')))]
SOFFIT = material('vbSoffit', '#dcd4c1', 0.85, vary='#d0c8b4', vary_scale=1.0 / (0.8 * S), bump=0.15, bump_scale=1.0 / (0.1 * S))
WET = cavity(material('vbWet', '#a8a08e', 0.8, vary='#978f7e', vary_scale=1.0 / (0.6 * S), bump=0.3, bump_scale=1.0 / (0.08 * S)), 0.02, 0.5)
PAVE = cavity(masonry('vbPave', '#aaa291', '#7c7568', scale=1.0 / (0.45 * S), rough=0.88, vary='#9e9685'), 0.02, 0.6)
MARBLE = material('vbMarble', '#f5f2ea', 0.35, vary='#ece8de', vary_scale=1.0 / (0.4 * S))
LETTER = material('vbLetter', '#8c867a', 0.6)
WATER = material('vbDrina', '#175a43', 0.45, vary='#1e654c', vary_scale=4, bump=0.03, bump_scale=90)
SHINGLE = material('vbShingle', '#cbc2ae', 0.92, vary='#b6ac97', vary_scale=60, bump=0.5, bump_scale=500)
BANK = cavity(rubble('vbBank', '#a69d8a', '#6f685c', 0.9, 0.45, S, vary='#91897a'), 0.02, 0.55)
GRASS = material('vbGrass', '#6f9c45', 0.9, vary='#7aa64c', vary_scale=6, bump=0.15, bump_scale=320)
FOREST = material('vbForest', '#557f39', 0.92, vary='#4c7434', vary_scale=8, bump=0.2, bump_scale=300)
PLASTER = cavity(material('vbPlaster', '#f3eee3', 0.85, vary='#e9e3d6', vary_scale=1.0 / (1.5 * S), bump=0.12, bump_scale=1.0 / (0.1 * S)), 0.02, 0.6)
HSTONE = cavity(rubble('vbHouseStone', '#bcb19b', '#857c6d', 0.6, 0.35, S, vary='#aa9f89'), 0.02, 0.5)
TIMBER = material('vbTimber', '#5e4029', 0.75, vary='#523722', vary_scale=1.0 / (0.3 * S))
SHUT = material('vbShutter', '#70502f', 0.7, vary='#654629', vary_scale=1.0 / (0.3 * S))
SHUTG = material('vbShutterGreen', '#4f6c4e', 0.7, vary='#456146', vary_scale=1.0 / (0.3 * S))
TILE = cavity(material('vbTile', '#b85c3b', 0.75, vary='#a54f32', vary_scale=1.0 / (0.8 * S), bump=0.2, bump_scale=1.0 / (0.12 * S)), 0.02, 0.5)
RIDGE = material('vbRidge', '#9f4b2f', 0.75)
DOOR = material('vbDoor', '#5a3b25', 0.7, vary='#4e321f', vary_scale=1.0 / (0.3 * S))
IRON = material('vbIron', '#2e2e30', 0.45, metallic=0.5)
LEAD = cavity(material('vbLead', '#7d868d', 0.45, metallic=0.35, vary='#70787f', vary_scale=1.0 / (0.6 * S)), 0.02, 0.5)
LEADROLL = material('vbLeadRoll', '#8e979e', 0.4, metallic=0.4)
GILT = material('vbGilt', '#caa34f', 0.35, metallic=0.7)
MSTONE = cavity(ashlar('vbMinaret', '#ede7d9', '#cfc7b6', '#e4ddcd', 0.9, 0.45, S), 0.02, 0.5)
NISAN = material('vbNisan', '#eeeae1', 0.6, vary='#e2ddd2', vary_scale=1.0 / (0.3 * S))
ROLES = {'stone': STONE, 'trim': TRIM, 'v0': VOUSS[0], 'v1': VOUSS[1], 'soffit': SOFFIT, 'wet': WET, 'pave': PAVE, 'marble': MARBLE,
         'letter': LETTER, 'plaster': PLASTER, 'hstone': HSTONE, 'timber': TIMBER, 'shutter': SHUT, 'shutterG': SHUTG, 'tile': TILE,
         'ridge': RIDGE, 'door': DOOR, 'iron': IRON, 'lead': LEAD, 'leadRoll': LEADROLL, 'gilt': GILT, 'mstone': MSTONE, 'glass': M['window'],
         'nisan': NISAN}

# ------------------------------------------------------------------ the plan of the bridge (metres; u = 0 at the kapija's pier)
SPANS = [7.6, 8.2, 8.7, 9.0, 9.4, 9.7, 9.9, 9.5, 9.2, 8.7, 8.2]
PW, KPW, AB, RW = 2.8, 3.6, 1.6, 5.6
KP = 5                                     # the kapija stands on the sixth pier
BW = 3.8                                   # half the bridge's width
ZS, ZBOT = 5.0, -1.5                       # the arches spring at ZS over the water; foundations below it
DE, DK = 12.4, 16.2                        # the road at the bridge's ends and at the kapija
ARCH, PIERS = [], []
u_ = -(sum(SPANS[:KP + 1]) + KP * PW + KPW / 2)
UA0 = u_
for k_, s_ in enumerate(SPANS):
    ARCH.append((u_, u_ + s_))
    u_ += s_
    if k_ < len(SPANS) - 1:
        PIERS.append((u_, u_ + (KPW if k_ == KP else PW)))
        u_ += KPW if k_ == KP else PW
UA1 = u_
UR1 = UA0 - AB                             # the ramp's inner face
UR0 = UR1 - RW                             # the corner's and the ramp's outer face
UE1 = UA1 + AB + 2.5                       # where the road meets the right bank's knoll
VR = -31.0                                 # the ramp's foot


def deck(u):
    """The road's height: rising gently from the ends to the kapija, level over the corner at the ramp."""
    u = max(u, UR1)
    t = max(-1.0, min(1.0, u / (75.6 if u < 0 else 64.0)))
    return DE + (DK - DE) * (1.0 - t * t)


ZR0 = deck(UR1)
BL, BR, TR = 3.0, 3.6, deck(UE1)           # the left bank's top, the right bank's low bank, the knoll at the bridge's end


def ramp_top(v):
    if v >= -BW:
        return ZR0
    t = min(1.0, (-BW - v) / (-BW - VR))
    return ZR0 + (BL + 0.3 - ZR0) * t


# ------------------------------------------------------------------ the ground: the Drina between its banks, the valley's sides
def taper(u, v, band=0.3):
    return sst(0.0, band, 1.47 - r_tile(u, v))


def uL(v):
    return -53.0 + (-0.42 if v < 0 else 0.28) * v + 1.6 * math.sin(v * 0.07 + 1.0)


def uR(v):
    return 42.0 + (0.28 if v < 0 else -0.40) * v + 1.4 * math.sin(v * 0.06 + 2.0)


GROVE_OUT = [(-66.1, -62.0, -52.6, -42.5), (-57.0, -68.8, -44.5, -50.4)]   # the front of the two houses on the left bank stays open


def grove(u, v):
    """The orchards and woods on the left bank's flat in front of the ramp, round the rim."""
    if v > -40.0 or u > -34.0 or (UR0 - 6.0 < u < UR1 + 4.0 and v > -44.0):
        return False
    return not any(a < u < c and b < v < d for a, b, c, d in GROVE_OUT)


def ground_raw(u, v):
    """The ground's height in metres over the Drina at (u, v), and what it is, before the houses' terraces."""
    xl, xr = uL(v), uR(v)
    if xl < u < xr:
        return 0.0, 'water'
    if u <= xl:
        d = xl - u
        ws = 7.0 + 2.0 * math.sin(v * 0.045 + 0.5)
        if d < ws:
            return 0.07 + 0.5 * (d / ws) ** 1.4, 'shingle'
        if d < ws + 3.6:
            return 0.57 + (BL - 0.57) * sst(0.0, 3.6, d - ws), 'bank'
        e = d - ws - 3.6
        h = BL + 0.012 * e
        if (UR0 - 3.0 < u < UR1 + 2.0 and VR - 6.0 < v < VR + 1.0) or (UR1 < u < -50.0 and VR - 5.0 < v < VR - 1.0):
            return h, 'paving'
        hill = 20.0 * sst(2.0, 16.0, e) * sst(4.0, 24.0, v) * taper(u, v, 0.26)
        return h + hill, ('forest' if hill > 1.2 else 'grass')
    d = u - xr
    ws = 6.0 + 5.0 * sst(-4.0, -50.0, v)
    if d < ws:
        return 0.07 + 0.5 * (d / ws) ** 1.4, 'shingle'
    if d < ws + 3.6:
        return 0.57 + (BR - 0.57) * sst(0.0, 3.6, d - ws), 'bank'
    e = d - ws - 3.6
    knoll = (TR - BR) * sst(-30.0, -8.0, v) * sst(UA1 - 1.0, UA1 + 4.5, u) * taper(u, v, 0.18)
    side = (TR - BR) * sst(2.0, 16.0, v) * sst(2.0, 12.0, e) * taper(u, v, 0.22)
    hill = 14.0 * sst(8.0, 28.0, v) * sst(10.0, 20.0, e) * taper(u, v, 0.26)
    h = BR + 0.01 * e + max(knoll, side) + hill
    street = (u > UA1 + AB - 0.5 and abs(v) < 3.6) or (u > UA1 + 2.0 and -6.0 < v < 24.0 and abs(u - (UE1 + 3.0) - 0.15 * v) < 3.0)
    return h, ('paving' if street else ('forest' if hill > 1.2 else 'grass'))


HOUSES = [(48.5, 14.0, 55.0, 20.0, 31, 'shutter'), (48.5, 24.6, 54.5, 30.1, 32, 'shutterG'),
          (-67.0, 6.9, -61.0, 12.9, 34, 'shutter'), (-63.6, -53.0, -55.6, -44.5, 35, 'shutterG'), (-54.5, -59.8, -47.5, -52.4, 36, 'shutter')]
TERRACE = {}


def ground_m(u, v):
    """The ground with a level terrace cut under each house, eased out over 4 metres round it."""
    h, zone = ground_raw(u, v)
    if zone not in ('grass', 'forest', 'paving'):
        return h, zone
    for x0, y0, x1, y1, *_ in HOUSES:
        d = math.hypot(max(x0 - 1.5 - u, 0.0, u - x1 - 1.5), max(y0 - 1.5 - v, 0.0, v - y1 - 1.5))
        if d < 4.0:
            if (x0, y0) not in TERRACE:
                TERRACE[(x0, y0)] = ground_raw(0.5 * (x0 + x1), 0.5 * (y0 + y1))[0]
            h += (TERRACE[(x0, y0)] - h) * (1.0 - sst(0.0, 4.0, d))
    return h, zone


def H(x, y):
    return ground_m(*to_local(x, y))[0] * S


MATS = [GRASS, SHINGLE, BANK, WATER, FOREST, PAVE]
ZONE = {'grass': 0, 'shingle': 1, 'bank': 2, 'water': 3, 'forest': 4, 'paving': 5}


def pick(z, nz, x, y):
    zone = ground_m(*to_local(x, y))[1]
    if zone == 'grass' and nz < 0.55:
        return 2
    return ZONE[zone]


ground_tile(H, MATS, pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)


# ------------------------------------------------------------------ helpers: shapes on walls, openings, blocks
def rect(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def head_pts(uc, w, z, shape, n=10):
    """An opening's head from its left spring (uc - w/2, z) over to its right."""
    hw = w / 2
    if shape == 'rect':
        return [(uc - hw, z), (uc + hw, z)]
    if shape == 'round':
        return [(uc - hw * math.cos(math.pi * k / n), z + hw * math.sin(math.pi * k / n)) for k in range(n + 1)]
    R = 0.8 * w                                       # two-centred, slightly pointed
    cx = uc - hw + R
    ta = math.acos((uc - cx) / R)
    m = n // 2 + 1
    left = [(cx + R * math.cos(math.pi + (ta - math.pi) * k / (m - 1)), z + R * math.sin(math.pi + (ta - math.pi) * k / (m - 1))) for k in range(m)]
    return left + [(2 * uc - x, zz) for x, zz in reversed(left[:-1])]


def apex(w, shape):
    return {'rect': 0.0, 'round': w / 2}.get(shape, math.sqrt(0.64 * w * w - (0.8 * w - w / 2) ** 2))


def outline_pts(uc, w, z0, z1, shape):
    return [(uc - w / 2, z0), (uc + w / 2, z0)] + list(reversed(head_pts(uc, w, z1, shape)))


def band_pts(uc, wo, wi, z0, z1o, z1i, shape):
    """The U-shaped band between two openings (a frame, an arch's order), open at its foot."""
    outer = head_pts(uc, wo, z1o, shape)
    inner = head_pts(uc, wi, z1i, shape)
    return [(uc - wo / 2, z0)] + outer + [(uc + wo / 2, z0), (uc + wi / 2, z0)] + inner[::-1] + [(uc - wi / 2, z0)]


def wall(role, fx, fy, nx, ny, lo, hi, zb, zt, t, ops):
    """A wall's face from u = lo to hi, zb to zt: a skin t thick before its core, pierced right through by its
    openings ops [(uc, w, z0, z1, shape)] (z1 where the head springs), so the core shows at the back of each."""
    def piece(poly):
        if len(poly) >= 3:
            K.relief(role, fx, fy, nx, ny, -t - 0.05, 0.0, poly)
    cur = lo
    for uc, w, z0, z1, shape in sorted(ops):
        a, b = uc - w / 2, uc + w / 2
        if a > cur + 1e-4:
            piece(rect(cur, zb, a, zt))
        if z0 > zb + 1e-4:
            piece(rect(a, zb, b, z0))
        if z1 + apex(w, shape) < zt - 1e-4:
            piece([(a, z1)] + head_pts(uc, w, z1, shape)[1:-1] + [(b, z1), (b, zt), (a, zt)])
        cur = b
    if hi > cur + 1e-4:
        piece(rect(cur, zb, hi, zt))


def window(fx, fy, nx, ny, t, uc, w, z0, z1, shape, frame='timber', fw=0.14, bars=True, shutter=None, grille=False, sill=True, lintel=None):
    """What fills an opening of wall(): its glass at the back, a casement's bars, a frame and sill standing proud of the
    wall, shutters open on the wall beside it, an iron grille in its reveal; `lintel` (a height) splits a pointed one
    into a window and a plastered tympanum over a stone lintel."""
    R = lambda role, d0, d1, prof: K.relief(role, fx, fy, nx, ny, d0, d1, prof)
    top = z1 + apex(w, shape)
    R('glass', -t - 0.04, -t + 0.03, outline_pts(uc, w + 0.04, z0 - 0.02, z1, shape))
    zg = lintel if lintel else z1
    if lintel:
        R('trim', -t - 0.04, -0.1, rect(uc - w / 2 - 0.02, lintel, uc + w / 2 + 0.02, lintel + 0.16))
        R('plaster', -t - 0.04, -t + 0.12, outline_pts(uc, w + 0.04, lintel + 0.1, z1, shape))
    if bars:
        R(frame, -t - 0.02, -t + 0.1, rect(uc - 0.035, z0, uc + 0.035, zg))
        zm = z0 + 0.62 * (zg - z0)
        R(frame, -t - 0.02, -t + 0.1, rect(uc - w / 2, zm - 0.035, uc + w / 2, zm + 0.035))
    if grille:
        for k in range(1, 4):
            uu = uc - w / 2 + w * k / 4
            R('iron', -0.5 * t - 0.03, -0.5 * t + 0.03, rect(uu - 0.025, z0 - 0.05, uu + 0.025, zg + 0.02))
        R('iron', -0.5 * t - 0.03, -0.5 * t + 0.03, rect(uc - w / 2 - 0.03, (z0 + zg) / 2 - 0.025, uc + w / 2 + 0.03, (z0 + zg) / 2 + 0.025))
    R(frame, -0.05, 0.07, band_pts(uc, w + 2 * fw, w + 0.02, z0 - 0.01, z1 + (fw if shape == 'rect' else 0.0), z1 + (0.01 if shape == 'rect' else 0.0), shape))
    if sill:
        R(frame, -0.05, 0.16, rect(uc - w / 2 - fw - 0.08, z0 - 0.13, uc + w / 2 + fw + 0.08, z0 + 0.01))
    if shutter:
        for s in (-1, 1):
            a = uc + s * (w / 2 + fw + 0.03)
            b = a + s * (w / 2 + 0.02)
            u0, u1 = min(a, b), max(a, b)
            R(shutter, -0.02, 0.06, rect(u0, z0 - 0.02, u1, top + 0.02))
            for f in (0.22, 0.78):
                zz = z0 + f * (top - z0)
                R(shutter, 0.05, 0.09, rect(u0 + 0.04, zz - 0.05, u1 - 0.04, zz + 0.05))


def doorway(fx, fy, nx, ny, t, uc, w, z0, z1, shape, frame='trim', fw=0.28, orders=1):
    R = lambda role, d0, d1, prof: K.relief(role, fx, fy, nx, ny, d0, d1, prof)
    R('door', -t - 0.04, -t + 0.05, outline_pts(uc, w + 0.04, z0 - 0.02, z1, shape))
    for s in (-1, 1):
        u0, u1 = sorted((uc + s * 0.06, uc + s * (w / 2 - 0.1)))
        R('door', -t, -t + 0.11, rect(u0, z0 + 0.2, u1, z0 + 0.45 * (z1 - z0)))
        R('door', -t, -t + 0.11, rect(u0, z0 + 0.55 * (z1 - z0), u1, z1 - 0.12))
    for k in range(orders):
        wo = w + 2 * fw * (k + 1)
        wi = w + 0.02 + 2 * fw * k
        R(frame, -0.05, 0.1 + 0.12 * k, band_pts(uc, wo, wi, z0 - 0.02, z1 + (fw * (k + 1) if shape == 'rect' else 0.0),
                                                 z1 + (fw * k + 0.01 if shape == 'rect' else 0.0), shape))
    R(frame, -0.05, 0.5, rect(uc - w / 2 - fw * orders - 0.1, z0 - 0.2, uc + w / 2 + fw * orders + 0.1, z0 + 0.0))


def seg_box(role, a, b, za, zb, lo, hi, half):
    """A block from a to b (plan points) half wide each side of that line, its foot and top following the walk's heights
    za at a and zb at b (lo and hi above them): an upright stone on a sloping ramp stays upright."""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    nx, ny = -(b[1] - a[1]) / L * half, (b[0] - a[0]) / L * half
    bm = K.bm(role)
    fa = [bm.verts.new(PL.p(a[0] + sx * nx, a[1] + sx * ny, za + zz)) for sx, zz in ((-1, lo), (1, lo), (1, hi), (-1, hi))]
    fb = [bm.verts.new(PL.p(b[0] + sx * nx, b[1] + sx * ny, zb + zz)) for sx, zz in ((-1, lo), (1, lo), (1, hi), (-1, hi))]
    add_prism(bm, fa, fb)


def parapet(pts, zf, seed, t=0.5, h1=0.45, h2=0.38, cap=0.2):
    """A parapet in coursed ashlar along a line of plan points: two courses of blocks, their joints broken, real joints
    between them, the coping in long stones on top; zf(u, v) the walk's height."""
    pr = random.Random(seed)
    for a, b in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        at = lambda s: (a[0] + (b[0] - a[0]) * s / L, a[1] + (b[1] - a[1]) * s / L)
        n = max(1, int(L / 3.0))
        for j in range(n):
            p, q = at(L * j / n), at(L * (j + 1) / n)
            seg_box('stone', p, q, zf(*p), zf(*q), -0.15, h1 + h2 - 0.02, t / 2 - 0.05)
        for course, (z0, z1) in enumerate(((-0.1, h1), (h1, h1 + h2))):
            s = 0.0 if course == 0 else pr.uniform(0.4, 0.7)
            if s > 0.0:
                p, q = at(0.0), at(s)
                seg_box('stone', p, q, zf(*p), zf(*q), z0 + 0.015, z1 - 0.015, t / 2)
            while s < L - 0.05:
                e = min(L, s + pr.uniform(1.0, 1.6))
                if L - e < 0.5:
                    e = L
                p, q = at(s + (0.02 if s > 0 else 0.0)), at(e - (0.02 if e < L else 0.0))
                seg_box('stone', p, q, zf(*p), zf(*q), z0 + 0.015, z1 - 0.015, t / 2)
                s = e
        s = 0.0
        while s < L - 0.05:
            e = min(L, s + 1.9)
            if L - e < 0.6:
                e = L
            p, q = at(s + (0.015 if s > 0 else 0.0)), at(e - (0.015 if e < L else 0.0))
            seg_box('trim', p, q, zf(*p), zf(*q), h1 + h2, h1 + h2 + cap, t / 2 + 0.07)
            s = e


def post(u, v, z, h=1.25):
    K.box('stone', u - 0.36, v - 0.36, u + 0.36, v + 0.36, z - 0.15, z + h)
    K.box('trim', u - 0.44, v - 0.44, u + 0.44, v + 0.44, z + h - 0.02, z + h + 0.16)
    K.blob('trim', u, v, z + h + 0.3, 0.2, 1.1)


def tri_solid(role, pts, z0, z1):
    K.solid(role, pts, z0, z1)


def hood(role, base_a, base_b, tip, z0, z1):
    """A cutwater's sloped hood: from its point at z0 up to its back edge on the bridge's face at z1."""
    bm = K.bm(role)
    A = bm.verts.new(PL.p(*tip, z0))
    B1, B2 = bm.verts.new(PL.p(*base_a, z0)), bm.verts.new(PL.p(*base_b, z0))
    C1, C2 = bm.verts.new(PL.p(*base_a, z1)), bm.verts.new(PL.p(*base_b, z1))
    for f in ((A, B2, B1), (B1, B2, C2, C1), (A, B1, C1), (A, C2, B2), (A, C1, C2)):
        bm.faces.new(f)


def beam(role, a, b, w, h):
    """A bar w x h from a to b (plan points with heights), its h kept upright."""
    A, B = PL.p(*a), PL.p(*b)
    d = B - A
    side = d.cross(Vector((0, 0, 1)))
    if side.length < 1e-9:
        side = Vector((1, 0, 0))
    side.normalize()
    up = side.cross(d).normalized()
    sw, sh = side * (w * S / 2), up * (h * S / 2)
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(A + p) for p in (-sw - sh, sw - sh, sw + sh, -sw + sh)], [bm.verts.new(B + p) for p in (-sw - sh, sw - sh, sw + sh, -sw + sh)])


def loft(role, rings):
    bm = K.bm(role)
    vs = [[bm.verts.new(PL.p(x, y, z)) for x, y, z in r] for r in rings]
    n = len(rings[0])
    bm.faces.new(vs[0][::-1])
    bm.faces.new(vs[-1])
    for a, b in zip(vs, vs[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))


def coursed_hip(role, x0, y0, x1, y1, ze, pitch=30.0, ov=0.9, course=0.75, lip=0.09, ridge='ridge'):
    """A hipped roof (a pyramid on a square) of tiles laid in courses, each course a ring standing proud of the one above,
    ridge tiles up its hips and along its ridge, a timber soffit under its eaves. Returns the ridge's height."""
    tp = math.tan(math.radians(pitch))
    X0, Y0, X1, Y1 = x0 - ov, y0 - ov, x1 + ov, y1 + ov
    hmin = min(X1 - X0, Y1 - Y0) / 2
    z_e = ze - 0.05 - ov * tp
    n = max(2, round(hmin / course))
    for k in range(n):
        i0, i1 = hmin * k / n, min(hmin * (k + 1) / n, hmin - 0.03)

        def rr(i, z):
            return [(X0 + i, Y0 + i, z), (X1 - i, Y0 + i, z), (X1 - i, Y1 - i, z), (X0 + i, Y1 - i, z)]
        loft(role, [rr(i0, z_e + i0 * tp - 0.04), rr(i0, z_e + i0 * tp + lip), rr(i1, z_e + i1 * tp)])
    zr = z_e + (hmin - 0.03) * tp
    cx0, cy0, cx1, cy1 = X0 + hmin, Y0 + hmin, X1 - hmin, Y1 - hmin
    for (ex, ey), (rx, ry) in (((X0, Y0), (cx0, cy0)), ((X1, Y0), (cx1, cy0)), ((X1, Y1), (cx1, cy1)), ((X0, Y1), (cx0, cy1))):
        beam(ridge, (ex, ey, z_e + lip + 0.06), (rx, ry, zr + 0.08), 0.3, 0.2)
    if abs(cx1 - cx0) + abs(cy1 - cy0) > 0.1:
        beam(ridge, (cx0, cy0, zr + 0.08), (cx1, cy1, zr + 0.08), 0.34, 0.22)
    K.band('timber', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z_e - 0.2, z_e - 0.05, ov - 0.03)
    return zr


def coursed_spire(role, cx, cy, z0, rad0, h, sides, rot, n=12, lip=0.1, flare=1.35, rolls='leadRoll'):
    """A pencil roof on a polygon in courses of lead sheets, its foot flared, lead rolls up its edges. Returns its tip."""
    def ringp(rad, z):
        return [(cx + rad * math.cos(rot + 2 * math.pi * k / sides), cy + rad * math.sin(rot + 2 * math.pi * k / sides), z) for k in range(sides)]
    zs = [z0 + h * (k / n) ** flare for k in range(n + 1)]
    rs = [max(0.05, rad0 * (1 - k / n)) for k in range(n + 1)]
    for k in range(n):
        loft(role, [ringp(rs[k], zs[k] - 0.04), ringp(rs[k], zs[k] + lip), ringp(rs[k + 1], zs[k + 1])])
    for j in range(sides):
        a = rot + 2 * math.pi * j / sides
        pts = [(cx + (rs[k] + 0.04) * math.cos(a), cy + (rs[k] + 0.04) * math.sin(a), zs[k] + lip + 0.03) for k in range(n)]
        for p, q in zip(pts, pts[1:]):
            beam(rolls, p, q, 0.12, 0.1)
    return z0 + h


def poly_pts(cx, cy, r, sides, rot):
    return [(cx + r * math.cos(rot + 2 * math.pi * k / sides), cy + r * math.sin(rot + 2 * math.pi * k / sides)) for k in range(sides)]


def shaft(role, cx, cy, r, sides, rot, z0, z1, t, ops):
    """A polygonal shaft whose faces are real walls t thick round its core, pierced by openings {face: [...]}."""
    pts = poly_pts(cx, cy, r, sides, rot)
    ca = math.cos(math.pi / sides)
    K.solid(role, poly_pts(cx, cy, (r * ca - t) / ca, sides, rot), z0, z1 - 0.02)
    for k in range(sides):
        (ax, ay), (bx, by) = pts[k], pts[(k + 1) % sides]
        L = math.hypot(bx - ax, by - ay)
        nx, ny = (by - ay) / L, -(bx - ax) / L
        wall(role, (ax + bx) / 2, (ay + by) / 2, nx, ny, -L / 2, L / 2, z0, z1, t, ops.get(k, []))
        for o in ops.get(k, []):
            window((ax + bx) / 2, (ay + by) / 2, nx, ny, t, *o, frame='trim', fw=0.08, bars=False, sill=False)


# ------------------------------------------------------------------ the bridge's body: an elevation run across it, pierced over its piers
def arch_pts(xl, xr, zs, grow=0.0, n=12):
    """A slightly pointed Ottoman arch from xl to xr springing at zs, left to right (grow widens it)."""
    s = xr - xl
    e = PT * s
    r = s / 2 + e + grow
    xm = (xl + xr) / 2
    hgt = math.sqrt(r * r - e * e)
    pts = []
    t0, t1 = math.pi, math.atan2(hgt, -e)
    for j in range(n + 1):
        t = t0 + (t1 - t0) * j / n
        pts.append((xm + e + r * math.cos(t), zs + r * math.sin(t)))
    t0, t1 = math.atan2(hgt, e), 0.0
    for j in range(1, n + 1):
        t = t0 + (t1 - t0) * j / n
        pts.append((xm - e + r * math.cos(t), zs + r * math.sin(t)))
    return pts


PT = 0.12                                  # how pointed the arches are (their centres' offset over the span)
OW, OZ0, OSP = 1.0, 9.8, 11.1               # the relieving openings: width, sill, where the head springs


def top_line(a, b, lo=-0.15):
    n = max(2, int((b - a) / 1.2))
    return [(b - (b - a) * j / n, deck(b - (b - a) * j / n) + lo) for j in range(n + 1)]


def cut(k):
    pl, pr = PIERS[k]
    pc = (pl + pr) / 2
    return (pc, pc) if k == KP else (pc - OW / 2, pc + OW / 2)


for k, (xl, xr) in enumerate(ARCH):
    a = UR0 if k == 0 else cut(k - 1)[1]
    b = UE1 if k == len(ARCH) - 1 else cut(k)[0]
    prof = [(a, ZBOT), (xl, ZBOT), (xl, ZS)] + arch_pts(xl, xr, ZS)[1:-1] + [(xr, ZS), (xr, ZBOT), (b, ZBOT)] + top_line(a, b)
    K.prism_y('stone', -BW, BW, prof)
for k, (pl, pr) in enumerate(PIERS):
    if k == KP:
        continue
    pc = (pl + pr) / 2
    a, b = pc - OW / 2, pc + OW / 2
    K.prism_y('stone', -BW, BW, rect(a, ZBOT, b, OZ0))
    K.prism_y('stone', -BW, BW, [(a, OSP)] + head_pts(pc, OW, OSP, 'pointed')[1:-1] + [(b, OSP)] + top_line(a, b))


def on_face(role, sv, d0, d1, pts):
    """A shape of (u, z) points on the bridge's upstream (sv -1) or downstream (sv 1) face, d0 to d1 out from it."""
    K.relief(role, 0.0, sv * BW, 0.0, sv, d0, d1, pts if sv < 0 else [(-u, z) for u, z in pts])


# the arch rings: voussoirs in two tones, standing proud on both faces, a hair inside the soffit, a keystone at the point
for k, (xl, xr) in enumerate(ARCH):
    s = xr - xl
    e = PT * s
    r = s / 2 + e
    xm = (xl + xr) / 2
    hgt = math.sqrt(r * r - e * e)
    dep = 0.8 + 0.02 * s
    for h_, (cx, a0, a1) in enumerate(((xm + e, math.pi, math.atan2(hgt, -e)), (xm - e, math.atan2(hgt, e), 0.0))):
        nv = max(4, round(abs(a1 - a0) * r / 0.62))
        g = 0.012 / r * (1 if a1 > a0 else -1)
        for j in range(nv):
            t0 = a0 + (a1 - a0) * j / nv + g
            t1 = a0 + (a1 - a0) * (j + 1) / nv - g
            ri, ro = r - 0.03, r + dep + (0.12 if (j + h_) % 2 else 0.0)
            pts = [(cx + ri * math.cos(t0), ZS + ri * math.sin(t0)), (cx + ri * math.cos(t1), ZS + ri * math.sin(t1)),
                   (cx + ro * math.cos(t1), ZS + ro * math.sin(t1)), (cx + ro * math.cos(t0), ZS + ro * math.sin(t0))]
            for sv in (-1.0, 1.0):
                on_face('v0' if (j + h_ + k) % 2 else 'v1', sv, -0.15, 0.13, pts)
    zt = ZS + hgt
    ko = e * ((r + dep) / r - 1.0)
    key = [(xm, zt - 0.08), (xm + ko + 0.18, zt + dep * hgt / r - 0.05), (xm + 0.32, zt + dep + 0.35), (xm - 0.32, zt + dep + 0.35),
           (xm - ko - 0.18, zt + dep * hgt / r - 0.05)]
    for sv in (-1.0, 1.0):
        on_face('trim', sv, -0.15, 0.2, key)

# the soffits lined in a lighter stone, so the barrels in shadow don't go black
for xl, xr in ARCH:
    K.prism_y('soffit', -BW + 0.16, BW - 0.16, arch_pts(xl, xr, ZS, 0.02, 16) + list(reversed(arch_pts(xl, xr, ZS, -0.05, 16))))

# the relieving openings' surrounds and sills on both faces
for k, (pl, pr) in enumerate(PIERS):
    if k == KP:
        continue
    pc = (pl + pr) / 2
    for sv in (-1.0, 1.0):
        on_face('trim', sv, -0.1, 0.11, band_pts(pc, OW + 0.56, OW + 0.02, OZ0, OSP, OSP, 'pointed'))
        on_face('trim', sv, -0.1, 0.18, rect(pc - OW / 2 - 0.42, OZ0 - 0.2, pc + OW / 2 + 0.42, OZ0 + 0.01))

# the piers' footings at the water, the cutwaters upstream, the polygonal buttresses downstream
CW = 3.3
ZC = 7.7
for k, (pl, pr) in enumerate(PIERS):
    pc = (pl + pr) / 2
    hw = (pr - pl) / 2
    K.box('wet', pl - 0.18, -BW + 0.1, pr + 0.18, BW - 0.1, ZBOT, 0.45)
    cw = CW + (0.5 if k == KP else 0.0)
    a, b, tip = (pl + 0.03, -BW + 0.3), (pr - 0.03, -BW + 0.3), (pc, -BW - cw)
    tri_solid('stone', [a, b, tip], ZBOT, ZC if k != KP else 8.6)
    tri_solid('wet', [(pl - 0.22, -BW + 0.3), (pr + 0.22, -BW + 0.3), (pc, -BW - cw - 0.42)], ZBOT, 0.5)
    tri_solid('trim', [(pl - 0.1, -BW + 0.3), (pr + 0.1, -BW + 0.3), (pc, -BW - cw - 0.2)], ZS - 0.14, ZS + 0.14)
    zc = ZC if k != KP else 8.6
    tri_solid('trim', [(pl - 0.14, -BW + 0.3), (pr + 0.14, -BW + 0.3), (pc, -BW - cw - 0.26)], zc - 0.05, zc + 0.24)
    if k != KP:
        hood('stone', (pl + 0.03, -BW + 0.05), (pr - 0.03, -BW + 0.05), (pc, -BW - cw), zc + 0.2, zc + 1.9)
        bt = [(pl + 0.03, BW - 0.3), (pr - 0.03, BW - 0.3), (pr - 0.03, BW + 0.6), (pc + hw * 0.45, BW + 1.5), (pc - hw * 0.45, BW + 1.5), (pl + 0.03, BW + 0.6)]
        K.solid('stone', bt, ZBOT, ZS + 1.6)
        K.solid('wet', [(pl - 0.15, BW - 0.3), (pr + 0.15, BW - 0.3), (pr + 0.15, BW + 0.7), (pc + hw * 0.5, BW + 1.75), (pc - hw * 0.5, BW + 1.75),
                        (pl - 0.15, BW + 0.7)], ZBOT, 0.5)
        for j, (grow, z0) in enumerate(((0.12, ZS + 1.55), (-0.25, ZS + 1.85))):
            ring = [(pl + 0.03 - (grow if j == 0 else -0.3), BW - 0.3), (pr - 0.03 + (grow if j == 0 else -0.3), BW - 0.3),
                    (pr - 0.03 + (grow if j == 0 else -0.3), BW + 0.6 + grow), (pc + hw * 0.45 + grow * 0.5, BW + 1.5 + grow),
                    (pc - hw * 0.45 - grow * 0.5, BW + 1.5 + grow), (pl + 0.03 - (grow if j == 0 else -0.3), BW + 0.6 + grow)]
            K.solid('trim' if j == 0 else 'stone', ring, z0, z0 + 0.32)

# ------------------------------------------------------------------ the cornice, the road
for sv in (-1.0, 1.0):
    def strip(role, v0, v1, lo, hi, u0=UR0 - 0.3, u1=UE1, n=120):
        us = [u0 + (u1 - u0) * j / n for j in range(n + 1)]
        K.prism_y(role, v0, v1, [(uu, deck(uu) + lo) for uu in us] + [(uu, deck(uu) + hi) for uu in reversed(us)])
    lo_v, hi_v = sorted((sv * (BW - 0.25), sv * (BW + 0.34)))
    strip('trim', lo_v, hi_v, -0.62, -0.12)
    lo_v, hi_v = sorted((sv * (BW - 0.25), sv * (BW + 0.18)))
    strip('trim', lo_v, hi_v, -0.86, -0.6)
us_ = [UR1 - 0.47 + (UE1 - UR1 + 0.47) * j / 160 for j in range(161)]
K.prism_y('pave', -BW + 0.47, BW - 0.47, [(uu, deck(uu) - 0.4) for uu in us_] + [(uu, deck(uu) - 0.02) for uu in reversed(us_)])
# the corner's end cornice
K.prism_x('trim', UR0 - 0.34, UR0 + 0.25, [(-BW - 0.1, ZR0 - 0.62), (BW + 0.34, ZR0 - 0.62), (BW + 0.34, ZR0 - 0.12), (-BW - 0.1, ZR0 - 0.12)])

# ------------------------------------------------------------------ the ramp at a right angle on its four arches
RS, RP = 3.0, 1.5
RAMP_ARCHES = []
va = -BW - 1.4
for k in range(4):
    RAMP_ARCHES.append((va - RS, va))
    va -= RS + RP
RZB = BL - 1.2


def ramp_arch(vl, vr):
    vc = (vl + vr) / 2
    crown = ramp_top(vc) - 1.15
    return crown - math.sqrt((0.5 + PT) ** 2 - PT ** 2) * (vr - vl)


prof = [(-BW + 0.3, RZB), (-BW + 0.3, ZR0 - 0.15)]
nr = 40
prof += [(-BW - (-BW - VR) * j / nr, ramp_top(-BW - (-BW - VR) * j / nr) - 0.15) for j in range(1, nr + 1)]
prof.append((VR, RZB))
for vl, vr in reversed(RAMP_ARCHES):
    zs = ramp_arch(vl, vr)
    prof += [(vl, RZB), (vl, zs)] + arch_pts(vl, vr, zs, n=8)[1:-1] + [(vr, zs), (vr, RZB)]
K.prism_x('stone', UR0, UR1, prof)
for vl, vr in RAMP_ARCHES:
    zs = ramp_arch(vl, vr)
    K.prism_x('soffit', UR0 + 0.16, UR1 - 0.16, arch_pts(vl, vr, zs, 0.02, 10) + list(reversed(arch_pts(vl, vr, zs, -0.05, 10))))
    s = vr - vl
    e = PT * s
    r = s / 2 + e
    vm = (vl + vr) / 2
    hgt = math.sqrt(r * r - e * e)
    for h_, (cx, a0, a1) in enumerate(((vm + e, math.pi, math.atan2(hgt, -e)), (vm - e, math.atan2(hgt, e), 0.0))):
        nv = 4
        g = 0.012 / r * (1 if a1 > a0 else -1)
        for j in range(nv):
            t0 = a0 + (a1 - a0) * j / nv + g
            t1 = a0 + (a1 - a0) * (j + 1) / nv - g
            ri, ro = r - 0.03, r + 0.65 + (0.1 if (j + h_) % 2 else 0.0)
            pts = [(cx + ri * math.cos(t0), zs + ri * math.sin(t0)), (cx + ri * math.cos(t1), zs + ri * math.sin(t1)),
                   (cx + ro * math.cos(t1), zs + ro * math.sin(t1)), (cx + ro * math.cos(t0), zs + ro * math.sin(t0))]
            K.relief('v0' if (j + h_) % 2 else 'v1', UR0, 0.0, -1.0, 0.0, -0.15, 0.12, [(-vv, zz) for vv, zz in pts])
            K.relief('v0' if (j + h_) % 2 else 'v1', UR1, 0.0, 1.0, 0.0, -0.15, 0.12, pts)
for u0, u1 in ((UR0 - 0.34, UR0 + 0.25), (UR1 - 0.25, UR1 + 0.34)):
    vs_ = [-BW - (-BW - VR) * j / nr for j in range(nr + 1)]
    if u0 < UR0:
        vs_ = [BW + 0.34] + vs_
    K.prism_x('trim', u0, u1, [(vv, ramp_top(vv) - 0.62) for vv in vs_] + [(vv, ramp_top(vv) - 0.12) for vv in reversed(vs_)])
vs_ = [BW - 0.47 - (BW - 0.47 - VR) * j / 60 for j in range(61)]
K.prism_x('pave', UR0 + 0.47, UR1 - 0.47, [(vv, ramp_top(vv) - 0.4) for vv in vs_] + [(vv, ramp_top(vv) - 0.02) for vv in reversed(vs_)])
K.box('stone', UR0, VR - 0.6, UR1, VR + 0.05, RZB, BL + 0.28)

# ------------------------------------------------------------------ the parapets, their corner posts
zdeck = lambda u, v: deck(u)
zramp = lambda u, v: ramp_top(v)
PV = BW - 0.27
parapet([(UR1 + 0.25, -PV), (-3.3 - 0.36, -PV)], zdeck, 11)
parapet([(3.3 + 0.36, -PV), (UE1 - 0.4, -PV)], zdeck, 12)
parapet([(UR0 + 0.6, PV), (-3.0 - 0.36, PV)], zdeck, 13)
parapet([(3.0 + 0.36, PV), (UE1 - 0.4, PV)], zdeck, 14)
parapet([(UR0 + 0.27, PV - 0.33), (UR0 + 0.27, -BW + 0.02), (UR0 + 0.27, VR + 0.4)], zramp, 15)
parapet([(UR1 - 0.27, -BW - 0.1), (UR1 - 0.27, VR + 0.4)], zramp, 16)
for pu, pv, zf in ((UR0 + 0.27, PV, ZR0), (UR1 - 0.27, -PV, ZR0), (UR0 + 0.27, VR + 0.1, ramp_top(VR)), (UR1 - 0.27, VR + 0.1, ramp_top(VR)),
                   (UE1 - 0.1, -PV, deck(UE1)), (UE1 - 0.1, PV, deck(UE1)), (-3.3, -PV, deck(-3.3)), (3.3, -PV, deck(3.3)),
                   (-3.0, PV, deck(-3.0)), (3.0, PV, deck(3.0))):
    post(pu, pv, zf)

# ------------------------------------------------------------------ the kapija: the sofa on the camera's side, the portal across the road
DK0 = deck(0.0)
# the sofa's projection over the kapija pier's cutwater, its corbels, its floor raised two steps, its benches and parapet
K.box('stone', -2.2, -BW - 2.3, 2.2, -BW + 0.3, 8.5, DK0 - 1.3)
hood('stone', (-1.75, -BW - 2.25), (1.75, -BW - 2.25), (0.0, -BW - CW - 0.5), 8.8, 10.0)
for j in range(1, 4):
    K.box('trim' if j % 2 else 'stone', -2.4 - 0.18 * j, -BW - 2.4 - 0.3 * j, 2.4 + 0.18 * j, -BW + 0.3, DK0 - 1.3 + 0.33 * (j - 1), DK0 - 1.3 + 0.33 * j)
ZSOFA = DK0 + 0.36
K.box('stone', -3.3, -BW - 3.4, 3.3, -BW + 0.6, DK0 - 0.32, ZSOFA - 0.04)
K.box('pave', -3.25, -BW - 3.35, 3.25, -BW + 0.62, ZSOFA - 0.2, ZSOFA)
K.box('trim', -3.0, -BW + 0.55, 3.0, -BW + 0.95, DK0 - 0.3, DK0 + 0.18)
K.band('trim', [(-3.3, -BW - 3.4), (3.3, -BW - 3.4), (3.3, -BW + 0.6), (-3.3, -BW + 0.6)], DK0 - 0.55, DK0 - 0.3, 0.22)
zsofa = lambda u, v: ZSOFA
parapet([(-3.03, -BW + 0.02), (-3.03, -BW - 3.13), (3.03, -BW - 3.13), (3.03, -BW + 0.02)], zsofa, 21, h1=0.42, h2=0.3)
for u0, v0, u1, v1 in ((-2.75, -BW - 2.88, 2.75, -BW - 2.28), (-2.78, -BW - 2.28, -2.18, -BW + 0.1), (2.18, -BW - 2.28, 2.78, -BW + 0.1)):
    K.box('stone', u0 + 0.06, v0 + 0.06, u1 - 0.06, v1 - 0.06, ZSOFA - 0.05, ZSOFA + 0.36)
    K.box('trim', u0, v0, u1, v1, ZSOFA + 0.34, ZSOFA + 0.48)
# the portal's polygonal buttress downstream, its bay and the portal wall with the tarih
pl, pr = PIERS[KP]
bt = [(pl + 0.03, BW - 0.3), (pr - 0.03, BW - 0.3), (pr - 0.03, BW + 0.9), (1.2, BW + 2.1), (-1.2, BW + 2.1), (pl + 0.03, BW + 0.9)]
K.solid('stone', bt, ZBOT, DK0 - 1.3)
K.solid('wet', [(pl - 0.15, BW - 0.3), (pr + 0.15, BW - 0.3), (pr + 0.15, BW + 1.0), (1.3, BW + 2.35), (-1.3, BW + 2.35), (pl - 0.15, BW + 1.0)], ZBOT, 0.5)
K.solid('trim', [(pl - 0.1, BW - 0.3), (pr + 0.1, BW - 0.3), (pr + 0.1, BW + 1.0), (1.3, BW + 2.25), (-1.3, BW + 2.25), (pl - 0.1, BW + 1.0)],
        ZS - 0.14, ZS + 0.14)
for j in range(1, 4):
    K.box('trim' if j % 2 else 'stone', -2.2 - 0.25 * j, BW - 0.3, 2.2 + 0.25 * j, BW + 2.1 + 0.15 * j, DK0 - 1.3 + 0.33 * (j - 1), DK0 - 1.3 + 0.33 * j)
K.box('stone', -3.0, BW - 0.47, 3.0, BW + 2.6, DK0 - 0.32, DK0 - 0.07)
K.box('pave', -2.95, BW - 0.47, 2.95, BW + 1.65, DK0 - 0.2, DK0 - 0.025)
K.band('trim', [(-3.0, BW - 0.3), (3.0, BW - 0.3), (3.0, BW + 2.6), (-3.0, BW + 2.6)], DK0 - 0.55, DK0 - 0.3, 0.22)
parapet([(-2.75, BW + 0.02), (-2.75, BW + 1.62)], zdeck, 22)
parapet([(2.75, BW + 0.02), (2.75, BW + 1.62)], zdeck, 23)
PZ0, PZT = DK0 - 0.1, DK0 + 4.9
NW, NZ0, NSP = 1.8, DK0 + 0.55, DK0 + 2.1
K.box('stone', -3.0, BW + 2.0, 3.0, BW + 2.6, PZ0, PZT - 0.03)
wall('stone', 0.0, BW + 1.6, 0.0, -1.0, -3.0, 3.0, PZ0, PZT, 0.4, [(0.0, NW, NZ0, NSP, 'pointed')])
Rp = lambda role, d0, d1, prof: K.relief(role, 0.0, BW + 1.6, 0.0, -1.0, d0, d1, [(-u, z) for u, z in prof])
Rp('trim', -0.05, 0.12, band_pts(0.0, NW + 0.5, NW + 0.02, NZ0 - 0.02, NSP, NSP, 'pointed'))
Rp('trim', -0.05, 0.08, band_pts(0.0, NW + 1.6, NW + 1.2, NZ0 - 0.25, NSP + 2.0, NSP + 2.0 - 0.2, 'rect'))
Rp('trim', -0.05, 0.24, rect(-NW / 2 - 0.4, NZ0 - 0.22, NW / 2 + 0.4, NZ0 + 0.0))
for (pu0, pz0, pu1, pz1, d0, lines) in ((-0.62, DK0 + 0.85, 0.62, DK0 + 1.95, -0.4, 5), (-0.95, NSP + 1.55, 0.95, NSP + 2.15, 0.0, 3)):
    Rp('trim', d0 - 0.05, d0 + 0.08, rect(pu0 - 0.12, pz0 - 0.12, pu1 + 0.12, pz1 + 0.12))
    Rp('marble', d0 - 0.05, d0 + 0.13, rect(pu0, pz0, pu1, pz1))
    for j in range(lines):
        zz = pz1 - (pz1 - pz0) * (j + 0.6) / (lines + 0.2)
        ww = (pu1 - pu0) * (0.82 if j % 2 else 0.9)
        Rp('letter', d0 + 0.1, d0 + 0.16, rect(-ww / 2, zz - 0.035, ww / 2, zz + 0.035))
K.band('trim', [(-3.0, BW + 1.6), (3.0, BW + 1.6), (3.0, BW + 2.6), (-3.0, BW + 2.6)], PZT - 0.32, PZT, 0.18)
K.box('trim', -3.2, BW + 1.42, 3.2, BW + 2.78, PZT - 0.02, PZT + 0.16)
K.box('stone', -2.95, BW + 1.75, 2.95, BW + 2.45, PZT + 0.14, PZT + 0.42)
K.box('trim', -3.1, BW + 1.65, 3.1, BW + 2.55, PZT + 0.4, PZT + 0.56)


# ------------------------------------------------------------------ the Ottoman houses
def footing(x0, y0, x1, y1):
    hs = [ground_m(x, y)[0] for x in (x0, (x0 + x1) / 2, x1) for y in (y0, (y0 + y1) / 2, y1)]
    return min(hs), max(hs)


def house(x0, y0, x1, y1, seed, shutter='shutter', oh=0.8, door=True):
    """A Višegrad house: its ground floor of rubble stone with barred windows and its door in a stone surround, the
    whitewashed upper floor overhanging on joists and struts on the front and the river's side, its windows real
    recesses with frames, bars and open shutters, a hipped roof of tiles in courses with a chimney."""
    hr = random.Random(seed)
    g0, g1 = footing(x0, y0, x1, y1)
    zb, z1 = g0 - 0.6, g1 + 2.9
    t = 0.45
    K.box('hstone', x0 + t, y0 + t, x1, y1, zb, z1 - 0.03)
    L = x1 - x0
    ops = []
    n = max(2, int(L / 2.6))
    di = hr.randrange(n) if door else -1
    gfront = ground_m((x0 + x1) / 2, y0 - 0.5)[0]
    for i in range(n):
        uc = -L / 2 + L * (i + 0.5) / n
        if i == di and g1 - gfront < 0.9:
            ops.append((uc, 1.15, g1 + 0.02, g1 + (1.9 if hr.random() < 0.5 else 2.25), 'round' if hr.random() < 0.5 else 'rect'))
        else:
            ops.append((uc, 0.7, g1 + 1.15, g1 + 1.95, 'rect'))
    wall('hstone', (x0 + x1) / 2, y0, 0.0, -1.0, -L / 2, L / 2, zb, z1, t, ops)
    for o in ops:
        if o[1] > 1.0:
            doorway((x0 + x1) / 2, y0, 0.0, -1.0, t, *o)
        else:
            window((x0 + x1) / 2, y0, 0.0, -1.0, t, *o, frame='trim', fw=0.16, grille=True, bars=False)
    D = y1 - y0
    wops = [(-D / 2 + D * (i + 0.5) / 2 - 0.3, 0.7, g1 + 1.15, g1 + 1.95, 'rect') for i in range(2)]
    wall('hstone', x0, (y0 + y1) / 2, -1.0, 0.0, -D / 2, D / 2 - t - 0.05, zb, z1, t, wops)
    for o in wops:
        window(x0, (y0 + y1) / 2, -1.0, 0.0, t, *o, frame='trim', fw=0.16, grille=True, bars=False)
    # the upper floor out over the ground floor on joists, struts under its corners
    ox0, oy0, ox1, oy1 = x0 - oh, y0 - oh, x1 + 0.15, y1 + 0.15
    zu0, zu1 = z1 - 0.12, z1 + 2.95
    t2 = 0.32
    K.box('plaster', ox0 + t2, oy0 + t2, ox1, oy1, z1 - 0.1, zu1 - 0.03)
    up = [(ox0, oy0), (ox1, oy0), (ox1, oy1), (ox0, oy1)]
    K.band('timber', up, zu0, z1 + 0.22, 0.06)
    for k in range(int((x1 - x0) / 0.75) + 1):
        xx = x0 + 0.2 + k * 0.75
        if xx < x1 - 0.1:
            K.box('timber', xx - 0.09, oy0 - 0.12, xx + 0.09, y0 + 0.1, zu0 - 0.24, zu0 + 0.02)
    for k in range(int((y1 - y0) / 0.75) + 1):
        yy = y0 + 0.4 + k * 0.75
        if yy < y1 - 0.1:
            K.box('timber', ox0 - 0.12, yy - 0.09, x0 + 0.1, yy + 0.09, zu0 - 0.24, zu0 + 0.02)
    for xx in (x0 + 0.3, (x0 + x1) / 2, x1 - 0.3):
        beam('timber', (xx, y0 + 0.05, z1 - 1.45), (xx, oy0 + 0.25, zu0 - 0.2), 0.14, 0.14)
    for yy in ((y0 + y1) / 2, y1 - 0.3):
        beam('timber', (x0 + 0.05, yy, z1 - 1.45), (ox0 + 0.25, yy, zu0 - 0.2), 0.14, 0.14)
    Lu, Du = ox1 - ox0, oy1 - oy0
    for fx, fy, nx, ny, lo, hi, ln in (((ox0 + ox1) / 2, oy0, 0.0, -1.0, -Lu / 2, Lu / 2, Lu), (ox0, (oy0 + oy1) / 2, -1.0, 0.0, -Du / 2, Du / 2 - t2 - 0.05, Du)):
        m = max(2, int((hi - lo) / 1.55))
        wo = [(lo + (hi - lo) * (i + 0.5) / m, 0.82, z1 + 0.95, z1 + 2.15, 'rect') for i in range(m)]
        wall('plaster', fx, fy, nx, ny, lo, hi, zu0, zu1, t2, wo)
        for o in wo:
            window(fx, fy, nx, ny, t2, *o, frame='timber', fw=0.12, shutter=shutter)
    zr = coursed_hip('tile', ox0, oy0, ox1, oy1, zu1, pitch=31.0, ov=0.85)
    cx_, cy_ = x1 - 1.3, (y0 + y1) / 2 + 0.6
    K.box('plaster', cx_ - 0.35, cy_ - 0.35, cx_ + 0.35, cy_ + 0.35, zu1 - 0.3, zr + 0.6)
    K.box('trim', cx_ - 0.45, cy_ - 0.45, cx_ + 0.45, cy_ + 0.45, zr + 0.58, zr + 0.68)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box('timber', cx_ + sx * 0.3 - 0.05, cy_ + sy * 0.3 - 0.05, cx_ + sx * 0.3 + 0.05, cy_ + sy * 0.3 + 0.05, zr + 0.66, zr + 0.98)
    K.hip('tile', cx_ - 0.45, cy_ - 0.45, cx_ + 0.45, cy_ + 0.45, zr + 0.96, 0.4, over=0.12)
    return zr


for x0, y0, x1, y1, sd, sh in HOUSES:
    house(x0, y0, x1, y1, sd, sh)

# ------------------------------------------------------------------ the mosque and its minaret
MX0, MY0, MX1, MY1 = 50.3, -40.9, 59.3, -31.9
g0, g1 = footing(MX0 - 1.0, MY0 - 1.5, MX1, MY1)
MZB, MZF = g0 - 0.6, g1 + 0.6
MZT = MZF + 6.4
mt = 0.6
K.box('plaster', MX0 + mt, MY0 + mt, MX1, MY1, MZB, MZT - 0.03)
mol = [(MX0, MY0), (MX1, MY0), (MX1, MY1), (MX0, MY1)]
K.band('trim', mol, MZB, MZF - 0.02, 0.22)
K.band('trim', mol, MZF - 0.04, MZF + 0.14, 0.1)
ML, MD = MX1 - MX0, MY1 - MY0
fops = [(0.0, 1.4, MZF, MZF + 2.15, 'pointed'), (-2.9, 1.0, MZF + 0.9, MZF + 2.45, 'pointed'), (2.9, 1.0, MZF + 0.9, MZF + 2.45, 'pointed'),
        (-2.9, 0.72, MZF + 4.1, MZF + 4.9, 'pointed'), (2.9, 0.72, MZF + 4.1, MZF + 4.9, 'pointed'), (0.0, 0.72, MZF + 4.5, MZF + 5.2, 'pointed')]


def mosque_face(fx, fy, nx, ny, lo, hi, ops):
    cols = {}
    for o in ops:
        cols.setdefault(round(o[0], 2), []).append(o)
    # a wall of columns: each column's openings stacked, pieces between columns full height
    cur = lo
    def piece(poly):
        K.relief('plaster', fx, fy, nx, ny, -mt - 0.05, 0.0, poly)
    for uc in sorted(cols):
        stack = sorted(cols[uc], key=lambda o: o[2])
        w = max(o[1] for o in stack)
        a, b = uc - w / 2, uc + w / 2
        piece(rect(cur, MZB, a, MZT))
        zc = MZB
        for o in stack:
            oa, ob = uc - o[1] / 2, uc + o[1] / 2
            if oa > a + 1e-4:
                piece(rect(a, zc, oa, o[3]))
                piece(rect(ob, zc, b, o[3]))
            if o[2] > zc + 1e-4:
                piece(rect(oa, zc, ob, o[2]))
            nxt =[p for p in stack if p[2] > o[2]]
            zn = nxt[0][2] if nxt else MZT
            piece([(a, o[3]), (oa, o[3])] + head_pts(uc, o[1], o[3], o[4])[1:-1] + [(ob, o[3]), (b, o[3]), (b, zn), (a, zn)])
            zc = zn
        cur = b
    piece(rect(cur, MZB, hi, MZT))
    for o in ops:
        if o[1] > 1.2:
            doorway(fx, fy, nx, ny, mt, *o, frame='trim', fw=0.22, orders=3)
        elif o[2] < MZF + 2.0:
            window(fx, fy, nx, ny, mt, *o, frame='trim', fw=0.16, bars=False, grille=True, lintel=o[2] + 1.15)
        else:
            window(fx, fy, nx, ny, mt, *o, frame='trim', fw=0.12, bars=True)


mosque_face((MX0 + MX1) / 2, MY0, 0.0, -1.0, -ML / 2, ML / 2, fops)
wops = [(-2.2, 1.0, MZF + 0.9, MZF + 2.45, 'pointed'), (2.2, 1.0, MZF + 0.9, MZF + 2.45, 'pointed'),
        (-2.2, 0.72, MZF + 4.1, MZF + 4.9, 'pointed'), (2.2, 0.72, MZF + 4.1, MZF + 4.9, 'pointed')]
mosque_face(MX0, (MY0 + MY1) / 2, -1.0, 0.0, -MD / 2, MD / 2 - mt - 0.05, wops)
# the portal's frame round the door, a plaque over it, the steps up
Rm = lambda role, d0, d1, prof: K.relief(role, (MX0 + MX1) / 2, MY0, 0.0, -1.0, d0, d1, prof)
Rm('trim', -0.05, 0.42, band_pts(0.0, 3.3, 2.9, MZF - 0.05, MZF + 4.0, MZF + 3.8, 'rect'))
Rm('trim', -0.05, 0.3, rect(-1.45, MZF + 3.25, 1.45, MZF + 3.8))
Rm('marble', -0.05, 0.36, rect(-0.75, MZF + 3.32, 0.75, MZF + 3.72))
for j in range(3):
    K.box('trim', MX0 + ML / 2 - 1.8 + 0.1 * j, MY0 - 1.5 + 0.45 * j, MX0 + ML / 2 + 1.8 - 0.1 * j, MY0 + 0.05, MZB, MZF - 0.4 + 0.2 * j)
K.band('trim', mol, MZT - 0.36, MZT, 0.32)
K.band('trim', mol, MZT - 0.6, MZT - 0.34, 0.16)
MZR = coursed_hip('tile', MX0, MY0, MX1, MY1, MZT, pitch=29.0, ov=0.95)
K.blob('gilt', (MX0 + MX1) / 2, (MY0 + MY1) / 2, MZR + 0.45, 0.28)
beam('gilt', ((MX0 + MX1) / 2, (MY0 + MY1) / 2, MZR), ((MX0 + MX1) / 2, (MY0 + MY1) / 2, MZR + 1.1), 0.07, 0.07)

# the minaret: its square pedestal, the twelve-sided shaft with slits, the šerefe on corbels with its balustrade,
# the upper shaft with its door, the pencil cap in courses of lead and the gilt alem
NX, NY = MX1 + 1.45, MY0 + 2.0
N12 = -math.pi / 2 - math.pi / 12          # a face of the twelve-gon turned to the camera's side
K.box('mstone', NX - 1.5, NY - 1.5, NX + 1.5, NY + 1.5, MZB, MZT + 0.3)
K.band('trim', [(NX - 1.5, NY - 1.5), (NX + 1.5, NY - 1.5), (NX + 1.5, NY + 1.5), (NX - 1.5, NY + 1.5)], MZT, MZT + 0.32, 0.16)
K.band('trim', [(NX - 1.5, NY - 1.5), (NX + 1.5, NY - 1.5), (NX + 1.5, NY + 1.5), (NX - 1.5, NY + 1.5)], MZB, MZF + 0.1, 0.12)
K.solid('mstone', poly_pts(NX, NY, 1.5, 12, N12), MZT + 0.3, MZT + 0.9)
K.solid('trim', poly_pts(NX, NY, 1.62, 12, N12), MZT + 0.85, MZT + 1.05)
Z1 = MZT + 1.05
ZSE = Z1 + 16.0
slits = {}
for f in (10, 11, 0):
    for zz in (Z1 + 3.0, Z1 + 8.0, Z1 + 12.5):
        slits.setdefault(f, []).append((0.0, 0.16, zz, zz + 0.6, 'round'))
shaft('mstone', NX, NY, 1.22, 12, N12, Z1, ZSE, 0.28, slits)
for j in range(5):
    rr = 1.3 + 0.17 * j
    K.solid('trim' if j % 2 == 0 else 'mstone', poly_pts(NX, NY, rr, 24, 0.0), ZSE + 0.24 * j - 0.02, ZSE + 0.24 * (j + 1))
    for q in range(24):
        a = 2 * math.pi * (q + 0.5 * (j % 2)) / 24
        K.turned_box('trim', NX + (rr - 0.02) * math.cos(a), NY + (rr - 0.02) * math.sin(a), 0.16, 0.2, ZSE + 0.24 * j - 0.1, ZSE + 0.24 * j + 0.05, a)
ZB_ = ZSE + 1.2
K.solid('trim', poly_pts(NX, NY, 2.2, 24, 0.0), ZB_, ZB_ + 0.18)
for q in range(24):
    a = 2 * math.pi * q / 24
    K.turned_box('trim', NX + 2.02 * math.cos(a), NY + 2.02 * math.sin(a), 0.15, 0.15, ZB_ + 0.17, ZB_ + 1.0, a)
    a2 = a + math.pi / 24
    for zz in (ZB_ + 0.34, ZB_ + 0.96):
        K.turned_box('trim', NX + 2.02 * math.cos(a2) * math.cos(math.pi / 24), NY + 2.02 * math.sin(a2) * math.cos(math.pi / 24),
                     0.12, 2 * 2.02 * math.sin(math.pi / 24) + 0.04, zz, zz + 0.1, a2)
ZP1 = ZB_ + 3.5
shaft('mstone', NX, NY, 1.02, 12, N12, ZB_ + 0.17, ZP1, 0.24, {11: [(0.0, 0.4, ZB_ + 0.2, ZB_ + 1.5, 'round')]})
K.solid('trim', poly_pts(NX, NY, 1.16, 12, N12), ZP1 - 0.05, ZP1 + 0.18)
K.solid('trim', poly_pts(NX, NY, 1.28, 12, N12), ZP1 + 0.16, ZP1 + 0.3)
ZTIP = coursed_spire('lead', NX, NY, ZP1 + 0.28, 1.32, 7.6, 12, N12, n=13)
beam('gilt', (NX, NY, ZTIP - 0.3), (NX, NY, ZTIP + 2.2), 0.07, 0.07)
for zz, rb in ((ZTIP + 0.25, 0.2), (ZTIP + 0.75, 0.26), (ZTIP + 1.25, 0.17)):
    K.blob('gilt', NX, NY, zz, rb)
crest = [(NX + 0.38 * math.cos(a), NY, ZTIP + 2.0 + 0.38 * math.sin(a)) for a in [math.radians(200 + 20 * j) for j in range(8)]]
for p, q in zip(crest, crest[1:]):
    beam('gilt', p, q, 0.08, 0.08)

# the graveyard by the minaret: nišani with their turbans among cypresses
grng = random.Random(77)
NISANI = []
for j in range(14):
    for _ in range(40):
        gx, gy = grng.uniform(63.0, 67.0), grng.uniform(-46.0, -37.0)
        if all(math.hypot(gx - a, gy - b) > 1.1 for a, b in NISANI) and r_tile(gx, gy) < 1.33:
            NISANI.append((gx, gy))
            break
for j, (gx, gy) in enumerate(NISANI):
    gz = ground_m(gx, gy)[0]
    hh = grng.uniform(0.9, 1.4)
    K.box('nisan', gx - 0.14, gy - 0.1, gx + 0.14, gy + 0.1, gz - 0.3, gz + hh)
    if j % 2:
        K.blob('nisan', gx, gy, gz + hh + 0.12, 0.2, 0.8)
    else:
        K.box('nisan', gx - 0.18, gy - 0.13, gx + 0.18, gy + 0.13, gz + hh - 0.02, gz + hh + 0.08)

# ------------------------------------------------------------------ the Drina's long wooden boats, drawn up on the shingle and moored
def boat(cx, cy, a, z, length=7.5, width=1.5):
    """A flat-bottomed river boat: its hull lofted from bow to stern, hollow inside, three thwarts across it."""
    ca, sa = math.cos(a), math.sin(a)
    rings = []
    n = 9
    for j in range(n + 1):
        t = j / n
        s = -length / 2 + length * t
        w = width / 2 * (0.25 + 0.75 * math.sin(math.pi * (0.08 + 0.84 * t)) ** 0.6)
        lift = 0.35 * (abs(2 * t - 1) ** 3)
        sec = [(-w * 0.72, 0.0 + lift), (w * 0.72, 0.0 + lift), (w, 0.6 + lift * 1.4), (-w, 0.6 + lift * 1.4)]
        rings.append([(cx + ca * s - sa * q, cy + sa * s + ca * q, z + zz) for q, zz in sec])
    loft('timber', rings)
    inner = [(cx + ca * s - sa * q, cy + sa * s + ca * q) for s, q in ((-length * 0.36, -width * 0.36), (length * 0.36, -width * 0.36),
                                                                      (length * 0.36, width * 0.36), (-length * 0.36, width * 0.36))]
    K.solid('door', inner, z + 0.3, z + 0.52)
    for s in (-length * 0.2, 0.05, length * 0.22):
        p = (cx + ca * s, cy + sa * s)
        K.turned_box('shutter', p[0], p[1], 0.22, width * 0.9, z + 0.5, z + 0.58, a)


for vv, aa in ((-41.5, 66.0), (-47.6, 72.0)):
    uu = uL(vv) - 2.4
    boat(uu, vv, math.radians(aa), ground_m(uu, vv)[0] + 0.05)
boat(27.3, -27.1, math.radians(96.0), -0.18)

# ------------------------------------------------------------------ people on the bridge, the sofa, the ramp and the banks
prng = random.Random(4)
SPOTS = []
for _ in range(22):
    uu = prng.uniform(UR1 + 1.0, UE1 - 2.0)
    if abs(uu) > 3.6:
        SPOTS.append((uu, prng.uniform(-BW + 1.1, BW - 1.1), deck(uu)))
for uu, vv in ((-1.6, -BW - 1.4), (1.2, -BW - 2.0), (0.4, -BW - 0.6), (-0.6, BW + 0.9)):
    SPOTS.append((uu, vv, ZSOFA if vv < 0 else DK0 - 0.03))
for vv in (-9.0, -17.0, -24.0):
    SPOTS.append((UR0 + 2.0 + prng.uniform(0.0, 2.0), vv, ramp_top(vv)))
for uu, vv in ((-73.4, -31.6), (-71.2, -32.5), (-60.9, -18.0), (-60.0, -39.3), (36.0, -44.6), (33.0, -54.1), (53.0, -44.0), (56.5, -43.5),
               (64.9, 1.1), (67.1, -1.0), (51.9, 5.0)):
    SPOTS.append((uu, vv, ground_m(uu, vv)[0]))
K.people(SPOTS, PL.people_scale(1.5), seed=1571)

K.build(ROLES, 'vb')
R = Matrix.Rotation(TH, 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world


# ------------------------------------------------------------------ on the tile: woods on the valley's sides, poplars, cypresses, stones
AVOID = [(UR0 - 3.0, -BW - 6.0, UE1 + 2.0, BW + 4.0), (UR0 - 3.0, VR - 7.0, UR1 + 3.0, -BW), (MX0 - 3.0, MY0 - 12.0, NX + 2.5, MY1 + 1.5),
         (62.0, -47.0, 68.0, -36.0)] + [(x0 - 2.0, y0 - 2.5, x1 + 1.5, y1 + 1.5) for x0, y0, x1, y1, *_ in HOUSES]


def free(u, v, r=0.0):
    return not any(a - r < u < c + r and b - r < v < d + r for a, b, c, d in AVOID)


class Valley:
    """The tile's ground for scenery.wood(): heights, slope, room."""
    flat = False

    def __init__(self):
        self.taken = {}

    def z(self, x, y):
        return H(x, y)

    def ground(self, x, y, r=0.0):
        if r <= 0.0:
            return self.z(x, y)
        return min(self.z(x + r * i, y + r * j) for i, j in ((0, 0), (0.7, 0.7), (-0.7, 0.7), (0.7, -0.7), (-0.7, -0.7)))

    def slope(self, x, y, e=0.008):
        return math.hypot(self.z(x + e, y) - self.z(x - e, y), self.z(x, y + e) - self.z(x, y - e)) / (2 * e)

    def occupy(self, x, y, r):
        self.taken.setdefault((int(math.floor(x / 0.1)), int(math.floor(y / 0.1))), []).append((x, y, r))

    def clear(self, x, y, r=0.0, margin=0.03):
        if math.hypot(x, y) + r > 1.36:
            return False
        u, v = to_local(x, y)
        if ground_m(u, v)[1] not in ('grass', 'forest') or not free(u, v, r / S):
            return False
        cx, cy = int(math.floor(x / 0.1)), int(math.floor(y / 0.1))
        return not any(math.hypot(x - ox, y - oy) < 0.8 * (r + orr) for i in (-1, 0, 1) for j in (-1, 0, 1)
                       for ox, oy, orr in self.taken.get((cx + i, cy + j), ()))


LAND = Valley()
def wood_mask(x, y):
    u, v = to_local(x, y)
    return 1.0 if grove(u, v) else (ground_m(u, v)[0] - 6.0) / 8.0


wood(LAND, wood_mask, kind='broadleaf', size=0.045, density=1.25, cap=300, seed=1577, gaps=0.1)

CROWNS = {}


def crown_mat(name, c, v):
    return material(name, c, 0.85, vary=v, vary_scale=40.0, bump=0.35, bump_scale=120.0)


CMATS = [crown_mat('vbCypress', '#2f5530', '#3a6237'), crown_mat('vbPoplar', '#4f8636', '#5c9440'), crown_mat('vbLeaf', '#48792f', '#55873a')]
BLOBS = [[] for _ in CMATS]
TRUNKS = []


def column_tree(u, v, h, r, mi):
    """A cypress or a Lombardy poplar: crowns grouped up a column, never one smooth cone."""
    lr = random.Random(int(u * 100 + v * 7))
    gz = ground_m(u, v)[0]
    x, y = to_tile(u, v)
    TRUNKS.append((x, y, gz, r))
    n = max(5, int(h / (r * 0.75)))
    for k in range(n):
        t = k / (n - 1)
        rr = r * (0.62 + 0.42 * math.sin(math.pi * (0.12 + 0.62 * t))) * (1.0 - 0.55 * t * t)
        zc = gz + 1.0 + (h - 1.6) * t
        jx, jy = lr.uniform(-0.25, 0.25) * r, lr.uniform(-0.25, 0.25) * r
        BLOBS[mi].append((Vector((x + jx * S, y + jy * S, G + zc * S)), rr * S, 1.5))
        for _ in range(2):
            a = lr.uniform(0.0, 2 * math.pi)
            o = rr * 0.55
            BLOBS[mi].append((Vector((x + (jx + o * math.cos(a)) * S, y + (jy + o * math.sin(a)) * S, G + (zc + lr.uniform(-0.3, 0.3) * r) * S)),
                              rr * 0.62 * S, 1.35))


def leafy(u, v, h, r):
    lr = random.Random(int(u * 31 + v * 17))
    gz = ground_m(u, v)[0]
    x, y = to_tile(u, v)
    TRUNKS.append((x, y, gz, r * 0.8))
    cz = gz + h - r
    BLOBS[2].append((Vector((x, y, G + cz * S)), r * 0.8 * S, 0.8))
    for k in range(5):
        a = 2 * math.pi * k / 5 + lr.random()
        o = r * lr.uniform(0.45, 0.65)
        BLOBS[2].append((Vector((x + o * math.cos(a) * S, y + o * math.sin(a) * S, G + (cz - lr.uniform(0.1, 0.45) * r) * S)), r * lr.uniform(0.5, 0.65) * S, 0.8))


for u, v in ((64.0, -43.5), (66.5, -40.5), (64.8, -37.8), (56.0, -11.6), (45.0, 21.8), (57.8, 21.8), (-67.8, 13.8), (-60.0, 7.5)):
    if free(u, v, 0.4) or u > 63.0:
        column_tree(u, v, rng.uniform(9.0, 11.5), 1.05, 0)
for u, v in ((-66.9, -7.0), (-64.3, -10.5), (-65.6, -14.4), (-63.0, -18.3), (-64.3, -22.1), (-68.0, -26.0)):
    if free(u, v, 0.3) and r_tile(u, v) < 1.36:
        column_tree(u, v, rng.uniform(13.0, 16.0), 1.45, 1)
for u, v in ((-73.0, -36.8), (60.2, -25.1), (62.8, -18.8), (-66.0, -42.0)):
    if r_tile(u, v) < 1.35:
        leafy(u, v, rng.uniform(7.0, 8.5), rng.uniform(2.6, 3.2))
def orchard(where, u0, u1, v0, v1, step, seed):
    """Broadleaf trees on a jittered grid wherever `where(u, v)` says, off the houses, the paths and the rim."""
    orng = random.Random(seed)
    v = v0
    while v < v1:
        u = u0
        while u < u1:
            uu, vv = u + orng.uniform(-0.35, 0.35) * step, v + orng.uniform(-0.35, 0.35) * step
            rr = orng.uniform(2.1, 3.0)
            if where(uu, vv) and free(uu, vv, 2.6) and r_tile(uu, vv) + 1.15 * rr * S < 1.41 and ground_m(uu, vv)[1] in ('grass', 'forest') \
                    and orng.random() < 0.85:
                leafy(uu, vv, orng.uniform(6.0, 8.5), rr)
            u += step
        v += step


orchard(grove, -90.0, -36.0, -90.0, -38.0, 5.6, 1601)
orchard(lambda u, v: v > 27.0 or (u > 64.5 and v > -28.0), 40.0, 90.0, -28.0, 60.0, 6.0, 1602)
for n_, (mat, bl) in enumerate(zip(CMATS, BLOBS)):
    if bl:
        blob_cloud(f'vbCrowns{n_}', mat, bl, subdivisions=2)
bm = bmesh.new()
for x, y, gz, r in TRUNKS:
    bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=0.2 * r * S, radius2=0.12 * r * S, depth=2.2 * S,
                          matrix=Matrix.Translation((x, y, G + (gz + 0.8) * S)))
finish('vbTrunks', bm, M['trunk'], smooth_sides=True)

# the shingle's pebbles and the boulders at the foot of the stone banks
PEB = [material(f'vbPebble{k}', c, 0.8, vary=v, vary_scale=900) for k, (c, v) in enumerate((('#d9d2c2', '#cbc3b1'), ('#a9a294', '#9b9486'), ('#bfae95', '#b09f87')))]
peb = [[] for _ in PEB]
srng = random.Random(9)
for _ in range(16000):
    x, y = srng.uniform(-1.46, 1.46), srng.uniform(-1.46, 1.46)
    if math.hypot(x, y) > 1.44:
        continue
    u, v = to_local(x, y)
    if not free(u, v, 0.5):
        continue
    h, zone = ground_m(u, v)
    if zone == 'shingle' and srng.random() < 0.55:
        rr = srng.uniform(0.25, 0.55)
        peb[srng.randrange(3)].append((Vector((x, y, G + (h + 0.05) * S)), rr * S, 0.55))
    elif zone == 'bank' and h < 1.6 and srng.random() < 0.9:
        rr = srng.uniform(0.5, 0.95)
        peb[1 if srng.random() < 0.6 else 2].append((Vector((x, y, G + (h + 0.1) * S)), rr * S, 0.7))
for k, (mat, bl) in enumerate(zip(PEB, peb)):
    if bl:
        blob_cloud(f'vbPebbles{k}', mat, bl, subdivisions=1)

render('visegrad-bridge')
