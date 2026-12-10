# Ellora's Kailasa Temple in the high-quality look (hq.py), laid out in metres: the temple cut down out of
# the basalt hillside in one piece, standing in the pit cut round it; the two-storey gateway in the rock
# screen across the pit's mouth; the Nandi pavilion on its tall plinth, joined to the temple's porch by a
# stone bridge, between the two victory pillars; the temple's plinth with its frieze, the pillared hall
# with its porches, and the shrine's stepped Dravidian tower of three storeys of little domed and
# barrel-roofed cells under its octagonal dome; the four smaller shrines on the plinth; the pit's cliff
# walls with their pillared cloisters one over another; other caves in the escarpment either side; the
# scrub on the plateau above, and visitors. The stone elephants are sculpture, so left out.
# Run: blender -b --factory-startup -P ellora.py -- ellora-1024.png 1024 ellora.blend [samples]
import os, sys, time
T0 = time.time()
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(222)
S = 0.025                       # scene units per metre

M['stone'] = material('kailasaStone', '#86705d', 0.86, vary='#947d68', vary_scale=22, bump=0.35, bump_scale=220)
M['stoneTop'] = material('kailasaTop', '#9a8670', 0.9, vary='#8c7864', vary_scale=30, bump=0.3, bump_scale=260)
M['carved'] = material('cloisterStone', '#6f6155', 0.88, vary='#7b6c5f', vary_scale=22, bump=0.35, bump_scale=220)
M['rock'] = layered('deccanBasalt', ['#52463d', '#6c5e51', '#483d35', '#796a5c', '#574a40'], scale=22.0, distortion=4.0, rough=0.9,
                    bump=0.6, bump_scale=70.0)
M['dark'] = material('caveDark', '#211b17', 0.9)
M['floor'] = material('pitFloor', '#b3a897', 0.92, vary='#a69b8a', vary_scale=14, bump=0.3, bump_scale=300)
M['path'] = material('dustPath', '#c4b49c', 0.95, vary='#b6a68e', vary_scale=18, bump=0.25, bump_scale=300)
M['grass'] = material('deccanGrass', '#a09b5b', 0.92, vary='#8f8c4f', vary_scale=22, bump=0.35, bump_scale=600)
M['grassGreen'] = material('deccanGreen', '#7e8f45', 0.9, vary='#899a4d', vary_scale=22, bump=0.35, bump_scale=600)
M['scrub'] = material('deccanScrub', '#5b7134', 0.8, vary='#6a7f40', vary_scale=40, bump=0.45, bump_scale=300)
M['scrubDark'] = material('deccanScrubDark', '#4a5e2c', 0.8, vary='#566b33', vary_scale=40, bump=0.45, bump_scale=300)
M['bark'] = material('scrubBark', '#5a4a3a', 0.85)
bpy.data.objects['turf'].data.materials[0] = M['floor']
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
XO, YO = 0.0, 2.0
RC = (PLINTH_R - 0.006) / S
PW, PB, SF = 24.0, 41.0, -44.0          # the pit's sides (+-), its back; the escarpment's face (the screen's front)


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def hill(u, v):
    """The hillside the temple was cut down out of, rising away from the escarpment, faded at the rim."""
    h = 8.0 + 23.0 * sst(SF, 36.0, v) - 0.15 * max(0.0, abs(u) - PW) + 0.6 * math.sin(u * 0.21 + 0.5) * math.sin(v * 0.17)
    r = math.hypot(u + XO, v + YO)
    return max(0.0, h) * (1.0 - sst(RC - 9.0, RC - 0.6, r))


def in_cut(u, v, m=1.5):
    """In the pit or in front of the escarpment (m metres into the rock faces' thickness)."""
    return v < SF + m or (abs(u) < PW + m and v < PB + m)


def ground_m(u, v):
    return 0.0 if in_cut(u, v) else hill(u, v)


def ground(x, y):
    return ground_m(x / S - XO, y / S - YO) * S


def pick(z, nz, x, y):
    u, v = x / S - XO, y / S - YO
    if in_cut(u, v, 0.0):
        return 2 if v < SF - 1.0 and abs(u) < 3.2 else 0
    return 3 if math.sin(u * 0.09 + 1.3) * math.sin(v * 0.11) + 0.35 * math.sin(u * 0.31 - v * 0.23) > 0.45 else 1


