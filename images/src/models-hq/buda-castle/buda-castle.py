# Buda Castle in the high-quality look (hq.py), laid out in metres (the palace drawn shorter than its
# 300 m, Castle Hill steeper): the Royal Palace along the top of the hill above the Danube: its long
# cream Danube wing with the rusticated ground storey, rows of windows and a balustrade, the corner
# pavilions under their steep copper roofs, the columned centre under the great green dome on its drum
# of columns and its lantern; the wings running back round the courtyard; the terrace on its high
# retaining wall; the Castle Garden's paths and trees down the slope to Ybl's arcaded Castle Garden
# Bazaar at the foot; the embankment road with a yellow tram, and boats on the Danube.
# Run: blender -b --factory-startup -P buda-castle.py -- buda-castle-1024.png 1024 buda-castle.blend [samples]
import os, sys, random
from mathutils import noise
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(base=False)
rng = random.Random(1265)
M['bcStone'] = material('bcStone', '#e9dfc7', 0.8, vary='#ddd2b8', vary_scale=20, bump=0.1, bump_scale=200)
M['bcRustic'] = banded(material('bcRustic', '#d6c8aa', 0.85, vary='#cbbc9c', vary_scale=20, bump=0.2, bump_scale=200), 'Z', 39.0, 0.35)
M['bcTrim'] = material('bcTrim', '#f5efe0', 0.7)
M['bcWall'] = masonry('bcWall', '#d3c5a6', '#b2a383', scale=110.0, vary='#c8b999')
M['bcCopper'] = material('bcCopper', '#5c9e88', 0.45, vary='#4e8a76', vary_scale=10, metallic=0.2)
M['bcCopperLight'] = material('bcCopperLight', '#86bba7', 0.45, metallic=0.2)
M['bcRoof'] = banded(material('bcRoof', '#6e8d84', 0.55, vary='#62807a', vary_scale=12, metallic=0.15), 'Z', 230.0, 0.2)
M['bcGrass'] = material('bcGrass', '#7aab48', 0.85, vary='#6a9b3f', vary_scale=8, bump=0.15, bump_scale=300)
M['bcRiver'] = material('bcRiver', '#3f7d93', 0.06, vary='#4a8aa0', vary_scale=3, coat=0.7, bump=0.06, bump_scale=40)
M['bcPave'] = material('bcPave', '#d9cfbb', 0.75, vary='#cdc2ac', vary_scale=30, bump=0.12, bump_scale=300)
M['bcRoad'] = material('bcRoad', '#77736c', 0.8, vary='#6d6962', vary_scale=40)
M['bcRail'] = material('bcRail', '#4d4a45', 0.4, metallic=0.6)
M['bcPath'] = material('bcPath', '#cbbd9d', 0.9, vary='#bfb08f', vary_scale=40, bump=0.2, bump_scale=400)
M['bcHull'] = material('bcHull', '#f3f3ef', 0.5)
M['bcStripe'] = material('bcStripe', '#2f5d8c', 0.5)
M['bcTram'] = material('bcTram', '#f1c12e', 0.45)
M['bcTramRoof'] = material('bcTramRoof', '#8d8f8c', 0.6)

S = 0.0135              # metres to the tile's units
CX0, CY0 = 0.0, -8.0
RC = (PLINTH_R - 0.006) / S
TOP, QUAY, BZ, WALL = 32.0, 2.4, 9.0, 11.0                     # the hilltop, the quay, the bazaar's terrace, the terrace wall's drop
RIVER = -79.5                                                     # the quay's edge


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


# ------------------------------------------------------------------ the hill: the flat top, the Danube side in steps
def plateau(x, y):
    """Signed distance (m) from the hilltop's edge, a rounded box: negative inside."""
    qx, qy = abs(x) - 74.0, abs(y - 22.0) - 38.0
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - 8.0


