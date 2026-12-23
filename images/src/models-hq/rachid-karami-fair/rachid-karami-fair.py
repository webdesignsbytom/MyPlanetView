# The Rachid Karami International Fair, Tripoli, in the high-quality look (hq.py, parts.py, scenery.py),
# laid out in metres: Oscar Niemeyer's fairground of white concrete in its gardens. Across the back the
# Grand Canopy, the long gently curved exhibition hall, its flat roof on rows of round columns, a deep
# fascia round its edge and rows of skylights along it, its ends rounded. On the left the dome of the
# Experimental Theatre, a great low shell of board-marked concrete with an arched mouth cut in its side, a
# ring of paving round it, a reflecting pool behind it. On the right the open-air theatre: its round stage
# under the soaring parabolic arch, the terraced seats curving round behind. In front the Lebanese
# Pavilion standing in its reflecting pool, a long white block on a row of round arches each side; and
# the Museum of Space, a disc held up on one column with a stair curling up beside it. Wide pale
# concourses between lawns, rows of palms along them, visitors about. The site is drawn closer
# together than it is, so its buildings fit on one tile.
# Run: blender -b --factory-startup -P rachid-karami-fair.py -- rachid-karami-fair-1024.png 1024 rachid-karami-fair.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood
from mathutils import noise as mnoise

setup(base=False)
rng = random.Random(1962)
PL = Plan(0.0125, origin=(0.0, 10.0))
S = PL.S
K = Kit(PL)

# the Grand Canopy: an arc about (0, CY), centreline radius RC, half width HWC, from -TH to TH radians
CY, RC, HWC, TH = -318.0, 400.0, 20.0, math.radians(9.5)
CZ = 9.0                                     # its roof's underside
DOME = (-52.0, 6.0, 28.0, 20.0)              # centre, base radius, height
STAGE = (55.0, 0.0, 12.0)                  # the open-air theatre's stage: centre, radius
ARCH_SPAN, ARCH_H = 54.0, 27.0
PAV = (-30.0, -60.0, 50.0, 14.0)             # the Lebanese Pavilion: centre, length, width
POOL_P = (-30.0, -60.0, 72.0, 30.0)          # its pool
POOL_D = [(-95.0, 37.0), (-30.0, 37.0), (-18.0, 44.0), (-28.0, 52.0), (-88.0, 52.0), (-100.0, 45.0)]
MUSEUM = (45.0, -56.0)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def inside(poly, x, y):
    c = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            c = not c
    return c


def in_pool_p(x, y):
    return abs(x - POOL_P[0]) < POOL_P[2] / 2 and abs(y - POOL_P[1]) < POOL_P[3] / 2


def canopy_uv(x, y):
    """(along the canopy's centreline in radians, across it in metres out from the centreline)."""
    return math.atan2(x, y - CY), math.hypot(x, y - CY) - RC


def under_canopy(x, y, grow=0.0):
    a, d = canopy_uv(x, y)
    if abs(a) <= TH:
        return abs(d) < HWC + grow
    end = (RC * math.sin(math.copysign(TH, a)), CY + RC * math.cos(TH))
    return math.hypot(x - end[0], y - end[1]) < HWC + grow


def concourse(x, y):
    """The paved walks and squares."""
    if under_canopy(x, y, 8.0):
        return True
    if math.hypot(x - DOME[0], y - DOME[1]) < DOME[2] + 9.0:
        return True
    if math.hypot(x - STAGE[0], y - STAGE[1]) < 50.0 and y > STAGE[1] - 16.0:
        return True
    if abs(x - POOL_P[0]) < POOL_P[2] / 2 + 6.0 and abs(y - POOL_P[1]) < POOL_P[3] / 2 + 6.0:
        return True
    if math.hypot(x - MUSEUM[0], y - MUSEUM[1]) < 18.0:
        return True
    if abs(y + 32.0 + 0.05 * x) < 7.0 or abs(x + 0.08 * y) < 7.0:          # the two main walks crossing
        return True
    return inside(POOL_D, x, y) or inside([(x_ + d_, y_ + e_) for (x_, y_), (d_, e_) in zip(POOL_D, ((-6, -6), (6, -6), (6, 0), (6, 6), (-6, 6), (-6, 0)))], x, y)


