# Singapore Botanic Gardens in the high-quality look (hq.py, parts.py), laid out in metres with the plan's +y running
# straight away from the camera. The Bandstand of 1930 on its knoll in the middle: the white octagonal cast-iron
# bandstand on its moulded podium with panelled faces and its flight of steps between cheek walls, eight fluted iron
# columns on pedestals with turned bases, collars and bell capitals, elliptical arched brackets between them with
# spindle fretwork and drops, the railing of balusters, the frieze with its rosettes and cornice, the scalloped
# valance under the eaves, and the tiered roof in courses of shingles with its hip rolls: a louvred clerestory, a
# second tier, the louvred lantern, its cap and the turned finial. The ring of Yellow Rain Trees round the knoll:
# short thick trunks forking into spreading limbs and branches, broad crowns of grouped blobs in four yellow-greens.
# Swan Lake in front, its water level with the turf and matte where it meets the rim: the Victorian cast-iron gazebo
# on its stone landing at the water's edge (columns, fretwork, railing, an ogee roof with ribs and a finial), the
# little island with its nibong palms, swans, water lilies and sedges. Burkill Hall to the right, the colonial
# bungalow of 1868 in the Orchid Garden: its white walls cut with real openings, louvred shutters and doors set back
# in them, glazed sashes with bars, architraves, sills and hoods, the two-storey loggia (an arcade below, columns and
# a balustrade above), string course, eaves on brackets and a hipped roof in courses of clay tiles with cement hips.
# The orchid beds and arches in front of it, tropical beds of gingers and heliconias, palms with real fronds, dark
# rainforest trees behind, winding paved paths with granite kerbs, visitors. The ground is one piece with the base.
# Run: blender -b --factory-startup -P botanic-gardens.py -- botanic-gardens-1024.png 1024 botanic-gardens.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import matte_twin
from parts import *
from mathutils import noise
from mathutils.kdtree import KDTree

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(5507)
PL = Plan(0.0625)
S = PL.S
REACH = PL.reach
TURN = Matrix.Rotation(math.radians(-32.0), 4, 'Z')        # the plan's +y runs straight away from the camera


def mt(name, c, rough, v=None, vs=10.0, bump=0.0, bs=120.0, **kw):
    M[name] = material(name, c, rough, vary=v, vary_scale=vs, bump=bump, bump_scale=bs, **kw)
    return M[name]


mt('sbIron', '#f5f3ee', 0.42, '#ebe8e0', 9, 0.04, 200)
mt('sbPlaster', '#ece5d6', 0.75, '#e0d8c8', 8, 0.14, 160)
mt('sbStone', '#d4cdbf', 0.8, '#c4bcad', 12, 0.25, 180)
mt('sbFloor', '#d6cbb8', 0.62, '#c7baa5', 14, 0.08, 200)
mt('sbRoof', '#a8b3ba', 0.58, '#9aa6ae', 9, 0.16, 240)
mt('sbRoof2', '#b4c2ba', 0.5, '#a8b7ae', 9, 0.08, 200)
mt('sbCore', '#5e574e', 0.9)
mt('sbLawn', '#72a845', 0.9, '#61983c', 6, 0.3, 260)
M['sbPave'] = ashlar('sbPave', '#d2c5ab', '#ab9d85', '#c8b99d', 0.9, 0.45, S)
mt('sbSoil', '#6a5139', 0.95, '#584330', 18, 0.55, 320)
mt('sbKerb', '#d4cec2', 0.8, '#c5beb1', 10, 0.2, 200)
mt('sbEdge', '#bfb6a4', 0.85, '#afa694', 10, 0.25, 200)
mt('sbWater', '#4c8c88', 0.07, '#579791', 3, 0.03, 40, coat=0.6)
M['sbWaterMatte'] = matte_twin(M['sbWater'])
mt('sbBark', '#7e705f', 0.9, '#6c5f51', 14, 0.5, 150)
M['sbPalmTrunk'] = banded(mt('sbPalmTrunk', '#9c8c77', 0.85, '#8b7b67', 10, 0.3, 120), 'Z', 1.0 / (0.22 * S), strength=0.5)
mt('sbFrond', '#5d9b3f', 0.75, '#4f8b37', 8, 0.25, 90)
mt('sbFrond2', '#4b8635', 0.75, '#3f7a2f', 8, 0.25, 90)
mt('sbDry', '#a68f57', 0.85, '#94804c', 8, 0.2, 90)
YEL = [mt(f'sbYellow{k}', c, 0.85, v, 9, 0.65, 95) for k, (c, v) in enumerate(
    (('#c6cd45', '#b6c240'), ('#abc03e', '#9db33a'), ('#90a937', '#839c33'), ('#d8d65a', '#cacb4f')))]
DARK = [mt(f'sbDark{k}', c, 0.85, v, 9, 0.5, 70) for k, (c, v) in enumerate(
    (('#3f7c37', '#367030'), ('#4f8e3e', '#447f36'), ('#356d31', '#2e612b')))]
mt('sbLeafA', '#3f8a40', 0.7, '#357a37', 8, 0.25, 90)
mt('sbLeafB', '#5aa046', 0.7, '#4e9140', 8, 0.25, 90)
mt('sbLeafC', '#2f7038', 0.7, '#296331', 8, 0.25, 90)
mt('sbPurple', '#9152b6', 0.6, '#8247a6', 6)
mt('sbLilac', '#c3a0de', 0.6, '#b590d2', 6)
mt('sbYellowF', '#f0c93e', 0.6, '#e4ba32', 6)
mt('sbOrange', '#eb8a34', 0.6, '#de7c2c', 6)
mt('sbWhiteF', '#f7f3ec', 0.6, '#ece6dc', 6)
mt('sbPad', '#4f8f3a', 0.6, '#478433', 6, 0.1, 100)
mt('sbSwan', '#f7f6f1', 0.55, '#eeece6', 6)
mt('sbBeak', '#e48a3c', 0.5)
mt('sbRockG', '#9a958b', 0.85, '#87827a', 6, 0.5, 80)
mt('sbHallWall', '#f2eee4', 0.75, '#e6e0d3', 9, 0.12, 160)
mt('sbHallTrim', '#e5ddcc', 0.7, '#d9d0bd', 9, 0.1, 160)
mt('sbLouvre', '#47604f', 0.6, '#3e5546', 10, 0.1, 150)
M['sbTile'] = banded(mt('sbTile', '#bf704b', 0.66, '#ab6040', 7, 0.18, 160), 'X', 1.0 / (0.32 * S), strength=0.3)
mt('sbRidge', '#ddd6c8', 0.7, '#d0c8b9', 9)
mt('sbHallFloor', '#cdbfa8', 0.6, '#bfb098', 12)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def nz(x, y, s, o=0.0):
    return noise.noise(Vector((x * s, y * s, o)))


# ------------------------------------------------------------------ the plan (metres): the knoll, Swan Lake, Burkill Hall, the paths and beds
K0 = (0.0, 2.5)                    # the Bandstand's knoll
LZ = 0.3                           # the lawns
KZ = LZ + 1.65                     # the knoll's flat top
LC = (-15.5, -12.0)                # Swan Lake's middle
WZ = -0.03                         # its water, a hair under the turf's top
ISLE = (-16.0, -13.0, 1.9)         # its island
BH = (13.2, -8.2)                  # Burkill Hall's middle, and its turn (its front to the camera's left)
PHI = math.radians(-30.0)
HS = 0.86                          # drawn a little smaller, so the Bandstand leads
ZH = 0.32                          # its ground
W2, D2 = 5.0, 4.25                 # its half width and half depth
A_P = 4.2                          # the Bandstand's podium (apothem)
ZF = KZ + 1.0                      # its floor
N_STEP, T_STEP = 6, 0.36           # its flight of steps, to the front
FOOT_Y = K0[1] - A_P - N_STEP * T_STEP


def lake_rb(a):
    return 7.6 * (1.0 + 0.1 * math.cos(2 * a - 0.9) + 0.06 * math.cos(3 * a + 1.3) + 0.035 * math.cos(5 * a + 0.4))


def lake_d(x, y):
    dx, dy = x - LC[0], y - LC[1]
    return math.hypot(dx, dy) - lake_rb(math.atan2(dy, dx))


def hall_local(x, y):
    dx, dy = x - BH[0], y - BH[1]
    c, s_ = math.cos(PHI), math.sin(PHI)
    return (c * dx + s_ * dy) / HS, (-s_ * dx + c * dy) / HS


def hall_world(lx, ly):
    c, s_ = math.cos(PHI), math.sin(PHI)
    return BH[0] + (c * lx - s_ * ly) * HS, BH[1] + (s_ * lx + c * ly) * HS


GA = math.radians(42.0)            # Swan Lake's gazebo, on its landing at the water's edge
GZ = (LC[0] + (lake_rb(GA) + 0.4) * math.cos(GA), LC[1] + (lake_rb(GA) + 0.4) * math.sin(GA))
GZ0 = 0.55                         # the landing's top
HALL_FOOT = hall_world(0.0, -D2 - 1.0)


def spline(ctrl, step=0.15):
    """A Catmull-Rom curve through the control points, a point about every `step` metres."""
    pts = [ctrl[0]] + list(ctrl) + [ctrl[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        n = max(2, int(math.dist(p1, p2) / step))
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                    + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t * t * t) for j in range(2)))
    out.append(tuple(ctrl[-1]))
    return out


