# Hwaseong Fortress in Suwon in the high-quality look (hq.py, parts.py), laid out in metres: Janganmun,
# the great north gate, on its granite base pierced by the arched passage, with the two-storey gate
# pavilion on it: dark red-brown pillars, beams and brackets painted in dancheong greens with touches of
# ochre, the lattice of the upper storey, the skirt roof and the hipped-and-gabled roof of dark tiles. In front the half-round ongseong of grey
# brick on its granite footing with its own arched gate; on either side the two jeokdae guard platforms;
# and the walls running away, their faces of granite blocks and on top the grey brick parapets with their
# gun holes, crenels and tiled caps, on a deep plinth course, the grassed rampart behind them; a little
# pavilion on each jeokdae. The paved plaza before the gate and the road through it, a stone path along
# the walls' foot, a cluster of hanok houses on either side outside the walls, Korean red pines in groups
# on the rampart and the lawns, and people. Turned a little towards the
# camera.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P hwaseong.py -- hwaseong-1024.png 1024 hwaseong.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import window_outline

setup(base=False)
rng = random.Random(1796)
PL = Plan(0.045, origin=(0.0, -5.0))
S = PL.S

def dressed(name, base, mortar, vary, w, h, squash=0.72):
    """Big dressed blocks in rough courses: ashlar with its joints near the stone's colour, the blocks
    shortened on every third course and the courses set off unevenly, so they read as granite, not brick."""
    mat = ashlar(name, base, mortar, vary, w, h, S, rough=0.88)
    for node in mat.node_tree.nodes:
        if node.bl_idname == 'ShaderNodeTexBrick':
            node.offset, node.offset_frequency = 0.37, 2
            node.squash, node.squash_frequency = squash, 3
            node.inputs['Color2'].default_value = (0.95, 0.94, 0.93, 1)
    return cavity(mat, 0.03, 0.5)


M['hwGranite'] = dressed('hwGranite', '#bdb8ad', '#b2ada2', '#b0aba0', 2.4, 0.9)
M['hwPlinth'] = dressed('hwPlinth', '#aca79c', '#a29d93', '#a39e94', 2.9, 1.15, squash=0.8)
M['hwAshlar'] = dressed('hwAshlar', '#c2bdb2', '#b8b3a8', '#b9b4a9', 2.6, 0.95)
M['hwBrick'] = cavity(ashlar('hwBrick', '#6d7174', '#8f9293', '#666a6d', 0.9, 0.32, S, rough=0.85), 0.02, 0.5)
M['hwTile'] = material('hwTile', '#474b50', 0.6, vary='#3f4348', vary_scale=40, bump=0.1, bump_scale=200)
M['hwPillar'] = material('hwPillar', '#6b3c2f', 0.65, vary='#60362a', vary_scale=40)
M['hwGreen'] = material('hwGreen', '#3f806e', 0.6, vary='#4a8d7b', vary_scale=40)
M['hwBlue'] = material('hwBlue', '#2f6e78', 0.6, vary='#3a7b84', vary_scale=40)
M['hwOchre'] = material('hwOchre', '#c9a052', 0.6)
M['hwTimber'] = material('hwTimber', '#5c4030', 0.7, vary='#523829', vary_scale=30)
M['hwLattice'] = material('hwLattice', '#c49d68', 0.7, vary='#8a6640', vary_scale=220)
M['hwShade'] = material('hwShade', '#2c2824', 0.9)
M['hwWhite'] = material('hwWhite', '#e9e6df', 0.6)
M['hwLawn'] = material('hwLawn', '#6c9a45', 0.9, vary='#5f8c3c', vary_scale=10, bump=0.35, bump_scale=300)
M['hwRampart'] = material('hwRampart', '#5c8a3a', 0.9, vary='#679646', vary_scale=8, bump=0.4, bump_scale=300)
M['hwFlags'] = cavity(rubble('hwFlags', '#bcb6a9', '#989285', 0.9, 0.9, S, vary='#b0aa9d', joint=0.05), 0.02, 0.6)
M['hwRoad'] = material('hwRoad', '#8f8b85', 0.85, vary='#85817b', vary_scale=40, bump=0.15, bump_scale=300)
M['hwPath'] = cavity(rubble('hwPath', '#a9a397', '#88827a', 0.8, 0.6, S, vary='#9e988c', joint=0.06), 0.02, 0.6)
M['hwPlaza'] = cavity(rubble('hwPlaza', '#c6c0b3', '#a29c90', 1.2, 1.2, S, vary='#bbb5a8', joint=0.04), 0.02, 0.6)
M['hwKerb'] = material('hwKerb', '#8d887f', 0.85, vary='#837e75', vary_scale=30)
M['hwSoil'] = material('hwSoil', '#5e4a36', 0.95, vary='#6a543e', vary_scale=12, bump=0.4, bump_scale=120)
M['hwRock'] = cavity(banded(material('hwRock', '#a29d93', 0.9, vary='#aea99f', vary_scale=8, bump=0.5, bump_scale=70), 'Z', 0.314 / 0.006, strength=0.3), 0.03, 0.5)
M['hwRock2'] = banded(material('hwRock2', '#8a857c', 0.92, vary='#958f86', vary_scale=10, bump=0.4, bump_scale=90), 'Z', 0.314 / 0.005, strength=0.25)
M['hwPine'] = material('hwPine', '#33603a', 0.85, vary='#3f6d43', vary_scale=14, bump=0.3, bump_scale=90)
M['hwPineTrunk'] = material('hwPineTrunk', '#7a4a34', 0.8, vary='#6b4030', vary_scale=30)

