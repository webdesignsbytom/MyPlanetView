# Provins in the high-quality look (hq.py, parts.py, scenery.py): the upper town's Tour César, the 12th-century
# keep of the counts of Champagne. On its grassy motte, girdled by the "pâté aux Anglais" (the massive round
# jacket of masonry the English built about its foot, a terrace behind a crenellated parapet with its wall
# walk, the doorway set deep in its orders of arches at the head of the stair), the keep rises square, then
# octagonal, four round turrets corbelled out at its corners; every wall in real ashlar, course on course of
# blocks standing proud of their joints, the arrow slits and windows deep in their stone surrounds; the
# corbel table at the top, then the tall octagonal roof in courses of brown tiles with its hip rolls and
# bell-cast flare, the lantern at its head, the turrets under cones of their own. Round the motte's foot a
# cobbled lane, the square before the stair up, and the half-timbered and stone houses of the upper town:
# stone ground floors, jettied upper storeys with their posts, rails, braces and joist ends standing proud
# of the plaster, windows in frames, doors set in, quoins on the stone houses, tiled roofs in courses with
# their overhang, ridge, dormers and chimneys. Trees in groups behind the houses; visitors.
# Run: blender -b --factory-startup -P provins.py -- provins-1024.png 1024 provins.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN, REACH
from mathutils import noise as mnoise

setup(base=False)
S = 0.028
PV = Plan(S)
TX, TY = 0.0, 4.0                 # the keep's centre, metres
MOTTE_TOP, MOTTE_FOOT, MOTTE_H = 19.0, 27.0, 5.0
LANE0, LANE1 = 27.0, 31.5
SQ_A0, SQ_A1 = math.radians(-125.0), math.radians(-55.0)       # the square before the stair, by angle from the keep


GAPS = [math.radians(72.0), math.radians(168.0)]                 # where lanes leave the ring, between the houses


def ang_in(a, a0, a1):
    return a0 < a < a1


def on_lane_out(d, a, m=0.0):
    return d > LANE1 - 1.0 and any(abs((a - g + math.pi) % (2 * math.pi) - math.pi) * d < 3.2 + m for g in GAPS)


def in_square(d, a):
    return ang_in(a, SQ_A0, SQ_A1) and LANE0 - 2.0 < d < 46.0


def polar(x, y):
    """A tile point as (metres from the keep, angle)."""
    u, v = x / S - TX, y / S - TY
    return math.hypot(u, v), math.atan2(v, u)


def base(x, y):
    d, a = polar(x, y)
    rise = MOTTE_H * (1.0 - sst(MOTTE_TOP, MOTTE_FOOT, d))
    return rise * S + 0.005 * mnoise.noise(Vector((x * 1.6, y * 1.6, 3.7)))


class Site:
    """The lane's cobbles round the motte's foot and the square's paving."""
    order = 0

    def __init__(self, land):
        self.cobble = land.mat(ashlar('pvCobble', '#a39b8c', '#8b8477', '#aea697', 0.35, 0.25, S))
        self.pave = land.mat(ashlar('pvPaving', '#b7ae9c', '#9c9484', '#c0b8a6', 1.2, 0.8, S))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        d, a = polar(x, y)
        if in_square(d, a):
            return self.pave
        if LANE0 < d < LANE1 + 0.8 * mnoise.noise(Vector((x * 12.0, y * 12.0, 1.0))) or on_lane_out(d, a):
            return self.cobble
        return None

    def clear(self, x, y, r):
        d, a = polar(x, y)
        m = r / S + 1.0
        if in_square(d, a) or LANE0 - m < d < LANE1 + m or on_lane_out(d, a, m):
            return False
        return d > 18.0 + m

    def dress(self):
        pass


land = Land(base=base, grass=('#6f9443', '#86a552'), earth='#7d6a4f')
land.add(Site(land))
land.build(rings=330, segs=1050)

# ------------------------------------------------------------------ materials
BLOCK = cavity(material('pvBlock', '#cdbfa3', 0.85, vary='#b6a88c', vary_scale=1.0 / (1.4 * S), bump=0.2, bump_scale=1.0 / (0.25 * S)), 0.03, 0.55)
CORE = material('pvCore', '#9a8e78', 0.95)                       # the mortar in the joints, behind the blocks
TRIM = cavity(material('pvTrim', '#ddd2ba', 0.75, vary='#cec3aa', vary_scale=1.0 / (1.5 * S), bump=0.12, bump_scale=1.0 / (0.2 * S)), 0.02, 0.55)
PAVE = ashlar('pvTerrace', '#bdb29c', '#a99e89', '#c5baa4', 1.6, 1.2, S)
STONE = cavity(material('pvStone', '#c2b79f', 0.88, vary='#b0a58d', vary_scale=1.0 / (1.2 * S), bump=0.35, bump_scale=1.0 / (0.12 * S)), 0.02, 0.5)
TILE = material('pvTile', '#93533a', 0.75, vary='#7d4633', vary_scale=1.0 / (1.5 * S), bump=0.3, bump_scale=1.0 / (0.2 * S))
TILE2 = material('pvTile2', '#84563f', 0.75, vary='#734936', vary_scale=1.0 / (1.5 * S), bump=0.3, bump_scale=1.0 / (0.2 * S))
RIDGE = material('pvRidge', '#6f3d2b', 0.7)
RENDER = material('pvRender', '#e8dec6', 0.9, vary='#dbd0b6', vary_scale=1.0 / (2.0 * S), bump=0.15, bump_scale=1.0 / (0.3 * S))
TIMBER = material('pvTimber', '#4e3322', 0.8, vary='#5c3e2a', vary_scale=1.0 / (1.0 * S))
DOOR = material('pvDoor', '#6a4529', 0.7, vary='#5a3a22', vary_scale=1.0 / (0.4 * S))
GLASS = material('pvGlass', '#2e353c', 0.3)
SHADE = material('pvShade', '#2b2622', 0.95)
SLATE = material('pvSlate', '#4f5257', 0.6)
MATS = {'block': BLOCK, 'core': CORE, 'trim': TRIM, 'pave': PAVE, 'stone': STONE, 'tile': TILE, 'tile2': TILE2, 'ridge': RIDGE,
        'render': RENDER, 'timber': TIMBER, 'door': DOOR, 'glass': GLASS, 'shade': SHADE, 'dark': SHADE, 'lead': SLATE}
