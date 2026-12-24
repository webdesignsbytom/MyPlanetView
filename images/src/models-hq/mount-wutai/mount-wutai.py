# Mount Wutai (the Buddhist mountain of Manjushri in Shanxi), in the high-quality look (hq.py, parts.py,
# scenery.py), laid out in metres: Tayuan Temple's Great White Stupa, the hero: on its stone terrace its
# Sumeru base of recessed corners under the prayer-wheel gallery, the white bottle-shaped body, the neck,
# the spire of thirteen rings, the bronze canopy hung with plates and the gilded top; the temple's paved court
# in red walls, its painted wooden archway (pailou) at the front, the bell and drum towers, the bronze censer;
# behind on the left, up its steep stair of steps from another archway, Pusa Ding on its hilltop in red walls
# under yellow glazed roofs; the grey-roofed houses of Taihuai on the left; pine woods on the slopes behind,
# broadleaf groups, lawns with drifts; pilgrims.
# Laid out with x across the picture and y away from it, then turned to the camera.
# Run: blender -b --factory-startup -P mount-wutai.py -- out.png 1024 out.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts, RIM_IN
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.03, origin=(0.0, 0.0))
S = PL.S
M['wtWhite'] = cavity(material('wtWhite', '#f3f0e9', 0.6, vary='#ebe7de', vary_scale=10, bump=0.04, bump_scale=200), 0.02, 0.45)
M['wtStone'] = cavity(material('wtStone', '#c6c0b3', 0.85, vary='#bcb6a9', vary_scale=20, bump=0.2, bump_scale=260), 0.02, 0.5)
M['wtMarble'] = cavity(material('wtMarble', '#e4e0d6', 0.7, vary='#dbd7cc', vary_scale=16, bump=0.06, bump_scale=220), 0.02, 0.45)
M['wtRed'] = cavity(material('wtRed', '#a5503d', 0.85, vary='#9a4a38', vary_scale=14, bump=0.05, bump_scale=200), 0.02, 0.5)
M['wtColumn'] = material('wtColumn', '#7a3829', 0.6, vary='#70342a', vary_scale=30)
M['wtLattice'] = material('wtLattice', '#5e3426', 0.75, vary='#553024', vary_scale=40)
M['wtBracket'] = material('wtBracket', '#3f6f69', 0.7, vary='#386660', vary_scale=30)
M['wtBeam'] = material('wtBeam', '#3b5e7e', 0.7, vary='#365775', vary_scale=30)
M['wtTile'] = material('wtTile', '#5b5f63', 0.6, vary='#53575b', vary_scale=40, bump=0.1, bump_scale=200)
M['wtYellow'] = material('wtYellow', '#d4a63a', 0.4, vary='#c79a31', vary_scale=40, bump=0.1, bump_scale=200)
M['wtBronze'] = material('wtBronze', '#7d6436', 0.4, vary='#6f5830', vary_scale=20, metallic=0.6)
M['wtBrick'] = cavity(material('wtBrick', '#9b968d', 0.85, vary='#918c83', vary_scale=18, bump=0.1, bump_scale=220), 0.02, 0.5)
M['wtPave'] = material('wtPave', '#bdb7aa', 0.9, vary='#b3ad9f', vary_scale=40, bump=0.2, bump_scale=400)
M['wtPath'] = material('wtPath', '#cbbfa5', 0.95, vary='#c0b399', vary_scale=60, bump=0.2, bump_scale=500)


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


# ------------------------------------------------------------------ the plan
CX, CY = 13.0, -3.0                                # the Great White Stupa
TH, TZ = 15.0, 2.4                                 # its terrace's half size and top
CTX0, CTX1, CTY0, CTY1 = -4.0, 34.0, -28.0, 16.0   # Tayuan Temple's court in its red walls
PX0, PX1, PY0, PY1, PZ = -30.0, -12.0, 19.0, 32.0, 12.0   # Pusa Ding's hilltop, flat at PZ
SX, SY0, SY1 = -20.5, 5.0, 19.0                    # the stair up to it