WALL_H = 5.5                                  # the walls' walk over the ground outside
W = [(-60.0, 6.0), (-26.0, 1.0), (-12.0, 0.0), (12.0, 0.0), (26.0, 1.0), (60.0, 7.0)]     # the walls' middle line, west to east
OC, R_OUT, R_IN = (0.0, -6.0), 16.0, 12.8     # the ongseong's middle and radii
TOP2 = WALL_H + 0.1                           # the walks of the ongseong and the jeokdae, a step over the walls'
WALL_END = 0.10                               # the walls, their plinth and the path in front end this far inside the rim


def seg_normals(pts):
    out = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        out.append(((by - ay) / L, -(bx - ax) / L))       # to the front, outside the fortress
    return out


WN = seg_normals(W)


def offset_line(pts, d):
    """The line `d` metres to the front of an open line (behind it when d < 0), its corners mitred."""
    out = []
    for i, (x, y) in enumerate(pts):
        if i == 0 or i == len(pts) - 1:
            nx, ny = WN[0] if i == 0 else WN[-1]
        else:
            (ax, ay), (bx, by) = WN[i - 1], WN[i]
            mx, my = ax + bx, ay + by
            L = math.hypot(mx, my)
            k = 1.0 / ((mx * ax + my * ay) / L)
            nx, ny = mx / L * k, my / L * k
        out.append((x + nx * d, y + ny * d))
    return out


OUTER, INNER = offset_line(W, 2.0), offset_line(W, -2.0)