def ground(x, y):
    if in_pool_p(x, y) or inside(POOL_D, x, y):
        return -0.45
    return 0.0


M['rkLawn'] = material('rkLawn', '#79a24a', 0.92, vary='#6c9643', vary_scale=4.0, bump=0.15, bump_scale=320.0)
M['rkPave'] = material('rkPave', '#d6d1c6', 0.8, vary='#cbc5b8', vary_scale=1.0 / (3.0 * S), bump=0.2, bump_scale=1.0 / (0.6 * S))
M['rkPool'] = material('rkPool', '#4b97ab', 0.1, vary='#5aa5b6', vary_scale=5.0, bump=0.04, bump_scale=40.0, coat=0.5)


def pick(z, nzv, x, y):
    X, Y = x / S + PL.ox, y / S + PL.oy
    if z < -0.3 * S:
        return 2
    return 1 if concourse(X, Y) else 0


ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M['rkLawn'], M['rkPave'], M['rkPool']], pick, rings=300, segs=900)


def ring_pts(cx, cy, r, n=48, a0=0.0, a1=2 * math.pi):
    return [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n)]


# ------------------------------------------------------------------ the Grand Canopy
def canopy_outline(off, n=90):
    """The canopy's outline grown by `off` metres: its outer arc, the rounded east end, the inner arc back, the west end."""
    pts = []
    for k in range(n + 1):
        a = -TH + 2 * TH * k / n
        pts.append((math.sin(a) * (RC + HWC + off), CY + math.cos(a) * (RC + HWC + off)))
    ex, ey = RC * math.sin(TH), CY + RC * math.cos(TH)
    for k in range(1, 16):
        t = math.pi * k / 16
        a = TH
        nx, ny = math.sin(a), math.cos(a)
        tx, ty = math.cos(a), -math.sin(a)
        pts.append((ex + (HWC + off) * (nx * math.cos(t) + tx * math.sin(t)), ey + (HWC + off) * (ny * math.cos(t) + ty * math.sin(t))))
    for k in range(n + 1):
        a = TH - 2 * TH * k / n
        pts.append((math.sin(a) * (RC - HWC - off), CY + math.cos(a) * (RC - HWC - off)))
    wx, wy = -RC * math.sin(TH), CY + RC * math.cos(TH)
    for k in range(1, 16):
        t = math.pi * k / 16
        a = -TH
        nx, ny = math.sin(a), math.cos(a)
        tx, ty = -math.cos(a), math.sin(a)
        pts.append((wx + (HWC + off) * (-nx * math.cos(t) + tx * math.sin(t)), wy + (HWC + off) * (-ny * math.cos(t) + ty * math.sin(t))))
    return pts


roof = canopy_outline(0.0)
K.solid('concrete', roof, CZ, CZ + 1.1)
K.band('concrete', roof, CZ - 0.6, CZ + 2.0, 0.35)                     # the deep fascia round its edge
K.band('shade', roof, CZ - 0.6, CZ - 0.2, 0.05)
for k in range(40):                                                     # skylights in two rows along it
    a = -TH + 0.03 + (2 * TH - 0.06) * k / 39
    for d in (-7.0, 7.0):
        cx, cy = math.sin(a) * (RC + d), CY + math.cos(a) * (RC + d)
        K.turned_box('skylight', cx, cy, 5.0, 3.2, CZ + 1.05, CZ + 1.6, -a)
        K.turned_box('concrete', cx, cy, 5.8, 4.0, CZ + 1.05, CZ + 1.35, -a)
