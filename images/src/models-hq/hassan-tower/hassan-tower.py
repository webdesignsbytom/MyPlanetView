# The Hassan Tower in the high-quality look (hq.py), laid out in metres (the esplanade drawn much shorter
# than its 180 metres): Rabat's unfinished minaret of red sandstone, square and massive, on its plinth; its
# faces in three storeys between string courses, a different arrangement on each: pointed horseshoe
# windows in raised frames lighting the ramp inside, then a great framed panel round a pair of tall arched
# windows, then the panel of sebka, the raised net of interlaced lozenges, under the flat cornice where
# the building stopped; before it the esplanade's stone paving and the rows of cream column stumps of the
# mosque that was never finished, inside the broken red walls of its enclosure; at the far side the
# Mausoleum of Mohammed V on its marble terrace: white walls over a dado of green and white zellige, three
# arched doorways a side in carved frames, the frieze of green tiles, the cedar eaves and the green tiled
# pyramid roof with its gilded finial; the arcaded gallery behind it; lawns and palms round the edge; people
# and the royal guards in red at the terrace steps.
# Run: blender -b --factory-startup -P hassan-tower.py -- hassan-tower-1024.png 1024 hassan-tower.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(base=False)
rng = random.Random(1195)
S = 0.03                # metres to the tile's units
RC = (PLINTH_R - 0.04) / S
Z0 = G + 0.004          # the esplanade's top

M['htStone'] = cavity(material('htStone', '#b8704a', 0.9, vary='#a9633f', vary_scale=14, bump=0.3, bump_scale=220), 0.02, 0.5)
M['htRelief'] = cavity(material('htRelief', '#cc8a5f', 0.88, vary='#bf7d53', vary_scale=14, bump=0.25, bump_scale=220), 0.02, 0.5)
M['htRecess'] = material('htRecess', '#8a4e33', 0.92, vary='#7c442c', vary_scale=16, bump=0.2, bump_scale=200)
M['htDark'] = material('htDark', '#32190f', 0.95)
M['htWall'] = cavity(masonry('htWall', '#b27150', '#7e4a33', scale=70.0, rough=0.92, vary='#a5654a'), 0.02, 0.5)
M['htPaving'] = cavity(ashlar('htPaving', '#9a8b74', '#887a65', '#a6977f', 2.2, 2.2, S, rough=0.9), 0.02, 0.6)
M['htColumn'] = cavity(material('htColumn', '#ece3d2', 0.8, vary='#ddd2bd', vary_scale=20, bump=0.25, bump_scale=200), 0.02, 0.5)
M['htMarble'] = cavity(material('htMarble', '#f4f1ea', 0.45, vary='#e8e3d8', vary_scale=10), 0.02, 0.6)
M['htFloor'] = chequer('htFloor', '#e3ddd0', '#bdb4a3', scale=24.0, rough=0.4)
M['htZellige'] = chequer('htZellige', '#1f6b4c', '#eef0e8', scale=140.0, rough=0.3)
M['htTile'] = cavity(banded(material('htTile', '#1f6e4d', 0.35, vary='#2a7d5a', vary_scale=40), 'Z', 1.0 / (0.45 * S), strength=0.3), 0.02, 0.5)
M['htFrieze'] = material('htFrieze', '#2c7a5a', 0.4, vary='#246a4d', vary_scale=60, bump=0.3, bump_scale=600)
M['htCedar'] = material('htCedar', '#7a4a2a', 0.7, vary='#6a3f23', vary_scale=40, bump=0.2, bump_scale=300)
M['htDoor'] = material('htDoor', '#5a3418', 0.6, vary='#6e4422', vary_scale=40)
M['htGold'] = material('htGold', '#d9ad48', 0.3, metallic=0.85)
M['palmTrunk'] = banded(material('htPalmTrunk', '#8a6a48', 0.85, vary='#76593b', vary_scale=20), 'Z', 900.0, strength=0.3)
M['frond'] = material('htFrond', '#4f8c37', 0.8, vary='#5d9a40', vary_scale=20)


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def rad(x, y):
    return math.hypot(x, y)