terrain('ground', ground, [M['floor'], M['grass'], M['path'], M['grassGreen']], pick, rings=150, segs=360)


# ------------------------------------------------------------------ helpers
def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def outline(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def offset_poly(pts, d):
    """A square-cornered outline (anticlockwise) grown by d on every side."""
    out = []
    for i in range(len(pts)):
        (ax, ay), (bx, by), (cx_, cy_) = pts[i - 1], pts[i], pts[(i + 1) % len(pts)]
        e1 = Vector((bx - ax, by - ay)).normalized()
        e2 = Vector((cx_ - bx, cy_ - by)).normalized()
        out.append((bx + (e1.y + e2.y) * d, by - (e1.x + e2.x) * d))
    return out


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def edges_of(pts):
    """Each side of an outline (anticlockwise): its ends, its outward normal and its length."""
    for i in range(len(pts)):
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % len(pts)]
        L = math.hypot(bx - ax, by - ay)
        yield (ax, ay), (bx, by), ((by - ay) / L, -(bx - ax) / L), L


def ribs(bm, pts, z0, z1, step, w, proj, centred=False, skip=None):
    """Pilasters (at the bays' ends) or piers (centred in the bays) standing proud of every side."""
    for (ax, ay), (bx, by), (nx, ny), L in edges_of(pts):
        k = max(1, round(L / step))
        tx, ty = (bx - ax) / L, (by - ay) / L
        for i in range(k if centred else k + 1):
            t = (i + 0.5) * L / k if centred else min(max(i * L / k, w / 2 + 0.03), L - w / 2 - 0.03)
            cx, cy = ax + tx * t, ay + ty * t
            if skip and skip(cx, cy):
                continue
            xs = (cx - tx * w / 2 - nx * 0.1, cx + tx * w / 2 + nx * proj)
            ys = (cy - ty * w / 2 - ny * 0.1, cy + ty * w / 2 + ny * proj)
            mbox(bm, min(xs), max(xs), min(ys), max(ys), z0, z1)


SPEC = []


def win(x, y, z, w, h, n, shape='rect'):
    q = P(x, y, z)
    SPEC.append((q.x, q.y, q.z, w * S, h * S, n, shape))


def niches(pts, z0, h, w, step, skip=None):
    """Dark niches centred in the bays of every side."""
    for (ax, ay), (bx, by), n, L in edges_of(pts):
        k = max(1, round(L / step))
        for i in range(k):
            t = (i + 0.5) * L / k
            cx, cy = ax + (bx - ax) / L * t, ay + (by - ay) / L * t
            if skip and skip(cx, cy):
                continue
            win(cx, cy, z0, w, h, n)


ROT8 = Matrix.Rotation(math.pi / 8, 4, 'Z')


def cone(bm, cx, cy, za, zb, r1, r2, segs=8, rot=ROT8):
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1 * S, radius2=r2 * S, depth=(zb - za) * S,
                          matrix=Matrix.Translation(P(cx, cy, (za + zb) / 2)) @ rot)


def kuta(bm, cx, cy, z0, s):
    """A little square cell of a parapet under its octagonal domed roof and finial."""
    mbox(bm, cx - s / 2, cx + s / 2, cy - s / 2, cy + s / 2, z0 - 0.06, z0 + 0.55 * s)
    cone(bm, cx, cy, z0 + 0.55 * s, z0 + 0.75 * s, 0.64 * s, 0.56 * s)
    cone(bm, cx, cy, z0 + 0.75 * s, z0 + 1.12 * s, 0.56 * s, 0.16 * s)
    cone(bm, cx, cy, z0 + 1.1 * s, z0 + 1.4 * s, 0.1 * s, 0.02 * s)