def wall_s(X, Y):
    """How far behind the walls' middle line a point is (metres; negative outside the fortress)."""
    best, sign = 1e9, 1.0
    for ((ax, ay), (bx, by)), (nx, ny) in zip(zip(W, W[1:]), WN):
        L2 = (bx - ax) ** 2 + (by - ay) ** 2
        t = max(0.0, min(1.0, ((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / L2))
        fx, fy = ax + t * (bx - ax), ay + t * (by - ay)
        d = math.hypot(X - fx, Y - fy)
        if d < best:
            best, sign = d, (-1.0 if (X - fx) * nx + (Y - fy) * ny > 0 else 1.0)
    return best * sign


# ------------------------------------------------------------------ the ground: lawns outside, the grassed rampart inside, the paved ways through the gates
def gh(X, Y):
    s = wall_s(X, Y)
    if s <= 2.0:
        return 0.0
    t = max(0.0, min(1.0, ((PLINTH_R - 0.01) / S - PL.r(X, Y)) / 8.0))   # the rampart comes down over the last 8 m, to the rim's level
    return WALL_H * max(0.0, 1.0 - (s - 2.0) / 12.0) * max(0.0, min(1.0, (abs(X) - 12.5) / 6.0)) * t * t * (3 - 2 * t)


NAMES = ['hwLawn', 'hwRampart', 'hwFlags', 'hwRoad', 'hwPath', 'hwSoil', 'hwRock', 'hwRock2', 'hwPlaza', 'hwKerb']
LAWN, RAMPART, FLAGS, ROAD, PATH, SOIL, ROCK, ROCK2, PLAZA, KERB = range(len(NAMES))
PLAZA_X, PLAZA_Y = 14.0, -34.0                # the plaza before the gate: its half-width and its front


HANOK = [(sx * x, y, w, d) for sx in (-1.0, 1.0) for x, y, w, d in ((24.5, -13.8, 7.5, 4.2), (21.0, -20.8, 6.5, 4.2), (16.5, -27.6, 4.6, 3.6))]


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if math.hypot(X - OC[0], Y - OC[1]) < R_IN + 0.1 and Y < -1.0:
        return FLAGS
    if abs(X) < 3.5 and (Y < PLAZA_Y or Y > 5.5):
        return ROAD
    if abs(X) < PLAZA_X + 0.6 and PLAZA_Y - 0.6 < Y < -12.0:
        return PLAZA if abs(X) < PLAZA_X and Y > PLAZA_Y else KERB
    if abs(X) < 13.5 and 5.5 < Y < 17.0:
        return FLAGS
    s = wall_s(X, Y)
    if s > 2.0 and gh(X, Y) > 0.12:
        return RAMPART
    if -4.6 < s < -1.8 and PL.r(X, Y) < (PLINTH_R - WALL_END) / S or any(abs(X - hx) < hw / 2 + 1.6 and abs(Y - hy) < hd / 2 + 1.6 for hx, hy, hw, hd in HANOK):
        return PATH
    return LAWN


def side(z, x, y):
    """The cut down the base's edge: the ground's cover, its soil, then beds of granite."""
    top = gh(*plan_of(x, y)) * S
    if z > top - 0.008:
        return pick(z, 1.0, x, y)
    if z > top - 0.024:
        return SOIL
    u = z + 0.01 * math.sin(math.atan2(y, x) * 3.0 + 2.0)
    return ROCK2 if math.sin(u * 95.0) + 0.5 * math.sin(u * 230.0 + 0.4) > 0.7 else ROCK


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M[n] for n in NAMES], pick, rings=360, segs=1000, side=side, side_rows=40)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def inside_tile(x, y, margin):
    return PL.r(x, y) < PL.reach - margin


# ------------------------------------------------------------------ the parapets: grey brick, gun holes, crenels and tiled caps
def parapet_piece(x, y, a, length, z, role='brick'):
    """One stretch of parapet about (x, y) along the angle a, its outward normal to the right of a."""
    if not inside_tile(x, y, length / 2 + 1.2):
        return
    K.turned_box(role, x, y, length, 0.8, z - 0.1, z + 1.6, a)
    K.turned_box('tile', x, y, length + 0.12, 1.02, z + 1.6, z + 1.74, a)
    K.turned_box('tile', x, y, length + 0.06, 0.34, z + 1.74, z + 1.88, a)
    nx, ny = math.sin(a), -math.cos(a)
    tx, ty = math.cos(a), math.sin(a)
    for u, zh in ((-length * 0.3, 0.35), (0.0, 0.95), (length * 0.3, 0.35)):
        K.opening('shade', x + tx * u + nx * 0.4, y + ty * u + ny * 0.4, z + zh, 0.3, 0.3, nx, ny, 'rect', 0.2)


def parapet_line(a, b, z, piece=3.6, gap=0.5, skip=None):
    """Parapet pieces along the outer edge from a to b (the outside to the right), crenels between."""
    (ax, ay), (bx, by) = a, b
    L = math.hypot(bx - ax, by - ay)
    ang = math.atan2(by - ay, bx - ax)
    nx, ny = math.sin(ang), -math.cos(ang)
    n = max(1, int(L / (piece + gap)))
    step = L / n
    for k in range(n):
        t = (k + 0.5) * step
        x, y = ax + (bx - ax) * t / L - nx * 0.4, ay + (by - ay) * t / L - ny * 0.4
        if skip is None or not skip(x, y):
            parapet_piece(x, y, ang, step - gap, z)


# ------------------------------------------------------------------ the walls and their parapets
def in_ongseong(x, y):
    return math.hypot(x - OC[0], y - OC[1]) < R_OUT + 0.6 and y < 1.0


def by_jeokdae(x, y):
    return 21.5 < abs(x) < 30.5


for i in range(len(W) - 1):
    if i == 2:
        continue                                                           # the gate's base stands there
    quad = [OUTER[i], OUTER[i + 1], INNER[i + 1], INNER[i]]
    K.clipped('granite', quad, -0.3, WALL_H, margin=WALL_END)             # ended inside the rim, plain grass running round in front
    K.clipped('plinth', offset_line(W, 2.5)[i:i + 2] + [OUTER[i + 1], OUTER[i]], -0.3, 1.2, margin=WALL_END)    # the plinth course
    parapet_line(OUTER[i], OUTER[i + 1], WALL_H, skip=lambda x, y: in_ongseong(x, y) or by_jeokdae(x, y) or abs(x) < 12.4)