def blk(bm, x0, x1, y0, y1, z0, z1):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    c = P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def one(name, mat, x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    blk(bm, x0, x1, y0, y1, z0, z1)
    return finish(name, bm, mat, smooth_sides=False)


BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the esplanade, its paving and the lawns round it
EX0, EX1, EY0, EY1 = -37.0, 38.0, -48.0, 31.0
ground_tile(lambda x, y: Z0 - G, [M['grass'], M['htPaving']],                      # the esplanade and the lawns, one piece with the base
            lambda z, nz, x, y: 1 if EX0 <= x / S <= EX1 and EY0 <= y / S <= EY1 else 0, rings=300, segs=900)

# ------------------------------------------------------------------ the tower
TX, TY, TW, TH = -17.0, 12.0, 16.0, 44.0
H2 = TW / 2
one('towerPlinth', M['htRelief'], TX - H2 - 0.6, TX + H2 + 0.6, TY - H2 - 0.6, TY + H2 + 0.6, -0.2, 1.4)
one('tower', M['htStone'], TX - H2, TX + H2, TY - H2, TY + H2, 1.3, TH)
REL, REC, DRK = bmesh.new(), bmesh.new(), bmesh.new()
FACES = ((0, -1), (-1, 0), (1, 0), (0, 1))


def on_face(bm, f, u0, u1, v0, v1, o0, o1):
    """A box on face f of the tower: u across it, v up it, o out from it (metres)."""
    nx, ny = f
    tx, ty = -ny, nx
    pts = []
    for u in (u0, u1):
        for o in (o0, o1):
            pts.append((TX + nx * (H2 + o) + tx * u, TY + ny * (H2 + o) + ty * u))
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    blk(bm, min(xs), max(xs), min(ys), max(ys), v0, v1)


OPEN, FRAME = [], []


def framed(f, u0, u1, v0, v1, b=0.65, out=0.4, panel=0.12):
    """A raised frame (alfiz) of four strips round a recessed panel."""
    on_face(REL, f, u0, u1, v0, v0 + b, -0.1, out)
    on_face(REL, f, u0, u1, v1 - b, v1, -0.1, out)
    on_face(REL, f, u0, u0 + b, v0, v1, -0.1, out)
    on_face(REL, f, u1 - b, u1, v0, v1, -0.1, out)
    on_face(REC, f, u0 + b - 0.05, u1 - b + 0.05, v0 + b - 0.05, v1 - b + 0.05, -0.1, panel)


def opening(f, u, v, w, h, shape='pointed'):
    nx, ny = f
    tx, ty = -ny, nx
    c = P(TX + nx * H2 + tx * u, TY + ny * H2 + ty * u, v)
    FRAME.append((c.x, c.y, c.z - 0.35 * S, (w + 1.0) * S, (h + 0.75) * S, f, shape))
    OPEN.append((c.x, c.y, c.z, w * S, h * S, f, shape))


def lattice(f, u0, u1, v0, v1, pitch=1.55, a=math.radians(58.0), thick=0.32):
    """The sebka: two sets of raised bars crossing at a slant, cut to the panel."""
    nx, ny = f
    tx, ty = -ny, nx
    nrm = Vector((nx, ny, 0.0))
    tan = Vector((tx, ty, 0.0))
    up = Vector((0.0, 0.0, 1.0))
    for sgn in (-1, 1):
        d = (math.cos(a) * sgn, math.sin(a))
        n = (-d[1], d[0])
        cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
        span = abs(n[0]) * (u1 - u0) + abs(n[1]) * (v1 - v0)
        k = -int(span / pitch / 2) - 1
        while k * pitch <= span / 2 + pitch:
            off = k * pitch
            p = (cu + n[0] * off, cv + n[1] * off)
            ts = []
            for (pc, dc, lo, hi) in ((p[0], d[0], u0, u1), (p[1], d[1], v0, v1)):
                if abs(dc) < 1e-9:
                    if not lo <= pc <= hi:
                        ts = None
                        break
                    continue
                t0, t1 = (lo - pc) / dc, (hi - pc) / dc
                ts.append((min(t0, t1), max(t0, t1)))
            k += 1
            if ts is None:
                continue
            ta, tb = max(t[0] for t in ts), min(t[1] for t in ts)
            if tb - ta < 0.4:
                continue
            ua, va = p[0] + d[0] * ta, p[1] + d[1] * ta
            ub, vb = p[0] + d[0] * tb, p[1] + d[1] * tb
            pa = Vector((TX * S, TY * S, Z0)) + (nrm * (H2 + 0.2) + tan * ua + up * va) * S
            pb = Vector((TX * S, TY * S, Z0)) + (nrm * (H2 + 0.2) + tan * ub + up * vb) * S
            ax = (pb - pa).normalized()
            az = ax.cross(nrm).normalized()
            m = Matrix(((ax.x, nrm.x, az.x, 0), (ax.y, nrm.y, az.y, 0), (ax.z, nrm.z, az.z, 0), (0, 0, 0, 1)))
            bmesh.ops.create_cube(REL, size=1.0, matrix=Matrix.Translation((pa + pb) / 2) @ m @ Matrix.Diagonal(((pb - pa).length, 0.38 * S, thick * S, 1)))


for fi, f in enumerate(FACES):
    # the string courses and the cornice
    for v0, v1 in ((16.6, 17.4), (30.6, 31.4)):
        on_face(REL, f, -H2 - 0.3, H2 + 0.3, v0, v1, -0.1, 0.3)
    on_face(REL, f, -H2 - 0.5, H2 + 0.5, TH - 0.9, TH, -0.1, 0.5)
    # the lowest storey: windows lighting the ramp, a different rhythm on each face
    if fi == 0:
        framed(f, -3.6, 3.6, 1.4, 12.4)                                    # the doorway's framed panel
        opening(f, 0.0, 1.4, 3.6, 8.2)
        for u in (-5.3, 5.3):
            opening(f, u, 13.0, 1.3, 2.6)
    else:
        for k, v in enumerate((3.0, 7.4, 11.8)):
            us = (-2.6, 2.6) if (k + fi) % 2 else (0.0,)
            for u in us:
                opening(f, u, v, 1.3, 2.8)
    # the middle storey: a framed panel round a pair (or a trio) of tall arched windows
    framed(f, -6.4, 6.4, 18.2, 29.8, b=0.75)
    if fi in (0, 3):
        for u in (-1.7, 1.7):
            opening(f, u, 20.0, 2.2, 6.6)
    else:
        opening(f, 0.0, 20.0, 2.8, 7.0)
        for u in (-2.9, 2.9):
            opening(f, u, 21.4, 1.1, 3.6)
    # the top storey: the sebka in its frame, over a row of little blind arches
    framed(f, -6.6, 6.6, 32.0, 42.6, b=0.6, panel=0.08)
    lattice(f, -5.9, 5.9, 34.4, 41.9)
    on_face(REL, f, -6.0, 6.0, 33.9, 34.3, -0.1, 0.42)
    nx, ny = f
    tx, ty = -ny, nx
    for j in range(7):
        u = -5.1 + j * 1.7
        c = P(TX + nx * H2 + tx * u, TY + ny * H2 + ty * u, 32.7)
        OPEN.append((c.x, c.y, c.z, 1.0 * S, 1.1 * S, f, 'pointed'))
finish('towerRelief', REL, M['htRelief'], smooth_sides=False)
finish('towerRecess', REC, M['htRecess'], smooth_sides=False)
windows('towerFrames', M['htRelief'], FRAME, depth=0.6 * S)
windows('towerOpenings', M['htDark'], OPEN, depth=0.72 * S)

# ------------------------------------------------------------------ the broken red walls of the mosque's enclosure
WALLS = [((EX0 + 1.0, -30.0), (EX0 + 1.0, 4.0)), ((EX0 + 1.0, 8.0), (EX0 + 1.0, 26.0)), ((-33.0, EY1 - 1.0), (-27.0, EY1 - 1.0)), ((-4.0, EY1 - 1.0), (4.0, EY1 - 1.0))]
bm = bmesh.new()
for (x0, y0), (x1, y1) in WALLS:
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(L / 3.0))
    for k in range(n):
        f0, f1 = k / n, (k + 1) / n
        xa, ya = x0 + (x1 - x0) * f0, y0 + (y1 - y0) * f0
        xb, yb = x0 + (x1 - x0) * f1, y0 + (y1 - y0) * f1
        h = 3.6 + 1.2 * math.sin(k * 1.7 + x0) + rng.uniform(-0.6, 0.6)
        if rad(xa, ya) > RC - 1.5 or rad(xb, yb) > RC - 1.5:
            continue
        blk(bm, min(xa, xb) - 0.8, max(xa, xb) + 0.8, min(ya, yb) - 0.8, max(ya, yb) + 0.8, -0.2, h)
    for xs, ys in ((x0, y0), (x1, y1)):
        if rad(xs, ys) < RC - 3.0:
            blk(bm, xs - 1.8, xs + 1.8, ys - 1.8, ys + 1.8, -0.2, 5.6)
