# Etchmiadzin Cathedral, the mother church of the Armenian Church, in the high-quality look (hq.py), laid
# out in metres (the court smaller than it is, the buildings round it fewer and nearer): the cathedral's
# pale stone body in its cross of four gabled arms, the low corner rooms between them, the little open
# rotundas on the north, south and east arms under their pleated cones, the twelve-sided drum in the
# middle with its blind arcade and its umbrella cone; the bell tower of carved pink tuff before the west
# door, its open arched porch, its tier of paired windows and carved crosses and its open rotunda with
# the bell; the paved court, the lawns with rows of carved cross-stones (khachkars), rose beds and a
# fountain, the pink arcaded residence behind and the wing at the side, the gate and the low wall at the
# front; trees at the edges, people.
# Run: blender -b --factory-startup -P echmiatsin.py -- echmiatsin-1024.png 1024 echmiatsin.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import TURF

setup(top='grass')
rng = random.Random(301)
S = 0.032
TURN = math.radians(-4.0)

M['stone'] = cavity(ashlar('etchStone', '#d7ccbd', '#b0a493', '#c8bba9', 1.1, 0.55, S, rough=0.85), 0.02, 0.5)
M['trim'] = cavity(material('etchTrim', '#cdc1af', 0.8, vary='#bdb09d', vary_scale=30, bump=0.25, bump_scale=400), 0.02, 0.55)
M['tuff'] = cavity(ashlar('pinkTuff', '#d29e8b', '#a97b6b', '#dcac99', 1.0, 0.5, S, rough=0.85), 0.02, 0.5)
M['carve'] = cavity(material('tuffCarve', '#c28b77', 0.8, vary='#d09b86', vary_scale=40, bump=0.4, bump_scale=500), 0.02, 0.5)
M['house'] = cavity(ashlar('residence', '#d8a48b', '#ae806c', '#e0b19b', 1.2, 0.6, S, rough=0.85), 0.02, 0.55)
M['houseTrim'] = material('residenceTrim', '#e9cdbd', 0.75, vary='#dfc0ae', vary_scale=30, bump=0.1, bump_scale=300)
M['roof'] = banded(material('etchRoof', '#8e8983', 0.75, vary='#827c76', vary_scale=30, bump=0.15, bump_scale=300), 'X', 1 / (0.5 * S), 0.25)
M['roofY'] = banded(material('etchRoofY', '#8e8983', 0.75, vary='#827c76', vary_scale=30, bump=0.15, bump_scale=300), 'Y', 1 / (0.5 * S), 0.25)
M['cone'] = material('etchCone', '#8b8680', 0.7, vary='#7f7973', vary_scale=20, bump=0.12, bump_scale=300)
M['tin'] = material('residenceRoof', '#6b7a74', 0.5, vary='#606e68', vary_scale=30, bump=0.05, bump_scale=300, metallic=0.3)
M['steps'] = material('etchSteps', '#b2a99c', 0.8, vary='#a59c8f', vary_scale=30, bump=0.1, bump_scale=300)
M['paving'] = masonry('etchPaving', '#a59d92', '#857d72', scale=1 / (1.2 * S), rough=0.8, vary='#9a9286')
M['bed'] = material('roseBed', '#5a4332', 0.95, vary='#4d392a', vary_scale=60, bump=0.3, bump_scale=300)
M['khach'] = cavity(material('khachkar', '#8d5d4d', 0.85, vary='#7d5143', vary_scale=40, bump=0.3, bump_scale=300), 0.02, 0.5)
M['khachRelief'] = cavity(material('khachkarRelief', '#c6957f', 0.8, vary='#b88772', vary_scale=40, bump=0.45, bump_scale=600), 0.015, 0.45)
M['gold'] = material('etchGold', '#d1a23a', 0.3, metallic=0.9)
M['bronze'] = material('etchBell', '#7d5f35', 0.35, metallic=0.8)
M['rose'] = material('roses', '#c42f4a', 0.6, vary='#de5c78', vary_scale=40, sss=0.1)
M['hedge'] = material('etchHedge', '#386b31', 0.8, vary='#457a3a', vary_scale=30, bump=0.4, bump_scale=150)
M['iron'] = material('etchIron', '#2c2c2e', 0.5, metallic=0.6)


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def xy(x, y):
    p = P(x, y, 0)
    return (p.x, p.y)


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cube(bm, x, y, z, sx, sy, sz):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


class Face:
    """A wall's face: (cx, cy) on its surface and its outward normal (nx, ny); u runs along it, d out of it."""

    def __init__(self, cx, cy, nx, ny):
        self.cx, self.cy, self.nx, self.ny = cx, cy, nx, ny
        self.tx, self.ty = -ny, nx

    def at(self, u, d=0.0):
        return (self.cx + self.tx * u + self.nx * d, self.cy + self.ty * u + self.ny * d)

    def v(self, bm, u, z, d):
        return bm.verts.new(P(*self.at(u, d), z))


def fprism(bm, F, outline, d0, d1):
    """An outline in the face's (u, z), standing out of it from d0 to d1."""
    add_prism(bm, [F.v(bm, u, z, d1) for u, z in outline], [F.v(bm, u, z, d0) for u, z in outline])


def fbox(bm, F, u0, u1, z0, z1, d0, d1):
    fprism(bm, F, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)], d0, d1)


BEFORE = set(bpy.data.objects)
WIN, WINP, WINH, DOOR = [], [], [], []
TRIM, PINK, HTRIM = bmesh.new(), bmesh.new(), bmesh.new()   # pale carved stone, carved pink tuff, the residence's dressings
STEPS, CONES, GOLD = bmesh.new(), bmesh.new(), bmesh.new()