G0 = MOTTE_H                       # the motte's top, metres above the town


def lathe_m(name, mat, prof, cx, cy, z0=0.0, segs=8, rot=22.5, smooth=False):
    """A solid of revolution from (radius, height) pairs in metres about (cx, cy), an octagon's flats square
    to the axes when segs is 8."""
    m = (Matrix.Translation(PV.p(cx, cy, 0.0)) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Translation(-PV.p(cx, cy, 0.0)))
    lathe(name, mat, [(r * S, (z + z0) * S) for r, z in prof], PV.p(cx, cy, 0.0), segs=segs, matrix=m, smooth=smooth)


def spire(name, cx, cy, z0, z1, R0, flare, course, rot=22.5, lip=0.13, segs=8, zt=None, mat=TILE, hips=0.0):
    """A tiled spire: faceted, its tiles laid in courses, each course's foot standing a lip proud of the one
    above so every course throws a line of shadow; a bell-cast flare at its foot; cut off flat at zt (for
    a lantern) when given; with `hips` a roll of ridge tiles of that radius down each hip."""
    zt = z1 if zt is None else zt

    def rad(z):
        t = (z - z0) / (z1 - z0)
        return R0 * (1.0 - t) * (1.0 + flare * (1.0 - t) ** 8) / (1.0 + flare)
    n = max(4, int(round((zt - z0) / course)))
    prof, hip = [], []
    for j in range(n):
        za, zb = z0 + (zt - z0) * j / n, z0 + (zt - z0) * (j + 1) / n
        prof += [(rad(za) + lip * (1.0 - j / n), za), (rad(zb) + 0.02, zb)]
        hip.append((rad(za) + lip * (1.0 - j / n), za))
    hip.append((rad(zt) + 0.02, zt))
    prof.append((0.0, zt))
    lathe_m(name, mat, prof, cx, cy, segs=segs, rot=rot)
    if hips:
        for k in range(segs):
            a = math.radians(rot) + 2 * math.pi * k / segs
            tube(f'{name}Hip{k}', RIDGE, [PV.p(cx + r * math.cos(a), cy + r * math.sin(a), z + hips * 0.3) for r, z in hip], hips * S)


def ring_m(name, mat, r_in, r_out, z0, z1, cx, cy, segs=96):
    """A ring (an annulus, closed, no discs across it) about (cx, cy), in metres."""
    annulus(name, mat, r_out * S, r_in * S, G + z0 * S, G + z1 * S, segs=segs, center=PV.xy(cx, cy))


# ------------------------------------------------------------------ ashlar in real blocks: courses standing proud of their joints
K = Kit(PV)
COURSE, JNT, PROUD, FW = 1.5, 0.16, 0.2, 0.3


def courses(z0, z1, dz=0.0):
    out, z, k = [], z0 + dz, 0
    while z < z1 - 0.3:
        zb = min(z + COURSE, z1)
        out.append((k, z + JNT / 2, zb - JNT / 2))
        z, k = zb, k + 1
    return out


def runs(u0, u1, length, odd):
    """A course's blocks along u0..u1 about `length` long, every other course broken half a block over."""
    n = max(1, int(round((u1 - u0) / length)))
    step = (u1 - u0) / n
    cuts = [u0 + step * (k + (0.5 if odd else 0.0)) for k in range(n + 1)]
    cuts = sorted(set([u0, u1] + [c for c in cuts if u0 + 0.2 < c < u1 - 0.2]))
    return list(zip(cuts, cuts[1:]))


def pieces(ua, ub, za, zb, holes):
    """A block's parts left round the openings' surrounds (holes: (u0, u1, z0, z1))."""
    out = [(ua, ub, za, zb)]
    for h0, h1, g0, g1 in holes:
        nxt = []
        for a, b, c, d in out:
            if h1 <= a or h0 >= b or g1 <= c or g0 >= d:
                nxt.append((a, b, c, d))
                continue
            if h0 > a:
                nxt.append((a, h0, c, d))
            if h1 < b:
                nxt.append((h1, b, c, d))
            m0, m1 = max(a, h0), min(b, h1)
            if g0 > c:
                nxt.append((m0, m1, c, g0))
            if g1 < d:
                nxt.append((m0, m1, g1, d))
        out = nxt
    return [p for p in out if p[1] - p[0] > 0.15 and p[3] - p[2] > 0.15]