finish('enclosure', bm, M['htWall'], smooth_sides=False)

# ------------------------------------------------------------------ the rows of column stumps
bm, bb = bmesh.new(), bmesh.new()
for i in range(18):
    for j in range(18):
        x, y = -32.0 + 4.3 * i, -44.0 + 4.3 * j
        if rad(x, y) > RC - 4.0 or not (EX0 + 3 < x < EX1 - 2 and EY0 + 2 < y < EY1 - 3):
            continue
        if abs(x - TX) < H2 + 3.5 and abs(y - TY) < H2 + 3.5:
            continue
        if x > 1.5 and y > -3.5:
            continue
        h = rng.choice((1.4, 2.2, 2.8, 3.4, 3.8)) if (i * 7 + j * 3) % 9 else rng.uniform(5.2, 6.4)
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=14, radius1=0.6 * S, radius2=0.58 * S, depth=h * S,
                              matrix=Matrix.Translation(P(x, y, h / 2)))
        blk(bb, x - 0.9, x + 0.9, y - 0.9, y + 0.9, -0.1, 0.45)
finish('columns', bm, M['htColumn'])
finish('columnBases', bb, M['htColumn'], smooth_sides=False)

# ------------------------------------------------------------------ the Mausoleum of Mohammed V on its terrace
MX, MY, MT = 17.0, 12.0, 2.4          # its middle, the terrace's height
one('terrace', M['htMarble'], MX - 12.5, MX + 12.5, MY - 12.5, MY + 12.5, -0.2, MT)
one('terraceFloor', M['htFloor'], MX - 12.2, MX + 12.2, MY - 12.2, MY + 12.2, MT, MT + 0.05)
bm = bmesh.new()
for k in range(5):                                       # the steps down to the esplanade, front and side
    t = MT * (5 - k) / 5
    blk(bm, MX - 5.0, MX + 5.0, MY - 12.5 - 0.7 * (k + 1), MY - 12.5, -0.2, t)
    blk(bm, MX - 12.5 - 0.7 * (k + 1), MX - 12.5, MY - 4.0, MY + 4.0, -0.2, t)