# ------------------------------------------------------------------ the jeokdae guard platforms either side
for sx in (-1.0, 1.0):
    x0, x1 = sorted((sx * 22.0, sx * 30.0))
    K.box('granite', x0, -9.5, x1, 1.0, -0.3, TOP2)
    K.box('plinth', x0 - 0.5, -10.0, x1 + 0.5, -1.0, -0.3, 1.2)
    pts = [(x0, -1.6), (x0, -9.5), (x1, -9.5), (x1, -1.6)]
    for a, b in zip(pts, pts[1:]):
        parapet_line(a, b, TOP2, piece=2.6, gap=0.45)
    cx, cy = sx * 26.0, -4.6                                               # its little pavilion
    for dx in (-1.8, 1.8):
        for dy in (-1.8, 1.8):
            cylinder(f'jeokPost{sx:+.0f}{dx:+.0f}{dy:+.0f}', M['hwPillar'], 0.18 * S, 2.7 * S, PL.p(cx + dx, cy + dy, TOP2 - 0.1), segs=10)
    K.band('green', [(cx - 1.8, cy - 1.8), (cx + 1.8, cy - 1.8), (cx + 1.8, cy + 1.8), (cx - 1.8, cy + 1.8)], TOP2 + 2.0, TOP2 + 2.6, 0.25)
    K.band('blue', [(cx - 2.05, cy - 2.05), (cx + 2.05, cy - 2.05), (cx + 2.05, cy + 2.05), (cx - 2.05, cy + 2.05)], TOP2 + 2.35, TOP2 + 2.75, 0.35)
    K.east_roof(f'jeokRoof{sx:+.0f}', M['hwTile'], cx, cy, TOP2 + 2.7, 6.4, 6.4, 1.0, 2.3, 0.35, gable=0.6, gable_mat=M['hwGreen'], ridge_h=0.35, roll_r=0.1, roll_step=0.6)

# ------------------------------------------------------------------ the ongseong: grey brick on a granite footing, its arched gate
GATE_A0, GATE_A1 = math.radians(258.0), math.radians(282.0)
ANGLES = [math.radians(159.0 + 9.0 * k) for k in range(12)] + [math.radians(282.0 + 9.0 * k) for k in range(12)]


def ring_pt(a, r):
    return OC[0] + r * math.cos(a), OC[1] + r * math.sin(a)


for a0, a1 in zip(ANGLES, ANGLES[1:]):
    K.solid('brick', [ring_pt(a0, R_OUT), ring_pt(a1, R_OUT), ring_pt(a1, R_IN), ring_pt(a0, R_IN)], 1.5, TOP2)
    K.solid('plinth', [ring_pt(a0, R_OUT + 0.4), ring_pt(a1, R_OUT + 0.4), ring_pt(a1, R_IN + 0.3), ring_pt(a0, R_IN + 0.3)], -0.3, 1.6)
for a0, a1 in zip(ANGLES, ANGLES[1:]):
    parapet_line(ring_pt(a1, R_OUT), ring_pt(a0, R_OUT), TOP2, piece=2.6, gap=0.4)
GY_OUT, GY_IN = ring_pt(GATE_A0, R_OUT)[1], ring_pt(GATE_A0, R_IN)[1]
for y, ny in ((GY_OUT, -1.0), (GY_IN, 1.0)):
    K.relief('shade', 0.0, y, 0.0, ny, -0.1, 0.22, window_outline(3.8, 4.4, 'round', steps=16))
    K.relief('ashlar', 0.0, y, 0.0, ny, -0.1, 0.3, Kit.arch_band(5.0, 5.0, 3.8, 4.4, 'round'))
    K.relief('ashlar', 0.0, y, 0.0, ny, -0.1, 0.32, [(-2.9, -0.3), (2.9, -0.3), (2.9, 1.6), (-2.9, 1.6)])

# ------------------------------------------------------------------ Janganmun: the granite base, the arched passage, its parapet
K.box('ashlar', -12.0, -6.0, 12.0, 6.0, -0.3, 6.0)
K.band('plinth', [(-12.0, -6.0), (12.0, -6.0), (12.0, 6.0), (-12.0, 6.0)], -0.3, 1.2, 0.5)
for y, ny in ((-6.0, -1.0), (6.0, 1.0)):
    K.relief('shade', 0.0, y, 0.0, ny, -0.1, 0.24, window_outline(4.4, 5.3, 'round', steps=16))
    K.relief('granite', 0.0, y, 0.0, ny, -0.1, 0.34, Kit.arch_band(5.8, 6.0, 4.4, 5.3, 'round'))