def poly_blocks(cx, cy, n, apo, rot, z0, z1, length, holes, role='block'):
    """Blocks over a regular polygon's faces (apothem `apo` to the core), mitred at its corners."""
    t = math.tan(math.pi / n)
    hw = apo * t
    for f in range(n):
        a = rot + 2 * math.pi * f / n
        nx, ny = math.cos(a), math.sin(a)
        tx, ty = -ny, nx
        for k, za, zb in courses(z0, z1):
            for ua, ub in runs(-hw, hw, length, (k + f) % 2):
                ua = ua if abs(ua + hw) < 1e-6 else ua + JNT / 2
                ub = ub if abs(ub - hw) < 1e-6 else ub - JNT / 2
                for pa, pb, pz0, pz1 in pieces(ua, ub, za, zb, holes.get(f, ())):
                    pts = []
                    for u, d in ((pa, -0.05), (pa, PROUD), (pb, PROUD), (pb, -0.05)):
                        if abs(u + hw) < 1e-6:
                            u = -(apo + d) * t + 0.004
                        elif abs(u - hw) < 1e-6:
                            u = (apo + d) * t - 0.004
                        pts.append((cx + (apo + d) * nx + u * tx, cy + (apo + d) * ny + u * ty))
                    K.solid(role, pts, pz0, pz1)


def ring_blocks(cx, cy, r0, r1, z0, z1, length, holes=(), start=0.0, dz=0.0, role='block'):
    """Blocks round a drum from r0 (in its core) out to r1, u measured round r1 from the angle `start`."""
    C = 2 * math.pi * r1
    for k, za, zb in courses(z0, z1, dz):
        for ua, ub in runs(0.0, C, length, k % 2):
            for pa, pb, pz0, pz1 in pieces(ua + JNT / 2, ub - JNT / 2, za, zb, holes):
                a0, a1 = start + pa / r1, start + pb / r1
                m = max(2, int((a1 - a0) * r1 / 0.45) + 1)
                outer = [(cx + r1 * math.cos(a0 + (a1 - a0) * i / m), cy + r1 * math.sin(a0 + (a1 - a0) * i / m)) for i in range(m + 1)]
                inner = [(cx + r0 * math.cos(a0 + (a1 - a0) * i / m), cy + r0 * math.sin(a0 + (a1 - a0) * i / m)) for i in range(m, -1, -1)]
                K.solid(role, outer + inner, pz0, pz1)


def deep_opening(px, py, nx, ny, u, z, w, h, shape, holes, out=PROUD + 0.24):
    """An arrow slit or window on a core face through (px, py): its stone surround standing well out, the
    sill below, the dark opening at the core, so it reads deep; the blocks are cut round it."""
    x, y = px - ny * u, py + nx * u
    K.relief('trim', x, y, nx, ny, -0.1, out, [(uu, z + v) for uu, v in K.arch_band(w + 2 * FW, h + FW, w, h, shape)])
    hw = w / 2 + FW + 0.08
    K.relief('trim', x, y, nx, ny, -0.1, out + 0.06, [(-hw, z - FW), (hw, z - FW), (hw, z + 0.02), (-hw, z + 0.02)])
    K.opening('shade', x, y, z, w, h, nx, ny, shape, 0.1)
    holes.append((u - hw - 0.02, u + hw + 0.02, z - FW - 0.02, z + h + FW + 0.02))


# ------------------------------------------------------------------ the jacket: its drum, cordon, terrace, wall walk, parapet and gate
JR = 17.2
lathe_m('pvJacketCore', CORE, [(17.0, G0 - 3.0), (17.0, G0 + 6.0), (0.0, G0 + 6.0)], TX, TY, segs=96, rot=0.0)
GATE_U = math.pi * JR                                              # round from the back to the front
gate_holes = [(GATE_U - 3.15, GATE_U + 3.15, G0 - 1.5, G0 + 5.5)]
ring_blocks(TX, TY, 16.92, JR, G0 - 0.9, G0 + 5.62, 3.0, gate_holes, start=math.pi / 2)
ring_m('pvCordon', TRIM, 16.9, 17.48, G0 + 5.58, G0 + 6.04, TX, TY)
lathe_m('pvTerrace', PAVE, [(16.3, G0 + 5.9), (16.3, G0 + 6.1), (0.0, G0 + 6.1)], TX, TY, segs=96, rot=0.0)
ring_m('pvWalk', PAVE, 14.6, 16.3, G0 + 5.95, G0 + 6.5, TX, TY)
ring_m('pvParapetCore', CORE, 16.36, 17.14, G0 + 5.97, G0 + 7.26, TX, TY)
ring_blocks(TX, TY, 16.2, 17.3, G0 + 5.9, G0 + 7.36, 3.0, start=0.3)
ring_m('pvParapetCope', TRIM, 16.08, 17.42, G0 + 7.24, G0 + 7.46, TX, TY)
N_MER = 30
for i in range(N_MER):                                             # the merlons with their copings, the embrasures between
    a, half = 2 * math.pi * (i + 0.5) / N_MER, 1.05 / 16.75
    for r0, r1, z0, z1, role in ((16.2, 17.3, G0 + 7.4, G0 + 8.85, 'block'), (16.1, 17.4, G0 + 8.8, G0 + 9.05, 'trim')):
        h_ = half if role == 'block' else half + 0.1 / 16.75
        m = 6
        outer = [(TX + r1 * math.cos(a - h_ + 2 * h_ * k / m), TY + r1 * math.sin(a - h_ + 2 * h_ * k / m)) for k in range(m + 1)]
        inner = [(TX + r0 * math.cos(a - h_ + 2 * h_ * k / m), TY + r0 * math.sin(a - h_ + 2 * h_ * k / m)) for k in range(m, -1, -1)]
        K.solid(role, outer + inner, z0, z1)