def front(x, y):
    """The Danube side from the river up: the quay, the bazaar's terrace, the garden's slope, the terrace wall."""
    wb = smoothstep(57.0, 49.0, abs(x))                           # 1 behind the bazaar
    if y < RIVER:
        return 0.0
    if y < -62.0:
        return QUAY
    foot = QUAY + (BZ - QUAY) * wb
    up = TOP - WALL
    if y < -60.5:
        return QUAY + (foot - QUAY) * (y + 62.0) / 1.5
    start = -62.0 + 7.5 * wb
    if y < start:
        return foot
    if y < -26.2:
        t = smoothstep(start, -26.2, y)
        return foot + (up - foot) * t + 1.2 * math.sin(math.pi * t) * noise.noise(Vector((x * 0.05, y * 0.05, 1.3)))
    if y < -24.6:
        return up + WALL * (y + 26.2) / 1.6
    return TOP


def H0(x, y):
    d = plateau(x, y)
    hill = TOP * smoothstep(30.0, 0.0, d)
    if d > 0.0:
        hill += smoothstep(0.0, 8.0, d) * smoothstep(34.0, 20.0, d) * (2.2 * noise.noise(Vector((x * 0.04, y * 0.04, 0.4))) + 0.7 * noise.noise(Vector((x * 0.13, y * 0.13, 2.0))))
    if RIVER <= y < -50.0:
        hill = max(hill, QUAY)
    wf = smoothstep(82.0, 74.0, abs(x)) * smoothstep(10.0, 0.0, y)
    return max(0.0, hill * (1.0 - wf) + front(x, y) * wf)


def H(x, y):
    return H0(x, y) * (1.0 - smoothstep(1.30, 1.49, rad(x, y) * S))


def Hs(xs, ys):
    return H(xs / S + CX0, ys / S + CY0) * S


GRASS, WATER, PAVE = 0, 1, 2


def pick(z, nz, xs, ys):
    x, y, zm = xs / S + CX0, ys / S + CY0, z / S
    if y < RIVER + 0.3 and zm < 0.4:
        return WATER
    if zm < QUAY + 0.3 and RIVER - 0.3 < y < -60.0 and nz > 0.8:
        return PAVE
    if abs(zm - BZ) < 0.3 and -61.0 < y < -54.0 and abs(x) < 50.0 and nz > 0.9:
        return PAVE
    if zm > TOP - 0.3 and nz > 0.9 and abs(x) < 76.0 and y < 54.0:
        return PAVE
    return GRASS


land = ground_tile(Hs, [M['bcGrass'], M['bcRiver'], M['bcPave']], pick, rings=320, segs=960)    # the hill, the Danube and the rim one piece
BEFORE = set(bpy.data.objects)
WALLS, STONE, RUST, TRIM, TRUNKS = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
WIN, DARK = [], []


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def box(bm, x0, y0, x1, y1, z0, z1):
    prism(bm, [(min(x0, x1), min(y0, y1)), (max(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)), (min(x0, x1), max(y0, y1))], z0, z1)


def rbox(bm, x, y, ang, sx, sy, z0, z1):
    c = P(x, y, (z0 + z1) / 2)
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((sx * S, sy * S, (z1 - z0) * S, 1.0)))


def win(x, y, z, w, h, nrm, shape='rect'):
    q = P(x, y, z)
    WIN.append((q.x, q.y, q.z, w * S, h * S, nrm, shape))


def dark(x, y, z, w, h, nrm, shape='round'):
    q = P(x, y, z)
    DARK.append((q.x, q.y, q.z, w * S, h * S, nrm, shape))


def balustrade(x0, y0, x1, y1, z, h=1.1, step=0.8):
    L = math.hypot(x1 - x0, y1 - y0)
    ang = math.atan2(y1 - y0, x1 - x0)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    rbox(TRIM, mx, my, ang, L, 0.55, z, z + 0.25)
    rbox(TRIM, mx, my, ang, L, 0.6, z + h - 0.2, z + h)
    n = max(1, int(L / step))
    for k in range(n):
        t = (k + 0.5) / n
        rbox(TRIM, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, ang, 0.28, 0.28, z + 0.25, z + h - 0.2)


