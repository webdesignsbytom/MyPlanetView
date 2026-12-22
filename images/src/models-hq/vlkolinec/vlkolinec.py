# Vlkolínec in the high-quality look (hq.py, parts.py), laid out in metres: the Liptov mountain hamlet,
# its log houses along the lane climbing the hillside and the stream in its stone channel beside it.
# Five log houses on rubble stone feet, their round logs painted blue, ochre or white over the white
# clay chinking, the log ends crossing at the corners; four-pane windows in white frames with their
# sills, plank doors in their cases up stone steps, a bench under each front gable; steep roofs of
# wooden shingles in courses, clipped back at the top of each gable, the gables boarded upright with a
# little shingled pent at their foot, an attic window, bargeboards, ridge caps and white chimneys.
# The bell tower of 1770 in the lane: a log storey on its stone foot with its door, a shingled skirt,
# a second log storey, the open bell stage on its corner posts with braces, rails and the bronze bell,
# a steep shingled pyramid with its knob and iron cross. The log well under its gabled shingle roof
# with its windlass, crank and bucket; plank footbridges over the stream, board fences, spruces round
# the back, fruit trees, people.
# The ground is one piece with the base (ground_tile), rising up the hill to the back, its cut earth
# showing in the rim.
# Run: blender -b --factory-startup -P vlkolinec.py -- vlkolinec-1024.png 1024 vlkolinec.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1770)
PL = Plan(0.058)
S = PL.S
CH0, CH1 = 3.0, 4.6          # the stream's channel, metres across from the lane's middle
SINK = 0.4                   # its water below the ground
CLIP = 0.7                   # where a gable's clipped hip begins, as a share of the roof's rise
CORNERS = ((-1, -1), (1, -1), (1, 1), (-1, 1))

M['vkGrass'] = material('vkGrass', '#7fa64e', 0.9, vary='#94b85e', vary_scale=9, bump=0.3, bump_scale=220)
M['vkLane'] = material('vkLane', '#b9aa8c', 0.92, vary='#a49378', vary_scale=24, bump=0.35, bump_scale=260)
M['vkStream'] = material('vkStream', '#4c8496', 0.06, vary='#5b96a6', vary_scale=5, coat=0.7, bump=0.08, bump_scale=40)
M['vkSoil'] = cavity(banded(material('vkSoil', '#7b5f46', 0.92, vary='#6a523d', vary_scale=6, bump=0.6, bump_scale=70), 'Z', 0.314 / (0.4 * S), strength=0.5), 0.04, 0.45)
M['vkFound'] = cavity(rubble('vkFound', '#b8b1a1', '#6f6b62', 0.55, 0.32, S, vary='#d2cbba'), 0.03, 0.5)
M['vkKerb'] = cavity(rubble('vkKerb', '#a7a294', '#66635b', 0.5, 0.3, S, vary='#c3bdae'), 0.03, 0.5)
M['vkChink'] = cavity(material('vkChink', '#f2eee4', 0.85, vary='#e5e0d3', vary_scale=20, bump=0.1, bump_scale=240), 0.02, 0.55)
M['vkBlue'] = material('vkBlue', '#7fb0c8', 0.8, vary='#97c1d4', vary_scale=18, bump=0.2, bump_scale=200)
M['vkOchre'] = material('vkOchre', '#d7aa4e', 0.8, vary='#e3bc68', vary_scale=18, bump=0.2, bump_scale=200)
M['vkWhite'] = material('vkWhite', '#ece5d3', 0.82, vary='#ddd5c1', vary_scale=18, bump=0.2, bump_scale=200)
M['vkLog'] = material('vkLog', '#6e5844', 0.85, vary='#82694f', vary_scale=16, bump=0.3, bump_scale=180)
M['vkLogCore'] = material('vkLogCore', '#4d4034', 0.9)
M['vkShingle'] = cavity(banded(material('vkShingle', '#6a5a4c', 0.9, vary='#86735f', vary_scale=22, bump=0.35, bump_scale=300), 'Y', 0.314 / (0.25 * S), strength=0.25), 0.02, 0.45)
M['vkShingleNew'] = cavity(banded(material('vkShingleNew', '#7f6550', 0.88, vary='#977a5f', vary_scale=22, bump=0.35, bump_scale=300), 'Y', 0.314 / (0.25 * S), strength=0.25), 0.02, 0.45)
M['vkBoard'] = cavity(boarded(material('vkBoard', '#8d6d4c', 0.85, vary='#7b5f43', vary_scale=20, bump=0.1, bump_scale=200), 0.2 * S, gap=0.35), 0.02, 0.5)
M['vkBarge'] = material('vkBarge', '#5e4532', 0.8, vary='#6d513b', vary_scale=20)
M['vkDoor'] = boarded(material('vkDoor', '#6a4a30', 0.75, vary='#5c3f28', vary_scale=20), 0.16 * S, gap=0.4)
M['vkFrame'] = cavity(material('vkFrame', '#f6f2e8', 0.6), 0.02, 0.6)
M['vkGlass'] = material('vkGlass', '#3f505e', 0.3, vary='#4b5f6f', vary_scale=4)
M['vkDark'] = material('vkDark', '#2e2822', 0.9)
M['vkFence'] = material('vkFence', '#8a7158', 0.85, vary='#75604b', vary_scale=24, bump=0.15, bump_scale=200)
M['vkIron'] = material('vkIron', '#33302c', 0.5, metallic=0.6)
M['vkRope'] = material('vkRope', '#b59b72', 0.9)
M['leafLight'] = material('leafLight', '#7fae4a', 0.8, vary='#6f9e40', vary_scale=14, bump=0.4, bump_scale=90)
M['spruce'] = material('spruce', '#2f5a36', 0.85, vary='#264c2d', vary_scale=12, bump=0.5, bump_scale=160)
M['spruceLight'] = material('spruceLight', '#3d6c3f', 0.85, vary='#335d36', vary_scale=12, bump=0.5, bump_scale=160)