def shala(bm, cx, cy, z0, L, w, along):
    """A little barrel-roofed cell, its vault's ends standing a hair proud, three finials on its ridge."""
    if along == 'x':
        mbox(bm, cx - L / 2, cx + L / 2, cy - w / 2, cy + w / 2, z0 - 0.06, z0 + 0.5 * w)
        rot = Matrix.Rotation(math.pi / 2, 4, 'Y')
        tops = [(cx + f * L / 3, cy) for f in (-1, 0, 1)]
    else:
        mbox(bm, cx - w / 2, cx + w / 2, cy - L / 2, cy + L / 2, z0 - 0.06, z0 + 0.5 * w)
        rot = Matrix.Rotation(math.pi / 2, 4, 'X')
        tops = [(cx, cy + f * L / 3) for f in (-1, 0, 1)]
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=0.56 * w * S, radius2=0.56 * w * S, depth=(L + 0.14) * S,
                          matrix=Matrix.Translation(P(cx, cy, z0 + 0.5 * w)) @ rot)
    for tx, ty in tops:
        cone(bm, tx, ty, z0 + 1.035 * w, z0 + 1.385 * w, 0.12 * w, 0.02 * w)


def hara(bm, cx, cy, a, b, z0, s, skip=()):
    """The parapet of little cells round a roof of half-sides a and b: domed cells at the corners, a
    barrel-roofed one in the middle of each side, smaller domed ones between, on a low wall."""
    c = s / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            kuta(bm, cx + sx * (a - c), cy + sy * (b - c), z0, s)
    for half, other, along in ((a, b, 'x'), (b, a, 'y')):
        L = min(2.0 * s, 2 * (half - s) - 0.8 * s)
        for sg in (-1, 1):
            px, py = (cx, cy + sg * (other - c)) if along == 'x' else (cx + sg * (other - c), cy)
            side = ('south' if sg < 0 else 'north') if along == 'x' else ('west' if sg < 0 else 'east')
            if L > 0.9 * s and side not in skip:
                shala(bm, px, py, z0, L, 0.92 * s, along)
            g0, g1 = L / 2 + 0.15 * s, half - s - 0.15 * s
            k = int((g1 - g0) / (1.05 * s))
            for j in range(k):
                t = g0 + (j + 0.5) * (g1 - g0) / k
                for e in (-1, 1):
                    qx, qy = (px + e * t, py) if along == 'x' else (px, py + e * t)
                    kuta(bm, qx, qy, z0, 0.72 * s)
    for sg in (-1, 1):
        mbox(bm, cx - a + c, cx + a - c, cy + sg * (b - c) - 0.18 * s, cy + sg * (b - c) + 0.18 * s, z0 - 0.06, z0 + 0.32 * s)
        mbox(bm, cx + sg * (a - c) - 0.18 * s, cx + sg * (a - c) + 0.18 * s, cy - b + c, cy + b - c, z0 - 0.06, z0 + 0.32 * s)


def stone_object(name, bm, side, top):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.normal_update()
        f.material_index = 1 if f.normal.z > 0.9 else 0
    return multi(name, bm, [side, top], smooth=False)


# ------------------------------------------------------------------ the cliffs of the pit and the escarpment
def rock_strip(bm, a, b, normal, depth=3.0, lift=0.15, step=0.8):
    """A cliff cut straight down into the hill from a to b (each (u, v)), its face turned to `normal`,
    capped `depth` metres back into the hill, the cap following the ground, so the cut's edge is clean."""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    n = max(1, int(math.ceil(L / step)))
    nx, ny = normal
    cols = []
    for i in range(n + 1):
        t = i / n
        u, v = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        col = [bm.verts.new(P(u, v, -0.3))]
        for d in (0.0, 0.6, 1.5, depth):
            uu, vv = u - nx * d, v - ny * d
            col.append(bm.verts.new(P(uu, vv, hill(uu, vv) + lift)))
        col.append(bm.verts.new(P(u - nx * depth, v - ny * depth, -0.3)))
        cols.append(col)
    for c0, c1 in zip(cols, cols[1:]):
        m = len(c0)
        for k in range(m):
            f = bm.faces.new((c0[k], c1[k], c1[(k + 1) % m], c0[(k + 1) % m]))
            f.material_index = 1 if k in (2, 3) else 0
    for c in (cols[0], cols[-1]):
        bm.faces.new(c)


