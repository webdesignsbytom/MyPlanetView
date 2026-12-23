# Deyr-e Gachin, the great caravanserai on the edge of the Dasht-e Kavir, in the high-quality look
# (hq.py, parts.py), laid out in metres: the square of buff brick on its stone footing, a round tower
# at each corner and half-round towers along the walls, the tall entrance portal with its pointed arch,
# carved frame, little corner turrets and the wooden gate. Inside, the court: on each side a great iwan
# in its tall frame between rows of raised arched alcoves, each with its room's door at the back; the
# flat roof with a little dome over every room; the pool on its platform in the middle with a few trees.
# The desert round about with its ripples and tamarisk, the track to the gate, camels and travellers.
# Run: blender -b --factory-startup -P deyr-e-gachin.py -- deyr-e-gachin-1024.png 1024 deyr-e-gachin.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1650)
PL = Plan(0.029, origin=(0.0, -1.0))
S = PL.S
A, C, ZR = 32.0, 23.0, 7.0                       # the outer wall's and the court's half sizes, the roof's height

M['dgBrick'] = ashlar('dgBrick', '#d0a26e', '#e8dccb', '#c49664', 0.5, 0.25, S)
M['dgStone'] = rubble('dgStone', '#aa967b', '#8d7c66', 0.7, 0.4, S, vary='#9d8a70')
M['dgTrim'] = cavity(material('dgTrim', '#e0c194', 0.8, vary='#cfb084', vary_scale=10, bump=0.25, bump_scale=90), 0.03, 0.55)
M['dgDome'] = cavity(material('dgDome', '#c9a878', 0.85, vary='#bd9b6c', vary_scale=8, bump=0.3, bump_scale=70), 0.03, 0.6)
M['dgInner'] = material('dgInner', '#94744f', 0.9)
M['dgDark'] = material('dgDark', '#33281e', 0.9)
M['dgDoor'] = material('dgDoor', '#6a4a2c', 0.75, vary='#5d4026', vary_scale=30, bump=0.3, bump_scale=120)
M['dgPave'] = ashlar('dgPave', '#cdb289', '#e6ddcf', '#c3a87e', 1.0, 1.0, S)
M['dgSand'] = material('dgSand', '#b5aa92', 0.95, vary='#a99d84', vary_scale=14, bump=0.3, bump_scale=250)
M['dgTrack'] = material('dgTrack', '#cdbb98', 0.95, vary='#c2b08c', vary_scale=40, bump=0.3, bump_scale=300)
M['dgWater'] = material('dgWater', '#5a8c90', 0.08)
M['dgBush'] = material('dgBush', '#7d8f5c', 0.9, vary='#8c9c68', vary_scale=16, bump=0.5, bump_scale=200)
M['dgLeaf'] = material('dgLeaf', '#4f7f38', 0.8, vary='#5f8e44', vary_scale=16, bump=0.5, bump_scale=200)
M['dgCamel'] = material('dgCamel', '#b0865a', 0.85, vary='#a17a50', vary_scale=20)


# ------------------------------------------------------------------ the ground: desert sand in ripples, the court's paving, the track
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def H(X, Y):
    out = max(abs(X), abs(Y)) - A - 4.0
    return (0.5 * math.sin(X / 4.5 + Y / 7.0) + 0.25 * math.sin(X / 2.1 - Y / 3.3 + 1.0)) * smooth(out / 6.0)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if abs(X) < C and abs(Y) < C:
        return 1
    return 2 if abs(X + 0.12 * (Y + A)) < 3.0 and Y < -A else 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['dgSand'], M['dgPave'], M['dgTrack']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ arches
def pointed(w, h, n=7):
    """A pointed arch's curve from its right springing over the apex to its left: two arcs of radius 0.8 w."""
    R = 0.8 * w
    amax = math.acos((R - w / 2) / R)
    hs = h - R * math.sin(amax)
    right = [(w / 2 - R + R * math.cos(amax * k / n), hs + R * math.sin(amax * k / n)) for k in range(n)]
    return right + [(0.0, h)] + [(-u, z) for u, z in reversed(right)]


def spandrel(w, h, top):
    arc = pointed(w, h)
    return [(w / 2, arc[0][1]), (w / 2, top), (-w / 2, top), (-w / 2, arc[0][1])] + list(reversed(arc))[1:-1]


def arch_ring(w, h, b):
    return [(w / 2 + b, 0.0)] + pointed(w + 2 * b, h + b) + [(-w / 2 - b, 0.0), (-w / 2, 0.0)] + list(reversed(pointed(w, h))) + [(w / 2, 0.0)]