def fwin(F, u, z, w, h, shape='round', kind=WIN, d=0.05):
    x, y = F.at(u, d)
    kind.append((*xy(x, y), G + z * S, w * S, h * S, (F.nx, F.ny), shape))


def arch_band(bm, F, u, spring, r, t, d, steps=14, turn=math.pi):
    """The moulded band round a round arch (or a whole ring, turn 2 pi), springing at `spring`, inner radius r."""
    for k in range(steps):
        a0, a1 = turn * k / steps, turn * (k + 1) / steps
        fprism(bm, F, [(u + r * math.cos(a0), spring + r * math.sin(a0)), (u + (r + t) * math.cos(a0), spring + (r + t) * math.sin(a0)),
                       (u + (r + t) * math.cos(a1), spring + (r + t) * math.sin(a1)), (u + r * math.cos(a1), spring + r * math.sin(a1))], 0.0, d)


def frame_arch(bm, F, u, z, w, h, t=0.3, d=0.2):
    """A carved frame round a round-headed opening: its jambs, the arch over it and a sill."""
    r = w / 2
    spring = z + h - r
    fbox(bm, F, u - r - t, u - r, z, spring, 0.0, d)
    fbox(bm, F, u + r, u + r + t, z, spring, 0.0, d)
    arch_band(bm, F, u, spring, r, t, d)
    fbox(bm, F, u - r - t - 0.1, u + r + t + 0.1, z - 0.22, z, 0.0, d + 0.08)


def frame_rect(bm, F, u, z, w, h, t=0.3, d=0.2):
    fbox(bm, F, u - w / 2 - t, u + w / 2 + t, z + h, z + h + t, 0.0, d)
    fbox(bm, F, u - w / 2 - t, u - w / 2, z, z + h, 0.0, d)
    fbox(bm, F, u + w / 2, u + w / 2 + t, z, z + h, 0.0, d)


def disc(bm, F, u, z, r, d0, d1, steps=20):
    fprism(bm, F, [(u + r * math.cos(2 * math.pi * k / steps), z + r * math.sin(2 * math.pi * k / steps)) for k in range(steps)], d0, d1)


def relief_cross(bm, F, u, z, s, d0, d1):
    """An Armenian cross in relief, its three upper arms flaring at their ends, on a stepped foot."""
    fbox(bm, F, u - 0.07 * s, u + 0.07 * s, z, z + 0.92 * s, d0, d1)
    fbox(bm, F, u - 0.3 * s, u + 0.3 * s, z + 0.6 * s, z + 0.72 * s, d0, d1)
    fbox(bm, F, u - 0.13 * s, u + 0.13 * s, z + 0.9 * s, z + s, d0, d1)
    for sg in (-1, 1):
        fbox(bm, F, *sorted((u + sg * 0.27 * s, u + sg * 0.35 * s)), z + 0.55 * s, z + 0.77 * s, d0, d1)
    fbox(bm, F, u - 0.17 * s, u + 0.17 * s, z - 0.07 * s, z, d0, d1)


def medallion(bm, F, u, z, r):
    """A carved roundel: a moulded ring, the disc inside it and a cross on the disc."""
    arch_band(bm, F, u, z, r, 0.18, 0.2, steps=24, turn=2 * math.pi)
    disc(bm, F, u, z, r, 0.0, 0.1)
    relief_cross(bm, F, u, z - r * 0.62, r * 1.2, 0.1, 0.18)


def umbrella(bm, cx, cy, z0, r, n, gable, h, phase=0.0):
    """An Armenian umbrella cone: a little gable over each of the n sides below it, its ridges rising to a point."""
    ring, lip = [], []
    for k in range(2 * n):
        a = phase + math.pi * k / n
        rr = r * math.cos(math.pi / n) if k % 2 == 0 else r
        zz = z0 + gable if k % 2 == 0 else z0
        ring.append(bm.verts.new(P(cx + rr * math.cos(a), cy + rr * math.sin(a), zz)))
        lip.append(bm.verts.new(P(cx + rr * math.cos(a), cy + rr * math.sin(a), zz - 0.3)))
    tip = bm.verts.new(P(cx, cy, z0 + h))
    for k in range(2 * n):
        j = (k + 1) % (2 * n)
        bm.faces.new((ring[k], ring[j], tip))
        bm.faces.new((lip[k], lip[j], ring[j], ring[k]))
    bm.faces.new(list(reversed(lip)))


def gold_cross(x, y, z, s):
    cube(GOLD, x, y, z + s / 2, 0.16, 0.16, s)
    cube(GOLD, x, y, z + 0.68 * s, 0.62 * s, 0.16, 0.16)
    for dx, dz in ((0.0, s), (-0.31 * s, 0.68 * s), (0.31 * s, 0.68 * s)):
        cube(GOLD, x + dx, y, z + dz, 0.26, 0.2, 0.26)


def rotunda(name, cx, cy, z0, r, h, n, mat, cone_h):
    """An open rotunda: a round base, a ring of n columns, the entablature over them and its umbrella cone."""
    lathe(name + 'Base', mat, [((r + 0.45) * S, 0.0), ((r + 0.45) * S, 0.55 * S), ((r + 0.25) * S, 0.55 * S), ((r + 0.25) * S, 0.8 * S), (0.0, 0.8 * S)],
          P(cx, cy, z0), segs=2 * n)
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        column(f'{name}Col{k}', mat, *xy(cx + r * math.cos(a), cy + r * math.sin(a)), G + (z0 + 0.8) * S, (h - 0.8) * S, 0.2 * S, segs=8)
    lathe(name + 'Ring', mat, [((r + 0.3) * S, 0.0), ((r + 0.3) * S, 0.65 * S), ((r + 0.5) * S, 0.8 * S), ((r + 0.5) * S, 1.05 * S), (0.0, 1.05 * S)],
          P(cx, cy, z0 + h), segs=2 * n)
    umbrella(CONES, cx, cy, z0 + h + 1.05, r + 0.6, n, 0.35, cone_h)
    gold_cross(cx, cy, z0 + h + 1.0 + cone_h, 1.6)