EDGE_U = math.sqrt((RC - 0.5) ** 2 - (SF + YO) ** 2) - 0.5     # how far the escarpment runs before the rim
cliff = bmesh.new()
rock_strip(cliff, (-PW, SF + 2.9), (-PW, PB + 3.0), (1.0, 0.0))
rock_strip(cliff, (PW, SF + 2.9), (PW, PB + 3.0), (-1.0, 0.0))
rock_strip(cliff, (-PW - 3.0, PB), (PW + 3.0, PB), (0.0, -1.0))
rock_strip(cliff, (-EDGE_U, SF), (-PW, SF), (0.0, -1.0))
rock_strip(cliff, (PW, SF), (EDGE_U, SF), (0.0, -1.0))
multi('cliffs', cliff, [M['rock'], M['grass']], smooth=False)


def lin_box(bm, a, b, normal, d0, d1, z0, z1):
    xs = [a[0] + normal[0] * d0, a[0] + normal[0] * d1, b[0] + normal[0] * d0, b[0] + normal[0] * d1]
    ys = [a[1] + normal[1] * d0, a[1] + normal[1] * d1, b[1] + normal[1] * d0, b[1] + normal[1] * d1]
    mbox(bm, min(xs), max(xs), min(ys), max(ys), z0, z1)


def gallery(bm, a, b, normal, z0, h, bay=3.4, ow=2.5):
    """A pillared cloister cut into a cliff from a to b, the face turned to `normal`: a dark opening in
    each bay, square pillars between, a lintel over it and (raised ones) a ledge under it."""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    tx, ty = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx, ny = normal
    k = max(1, round(L / bay))
    st = L / k
    lin_box(bm, a, b, normal, -0.1, 1.0, z0 + h, z0 + h + 0.8)
    if z0 > 1.0:
        lin_box(bm, a, b, normal, -0.1, 1.1, z0 - 0.7, z0)
    for i in range(k):
        win(a[0] + tx * (i + 0.5) * st, a[1] + ty * (i + 0.5) * st, z0 + 0.02, min(ow, st - 0.9), h - 0.1, normal)
    for i in range(k + 1):
        px, py = a[0] + tx * i * st + nx * 0.55, a[1] + ty * i * st + ny * 0.55
        mbox(bm, px - 0.4, px + 0.4, py - 0.4, py + 0.4, z0 - (0.25 if z0 < 1.0 else 0.05), z0 + h + 0.05)


cl = bmesh.new()
gallery(cl, (PW, -36.0), (PW, 38.0), (-1.0, 0.0), 0.0, 4.8)                 # the east side, three storeys at the back
gallery(cl, (PW, -10.0), (PW, 38.0), (-1.0, 0.0), 8.6, 3.8)
gallery(cl, (PW, 14.0), (PW, 38.0), (-1.0, 0.0), 16.8, 3.4)
gallery(cl, (-PW, -36.0), (-PW, 38.0), (1.0, 0.0), 0.0, 4.8)                # the west side
gallery(cl, (-PW, -10.0), (-PW, 38.0), (1.0, 0.0), 8.6, 3.8)
gallery(cl, (-21.0, PB), (21.0, PB), (0.0, -1.0), 0.0, 4.8)                 # the back
gallery(cl, (-18.0, PB), (18.0, PB), (0.0, -1.0), 8.6, 3.8)
gallery(cl, (-14.0, PB), (14.0, PB), (0.0, -1.0), 16.8, 3.4)
for sg in (-1, 1):                                                          # caves in the escarpment either side
    gallery(cl, (sg * 30.5, SF), (sg * 35.5, SF), (0.0, -1.0), 0.0, 3.0, bay=2.5, ow=1.7)
stone_object('cloisters', cl, M['carved'], M['carved'])

# ------------------------------------------------------------------ the rock screen and its gateway
t = bmesh.new()
mbox(t, -PW, PW, SF, SF + 4.0, -0.3, 5.9)
mbox(t, -PW, PW, SF - 0.4, SF + 4.4, 5.5, 6.5)
mbox(t, -PW, PW, SF - 0.3, SF + 4.3, -0.3, 0.7)
gate = outline(-6.5, 6.5, SF - 1.6, SF + 5.6)
for sg in (-1, 1):
    side = outline(7.2, 23.6, SF, SF + 4.0) if sg > 0 else outline(-23.6, -7.2, SF, SF + 4.0)
    ribs(t, side, 0.7, 5.5, 2.2, 0.6, 0.2, skip=lambda x, y: y > SF + 0.5 or abs(x) > 23.5)
    niches(side, 1.4, 3.0, 1.0, 2.2, skip=lambda x, y: y > SF + 0.5)
    for k in range(8):
        kuta(t, sg * (8.2 + k * 2.15), SF + 2.0, 6.5, 1.0)