K.box('block', TX - 3.2, TY - 17.0, TX + 3.2, TY - 16.4, G0 - 1.0, G0 + 5.62)       # the gate's face, flat across the drum
K.portal(TX, TY - 17.1, G0 - 0.1, 2.6, 3.8, 0.0, -1.0, orders=3, shape='round', frame='trim', inner='block', door='door', step=0.5)
for k in range(9):                                                 # the stair up the motte to the gate, its cheeks stepped beside it
    y = TY - 27.5 + 1.2 * k
    z = 0.15 + MOTTE_H * k / 8.5
    K.box('trim', TX - 2.2, y, TX + 2.2, y + 1.2, -0.5, z)
    K.box('trim', TX - 2.25, y - 0.08, TX + 2.25, y + 0.25, z - 0.12, z + 0.05)
    for s in (-1.0, 1.0):
        K.box('block', TX + s * 2.2, y + 0.02, TX + s * 2.85, y + 1.22, -0.5, z + 0.75)

# ------------------------------------------------------------------ the keep: the square foot, the octagon, the turrets
SQ_APO = 7.36
K.box('core', TX - SQ_APO, TY - SQ_APO, TX + SQ_APO, TY + SQ_APO, G0 + 4.0, G0 + 13.0)
sq_holes = {f: [] for f in range(4)}
for f in range(4):                                                 # two slits on each face of the square foot
    a = math.pi / 2 * f
    nx, ny = math.cos(a), math.sin(a)
    for u in (-3.0, 3.0):
        deep_opening(TX + SQ_APO * nx, TY + SQ_APO * ny, nx, ny, u, G0 + 8.0, 0.42, 2.2, 'rect', sq_holes[f])
poly_blocks(TX, TY, 4, SQ_APO, 0.0, G0 + 5.9, G0 + 12.85, 2.6, sq_holes)
K.band('trim', [(TX - SQ_APO, TY - SQ_APO), (TX + SQ_APO, TY - SQ_APO), (TX + SQ_APO, TY + SQ_APO), (TX - SQ_APO, TY + SQ_APO)], G0 + 12.8, G0 + 13.15, 0.45)

OCT_APO = 6.9
lathe_m('pvOctCore', CORE, [(OCT_APO / math.cos(math.pi / 8), G0 + 12.6), (OCT_APO / math.cos(math.pi / 8), G0 + 25.0), (0.0, G0 + 25.0)], TX, TY)
oct_holes = {f: [] for f in range(8)}
for f in (0, 2, 4, 6):                                             # on the four straight faces: a round-headed window between two slits
    a = math.pi / 4 * f
    nx, ny = math.cos(a), math.sin(a)
    px, py = TX + OCT_APO * nx, TY + OCT_APO * ny
    deep_opening(px, py, nx, ny, 0.0, G0 + 17.4, 1.3, 2.8, 'round', oct_holes[f])
    deep_opening(px, py, nx, ny, 0.0, G0 + 14.0, 0.42, 1.9, 'rect', oct_holes[f])
    deep_opening(px, py, nx, ny, 0.0, G0 + 21.7, 0.42, 1.6, 'rect', oct_holes[f])
poly_blocks(TX, TY, 8, OCT_APO, 0.0, G0 + 13.1, G0 + 24.6, 2.4, oct_holes)
FACE = OCT_APO + PROUD
for f in range(8):                                                 # the corbel table: stepped corbels under the crown
    a = math.pi / 4 * f
    nx, ny = math.cos(a), math.sin(a)
    for u in (-1.9, 0.0, 1.9):
        K.side_prism('trim', TX + FACE * nx - ny * u, TY + FACE * ny + nx * u, nx, ny, 0.7,
                     [(-0.3, G0 + 24.0), (0.3, G0 + 24.0), (0.3, G0 + 24.45), (0.6, G0 + 24.45), (0.6, G0 + 24.9), (0.9, G0 + 24.9), (0.9, G0 + 25.45), (-0.3, G0 + 25.45)])
RC = (FACE + 0.92) / math.cos(math.pi / 8)
lathe_m('pvCrown', TRIM, [(RC, G0 + 25.4), (RC, G0 + 26.0), (RC + 0.22, G0 + 26.0), (RC + 0.22, G0 + 26.45), (0.0, G0 + 26.45)], TX, TY)