# ------------------------------------------------------------------ the ground: the hillside, the lane, the stream's channel
def lane_x(y):
    return 2.1 * math.sin((y + 3.0) / 13.0)


def ground(x, y):
    """The hillside's height in metres, rising up the lane to the back."""
    return 0.075 * (y + 26.0) + 0.3 * math.sin(x / 6.5 + 0.7) * math.sin(y / 8.0 + 0.3)


def plan_of(x, y):
    return x / S, y / S


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    u = X - lane_x(Y)
    if CH0 < u < CH1:
        return 2
    return 1 if abs(u) < 2.8 else 0


def side(z, x, y):
    X, Y = plan_of(x, y)
    return 3 if z < ground(X, Y) * S - 0.015 else pick(z, 1.0, x, y)


def tile_height(x, y):
    X, Y = plan_of(x, y)
    return (ground(X, Y) - (SINK if pick(0.0, 1.0, x, y) == 2 else 0.0)) * S


land = ground_tile(tile_height, [M['vkGrass'], M['vkLane'], M['vkStream'], M['vkSoil']], pick, rings=320, segs=1000, side=side, side_rows=5)
K = Kit(PL)


def footing(x0, y0, x1, y1, lift=0.35):
    """The ground's lowest point under a footprint, and the floor's level over its highest."""
    hs = [ground(x0 + (x1 - x0) * i / 4, y0 + (y1 - y0) * j / 4) for i in range(5) for j in range(5)]
    return min(hs), max(hs) + lift


# ------------------------------------------------------------------ logs, shingles, windows
LOGS = {}