prism(t, gate, -0.3, 8.6)
prism(t, offset_poly(gate, 0.3), -0.3, 0.75)
ribs(t, gate, 0.75, 7.8, 1.6, 0.55, 0.2, skip=lambda x, y: abs(x) < 2.2 and y < SF)
prism(t, offset_poly(gate, 0.6), 7.8, 8.9)
upper = outline(-5.0, 5.0, SF - 0.8, SF + 4.8)
prism(t, upper, 8.8, 11.6)
ribs(t, upper, 9.2, 11.0, 1.6, 0.45, 0.15)
prism(t, offset_poly(upper, 0.5), 11.0, 11.9)
shala(t, 0.0, SF + 2.0, 11.9, 8.4, 3.6, 'x')
win(0.0, SF - 1.6, 0.0, 3.2, 5.0, (0.0, -1.0), 'round')
win(0.0, SF + 5.6, 0.0, 3.2, 5.0, (0.0, 1.0), 'round')
for u in (-3.0, 0.0, 3.0):
    win(u, SF - 0.8, 9.4, 0.9, 1.6, (0.0, -1.0))

# ------------------------------------------------------------------ the Nandi pavilion, its bridge and the victory pillars
NP = outline(-5.0, 5.0, -29.0, -21.0)
prism(t, offset_poly(NP, 0.4), -0.2, 0.8)
prism(t, NP, -0.2, 6.4)
prism(t, offset_poly(NP, 0.3), 1.0, 1.5)
ribs(t, NP, 1.5, 5.2, 2.0, 0.8, 0.25, centred=True)
prism(t, offset_poly(NP, 0.25), 5.2, 5.6)
prism(t, offset_poly(NP, 0.5), 6.1, 7.2)
NV = outline(-4.0, 4.0, -28.0, -22.0)
prism(t, offset_poly(NV, 0.25), 7.1, 7.7)
prism(t, NV, 7.1, 12.0)
ribs(t, NV, 7.7, 11.4, 2.0, 0.6, 0.2, skip=lambda x, y: abs(x) < 1.2 or abs(y + 25.0) < 0.8)
prism(t, offset_poly(NV, 0.6), 11.4, 12.4)
hara(t, 0.0, -25.0, 4.3, 3.3, 12.4, 1.1)
mbox(t, -2.0, 2.0, -26.4, -23.6, 12.3, 13.0)
win(0.0, -28.0, 7.65, 1.8, 3.4, (0.0, -1.0), 'round')
win(0.0, -22.0, 7.65, 1.8, 3.4, (0.0, 1.0), 'round')
for sg in (-1, 1):
    win(sg * 4.0, -25.0, 8.4, 1.1, 2.4, (sg, 0.0), 'round')
mbox(t, -1.9, 1.9, -20.9, -15.2, 6.2, 7.15)                                  # the bridge to the temple's porch
for sg in (-1, 1):
    mbox(t, sg * 1.5 - 0.2, sg * 1.5 + 0.2, -20.9, -15.2, 7.1, 8.1)
SQ = Matrix.Rotation(math.pi / 4, 4, 'Z')
for sg in (-1, 1):                                                           # the dhvajastambhas
    cx, cy = sg * 12.5, -25.0
    mbox(t, cx - 1.3, cx + 1.3, cy - 1.3, cy + 1.3, -0.2, 1.6)
    mbox(t, cx - 1.5, cx + 1.5, cy - 1.5, cy + 1.5, -0.2, 0.5)
    cone(t, cx, cy, 1.5, 13.0, 0.75 * math.sqrt(2), 0.64 * math.sqrt(2), segs=4, rot=SQ)
    for z in (4.5, 8.0, 11.5):
        mbox(t, cx - 0.95, cx + 0.95, cy - 0.95, cy + 0.95, z, z + 0.5)
    mbox(t, cx - 1.1, cx + 1.1, cy - 1.1, cy + 1.1, 13.0, 13.5)
    cone(t, cx, cy, 13.5, 14.3, 1.0, 0.7)
    mbox(t, cx - 0.9, cx + 0.9, cy - 0.9, cy + 0.9, 14.3, 14.8)
    cone(t, cx, cy, 14.8, 15.8, 0.5, 0.12)