finish('terraceSteps', bm, M['htMarble'], smooth_sides=False)
bm = bmesh.new()                                         # the terrace's low parapet, open at the steps
for (x0, x1, y0, y1) in ((MX - 12.5, MX - 5.0, MY - 12.5, MY - 12.0), (MX + 5.0, MX + 12.5, MY - 12.5, MY - 12.0),
                         (MX - 12.5, MX - 12.0, MY - 12.5, MY - 4.0), (MX - 12.5, MX - 12.0, MY + 4.0, MY + 12.5),
                         (MX + 12.0, MX + 12.5, MY - 12.5, MY + 12.5)):
    blk(bm, x0, x1, y0, y1, MT, MT + 0.9)
finish('terraceParapet', bm, M['htMarble'], smooth_sides=False)
MW, MH = 7.5, 11.0                                       # the mausoleum's half-width and wall height
Z1 = MT + 0.05
one('mausoleum', M['htMarble'], MX - MW, MX + MW, MY - MW, MY + MW, Z1, Z1 + MH)
one('mausoleumDado', M['htZellige'], MX - MW - 0.12, MX + MW + 0.12, MY - MW - 0.12, MY + MW + 0.12, Z1, Z1 + 1.3)
one('mausoleumFrieze', M['htFrieze'], MX - MW - 0.1, MX + MW + 0.1, MY - MW - 0.1, MY + MW + 0.1, Z1 + MH - 1.7, Z1 + MH - 0.4)
bm = bmesh.new()
for cx in (MX - MW, MX + MW):
    for cy in (MY - MW, MY + MW):
        blk(bm, cx - 0.8, cx + 0.8, cy - 0.8, cy + 0.8, Z1, Z1 + MH)
finish('mausoleumPiers', bm, M['htMarble'], smooth_sides=False)
one('mausoleumEaves', M['htCedar'], MX - MW - 1.3, MX + MW + 1.3, MY - MW - 1.3, MY + MW + 1.3, Z1 + MH - 0.5, Z1 + MH + 0.4)
bm = bmesh.new()                                         # the carved brackets under the eaves
for k in range(13):
    u = -MW + 0.6 + k * (2 * MW - 1.2) / 12
    for f in ((0, -1), (-1, 0), (1, 0), (0, 1)):
        nx, ny = f
        x, y = MX + nx * (MW + 0.5) - ny * u, MY + ny * (MW + 0.5) + nx * u
        blk(bm, x - (0.5 if nx else 0.18), x + (0.5 if nx else 0.18), y - (0.18 if nx else 0.5), y + (0.18 if nx else 0.5), Z1 + MH - 1.1, Z1 + MH - 0.5)