def ground_min(x0, y0, x1, y1):
    return min(H(x, y) for x in (x0, (x0 + x1) / 2, x1) for y in (y0, (y0 + y1) / 2, y1))


# ------------------------------------------------------------------ the palace: its blocks, storeys and cornices
BLOCKS = [  # x0, y0, x1, y1, height over the hilltop
    (-60.0, -16.0, 60.0, 0.0, 21.0),                              # the Danube wing
    (-70.0, -19.0, -58.0, 2.0, 24.0), (58.0, -19.0, 70.0, 2.0, 24.0),   # the corner pavilions
    (-17.0, -22.0, 17.0, -1.0, 25.0),                             # the centre under the dome
    (-68.0, 1.0, -56.0, 52.0, 21.0), (56.0, 1.0, 68.0, 52.0, 21.0),     # the wings round the courtyard
    (-57.0, 40.0, 57.0, 51.0, 21.0),                              # the west wing
    (-57.0, 18.0, 57.0, 28.0, 19.0),                              # the wing between the courtyards
]
for k, (x0, y0, x1, y1, h) in enumerate(BLOCKS):
    box(STONE, x0, y0, x1, y1, TOP - 4.0, TOP + h)
    box(RUST, x0 - 0.2, y0 - 0.2, x1 + 0.2, y1 + 0.2, TOP - 4.0, TOP + 6.0)
    e = 0.04 * k                                                  # never two cornices at one height
    box(TRIM, x0 - 0.35, y0 - 0.35, x1 + 0.35, y1 + 0.35, TOP + 6.0 + e, TOP + 6.4 + e)
    box(TRIM, x0 - 0.5, y0 - 0.5, x1 + 0.5, y1 + 0.5, TOP + h - 2.6 + e, TOP + h - 2.0 + e)

# the roofs: low copper hips on the wings, steep ones on the pavilions
hip_roof('wingRoof', M['bcRoof'], P(0, -8.0, 0).x, P(0, -8.0, 0).y, G + (TOP + 21.0) * S, 118.0 * S, 14.0 * S, 4.5 * S, over=0.0)
for s in (-1, 1):
    hip_roof(f'pavilionRoof{s}', M['bcRoof'], P(s * 64.0, 0, 0).x, P(0, -8.5, 0).y, G + (TOP + 24.0) * S, 12.4 * S, 21.4 * S, 8.0 * S, over=0.0)
    hip_roof(f'sideRoof{s}', M['bcRoof'], P(s * 62.0, 0, 0).x, P(0, 27.0, 0).y, G + (TOP + 21.0) * S, 11.0 * S, 47.0 * S, 4.5 * S, over=0.0)
hip_roof('innerRoof', M['bcRoof'], P(0, 0, 0).x, P(0, 23.0, 0).y, G + (TOP + 19.0) * S, 111.0 * S, 9.0 * S, 3.5 * S, over=0.0)
hip_roof('westRoof', M['bcRoof'], P(0, 0, 0).x, P(0, 45.5, 0).y, G + (TOP + 21.0) * S, 112.0 * S, 10.0 * S, 4.0 * S, over=0.0)
balustrade(-58.0, -15.8, -17.0, -15.8, TOP + 21.0)
balustrade(17.0, -15.8, 58.0, -15.8, TOP + 21.0)
balustrade(-17.0, -21.8, 17.0, -21.8, TOP + 25.0)
for s in (-1, 1):
    balustrade(s * 16.8, -21.8, s * 16.8, -1.2, TOP + 25.0)

# the windows: the Danube wing, the pavilions, the wings' outer sides; pilasters between the bays
BAYS = [x for k in range(11) for x in (19.8 + 3.6 * k, -(19.8 + 3.6 * k))]
for x in BAYS:
    win(x, -16.2, TOP + 1.6, 1.4, 2.4, (0, -1))
    win(x, -16.0, TOP + 7.4, 1.6, 3.8, (0, -1), 'round')
    win(x, -16.0, TOP + 13.2, 1.5, 3.0, (0, -1))
    win(x, -16.0, TOP + 19.4, 1.2, 1.2, (0, -1))