def lift(profile, z):
    return [(u, z + v) for u, v in profile]


# ------------------------------------------------------------------ the court's four sides, each in its own frame: u along it, d out into the court
class Side:
    def __init__(self, nx, ny):
        self.nx, self.ny = nx, ny
        self.bx, self.by = -nx * C, -ny * C
        self.tx, self.ty = -ny, nx

    def at(self, u, d):
        return self.bx + self.tx * u + self.nx * d, self.by + self.ty * u + self.ny * d

    def box(self, role, u0, u1, d0, d1, z0, z1):
        (x0, y0), (x1, y1) = self.at(u0, d0), self.at(u1, d1)
        K.box(role, x0, y0, x1, y1, z0, z1)

    def relief(self, role, u, d, d0, d1, profile):
        x, y = self.at(u, d)
        K.relief(role, x, y, self.nx, self.ny, d0, d1, profile)

    def opening(self, role, u, d, z, w, h, shape, depth):
        x, y = self.at(u, d)
        K.opening(role, x, y, z, w, h, self.nx, self.ny, shape, depth)


FLOOR = 0.9                                       # the alcoves' raised floor
AW, AH, IW, IH, IZ, IU = 2.6, 4.0, 6.6, 8.0, 10.4, 4.5    # an alcove's arch, the iwan's arch, its frame's top and half width
BAYS = [IU + 3.7 * (k + 0.5) for k in range(5)]


def side(sd):
    for h in (-1, 1):
        sd.box('brick', h * IU, h * C, -9.0, -2.6, 0.0, ZR)                          # the rooms
        sd.box('brick', h * IU, h * C, -2.6, 0.3, 0.0, FLOOR)                       # the alcoves' platform and its edge
        sd.box('trim', h * IU, h * C, 0.3, 0.45, FLOOR - 0.2, FLOOR)
        edges = [IU] + [e for c in BAYS for e in (c - AW / 2, c + AW / 2)] + [C]
        for a, b in zip(edges[::2], edges[1::2]):                                     # the piers between the alcoves
            sd.box('brick', h * a, h * b, -2.6, 0.0, FLOOR, ZR)
        for c in BAYS:
            u = h * c
            sd.relief('brick', u, 0.0, -0.8, 0.0, lift(spandrel(AW, AH, ZR - FLOOR), FLOOR))
            sd.relief('trim', u, 0.0, -0.05, 0.12, lift(arch_ring(AW, AH, 0.22), FLOOR))
            sd.box('brick', u - AW / 2, u + AW / 2, -2.6, -0.8, FLOOR + AH - 0.1, ZR)
            sd.box('inner', u - AW / 2, u + AW / 2, -2.62, -2.55, FLOOR, FLOOR + AH)
            sd.opening('dark', u, -2.55, FLOOR, 1.0, 2.0, 'pointed', 0.1)
            x, y = sd.at(u, -5.6)
            dome(x, y, ZR, 1.6, 1.25, f'roomDome{int(sd.nx + 1)}{int(sd.ny + 1)}{int(u * 10)}')
    e = C - 0.1 if sd.nx else C
    sd.box('trim', -e, e, -0.25, 0.1, ZR, ZR + 0.45)                                  # the low parapet on the court's edge
    # the great iwan in its frame
    sd.box('brick', -IU, IU, -9.0, -6.0, 0.0, ZR)
    for h in (-1, 1):
        sd.box('brick', h * 3.3, h * IU, -6.0, 0.8, 0.0, IZ)
    sd.relief('brick', 0.0, 0.0, -0.8, 0.8, lift(spandrel(IW, IH, IZ - FLOOR), FLOOR))
    sd.relief('trim', 0.0, 0.8, -0.05, 0.14, lift(arch_ring(IW, IH, 0.35), FLOOR))
    sd.box('brick', -3.3, 3.3, -6.0, -0.8, FLOOR + IH - 0.15, ZR + 0.5)
    sd.box('brick', -3.3, 3.3, -6.0, 0.8, 0.0, FLOOR)                                 # the iwan's floor
    sd.box('inner', -3.3, 3.3, -6.02, -5.95, FLOOR, FLOOR + IH)
    sd.opening('dark', 0.0, -5.95, FLOOR, 2.4, 4.0, 'pointed', 0.1)
    sd.opening('inner', 0.0, -5.95, FLOOR + 4.6, 1.4, 1.8, 'pointed', 0.1)
    for h in (-1, 1):                                                                 # its square frame and tall niches
        sd.relief('trim', h * (IU - 0.3), 0.8, -0.05, 0.1, [(-0.15, FLOOR), (0.15, FLOOR), (0.15, IZ - 0.6), (-0.15, IZ - 0.6)])
        sd.relief('trim', h * 3.9, 0.8, -0.05, 0.08, [(-0.12, FLOOR + IH + 0.55), (0.12, FLOOR + IH + 0.55), (0.12, IZ - 0.6), (-0.12, IZ - 0.6)])
    sd.relief('trim', 0.0, 0.8, -0.05, 0.1, [(-IU + 0.15, IZ - 0.9), (IU - 0.15, IZ - 0.9), (IU - 0.15, IZ - 0.6), (-IU + 0.15, IZ - 0.6)])
    sd.box('trim', -IU - 0.15, IU + 0.15, -6.0, 1.0, IZ - 0.25, IZ + 0.15)
    for k in range(4):
        sd.opening('inner', -2.25 + 1.5 * k, 0.8, FLOOR + IH + 0.6, 0.6, 0.9, 'pointed', 0.1)