finish('mausoleumBrackets', bm, M['htCedar'], smooth_sides=False)
lathe('mausoleumRoof', M['htTile'], [((MW + 1.2) * math.sqrt(2) * S, 0.0), (0.0, 7.0 * S)], (0.0, 0.0, 0.0), segs=4, matrix=Matrix.Translation(P(MX, MY, Z1 + MH + 0.4)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
ZT = Z1 + MH + 0.4 + 7.0
lathe('mausoleumFinial', M['htGold'], [(0.0, 0.0), (0.35 * S, 0.0), (0.2 * S, 0.5 * S), (0.55 * S, 0.9 * S), (0.2 * S, 1.4 * S), (0.42 * S, 1.8 * S), (0.15 * S, 2.2 * S), (0.3 * S, 2.5 * S), (0.0, 3.0 * S)], P(MX, MY, ZT - 0.6), segs=16, smooth=True)
MF, MO = [], []
for f in ((0, -1), (-1, 0), (1, 0), (0, 1)):
    nx, ny = f
    for u in (-4.3, 0.0, 4.3):
        w, h = (3.0, 7.6) if u == 0 else (2.4, 6.4)
        c = P(MX + nx * MW - ny * u, MY + ny * MW + nx * u, Z1 + 1.3)
        MF.append((c.x, c.y, c.z - 0.2 * S, (w + 1.2) * S, (h + 0.9) * S, f, 'pointed'))
        MO.append((c.x, c.y, c.z, w * S, h * S, f, 'pointed'))
windows('mausoleumFrames', M['htMarble'], MF, depth=0.5 * S)
windows('mausoleumFrameLines', M['htFrieze'], [(x, y, z - 0.05 * S, w + 0.5 * S, h + 0.3 * S, f, s) for x, y, z, w, h, f, s in MO], depth=0.6 * S)
windows('mausoleumDoors', M['htDoor'], MO, depth=0.7 * S)

# the arcaded gallery behind the terrace
GY0, GY1 = MY + 13.5, MY + 18.5
one('gallery', M['htMarble'], MX - 13.0, MX + 13.0, GY0, GY1, -0.2, 6.5)
one('galleryRoof', M['htTile'], MX - 13.4, MX + 13.4, GY0 - 0.4, GY1 + 0.4, 6.5, 7.2)
GA = []
for k in range(9):
    u = MX - 11.6 + k * 2.9
    c = P(u, GY0, 0.4)
    GA.append((c.x, c.y, c.z, 1.9 * S, 4.4 * S, (0, -1), 'round'))
windows('galleryArches', M['htDark'], GA, depth=0.5 * S)

# ------------------------------------------------------------------ palms on the lawns round the edge
for k in range(200):
    a = rng.uniform(0, 2 * math.pi)
    r = rng.uniform(RC - 7.0, RC - 3.5)
    x, y = r * math.cos(a), r * math.sin(a)
    if EX0 - 2.5 < x < EX1 + 2.5 and EY0 - 2.5 < y < EY1 + 2.5:
        continue
    h = rng.uniform(8.0, 11.0)
    lathe(f'palm{k}', M['palmTrunk'], [(0.4 * S, 0.0), (0.3 * S, h * 0.5 * S), (0.27 * S, h * S), (0.0, h * S)], P(x, y, -0.3), segs=10, smooth=True)
    for fr in range(11):
        b = 2 * math.pi * fr / 11 + x
        tube(f'palm{k}Frond{fr}', M['frond'], [P(x, y, h), P(x + 2.0 * math.cos(b), y + 2.0 * math.sin(b), h + 0.9), P(x + 3.5 * math.cos(b), y + 3.5 * math.sin(b), h - 0.8)], 0.34 * S)

# ------------------------------------------------------------------ visitors, and the guards at the steps
SC = 1.75 * S / 0.075 * 1.5
k = 0
for t in range(500):
    x, y = rng.uniform(-32.0, 30.0), rng.uniform(-44.0, 26.0)
    if rad(x, y) > RC - 4.0 or (abs(x - TX) < H2 + 1.5 and abs(y - TY) < H2 + 1.5) or (x > MX - 15.0 and y > MY - 15.5):
        continue
    if abs(((x + 32.0) / 4.3) - round((x + 32.0) / 4.3)) < 0.35 and abs(((y + 44.0) / 4.3) - round((y + 44.0) / 4.3)) < 0.35:
        continue
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('blue', 'white', 'yellow', 'green', 'denim')), scale=SC, z=Z0)
    k += 1
    if k >= 16:
        break
for k, x in enumerate((MX - 6.2, MX + 6.2)):
    q = P(x, MY - 15.2, 0.0)
    person(f'guard{k}', q.x, q.y, 0.0, 'red', scale=SC, z=Z0)

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('hassan-tower')