for k in range(12):
    for s in (-1, 1):
        x = s * (18.0 + 3.6 * k)
        box(TRIM, x - 0.3, -16.25, x + 0.3, -16.0, TOP + 6.4, TOP + 18.4)
for s in (-1, 1):
    for x in (60.8, 64.0, 67.2):
        win(s * x, -19.2, TOP + 1.6, 1.4, 2.4, (0, -1))
        win(s * x, -19.0, TOP + 7.4, 1.6, 3.8, (0, -1), 'round')
        win(s * x, -19.0, TOP + 13.2, 1.5, 3.0, (0, -1))
        win(s * x, -19.0, TOP + 17.4, 1.4, 2.6, (0, -1))
        win(s * x, -19.0, TOP + 22.3, 1.2, 1.0, (0, -1))
    for y in (-15.5, -8.5, -1.5):
        win(s * 70.2, y, TOP + 1.6, 1.4, 2.4, (s, 0))
        win(s * 70.0, y, TOP + 7.4, 1.6, 3.8, (s, 0), 'round')
        win(s * 70.0, y, TOP + 13.2, 1.5, 3.0, (s, 0))
        win(s * 70.0, y, TOP + 17.4, 1.4, 2.6, (s, 0))
    for k in range(11):
        y = 5.0 + 4.4 * k
        win(s * 68.2, y, TOP + 1.6, 1.4, 2.4, (s, 0))
        win(s * 68.0, y, TOP + 7.4, 1.6, 3.8, (s, 0), 'round')
        win(s * 68.0, y, TOP + 13.2, 1.5, 3.0, (s, 0))
        win(s * 68.0, y, TOP + 19.4, 1.2, 1.2, (s, 0))

# the centre: paired giant columns, the entablature, its doors and windows
CY_F = -22.0
for s in (-1, 1):
    for xa, xb in ((3.2, 4.6), (11.8, 13.2)):
        box(TRIM, s * xa - 0.9, CY_F - 2.0, s * xb + 0.9, CY_F, TOP + 6.0, TOP + 7.0)   # the pedestal under each pair
        for x in (xa, xb):
            q = P(s * x, CY_F - 1.0, TOP + 7.0)
            column(f'centreColumn{s}{x}', M['bcTrim'], q.x, q.y, q.z, 13.4 * S, 0.6 * S, segs=16)
box(TRIM, -17.5, CY_F - 2.4, 17.5, CY_F, TOP + 20.4, TOP + 22.4)
for x in (0.0, 8.2, -8.2):
    win(x, CY_F, TOP + 8.0, 2.2, 5.0, (0, -1), 'round')
    win(x, CY_F, TOP + 14.6, 2.0, 3.4, (0, -1))
    win(x, CY_F, TOP + 23.2, 1.4, 1.2, (0, -1))
dark(0.0, CY_F - 0.2, TOP, 3.0, 5.0, (0, -1))
for x in (8.2, -8.2):
    win(x, CY_F - 0.2, TOP + 1.6, 1.6, 2.6, (0, -1))

# ------------------------------------------------------------------ the dome: its drum of columns, the copper dome, the lantern
DX, DY, DK = 0.0, -10.5, 1.15


def dz(z):
    return TOP + 24.6 + (z - 24.6) * DK