def rim_blend(xm, ym):
    return sst(41.0, 48.5, PL.r(xm, ym))


def ground_m(xm, ym):
    dx = max(PX0 - xm, 0.0, xm - PX1)
    dy = max((PY0 - ym) * 10.0 / 14.0, 0.0, ym - PY1)
    hill = PZ * (1.0 - sst(0.0, 10.0, math.hypot(dx, dy)))
    rise = 5.0 * sst(16.0, 30.0, ym) * sst(14.0, 30.0, xm)
    rough = 0.45 * sst(30.0, 38.0, max(ym, xm + 6.0)) * mnoise.noise(Vector((xm * 0.1, ym * 0.1, 3.3)))
    return (max(hill, rise) + rough) * (1.0 - rim_blend(xm, ym))


PATHS = [[(CX, CTY0 - 0.5), (10.0, -36.0), (7.0, -44.0)], [(CTX0 - 0.5, -4.0), (-13.0, -1.0), (SX, SY0 - 1.5)],
         [(SX, SY0 - 1.5), (-24.0, -4.0), (-27.0, -24.0), (-29.5, -36.0)]]


def seg_d(px, py, a, b):
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def path_d(xm, ym):
    return min(seg_d(xm, ym, p[k], p[k + 1]) for p in PATHS for k in range(len(p) - 1))


class Temple(Land):
    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) < RIM_IN:
            xm, ym = to_m(x, y)
            if CTX0 < xm < CTX1 and CTY0 < ym < CTY1 or PX0 + 2.0 < xm < PX1 - 1.0 and PY0 + 0.3 < ym < PY1 - 2.0:
                return IPAVE
            w = 1.3 * (1.0 - sst(36.0, 44.0, PL.r(xm, ym))) * (1.0 + 0.15 * mnoise.noise(Vector((xm * 0.5, ym * 0.5, 5.1))))
            if path_d(xm, ym) < w:
                return IPATH
        return Land.pick(self, z, nzv, x, y)


land = Temple(base=lambda x, y: ground_m(*to_m(x, y)) * S, grass=('#76a046', '#82aa50'), earth='#7d7a4c', cut='#6d5a44')
IPAVE = land.mat(M['wtPave'])
IPATH = land.mat(M['wtPath'])
land.build()
K = Kit(PL)


def hz(xm, ym):
    return land.z(*PL.xy(xm, ym)) / S


def steps_between(a, b, n):
    return [a + (b - a) * k / n for k in range(n + 1)]


# ------------------------------------------------------------------ a hall: stone base, porch columns, lattice doors, red walls, painted brackets, curved roof
def hall(name, cx, cy, w, d, zg, base_h, wall_h, roof_h, bays, tile, gable=0.45, kick=0.7):
    K.box('stone', cx - w / 2 - 1.0, cy - d / 2 - 1.6, cx + w / 2 + 1.0, cy + d / 2 + 1.0, zg - 0.6, zg + base_h)
    n = max(2, round(base_h / 0.25))
    for k in range(1, n):
        K.box('stone', cx - 2.2, cy - d / 2 - 1.6 - 0.4 * k, cx + 2.2, cy - d / 2 - 1.6 - 0.4 * (k - 1), zg - 0.6, zg + base_h * (n - k) / n)
    zb = zg + base_h
    K.box('red', cx - w / 2, cy - d / 2 + 1.3, cx + w / 2, cy + d / 2, zb, zb + wall_h)
    bw = w / bays
    for k in range(bays + 1):
        x = cx - w / 2 + bw * k
        K.box('column', x - 0.3, cy - d / 2, x + 0.3, cy - d / 2 + 0.6, zb, zb + wall_h - 0.1)
    for k in range(bays):
        K.opening('lattice', cx - w / 2 + bw * (k + 0.5), cy - d / 2 + 1.3, zb + 0.3, bw - 1.0, wall_h - 1.6, 0.0, -1.0, 'rect', 0.12)
    K.box('beam', cx - w / 2 - 0.3, cy - d / 2 - 0.05, cx + w / 2 + 0.3, cy - d / 2 + 0.65, zb + wall_h - 0.7, zb + wall_h)
    K.box('bracket', cx - w / 2 - 0.4, cy - d / 2 - 0.2, cx + w / 2 + 0.4, cy + d / 2 + 0.4, zb + wall_h, zb + wall_h + 0.9)
    K.east_roof(name + 'Roof', tile, cx, cy, zb + wall_h + 0.9, w + 3.6, d + 3.6, w * 0.6, roof_h, kick, curve=1.5, ridge_h=0.9,
                roll_r=0.14, roll_step=0.65, gable=gable, gable_mat=M['wtRed'], ends='chiwen', ends_mat=tile)