for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):                                         # the turrets, corbelled out at the corners
        cx, cy = TX + 6.3 * sx, TY + 6.3 * sy
        tag = f'{int(sx)}{int(sy)}'
        a = math.atan2(sy, sx)
        lathe_m(f'pvTurretCorbel{tag}', TRIM, [(1.3, G0 + 10.4), (1.75, G0 + 10.4), (1.75, G0 + 11.2), (2.05, G0 + 11.2), (2.05, G0 + 12.0),
                                               (2.4, G0 + 12.0), (2.4, G0 + 13.05), (0.0, G0 + 13.05)], cx, cy, segs=24, rot=0.0)
        lathe_m(f'pvTurretCore{tag}', CORE, [(2.25, G0 + 13.0), (2.25, G0 + 25.3), (0.0, G0 + 25.3)], cx, cy, segs=24, rot=0.0)
        t_holes = []
        for z in (G0 + 15.6, G0 + 20.6):
            deep_opening(cx + 2.25 * math.cos(a), cy + 2.25 * math.sin(a), math.cos(a), math.sin(a), 0.0, z, 0.36, 1.6, 'rect', [])
            t_holes.append((math.pi * 2.45 - 0.75, math.pi * 2.45 + 0.75, z - FW - 0.02, z + 1.6 + FW + 0.02))
        ring_blocks(cx, cy, 2.2, 2.45, G0 + 13.05, G0 + 25.2, 1.6, t_holes, start=a + math.pi, dz=0.03)
        lathe_m(f'pvTurretCrown{tag}', TRIM, [(2.25, G0 + 25.15), (2.58, G0 + 25.15), (2.58, G0 + 25.55), (2.82, G0 + 25.55), (2.82, G0 + 26.6),
                                              (0.0, G0 + 26.6)], cx, cy, segs=24, rot=0.0)
        spire(f'pvTurretRoof{tag}', cx, cy, G0 + 26.5, G0 + 34.0, 3.25, 0.35, 0.75, rot=0.0, lip=0.22, segs=12)
        lathe_m(f'pvTurretTip{tag}', SLATE, [(0.14, G0 + 33.5), (0.14, G0 + 34.9), (0.0, G0 + 35.2)], cx, cy, segs=8)
        K.blob('lead', cx, cy, G0 + 34.6, 0.24)

# ------------------------------------------------------------------ the great roof and its lantern
ZT = G0 + 37.8
spire('pvRoof', TX, TY, G0 + 26.35, G0 + 39.6, RC + 1.15, 0.3, 1.0, lip=0.32, zt=ZT, hips=0.2)
lathe_m('pvLanternBase', SLATE, [(1.38, ZT - 0.3), (1.38, ZT + 0.25), (0.0, ZT + 0.25)], TX, TY)
lathe_m('pvLanternCore', SHADE, [(0.72, ZT + 0.2), (0.72, ZT + 1.95), (0.0, ZT + 1.95)], TX, TY)
for k in range(8):                                                 # the lantern's posts round its dark heart
    a = math.radians(22.5 + 45 * k)
    K.turned_box('lead', TX + 1.08 * math.cos(a), TY + 1.08 * math.sin(a), 0.26, 0.26, ZT + 0.2, ZT + 1.95, a)
lathe_m('pvLanternCornice', SLATE, [(1.3, ZT + 1.9), (1.48, ZT + 2.0), (1.48, ZT + 2.2), (0.0, ZT + 2.2)], TX, TY)
spire('pvLanternCap', TX, TY, ZT + 2.15, ZT + 4.4, 1.55, 0.3, 0.45, lip=0.1, mat=SLATE)
lathe_m('pvLanternRod', SLATE, [(0.1, ZT + 4.1), (0.1, ZT + 5.9), (0.0, ZT + 6.1)], TX, TY)
K.blob('lead', TX, TY, ZT + 4.95, 0.34)
K.build(MATS, 'pvKeep')


# ------------------------------------------------------------------ the upper town's houses round the lane
def framed(K, x, y, z, w, h, nx, ny, frame, out=0.14, fw=0.16, cross=True, shape='rect'):
    """A window set in its frame standing out of the wall, the sill below, mullion and transom across."""
    K.opening('glass', x, y, z, w, h, nx, ny, shape, 0.04)
    K.relief(frame, x, y, nx, ny, -0.05, out, [(u, z + v) for u, v in K.arch_band(w + 2 * fw, h + fw, w, h, shape)])
    hw = w / 2 + fw + 0.08
    K.relief(frame, x, y, nx, ny, -0.05, out + 0.06, [(-hw, z - 0.18), (hw, z - 0.18), (hw, z + 0.01), (-hw, z + 0.01)])
    if cross and shape == 'rect':
        K.relief(frame, x, y, nx, ny, -0.05, out * 0.55, [(-0.05, z), (0.05, z), (0.05, z + h), (-0.05, z + h)])
        K.relief(frame, x, y, nx, ny, -0.05, out * 0.55 + 0.02, [(-w / 2, z + h * 0.62 - 0.05), (w / 2, z + h * 0.62 - 0.05), (w / 2, z + h * 0.62 + 0.05), (-w / 2, z + h * 0.62 + 0.05)])