def dome(x, y, z, r, rise, name, segs=24):
    lathe(f'{name}Rim', M['dgTrim'], [((r + 0.2) * S, 0.0), ((r + 0.2) * S, 0.3 * S), (0.0, 0.3 * S)], PL.p(x, y, z), segs=segs)
    prof = [(r * math.cos(math.pi / 2 * k / 10), rise * (math.sin(math.pi / 2 * k / 10) + 0.1 * (k / 10) ** 6)) for k in range(10)] + [(0.0, rise * 1.1)]
    lathe(name, M['dgDome'], [(rr * S, zz * S) for rr, zz in prof], PL.p(x, y, z + 0.3), segs=segs, smooth=True)


for nx, ny in ((0, 1), (0, -1), (1, 0), (-1, 0)):
    side(Side(nx, ny))
for sx in (-1, 1):                                # the court's corners and the domes over them
    for sy in (-1, 1):
        K.box('brick', sx * C, sy * C, sx * A, sy * A, 0.0, ZR)
        dome(sx * (C + 4.5), sy * (C + 4.5), ZR, 1.9, 1.4, f'cornerDome{sx + 1}{sy + 1}')

# ------------------------------------------------------------------ the outer walls: stone footing, parapet, towers
for y0, y1, x0, x1 in ((-A - 0.15, -A, -A - 0.15, -8.35), (-A - 0.15, -A, 8.35, A + 0.15), (A, A + 0.15, -A - 0.15, A + 0.15), (-A, A, -A - 0.15, -A),
                       (-A, A, A, A + 0.15)):
    K.box('stone', x0, y0, x1, y1, 0.0, 3.2)
for y0, y1, x0, x1 in ((-A, -A + 1.0, -A, A), (A - 1.0, A, -A, A), (-A + 1.0, A - 1.0, -A, -A + 1.0), (-A + 1.0, A - 1.0, A - 1.0, A)):
    K.box('brick', x0, y0, x1, y1, ZR, ZR + 1.3)
for y0, y1, x0, x1 in ((-A - 0.1, -A + 1.1, -A - 0.1, A + 0.1), (A - 1.1, A + 0.1, -A - 0.1, A + 0.1), (-A + 1.1, A - 1.1, -A - 0.1, -A + 1.1),
                       (-A + 1.1, A - 1.1, A - 1.1, A + 0.1)):
    K.box('trim', x0, y0, x1, y1, ZR + 1.3, ZR + 1.5)


def tower(x, y, r, top, name):
    lathe(f'{name}Foot', M['dgStone'], [((r + 0.15) * S, 0.0), ((r + 0.15) * S, 3.2 * S), (0.0, 3.2 * S)], PL.p(x, y, 0.0), segs=40)
    lathe(name, M['dgBrick'], [(r * S, 0.0), ((r - 0.25) * S, (top - 3.6) * S), (0.0, (top - 3.6) * S)], PL.p(x, y, 3.2), segs=40)
    lathe(f'{name}Cap', M['dgTrim'], [((r - 0.05) * S, 0.0), ((r - 0.05) * S, 0.4 * S), ((r - 0.4) * S, 0.4 * S), ((r - 0.4) * S, 0.2 * S), (0.0, 0.2 * S)],
          PL.p(x, y, top - 0.4), segs=40)
    K.box('trim', x - (r - 0.3) * 0.7, y - (r - 0.3) * 0.7, x + (r - 0.3) * 0.7, y + (r - 0.3) * 0.7, top - 0.42, top - 0.38)
    n = int(2 * math.pi * r / 1.6)
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        rr = r - 0.25 * (top - 1.6 - 3.2) / (top - 3.6)
        K.opening('inner', x + rr * math.cos(a), y + rr * math.sin(a), top - 1.6, 0.7, 0.95, math.cos(a), math.sin(a), 'pointed', 0.12)
        if k % 3 == 0:
            K.opening('dark', x + (r - 0.12) * math.cos(a), y + (r - 0.12) * math.sin(a), 4.6, 0.25, 1.1, math.cos(a), math.sin(a), 'rect', 0.12)