def pavilion(name, cx, cy, zg, inside):
    """The bell or the drum pavilion: an open pavilion on a low stone platform, its bell or drum hung
    inside, painted brackets, a hipped and gabled roof."""
    K.box('stone', cx - 3.6, cy - 3.6, cx + 3.6, cy + 3.6, zg - 0.6, zg + 1.2)
    for k in range(1, 4):
        K.box('stone', cx - 1.4, cy - 3.6 - 0.4 * k, cx + 1.4, cy - 3.6 - 0.4 * (k - 1), zg - 0.6, zg + 1.2 * (4 - k) / 4)
    for x in (cx - 2.6, cx + 2.6):
        for y in (cy - 2.6, cy + 2.6):
            K.box('column', x - 0.3, y - 0.3, x + 0.3, y + 0.3, zg + 1.2, zg + 5.3)
    K.box('beam', cx - 2.9, cy - 2.9, cx + 2.9, cy + 2.9, zg + 4.7, zg + 5.4)
    K.box('bracket', cx - 3.1, cy - 3.1, cx + 3.1, cy + 3.1, zg + 5.4, zg + 6.1)
    base = tuple(PL.p(cx, cy, zg))
    if inside == 'bell':
        lathe(name + 'Bell', M['wtBronze'], [(r * S, z * S) for r, z in ((0.0, 2.3), (1.3, 2.3), (1.2, 2.6), (1.0, 3.6), (0.9, 4.2), (0.5, 4.5), (0.0, 4.55))], base,
              segs=24, smooth=True)
    else:
        lathe(name + 'Drum', M['wtRed'], [(r * S, z * S) for r, z in ((0.0, 2.2), (1.2, 2.2), (1.4, 2.9), (1.4, 3.5), (1.2, 4.2), (0.0, 4.2))], base,
              segs=24, smooth=True)
    K.box('beam', cx - 0.15, cy - 0.15, cx + 0.15, cy + 0.15, zg + 4.5, zg + 4.8)
    K.east_roof(name + 'Roof', M['wtTile'], cx, cy, zg + 6.1, 8.4, 8.4, 2.6, 2.8, 0.7, curve=1.5, ridge_h=0.7, roll_r=0.13, roll_step=0.6,
                gable=0.45, gable_mat=M['wtRed'], ends='chiwen', ends_mat=M['wtTile'])