parapet_line((-12.0, -6.0), (12.0, -6.0), 6.0, piece=3.0, gap=0.4)
parapet_line((-12.0, -2.0), (-12.0, -6.0), 6.0, piece=3.0, gap=0.4)
parapet_line((12.0, -6.0), (12.0, -2.0), 6.0, piece=3.0, gap=0.4)

# ------------------------------------------------------------------ the gate pavilion: dark pillars, dancheong beams and brackets, lattice, two roofs
K.box('ashlar', -9.6, -4.4, 9.6, 4.4, 5.95, 6.45)
COLS_X = [-8.5 + 3.4 * k for k in range(6)]
for x in COLS_X:
    for y in (-3.4, 0.0, 3.4):
        K.box('ashlar', x - 0.42, y - 0.42, x + 0.42, y + 0.42, 6.4, 6.7)
        cylinder(f'col{x:.0f}{y:.0f}', M['hwPillar'], 0.27 * S, 3.0 * S, PL.p(x, y, 6.65), segs=12)
STOREY1 = [(-8.5, -3.4), (8.5, -3.4), (8.5, 3.4), (-8.5, 3.4)]
K.band('green', STOREY1, 9.1, 10.0, 0.32)
K.band('blue', offset_outline(STOREY1, 0.32), 9.6, 10.15, 0.6)
K.parapet(offset_outline(STOREY1, 0.55), 6.45, closed=True, h=0.8, spacing=0.7, role='green')


def beam_flowers(outline, out, z, step=1.7):
    """The little ochre flowers painted along a beam's face."""
    for (ax, ay), (bx, by) in zip(outline, outline[1:] + outline[:1]):
        L = math.hypot(bx - ax, by - ay)
        nx, ny = (by - ay) / L, -(bx - ax) / L
        n = int(L / step)
        for k in range(n):
            t = (k + 0.5) / n
            K.opening('ochre', ax + (bx - ax) * t + nx * out, ay + (by - ay) * t + ny * out, z, 0.4, 0.22, nx, ny, 'rect', 0.08)


beam_flowers(STOREY1, 0.32, 9.35)
K.east_roof('roof1', M['hwTile'], 0.0, 0.0, 10.1, 21.0, 11.0, 10.0, 2.6, 0.45, ridge_h=0.4, roll_r=0.13, roll_step=0.7)
STOREY2 = [(-6.8, -2.6), (6.8, -2.6), (6.8, 2.6), (-6.8, 2.6)]
K.solid('lattice', STOREY2, 10.3, 14.2)
for x in (-6.8, -3.4, 0.0, 3.4, 6.8):
    for y in (-2.6, 2.6):
        K.box('pillar', x - 0.22, y - 0.22, x + 0.22, y + 0.22, 10.3, 14.15)
for y in (-2.6, 2.6):
    K.box('blue', -6.6, y - 0.17, 6.6, y + 0.17, 12.0, 12.25)
K.band('green', STOREY2, 13.5, 14.4, 0.32)
K.band('blue', offset_outline(STOREY2, 0.32), 14.0, 14.55, 0.6)
beam_flowers(STOREY2, 0.32, 13.8)
K.east_roof('roof2', M['hwTile'], 0.0, 0.0, 14.5, 18.4, 10.0, 8.4, 4.2, 0.5, gable=0.6, gable_mat=M['hwGreen'], ridge_h=0.7, roll_r=0.14, roll_step=0.7)