PATHS = [
    (spline([(4.6, -26.5), (3.6, -21.0), (1.0, -16.0), (-0.6, -11.0), (-0.2, -6.6), (0.0, FOOT_Y + 0.05)]), 1.4),
    (spline([(-0.6, -11.0), (-3.0, -9.4), (-5.4, -7.5), (GZ[0] + 2.1, GZ[1])]), 1.0),
    (spline([(GZ[0], GZ[1] + 2.1), (-10.6, -2.4), (-13.5, -0.7), (-17.5, -0.4), (-21.0, -1.9), (-25.5, -3.8)]), 1.0),
    (spline([(1.0, -16.0), (4.5, -16.4), (7.8, -15.7), (9.6, -14.3), HALL_FOOT]), 1.1),
]
PKD = []
for pts, hw in PATHS:
    kd = KDTree(len(pts))
    for i, (x, y) in enumerate(pts):
        kd.insert((x, y, 0.0), i)
    kd.balance()
    PKD.append(kd)


def path_d(x, y, skip=-1):
    """How far a spot lies outside the nearest path (below 0 on it)."""
    best = 99.0
    for k, (kd, (pts, hw)) in enumerate(zip(PKD, PATHS)):
        if k != skip:
            best = min(best, kd.find((x, y, 0.0))[2] - hw)
    return best


BEDS = [(-4.1, -14.9, 2.3, 1.4, 0.35, 'tropic'), (4.2, -11.3, 2.0, 1.3, -0.4, 'tropic'), (-2.4, -20.2, 1.8, 1.15, 0.2, 'tropic'),
        (4.4, -5.7, 1.6, 1.0, 0.75, 'tropic'), (-6.9, -19.1, 1.5, 1.0, -0.5, 'tropic'), (8.1, -19.4, 3.0, 1.35, 0.12, 'orchid'),
        (12.5, -16.6, 1.6, 1.05, -0.5, 'orchid')]


def bed_q(x, y, b):
    cx, cy, rx, ry, a = b[:5]
    dx, dy = x - cx, y - cy
    u, v = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
    return math.hypot(u / rx, v / ry)


def in_bed(x, y):
    return any(abs(x - b[0]) < b[2] + 0.2 and abs(y - b[1]) < b[2] + 0.2 and bed_q(x, y, b) < 1.0 for b in BEDS)


def gh(x, y):
    """The ground (m above the turf's top): the lawns, the knoll, Burkill Hall's level, Swan Lake and its island, paths and beds."""
    rk = math.hypot(x - K0[0], y - K0[1])
    z = LZ + 0.09 * nz(x, y, 0.13) * smooth((rk - 4.6) / 2.5) + 1.65 * smooth((10.5 - rk) / 6.0)
    lx, ly = hall_local(x, y)
    out = max(abs(lx) - W2 - 1.6, abs(ly) - D2 - 1.6)
    if out < 2.0:
        z += (ZH - z) * smooth(1.0 - out / 2.0)
    d = lake_d(x, y)
    if d < 1.8:
        if d >= 0.0:
            z = WZ + (z - WZ) * math.sin(min(1.0, d / 1.8) * math.pi / 2)
        else:
            z = max(WZ - 0.6, WZ + 0.4 * d)
        ri = math.hypot(x - ISLE[0], y - ISLE[1])
        if ri < ISLE[2] + 2.0:
            z = max(z, WZ + 0.5 * (1.0 - (ri / ISLE[2]) ** 2))
        if z < -0.07:                                    # the lake's bed rises under the water near the rim
            z += (-0.07 - z) * smooth((math.hypot(x, y) - (REACH - 1.8)) / 1.2)
        return z
    if path_d(x, y) < 0.0:
        z -= 0.06
    elif in_bed(x, y):
        z += 0.12
    return z


def ground_z(x, y):
    """The ground as ground_tile lays it: gh, brought down to the turf's top at the rim."""
    z = gh(x, y)
    rin = PLINTH_R - 0.01
    r = math.hypot(x, y) * S
    if r > rin - 0.32:
        a = math.atan2(y, x)
        e = gh(rin * math.cos(a) / S, rin * math.sin(a) / S) * S
        if e > 0.0:
            t = min(1.0, max(0.0, (rin - r) / min(max(1.2 * e, 0.04), 0.3)))
            z -= e * (1.0 - t * t * (3 - 2 * t)) / S
    return z


def pick(z, nzv, x, y):
    X, Y = x / S, y / S
    if z / S < WZ + 0.02 and lake_d(X, Y) < 0.8:
        return 3
    if path_d(X, Y) < 0.0:
        return 1
    if in_bed(X, Y):
        return 2
    return 0


land = ground_tile(lambda x, y: gh(x / S, y / S) * S, [M['sbLawn'], M['sbPave'], M['sbSoil'], M['sbWaterMatte']], pick, rings=440, segs=1320)

# Swan Lake's water: one level sheet, a hair under the turf's top, its shore where the banks rise out of it; where it
# meets the rim its side is the water's matte twin, down onto the lake's own matte edge
poly = clip_to_plinth([PL.xy(LC[0] + (lake_rb(2 * math.pi * k / 720) + 0.9) * math.cos(2 * math.pi * k / 720),
                             LC[1] + (lake_rb(2 * math.pi * k / 720) + 0.9) * math.sin(2 * math.pi * k / 720)) for k in range(720)], 0.005)
bmw = bmesh.new()
zt, zb = PL.p(0, 0, WZ).z, PL.p(0, 0, -0.35).z
add_prism(bmw, [bmw.verts.new((x, y, zt)) for x, y in poly], [bmw.verts.new((x, y, zb)) for x, y in poly])
for f in bmw.faces:
    f.material_index = 0 if len(f.verts) > 4 and f.calc_center_median().z > zt - 1e-6 else 1
multi('swanLake', bmw, [M['sbWater'], M['sbWaterMatte']], smooth=False)

K = Kit(PL)
RS, RA = {}, {}                    # round parts (smooth sides) and leaves and fronds (smooth all), by role
CROWNS = {}


def rbm(d, role):
    return d.setdefault(role, bmesh.new())