def pailou(name, cx, cy, zg, mid, side, h, tile):
    """A painted wooden archway of three bays, the middle one higher: posts on drum stones, blue beams, a
    plaque, green brackets and a little curved roof over each bay."""
    xs = [cx - mid / 2 - side, cx - mid / 2, cx + mid / 2, cx + mid / 2 + side]
    for k, x in enumerate(xs):
        top = h if k in (1, 2) else h - 1.6
        K.box('stone', x - 0.55, cy - 0.9, x + 0.55, cy + 0.9, zg - 0.5, zg + 0.9)
        K.box('column', x - 0.32, cy - 0.32, x + 0.32, cy + 0.32, zg + 0.9, zg + top - 0.2)
    for (a, b), top in (((xs[0], xs[1]), h - 1.6), ((xs[1], xs[2]), h), ((xs[2], xs[3]), h - 1.6)):
        K.box('beam', a, cy - 0.3, b, cy + 0.3, zg + top - 1.6, zg + top - 0.8)
        K.box('bracket', a - 0.3, cy - 0.45, b + 0.3, cy + 0.45, zg + top - 0.8, zg + top)
        K.east_roof(f'{name}Roof{round(a, 1)}', tile, (a + b) / 2, cy, zg + top, b - a + 1.6, 2.4, (b - a) * 0.7, 1.3, 0.45, curve=1.5,
                    ridge_h=0.5, roll_r=0.1, roll_step=0.5, ends='chiwen', ends_mat=tile)
    K.box('beam', xs[1] + 0.3, cy - 0.38, xs[2] - 0.3, cy + 0.38, zg + h - 2.9, zg + h - 2.3)
    K.opening('plaque', cx, cy - 0.38, zg + h - 2.75, 2.2, 0.9, 0.0, -1.0, 'rect', 0.08)


def red_wall_x(x0, x1, y, zg, h=3.0):
    K.box('red', x0, y - 0.4, x1, y + 0.4, zg - 0.6, zg + h)
    K.prism_x('cope', x0 - 0.3, x1 + 0.3, [(y - 0.75, zg + h - 0.05), (y + 0.75, zg + h - 0.05), (y + 0.75, zg + h + 0.15), (y, zg + h + 0.7),
                                         (y - 0.75, zg + h + 0.15)])


def red_wall_y(y0, y1, x, zg, h=3.0):
    K.box('red', x - 0.4, y0, x + 0.4, y1, zg - 0.6, zg + h)
    K.prism_y('cope', y0 - 0.3, y1 + 0.3, [(x - 0.75, zg + h - 0.05), (x + 0.75, zg + h - 0.05), (x + 0.75, zg + h + 0.15), (x, zg + h + 0.7),
                                         (x - 0.75, zg + h + 0.15)])


def yellow_wall_x(x0, x1, y, zg, h=2.6):
    K.box('red', x0, y - 0.4, x1, y + 0.4, zg - 0.6, zg + h)
    K.prism_x('ycope', x0 - 0.3, x1 + 0.3, [(y - 0.75, zg + h - 0.05), (y + 0.75, zg + h - 0.05), (y + 0.75, zg + h + 0.15), (y, zg + h + 0.7),
                                          (y - 0.75, zg + h + 0.15)])


def yellow_wall_y(y0, y1, x, zg, h=2.6):
    K.box('red', x - 0.4, y0, x + 0.4, y1, zg - 0.6, zg + h)
    K.prism_y('ycope', y0 - 0.3, y1 + 0.3, [(x - 0.75, zg + h - 0.05), (x + 0.75, zg + h - 0.05), (x + 0.75, zg + h + 0.15), (x, zg + h + 0.7),
                                          (x - 0.75, zg + h + 0.15)])


# ------------------------------------------------------------------ the Great White Stupa
def cross(a, r):
    """A square of half side a with its corners recessed by r (the stupa's folded-corner plan)."""
    return [(CX - a + r, CY - a), (CX + a - r, CY - a), (CX + a - r, CY - a + r), (CX + a, CY - a + r), (CX + a, CY + a - r), (CX + a - r, CY + a - r),
            (CX + a - r, CY + a), (CX - a + r, CY + a), (CX - a + r, CY + a - r), (CX - a, CY + a - r), (CX - a, CY - a + r), (CX - a + r, CY - a + r)]