# ------------------------------------------------------------------ the temple's plinth
PL = [(-15.0, -11.0), (-5.0, -11.0), (-5.0, -15.0), (5.0, -15.0), (5.0, -11.0), (15.0, -11.0), (15.0, 31.0), (-15.0, 31.0)]
prism(t, offset_poly(PL, 0.5), -0.2, 0.9)
prism(t, PL, -0.2, 7.0)
prism(t, offset_poly(PL, 0.35), 1.1, 1.7)
ribs(t, PL, 1.7, 5.6, 2.4, 1.0, 0.3, centred=True)
prism(t, offset_poly(PL, 0.3), 5.6, 6.1)
prism(t, offset_poly(PL, 0.6), 6.5, 7.6)

# ------------------------------------------------------------------ the hall, its porches and the vestibule
MH = outline(-11.0, 11.0, -10.0, 9.0)
prism(t, offset_poly(MH, 0.3), 7.5, 8.3)
prism(t, MH, 7.5, 14.4)
ribs(t, MH, 8.3, 13.8, 2.4, 0.7, 0.25, skip=lambda x, y: (abs(x) < 5.2 and y < -9.0) or (abs(x) > 10.5 and abs(y) < 4.6) or y > 8.5)
prism(t, offset_poly(MH, 0.9), 13.6, 15.0)
hara(t, 0.0, -0.5, 11.4, 9.9, 15.0, 1.7, skip=('north',))
win(0.0, -10.0, 7.6, 2.4, 4.8, (0.0, -1.0), 'round')
niches(MH, 8.9, 3.6, 1.0, 2.4, skip=lambda x, y: (abs(x) < 5.6 and y < -9.0) or (abs(x) > 10.5 and abs(y) < 5.0) or y > 8.5)
for sg in (-1, 1):
    win(sg * 11.0, 0.0, 7.6, 2.2, 4.6, (sg, 0.0), 'round')
    for v in (-3.5, -1.15, 1.15, 3.5):                                       # the side porches
        cx = sg * 13.5
        mbox(t, cx - 0.4, cx + 0.4, v - 0.4, v + 0.4, 7.5, 12.6)
        mbox(t, cx - 0.6, cx + 0.6, v - 0.6, v + 0.6, 12.4, 13.0)
    x0, x1 = (10.8, 14.4) if sg > 0 else (-14.4, -10.8)
    mbox(t, x0, x1, -4.4, 4.4, 13.0, 13.8)
    kuta(t, sg * 13.85, -3.85, 13.8, 0.9)
    kuta(t, sg * 13.85, 3.85, 13.8, 0.9)
    shala(t, sg * 13.85, 0.0, 13.8, 3.0, 0.9, 'y')
for u in (-3.8, -1.3, 1.3, 3.8):                                             # the front porch
    mbox(t, u - 0.4, u + 0.4, -14.4, -13.6, 7.5, 12.4)
    mbox(t, u - 0.6, u + 0.6, -14.6, -13.4, 12.2, 12.8)
mbox(t, -5.0, 5.0, -14.8, -9.6, 12.8, 13.5)
kuta(t, -4.45, -14.25, 13.5, 1.0)
kuta(t, 4.45, -14.25, 13.5, 1.0)
shala(t, 0.0, -14.25, 13.5, 3.4, 1.0, 'x')
AN = outline(-5.5, 5.5, 8.5, 12.5)
prism(t, AN, 7.5, 14.4)
prism(t, offset_poly(AN, 0.6), 13.6, 14.9)
shala(t, 0.0, 10.9, 14.9, 3.0, 3.0, 'y')

# ------------------------------------------------------------------ the shrine's tower
VC = (0.0, 20.0)


def tier(bm, half, z0, z1, band, pil_step, pil_w, pil_proj, cornice, cz0, cz1, hz, hs, skip=()):
    pts = outline(VC[0] - half, VC[0] + half, VC[1] - half, VC[1] + half)
    prism(bm, offset_poly(pts, pil_proj), z0, z0 + band)
    prism(bm, pts, z0, z1)
    ribs(bm, pts, z0 + band, cz0 - 0.1, pil_step, pil_w, pil_proj)
    prism(bm, offset_poly(pts, cornice), cz0, cz1)
    hara(bm, VC[0], VC[1], half + cornice - 0.5 * cornice, half + cornice - 0.5 * cornice, hz, hs, skip=skip)
    return pts