def log(key, a, b, r=0.15):
    """A round log from a to b ((x, y, z) in metres), smooth round its sides, in material `key`."""
    pa, pb = PL.p(*a), PL.p(*b)
    d = pb - pa
    m = Matrix.Translation((pa + pb) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    made = bmesh.ops.create_cone(LOGS.setdefault(key, bmesh.new()), cap_ends=True, cap_tris=False, segments=10, radius1=r * S, radius2=r * S,
                                 depth=d.length, matrix=m)
    for v in made['verts']:
        for f in v.link_faces:
            f.smooth = len(f.verts) == 4


def log_wall(key, nx, ny, face, a, b, z0, z1, holes=(), r=0.15, pitch=0.34, inset=0.08, ext=0.22):
    """A wall of round logs on the face facing (nx, ny) at `face` (its y when it faces y, its x when x),
    running from a to b and on past each corner by `ext`, course over course from z0 to z1 (the walls
    facing y half a course up, so the logs of two walls cross at the corners), cut round the holes
    (u0, u1, zb, zt) of its windows and doors. The logs sit `inset` into the face, so the chinking
    shows between them."""
    c = face - (nx + ny) * inset
    z = z0 + r + (pitch / 2 if ny else 0.0)
    while z < z1 - r * 0.6:
        start = a - ext
        for u0, u1 in sorted((u0, u1) for u0, u1, zb, zt in holes if zb < z + r and zt > z - r) + [(b + ext, b + ext)]:
            if u0 - start > 0.2:
                log(key, (start, c, z) if ny else (c, start, z), (u0, c, z) if ny else (c, u0, z), r)
            start = max(start, u1)
        z += pitch


def window(nx, ny, x, y, z, w, h, holes, depth=0.3):
    """A four-pane window in its white frame with a sill, the logs cut round it."""
    K.window(x, y, z, w, h, nx, ny, frame='frame', glass='glass', sill=True, depth=depth)
    m = max(0.18, min(w, h) * 0.14)
    u = x if ny else y
    holes.append((u - w / 2 - m - 0.03, u + w / 2 + m + 0.03, z - m * 0.5, z + h + m))


def shingles(role, cx, cy, hx, hy, z, rise, courses, clip=1.0, top=1.0, lip=0.14):
    """A roof of wooden shingles in courses over a rectangle (half sizes hx across its slopes, hy along
    its ridge, eaves at z): each course's lower edge stands out over the one below and casts its shadow
    line. Its ends rise upright to `clip` of the rise and are hipped above it (1: a plain gable; 0: hipped
    all the way, a pyramid when square); it stops at `top` of the rise (a skirt round a tower)."""
    bm = K.bm(role)

    def half(t):
        a = max(0.03, hx * (1 - t))
        return a, (hy if t <= clip else max(a, hy - hx * (t - clip)))
    for k in range(courses):
        t0, t1 = top * k / courses, top * (k + 1) / courses
        (a0, b0), (a1, b1) = half(t0), half(t1)
        b0 += lip if t0 >= clip and clip < 1.0 else 0.012 * (k % 2)
        if t1 <= clip:
            b1 += 0.012 * (k % 2)
        z0 = z + rise * t0 - (0.08 if k else 0.0)
        add_prism(bm, [bm.verts.new(PL.p(cx + sx * (a0 + lip), cy + sy * b0, z0)) for sx, sy in CORNERS],
                  [bm.verts.new(PL.p(cx + sx * a1, cy + sy * b1, z + rise * t1)) for sx, sy in CORNERS])


# ------------------------------------------------------------------ the log houses
def cottage(x, y, w, d, h, colour, roof='shingle'):
    x0, x1, y0, y1 = x - w / 2, x + w / 2, y - d / 2, y + d / 2
    low, F = footing(x0 - 1.2, y0 - 0.3, x1 + 0.3, y1 + 0.3)
    K.box('found', x0 - 0.2, y0 - 0.2, x1 + 0.2, y1 + 0.2, low - 0.5, F + 0.05)
    K.box('chink', x0, y0, x1, y1, F, F + h + 0.12)
    south, north, west, east = [], [], [], []
    for u in (-0.24, 0.24):
        window(0, -1, x + u * w, y0, F + 0.95, 0.72, 0.95, south)
    for v in (-0.3, 0.3):
        window(-1, 0, x0, y + v * d, F + 0.95, 0.72, 0.95, west)
        window(1, 0, x1, y + v * d, F + 0.95, 0.72, 0.95, east)
    window(0, 1, x, y1, F + 0.95, 0.72, 0.95, north)
    # the plank door in its case on the west side, up its stone steps
    K.relief('frame', x0, y, -1, 0, -0.1, 0.17, [(u, F + v) for u, v in K.arch_band(1.34, 2.15, 0.96, 1.95, 'rect')])
    K.opening('door', x0, y, F, 0.96, 1.95, -1, 0, 'rect', 0.1)
    west.append((y - 0.7, y + 0.7, F - 1.0, F + 2.2))
    g = ground(x0 - 1.0, y)
    n = max(1, round((F - g) / 0.2))
    for k in range(n):
        K.box('found', x0 - 0.2 - 0.34 * (k + 1), y - 0.75 - 0.02 * k, x0 - 0.1, y + 0.75 + 0.02 * k, g - 0.4, F - 0.02 - (F - g) * k / n)
    log_wall(colour, 0, -1, y0, x0, x1, F, F + h, south)
    log_wall(colour, 0, 1, y1, x0, x1, F, F + h, north)
    log_wall(colour, -1, 0, x0, y0, y1, F, F + h, west)
    log_wall(colour, 1, 0, x1, y0, y1, F, F + h, east)
    # the shingle roof, clipped at the top of its gables; the boarded gables with their pents, windows, bargeboards
    hx, hy = w / 2 + 0.5, d / 2 + 0.22
    rise, ze = hx * 1.2, F + h
    zc = ze + rise * CLIP
    shingles(roof, x, y, hx, hy, ze, rise, 16, clip=CLIP)
    ridge = hy - hx * (1 - CLIP)
    K.box(roof, x - 0.14, y - ridge - 0.1, x + 0.14, y + ridge + 0.1, ze + rise - 0.12, ze + rise + 0.1)
    narrow = hx * (1 - CLIP)
    for ny in (-1, 1):
        ya = y + ny * hy
        K.relief('board', x, ya, 0, ny, -0.05, 0.035, [(-(hx - 0.35), ze + 0.02), (hx - 0.35, ze + 0.02), (narrow - 0.35, zc - 0.06), (0.35 - narrow, zc - 0.06)])
        K.side_prism(roof, x, ya, 0, ny, 2 * hx - 0.5, [(-0.3, ze + 0.32), (0.6, ze - 0.02), (0.6, ze + 0.1), (-0.3, ze + 0.44)])
        K.window(x, ya, ze + 1.0, 0.5, 0.65, 0, ny, frame='frame', glass='glass', sill=False, bars=True, depth=0.16)
        for s in (-1, 1):
            bar('bargeboard', M['vkBarge'], PL.p(x + s * (hx + 0.02), ya + ny * 0.07, ze - 0.05), PL.p(x + s * (narrow + 0.02), ya + ny * 0.07, zc), 0.16 * S)
        bar('hipEaves', M['vkBarge'], PL.p(x - narrow, ya + ny * 0.07, zc), PL.p(x + narrow, ya + ny * 0.07, zc), 0.14 * S)
    zr = ze + rise * (1 - 0.22 * w / hx)
    K.chimney(x + 0.22 * w, y + 0.18 * d, zr - 0.5, ze + rise + 0.7 - (zr - 0.5), w=0.62, role='chink', cap='found')
    bz = ground(x, y0 - 0.9)                                          # the bench under the front gable
    K.box('fence', x - 1.0, y0 - 0.95, x + 1.0, y0 - 0.55, bz + 0.42, bz + 0.5)
    for s in (-1, 1):
        K.box('fence', x + s * 0.8 - 0.07, y0 - 0.9, x + s * 0.8 + 0.07, y0 - 0.6, bz - 0.2, bz + 0.42)


cottage(-9.6, -12.0, 7.3, 9.6, 3.3, 'vkBlue')
cottage(-12.8, 0.6, 7.2, 9.4, 3.3, 'vkOchre', 'shingleNew')
cottage(-10.4, 12.8, 7.0, 9.2, 3.4, 'vkBlue')
cottage(12.0, -12.4, 7.6, 10.0, 3.4, 'vkWhite', 'shingleNew')
cottage(11.8, 6.8, 8.0, 9.2, 3.3, 'vkOchre')

# ------------------------------------------------------------------ the bell tower of 1770
TX, TY = 0.3, -1.0
low, BZ = footing(TX - 2.1, TY - 2.1, TX + 2.1, TY + 2.1, 0.1)
K.box('found', TX - 2.05, TY - 2.05, TX + 2.05, TY + 2.05, low - 0.5, BZ + 0.6)
K.box('logCore', TX - 1.65, TY - 1.65, TX + 1.65, TY + 1.65, BZ + 0.55, BZ + 4.3)
holes = []
K.relief('board', TX, TY - 1.65, 0, -1, -0.1, 0.17, [(u, BZ + 0.6 + v) for u, v in K.arch_band(1.4, 2.2, 1.0, 2.0, 'rect')])
K.opening('door', TX, TY - 1.65, BZ + 0.6, 1.0, 2.0, 0, -1, 'rect', 0.1)
holes.append((TX - 0.72, TX + 0.72, BZ, BZ + 2.85))
for nx, ny in ((0, -1), (0, 1), (-1, 0), (1, 0)):
    log_wall('vkLog', nx, ny, (TY if ny else TX) + (nx + ny) * 1.65, (TX if ny else TY) - 1.65, (TX if ny else TY) + 1.65, BZ + 0.6, BZ + 4.2,
             holes if ny < 0 else ())
shingles('shingle', TX, TY, 2.5, 2.5, BZ + 4.15, 1.75, 3, clip=0.0, top=0.44)
K.box('logCore', TX - 1.45, TY - 1.45, TX + 1.45, TY + 1.45, BZ + 4.5, BZ + 5.98)
for nx, ny in ((0, -1), (0, 1), (-1, 0), (1, 0)):
    holes = []
    if nx + ny < 0:
        K.opening('dark', TX if ny else TX - 1.45, TY - 1.45 if ny else TY, BZ + 5.15, 0.45, 0.55, nx, ny, 'rect', 0.3)
        holes.append(((TX if ny else TY) - 0.32, (TX if ny else TY) + 0.32, BZ + 5.05, BZ + 5.8))
    log_wall('vkLog', nx, ny, (TY if ny else TX) + (nx + ny) * 1.45, (TX if ny else TY) - 1.45, (TX if ny else TY) + 1.45, BZ + 4.6, BZ + 5.95, holes)
SQ = [(TX + sx * 1.45, TY + sy * 1.45) for sx, sy in CORNERS]
K.band('board', SQ, BZ + 5.92, BZ + 6.15, 0.14)
K.box('board', TX - 1.5, TY - 1.5, TX + 1.5, TY + 1.5, BZ + 5.99, BZ + 6.1)
for sx, sy in CORNERS:                                                 # the open bell stage: posts, braces, rails
    px, py = TX + sx * 1.28, TY + sy * 1.28
    K.box('post', px - 0.16, py - 0.16, px + 0.16, py + 0.16, BZ + 6.08, BZ + 7.72)
for nx, ny in ((0, -1), (0, 1), (-1, 0), (1, 0)):
    tx_, ty_ = -ny, nx
    fx, fy = TX + nx * 1.28, TY + ny * 1.28
    K.turned_box('board', fx, fy, 2.24, 0.08, BZ + 6.08, BZ + 6.62, math.atan2(ty_, tx_))
    K.turned_box('post', fx + nx * 0.02, fy + ny * 0.02, 2.3, 0.14, BZ + 6.62, BZ + 6.74, math.atan2(ty_, tx_))
    for s in (-1, 1):
        bar('brace', M['vkLog'], PL.p(fx + tx_ * s * 1.12, fy + ty_ * s * 1.12, BZ + 6.95), PL.p(fx + tx_ * s * 0.55, fy + ty_ * s * 0.55, BZ + 7.62), 0.12 * S)
K.band('post', [(TX + sx * 1.1, TY + sy * 1.1) for sx, sy in CORNERS], BZ + 7.6, BZ + 7.82, 0.42)
lathe('belfryBell', M['bronze'], [(0.55 * S, 0.0), (0.45 * S, 0.18 * S), (0.3 * S, 0.62 * S), (0.24 * S, 0.8 * S), (0.0, 0.84 * S)], PL.p(TX, TY, BZ + 6.5), segs=32)
K.box('post', TX - 0.12, TY - 0.12, TX + 0.12, TY + 0.12, BZ + 7.3, BZ + 7.45)
bar('bellBeam', M['vkLog'], PL.p(TX - 1.3, TY, BZ + 7.52), PL.p(TX + 1.3, TY, BZ + 7.52), 0.18 * S)
shingles('shingle', TX, TY, 2.05, 2.05, BZ + 7.75, 3.9, 13, clip=0.0)
lathe('belfryKnob', M['vkIron'], [(0.0, 0.0), (0.16 * S, 0.05 * S), (0.21 * S, 0.22 * S), (0.12 * S, 0.4 * S), (0.0, 0.46 * S)], PL.p(TX, TY, BZ + 11.5), segs=16, smooth=True)
bar('crossUpright', M['vkIron'], PL.p(TX, TY, BZ + 11.9), PL.p(TX, TY, BZ + 13.0), 0.08 * S)
bar('crossArm', M['vkIron'], PL.p(TX - 0.32, TY, BZ + 12.62), PL.p(TX + 0.32, TY, BZ + 12.62), 0.07 * S)

# ------------------------------------------------------------------ the log well
WX, WY = 5.9, -9.2
low, WZ = footing(WX - 1.2, WY - 1.2, WX + 1.2, WY + 1.2, 0.05)
K.box('found', WX - 1.15, WY - 1.15, WX + 1.15, WY + 1.15, low - 0.4, WZ + 0.3)
for nx, ny in ((0, -1), (0, 1), (-1, 0), (1, 0)):
    log_wall('vkLog', nx, ny, (WY if ny else WX) + (nx + ny) * 0.85, (WX if ny else WY) - 0.85, (WX if ny else WY) + 0.85, WZ + 0.3, WZ + 1.3,
             r=0.11, pitch=0.24, inset=0.0, ext=0.16)
K.box('dark', WX - 0.72, WY - 0.72, WX + 0.72, WY + 0.72, WZ + 0.2, WZ + 1.05)
for s in (-1, 1):
    K.box('post', WX - 0.1, WY + s * 0.98 - 0.1, WX + 0.1, WY + s * 0.98 + 0.1, WZ + 0.3, WZ + 2.55)
log('vkLog', (WX, WY - 0.88, WZ + 1.75), (WX, WY + 0.88, WZ + 1.75), r=0.13)
K.box('iron', WX - 0.03, WY - 1.12, WX + 0.03, WY - 0.88, WZ + 1.72, WZ + 1.78)
K.box('iron', WX - 0.03, WY - 1.15, WX + 0.03, WY - 1.09, WZ + 1.38, WZ + 1.78)
K.box('iron', WX - 0.03, WY - 1.38, WX + 0.03, WY - 1.09, WZ + 1.38, WZ + 1.44)
tube('wellRope', M['vkRope'], [PL.p(WX, WY - 0.2, WZ + 1.63), PL.p(WX, WY - 0.2, WZ + 1.21)], 0.025 * S)
cylinder('wellBucket', M['vkFence'], 0.17 * S, 0.26 * S, PL.p(WX, WY - 0.2, WZ + 0.95), segs=12, r2=0.2 * S)
shingles('shingle', WX, WY, 1.25, 1.2, WZ + 2.5, 1.05, 5)
K.box('shingle', WX - 0.1, WY - 1.25, WX + 0.1, WY + 1.25, WZ + 3.47, WZ + 3.62)
for ny in (-1, 1):
    K.relief('board', WX, WY + ny * 1.2, 0, ny, -0.05, 0.035, [(-1.0, WZ + 2.52), (1.0, WZ + 2.52), (0.0, WZ + 3.35)])

# ------------------------------------------------------------------ the stream's stone channel and its footbridges
y = -PL.reach
while y < PL.reach:
    ya, yb = y + 0.03, y + 0.97
    for u0, u1 in ((CH0 - 0.2, CH0 + 0.25), (CH1 - 0.25, CH1 + 0.2)):
        poly = [(lane_x(ya) + u0, ya), (lane_x(ya) + u1, ya), (lane_x(yb) + u1, yb), (lane_x(yb) + u0, yb)]
        zt = max(ground(px, py) for px, py in poly) + 0.15
        K.clipped('kerb', poly, zt - 1.0, zt, margin=0.006)
    y += 1.0
for fy in (-12.4, 6.8):
    fx = lane_x(fy)
    zb = max(ground(fx + CH0, fy), ground(fx + CH1, fy)) + 0.33
    for k in range(5):
        K.box('fence', fx + CH0 - 0.45, fy - 0.7 + 0.28 * k + 0.02, fx + CH1 + 0.45, fy - 0.7 + 0.28 * k + 0.26, zb - 0.09, zb + 0.01 * (k % 2))


# ------------------------------------------------------------------ fences, trees, people
def fence(points, h=1.15):
    """A fence of upright boards along a line of points over the hillside, a stouter post every tenth."""
    for j, ((ax, ay), (bx, by)) in enumerate(zip(points, points[1:])):
        length = math.hypot(bx - ax, by - ay)
        a = math.atan2(by - ay, bx - ax)
        n = max(1, int(length / 0.19))
        for k in range(0 if j == 0 else 1, n + 1):
            px, py = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
            z = ground(px, py)
            if k % 10 == 0:
                K.turned_box('post', px, py, 0.2, 0.2, z - 0.3, z + h + 0.12, a)
            else:
                K.turned_box('fence', px, py, 0.14, 0.045, z - 0.3, z + h + 0.04 * (k % 2), a)


fence([(-5.75, -6.9), (-5.75, -3.6), (-9.0, -3.6)])
fence([(-9.0, 5.6), (-6.7, 5.6), (-6.7, 8.0)])
fence([(8.1, -7.1), (7.7, 2.0)])
fence([(16.0, -6.9), (20.5, -6.9)])

SPRUCE = {'spruce': bmesh.new(), 'spruceLight': bmesh.new()}


def spruce(x, y, h, r):
    """A spruce: its trunk and six tiers of boughs narrowing to the tip."""
    r = min(r, PL.reach - 0.3 - PL.r(x, y))
    z = ground(x, y) - 0.2
    log('trunk', (x, y, z), (x, y, z + h * 0.3), r * 0.12)
    bm = SPRUCE['spruce' if rng.random() < 0.6 else 'spruceLight']
    for k in range(6):
        t = k / 6
        rr, hh = r * (1.0 - 0.8 * t), h * 0.3 * (1 - 0.45 * t)
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=14, radius1=rr * S, radius2=0.0, depth=hh * S,
                              matrix=Matrix.Translation(PL.p(x, y, z + h * (0.14 + 0.7 * t) + hh / 2)))