K.box('stone', CX - TH, CY - TH, CX + TH, CY + TH, -0.6, TZ - 0.35)
K.box('stone', CX - TH - 0.25, CY - TH - 0.25, CX + TH + 0.25, CY + TH + 0.25, TZ - 0.35, TZ)
for k in range(1, 12):                                                          # the terrace's front stair
    K.box('stone', CX - 4.0, CY - TH - 0.38 * k, CX + 4.0, CY - TH - 0.38 * (k - 1), -0.6, TZ * (12 - k) / 12)
for x0, x1 in ((CX - TH, CX - 4.2), (CX + 4.2, CX + TH)):                       # the white balustrade
    K.box('marble', x0, CY - TH + 0.05, x1, CY - TH + 0.35, TZ, TZ + 0.9)
K.box('marble', CX + TH - 0.35, CY - TH + 0.35, CX + TH - 0.05, CY + TH, TZ, TZ + 0.9)
K.box('marble', CX - TH + 0.05, CY - TH + 0.35, CX - TH + 0.35, CY + TH, TZ, TZ + 0.9)
for z0, z1, a, r in ((0.0, 0.6, 11.4, 2.2), (0.6, 2.8, 11.0, 2.0), (2.8, 3.4, 11.6, 2.3), (3.4, 3.9, 10.2, 1.9), (3.9, 6.2, 9.6, 1.7), (6.2, 6.8, 10.4, 2.0)):
    K.solid('white', cross(a, r), TZ + z0, TZ + z1)
for x, y, nx, ny in ((CX, CY - 9.6, 0.0, -1.0), (CX + 9.6, CY, 1.0, 0.0)):    # carved panels on the upper base
    for u in (-5.0, 0.0, 5.0):
        K.opening('panel', x - ny * u, y + nx * u, TZ + 4.3, 2.6, 1.5, nx, ny, 'rect', 0.1)
base = tuple(PL.p(CX, CY, TZ))
lathe('wtBody', M['wtWhite'], [(r * S, z * S) for r, z in ((0.0, 6.8), (8.6, 6.8), (9.0, 7.2), (8.4, 7.7), (7.6, 7.8), (8.2, 9.5), (9.1, 12.0), (9.6, 14.5),
                                                            (9.6, 16.0), (9.2, 17.4), (8.2, 18.6), (6.4, 19.5), (4.4, 20.0), (0.0, 20.1))], base, segs=72, smooth=True)
K.solid('white', cross(4.6, 1.0), TZ + 19.6, TZ + 22.4)
K.solid('white', cross(5.2, 1.1), TZ + 22.4, TZ + 23.0)
rings = [(0.0, 23.0), (3.9, 23.0), (4.3, 23.5), (3.8, 23.9)]
for k in range(13):                                                              # the spire's thirteen rings
    r, z = 3.5 - 0.15 * k, 23.9 + 1.0 * k
    rings += [(r, z + 0.05), (r, z + 0.72), (r - 0.3, z + 0.84), (r - 0.3, z + 1.0)]
rings += [(0.0, 36.9)]
lathe('wtSpire', M['wtWhite'], [(r * S, z * S) for r, z in rings], base, segs=48, smooth=False)
lathe('wtCanopy', M['wtBronze'], [(r * S, z * S) for r, z in ((0.0, 36.8), (5.0, 36.8), (5.3, 37.3), (4.7, 37.8), (2.2, 38.4), (0.0, 38.5))], base, segs=48, smooth=True)
for k in range(24):                                                              # the plates hung round the canopy
    a = 2 * math.pi * k / 24
    K.turned_box('bronze', CX + 5.0 * math.cos(a), CY + 5.0 * math.sin(a), 0.7, 0.12, TZ + 35.6, TZ + 36.9, a + math.pi / 2)
lathe('wtTop', M['gold'], [(r * S, z * S) for r, z in ((0.0, 38.4), (1.4, 38.4), (1.4, 39.0), (1.0, 39.3), (1.3, 40.2), (1.2, 41.0), (0.7, 41.6), (0.45, 42.2),
                                                       (0.3, 44.5), (0.0, 45.0))], base, segs=24, smooth=True)