# ------------------------------------------------------------------ the ground: the court, lawns, paths, rose beds
GX, GY = 13.0, -38.5                                   # the gate, off the tower's axis so that it hides none of it
BEDS = [(-4.0, 4.0, -37.4, -34.8), (-15.0, -7.0, -37.4, -34.8)]


def on_paving(x, y):
    return ((-21.0 < x < 21.0 and -34.0 < y < 21.0)            # round the cathedral
            or (-30.0 < x < 26.0 and 20.0 < y < 25.0)          # before the residence
            or (abs(x - GX) < 3.5 and y < -33.0)               # the path in, through the gate
            or (20.0 < x < 28.0 and -4.0 < y < 0.0)            # to the wing
            or (24.0 < x < 28.0 and -26.0 < y < 18.0)          # before the wing
            or (x < -20.0 and -4.0 < y < 0.0))                 # out west, past the khachkars


def pick(z, nz, x, y):
    xm, ym = x / S, y / S
    if on_paving(xm, ym):
        return 0
    if any(a < xm < b and c < ym < d for a, b, c, d in BEDS):
        return 2
    return 1


terrain('ground', lambda x, y: 0.0008, [M['paving'], M['grass'], M['bed']], pick, rings=220, segs=720)
bpy.data.objects.remove(bpy.data.objects['turf'], do_unlink=True)
turf = lathe('turf', M['paving'], [(PLINTH_R, 0), (PLINTH_R, TURF - 0.012), (PLINTH_R - 0.003, TURF - 0.005), (PLINTH_R - 0.01, TURF - 0.001), (0.0, TURF)],
             (0, 0, G - TURF), segs=720)
turf.data.materials.append(M['grass'])
for poly in turf.data.polygons:
    pts = [turf.data.vertices[i].co for i in poly.vertices]
    rim = [q for q in pts if math.hypot(q.x, q.y) > PLINTH_R - 0.02] or pts
    mx, my = sum(q.x for q in rim) / len(rim), sum(q.y for q in rim) / len(rim)
    poly.material_index = 0 if on_paving(mx / S, my / S) else 1

# ------------------------------------------------------------------ the cathedral: a cross of gabled arms, corner rooms, the platform
AW = 5.5            # half an arm's width (and the crossing's)
AE = 16.0           # how far each arm reaches from the middle
CB = 13.0           # the corner rooms' outer walls
ZB = 0.9            # the platform's top
ZE, ZR = 12.0, 16.5  # the arms' eaves and ridges
ZK = 8.8            # the corner rooms' eaves
ZX = 17.4           # the crossing's top, where the drum stands
ARMS = [((0, -1), 'W'), ((0, 1), 'E'), ((-1, 0), 'N'), ((1, 0), 'S')]


def along(d, s, u):
    """The point s along the arm turned to d, u across it."""
    return (d[0] * s - d[1] * u, d[1] * s + d[0] * u)


def arm_prism(bm, d, s0, s1, outline):
    """An outline in (u, z) across the arm turned to d, run along it from s0 to s1."""
    add_prism(bm, [bm.verts.new(P(*along(d, s1, u), z)) for u, z in outline], [bm.verts.new(P(*along(d, s0, u), z)) for u, z in outline])


OUTLINE = [(-AW, -AE), (AW, -AE), (AW, -CB), (CB, -CB), (CB, -AW), (AE, -AW), (AE, AW), (CB, AW), (CB, CB), (AW, CB), (AW, AE), (-AW, AE),
           (-AW, CB), (-CB, CB), (-CB, AW), (-AE, AW), (-AE, -AW), (-CB, -AW), (-CB, -CB), (-AW, -CB)]


def grown(pts, by):
    return [(x + math.copysign(by, x), y + math.copysign(by, y)) for x, y in pts]


def outline_prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z1)) for x, y in pts], [bm.verts.new(P(x, y, z0)) for x, y in pts])


outline_prism(STEPS, grown(OUTLINE, 1.8), 0.0, 0.45)
outline_prism(STEPS, grown(OUTLINE, 0.9), 0.45, ZB)
outline_prism(TRIM, grown(OUTLINE, 0.15), ZB, ZB + 0.55)               # the plinth moulding

block('crossing', M['stone'], -AW, AW, -AW, AW, ZB, ZX - 0.45)
block('crossingCornice', M['trim'], -AW - 0.35, AW + 0.35, -AW - 0.35, AW + 0.35, ZX - 0.45, ZX)
for d, k in ARMS:
    (x0, y0), (x1, y1) = along(d, AW, -AW), along(d, AE, AW)
    block(f'arm{k}', M['stone'], min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), ZB, ZE)