# ------------------------------------------------------------------ the hanok houses outside the walls
def hanok(name, cx, cy, w, d):
    """A tile-roofed house: its stone footing, white walls in a frame of dark timber, lattice doors and
    windows on the front (facing south), the hipped-and-gabled roof of grey tiles."""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
    K.box('plinth', x0 - 0.45, y0 - 0.45, x1 + 0.45, y1 + 0.45, -0.2, 0.6)
    K.box('white', x0, y0, x1, y1, 0.55, 3.3)
    K.band('timber', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 2.9, 3.3, 0.12)
    for xa in [x0 + (x1 - x0) * k / round(w / 2.3) for k in range(round(w / 2.3) + 1)]:
        for ya in (y0, y1):
            K.box('timber', xa - 0.13, ya - 0.13, xa + 0.13, ya + 0.13, 0.55, 3.0)
    for ya in [y0 + (y1 - y0) * k / round(d / 2.3) for k in range(1, round(d / 2.3))]:
        for xa in (x0, x1):
            K.box('timber', xa - 0.13, ya - 0.13, xa + 0.13, ya + 0.13, 0.55, 3.0)
    n = round(w / 2.3)
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n
        K.opening('lattice', x, y0, 0.8 if k % 2 == 0 else 1.5, 1.3, 1.9 if k % 2 == 0 else 1.1, 0.0, -1.0, 'rect', 0.2)
    K.east_roof(name, M['hwTile'], cx, cy, 3.25, w + 2.6, d + 2.6, w - d + 0.4, 2.4, 0.3, gable=0.6, gable_mat=M['hwWhite'], ridge_h=0.35, roll_r=0.1, roll_step=0.55)


for k, (x, y, w, d) in enumerate(HANOK):
    hanok(f'hanok{k}', x, y, w, d)


# ------------------------------------------------------------------ Korean red pines in groups, people
def pine(name, x, y, h, z=0.0):
    """A Korean red pine: a leaning reddish trunk and its crown in flat layered tufts."""
    lr = random.Random(hash(name) & 0xffff)
    lean = lr.uniform(-0.6, 0.6)
    tube(name + 'Trunk', M['hwPineTrunk'], [tuple(PL.p(x, y, z)), tuple(PL.p(x + lean * 0.5, y, z + h * 0.5)), tuple(PL.p(x + lean, y + 0.3, z + h * 0.82))], 0.22 * S)
    for k in range(5):
        a = 2 * math.pi * k / 5 + lr.uniform(-0.4, 0.4)
        rr = lr.uniform(0.6, 1.5)
        K.blob('pine', x + lean + rr * math.cos(a), y + 0.3 + rr * math.sin(a), z + h * lr.uniform(0.68, 0.92), lr.uniform(1.3, 1.8), 0.42)
    K.blob('pine', x + lean, y + 0.3, z + h, 1.3, 0.45)


GROUPS = [(-21.0, 10.0), (-9.0, 17.5), (8.0, 18.0), (21.0, 10.5), (-1.0, 25.0), (-15.0, 22.0), (15.0, 22.5)]
for g, (gx, gy) in enumerate(GROUPS):
    lr = random.Random(g * 31 + 7)
    for k in range(4):
        a = 2 * math.pi * k / 4 + lr.uniform(-0.3, 0.3)
        x, y = gx + 2.6 * math.cos(a), gy + 2.6 * math.sin(a)
        if inside_tile(x, y, 3.2):
            pine(f'pine{g}_{k}', x, y, lr.uniform(6.5, 8.0), gh(x, y) - 0.1)
for sx in (-1.0, 1.0):                                                        # one by each group of houses
    pine(f'pineOut{sx:+.0f}', sx * 16.3, -16.0, 7.0, -0.1)
K.people([(rng.uniform(-2.5, 2.5), rng.uniform(-38.0, -24.0)) for _ in range(4)] + [(rng.uniform(-12.0, 12.0), rng.uniform(-32.0, -24.0)) for _ in range(6)]
         + [(rng.uniform(-7.0, 7.0), rng.uniform(-16.0, -8.0)) for _ in range(4)]
         + [(rng.uniform(-11.0, 11.0), rng.uniform(7.5, 15.0)) for _ in range(3)] + [(-17.0, -3.2), (18.0, -3.0), (-17.0, -24.0), (18.5, -17.5)]
         + [(-17.0, 0.6, WALL_H), (-20.5, 0.9, WALL_H), (17.5, 0.6, WALL_H), (-27.0, -8.3, TOP2), (25.0, -8.0, TOP2)], PL.people_scale(), seed=1796)

K.build({'granite': M['hwGranite'], 'plinth': M['hwPlinth'], 'ashlar': M['hwAshlar'], 'brick': M['hwBrick'], 'tile': M['hwTile'], 'pillar': M['hwPillar'],
         'green': M['hwGreen'], 'blue': M['hwBlue'], 'ochre': M['hwOchre'], 'timber': M['hwTimber'], 'white': M['hwWhite'], 'lattice': M['hwLattice'],
         'shade': M['hwShade'], 'pine': M['hwPine']})
R = Matrix.Rotation(math.radians(-15.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('hwaseong')