# the prayer-wheel gallery round the base under its lean-to of grey tiles, on red posts
GA, GO = 11.0, 14.2
K.prism_x('tile', CX - GO + 0.02, CX + GO - 0.02, [(CY - GO, TZ + 2.3), (CY - GA, TZ + 2.75), (CY - GA, TZ + 3.0), (CY - GO, TZ + 2.55)])
K.prism_y('tile', CY - GO, CY + GO, [(CX + GO, TZ + 2.3), (CX + GA, TZ + 2.75), (CX + GA, TZ + 3.0), (CX + GO, TZ + 2.55)])
K.prism_y('tile', CY - GO, CY + GO, [(CX - GO, TZ + 2.3), (CX - GA, TZ + 2.75), (CX - GA, TZ + 3.0), (CX - GO, TZ + 2.55)])
for k in range(12):
    t = -GO + 0.4 + (2 * GO - 0.8) * k / 11
    K.box('column', CX + t - 0.18, CY - GO + 0.25, CX + t + 0.18, CY - GO + 0.61, TZ, TZ + 2.35)
    K.box('column', CX + GO - 0.61, CY + t - 0.18, CX + GO - 0.25, CY + t + 0.18, TZ, TZ + 2.35)
for k in range(16):                                                              # the prayer wheels
    t = -GA + 1.0 + (2 * GA - 2.0) * k / 15
    K.blob('bronze', CX + t, CY - GA - 0.9, TZ + 1.2, 0.35, 1.6)
    K.blob('bronze', CX + GA + 0.9, CY + t, TZ + 1.2, 0.35, 1.6)

# ------------------------------------------------------------------ Tayuan Temple's court: walls, the archway, bell and drum towers, the censer
red_wall_x(CTX0, CX - 6.0, CTY0, 0.0)
red_wall_x(CX + 6.0, CTX1, CTY0, 0.0)
red_wall_y(CTY0, -6.0, CTX0, 0.0)
red_wall_y(-2.0, CTY1, CTX0, 0.0)
red_wall_y(CTY0, CTY1, CTX1, 0.0)
red_wall_x(CTX0, CTX1, CTY1, 0.0)
pailou('wtGate', CX, CTY0 - 1.5, 0.0, 4.6, 3.4, 8.6, M['wtTile'])
pavilion('wtBell', 1.0, -34.0, 0.0, 'bell')
pavilion('wtDrum', 25.0, -34.0, 0.0, 'drum')
lathe('wtCenser', M['wtBronze'], [(r * S, z * S) for r, z in ((0.0, 0.0), (1.1, 0.0), (1.2, 0.6), (0.6, 0.9), (1.3, 1.3), (1.4, 2.0), (1.0, 2.2), (0.5, 2.3),
                                                               (0.0, 2.35))], tuple(PL.p(CX, CY - TH - 6.5, 0.0)), segs=24, smooth=True)
K.east_roof('wtCenserRoof', M['wtBronze'], CX, CY - TH - 6.5, 3.4, 2.4, 2.4, 0.0, 1.0, 0.25, rolls=False, ridge_h=0.3)
for x in (CX - 0.8, CX + 0.8):
    K.box('bronze', x - 0.1, CY - TH - 6.6, x + 0.1, CY - TH - 6.4, 2.2, 3.45)

# ------------------------------------------------------------------ Pusa Ding: the stair, its archway, the yellow-roofed halls in their walls
edges = steps_between(SY0, SY1, 56)
for k in range(56):
    top = max(hz(x, edges[k + 1]) for x in (SX - 2.0, SX, SX + 2.0)) + 0.06
    K.box('stone', SX - 2.0, edges[k], SX + 2.0, edges[k + 1] + 0.02, top - 1.2, top)