def doorway(K, x, y, nx, ny, w, h, frame, shape='rect'):
    """A door set back in its surround, a step before it."""
    K.opening('door', x, y, 0.0, w, h, nx, ny, shape, 0.06)
    K.relief(frame, x, y, nx, ny, -0.05, 0.26, [(u, v) for u, v in K.arch_band(w + 0.5, h + 0.25, w, h, shape)])
    K.relief('trim', x, y, nx, ny, -0.05, 0.55, [(-w / 2 - 0.35, -0.3), (w / 2 + 0.35, -0.3), (w / 2 + 0.35, 0.02), (-w / 2 - 0.35, 0.02)])


def strip(K, x, y, nx, ny, ua, za, ub, zb, width, out):
    """A timber laid on a wall from (ua, za) to (ub, zb): a brace."""
    L = math.hypot(ub - ua, zb - za)
    pu, pz = -(zb - za) / L * width / 2, (ub - ua) / L * width / 2
    K.relief('timber', x, y, nx, ny, -0.05, out, [(ua - pu, za - pz), (ub - pu, zb - pz), (ub + pu, zb + pz), (ua + pu, za + pz)])


def framing(K, x, y, nx, ny, L, z0, z1, dz, windows=True):
    """A storey's timbers on the wall through (x, y), L long: sill and head beams, posts, a rail, braces in
    the end bays, framed windows between the posts."""
    P = 0.2
    K.relief('timber', x, y, nx, ny, -0.05, P, [(-L / 2 - 0.22, z0 + dz), (L / 2 + 0.22, z0 + dz), (L / 2 + 0.22, z0 + 0.3 + dz), (-L / 2 - 0.22, z0 + 0.3 + dz)])
    K.relief('timber', x, y, nx, ny, -0.05, P, [(-L / 2 - 0.22, z1 - 0.3 - dz), (L / 2 + 0.22, z1 - 0.3 - dz), (L / 2 + 0.22, z1 - dz), (-L / 2 - 0.22, z1 - dz)])
    n = max(2, int(round(L / 1.5)))
    us = [-L / 2 + 0.13 + (L - 0.26) * i / n for i in range(n + 1)]
    for u in us:
        K.relief('timber', x, y, nx, ny, -0.05, P - 0.03, [(u - 0.13, z0 + 0.3), (u + 0.13, z0 + 0.3), (u + 0.13, z1 - 0.3), (u - 0.13, z1 - 0.3)])
    zr = z0 + 0.3 + (z1 - z0 - 0.6) * 0.38
    for i, (a, b) in enumerate(zip(us, us[1:])):
        K.relief('timber', x, y, nx, ny, -0.05, P - 0.06, [(a + 0.13, zr - 0.1), (b - 0.13, zr - 0.1), (b - 0.13, zr + 0.1), (a + 0.13, zr + 0.1)])
        if i == 0:
            strip(K, x, y, nx, ny, a + 0.13, z0 + 0.3, b - 0.13, zr - 0.1, 0.22, P - 0.08)
        elif i == n - 1:
            strip(K, x, y, nx, ny, b - 0.13, z0 + 0.3, a + 0.13, zr - 0.1, 0.22, P - 0.08)
        elif windows and (i % 2 == 1 or n <= 3):
            ww = min(1.05, b - a - 0.75)
            if ww > 0.45:
                framed(K, x - ny * (a + b) / 2, y + nx * (a + b) / 2, zr + 0.25, ww, max(0.7, z1 - zr - 0.85), nx, ny, 'timber', out=0.12, fw=0.12)


def gable_timbers(K, x, y, nx, ny, half, z, rise):
    """The timbers of a gable over a storey: the collar, the king post above it, struts, a little window."""
    zc = z + rise * 0.42
    hc = half * (1.0 - 0.42) - 0.1
    K.relief('timber', x, y, nx, ny, -0.05, 0.2, [(-hc, zc - 0.14), (hc, zc - 0.14), (hc, zc + 0.14), (-hc, zc + 0.14)])
    K.relief('timber', x, y, nx, ny, -0.05, 0.17, [(-0.13, zc + 0.14), (0.13, zc + 0.14), (0.13, z + rise - 0.35), (-0.13, z + rise - 0.35)])
    for s in (-1.0, 1.0):
        strip(K, x, y, nx, ny, s * 0.13, zc + 0.3, s * hc * 0.75, z + rise * 0.42 + (rise - rise * 0.42) * 0.12, 0.2, 0.15)
        K.relief('timber', x, y, nx, ny, -0.05, 0.17, [(s * half * 0.55 - 0.12, z + 0.05), (s * half * 0.55 + 0.12, z + 0.05), (s * half * 0.55 + 0.12, zc - 0.14), (s * half * 0.55 - 0.12, zc - 0.14)])
    if zc - z > 1.3:
        framed(K, x, y, z + 0.35, 0.75, min(1.0, zc - z - 0.7), nx, ny, 'timber', out=0.12, fw=0.12)