for sx in (-1, 1):
    for sy in (-1, 1):
        block(f'corner{sx}{sy}', M['stone'], *sorted((sx * AW, sx * CB)), *sorted((sy * AW, sy * CB)), ZB, ZK)
        hip_roof(f'cornerRoof{sx}{sy}', M['roof'], *xy(sx * (AW + CB) / 2, sy * (AW + CB) / 2), G + (ZK - 0.1) * S, (CB - AW) * S, (CB - AW) * S, 1.9 * S, over=0.35 * S)
        for x0, x1, y0, y1 in ((sx * CB, sx * (CB + 0.28), sy * AW, sy * CB), (sx * AW, sx * CB, sy * CB, sy * (CB + 0.28))):
            cube(TRIM, (x0 + x1) / 2, (y0 + y1) / 2, ZK - 0.22, abs(x1 - x0) + 0.28, abs(y1 - y0) + 0.28, 0.44)   # their cornices

GABLES, RX, RY = bmesh.new(), bmesh.new(), bmesh.new()
slope = (ZR - ZE) / AW
for d, k in ARMS:
    arm_prism(GABLES, d, AW, AE, [(-AW, ZE), (AW, ZE), (0.0, ZR)])
    roof = RX if d[0] == 0 else RY                      # the stone courses run along each ridge
    for sg in (-1, 1):
        ue, ze = sg * (AW + 0.55), ZE - 0.55 * slope
        arm_prism(roof, d, AW, AE + 0.45, [(ue, ze), (0.0, ZR), (0.0, ZR + 0.4), (ue, ze + 0.4)])
        arm_prism(TRIM, d, AW, AE + 0.3, [(sg * AW, ZE - 0.5), (sg * (AW + 0.3), ZE - 0.5), (sg * (AW + 0.3), ZE - 0.05), (sg * AW, ZE - 0.05)])
    arm_prism(TRIM, d, AE, AE + 0.3, [(-AW - 0.3, ZE - 0.5), (AW + 0.3, ZE - 0.5), (AW + 0.3, ZE - 0.05), (-AW - 0.3, ZE - 0.05)])
finish('gables', GABLES, M['stone'], smooth_sides=False)
finish('roofsAlongY', RX, M['roof'], smooth_sides=False)
finish('roofsAlongX', RY, M['roofY'], smooth_sides=False)


def portal(F, u, z, w, h):
    """A carved door: its moulded frame and lintel, a round tympanum over it with a cross."""
    frame_rect(TRIM, F, u, z, w, h, t=0.42, d=0.28)
    r = w / 2 + 0.42
    arch_band(TRIM, F, u, z + h + 0.42, r, 0.35, 0.3)
    disc(TRIM, F, u, z + h + 0.42, r - 0.02, 0.0, 0.08, steps=24)
    relief_cross(TRIM, F, u, z + h + 0.55, r * 0.8, 0.08, 0.16)
    fwin(F, u, z, w, h, 'rect', DOOR)


for d, k in ARMS:
    F = Face(*along(d, AE, 0.0), *d)
    for sg in (-1, 1):                                  # the arm's sides: a window beyond the corner rooms, one over them
        Fs = Face(*along(d, (CB + AE) / 2, sg * AW), *along(d, 0.0, sg))
        frame_arch(TRIM, Fs, 0.0, ZB + 3.4, 0.75, 2.3, t=0.22, d=0.16)
        fwin(Fs, 0.0, ZB + 3.4, 0.75, 2.3)
        Fh = Face(*along(d, (AW + CB) / 2, sg * AW), *along(d, 0.0, sg))
        frame_arch(TRIM, Fh, 0.0, ZK + 0.75, 0.7, 1.6, t=0.2, d=0.15)
        fwin(Fh, 0.0, ZK + 0.75, 0.7, 1.6)
    if k == 'W':
        continue                                        # the bell tower stands before it
    if k == 'E':
        tz, th = ZB + 4.0, 4.4
    else:
        portal(F, 0.0, ZB, 2.0, 3.4)
        tz, th = ZB + 6.2, 3.4
    frame_arch(TRIM, F, 0.0, tz, 1.3, th, t=0.32, d=0.22)
    fwin(F, 0.0, tz, 1.3, th)
    for u in (-3.4, 3.4):
        frame_arch(TRIM, F, u, ZB + 3.2, 0.8, 2.2, t=0.22, d=0.16)
        fwin(F, u, ZB + 3.2, 0.8, 2.2)
        medallion(TRIM, F, u, ZB + 7.6, 0.55)
    medallion(TRIM, F, 0.0, 14.0, 0.85)
for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):     # the corner rooms' windows
    for F in (Face(sx * CB, sy * (AW + CB) / 2, sx, 0), Face(sx * (AW + CB) / 2, sy * CB, 0, sy)):
        frame_arch(TRIM, F, 0.0, ZB + 2.6, 0.9, 2.5, t=0.24, d=0.16)
        fwin(F, 0.0, ZB + 2.6, 0.9, 2.5)

# the little rotundas on the north, south and east arms
for d, k in ARMS:
    if k == 'W':
        continue
    cx, cy = along(d, 13.0, 0.0)
    cylinder(f'rotundaFoot{k}', M['stone'], 2.0 * S, (ZR + 0.6 - ZE) * S, P(cx, cy, ZE), segs=12)
    rotunda(f'rotunda{k}', cx, cy, ZR + 0.6, 1.4, 3.2, 6, M['trim'], 2.6)

# ------------------------------------------------------------------ the drum: twelve sides, a blind arcade, the umbrella cone
DR = 4.6                                               # its corners' radius
DZ1 = 26.5
AP = DR * math.cos(math.pi / 12)
ROT12 = Matrix.Rotation(math.radians(15), 4, 'Z')
lathe('drumFoot', M['trim'], [((DR + 0.5) * S, 0.0), ((DR + 0.5) * S, 0.45 * S), ((DR + 0.2) * S, 0.45 * S), ((DR + 0.2) * S, 0.75 * S), (0.0, 0.75 * S)],
      (0, 0, G + (ZX - 0.2) * S), segs=12, matrix=ROT12)