for xa, xb in ((SX - 2.5, SX - 2.0), (SX + 2.0, SX + 2.5)):
    ys = steps_between(SY0, SY1 + 0.5, 28)
    K.prism_x('marble', xa, xb, [(y, min(hz(xa, y), hz(xb, y)) - 0.6) for y in ys] + [(y, max(hz(xa, y), hz(xb, y), hz(SX, y)) + 0.9) for y in reversed(ys)])
pailou('wtPusaGate', SX, SY0 - 2.0, 0.0, 3.8, 2.8, 7.6, M['wtYellow'])
yellow_wall_x(PX0 + 2.0, SX - 3.2, PY0 + 0.3, PZ)
yellow_wall_x(SX + 3.2, PX1 - 1.0, PY0 + 0.3, PZ)
yellow_wall_y(PY0 + 0.3, PY1 - 2.0, PX0 + 2.0, PZ)
yellow_wall_y(PY0 + 0.3, PY1 - 2.0, PX1 - 1.0, PZ)
yellow_wall_x(PX0 + 2.0, PX1 - 1.0, PY1 - 2.0, PZ)
for x in (SX - 2.6, SX + 2.6):                                                  # the gate at the top of the stair
    K.box('red', x - 0.6, PY0 - 0.3, x + 0.6, PY0 + 0.9, PZ - 0.6, PZ + 3.6)
K.box('beam', SX - 3.2, PY0 - 0.3, SX + 3.2, PY0 + 0.9, PZ + 3.0, PZ + 3.6)
K.box('bracket', SX - 3.4, PY0 - 0.45, SX + 3.4, PY0 + 1.05, PZ + 3.6, PZ + 4.2)
K.east_roof('wtPusaGateRoof', M['wtYellow'], SX, PY0 + 0.3, PZ + 4.2, 8.0, 3.2, 5.0, 1.6, 0.5, curve=1.5, ridge_h=0.6, roll_r=0.11, roll_step=0.55,
            ends='chiwen', ends_mat=M['wtYellow'])
hall('wtPusaHall', SX, PY0 + 6.5, 12.0, 5.0, PZ, 0.8, 5.0, 3.8, 5, M['wtYellow'])

# ------------------------------------------------------------------ Taihuai's grey-roofed houses on the left
HOUSES = [(-35.5, -8.5, 8.0, 5.0, 0.17), (-17.5, -13.5, 7.5, 5.0, -0.12), (-36.5, -20.0, 7.5, 5.0, -0.21), (-15.5, -25.0, 8.0, 5.0, 0.09),
          (-22.5, -34.5, 7.5, 4.5, 0.26), (-8.0, -38.0, 8.0, 4.5, -0.16)]
for k, (x, y, w, d, a) in enumerate(HOUSES):
    ca, sa = math.cos(a), math.sin(a)
    g = min(hz(x + i * w / 2 * ca - j * d / 2 * sa, y + i * w / 2 * sa + j * d / 2 * ca) for i in (-1.0, 1.0) for j in (-1.0, 1.0))
    K.turned_box('brick', x, y, w, d, g - 0.5, g + 3.4, a)
    fx, fy = x + d / 2 * sa, y - d / 2 * ca                                    # the front wall's middle, turned with the house
    K.opening('lattice', fx, fy, g + 0.1, 1.3, 2.2, sa, -ca, 'rect', 0.12)
    for u in (-w / 3, w / 3):
        K.opening('lattice', fx + u * ca, fy + u * sa, g + 1.1, 1.3, 1.1, sa, -ca, 'rect', 0.12)
    before = set(bpy.data.objects)
    K.east_roof(f'wtHouse{k}', M['wtTile'], x, y, g + 3.4, w + 1.4, d + 2.0, w + 1.4, 2.0, 0.2, curve=1.3, ridge_h=0.5, roll_r=0.1, roll_step=0.5,
                hips=False, gable=0.02, gable_mat=M['wtBrick'])
    c = Vector((*PL.xy(x, y), 0.0))
    turn = Matrix.Translation(c) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation(-c)
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = turn @ ob.matrix_world