cols = []
for k in range(26):                                                     # its columns in three rows
    a = -TH + 2 * TH * k / 25
    for d in (-13.0, 0.0, 13.0):
        cols.append((math.sin(a) * (RC + d), CY + math.cos(a) * (RC + d)))
for k, (x, y) in enumerate(cols):
    column(f'canCol{k}', M['whiteStone'], *PL.xy(x, y), G, CZ * S, 0.55 * S, segs=10)


# ------------------------------------------------------------------ the dome of the Experimental Theatre, its mouth cut in its side
def dome_shell(cx, cy, r, h, mouth_a, mouth_w, mouth_h, thick=1.2, na=256, ne=60):
    """A spherical cap of radius r at its foot and h high, a shell `thick` deep, with an arched mouth centred
    on the bearing mouth_a (radians), mouth_w radians wide, mouth_h metres high at its middle."""
    R = (r * r + h * h) / (2 * h)
    zc = h - R

    def point(i, j, inner):
        a = 2 * math.pi * i / na
        phi0 = math.asin(r / R)
        phi = phi0 * (1 - j / ne)
        rr = R - (thick if inner else 0.0)
        return PL.p(cx + rr * math.sin(phi) * math.cos(a), cy + rr * math.sin(phi) * math.sin(a), max(-0.3, zc + rr * math.cos(phi)))

    def hole(i, j):
        a = 2 * math.pi * (i + 0.5) / na
        da = (a - mouth_a + math.pi) % (2 * math.pi) - math.pi
        if abs(da) > mouth_w / 2:
            return False
        z = zc + R * math.cos(math.asin(r / R) * (1 - (j + 0.5) / ne))
        top = mouth_h * math.sqrt(max(0.0, 1.0 - (2 * da / mouth_w) ** 2))
        return z < top

    bm_ = bmesh.new()
    outer = [[bm_.verts.new(point(i, j, False)) for j in range(ne + 1)] for i in range(na)]
    inner = [[bm_.verts.new(point(i, j, True)) for j in range(ne + 1)] for i in range(na)]
    for i in range(na):
        i2 = (i + 1) % na
        for j in range(ne):
            if hole(i, j):
                continue
            bm_.faces.new((outer[i][j], outer[i2][j], outer[i2][j + 1], outer[i][j + 1]))
            bm_.faces.new((inner[i][j + 1], inner[i2][j + 1], inner[i2][j], inner[i][j]))
            if j == 0:
                bm_.faces.new((outer[i][0], inner[i][0], inner[i2][0], outer[i2][0]))
            if hole((i - 1) % na, j):
                bm_.faces.new((outer[i][j], outer[i][j + 1], inner[i][j + 1], inner[i][j]))
            if hole(i2, j):
                bm_.faces.new((outer[i2][j + 1], outer[i2][j], inner[i2][j], inner[i2][j + 1]))
            if j > 0 and hole(i, j - 1):
                bm_.faces.new((outer[i2][j], outer[i][j], inner[i][j], inner[i2][j]))
    bmesh.ops.remove_doubles(bm_, verts=bm_.verts, dist=1e-6)
    return bm_


M['rkConcrete'] = cavity(material('rkConcrete', '#e7e4dc', 0.85, vary='#d9d5cb', vary_scale=1.0 / (6.0 * S), bump=0.25, bump_scale=1.0 / (0.4 * S)), 0.02, 0.55)
M['rkDome'] = cavity(material('rkDome', '#e3dfd5', 0.85, vary='#d2cdc1', vary_scale=1.0 / (5.0 * S), bump=0.3, bump_scale=1.0 / (0.5 * S)), 0.02, 0.55)
MOUTH = (math.radians(-105.0), math.radians(44.0), 11.0)
bm = dome_shell(DOME[0], DOME[1], DOME[2], DOME[3], *MOUTH)