cylinder('drum', M['bcStone'], 10.0 * DK * S, (dz(34.0) - TOP - 16.0) * S, P(DX, DY, TOP + 16.0), segs=72)
cylinder('drumPlinth', M['bcTrim'], 11.4 * DK * S, 0.6 * DK * S, P(DX, DY, dz(24.6)), segs=72)
cylinder('drumCornice', M['bcTrim'], 11.4 * DK * S, 1.2 * DK * S, P(DX, DY, dz(33.0)), segs=72)
cylinder('drumAttic', M['bcStone'], 10.4 * DK * S, 1.8 * DK * S, P(DX, DY, dz(34.2)), segs=72)
for k in range(16):
    a = 2 * math.pi * k / 16
    q = P(DX + 10.75 * DK * math.cos(a), DY + 10.75 * DK * math.sin(a), dz(25.2))
    column(f'drumColumn{k}', M['bcTrim'], q.x, q.y, q.z, 7.8 * DK * S, 0.42 * DK * S, segs=12)
    b = a + math.pi / 16
    win(DX + 10.0 * DK * math.cos(b), DY + 10.0 * DK * math.sin(b), dz(26.8), 1.5 * DK, 4.2 * DK, (math.cos(b), math.sin(b)), 'round')
DOME = [(10.6, 0.0), (10.6, 0.5), (10.1, 0.6), (10.0, 2.5), (9.4, 5.6), (8.2, 8.6), (6.4, 11.2), (4.2, 13.0), (2.8, 13.8), (0.0, 14.0)]
DOME = [(r * DK, z * DK) for r, z in DOME]
D0 = dz(36.0)
lathe('dome', M['bcCopper'], [(r * S, z * S) for r, z in DOME], P(DX, DY, D0), segs=96, smooth=True)
for k in range(16):
    a = 2 * math.pi * k / 16
    for (r0, z0), (r1, z1) in zip(DOME[3:8], DOME[4:9]):
        bar(f'rib{k}', M['bcCopperLight'], P(DX + (r0 + 0.15) * math.cos(a), DY + (r0 + 0.15) * math.sin(a), D0 + z0),
            P(DX + (r1 + 0.15) * math.cos(a), DY + (r1 + 0.15) * math.sin(a), D0 + z1), 0.45 * S)
for k in range(8):                                                # the little round windows low on the dome
    a = 2 * math.pi * (k + 0.5) / 8
    win(DX + 9.75 * DK * math.cos(a), DY + 9.75 * DK * math.sin(a), dz(39.2), 1.3 * DK, 1.6 * DK, (math.cos(a), math.sin(a)), 'round')
cylinder('lantern', M['bcStone'], 2.4 * DK * S, 5.0 * DK * S, P(DX, DY, dz(49.5)), segs=32)
for k in range(8):
    a = 2 * math.pi * k / 8
    q = P(DX + 2.75 * DK * math.cos(a), DY + 2.75 * DK * math.sin(a), dz(50.0))
    column(f'lanternColumn{k}', M['bcTrim'], q.x, q.y, q.z, 4.2 * DK * S, 0.2 * DK * S, segs=8)
cylinder('lanternCornice', M['bcTrim'], 3.1 * DK * S, 0.6 * DK * S, P(DX, DY, dz(54.4)), segs=32)
lathe('lanternCap', M['bcCopper'], [(r * DK * S, z * DK * S) for r, z in ((3.0, 0.0), (2.8, 0.6), (2.2, 1.6), (1.2, 2.4), (0.4, 2.8), (0.0, 2.9))], P(DX, DY, dz(55.0)), segs=32, smooth=True)
lathe('finial', M['gold'], [(r * DK * S, z * DK * S) for r, z in ((0.0, 0.0), (0.35, 0.2), (0.55, 0.8), (0.35, 1.4), (0.12, 1.6), (0.12, 2.6), (0.0, 4.2))], P(DX, DY, dz(57.7)), segs=16, smooth=True)

# ------------------------------------------------------------------ the terrace wall, its buttresses and the gates from the garden
UP = TOP - WALL
box(WALLS, -76.0, -26.6, 76.0, -24.2, UP - 2.0, TOP + 0.3)
box(TRIM, -76.3, -26.9, 76.3, -24.0, TOP + 0.3, TOP + 0.7)
balustrade(-76.0, -26.3, 76.0, -26.3, TOP + 0.7)
for k in range(19):
    x = -72.0 + 8.0 * k
    if abs(abs(x) - 42.0) < 3.0:
        continue
    box(WALLS, x - 0.8, -27.6, x + 0.8, -26.5, UP - 2.0, TOP - 1.0)