for sx in (-1, 1):
    for sy in (-1, 1):
        tower(sx * A, sy * A, 4.4, ZR + 2.6, f'cornerTower{sx + 1}{sy + 1}')
for u in (-16.0, 16.0):
    tower(u, A, 3.0, ZR + 1.9, f'backTower{int(u)}')
    tower(-A, u, 3.0, ZR + 1.9, f'leftTower{int(u)}')
    tower(A, u, 3.0, ZR + 1.9, f'rightTower{int(u)}')
for u in (-18.0, 18.0):
    tower(u, -A, 3.0, ZR + 1.9, f'frontTower{int(u)}')

# ------------------------------------------------------------------ the entrance portal
PW, PH, PZ, PY = 6.4, 10.2, 13.6, -A - 2.6       # its arch, its top, its front
PB = -A + 0.5                                     # the portal's back
for h in (-1, 1):
    K.box('brick', h * 3.2, PY, h * 8.2, PB, 0.0, PZ)
    K.box('stone', h * 3.2, PY - 0.15, h * 8.35, -A, 0.0, 3.2)
    for z, ht in ((3.8, 2.6), (7.4, 2.6)):
        K.opening('inner', h * 5.7, PY, z, 1.3, ht, 0.0, -1.0, 'pointed', 0.14)
        K.relief('trim', h * 5.7, PY, 0.0, -1.0, -0.05, 0.1, lift(arch_ring(1.3, ht, 0.15), z))
K.relief('brick', 0.0, (PY + PB) / 2, 0.0, -1.0, -(PB - PY) / 2, (PB - PY) / 2, spandrel(PW, PH, PZ))
K.relief('trim', 0.0, PY, 0.0, -1.0, -0.05, 0.16, arch_ring(PW, PH, 0.4))
K.box('door', -1.7, -A - 0.1, 1.7, -A, 0.0, 5.2)
K.box('dark', -0.04, -A - 0.12, 0.04, -A - 0.05, 0.0, 5.2)
K.box('trim', -2.0, -A - 0.2, 2.0, -A, 5.2, 5.55)
K.relief('inner', 0.0, -A, 0.0, -1.0, 0.0, 0.06, [(-PW / 2 + 0.1, 5.55), (PW / 2 - 0.1, 5.55)] + [(u * 0.98, z) for u, z in pointed(PW, PH) if z > 5.65])
for k in range(3):
    K.opening('dark', -1.6 + 1.6 * k, -A - 0.07, 6.3, 0.7, 1.6, 0.0, -1.0, 'pointed', 0.08)
for h in (-1, 1):                                 # the frame, the band of niches over the arch, the little turrets
    K.relief('trim', h * (PW / 2 + 0.95), PY, 0.0, -1.0, -0.05, 0.1, [(-0.16, 0.0), (0.16, 0.0), (0.16, PH + 1.1), (-0.16, PH + 1.1)])
K.relief('trim', 0.0, PY, 0.0, -1.0, -0.05, 0.1, [(-PW / 2 - 1.11, PH + 0.8), (PW / 2 + 1.11, PH + 0.8), (PW / 2 + 1.11, PH + 1.1), (-PW / 2 - 1.11, PH + 1.1)])
for k in range(7):
    K.opening('inner', -4.2 + 1.4 * k, PY, PH + 1.5, 0.7, 1.2, 0.0, -1.0, 'pointed', 0.12)
K.box('trim', -8.4, PY - 0.25, 8.4, PB, PZ - 0.3, PZ + 0.15)
for h in (-1, 1):
    x = h * 7.6
    lathe(f'turret{h + 1}', M['dgTrim'], [(0.55 * S, 0.0), (0.5 * S, 2.0 * S), (0.65 * S, 2.1 * S), (0.65 * S, 2.3 * S), (0.0, 2.3 * S)], PL.p(x, PY + 0.7, PZ + 0.15), segs=16)
    lathe(f'turretDome{h + 1}', M['dgDome'], [(0.55 * S, 0.0), (0.45 * S, 0.35 * S), (0.2 * S, 0.7 * S), (0.0, 0.95 * S)], PL.p(x, PY + 0.7, PZ + 2.45), segs=16, smooth=True)