def mouth_frame():
    """The mouth's lip: a smooth round moulding along the arch it is cut to, standing on the dome's skin."""
    cx, cy, r, h = DOME
    R = (r * r + h * h) / (2 * h)
    zc = h - R
    ma, mw, mh = MOUTH
    pts = []
    for k in range(61):
        t = -1.0 + 2.0 * k / 60
        da = t * mw / 2
        z = max(0.0, mh * math.sqrt(max(0.0, 1.0 - t * t)))
        if abs(t) > 0.985:
            z = 0.0
        rho = math.sqrt(max(0.0, R * R - (z - zc) ** 2)) + 0.25
        a = ma + da
        pts.append(PL.p(cx + rho * math.cos(a), cy + rho * math.sin(a), z))
    tube('domeMouth', M['rkConcrete'], pts, 0.95 * S, resolution=3)


mouth_frame()
finish('dome', bm, M['rkDome'], smooth_all=True)
M['rkFloor'] = material('rkFloor', '#5c574f', 0.9)
cylinder('domeFloor', M['rkFloor'], (DOME[2] - 1.5) * S, 0.2 * S, PL.p(DOME[0], DOME[1], -0.05), segs=64)
K.band('concrete', ring_pts(DOME[0], DOME[1], DOME[2] + 0.2, 96), -0.2, 0.6, 0.6)
lathe('domeOculus', M['rkConcrete'], [(3.2 * S, 0.0), (3.2 * S, 0.9 * S), (2.4 * S, 0.9 * S), (2.4 * S, 0.0)], PL.p(DOME[0], DOME[1], DOME[3] - 0.5), segs=32)


# ------------------------------------------------------------------ the open-air theatre: stage, arch, seats
sx, sy, sr = STAGE
K.solid('concrete', ring_pts(sx, sy, sr, 64), -0.2, 1.4)
K.band('shade', ring_pts(sx, sy, sr, 64), 1.0, 1.3, 0.12)
for k in range(8):                                                      # the terraced seats behind it
    r0, r1 = sr + 8.0 + k * 3.0, sr + 8.0 + (k + 1) * 3.0
    arc_o = ring_pts(sx, sy, r1, 40, math.radians(25), math.radians(155)) + [(sx + r1 * math.cos(math.radians(155)), sy + r1 * math.sin(math.radians(155)))]
    arc_i = ring_pts(sx, sy, r0, 40, math.radians(25), math.radians(155)) + [(sx + r0 * math.cos(math.radians(155)), sy + r0 * math.sin(math.radians(155)))]
    K.solid('seat' if k % 2 == 0 else 'concrete2', arc_i + list(reversed(arc_o)), -0.2, 0.6 + k * 0.85)
bm = K.bm('concrete')
prof = []
for k in range(41):                                                     # the parabolic arch over the stage
    t = -1.0 + 2.0 * k / 40
    prof.append((sx + t * ARCH_SPAN / 2, ARCH_H * (1.0 - t * t)))
for k, (x, z) in enumerate(prof[:-1]):
    x2, z2 = prof[k + 1]
    th0 = 4.4 - 1.6 * (1.0 - abs(-1.0 + 2.0 * k / 40))
    th1 = 4.4 - 1.6 * (1.0 - abs(-1.0 + 2.0 * (k + 1) / 40))
    dx, dz = x2 - x, z2 - z
    L = math.hypot(dx, dz)
    nx_, nz_ = -dz / L, dx / L
    w0 = 2.2
    quad = [(x - nx_ * th0 / 2, z - nz_ * th0 / 2), (x2 - nx_ * th1 / 2, z2 - nz_ * th1 / 2), (x2 + nx_ * th1 / 2, z2 + nz_ * th1 / 2), (x + nx_ * th0 / 2, z + nz_ * th0 / 2)]
    front = [bm.verts.new(PL.p(qx, sy - w0, qz - (0.8 if k == 0 and i in (0, 3) else 0.0))) for i, (qx, qz) in enumerate(quad)]
    back = [bm.verts.new(PL.p(qx, sy + w0, qz - (0.8 if k == 0 and i in (0, 3) else 0.0))) for i, (qx, qz) in enumerate(quad)]
    add_prism(bm, front, back)