for s in (-1, 1):
    g0 = ground_min(s * 76.0, -27.0, s * 82.0, -20.0)
    box(WALLS, min(s * 76.0, s * 82.0), -27.4, max(s * 76.0, s * 82.0), -20.0, g0 - 2.0, TOP + 0.3)
    box(TRIM, min(s * 75.8, s * 82.2), -27.7, max(s * 75.8, s * 82.2), -19.8, TOP + 0.3, TOP + 0.7)
    dark(s * 42.0, -26.6, UP + 0.1, 2.6, 3.6, (0, -1))

# ------------------------------------------------------------------ Ybl's Castle Garden Bazaar at the hill's foot
box(STONE, -48.0, -62.4, 48.0, -60.0, QUAY - 0.6, BZ - 0.4)
box(TRIM, -48.3, -62.7, 48.3, -59.8, BZ - 0.4, BZ + 0.2)
balustrade(-47.5, -62.1, 47.5, -62.1, BZ + 0.2)
for k in range(24):
    x = -46.0 + 4.0 * k
    dark(x, -62.4, QUAY + 0.1, 2.8, 5.0, (0, -1))
    if k < 23:
        box(TRIM, x + 1.7, -62.65, x + 2.3, -62.4, QUAY, BZ - 0.4)
for s in (-1, 1):
    x0, x1 = min(s * 47.0, s * 57.0), max(s * 47.0, s * 57.0)
    box(STONE, x0, -64.5, x1, -53.0, QUAY - 0.6, BZ + 8.5)
    box(RUST, x0 - 0.2, -64.7, x1 + 0.2, -52.8, QUAY - 0.6, BZ)
    box(TRIM, x0 - 0.4, -64.9, x1 + 0.4, -52.6, BZ + 7.6, BZ + 8.1)
    hip_roof(f'bazaarRoof{s}', M['bcRoof'], P(s * 52.0, 0, 0).x, P(0, -58.75, 0).y, G + (BZ + 8.5) * S, 10.4 * S, 11.9 * S, 4.0 * S, over=0.2 * S)
    for x in (49.5, 52.0, 54.5):
        dark(s * x, -64.7, QUAY + 0.1, 1.8, 4.0, (0, -1))
        win(s * x, -64.5, BZ + 1.6, 1.4, 3.0, (0, -1), 'round')
        win(s * x, -64.5, BZ + 5.4, 1.3, 1.6, (0, -1))

# ------------------------------------------------------------------ the garden's paths up the slope
def ribbon(name, pts, width, mat, lift=0.15):
    bm = bmesh.new()
    rows = []
    for i, (x, y) in enumerate(pts):
        (ax, ay), (bx, by) = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        L = math.hypot(bx - ax, by - ay)
        nx, ny = -(by - ay) / L, (bx - ax) / L
        rows.append([bm.verts.new(P(x + s * nx * width / 2, y + s * ny * width / 2, H(x + s * nx * width / 2, y + s * ny * width / 2) + lift)) for s in (-1, 1)])
    for a, b in zip(rows, rows[1:]):
        bm.faces.new((a[0], b[0], b[1], a[1]))
    return finish(name, bm, mat, smooth_sides=False)


def polyline(ctrl, step=1.0):
    out = []
    for (x0, y0), (x1, y1) in zip(ctrl, ctrl[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        out += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n)]
    return out + [ctrl[-1]]


PATHS = []
for s in (-1, 1):
    pts = polyline([(s * 40.0, -56.0), (s * 14.0, -50.0), (s * 40.0, -44.0), (s * 16.0, -38.0), (s * 42.0, -31.5), (s * 42.0, -27.0)])
    ribbon(f'gardenPath{s}', pts, 2.6, M['bcPath'])
    PATHS += pts

# ------------------------------------------------------------------ the embankment: the road, the tram, the quay wall
def along(y, edge):
    xr = math.sqrt(max(0.0, (RC - edge) ** 2 - (y - CY0) ** 2))
    return polyline([(-xr, y), (xr, y)], 1.5)