cylinder('drum', M['stone'], DR * S, (DZ1 - ZX) * S, (0, 0, G + ZX * S), segs=12, matrix=ROT12)
for k in range(12):
    a = 2 * math.pi * k / 12
    F = Face(AP * math.cos(a), AP * math.sin(a), math.cos(a), math.sin(a))
    arch_band(TRIM, F, 0.0, DZ1 - 1.45, DR * math.sin(math.pi / 12) - 0.2, 0.22, 0.2)
    frame_arch(TRIM, F, 0.0, 20.6, 0.6, 3.3, t=0.15, d=0.12)
    fwin(F, 0.0, 20.6, 0.6, 3.3)
    c = 2 * math.pi * (k + 0.5) / 12
    column(f'drumCol{k}', M['trim'], *xy(DR * math.cos(c), DR * math.sin(c)), G + (ZX + 0.55) * S, (DZ1 - 1.45 - ZX - 0.55) * S, 0.2 * S, segs=8)
lathe('drumFrieze', M['trim'], [((DR + 0.1) * S, 0.0), ((DR + 0.1) * S, 0.4 * S), ((DR + 0.4) * S, 0.55 * S), ((DR + 0.55) * S, 0.85 * S), (0.0, 0.85 * S)],
      (0, 0, G + (DZ1 - 0.25) * S), segs=12, matrix=ROT12)
umbrella(CONES, 0.0, 0.0, DZ1 + 0.9, DR + 0.6, 12, 1.0, 7.4)
gold_cross(0.0, 0.0, DZ1 + 0.9 + 7.3, 2.4)

# ------------------------------------------------------------------ the bell tower of carved pink tuff before the west door
TX, TY0, TY1 = 5.8, -25.0, -16.0
TF = Face(0.0, TY0, 0, -1)
TOWER = bmesh.new()
fprism(TOWER, TF, arch_outline(TX, 3.4, 5.0, 5.0), -1.5, 0.0)                  # the porch's front arch
for s in (-1, 1):
    Fs = Face(s * TX, -19.75, s, 0)
    fprism(TOWER, Fs, arch_outline(3.75, 2.0, 5.0, 5.0), -1.5, 0.0)          # its side arches
    block(f'towerPierFront{s}', M['tuff'], *sorted((s * 3.4, s * TX)), TY0, -21.75, 0.0, 5.0)
    block(f'towerPierBack{s}', M['tuff'], *sorted((s * 4.3, s * TX)), -17.75, TY1, 0.0, 5.0)
    arch_band(PINK, Fs, 0.0, 5.0, 2.0, 0.4, 0.22)
    medallion(PINK, Fs, 0.0, 8.6, 0.5)
    for u in (-2.45, 2.45):
        fbox(PINK, Fs, u - 0.45, u + 0.45, 4.6, 5.0, 0.0, 0.3)               # the imposts
    column(f'towerCorner{s}', M['carve'], *xy(s * (TX + 0.05), TY0 - 0.05), G + 0.3 * S, 9.1 * S, 0.3 * S, segs=10)
block('porchCeiling', M['tuff'], -4.3, 4.3, -23.5, TY1, 8.6, 10.0)
finish('tower', TOWER, M['tuff'], smooth_sides=False)
cube(STEPS, 0.0, (TY0 + TY1) / 2 - 0.4, 0.15, 2 * TX, TY1 - TY0 - 0.8, 0.3)    # the porch's floor
cube(STEPS, 0.0, TY0 - 0.6, 0.08, 2 * TX + 1.6, 1.2, 0.16)                    # its step
arch_band(PINK, TF, 0.0, 5.0, 3.4, 0.45, 0.25)
for s in (-1, 1):
    fbox(PINK, TF, *sorted((s * 3.3, s * 4.3)), 4.55, 5.0, 0.0, 0.35)
    medallion(PINK, TF, s * 4.75, 8.4, 0.55)
    column(f'towerJamb{s}', M['carve'], *xy(s * 3.65, TY0 - 0.1), G + 0.3 * S, 4.3 * S, 0.2 * S, segs=10)
block('towerFrieze', M['carve'], -TX - 0.25, TX + 0.25, TY0 - 0.25, TY1, 9.4, 10.4)
block('towerCornice', M['carve'], -TX - 0.5, TX + 0.5, TY0 - 0.5, TY1, 10.4, 10.7)
portal(Face(0.0, TY1, 0, -1), 0.0, ZB, 2.2, 3.8)                                # the west door, in the porch

# the middle tier: paired windows, carved crosses, corner columns
T2X, T2Y0, T2Y1, T2Z0, T2Z1 = 5.2, -24.4, -16.6, 10.7, 15.6
block('towerTier2', M['tuff'], -T2X, T2X, T2Y0, T2Y1, T2Z0, T2Z1)
F2 = Face(0.0, T2Y0, 0, -1)
for u in (-1.35, 1.35):
    frame_arch(PINK, F2, u, 11.9, 1.0, 2.8, t=0.25, d=0.18)
    fwin(F2, u, 11.9, 1.0, 2.8, kind=WINP)
for u in (-3.75, 3.75):
    frame_rect(PINK, F2, u, 11.4, 1.5, 3.4, t=0.16, d=0.14)
    relief_cross(PINK, F2, u, 11.9, 2.3, 0.0, 0.16)