def house(w, d, h, pitch, kind, gable, seed):
    """A house about its own origin, its front to -y. Half-timbered: a stone ground floor, the upper storeys
    jettied out front and back on their joists, timbers standing proud of the plaster. Stone: quoins, string
    courses, windows in stone frames. A steep tiled roof in courses with its overhang and ridge, its ridge
    along the front with dormers in it, or (gable) running back from the lane so a gable faces it; a
    chimney; doors set in."""
    K = Kit(Plan(S))
    timber = kind == 'timber'
    roof = 'tile' if seed % 3 else 'tile2'
    Z1 = 3.2
    J = 0.5 if timber else 0.0
    dd = d + 2 * J
    s = math.tan(math.radians(pitch))
    T, EO, VO = 0.3, 0.6, 0.45
    hw = w / 2 + (0.02 if timber else 0.0)
    outline = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    if timber:
        K.box('stone', -w / 2, -d / 2, w / 2, d / 2, -2.5, Z1)
        K.band('trim', outline, -0.2, 0.5, 0.1)
        K.box('render', -hw, -dd / 2, hw, dd / 2, Z1 - 0.05, h)
        for sy in (-1.0, 1.0):                                       # the jetty's beam and the joist ends under it
            K.box('timber', -hw - 0.05, sy * (dd / 2 + 0.12), hw + 0.05, sy * (dd / 2 - 0.2), Z1 - 0.32, Z1 + 0.02)
            for i in range(int(w / 0.6)):
                xj = -w / 2 + 0.3 + 0.6 * i
                K.box('timber', xj - 0.09, sy * (d / 2 - 0.05), xj + 0.09, sy * (dd / 2 - 0.1), Z1 - 0.27, Z1 - 0.04)
        ups = [(Z1, h)] if h - Z1 < 4.6 else [(Z1, (Z1 + h) / 2), ((Z1 + h) / 2, h)]
        for k, (za, zb) in enumerate(ups):
            for sy in (-1.0, 1.0):
                framing(K, 0.0, sy * dd / 2, 0.0, sy, w, za, zb, 0.0)
            for sx in (-1.0, 1.0):
                framing(K, sx * hw, 0.0, sx, 0.0, dd, za, zb, 0.012, windows=(k == len(ups) - 1))
    else:
        K.box('stone', -w / 2, -d / 2, w / 2, d / 2, -2.5, h)
        K.band('trim', outline, -0.2, 0.5, 0.12)
        floors = max(1, int(h / 2.9))
        for f in range(1, floors):
            K.band('trim', outline, 3.0 * f - 0.15, 3.0 * f + 0.12, 0.12)
        K.band('trim', outline, h - 0.35, h, 0.24)
        for sx in (-1.0, 1.0):                                       # quoins, long and short by turns
            for sy in (-1.0, 1.0):
                for k in range(int((h - 0.4) / 0.6)):
                    z0 = 0.55 + 0.6 * k
                    lx, ly = (0.9, 0.5) if k % 2 else (0.5, 0.9)
                    K.box('trim', sx * (w / 2 - lx), sy * (d / 2 - ly), sx * (w / 2 + 0.1), sy * (d / 2 + 0.1), z0, min(z0 + 0.54, h - 0.36))
    # the windows and doors of the ground floor (all of a stone house), front and back
    for sy in (-1.0, 1.0):
        yf = sy * d / 2
        n = max(2, int(w / 2.4))
        floors = 1 if timber else max(1, int(h / 2.9))
        for f in range(floors):
            for c in range(n):
                xw = -w / 2 + w * (c + 0.5) / n
                if f == 0 and c == n // 2:
                    doorway(K, xw, yf, 0.0, sy, 1.2, 2.3, 'trim', 'round' if seed % 2 else 'rect')
                elif 0.95 + 3.0 * f + 1.4 < h - 0.55:
                    framed(K, xw, yf, 0.95 + 3.0 * f, 0.95, 1.4, 0.0, sy, 'trim')
    # the roof
    if gable:
        half = hw
        rise = half * s
        top = coursed_profile(-half - EO, half + EO, h - s * EO + T, 0.0, h + rise + T, max(4, int(rise / 0.55)), 0.18)
        K.prism_y(roof, -dd / 2 - VO, dd / 2 + VO, top + [(half + EO, h - s * EO), (0.0, h + rise), (-half - EO, h - s * EO)])
        K.prism_y('render' if timber else 'stone', -dd / 2 + 0.01, dd / 2 - 0.01, [(-half + 0.01, h - 0.05), (half - 0.01, h - 0.05), (0.0, h + rise - 0.05)])
        K.box('ridge', -0.2, -dd / 2 - VO - 0.02, 0.2, dd / 2 + VO + 0.02, h + rise + T - 0.15, h + rise + T + 0.14)
        for sy in (-1.0, 1.0):
            if timber:
                gable_timbers(K, 0.0, sy * dd / 2, 0.0, sy, half, h, rise)
            else:
                framed(K, 0.0, sy * d / 2, h + 0.4, 0.8, min(1.2, rise * 0.4), 0.0, sy, 'trim')
        K.chimney(-w * 0.22, d * 0.2, h - 0.5, rise * 0.75 + T + 1.6, w=0.85, role='stone', cap='trim')
    else:
        half = dd / 2
        rise = half * s
        top = coursed_profile(-half - EO, half + EO, h - s * EO + T, 0.0, h + rise + T, max(4, int(rise / 0.55)), 0.18)
        K.prism_x(roof, -hw - VO, hw + VO, top + [(half + EO, h - s * EO), (0.0, h + rise), (-half - EO, h - s * EO)])
        K.prism_x('render' if timber else 'stone', -hw + 0.01, hw - 0.01, [(-half + 0.01, h - 0.05), (half - 0.01, h - 0.05), (0.0, h + rise - 0.05)])
        K.box('ridge', -hw - VO - 0.02, -0.2, hw + VO + 0.02, 0.2, h + rise + T - 0.15, h + rise + T + 0.14)
        for sx in (-1.0, 1.0):
            if timber:
                gable_timbers(K, sx * hw, 0.0, sx, 0.0, half, h, rise)
        K.chimney(w * 0.22, 0.45, h - 0.5, rise + T + 1.3, w=0.85, role='stone', cap='trim')
        if w > 7.6:                                                  # dormers in the front slope
            for xd in ((0.0,) if w < 9.0 else (-w / 4, w / 4)):
                yf = -half + 0.7
                zb = h + s * 0.7 + T
                wall = 'render' if timber else 'stone'
                K.box(wall, xd - 0.72, yf, xd + 0.72, yf + 2.2, zb - 0.8, zb + 1.3)
                K.prism_y(roof, yf - 0.32, yf + 2.2, [(xd - 0.98, zb + 1.2), (xd + 0.98, zb + 1.2), (xd, zb + 2.15)])
                framed(K, xd, yf, zb + 0.08, 0.72, 0.9, 0.0, -1.0, 'timber' if timber else 'trim', out=0.12, fw=0.12, cross=False)
    K.build(MATS, f'pvHouse{seed}')