ribbon('road', along(-73.7, 5.0), 7.8, M['bcRoad'], lift=0.12)
for k, y in enumerate((-74.9, -73.5, -72.4, -71.0)):
    ribbon(f'rail{k}', along(y, 4.0), 0.18, M['bcRail'], lift=0.2)
RAIL = bmesh.new()
x = -95.0
while x < 95.0:                                                   # the quay wall, following the ground down at the ends
    if rad(x, RIVER) < RC - 5.0 and rad(x + 4.0, RIVER) < RC - 5.0:
        box(WALLS, x, -80.4, x + 4.0, -79.0, -0.3, max(0.2, H(x + 2.0, -78.5)) + 0.2)
    x += 4.0
TX = -26.0                                                        # the yellow tram on the line by the river
for k, (x0, x1) in enumerate(((TX, TX + 12.5), (TX + 13.0, TX + 25.5))):
    box(RAIL, x0 + 1.0, -74.3, x1 - 1.0, -72.3, QUAY + 0.2, QUAY + 0.8)
    b = bmesh.new()
    bmesh.ops.create_cube(b, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, -73.3, QUAY + 2.2)) @ Matrix.Diagonal(((x1 - x0) * S, 2.5 * S, 3.0 * S, 1.0)))
    finish(f'tram{k}', b, M['bcTram'], bevel=0.25 * S, smooth_sides=False)
    b = bmesh.new()
    bmesh.ops.create_cube(b, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, -73.3, QUAY + 3.85)) @ Matrix.Diagonal(((x1 - x0 - 0.6) * S, 2.2 * S, 0.3 * S, 1.0)))
    finish(f'tramRoof{k}', b, M['bcTramRoof'], smooth_sides=False)
    for xx in range(int(x0) + 1, int(x1) - 1, 2):
        win(xx + 0.5, -74.56, QUAY + 2.2, 1.5, 1.2, (0, -1))
bar('pantograph', M['bcRail'], P(TX + 6.0, -73.3, QUAY + 4.0), P(TX + 7.4, -73.3, QUAY + 5.4), 0.12 * S)
bar('pantograph2', M['bcRail'], P(TX + 7.4, -73.3, QUAY + 5.4), P(TX + 6.2, -73.3, QUAY + 5.9), 0.12 * S)

# ------------------------------------------------------------------ boats on the Danube
for k, (bx, by, L) in enumerate(((-30.0, -90.0, 28.0), (30.0, -97.0, 24.0))):
    hb, cb, top = bmesh.new(), bmesh.new(), bmesh.new()
    hull = [(bx - L / 2, by - 3.0), (bx + L / 2 - 4.0, by - 3.0), (bx + L / 2, by), (bx + L / 2 - 4.0, by + 3.0), (bx - L / 2, by + 3.0)]
    prism(hb, hull, -0.6, 1.5)
    finish(f'boatHull{k}', hb, M['bcHull'], smooth_sides=False)
    box(cb, bx - L / 2 - 0.05, by - 3.05, bx + L / 2 - 4.0, by + 3.05, 0.5, 0.9)
    finish(f'boatStripe{k}', cb, M['bcStripe'], smooth_sides=False)
    box(top, bx - L / 2 + 2.0, by - 2.4, bx + L / 2 - 6.0, by + 2.4, 1.5, 4.0)
    finish(f'boatCabin{k}', top, M['bcHull'], smooth_sides=False)
    box(TRIM, bx - L / 2 + 1.5, by - 2.6, bx + L / 2 - 5.5, by + 2.6, 4.0, 4.3)
    for xx in range(int(bx - L / 2 + 3), int(bx + L / 2 - 6), 2):
        win(xx + 0.5, by - 2.4, 2.2, 1.4, 1.2, (0, -1))
        win(xx + 0.5, by + 2.4, 2.2, 1.4, 1.2, (0, 1))