column('towerMullion', M['carve'], *xy(0.0, T2Y0 - 0.12), G + 11.7 * S, 3.0 * S, 0.16 * S, segs=8)
for s in (-1, 1):
    column(f'tier2Corner{s}', M['carve'], *xy(s * (T2X + 0.02), T2Y0 - 0.02), G + T2Z0 * S, (T2Z1 - T2Z0) * S, 0.26 * S, segs=10)
    Fs = Face(s * T2X, (T2Y0 + T2Y1) / 2, s, 0)
    frame_arch(PINK, Fs, 0.0, 11.9, 1.0, 2.8, t=0.25, d=0.18)
    fwin(Fs, 0.0, 11.9, 1.0, 2.8, kind=WINP)
    for u in (-2.4, 2.4):
        relief_cross(PINK, Fs, u, 12.0, 2.2, 0.0, 0.16)
block('tier2Frieze', M['carve'], -T2X - 0.25, T2X + 0.25, T2Y0 - 0.25, T2Y1, T2Z1, T2Z1 + 0.8)
block('tier2Cornice', M['carve'], -T2X - 0.5, T2X + 0.5, T2Y0 - 0.5, T2Y1, T2Z1 + 0.8, T2Z1 + 1.1)

# the top: a parapet round a square terrace, the open rotunda with its bell
TZ = T2Z1 + 1.1
block('towerTerrace', M['tuff'], -5.0, 5.0, -24.2, -16.8, TZ, TZ + 0.3)
PAR = bmesh.new()
for x0, x1, y0, y1 in ((-5.0, 5.0, -24.2, -23.9), (-5.0, 5.0, -17.1, -16.8), (-5.0, -4.7, -23.9, -17.1), (4.7, 5.0, -23.9, -17.1)):
    cube(PAR, (x0 + x1) / 2, (y0 + y1) / 2, TZ + 0.65, x1 - x0, y1 - y0, 0.7)
for x, y in ((-4.85, -24.05), (4.85, -24.05), (-4.85, -16.95), (4.85, -16.95)):
    cube(PAR, x, y, TZ + 1.25, 0.55, 0.55, 0.5)
finish('towerParapet', PAR, M['carve'], smooth_sides=False)
rotunda('belfry', 0.0, -20.5, TZ + 0.3, 2.9, 4.6, 8, M['tuff'], 4.8)
lathe('bell', M['bronze'], [(0.85 * S, 0.0), (0.8 * S, 0.15 * S), (0.58 * S, 0.6 * S), (0.5 * S, 1.2 * S), (0.42 * S, 1.45 * S), (0.0, 1.62 * S)],
      P(0.0, -20.5, TZ + 2.4), segs=24, smooth=True)
bar('bellBeam', M['wood'], P(-2.7, -20.5, TZ + 4.79), P(2.7, -20.5, TZ + 4.79), 0.22 * S)
bar('bellHanger', M['iron'], P(0.0, -20.5, TZ + 3.9), P(0.0, -20.5, TZ + 4.7), 0.12 * S)

# ------------------------------------------------------------------ the gate and the low wall at the front
GF = Face(GX, GY - 1.2, 0, -1)
GATE = bmesh.new()
fprism(GATE, GF, arch_outline(6.0, 2.6, 5.2, 5.6), -2.4, 0.0)
fprism(GATE, GF, [(-6.3, 11.3), (6.3, 11.3), (0.0, 13.45)], -2.6, 0.2)          # its gable
finish('gate', GATE, M['tuff'], smooth_sides=False)
for s in (-1, 1):
    block(f'gatePier{s}', M['tuff'], *sorted((GX + s * 2.6, GX + s * 6.0)), GY - 1.2, GY + 1.2, 0.0, 5.2)
    frame_rect(PINK, GF, s * 4.3, 1.3, 1.8, 3.0, t=0.18, d=0.15)
    relief_cross(PINK, GF, s * 4.3, 1.75, 2.2, 0.0, 0.17)
    medallion(PINK, GF, s * 4.6, 8.7, 0.65)
    fbox(PINK, GF, *sorted((s * 2.45, s * 3.4)), 4.8, 5.2, 0.0, 0.35)
arch_band(PINK, GF, 0.0, 5.2, 2.6, 0.5, 0.3)
block('gateCornice', M['carve'], GX - 6.45, GX + 6.45, GY - 1.55, GY + 1.55, 10.8, 11.3)
GR = bmesh.new()
for sg in (-1, 1):
    fprism(GR, GF, [(sg * 6.7, 11.15), (0.0, 13.45), (0.0, 13.8), (sg * 6.7, 11.5)], -2.8, 0.4)