# ------------------------------------------------------------------ the Lebanese Pavilion in its pool
px, py, pl_, pw = PAV
K.band('concrete', [(POOL_P[0] - POOL_P[2] / 2, POOL_P[1] - POOL_P[3] / 2), (POOL_P[0] + POOL_P[2] / 2, POOL_P[1] - POOL_P[3] / 2),
                    (POOL_P[0] + POOL_P[2] / 2, POOL_P[1] + POOL_P[3] / 2), (POOL_P[0] - POOL_P[2] / 2, POOL_P[1] + POOL_P[3] / 2)], -0.6, 0.35, 0.7)
K.box('concrete', px - pl_ / 2, py - pw / 2, px + pl_ / 2, py + pw / 2, -0.6, 0.6)             # its podium over the water
K.box('shade', px - pl_ / 2 + 2.0, py - pw / 2 + 2.0, px + pl_ / 2 - 2.0, py + pw / 2 - 2.0, 0.5, 6.4)
K.box('concrete', px - pl_ / 2, py - pw / 2, px + pl_ / 2, py + pw / 2, 6.4, 9.0)                # the long block on its arches
K.band('concrete', [(px - pl_ / 2, py - pw / 2), (px + pl_ / 2, py - pw / 2), (px + pl_ / 2, py + pw / 2), (px - pl_ / 2, py + pw / 2)], 8.6, 9.3, 0.3)
NA = 12
for k in range(NA + 1):
    x = px - pl_ / 2 + 0.6 + (pl_ - 1.2) * k / NA
    for yy in (py - pw / 2 + 0.6, py + pw / 2 - 0.6):
        column(f'pavCol{k}{yy:.0f}', M['whiteStone'], *PL.xy(x, yy), PL.p(0, 0, 0.6).z, 5.0 * S, 0.45 * S, segs=10)
for k in range(NA):
    x = px - pl_ / 2 + 0.6 + (pl_ - 1.2) * (k + 0.5) / NA
    bay = (pl_ - 1.2) / NA
    for yy, ny in ((py - pw / 2, -1.0), (py + pw / 2, 1.0)):
        K.relief('concrete', x, yy, 0.0, ny, -0.6, 0.0, [(u, 4.0 + zz) for u, zz in K.arch_band(bay, 2.4, bay - 1.0, 2.2, 'round')])
        K.relief('concrete', x, yy, 0.0, ny, -0.6, 0.0, [(-bay / 2, 6.4), (bay / 2, 6.4), (bay / 2, 6.5), (-bay / 2, 6.5)])
for x in (px - pl_ / 2, px + pl_ / 2):
    K.box('concrete', x - 0.4, py - pw / 2, x + 0.4, py + pw / 2, 0.6, 6.5)
for k in range(5):                                                      # stepping stones across the pool to it
    K.box('concrete', px - 1.6, POOL_P[1] - POOL_P[3] / 2 + 1.0 + k * 2.4, px + 1.6, POOL_P[1] - POOL_P[3] / 2 + 2.6 + k * 2.4, -0.6, 0.15)
K.band('concrete', POOL_D, -0.6, 0.3, 0.7)


# ------------------------------------------------------------------ the Museum of Space: a disc on one column, a stair curling up to it
mx, my = MUSEUM
cylinder('musCol', M['rkConcrete'], 2.4 * S, 15.0 * S, PL.p(mx, my, 0.0), segs=24, r2=1.6 * S)
lathe('musDisc', M['rkConcrete'], [(0.0, 0.0), (6.0 * S, 0.0), (13.0 * S, 1.3 * S), (13.0 * S, 2.2 * S), (12.2 * S, 2.2 * S), (12.2 * S, 1.6 * S), (0.0, 1.6 * S)],
      PL.p(mx, my, 14.6), segs=64)