# ------------------------------------------------------------------ trees on the slope, the plateau's ends and the quay; visitors
LEAF, LEAF2 = [], []
SPOTS = []


def tree_at(x, y, h):
    g = H(x, y)
    q0, q1 = P(x, y, g - 0.5), P(x, y, g + h * 0.6)
    bmesh.ops.create_cone(TRUNKS, cap_ends=True, segments=6, radius1=0.4 * S, radius2=0.3 * S, depth=(q1.z - q0.z),
                          matrix=Matrix.Translation((q0.x, q0.y, (q0.z + q1.z) / 2)))
    target = LEAF if rng.random() < 0.65 else LEAF2
    for j in range(4):
        q = P(x + rng.uniform(-1.7, 1.7), y + rng.uniform(-1.7, 1.7), g + h * rng.uniform(0.7, 1.0))
        target.append((q.to_tuple(), rng.uniform(1.7, 2.5) * S, 0.85))


def clear(x, y):
    if rad(x, y) > RC - 6.0 or any(math.hypot(x - a, y - b) < 5.5 for a, b in SPOTS):
        return False
    if min(math.hypot(x - a, y - b) for a, b in PATHS) < 3.6:
        return False
    if -66.0 < y < -50.0 and abs(x) < 60.0:                        # the bazaar and its terrace
        return False
    if -30.0 < y < 54.0 and abs(x) < 73.0:                         # the terrace and the palace
        return False
    if y < -66.0:
        return False
    return H(x, y) > QUAY + 0.5


for _ in range(5000):
    x, y = rng.uniform(-RC, RC) + CX0, rng.uniform(-RC, RC) + CY0
    if not clear(x, y):
        continue
    if abs(x) < 10.0 and y < -30.0:                                 # the view of the centre kept open
        continue
    SPOTS.append((x, y))
    tree_at(x, y, rng.uniform(6.0, 9.5))
    if len(SPOTS) >= 80:
        break
for x in (-86.0, -78.0, -70.0, -62.0, 62.0, 70.0, 78.0, 86.0):       # the quay's plane trees beyond the bazaar
    if rad(x, -67.5) < RC - 5.0:
        tree_at(x, -67.5, rng.uniform(8.0, 10.0))
blob_cloud('leaves', M['leaf'], LEAF, subdivisions=2)
blob_cloud('leavesDark', M['leafDark'], LEAF2, subdivisions=2)

SC = 1.75 * S / 0.075 * 1.5
WHERE = [(rng.uniform(-70.0, 70.0), rng.uniform(-23.4, -17.5), TOP) for _ in range(12)]
WHERE += [(rng.uniform(-60.0, 60.0), rng.uniform(-79.0, -78.0), QUAY) for _ in range(6)]
WHERE += [(rng.uniform(-60.0, 60.0), rng.uniform(-69.2, -63.2), QUAY) for _ in range(6)]
WHERE += [(rng.uniform(-44.0, 44.0), rng.uniform(-59.8, -55.5), BZ) for _ in range(5)]
WHERE += [(a + rng.uniform(-0.6, 0.6), b + rng.uniform(-0.6, 0.6), None) for a, b in rng.sample(PATHS, 6)]
for k, (x, y, z) in enumerate(WHERE):
    zz = H(x, y) if z is None else z
    q = P(x, y, zz + 0.15)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)

finish('walls', WALLS, M['bcWall'], smooth_sides=False)
finish('stone', STONE, M['bcStone'], smooth_sides=False)
finish('rustic', RUST, M['bcRustic'], smooth_sides=False)
finish('trim', TRIM, M['bcTrim'], smooth_sides=False)
finish('trunks', TRUNKS, M['trunk'], smooth_sides=False)
finish('bogies', RAIL, M['bcRail'], smooth_sides=False)
glazed('windows', WIN, M['bcTrim'], depth=0.4 * S)
windows('openings', M['shadow'], DARK, depth=0.5 * S)

R = Matrix.Rotation(math.radians(-16.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('buda-castle')