rng = random.Random(28827968)
HOUSES = []
RF = LANE1 + 1.0                                                     # the houses' fronts along the lane
GAP_HALF = 4.2 / RF
a = math.radians(-50.0)
k = 0
while a < math.radians(235.0):
    gable = rng.random() < 0.35
    w = rng.uniform(6.0, 7.6) if gable else rng.uniform(7.0, 10.5)
    d = rng.uniform(9.0, 11.0) if gable else rng.uniform(7.5, 9.0)
    span = (w + 0.6) / RF
    hit = [g for g in GAPS if a < g + GAP_HALF and a + span > g - GAP_HALF]
    if hit:
        a = hit[0] + GAP_HALF
        continue
    back = rng.uniform(2.0, 4.0) if rng.random() < 0.25 else rng.uniform(0.0, 0.8)
    turn = rng.uniform(-0.28, 0.28) if rng.random() < 0.2 else rng.uniform(-0.08, 0.08)
    rr = RF + d / 2 + back
    mid = a + (w / 2 + 0.3) / RF
    x, y = TX + rr * math.cos(mid), TY + rr * math.sin(mid)
    if math.hypot(x, y) * S + math.hypot(w / 2 + 1.1, d / 2 + 1.6) * S > REACH - 0.05:
        a += span
        continue
    before = set(bpy.data.objects)
    h = rng.uniform(6.0, 10.5)
    house(w, d, h, rng.uniform(48.0, 60.0), 'timber' if rng.random() < 0.6 else 'stone', gable, k)
    zg = land.ground(x * S, y * S, 0.6 * max(w, d) * S)
    mw = Matrix.Translation((x * S, y * S, zg)) @ Matrix.Rotation(mid - math.pi / 2 + turn, 4, 'Z')
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = mw @ ob.matrix_world
    land.occupy(x * S, y * S, 0.5 * max(w, d) * S)
    HOUSES.append((x, y, max(w, d) / 2 + 1.0))
    a += span
    k += 1
print('HOUSES', len(HOUSES))


# ------------------------------------------------------------------ trees in groups behind the houses, never a ring
def avoid(x, y, r):
    return any(math.hypot(x / S - hx, y / S - hy) < hr + r / S + 0.6 for hx, hy, hr in HOUSES)


for (ang, rr, rad), seed in (((205.0, 45.0, 7.0), 9), ((112.0, 45.5, 7.5), 10), ((35.0, 44.5, 6.5), 11), ((-38.0, 43.5, 4.5), 12)):
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    wood(land, area=(*PV.xy(TX + rr * ca, TY + rr * sa), rad * S), kind='broadleaf', size=2.4 * S, cap=18, seed=seed,
         colours=('#4d7a36', '#5a873d', '#44702f'), gaps=0.0, edge=0.2, avoid=avoid)
grass_drifts(land, None, size=0.026, density=1.0, cap=300, seed=3, colours=('#6a8c3c', '#86a04c', '#5f8236'), avoid=avoid)

KP = Kit(PV)
spots = [(TX - 6.0, TY - 36.0, 0.0), (TX + 4.0, TY - 40.0, 0.0), (TX + 5.0, TY - 38.5, 0.0), (TX - 12.0, TY - 33.0, 0.0),
         (TX + 3.0, TY - 15.0, G0 + 6.5), (TX - 9.0, TY - 12.0, G0 + 6.5)]
spots = [(x, y, z if z else land.z(x * S, y * S) / S) for x, y, z in spots]
KP.people(spots, PV.people_scale(1.5), seed=28827968)
KP.build({'dark': SHADE}, 'pvPeople')

render('provins')