# ------------------------------------------------------------------ the pool in the court, its trees
K.box('trim', -5.0, -5.0, 5.0, 5.0, -0.1, 0.55)
lathe('poolKerb', M['dgTrim'], [(3.4 * S, 0.0), (3.4 * S, 0.4 * S), (3.0 * S, 0.4 * S), (3.0 * S, 0.2 * S), (0.0, 0.2 * S)], PL.p(0.0, 0.0, 0.55), segs=8)
lathe('poolWater', M['dgWater'], [(3.02 * S, 0.0), (3.02 * S, 0.3 * S), (0.0, 0.3 * S)], PL.p(0.0, 0.0, 0.55), segs=8)
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = sx * 8.5, sy * 8.5
        tube(f'courtTree{sx + 1}{sy + 1}', M['trunk'], [PL.p(x, y, -0.2), PL.p(x, y, 2.4)], 0.18 * S)
        for j in range(4):
            a = 1.6 * j + sx
            K.blob('leaf', x + 0.8 * math.cos(a), y + 0.8 * math.sin(a), 2.8 + 0.3 * j, 1.1, 0.85)
        K.blob('leaf', x, y, 3.6, 1.2, 0.85)


# ------------------------------------------------------------------ camels, tamarisk, travellers
def ell(bm, x, y, z, rx, ry, rz, yaw=0.0):
    m = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Diagonal((rx * S, ry * S, rz * S, 1.0))
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1.0, matrix=m)


def camel(x, y, a, name):
    """A camel standing, turned to a: its body and hump, neck and head, long legs."""
    z = H(x, y)
    ca, sa = math.cos(a), math.sin(a)
    f = lambda u, v: (x + ca * u - sa * v, y + sa * u + ca * v)
    bm = bmesh.new()
    ell(bm, *f(0.0, 0.0), z + 1.95, 1.15, 0.45, 0.55, a)
    ell(bm, *f(-0.1, 0.0), z + 2.5, 0.55, 0.38, 0.45, a)
    ell(bm, *f(1.85, 0.0), z + 2.75, 0.36, 0.17, 0.2, a)
    finish(name, bm, M['dgCamel'], smooth_all=True)
    tube(f'{name}Neck', M['dgCamel'], [PL.p(*f(0.9, 0.0), z + 2.0), PL.p(*f(1.45, 0.0), z + 2.05), PL.p(*f(1.7, 0.0), z + 2.65)], 0.17 * S)
    for u in (-0.75, 0.75):
        for v in (-0.22, 0.22):
            tube(f'{name}Leg{int(u * 10)}{int(v * 10)}', M['dgCamel'], [PL.p(*f(u, v), z + 1.75), PL.p(*f(u + 0.05, v), z - 0.1)], 0.09 * S)


camel(-7.0, -41.0, math.radians(80.0), 'camelA')
camel(-10.5, -42.5, math.radians(60.0), 'camelB')
camel(9.5, -40.5, math.radians(110.0), 'camelC')
for k, (x, y) in enumerate(((-26.0, -40.0), (24.0, -41.0), (-40.0, -12.0), (40.0, -6.0), (-41.0, 12.0), (39.0, 18.0), (-20.0, 41.0), (18.0, 42.0),
                            (-36.0, -30.0), (35.0, -30.0))):
    for j in range(3):
        c = 2.1 * j + k
        K.blob('bush', x + 0.8 * math.cos(c), y + 0.8 * math.sin(c), H(x, y) + 0.4, 0.95 - 0.15 * j, 0.6)

spots = [(-4.5, -39.0), (4.5, -38.5), (-12.5, -40.5), (-6.0, -8.0), (7.0, 10.0), (-12.0, 14.0), (12.0, -12.0), (0.0, -16.0)]
K.people([(x, y, H(x, y)) for x, y in spots], PL.people_scale(1.3), seed=1650)

K.build({'brick': M['dgBrick'], 'stone': M['dgStone'], 'trim': M['dgTrim'], 'inner': M['dgInner'], 'dark': M['dgDark'], 'door': M['dgDoor'],
         'leaf': M['dgLeaf'], 'bush': M['dgBush']})
R = Matrix.Rotation(math.radians(-15.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('deyr-e-gachin')