def fruit_tree(name, x, y, h, r, seed):
    """A fruit tree: its crooked trunk, seven branches, a broad crown of leaf clusters in three greens."""
    lr = random.Random(seed)
    z = ground(x, y) - 0.1
    tube(name + 'Trunk', M['trunk'], [PL.p(x, y, z), PL.p(x + 0.07 * h, y, z + h * 0.43), PL.p(x + 0.025 * h, y + 0.06 * h, z + h * 0.76)], h * 0.032 * S, 2)
    groups = ([], [], [])
    for j in range(7):
        a, dd = j * math.tau / 7 + lr.uniform(-0.18, 0.18), r * lr.uniform(0.4, 0.7)
        cx, cy, cz = x + dd * math.cos(a), y + dd * math.sin(a), z + h * lr.uniform(0.65, 0.85)
        tube(name + 'Branch', M['trunk'], [PL.p(x + 0.07 * h, y, z + h * 0.4), PL.p((cx + x) / 2, (cy + y) / 2, z + h * 0.61), PL.p(cx, cy, cz)], h * 0.014 * S, 1)
        for k in range(10):
            b, dr = lr.uniform(0, math.tau), r * lr.uniform(0.04, 0.32)
            groups[(j + k) % 3].append((PL.p(cx + dr * math.cos(b), cy + dr * math.sin(b), cz + r * lr.uniform(-0.15, 0.25)), r * lr.uniform(0.19, 0.3) * S, lr.uniform(0.79, 1.13)))
    for key, cloud in zip(('leaf', 'leafDark', 'leafLight'), groups):
        blob_cloud(name + key, M[key], cloud, subdivisions=3)