# ------------------------------------------------------------------ pine woods on the slopes, broadleaf groups, lawns, pilgrims
BUILT = [(CTX0 - 1.0, CTY0 - 3.5, CTX1 + 1.0, CTY1 + 1.0), (PX0 + 1.0, PY0 - 1.0, PX1, PY1 - 1.0), (SX - 6.0, SY0 - 3.5, SX + 6.0, SY1 + 1.0),
         (-4.0, -39.0, 6.0, -29.0), (20.0, -39.0, 30.0, -29.0)] + [(x - w / 2 - 2.0, y - d / 2 - 2.0, x + w / 2 + 2.0, y + d / 2 + 2.0) for x, y, w, d, a in HOUSES]


def keep_clear(x, y, r):
    xm, ym = to_m(x, y)
    m = r / S + 0.6
    if any(p - m < xm < q + m and s_ - m < ym < t_ + m for p, s_, q, t_ in BUILT):
        return True
    return path_d(xm, ym) < 1.8 + r / S


PINE = ('#2f5536', '#38603d', '#294c30')
for (gx, gy, gr), seed in (((-37.0, 20.0, 8.0), 31), ((-18.0, 38.0, 7.0), 32), ((2.0, 28.0, 9.0), 33), ((22.0, 30.0, 8.0), 34), ((36.0, 18.0, 7.0), 35),
                           ((-38.0, 4.0, 5.0), 36), ((-8.5, 18.0, 4.5), 37)):
    cx, cy = PL.xy(gx, gy)
    wood(land, area=(cx, cy, gr * S), kind='conifer', size=0.05, density=2.6, cap=90, seed=seed, gaps=0.05, edge=0.12, colours=PINE, avoid=keep_clear)
LEAF = ('#4f7d36', '#5e8c3e', '#456f30')
for (gx, gy, gr), seed in (((-40.0, -16.0, 5.0), 41), ((-14.0, -42.0, 4.5), 42), ((36.0, -26.0, 4.5), 43), ((39.0, -8.0, 4.5), 44),
                           ((-10.0, -2.0, 3.0), 45), ((12.0, -42.0, 3.5), 46)):
    cx, cy = PL.xy(gx, gy)
    wood(land, area=(cx, cy, gr * S), kind='broadleaf', size=0.07, density=2.4, cap=40, seed=seed, gaps=0.05, edge=0.12, colours=LEAF, avoid=keep_clear)
grass_drifts(land, area=None, size=0.02, density=3.0, cap=800, seed=51, colours=('#6a9440', '#7da64a', '#5e8536'), avoid=keep_clear)

spots = [(CX - 2.0, CTY0 - 4.0), (CX + 1.5, CTY0 - 6.5), (CX - 5.5, -22.0), (CX + 3.5, -24.5), (CX + 6.0, -20.0), (-1.0, -14.0), (31.0, -12.0),
         (20.0, -24.0), (SX + 0.6, 10.0), (SX - 0.8, 14.5), (SX + 0.5, SY0 - 4.5), (-15.0, PY0 + 1.4), (-26.0, -16.0), (-12.0, -1.5), (8.0, -40.0),
         (CX - 1.0, -31.5)]
pts = [(x, y, hz(x, y)) for x, y in spots]
K.people(pts, PL.people_scale(exaggerate=1.5), seed=314)

K.build({'white': M['wtWhite'], 'stone': M['wtStone'], 'marble': M['wtMarble'], 'red': M['wtRed'], 'column': M['wtColumn'], 'lattice': M['wtLattice'],
         'bracket': M['wtBracket'], 'beam': M['wtBeam'], 'tile': M['wtTile'], 'cope': M['wtTile'], 'ycope': M['wtYellow'], 'bronze': M['wtBronze'],
         'brick': M['wtBrick'], 'panel': M['wtMarble'], 'plaque': M['gold'], 'dark': M['shadow']})

R = Matrix.Rotation(math.radians(-44.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('mount-wutai')