T1 = tier(t, 8.0, 7.5, 15.8, 0.8, 2.3, 0.75, 0.3, 0.9, 15.4, 16.6, 16.6, 1.9, skip=('south',))
for (ax, ay), (bx, by), n, L in edges_of(T1):                               # seven bays a side: a big niche in the middle one
    if n[1] > -0.5:
        tx, ty = (bx - ax) / L, (by - ay) / L
        mx, my = (ax + bx) / 2, (ay + by) / 2
        win(mx, my, 9.2, 1.3, 4.8, n, 'round')
        for o in (-4.57, 4.57):
            win(mx + tx * o, my + ty * o, 9.6, 1.1, 3.8, n)
T2 = tier(t, 6.0, 16.5, 20.6, 0.6, 1.8, 0.6, 0.25, 0.75, 19.9, 21.0, 21.0, 1.5)
niches(T2, 17.6, 2.4, 1.0, 12.0)
T3 = tier(t, 4.5, 20.9, 24.4, 0.5, 1.8, 0.5, 0.2, 0.6, 23.8, 24.7, 24.7, 1.2)
niches(T3, 21.9, 1.8, 0.9, 9.0)
mbox(t, -3.0, 3.0, 17.0, 23.0, 24.6, 25.8)
mbox(t, -3.4, 3.4, 16.6, 23.4, 25.7, 26.3)
cone(t, 0.0, 20.0, 26.2, 27.4, 2.5, 2.5)
for k in range(4):                                                           # the dome's four little gables
    a = k * math.pi / 2
    ca, sa = math.cos(a), math.sin(a)
    pts = [(-1.0, 27.3), (1.0, 27.3)] + [(1.0 * math.cos(math.pi * j / 10), 28.3 + 1.0 * math.sin(math.pi * j / 10)) for j in range(11)]
    front = [t.verts.new(P(ca * 3.85 - sa * w, 20.0 + sa * 3.85 + ca * w, z)) for w, z in pts]
    back = [t.verts.new(P(ca * 2.3 - sa * w, 20.0 + sa * 2.3 + ca * w, z)) for w, z in pts]
    add_prism(t, front, back)
    win(ca * 3.85, 20.0 + sa * 3.85, 27.6, 0.9, 1.5, (ca, sa), 'round')
stone_object('kailasa', t, M['stone'], M['stoneTop'])
dome_base = P(0.0, 20.0, 0.0)
lathe('dome', M['stone'], [(r * S, (z - 0.0) * S) for r, z in ((2.6, 27.3), (3.5, 27.5), (3.85, 28.2), (3.8, 29.1), (3.35, 30.0), (2.5, 30.7),
                                                                (1.3, 31.2), (0.45, 31.35))],
      dome_base, segs=8, matrix=Matrix.Translation(dome_base) @ ROT8 @ Matrix.Translation(-dome_base))
lathe('kalasha', M['stoneTop'], [(r * S, z * S) for r, z in ((0.5, 31.3), (0.72, 31.6), (0.8, 31.95), (0.62, 32.3), (0.28, 32.5), (0.34, 32.7),
                                                             (0.18, 33.0), (0.05, 33.4))], dome_base, segs=20, smooth=True)

# ------------------------------------------------------------------ the four smaller shrines on the plinth
sm = bmesh.new()
for cx in (-12.0, 12.0):
    for cy in (15.5, 27.0):
        pts = outline(cx - 1.8, cx + 1.8, cy - 1.8, cy + 1.8)
        prism(sm, offset_poly(pts, 0.2), 7.5, 8.0)
        prism(sm, pts, 7.5, 11.6)
        ribs(sm, pts, 8.0, 11.1, 3.6, 0.45, 0.15)
        prism(sm, offset_poly(pts, 0.4), 11.2, 12.0)
        cone(sm, cx, cy, 12.0, 12.6, 2.0, 1.75)
        cone(sm, cx, cy, 12.6, 13.7, 1.75, 0.4)
        cone(sm, cx, cy, 13.6, 14.3, 0.25, 0.03)
        for (ax, ay), (bx, by), n, L in edges_of(pts):
            win((ax + bx) / 2, (ay + by) / 2, 8.6, 0.9, 2.2, n, 'round')