for x, y, h in ((-21.5, 7.0, 9.0), (-18.0, 13.5, 10.5), (-4.5, 22.0, 10.0), (0.5, 22.3, 11.0), (5.0, 21.6, 9.5), (15.5, 16.5, 10.5),
                (19.5, 11.5, 9.0), (22.0, 3.5, 9.5), (-22.4, -1.0, 8.5), (-3.8, 19.0, 8.0)):
    spruce(x, y, h, 2.1 + h * 0.06)
for k, (x, y) in enumerate(((-19.0, -9.5), (18.5, -1.5), (8.5, 17.5), (19.5, -9.0))):
    fruit_tree(f'fruitTree{k}', x, y, 4.6, 1.9, k)
K.people([(x, y, ground(x, y)) for x, y in ((-0.6, -14.0), (1.6, -18.5), (2.4, 9.0), (-1.2, 14.5), (-3.0, -6.0), (4.2, -10.8))], PL.people_scale(1.3), seed=1770)

K.build({'found': M['vkFound'], 'kerb': M['vkKerb'], 'chink': M['vkChink'], 'frame': M['vkFrame'], 'glass': M['vkGlass'], 'door': M['vkDoor'],
         'board': M['vkBoard'], 'shingle': M['vkShingle'], 'shingleNew': M['vkShingleNew'], 'fence': M['vkFence'], 'post': M['vkLog'], 'dark': M['vkDark'], 'logCore': M['vkLogCore'],
         'iron': M['vkIron']})
for key, bm in LOGS.items():
    finish(f'logs {key}', bm, M[key], smooth_sides=False)
for key, bm in SPRUCE.items():
    finish(f'spruces {key}', bm, M[key], smooth_all=True)
render('vlkolinec')