def rect(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def ring_pts(cx, cy, ap, n, rot):
    rv = ap / math.cos(math.pi / n)
    return [(cx + rv * math.cos(rot + 2 * math.pi * k / n), cy + rv * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]


def faces(cx, cy, ap, n, rot):
    """A regular polygon's faces: (x, y) the middle of each, its outward normal and half its side."""
    out = []
    for k in range(n):
        th = rot + math.pi / n + 2 * math.pi * k / n
        out.append((cx + ap * math.cos(th), cy + ap * math.sin(th), math.cos(th), math.sin(th), ap * math.tan(math.pi / n)))
    return out


def n_lathe(role, cx, cy, n, rot, prof):
    """A regular n-sided solid of revolution from (apothem, z) pairs, flat faced (roofs in courses, drums)."""
    bm = K.bm(role)
    rings = [[bm.verts.new(PL.p(x, y, z)) for x, y in ring_pts(cx, cy, ap, n, rot)] for ap, z in prof]
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def turn(role, x, y, z, prof, segs=14):
    """A turned part from (radius, height) pairs, its sides smooth."""
    bm = rbm(RS, role)
    rings = [[bm.verts.new(PL.p(x + r * math.cos(2 * math.pi * k / segs), y + r * math.sin(2 * math.pi * k / segs), z + h)) for k in range(segs)]
             for r, h in prof]
    for a, b in zip(rings, rings[1:]):
        for k in range(segs):
            j = (k + 1) % segs
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def rod(role, a, b, r, segs=8, d=None):
    pa, pb = PL.p(*a), PL.p(*b)
    dv = pb - pa
    if dv.length < 1e-7:
        return
    rot = dv.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(rbm(RS if d is None else d, role), cap_ends=True, cap_tris=False, segments=segs, radius1=r * S, radius2=r * S,
                          depth=dv.length, matrix=Matrix.Translation((pa + pb) / 2) @ rot)


def limb(pts, r0, r1, role='bark', segs=8):
    n = len(pts) - 1
    for i in range(n):
        a, b = PL.p(*pts[i]), PL.p(*pts[i + 1])
        ra, rb = r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n
        dv = b - a
        if dv.length < 1e-7:
            continue
        rot = dv.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.create_cone(rbm(RS, role), cap_ends=True, cap_tris=False, segments=segs, radius1=ra * S, radius2=rb * S, depth=dv.length,
                              matrix=Matrix.Translation((a + b) / 2) @ rot)
        if i:
            K.blob(role, *pts[i], ra * 1.03)


def star(x, y, r1, r2, n, a):
    return [(x + (r1 if k % 2 == 0 else r2) * math.cos(a + math.pi * k / n), y + (r1 if k % 2 == 0 else r2) * math.sin(a + math.pi * k / n))
            for k in range(2 * n)]


def ellipse_band(a, b, t, zs, m=18):
    outer = [(a * math.cos(math.pi * i / m), zs + b * math.sin(math.pi * i / m)) for i in range(m + 1)]
    inner = [((a - t) * math.cos(math.pi * i / m), zs + (b - t) * math.sin(math.pi * i / m)) for i in range(m, -1, -1)]
    return outer + inner


# ------------------------------------------------------------------ the cast-iron pavilions' parts (the Bandstand and the lake's gazebo)
def column(x, y, a, z0, z1, r):
    """A cast-iron column: its pedestal with foot and cap, a turned base, the fluted shaft and its collar, a bell
    capital and the abacus under the frieze."""
    K.turned_box('iron', x, y, 4.6 * r, 4.6 * r, z0 - 0.02, z0 + 0.1, a)
    K.turned_box('iron', x, y, 4.0 * r, 4.0 * r, z0 - 0.02, z0 + 3.5 * r, a)
    K.turned_box('iron', x, y, 4.5 * r, 4.5 * r, z0 + 3.3 * r, z0 + 4.2 * r, a)
    zb = z0 + 4.15 * r
    turn('iron', x, y, zb, [(1.75 * r, 0.0), (1.75 * r, 0.5 * r), (1.4 * r, 0.9 * r), (1.15 * r, 1.4 * r), (1.02 * r, 1.8 * r)])
    zs0, zs1 = zb + 1.7 * r, z1 - 3.4 * r
    K.solid('iron', star(x, y, r, 0.84 * r, 12, a), zs0, zs1)
    zm = zs0 + (zs1 - zs0) * 0.3
    turn('iron', x, y, zm, [(1.3 * r, 0.0), (1.3 * r, 0.7 * r)])
    turn('iron', x, y, zs1 - 0.1 * r, [(1.02 * r, 0.0), (1.2 * r, 0.6 * r), (1.5 * r, 1.4 * r), (2.0 * r, 2.4 * r), (2.2 * r, 2.8 * r)])
    K.turned_box('iron', x, y, 4.8 * r, 4.8 * r, z1 - 0.95 * r, z1 + 0.15, a)


def fretwork(cx, cy, ap, n, rot, zc, spring, r, sc=1.0):
    """Between each pair of columns: an elliptical arched bracket springing from the shafts, a rail under the
    frieze, spindles standing between the two, and a drop under the arch's crown."""
    for fx, fy, nx, ny, hs in faces(cx, cy, ap, n, rot):
        half = hs - r * 0.9
        zs = zc - spring
        bo = spring - 0.12 * sc
        K.relief('iron', fx, fy, nx, ny, -0.05 * sc, 0.05 * sc, ellipse_band(half, bo, 0.12 * sc, zs))
        K.relief('iron', fx, fy, nx, ny, -0.045 * sc, 0.045 * sc, rect(-hs, zc - 0.15 * sc, hs, zc + 0.03))
        zt = zc - 0.15 * sc
        k = int((2 * half - 0.3 * sc) / (0.2 * sc))
        for j in range(k + 1):
            u = -half + 0.15 * sc + j * (2 * half - 0.3 * sc) / max(1, k)
            za = zs + bo * math.sqrt(max(0.0, 1.0 - (u / half) ** 2))
            if zt - za > 0.07:
                K.relief('iron', fx, fy, nx, ny, -0.03 * sc, 0.03 * sc, rect(u - 0.032 * sc, za - 0.05, u + 0.032 * sc, zt + 0.02))
        K.blob('iron', fx, fy, zs + bo - 0.2 * sc, 0.08 * sc, 1.4)
        turn('iron', fx, fy, zs + bo - 0.32 * sc, [(0.002, 0.0), (0.05 * sc, 0.05 * sc), (0.035 * sc, 0.13 * sc), (0.03 * sc, 0.2 * sc)], segs=8)


def railing(cx, cy, ap, n, rot, zf, r, skip=(), sc=1.0, h=0.95):
    """A railing between the columns on every face but the open ones: bottom rail, balusters, top rail and its cap."""
    for k, (fx, fy, nx, ny, hs) in enumerate(faces(cx, cy, ap, n, rot)):
        if k in skip:
            continue
        lo, hi = hs - 1.8 * r, hs - 0.6 * r
        K.relief('iron', fx, fy, nx, ny, -0.04 * sc, 0.04 * sc, rect(-lo, zf + 0.1, lo, zf + 0.18))
        K.relief('iron', fx, fy, nx, ny, -0.05 * sc, 0.05 * sc, rect(-hi, zf + h - 0.1, hi, zf + h))
        K.relief('iron', fx, fy, nx, ny, -0.08 * sc, 0.08 * sc, rect(-hi, zf + h - 0.01, hi, zf + h + 0.05))
        K.relief('iron', fx, fy, nx, ny, -0.03 * sc, 0.03 * sc, rect(-lo, zf + h * 0.55, lo, zf + h * 0.55 + 0.05))
        m = int(2 * lo / (0.17 * sc))
        for j in range(1, m):
            u = -lo + 2 * lo * j / m
            K.relief('iron', fx, fy, nx, ny, -0.03 * sc, 0.03 * sc, rect(u - 0.03 * sc, zf + 0.16, u + 0.03 * sc, zf + h - 0.08))


def valance(cx, cy, ap, n, rot, z, size, sc=1.0):
    """The scalloped fringe hanging under the eaves' fascia."""
    for fx, fy, nx, ny, hs in faces(cx, cy, ap, n, rot):
        m = max(2, int(hs / size))
        w = 2 * hs / m
        for j in range(m):
            u = -hs + w * (j + 0.5)
            pts = [(u - w / 2, z + 0.05), (u + w / 2, z + 0.05)] + [(u + w / 2 * math.cos(math.pi * i / 8), z - w * 0.42 * math.sin(math.pi * i / 8))
                                                                    for i in range(9)]
            K.relief('iron', fx, fy, nx, ny, -0.03 * sc, 0.03 * sc, pts)


def coursed(ap0, z0, ap1, z1, n, lip):
    pts = []
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        pts.append((ap0 + (ap1 - ap0) * t0, z0 + (z1 - z0) * t0 + lip))
        pts.append((ap0 + (ap1 - ap0) * t1, z0 + (z1 - z0) * t1))
    return pts


def hips(cx, cy, n, rot, ap0, z0, ap1, z1, r, role='iron'):
    c = 1.0 / math.cos(math.pi / n)
    for k in range(n):
        a = rot + 2 * math.pi * k / n
        rod(role, (cx + ap0 * c * math.cos(a), cy + ap0 * c * math.sin(a), z0), (cx + ap1 * c * math.cos(a), cy + ap1 * c * math.sin(a), z1), r)


def louvred(cx, cy, ap, n, rot, z0, z1, sc=1.0):
    """A louvred drum: corner posts, rails, slanting slats on every face and the dark space behind them."""
    K.solid('core', ring_pts(cx, cy, ap - 0.24 * sc, n, rot), z0, z1 + 0.05)
    for k, (x, y) in enumerate(ring_pts(cx, cy, ap, n, rot)):
        K.turned_box('iron', x, y, 0.16 * sc, 0.16 * sc, z0, z1, rot + 2 * math.pi * k / n)
    for fx, fy, nx, ny, hs in faces(cx, cy, ap, n, rot):
        K.relief('iron', fx, fy, nx, ny, -0.07 * sc, 0.05 * sc, rect(-hs, z1 - 0.09 * sc, hs, z1))
        z = z0 + 0.3 * sc
        while z + 0.1 * sc < z1 - 0.1 * sc:
            K.side_prism('iron', fx, fy, nx, ny, 2 * hs - 0.06, [(-0.1 * sc, z + 0.06 * sc), (0.03 * sc, z), (0.03 * sc, z + 0.03 * sc), (-0.1 * sc, z + 0.09 * sc)])
            z += 0.11 * sc


# ------------------------------------------------------------------ the Bandstand
BX, BY = K0
R8 = math.pi / 8                   # a face to the front
A_C, ZC = 3.85, ZF + 3.3           # the columns' ring and tops
ZE = ZC + 0.55                     # the eaves
RE, A1 = 4.85, 1.75
ZT1 = ZE + (RE - A1) * math.tan(math.radians(35.0))


def octo(ap):
    return ring_pts(BX, BY, ap, 8, R8)


# the podium: a plinth, panelled faces, a moulded top under the floor's projecting edge
K.solid('plaster', octo(A_P), KZ - 0.4, ZF - 0.05)
K.band('stone', octo(A_P), KZ - 0.4, KZ + 0.2, 0.14)
K.band('stone', octo(A_P), KZ + 0.19, KZ + 0.3, 0.07)
K.band('stone', octo(A_P), ZF - 0.38, ZF - 0.15, 0.09)
K.solid('floor', octo(A_P + 0.2), ZF - 0.16, ZF)
for k, (fx, fy, nx, ny, hs) in enumerate(faces(BX, BY, A_P, 8, R8)):
    if k == 5:
        continue
    for u0, z0, u1, z1 in ((-hs + 0.3, KZ + 0.42, hs - 0.3, KZ + 0.52), (-hs + 0.3, ZF - 0.52, hs - 0.3, ZF - 0.42),
                           (-hs + 0.3, KZ + 0.42, -hs + 0.4, ZF - 0.42), (hs - 0.4, KZ + 0.42, hs - 0.3, ZF - 0.42)):
        K.relief('stone', fx, fy, nx, ny, -0.05, 0.07, rect(u0, z0, u1, z1))
    K.blob('stone', fx + nx * 0.02, fy + ny * 0.02, (KZ + ZF) / 2 - 0.05, 0.11, 0.8)

# the flight of steps to the front, between cheek walls with copings
zfoot = gh(BX, FOOT_Y - 0.05)
run = N_STEP * T_STEP
rise = (ZF - zfoot) / N_STEP
prof = [(-0.3, zfoot - 0.5), (run, zfoot - 0.5)]
for i in range(N_STEP):
    zt_ = zfoot + (i + 1) * rise - (0.01 if i == N_STEP - 1 else 0.0)
    prof += [(run - i * T_STEP, zt_), (run - (i + 1) * T_STEP, zt_)]
prof.append((-0.3, ZF - 0.01))
K.side_prism('stone', BX, BY - A_P, 0.0, -1.0, 2.75, prof)
for sgn in (-1, 1):
    cx_ = BX + sgn * 1.55
    K.side_prism('plaster', cx_, BY - A_P, 0.0, -1.0, 0.4, [(-0.3, zfoot - 0.5), (run + 0.12, zfoot - 0.5), (run + 0.12, zfoot + 0.5),
                                                          (0.25, ZF + 0.5), (-0.3, ZF + 0.5)])
    K.side_prism('stone', cx_, BY - A_P, 0.0, -1.0, 0.52, [(run + 0.18, zfoot + 0.42), (run + 0.18, zfoot + 0.6), (0.3, ZF + 0.6),
                                                         (-0.3, ZF + 0.6), (-0.3, ZF + 0.42), (0.3, ZF + 0.42)])
    K.side_prism('stone', cx_, BY - A_P, 0.0, -1.0, 0.56, [(run - 0.25, zfoot - 0.3), (run + 0.25, zfoot - 0.3), (run + 0.25, zfoot + 0.75),
                                                         (run - 0.25, zfoot + 0.75)])
    turn('iron', cx_, BY - A_P - run, zfoot + 0.74, [(0.2, 0.0), (0.2, 0.06), (0.1, 0.12), (0.17, 0.25), (0.19, 0.33), (0.12, 0.44), (0.05, 0.48)])

# the eight columns, the railing, the arched brackets and fretwork
for k, (x, y) in enumerate(octo(A_C)):
    column(x, y, R8 + k * math.pi / 4, ZF, ZC, 0.11)
railing(BX, BY, A_C, 8, R8, ZF, 0.11, skip=(5,))
fretwork(BX, BY, A_C, 8, R8, ZC, 0.95, 0.11)

# the frieze: a ring beam with its mouldings and rosettes, and the brackets under the eaves
K.band('iron', octo(A_C - 0.14), ZC - 0.02, ZE - 0.19, 0.28)
K.band('iron', octo(A_C + 0.14), ZC - 0.04, ZC + 0.08, 0.07)
K.band('iron', octo(A_C + 0.14), ZE - 0.34, ZE - 0.18, 0.12)
for fx, fy, nx, ny, hs in faces(BX, BY, A_C + 0.14, 8, R8):
    for j in range(5):
        u = -hs + 2 * hs * (j + 0.5) / 5
        K.blob('iron', fx - ny * u + nx * 0.02, fy + nx * u + ny * 0.02, (ZC + ZE - 0.34) / 2 + 0.03, 0.07, 0.9)
for k, (x, y) in enumerate(octo(A_C + 0.14)):
    a = R8 + k * math.pi / 4
    ca, sa = math.cos(a), math.sin(a)
    K.side_prism('iron', x, y, ca, sa, 0.12, [(-0.05, ZE - 0.75), (0.1, ZE - 0.75)] +
                 [(0.1 + 0.62 * (1 - math.cos(math.pi / 2 * i / 6)), ZE - 0.75 + 0.55 * math.sin(math.pi / 2 * i / 6)) for i in range(1, 7)] +
                 [(0.72, ZE - 0.19), (-0.05, ZE - 0.19)])

# the tiered roof: shingles in courses with hip rolls, the louvred clerestory, the second tier, the lantern, its cap, the finial
n_lathe('roof', BX, BY, 8, R8, [(3.7, ZE - 0.2), (RE, ZE - 0.2)] + coursed(RE, ZE, A1, ZT1, 9, 0.07))
hips(BX, BY, 8, R8, RE + 0.02, ZE + 0.1, A1, ZT1 + 0.1, 0.07)
valance(BX, BY, RE, 8, R8, ZE - 0.17, 0.17)
ZD1 = ZT1 + 1.0
louvred(BX, BY, 1.45, 8, R8, ZT1 - 0.25, ZD1)
A2 = 0.72
ZT2 = ZD1 - 0.02 + (1.95 - A2) * math.tan(math.radians(36.0))
n_lathe('roof', BX, BY, 8, R8, [(1.0, ZD1 - 0.1), (1.95, ZD1 - 0.1)] + coursed(1.95, ZD1 - 0.02, A2, ZT2, 4, 0.06))
hips(BX, BY, 8, R8, 1.97, ZD1 + 0.06, A2, ZT2 + 0.08, 0.05)
valance(BX, BY, 1.95, 8, R8, ZD1 - 0.08, 0.13, sc=0.7)
ZL1 = ZT2 + 0.75
louvred(BX, BY, 0.62, 8, R8, ZT2 - 0.2, ZL1, sc=0.7)
n_lathe('roof', BX, BY, 8, R8, [(0.4, ZL1 - 0.06), (0.86, ZL1 - 0.06)] + coursed(0.86, ZL1 + 0.02, 0.1, ZL1 + 0.82, 3, 0.05))
hips(BX, BY, 8, R8, 0.87, ZL1 + 0.07, 0.1, ZL1 + 0.86, 0.035)
turn('iron', BX, BY, ZL1 + 0.76, [(0.14, 0.0), (0.14, 0.06), (0.08, 0.12), (0.07, 0.2), (0.15, 0.31), (0.17, 0.41), (0.15, 0.51), (0.07, 0.6),
                                  (0.045, 0.7), (0.025, 1.12), (0.004, 1.2)])

# ------------------------------------------------------------------ Swan Lake's gazebo: a Victorian cast-iron shelter on its stone landing
GX, GY = GZ
R4 = math.pi / 4
K.solid('stone', ring_pts(GX, GY, 2.25, 4, R4), WZ - 0.5, GZ0)
K.band('stone', ring_pts(GX, GY, 2.25, 4, R4), GZ0 - 0.16, GZ0 + 0.02, 0.1)
K.band('stone', ring_pts(GX, GY, 2.25, 4, R4), WZ - 0.4, WZ + 0.12, 0.08)
K.solid('floor', ring_pts(GX, GY, 2.05, 4, R4), GZ0 - 0.1, GZ0 + 0.03)
ZCG = GZ0 + 2.55
for k, (x, y) in enumerate(ring_pts(GX, GY, 1.55, 4, R4)):
    column(x, y, R4 + k * math.pi / 2, GZ0 + 0.03, ZCG, 0.085)
railing(GX, GY, 1.55, 4, R4, GZ0 + 0.03, 0.085, skip=(0, 3), sc=0.85, h=0.85)
fretwork(GX, GY, 1.55, 4, R4, ZCG, 0.8, 0.085, sc=0.85)
K.band('iron', ring_pts(GX, GY, 1.44, 4, R4), ZCG - 0.02, ZCG + 0.34, 0.22)
K.band('iron', ring_pts(GX, GY, 1.66, 4, R4), ZCG + 0.2, ZCG + 0.345, 0.1)
ZEG = ZCG + 0.47
GPROF = [(1.2, ZEG - 0.14), (2.05, ZEG - 0.14), (2.05, ZEG + 0.06), (1.82, ZEG + 0.3), (1.58, ZEG + 0.62), (1.3, ZEG + 1.0), (1.02, ZEG + 1.36),
         (0.76, ZEG + 1.62), (0.52, ZEG + 1.78), (0.3, ZEG + 1.88)]
n_lathe('roof2', GX, GY, 4, R4, GPROF)
valance(GX, GY, 2.05, 4, R4, ZEG - 0.12, 0.16, sc=0.8)
for f in (-0.5, -1.0 / 6.0, 1.0 / 6.0):                   # the hips and the standing seams, following the ogee
    for fx, fy, nx, ny, hs in faces(GX, GY, 1.0, 4, R4):
        pts = [(GX + (fx - GX) * ap + (-ny) * f * 2 * ap + nx * 0.03, GY + (fy - GY) * ap + nx * f * 2 * ap + ny * 0.03, z + 0.03)
               for ap, z in GPROF[2:]]
        for p0, p1 in zip(pts, pts[1:]):
            rod('iron', p0, p1, 0.04 if f == -0.5 else 0.03)
turn('iron', GX, GY, ZEG + 1.84, [(0.2, 0.0), (0.2, 0.08), (0.12, 0.14), (0.16, 0.26), (0.18, 0.36), (0.12, 0.48), (0.05, 0.55), (0.03, 1.0),
                                  (0.003, 1.08)])

# ------------------------------------------------------------------ Burkill Hall, built square to its own plan and turned into place
PLH = Plan(S)
KH = Kit(PLH)
LW, YL, T = 2.9, -D2 + 2.2, 0.35   # the loggia's half width and back wall, the walls' thickness
Z1, Z2, ZEH = 0.7, 4.2, 7.5        # the ground floor, the first floor, the eaves
RSH = {}


def hslab(role, x, y, nx, ny, d0, d1, u0, z0, u1, z1):
    KH.relief(role, x, y, nx, ny, d0, d1, rect(u0, z0, u1, z1))


def wall(x, y, nx, ny, u0, u1, z0, z1, holes, t=T):
    """A wall from u0 to u1 along its face and t thick inward, its openings cut right through it:
    holes as (u, foot, width, height, 'rect' or 'round')."""
    u = u0
    for uc, zb, w, h, shape in sorted(holes):
        a, b = uc - w / 2, uc + w / 2
        if a > u:
            hslab('hwall', x, y, nx, ny, -t, 0.0, u, z0, a, z1)
        if zb > z0:
            hslab('hwall', x, y, nx, ny, -t, 0.0, a, z0, b, zb)
        if shape == 'round':
            zs = zb + h - w / 2
            KH.relief('hwall', x, y, nx, ny, -t, 0.0, [(a, z1), (a, zs)] + [(uc - w / 2 * math.cos(math.pi * i / 12), zs + w / 2 * math.sin(math.pi * i / 12))
                                                                       for i in range(1, 12)] + [(b, zs), (b, z1)])
        else:
            hslab('hwall', x, y, nx, ny, -t, 0.0, a, zb + h, b, z1)
        u = b
    if u < u1:
        hslab('hwall', x, y, nx, ny, -t, 0.0, u, z0, u1, z1)


def louvre_leaf(x, y, nx, ny, u0, u1, z0, z1):
    """A timber leaf of louvres set back in its opening: stiles and rails, slats sloping out and down."""
    for a, b in ((u0, u0 + 0.07), (u1 - 0.07, u1)):
        hslab('hlouvre', x, y, nx, ny, -0.24, -0.13, a, z0, b, z1)
    hslab('hlouvre', x, y, nx, ny, -0.24, -0.13, u0, z0, u1, z0 + 0.1)
    hslab('hlouvre', x, y, nx, ny, -0.24, -0.13, u0, z1 - 0.09, u1, z1)
    uc, w = (u0 + u1) / 2, u1 - u0 - 0.1
    z = z0 + 0.1
    while z + 0.1 < z1 - 0.09:
        KH.side_prism('hlouvre', x - ny * uc, y + nx * uc, nx, ny, w, [(-0.22, z + 0.06), (-0.14, z), (-0.14, z + 0.03), (-0.22, z + 0.09)])
        z += 0.1


def opening(x, y, nx, ny, uc, zb, w, h, shape, kind, sill=True, hood=True):
    """What fills a hole: the dark room behind, louvred leaves or a glazed sash set back, the architrave standing
    proud round it, a sill and a hood."""
    zs = zb + h - (w / 2 if shape == 'round' else 0.0)
    hslab('hcore', x, y, nx, ny, -T - 0.1, -0.27, uc - w / 2 - 0.02, zb, uc + w / 2 + 0.02, zb + h - 0.02)
    if kind == 'louvre':
        louvre_leaf(x, y, nx, ny, uc - w / 2, uc - 0.005, zb, zs)
        louvre_leaf(x, y, nx, ny, uc + 0.005, uc + w / 2, zb, zs)
    else:
        hslab('hglass', x, y, nx, ny, -0.24, -0.2, uc - w / 2, zb, uc + w / 2, zs)
        for a, b, c0, c1 in ((uc - w / 2, uc - w / 2 + 0.07, zb, zs), (uc + w / 2 - 0.07, uc + w / 2, zb, zs), (uc - 0.03, uc + 0.03, zb, zs),
                             (uc - w / 2, uc + w / 2, zb, zb + 0.08), (uc - w / 2, uc + w / 2, zb + (zs - zb) * 0.5 - 0.03, zb + (zs - zb) * 0.5 + 0.03)):
            hslab('htrim', x, y, nx, ny, -0.22, -0.15, a, c0, b, c1)
        for frac in (0.25, 0.75):
            hslab('htrim', x, y, nx, ny, -0.21, -0.16, uc - w / 2, zb + (zs - zb) * frac - 0.02, uc + w / 2, zb + (zs - zb) * frac + 0.02)
    if shape == 'round':                                   # the fanlight: glass, its rim and spokes
        r = w / 2
        KH.relief('hglass', x, y, nx, ny, -0.24, -0.2, [(uc + r * math.cos(math.pi * i / 12), zs + r * math.sin(math.pi * i / 12)) for i in range(13)])
        hslab('htrim', x, y, nx, ny, -0.22, -0.14, uc - r, zs - 0.04, uc + r, zs + 0.04)
        for i in (1, 2, 3):
            a = math.pi * i / 4
            KH.relief('htrim', x, y, nx, ny, -0.21, -0.15, [(uc + 0.03 * math.sin(a), zs - 0.03 * math.cos(a)), (uc + r * math.cos(a) + 0.03 * math.sin(a), zs + r * math.sin(a) - 0.03 * math.cos(a)),
                                                            (uc + r * math.cos(a) - 0.03 * math.sin(a), zs + r * math.sin(a) + 0.03 * math.cos(a)), (uc - 0.03 * math.sin(a), zs + 0.03 * math.cos(a))])
        KH.relief('htrim', x, y, nx, ny, 0.0, 0.08, [(uc + (r + 0.16) * math.cos(math.pi * i / 12), zs + (r + 0.16) * math.sin(math.pi * i / 12)) for i in range(13)]
                  + [(uc + r * math.cos(math.pi * i / 12), zs + r * math.sin(math.pi * i / 12)) for i in range(12, -1, -1)])
        hslab('htrim', x, y, nx, ny, 0.0, 0.12, uc - 0.12, zs + r - 0.02, uc + 0.12, zs + r + 0.2)
        for sgn in (-1, 1):
            hslab('htrim', x, y, nx, ny, 0.0, 0.1, uc + sgn * (r + 0.08) - 0.08, zb, uc + sgn * (r + 0.08) + 0.08, zs)
            hslab('htrim', x, y, nx, ny, 0.0, 0.13, uc + sgn * (r + 0.08) - 0.13, zs - 0.12, uc + sgn * (r + 0.08) + 0.13, zs)
    else:
        top = zb + h
        for a, b, c0, c1 in ((uc - w / 2 - 0.15, uc - w / 2, zb - 0.02, top + 0.15), (uc + w / 2, uc + w / 2 + 0.15, zb - 0.02, top + 0.15),
                             (uc - w / 2 - 0.15, uc + w / 2 + 0.15, top, top + 0.15)):
            hslab('htrim', x, y, nx, ny, -0.02, 0.09, a, c0, b, c1)
        if hood:
            hslab('htrim', x, y, nx, ny, -0.02, 0.2, uc - w / 2 - 0.28, top + 0.14, uc + w / 2 + 0.28, top + 0.3)
            hslab('htrim', x, y, nx, ny, -0.02, 0.26, uc - w / 2 - 0.34, top + 0.29, uc + w / 2 + 0.34, top + 0.36)
    if sill:
        hslab('htrim', x, y, nx, ny, -0.05, 0.2, uc - w / 2 - 0.22, zb - 0.16, uc + w / 2 + 0.22, zb + 0.01)


def wall_with(x, y, nx, ny, u0, u1, z0, z1, holes):
    wall(x, y, nx, ny, u0, u1, z0, z1, [h[:5] for h in holes])
    for uc, zb, w, h, shape, kind, sill in holes:
        opening(x, y, nx, ny, uc, zb, w, h, shape, kind, sill=sill, hood=sill)


# the walls: the two end pavilions of the front, the loggia's sides and back wall, the right side; the left side and back are plain
GFW, FFW = (1.35, 1.0, 2.0), (4.85, 1.0, 1.95)
for sgn in (-1, 1):
    uc = sgn * (LW + W2) / 2
    a, b = (-W2 + 0.01, -LW) if sgn < 0 else (LW, W2 - 0.01)
    wall_with(0.0, -D2, 0.0, -1.0, a, b, -0.4, Z2, [(uc, *GFW, 'rect', 'glass', True)])
    wall_with(0.0, -D2, 0.0, -1.0, a, b, Z2, ZEH, [(uc, *FFW, 'rect', 'louvre', True)])
wall(-LW, 0.0, 1.0, 0.0, -D2 + 0.01, YL, -0.4, ZEH, [])
wall(LW, 0.0, -1.0, 0.0, -YL, D2 - 0.01, -0.4, ZEH, [])
wall_with(0.0, YL, 0.0, -1.0, -LW, LW, -0.4, Z2, [(0.0, Z1, 1.5, 2.75, 'round', 'louvre', False), (-1.75, 1.35, 0.95, 2.0, 'rect', 'glass', True),
                                                   (1.75, 1.35, 0.95, 2.0, 'rect', 'glass', True)])
wall_with(0.0, YL, 0.0, -1.0, -LW, LW, Z2, ZEH, [(u, Z2 + 0.15, 1.05, 2.45, 'rect', 'louvre', False) for u in (-1.75, 0.0, 1.75)])
for z0, z1, row in ((-0.4, Z2, (*GFW, 'rect', 'glass', True)), (Z2, ZEH, (*FFW, 'rect', 'louvre', True))):
    wall_with(W2, 0.0, 1.0, 0.0, -D2 + 0.01, D2 - 0.01, z0, z1, [(u, *row) for u in (-2.5, 0.0, 2.5)])
wall(-W2, 0.0, -1.0, 0.0, -D2, D2, -0.4, ZEH, [])
wall(0.0, D2, 0.0, 1.0, -W2 + 0.01, W2 - 0.01, -0.4, ZEH, [])

# the loggia: an arcade below with its archivolts, keystones and imposts; its floors; columns and a balustrade above
wall(0.0, -D2, 0.0, -1.0, -LW - 0.05, LW + 0.05, -0.4, Z2, [(u, Z1, 1.55, 2.75, 'round') for u in (-1.95, 0.0, 1.95)], t=0.45)
for u in (-1.95, 0.0, 1.95):
    r, zs = 0.775, Z1 + 2.75 - 0.775
    KH.relief('htrim', 0.0, -D2, 0.0, -1.0, 0.0, 0.08, [(u + (r + 0.15) * math.cos(math.pi * i / 12), zs + (r + 0.15) * math.sin(math.pi * i / 12)) for i in range(13)]
              + [(u + r * math.cos(math.pi * i / 12), zs + r * math.sin(math.pi * i / 12)) for i in range(12, -1, -1)])
    hslab('htrim', 0.0, -D2, 0.0, -1.0, 0.0, 0.13, u - 0.13, zs + r - 0.03, u + 0.13, zs + r + 0.24)
    for sgn in (-1, 1):
        hslab('htrim', 0.0, -D2, 0.0, -1.0, 0.0, 0.11, u + sgn * r - 0.16, zs - 0.14, u + sgn * r + 0.16, zs)
KH.box('hfloor', -LW, -D2 + 0.3, LW, YL + 0.1, Z1 - 0.3, Z1 - 0.01)
KH.box('hwall', -LW - 0.05, -D2 - 0.05, LW + 0.05, YL + 0.1, Z2 - 0.25, Z2 + 0.02)
hslab('hwall', 0.0, -D2, 0.0, -1.0, -0.45, 0.0, -LW - 0.05, ZEH - 0.7, LW + 0.05, ZEH)
for u in (-1.95, -0.65, 0.65, 1.95):
    x, y = u, -D2 + 0.22
    KH.box('htrim', x - 0.2, y - 0.2, x + 0.2, y + 0.2, Z2, Z2 + 0.3)
    KH.solid('htrim', [(x + 0.13 * math.cos(2 * math.pi * k / 16), y + 0.13 * math.sin(2 * math.pi * k / 16)) for k in range(16)], Z2 + 0.28, ZEH - 0.95)
    KH.box('htrim', x - 0.2, y - 0.2, x + 0.2, y + 0.2, ZEH - 0.97, ZEH - 0.68)
    KH.box('htrim', x - 0.16, y - 0.16, x + 0.16, y + 0.16, ZEH - 1.1, ZEH - 0.95)
bal = [(-LW, -2.15), (-1.75, -0.85), (-0.45, 0.45), (0.85, 1.75), (2.15, LW)]
for a, b in bal:
    y = -D2 + 0.22
    KH.box('htrim', a, y - 0.12, b, y + 0.12, Z2 + 0.02, Z2 + 0.16)
    KH.box('htrim', a, y - 0.14, b, y + 0.14, Z2 + 0.9, Z2 + 1.02)
    m = max(2, int((b - a) / 0.17))
    for j in range(1, m):
        x = a + (b - a) * j / m
        KH.box('htrim', x - 0.035, y - 0.035, x + 0.035, y + 0.035, Z2 + 0.14, Z2 + 0.92)
# the steps up to the loggia
KH.side_prism('htrim', 0.0, -D2, 0.0, -1.0, 1.8, [(-0.1, -0.4), (0.9, -0.4), (0.9, 0.233), (0.6, 0.233), (0.6, 0.466), (0.3, 0.466), (0.3, 0.69),
                                                  (-0.1, 0.69)])

# mouldings round the house: plinth, string course, the cornice and the brackets under the eaves
OUT = [(-W2, -D2), (W2, -D2), (W2, D2), (-W2, D2)]
KH.band('htrim', OUT, -0.4, Z1 - 0.04, 0.12)
KH.band('htrim', OUT, Z1 - 0.08, Z1 + 0.06, 0.18)
KH.band('htrim', OUT, Z2 - 0.1, Z2 + 0.12, 0.12)
KH.band('htrim', OUT, ZEH - 0.5, ZEH - 0.3, 0.1)
for x0, y0, nx, ny, length in ((-W2, -D2, 0.0, -1.0, 2 * W2), (W2, -D2, 1.0, 0.0, 2 * D2)):
    m = int(length / 1.15)
    for j in range(m + 1):
        u = length * j / m
        px, py = x0 - ny * u, y0 + nx * u
        KH.side_prism('htrim', px, py, nx, ny, 0.14, [(-0.05, ZEH - 0.78), (0.1, ZEH - 0.78), (0.72, ZEH - 0.32), (0.72, ZEH - 0.21), (-0.05, ZEH - 0.21)])


def rect_lathe(kit, role, x0, y0, x1, y1, prof):
    """A hipped roof's solid from (inset, z) pairs: rectangles stepping in, their corners on the hips."""
    bm = kit.bm(role)
    rings = [[bm.verts.new(kit.pl.p(px, py, z)) for px, py in ((x0 + i, y0 + i), (x1 - i, y0 + i), (x1 - i, y1 - i), (x0 + i, y1 - i))] for i, z in prof]
    for a, b in zip(rings, rings[1:]):
        for k in range(4):
            j = (k + 1) % 4
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


OV = 0.85
HD = D2 + OV - 0.05
PITCH = math.tan(math.radians(36.0))
ZR = ZEH + HD * PITCH
rect_lathe(KH, 'hroof', -W2 - OV, -D2 - OV, W2 + OV, D2 + OV, [(OV, ZEH - 0.22), (0.0, ZEH - 0.22)] + coursed(0.0, ZEH, HD, ZR, 15, 0.08))
for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
    a = (sx * (W2 + OV - 0.02), sy * (D2 + OV - 0.02), ZEH + 0.12)
    b = (sx * (W2 + OV - HD), sy * 0.05, ZR + 0.12)
    rod('hridge', a, b, 0.11, d=RSH)
rod('hridge', (-(W2 + OV - HD), 0.0, ZR + 0.12), ((W2 + OV - HD), 0.0, ZR + 0.12), 0.12, d=RSH)


# ------------------------------------------------------------------ trees: the Yellow Rain Trees round the knoll, dark rainforest trees behind
def crown_blob(tone, x, y, z, r, squat):
    if math.hypot(x, y) + r < REACH - 0.4:
        CROWNS.setdefault(tone, []).append((PL.p(x, y, z), r * S, squat))


def crown_group(tones, x, y, z, r, n, spread, rr_, squat=0.66):
    crown_blob(rr_.choice(tones), x, y, z, r, squat)
    for j in range(n):
        a = rr_.uniform(0.0, 2 * math.pi)
        o = rr_.uniform(0.45, 0.95) * spread
        crown_blob(rr_.choice(tones), x + o * math.cos(a), y + o * math.sin(a), z + rr_.uniform(-0.3, 0.3) * r, r * rr_.uniform(0.5, 0.78),
                   squat * rr_.uniform(0.9, 1.15))


def rain_tree(x, y, h, seed, tones, spread=1.0, limbs=5):
    """A rain tree: a short thick trunk forking low into spreading limbs, each forking again, a broad crown of grouped
    blobs at the branches' ends."""
    rr_ = random.Random(seed)
    z0 = ground_z(x, y)
    fork = (x + rr_.uniform(-0.25, 0.25), y + rr_.uniform(-0.25, 0.25), z0 + h * 0.27)
    limb([(x, y, z0 - 0.4), (x, y, z0 + h * 0.13), fork], 0.062 * h, 0.046 * h)
    for k in range(limbs):
        a = 2 * math.pi * k / limbs + rr_.uniform(-0.3, 0.3) + seed
        reach = h * rr_.uniform(0.3, 0.37) * spread
        mid = (fork[0] + reach * 0.5 * math.cos(a), fork[1] + reach * 0.5 * math.sin(a), z0 + h * rr_.uniform(0.44, 0.5))
        end = (fork[0] + reach * math.cos(a), fork[1] + reach * math.sin(a), z0 + h * rr_.uniform(0.6, 0.66))
        limb([fork, mid, end], 0.032 * h, 0.013 * h)
        pr = h * 0.1 * spread
        crown_group(tones, end[0], end[1], end[2] + pr * 0.5, pr, 8, pr * 1.45, rr_)
        for sgn in (-1, 1):
            b = a + sgn * rr_.uniform(0.5, 0.75)
            tip = (mid[0] + reach * 0.55 * math.cos(b), mid[1] + reach * 0.55 * math.sin(b), z0 + h * rr_.uniform(0.66, 0.72))
            limb([mid, tip], 0.018 * h, 0.009 * h)
            crown_group(tones, tip[0], tip[1], tip[2] + pr * 0.45, pr * 0.95, 7, pr * 1.35, rr_)
    pr = h * 0.13 * spread
    crown_group(tones, fork[0], fork[1], z0 + h * 0.86, pr, 10, pr * 1.7, rr_)


for k, (ang, h) in enumerate(((186, 10.5), (150, 11.5), (115, 12.0), (80, 12.0), (45, 11.5), (19, 10.5))):
    a = math.radians(ang)
    rain_tree(K0[0] + 10.7 * math.cos(a), K0[1] + 10.7 * math.sin(a), h, 31 + k, YEL, spread=1.0)
for k, (x, y, h, sp) in enumerate(((-15.5, 8.0, 9.0, 0.7), (-10.5, 14.5, 10.0, 0.75), (11.0, 14.2, 10.0, 0.75), (15.5, 6.0, 8.5, 0.7),
                                   (-4.5, 18.0, 9.0, 0.6), (5.0, 18.0, 9.0, 0.6))):
    rain_tree(x, y, h, 71 + k, DARK, spread=sp, limbs=4)


# ------------------------------------------------------------------ palms with real fronds
def frond(role, base, a, L, lift, droop, width=0.5, tilt=0.0):
    """A palm frond: its midrib arching out and down, leaflets along both sides hanging in a V."""
    bm = rbm(RA, role)
    ca, sa = math.cos(a), math.sin(a)
    prev = None
    for i in range(11):
        t = i / 10
        p = base + Vector((ca * L * t, sa * L * t, L * (lift * t - droop * t * t)))
        w = width * math.sin(math.pi * min(1.0, t * 1.1)) + 0.04
        left, right = p + Vector((-sa * w, ca * w, -0.4 * w)), p + Vector((sa * w, -ca * w, -0.4 * w))
        cur = [bm.verts.new(PL.p(*q)) for q in (left, p, right)]
        if prev:
            bm.faces.new((prev[0], prev[1], cur[1], cur[0]))
            bm.faces.new((prev[1], prev[2], cur[2], cur[1]))
        prev = cur


def palm(x, y, h, lean, la, seed, n=13, L=(2.6, 3.2), r=0.22, width=0.5, dry=2, z=None):
    pr = random.Random(seed)
    z = ground_z(x, y) if z is None else z
    pts = [Vector((x + math.cos(la) * lean * t * t, y + math.sin(la) * lean * t * t, z - 0.3 + h * t)) for t in (0.0, 0.33, 0.66, 1.0)]
    limb([tuple(p) for p in pts], r * 1.25, r * 0.85, role='palmTrunk')
    top = pts[-1]
    for j in range(n):
        a = 2 * math.pi * j / n + pr.uniform(-0.15, 0.15)
        frond('frond' if j % 3 else 'frond2', top, a, pr.uniform(*L), pr.uniform(0.35, 0.85), pr.uniform(0.75, 1.05), width)
    for _ in range(dry):
        frond('dry', top - Vector((0, 0, 0.3)), pr.uniform(0, 2 * math.pi), L[0] * 0.8, -0.6, 0.3, width * 0.8)
    K.blob('palmBoss', top.x, top.y, top.z - 0.15, r * 1.5, 1.3)


for k, (x, y, h, lean, la) in enumerate(((-18.5, 4.5, 8.5, 0.6, 2.4), (-13.2, -2.9, 7.5, 0.9, 3.6), (18.2, 1.0, 9.0, 0.5, 0.4),
                                         (-18.8, -3.0, 7.0, 1.0, 3.3), (-2.6, -17.3, 6.5, 0.7, 3.9))):
    palm(x, y, h, lean, la, 300 + k)
for k, (dx, dy, h) in enumerate(((-0.4, 0.3, 7.0), (0.5, -0.2, 6.0), (0.0, 0.7, 5.2))):   # the island's nibong palms, a clump
    palm(ISLE[0] + dx, ISLE[1] + dy, h, 0.5, 2 * math.pi * k / 3 + 0.5, 400 + k, n=10, L=(2.0, 2.4), r=0.14, width=0.38, dry=1)


# ------------------------------------------------------------------ the beds: gingers and heliconias, orchids; their stone edging
def leaf(role, base, a, tilt, length, width):
    d = Vector((math.cos(a) * math.sin(tilt), math.sin(a) * math.sin(tilt), math.cos(tilt)))
    c = PL.p(*base) + d * length * 0.5 * S
    m = Matrix.Translation(c) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((width * S, width * 0.18 * S, length * 0.5 * S, 1.0))
    bmesh.ops.create_icosphere(rbm(RA, role), subdivisions=1, radius=1.0, matrix=m)


FLOWERS = ['fPurple', 'fYellow', 'fOrange', 'fWhite', 'fLilac']


def clump(x, y, h, rr_, kind):
    z = ground_z(x, y)
    if kind == 'tropic':
        role = rr_.choice(('leafA', 'leafB', 'leafC'))
        for j in range(rr_.randint(6, 9)):
            leaf(role, (x, y, z), rr_.uniform(0, 2 * math.pi), rr_.uniform(0.25, 0.75), h * rr_.uniform(0.75, 1.0), h * 0.13)
        col = rr_.choice(('fOrange', 'fYellow', 'fOrange', 'fPurple'))
        for j in range(rr_.randint(1, 3)):
            a, o = rr_.uniform(0, 2 * math.pi), rr_.uniform(0.0, 0.3)
            K.blob(col, x + o * math.cos(a), y + o * math.sin(a), z + h * rr_.uniform(0.75, 1.0), 0.13, 1.8)
    else:
        K.blob('leafB' if rr_.random() < 0.5 else 'leafA', x, y, z + 0.18, 0.42, 0.55)
        col = rr_.choice(('fPurple', 'fWhite', 'fYellow', 'fLilac', 'fPurple'))
        for j in range(rr_.randint(5, 8)):
            a, o = rr_.uniform(0, 2 * math.pi), rr_.uniform(0.05, 0.4)
            K.blob(col, x + o * math.cos(a), y + o * math.sin(a), z + rr_.uniform(0.35, 0.6), rr_.uniform(0.07, 0.1), 1.0)


def kerb(role, line, inner, outer, keep, up=0.08, closed=False):
    """A kerb along a line, its outer side to the left of travel, each piece following the ground."""
    bm = K.bm(role)
    n = len(line)
    idx = range(n if closed else n - 1)
    for i in idx:
        p, q = line[i], line[(i + 1) % n]
        dx, dy = q[0] - p[0], q[1] - p[1]
        ln = math.hypot(dx, dy)
        if ln < 1e-6:
            continue
        lx, ly = -dy / ln, dx / ln
        mx, my = (p[0] + q[0]) / 2 + lx * (inner + outer) / 2, (p[1] + q[1]) / 2 + ly * (inner + outer) / 2
        if not keep(mx, my):
            continue
        corners = [(p[0] + lx * inner, p[1] + ly * inner), (q[0] + lx * inner, q[1] + ly * inner), (q[0] + lx * outer, q[1] + ly * outer),
                   (p[0] + lx * outer, p[1] + ly * outer)]
        zs = [max(ground_z(*c) for c in corners)] * 4
        top = [bm.verts.new(PL.p(cx_, cy_, zs[0] + up)) for cx_, cy_ in corners]
        bot = [bm.verts.new(PL.p(cx_, cy_, min(ground_z(*c) for c in corners) - 0.18)) for cx_, cy_ in corners]
        add_prism(bm, top, bot)


def clear_of(x, y):
    if math.hypot(x, y) > REACH - 0.7:
        return False
    if abs(x - BX) < 1.8 and FOOT_Y - 0.3 < y < BY:                 # the Bandstand's steps
        return False
    lx, ly = hall_local(x, y)
    if abs(lx) < 1.2 and -D2 - 1.3 < ly < -D2:                      # the hall's steps
        return False
    if abs(x - GX) < 2.5 and abs(y - GY) < 2.5:                     # the gazebo's landing
        return False
    return True


for k, (pts, hw) in enumerate(PATHS):
    for sgn in (1, -1):
        line = pts if sgn > 0 else list(reversed(pts))
        kerb('kerb', line, hw - 0.07, hw + 0.13, lambda x, y, k=k: clear_of(x, y) and path_d(x, y, skip=k) > 0.05 and lake_d(x, y) > 0.3)
for b in BEDS:
    cx, cy, rx, ry, a, kind = b
    ring = []
    for j in range(int(2 * math.pi * max(rx, ry) / 0.18)):
        t = 2 * math.pi * j / int(2 * math.pi * max(rx, ry) / 0.18)
        u, v = rx * math.cos(t), ry * math.sin(t)
        ring.append((cx + u * math.cos(a) - v * math.sin(a), cy + u * math.sin(a) + v * math.cos(a)))
    kerb('edge', ring, -0.06, 0.12, lambda x, y: math.hypot(x, y) < REACH - 0.7, up=0.18, closed=True)
    rr_ = random.Random(int(cx * 100 + cy * 10))
    area = math.pi * rx * ry
    spots = []
    for _ in range(int(area * 9)):
        u, v = rr_.uniform(-1, 1), rr_.uniform(-1, 1)
        if u * u + v * v > 0.8:
            continue
        x = cx + u * rx * math.cos(a) - v * ry * math.sin(a)
        y = cy + u * rx * math.sin(a) + v * ry * math.cos(a)
        if math.hypot(x, y) > REACH - 1.0 or any(math.hypot(x - sx, y - sy) < (0.55 if kind == 'tropic' else 0.45) for sx, sy in spots):
            continue
        spots.append((x, y))
        clump(x, y, rr_.uniform(1.1, 1.8) if kind == 'tropic' else 0.5, rr_, kind)

# the orchid arches over the path to the hall: hoops of iron dressed in leaves and flowers
for k, t in enumerate((0.28, 0.5)):
    pts, hw = PATHS[3]
    i = int(t * (len(pts) - 1))
    (px, py), (qx, qy) = pts[i], pts[i + 1]
    ln = math.hypot(qx - px, qy - py)
    lx, ly = -(qy - py) / ln, (qx - px) / ln
    ar = random.Random(500 + k)
    for off in (-0.35, 0.35):
        ox, oy = px + (qx - px) / ln * off, py + (qy - py) / ln * off
        prev = None
        for j in range(13):
            th = math.pi * j / 12
            p = (ox + lx * (hw + 0.1) * math.cos(th), oy + ly * (hw + 0.1) * math.cos(th), ground_z(ox, oy) + 2.0 * math.sin(th) + (0.0 if 0 < j < 12 else -0.2))
            if j in (0, 12):
                p = (p[0], p[1], ground_z(p[0], p[1]) - 0.2)
            if prev:
                rod('iron', prev, p, 0.05)
            prev = p
    for j in range(26):
        th = ar.uniform(0.15, math.pi - 0.15)
        x, y = px + lx * (hw + 0.1) * math.cos(th), py + ly * (hw + 0.1) * math.cos(th)
        z = ground_z(px, py) + 2.0 * math.sin(th) + 0.05
        K.blob('leafA' if j % 2 else 'leafB', x + ar.uniform(-0.3, 0.3) * (qx - px) / ln, y + ar.uniform(-0.3, 0.3) * (qy - py) / ln, z, 0.26, 0.8)
        K.blob(ar.choice(('fPurple', 'fLilac', 'fWhite', 'fPurple')), x + ar.uniform(-0.35, 0.35) * (qx - px) / ln, y + ar.uniform(-0.35, 0.35) * (qy - py) / ln,
               z + ar.uniform(-0.1, 0.25), 0.1)

# shrubs round the Bandstand's podium and at the lawns' edges
sr = random.Random(77)
for k in range(24):
    th = 2 * math.pi * k / 24
    if 235 < math.degrees(th) < 305:
        continue
    x, y = BX + (A_P + 1.1) * math.cos(th), BY + (A_P + 1.1) * math.sin(th)
    K.blob(sr.choice(('leafA', 'leafC')), x, y, ground_z(x, y) + 0.3, 0.55, 0.75)
    if k % 3 == 0:
        K.blob(sr.choice(('fWhite', 'fYellow')), x + 0.2, y - 0.2, ground_z(x, y) + 0.7, 0.12)

for lx, ly in [(W2 + 0.95, v) for v in (-3.1, -1.25, 1.25, 3.1)] + [(u, -D2 - 0.95) for u in (-4.4, -3.4, 3.4, 4.4)]:
    x, y = hall_world(lx, ly)
    K.blob(sr.choice(('leafA', 'leafC', 'leafB')), x, y, ground_z(x, y) + 0.3, 0.6, 0.8)
    K.blob(sr.choice(('fWhite', 'fOrange', 'fYellow', 'fPurple')), x + 0.15, y - 0.2, ground_z(x, y) + 0.75, 0.13)

# ------------------------------------------------------------------ Swan Lake: swans, water lilies, sedges along the shore, the island's rocks and ferns
SWANS = []


def swan(x, y, a, sc=1.5):
    c, s_ = math.cos(a), math.sin(a)

    def P(f, side, up):
        return (x + (c * f - s_ * side) * sc, y + (s_ * f + c * side) * sc, WZ + up * sc)

    bm = rbm(RA, 'swan')
    for f, side, up, size in ((0.0, 0.0, 0.1, (0.42, 0.22, 0.17)), (-0.34, 0.0, 0.2, (0.13, 0.1, 0.08)), (-0.06, 0.1, 0.2, (0.28, 0.1, 0.09)),
                              (-0.06, -0.1, 0.2, (0.28, 0.1, 0.09)), (0.5, 0.0, 0.76, (0.09, 0.055, 0.06))):
        m = Matrix.Translation(PL.p(*P(f, side, up))) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((size[0] * sc * S, size[1] * sc * S, size[2] * sc * S, 1.0))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=m)
    neck = [P(0.3, 0.0, 0.2), P(0.4, 0.0, 0.42), P(0.36, 0.0, 0.6), P(0.42, 0.0, 0.74)]
    for p0, p1 in zip(neck, neck[1:]):
        rod('swanNeck', p0, p1, 0.05 * sc, segs=8, d=RA)
    rod('beak', P(0.55, 0.0, 0.75), P(0.68, 0.0, 0.71), 0.025 * sc, segs=6, d=RA)


sw = random.Random(919)
for _ in range(5000):
    if len(SWANS) >= 6:
        break
    x, y = sw.uniform(LC[0] - 8, LC[0] + 8), sw.uniform(LC[1] - 8, LC[1] + 8)
    if lake_d(x, y) > -1.4 or math.hypot(x - ISLE[0], y - ISLE[1]) < ISLE[2] + 1.4 or math.hypot(x, y) > REACH - 2.0 \
            or any(math.hypot(x - a, y - b) < 2.2 for a, b in SWANS) or math.hypot(x - GX, y - GY) < 3.0:
        continue
    SWANS.append((x, y))
    swan(x, y, sw.uniform(0, 2 * math.pi))
lr = random.Random(41)
PADS = []
for _ in range(4000):
    if len(PADS) > 46:
        break
    x, y = lr.uniform(LC[0] - 9, LC[0] + 9), lr.uniform(LC[1] - 9, LC[1] + 9)
    d = lake_d(x, y)
    if not -2.0 < d < -0.5 or math.hypot(x, y) > REACH - 1.2 or nz(x, y, 0.25, 3.0) < 0.15 or math.hypot(x - GX, y - GY) < 2.8 \
            or any(math.hypot(x - a, y - b) < 1.0 for a, b in SWANS) or any(math.hypot(x - a, y - b) < 1.0 for a, b in PADS):
        continue
    PADS.append((x, y))
    r = lr.uniform(0.28, 0.48)
    a0 = lr.uniform(0, 2 * math.pi)
    K.solid('pad', [(x, y)] + [(x + r * math.cos(a0 + 0.35 + (2 * math.pi - 0.7) * i / 12), y + r * math.sin(a0 + 0.35 + (2 * math.pi - 0.7) * i / 12)) for i in range(13)],
            WZ - 0.03, WZ + 0.05 + 0.012 * (len(PADS) % 4))
    if lr.random() < 0.3:
        K.blob(lr.choice(('fWhite', 'fYellow')), x + lr.uniform(-0.1, 0.1), y + lr.uniform(-0.1, 0.1), WZ + 0.12, 0.09, 0.8)
for k in range(120):
    a = 2 * math.pi * k / 120
    if nz(math.cos(a) * 5, math.sin(a) * 5, 1.0, 7.0) < 0.05:
        continue
    r = lake_rb(a) + 0.1
    x, y = LC[0] + r * math.cos(a), LC[1] + r * math.sin(a)
    if math.hypot(x, y) > REACH - 1.0 or math.hypot(x - GX, y - GY) < 2.8 or path_d(x, y) < 0.4:
        continue
    K.blob('sedge', x, y, ground_z(x, y) + 0.15, 0.32, 1.3)
for k in range(10):
    a = 2 * math.pi * k / 10 + 0.3
    x, y = ISLE[0] + (ISLE[2] - 0.15) * math.cos(a), ISLE[1] + (ISLE[2] - 0.15) * math.sin(a)
    K.blob('rock' if k % 2 else 'sedge', x, y, WZ + 0.05, 0.3 if k % 2 else 0.35, 0.7 if k % 2 else 1.2)
    if k % 3 == 0:
        clump(ISLE[0] + 0.9 * math.cos(a + 0.5), ISLE[1] + 0.9 * math.sin(a + 0.5), 1.2, random.Random(k), 'tropic')

# ------------------------------------------------------------------ visitors
SPOTS = [(2.1, -18.5), (0.3, -13.2), (-0.6, -8.6), (-0.4, -9.2), (-4.3, -8.7), (-9.0, -6.9, GZ0 + 0.03), (-10.6, -2.0), (-15.5, -0.4), (-18.0, -0.6),
         (5.8, -16.4), (9.0, -15.0), (6.4, -16.0), (-1.3, 2.0, ZF), (1.4, 3.6, ZF), (0.6, 0.9, ZF), (-0.4, 4.4, ZF), (5.0, -2.0), (-5.4, -4.0),
         (*hall_world(0.8, -3.4), ZH + Z1 * HS)]
K.people(SPOTS, PL.people_scale(1.5), seed=5507)

ROLES = {'iron': M['sbIron'], 'plaster': M['sbPlaster'], 'stone': M['sbStone'], 'floor': M['sbFloor'], 'roof': M['sbRoof'], 'roof2': M['sbRoof2'],
         'core': M['sbCore'], 'kerb': M['sbKerb'], 'edge': M['sbEdge'], 'bark': M['sbBark'], 'palmTrunk': M['sbPalmTrunk'], 'palmBoss': M['sbBark'],
         'frond': M['sbFrond'], 'frond2': M['sbFrond2'], 'dry': M['sbDry'], 'leafA': M['sbLeafA'], 'leafB': M['sbLeafB'], 'leafC': M['sbLeafC'],
         'fPurple': M['sbPurple'], 'fYellow': M['sbYellowF'], 'fOrange': M['sbOrange'], 'fWhite': M['sbWhiteF'], 'fLilac': M['sbLilac'],
         'pad': M['sbPad'], 'sedge': M['sbLeafC'], 'rock': M['sbRockG'], 'swan': M['sbSwan'], 'swanNeck': M['sbSwan'], 'beak': M['sbBeak']}
K.build(ROLES)
for role, bm in RS.items():
    finish(f'{role}Turned', bm, ROLES[role], smooth_sides=True)
for role, bm in RA.items():
    finish(f'{role}Soft', bm, ROLES[role], smooth_all=True)
for k, (mat, blobs) in enumerate(CROWNS.items()):
    blob_cloud(f'crown{k}', mat, blobs, subdivisions=2)

HALL_BEFORE = set(bpy.data.objects)
HROLES = {'hwall': M['sbHallWall'], 'htrim': M['sbHallTrim'], 'hlouvre': M['sbLouvre'], 'hglass': M['window'], 'hroof': M['sbTile'],
          'hridge': M['sbRidge'], 'hcore': M['sbCore'], 'hfloor': M['sbHallFloor']}
KH.build(HROLES, 'bh')
for role, bm in RSH.items():
    finish(f'bh{role}Turned', bm, HROLES[role], smooth_sides=True)
PLACE = Matrix.Translation((BH[0] * S, BH[1] * S, G + ZH * S - G * HS)) @ Matrix.Rotation(PHI, 4, 'Z') @ Matrix.Scale(HS, 4)
for ob in set(bpy.data.objects) - HALL_BEFORE:
    ob.matrix_world = PLACE @ ob.matrix_world

for ob in set(bpy.data.objects) - BEFORE:
    if ob.parent is None:
        ob.matrix_world = TURN @ ob.matrix_world
render('botanic-gardens')