finish('gateRoof', GR, M['roof'], smooth_sides=False)
gold_cross(GX, GY, 13.6, 1.8)
WALL, CAPS = bmesh.new(), bmesh.new()
for x0, x1 in ((-25.3, GX - 6.0), (GX + 6.0, 25.3)):
    cube(WALL, (x0 + x1) / 2, GY, 0.65, x1 - x0, 0.6, 1.3)
    cube(CAPS, (x0 + x1) / 2, GY, 1.4, x1 - x0, 0.8, 0.2)
    n = int((x1 - x0) // 4.8)
    for k in range(1, n + 1):
        x = x0 + (x1 - x0) * k / (n + 1)
        cube(WALL, x, GY, 0.95, 0.9, 0.9, 1.9)
        cube(CAPS, x, GY, 2.0, 1.1, 1.1, 0.2)
finish('frontWall', WALL, M['tuff'], smooth_sides=False)
finish('frontWallCaps', CAPS, M['carve'], smooth_sides=False)


# ------------------------------------------------------------------ the residence behind and the wing at the side: pink arcaded ranges
def arcaded(name, F, u0, u1, depth, loggia, zf, zt, rise):
    """A two-storey range: an open arcade on the ground floor before a loggia, windows above it, a hipped roof."""
    n = int(round((u1 - u0 - 2.0) / 4.0))
    bay = (u1 - u0 - 2.0) / n
    a = bay * 0.34
    spring = zf - a - 1.0
    end = 1.0 + bay / 2 - a
    body = bmesh.new()
    fbox(body, F, u0, u1, 0.0, zt, -depth, -loggia)                     # the rooms behind the loggia
    fbox(body, F, u0, u1, zf, zt, -loggia, 0.0)                         # the upper floor over it
    for e0, e1 in ((u0, u0 + end), (u1 - end, u1)):                      # the loggia's closed ends
        fbox(body, F, e0, e1, 0.0, spring, -loggia, 0.0)
    fbox(body, F, u0, u0 + 1.0, spring, zf, -loggia, 0.0)
    fbox(body, F, u1 - 1.0, u1, spring, zf, -loggia, 0.0)
    back = Face(*F.at(0.0, -loggia), F.nx, F.ny)
    wh = zt - zf - 2.4
    for k in range(n):
        uc = u0 + 1.0 + bay * (k + 0.5)
        fprism(body, F, [(uc + u, z) for u, z in arch_outline(bay / 2, a, spring, zf - spring)], -0.7, 0.0)
        if k:
            ub = uc - bay / 2
            fbox(body, F, ub - (bay / 2 - a), ub + (bay / 2 - a), 0.0, spring, -0.7, 0.0)
            fbox(HTRIM, F, ub - (bay / 2 - a) - 0.12, ub + (bay / 2 - a) + 0.12, spring - 0.28, spring, 0.0, 0.12)
        fwin(F, uc, zf + 1.1, 1.3, wh, 'rect', WINH)
        fbox(HTRIM, F, uc - 0.95, uc + 0.95, zf + 1.3 + wh, zf + 1.6 + wh, 0.0, 0.2)
        if k % 2:
            fwin(back, uc, 0.0, 1.4, 2.8, 'round', DOOR)
        else:
            fwin(back, uc, 1.0, 1.4, 1.9, 'rect', WINH)
    finish(name, body, M['house'], smooth_sides=False)
    fbox(HTRIM, F, u0 - 0.15, u1 + 0.15, zf - 0.2, zf + 0.12, 0.0, 0.25)          # the string course
    fbox(HTRIM, F, u0 - 0.3, u1 + 0.3, zt - 0.45, zt, 0.0, 0.45)                  # the cornice
    cx, cy = F.at((u0 + u1) / 2, -depth / 2)
    w, dd = (u1 - u0, depth) if F.nx == 0 else (depth, u1 - u0)
    hip_roof(name + 'Roof', M['tin'], *xy(cx, cy), G + zt * S, w * S, dd * S, rise * S, over=0.5 * S)


arcaded('residence', Face(-2.0, 25.0, 0, -1), -26.0, 26.0, 8.0, 2.4, 5.0, 10.0, 2.6)
arcaded('wing', Face(28.0, -4.0, -1, 0), -20.0, 20.0, 8.0, 2.4, 4.8, 9.4, 2.5)
for x in (-16.0, 12.0):                                   # the residence's chimneys
    block(f'chimney{x}', M['house'], x - 0.6, x + 0.6, 29.6, 30.8, 10.0, 13.4)

# ------------------------------------------------------------------ khachkars: carved cross-stones in rows on the lawns
KS, KR, KB = bmesh.new(), bmesh.new(), bmesh.new()


def khachkar(x, y, h, w):
    """A cross-stone facing west: its stepped base, the slab with a little cornice, and on its face a
    carved border, the cross, the rosette under it and knots in the upper corners."""
    cube(KB, x, y, 0.25, w + 0.6, 0.9, 0.5)
    cube(KB, x, y, 0.6, w + 0.3, 0.6, 0.2)
    z0 = 0.7
    cube(KS, x, y, z0 + h / 2, w, 0.32, h)
    cube(KS, x, y, z0 + h + 0.12, w + 0.16, 0.44, 0.24)
    F = Face(x, y - 0.16, 0, -1)
    hw = w / 2 - 0.05
    fbox(KR, F, -hw, hw, z0 + 0.06, z0 + 0.16, 0.0, 0.05)
    fbox(KR, F, -hw, hw, z0 + h - 0.16, z0 + h - 0.06, 0.0, 0.05)
    for sg in (-1, 1):
        fbox(KR, F, *sorted((sg * hw, sg * (hw - 0.1))), z0 + 0.16, z0 + h - 0.16, 0.0, 0.05)
        disc(KR, F, sg * w * 0.27, z0 + h * 0.86, 0.09, 0.0, 0.05, steps=10)
    relief_cross(KR, F, 0.0, z0 + 0.72, min(h - 1.0, (w - 0.35) / 0.7), 0.0, 0.07)
    disc(KR, F, 0.0, z0 + 0.42, 0.2, 0.0, 0.06, steps=14)


for row, y in enumerate((-20.0, -13.5, -7.0, 4.0, 10.5, 17.0)):
    for col, x in enumerate((-38.0, -34.0, -30.0, -26.0)):
        if (row + col) % 4 == 3 and row % 2:
            continue                                     # gaps, so the rows aren't a grid
        khachkar(x + rng.uniform(-0.5, 0.5) + (1.0 if row % 2 else 0.0), y + rng.uniform(-0.4, 0.4), rng.uniform(2.0, 2.7), rng.uniform(0.95, 1.2))
for x in (-30.0, -26.0, -22.5):
    khachkar(x, -29.0, rng.uniform(2.0, 2.5), 1.0)
for y in (6.0, 11.0, 16.0):
    khachkar(-19.5, y, 2.4, 1.05)
finish('khachkarBases', KB, M['steps'], smooth_sides=False)
finish('khachkars', KS, M['khach'], smooth_sides=False)
finish('khachkarReliefs', KR, M['khachRelief'], smooth_sides=False)

# ------------------------------------------------------------------ rose beds, a fountain, lamps
LEAVES, ROSES, HEDGE = [], [], bmesh.new()
for x0, x1, y0, y1 in BEDS:
    for a0, a1, b0, b1 in ((x0, x1, y0, y0 + 0.4), (x0, x1, y1 - 0.4, y1), (x0, x0 + 0.4, y0, y1), (x1 - 0.4, x1, y0, y1)):
        cube(HEDGE, (a0 + a1) / 2, (b0 + b1) / 2, 0.3, a1 - a0, b1 - b0, 0.6)
    x = x0 + 0.9
    while x < x1 - 0.6:
        y = y0 + 0.9
        while y < y1 - 0.6:
            c = P(x + rng.uniform(-0.15, 0.15), y + rng.uniform(-0.15, 0.15), 0.35)
            LEAVES.append((c, 0.5 * S, 0.8))
            for _ in range(3):
                ROSES.append((c + Vector((rng.uniform(-0.3, 0.3) * S, rng.uniform(-0.3, 0.3) * S, rng.uniform(0.2, 0.35) * S)), 0.13 * S, 0.8))
            y += 0.9
        x += 0.9
finish('bedHedges', HEDGE, M['hedge'], smooth_sides=False)
blob_cloud('roseBushes', M['hedge'], LEAVES)
blob_cloud('roses', M['rose'], ROSES)

FCX, FCY = 24.5, -30.5
annulus('fountainBasin', M['trim'], 2.4 * S, 2.0 * S, G, G + 0.6 * S, segs=48, center=xy(FCX, FCY))
cylinder('fountainWater', M['water'], 2.02 * S, 0.45 * S, P(FCX, FCY, 0.05), segs=48)
lathe('fountainStem', M['trim'], [(0.5 * S, 0.0), (0.3 * S, 0.4 * S), (0.25 * S, 1.2 * S), (0.75 * S, 1.35 * S), (0.75 * S, 1.5 * S), (0.2 * S, 1.6 * S), (0.0, 1.9 * S)],
      P(FCX, FCY, 0.0), segs=24)

LAMPS = [(GX - 4.4, -36.0), (GX + 4.4, -36.0), (GX - 4.4, -42.0), (GX + 4.4, -40.8), (-20.0, -33.0), (20.0, -33.0), (-20.0, 19.0), (20.0, 19.0)]
for k, (x, y) in enumerate(LAMPS):
    cylinder(f'lampPost{k}', M['iron'], 0.09 * S, 3.6 * S, P(x, y, 0.0), segs=8, r2=0.06 * S)
    cylinder(f'lampGlass{k}', M['white'], 0.22 * S, 0.5 * S, P(x, y, 3.6), segs=10, r2=0.28 * S)
    cylinder(f'lampCap{k}', M['iron'], 0.34 * S, 0.22 * S, P(x, y, 4.1), segs=10, r2=0.05 * S)

# ------------------------------------------------------------------ trees at the edges, people
TREES = [(-20.0, 37.5, 10.5, 3.6), (-8.0, 38.5, 11.5, 3.8), (4.0, 38.5, 11.0, 3.6), (15.0, 37.5, 10.0, 3.4), (-41.0, -12.0, 9.5, 3.0),
         (-41.5, 8.0, 10.0, 3.0), (-34.0, 24.0, 10.0, 3.2), (40.5, -8.0, 9.0, 2.8), (40.0, 4.0, 9.5, 2.8), (39.5, 14.0, 9.0, 2.8), (29.0, 24.0, 9.0, 3.0),
         (-15.5, -40.0, 6.5, 2.4)]
for k, (x, y, h, r) in enumerate(TREES):
    tree(f'tree{k}', *xy(x, y), h * S, r * S, mat=('leaf', 'leafDark')[k % 2])

SPOTS = [(GX + 0.5, -43.0), (GX - 1.5, -36.0), (1.5, -31.0), (-1.0, -28.5), (-12.0, -28.0), (9.0, -29.0), (15.0, -21.0), (-18.0, -12.0), (19.0, 9.0), (-15.0, 18.0),
         (4.0, 22.5), (-30.0, -2.0), (-38.0, -1.5), (25.5, -10.0), (-18.0, 23.0), (10.0, 23.5), (12.0, -31.0), (-7.0, -31.0), (25.5, 8.0), (22.0, -2.0)]
for k, (x, y) in enumerate(SPOTS):
    person(f'p{k}', *xy(x, y), rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], scale=0.71, z=G + 0.0008)

finish('steps', STEPS, M['steps'], smooth_sides=False)
finish('cones', CONES, M['cone'], smooth_sides=False)
finish('crosses', GOLD, M['gold'], smooth_sides=False)
finish('stoneTrim', TRIM, M['trim'], smooth_sides=False)
finish('tuffCarving', PINK, M['carve'], smooth_sides=False)
finish('residenceTrim', HTRIM, M['houseTrim'], smooth_sides=False)
glazed('windows', WIN, M['trim'], glass=M['window'], depth=0.1 * S)
glazed('tuffWindows', WINP, M['carve'], glass=M['window'], depth=0.1 * S)
glazed('residenceWindows', WINH, M['houseTrim'], glass=M['window'], depth=0.1 * S)
glazed('doors', DOOR, M['trim'], glass=M['door'], depth=0.12 * S, bars=False)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('echmiatsin')