for k in range(40):
    a = math.radians(-60 + k * 10.0)
    z = 0.4 + k * 0.37
    K.turned_box('concrete', mx + 4.2 * math.cos(a), my + 4.2 * math.sin(a), 4.4, 1.2, z, z + 0.3, a)
tube('musRail', M['iron'], [PL.p(mx + 12.7 * math.cos(2 * math.pi * k / 48), my + 12.7 * math.sin(2 * math.pi * k / 48), 17.3) for k in range(49)], 0.06 * S)


# ------------------------------------------------------------------ palms along the walks, people
palms = []
for k in range(-9, 10):
    x = k * 12.0
    y = -32.0 - 0.05 * x
    for side in (-1, 1):
        palms.append((x, y + side * 9.5))
placed = 0
for x, y in palms:
    if PL.r(x, y) > PL.reach - 8.0 or under_canopy(x, y, 4.0) or in_pool_p(x, y) or inside(POOL_D, x, y):
        continue
    if math.hypot(x - DOME[0], y - DOME[1]) < DOME[2] + 6.0 or math.hypot(x - STAGE[0], y - STAGE[1]) < 22.0 or math.hypot(x - MUSEUM[0], y - MUSEUM[1]) < 16.0:
        continue
    K.palm(x, y, rng.uniform(10.0, 13.0), 0.0, name=f'palm{placed}')
    placed += 1


def clear_of(X, Y, r):
    if concourse(X, Y) or in_pool_p(X, Y) or inside(POOL_D, X, Y):
        return False
    return math.hypot(X - STAGE[0], Y - STAGE[1]) > 50.0 + r


for k, (cx, cy, r) in enumerate(((-82.0, -60.0, 20.0), (84.0, -62.0, 20.0), (98.0, 28.0, 12.0), (-102.0, 12.0, 12.0), (0.0, -96.0, 16.0))):
    wood(None, (*PL.xy(cx, cy), r * S), kind='broadleaf', size=0.045, cap=40, seed=7 + k,
         avoid=lambda x, y, r: not clear_of(x / S + PL.ox, y / S + PL.oy, r / S))

SC = PL.people_scale(exaggerate=1.5)
spots = []
while len(spots) < 40:
    x, y = rng.uniform(-120, 120), rng.uniform(-110, 130)
    if PL.r(x, y) < PL.reach - 10 and concourse(x, y) and not in_pool_p(x, y) and not inside(POOL_D, x, y) \
            and math.hypot(x - DOME[0], y - DOME[1]) > DOME[2] + 1.0 and math.hypot(x - STAGE[0], y - STAGE[1]) > sr + 1.0 \
            and math.hypot(x - MUSEUM[0], y - MUSEUM[1]) > 8.0:
        spots.append((x, y, 0.0))
K.people(spots, SC, seed=3)

K.build({'concrete': M['rkConcrete'],
         'concrete2': cavity(material('rkConcrete2', '#c2bdb2', 0.85, vary='#cfcabe', vary_scale=1.0 / (6.0 * S), bump=0.25, bump_scale=1.0 / (0.4 * S)), 0.02, 0.55),
         'shade': material('rkShade', '#45423d', 0.9),
         'seat': cavity(material('rkSeat', '#cfcac0', 0.85, vary='#c4beb3', vary_scale=1.0 / (6.0 * S)), 0.02, 0.55),
         'skylight': material('rkSkylight', '#7f9aa6', 0.25, coat=0.4),
         'palm': material('rkFrond', '#4f8a36', 0.75, vary='#5e9a3e', vary_scale=60.0),
         'lampGlass': material('rkLampGlass', '#f1e8c8', 0.4)})
render('rachid-karami-fair')