stone_object('shrines', sm, M['stone'], M['stoneTop'])

# ------------------------------------------------------------------ scrub on the plateau, and visitors
crowns, darkc, bushes, trunks = [], [], [], bmesh.new()
placed = tries = 0
while placed < 95 and tries < 8000:
    tries += 1
    u, v = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    rad = rng.uniform(1.6, 3.0)
    if math.hypot(u + XO, v + YO) > RC - rad - 1.2 or in_cut(u, v, 3.0 + rad):
        continue
    h0 = hill(u, v)
    if h0 < 3.0:
        continue
    zc = h0 + 1.2 + rad * 0.8
    q = P(u, v, zc)
    (crowns if rng.random() < 0.6 else darkc).append(((q.x, q.y, q.z), rad * S, rng.uniform(0.75, 0.9)))
    bmesh.ops.create_cone(trunks, cap_ends=True, cap_tris=False, segments=6, radius1=0.25 * S, radius2=0.18 * S, depth=(zc - h0 + 0.3) * S,
                          matrix=Matrix.Translation(P(u, v, (h0 - 0.3 + zc) / 2)))
    placed += 1
placed = tries = 0
while placed < 150 and tries < 8000:
    tries += 1
    u, v = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    rad = rng.uniform(0.7, 1.3)
    if math.hypot(u + XO, v + YO) > RC - rad - 0.8 or in_cut(u, v, 1.6 + rad):
        continue
    h0 = hill(u, v)
    if h0 < 1.0:
        continue
    q = P(u, v, h0 + rad * 0.45)
    bushes.append(((q.x, q.y, q.z), rad * S, rng.uniform(0.6, 0.8)))
    placed += 1
for u, v, rad in ((-19.0, -51.0, 2.4), (20.0, -52.0, 2.2), (-27.0, -49.5, 2.0), (28.0, -48.5, 2.1)):   # by the forecourt
    zc = 1.2 + rad * 0.8
    q = P(u, v, zc)
    crowns.append(((q.x, q.y, q.z), rad * S, 0.85))
    bmesh.ops.create_cone(trunks, cap_ends=True, cap_tris=False, segments=6, radius1=0.25 * S, radius2=0.18 * S, depth=(zc + 0.3) * S,
                          matrix=Matrix.Translation(P(u, v, (zc - 0.3) / 2)))
finish('trunks', trunks, M['bark'])
blob_cloud('scrub', M['scrub'], crowns, subdivisions=2)
blob_cloud('scrubDark', M['scrubDark'], darkc, subdivisions=2)
blob_cloud('bushes', M['scrubDark'], bushes, subdivisions=1)
for i, (u, v, z, rot, shirt) in enumerate(((-15.0, -33.0, 0.0, 0.4, 'red'), (-12.0, -14.0, 0.0, 2.1, 'white'), (17.0, -6.0, 0.0, 3.3, 'yellow'),
                                           (18.0, 9.0, 0.0, 1.2, 'blue'), (-18.0, 6.0, 0.0, 4.4, 'green'), (6.0, -35.0, 0.0, 0.2, 'white'),
                                           (-3.0, -35.5, 0.0, 2.8, 'denim'), (14.0, -30.0, 0.0, 5.0, 'red'), (-1.5, -13.2, 7.6, 1.6, 'yellow'),
                                           (2.0, -12.4, 7.6, 4.0, 'white'), (0.6, -18.0, 7.15, 1.4, 'blue'), (1.5, -48.0, 0.0, 1.5, 'red'),
                                           (-2.0, -51.0, 0.0, 4.6, 'white'), (6.0, -53.0, 0.0, 1.9, 'green'), (-9.0, -47.0, 0.0, 0.8, 'denim'))):
    q = P(u, v, z)
    person(f'visitor{i}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

windows('openings', M['dark'], SPEC, depth=0.003)
print(f'  BUILT in {time.time() - T0:.1f}s; escarpment caves stand on hill {hill(-33.0, SF):.1f} m and {hill(33.0, SF):.1f} m')

R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('ellora')
