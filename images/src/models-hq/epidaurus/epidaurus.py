# The theatre of Epidaurus in the high-quality look (hq.py), laid out in metres: the great fan of pale
# limestone seats cut into the slope of Mount Kynortion, rising in 34 rows to the walkway part-way up
# (the diazoma) and in 21 steeper rows above it, the stairways dividing the lower rows into 12 wedges
# and the upper into 22; the round orchestra of beaten earth in its white stone kerb with the altar's
# base at its middle, the drain and walkway round it; the sloping retaining walls at the fan's ends; the
# stage building's ruined foundations, the stumps of the proskenion's columns and the blocks laid out
# behind; the restored gateway of two doors across the west passage; the Aleppo pines and maquis of
# the hillside, and visitors (one trying the acoustics at the middle).
# Run: blender -b --factory-startup -P epidaurus.py -- epidaurus-1024.png 1024 epidaurus.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1988)
S = 0.019                       # scene units per metre


def ashlar(name, base, mortar, vary, w, h, rough=0.82):
    """Coursed ashlar on every face: blocks w x h metres, laid on x and z on the faces turned to y, on
    y and z on those turned to x, and as paving on the tops."""
    mat = material(name, base, rough, vary=vary, vary_scale=12)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    cols, facs = [], []
    for a, b in (('X', 'Z'), ('Y', 'Z'), ('X', 'Y')):
        comb = n.new('ShaderNodeCombineXYZ')
        l.new(sep.outputs[a], comb.inputs['X'])
        l.new(sep.outputs[b], comb.inputs['Y'])
        br = n.new('ShaderNodeTexBrick')
        br.inputs['Color1'].default_value = (1, 1, 1, 1)
        br.inputs['Color2'].default_value = (0.86, 0.85, 0.83, 1)
        br.inputs['Mortar'].default_value = lin(mortar)
        br.inputs['Scale'].default_value = 1.0
        br.inputs['Mortar Size'].default_value = 0.07 * S
        br.inputs['Brick Width'].default_value = w * S
        br.inputs['Row Height'].default_value = h * S
        l.new(comb.outputs['Vector'], br.inputs['Vector'])
        cols.append(br.outputs['Color'])
        facs.append(br.outputs['Fac'])
    nsep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Normal'], nsep.inputs['Vector'])           # the object's own normal, as the blocks are laid in its space
    pick = []
    for axis in ('X', 'Z'):
        ab = n.new('ShaderNodeMath')
        ab.operation = 'ABSOLUTE'
        l.new(nsep.outputs[axis], ab.inputs[0])
        gt = n.new('ShaderNodeMath')
        gt.operation = 'GREATER_THAN'
        gt.inputs[1].default_value = 0.5
        l.new(ab.outputs[0], gt.inputs[0])
        pick.append(gt.outputs[0])

    def choose(kind, outs):
        m1 = n.new('ShaderNodeMix')
        m1.data_type = kind
        l.new(pick[0], m1.inputs['Factor'])
        key = 'A' if kind == 'RGBA' else 2
        sa, sb = (m1.inputs['A'], m1.inputs['B']) if kind == 'RGBA' else (m1.inputs[2], m1.inputs[3])
        l.new(outs[0], sa)
        l.new(outs[1], sb)
        m2 = n.new('ShaderNodeMix')
        m2.data_type = kind
        l.new(pick[1], m2.inputs['Factor'])
        ta, tb = (m2.inputs['A'], m2.inputs['B']) if kind == 'RGBA' else (m2.inputs[2], m2.inputs[3])
        l.new(m1.outputs['Result'] if kind == 'RGBA' else m1.outputs[0], ta)
        l.new(outs[2], tb)
        return m2.outputs['Result'] if kind == 'RGBA' else m2.outputs[0]

    colour = choose('RGBA', cols)
    fac = choose('FLOAT', facs)
    mul = n.new('ShaderNodeMix')
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    src = bsdf.inputs['Base Color'].links[0].from_socket
    l.new(src, mul.inputs['A'])
    l.new(colour, mul.inputs['B'])
    l.new(mul.outputs['Result'], bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.invert = True
    bump.inputs['Strength'].default_value = 0.55
    bump.inputs['Distance'].default_value = 0.0015
    l.new(fac, bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


M['seat'] = material('seatStone', '#cbc3af', 0.82, vary='#b8af9b', vary_scale=22, bump=0.3, bump_scale=500)
M['riser'] = material('riserStone', '#a59c88', 0.88, vary='#958c78', vary_scale=22, bump=0.3, bump_scale=500)
M['stair'] = material('stairStone', '#c6bca6', 0.85, vary='#b3a993', vary_scale=22, bump=0.3, bump_scale=500)
M['kerb'] = material('kerbStone', '#e8e2d3', 0.6, vary='#dcd5c3', vary_scale=30, bump=0.15, bump_scale=300)
M['drain'] = material('drainStone', '#8c8370', 0.9)
M['walk'] = material('walkStone', '#cbc1aa', 0.85, vary='#b9af97', vary_scale=40, bump=0.25, bump_scale=600)
M['orchestra'] = material('beatenEarth', '#cdb68c', 0.95, vary='#c2a97e', vary_scale=18, bump=0.25, bump_scale=900)
M['wall'] = ashlar('wallCourses', '#c4bba6', '#a39a86', '#d0c7b2', 1.2, 0.5)
M['column'] = material('columnStone', '#d9d1c0', 0.6, vary='#ccc3b0', vary_scale=20, bump=0.1, bump_scale=200)
M['plaza'] = material('plazaEarth', '#cbb791', 0.95, vary='#bea983', vary_scale=40, bump=0.3, bump_scale=700)
M['hillGrass'] = material('dryGrass', '#8f9a55', 0.95, vary='#7f8b49', vary_scale=35, bump=0.45, bump_scale=600)
M['meadow'] = material('meadow', '#a3a060', 0.95, vary='#959458', vary_scale=30, bump=0.4, bump_scale=700)
M['hillEarth'] = material('hillEarth', '#a8896a', 0.95, vary='#97795c', vary_scale=40, bump=0.5, bump_scale=500)
M['pine'] = material('alepPine', '#4d6a34', 0.75, vary='#5b783c', vary_scale=60, bump=0.45, bump_scale=300)
M['maquis'] = material('maquis', '#62783c', 0.8, vary='#71874a', vary_scale=60, bump=0.4, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['meadow']
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
XO, YO = 0.0, -12.0             # the orchestra's middle, from the plan's
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


# ------------------------------------------------------------------ the seats
R1, D1, H1, N1 = 12.0, 0.75, 0.38, 34           # the lower rows: first radius, depth, rise, count
R_DZ0 = R1 + N1 * D1                            # the diazoma, the walkway between the two
Z_DZ = N1 * H1
R_DZ1 = R_DZ0 + 1.9
D2, H2, N2 = 0.80, 0.45, 21                     # the upper rows
R_TOP = R_DZ1 + N2 * D2
Z_TOP = Z_DZ + N2 * H2
HW, GAP = 0.36, 0.04                            # a stairway's half width, and the joint beside it


def end_angle(r):
    """The fan's right-hand end (degrees), the retaining wall's line: a little over a half circle at
    the bottom, closing in towards the top."""
    return -15.0 + 11.0 * (min(max(r, R1), R_TOP) - R1) / (R_TOP - R1)


def seat_env(r):
    """The seats' slope, smoothed (metres above the orchestra)."""
    if r < R1:
        return 0.0
    if r < R_DZ0:
        return (r - R1) / D1 * H1
    if r < R_DZ1:
        return Z_DZ - 0.12
    if r < R_TOP:
        return Z_DZ + (r - R_DZ1) / D2 * H2
    return Z_TOP


def fan_piece(bm, prof, lo, hi, n):
    """A profile of (radius, height) swept round between angle functions lo(r) and hi(r) (radians)."""
    rings = []
    for k in range(n + 1):
        t = k / n
        ring = []
        for r, z in prof:
            a = lo(r) + (hi(r) - lo(r)) * t
            ring.append(bm.verts.new(P(r * math.cos(a), r * math.sin(a), z)))
        rings.append(ring)
    m = len(prof)
    for A, B in zip(rings, rings[1:]):
        for i in range(m):
            j = (i + 1) % m
            bm.faces.new((A[i], A[j], B[j], B[i]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))


def stepped(r0, d, h, n, z0, base):
    prof = [(r0, base)]
    for i in range(n):
        prof += [(r0 + i * d, z0 + (i + 1) * h), (r0 + (i + 1) * d, z0 + (i + 1) * h)]
    prof.append((r0 + n * d, base))
    return prof


def stair_piece(bm, theta, prof):
    c, s_ = math.cos(theta), math.sin(theta)
    sides = []
    for l in (-HW, HW):
        sides.append([bm.verts.new(P(s * c - l * s_, s * s_ + l * c, z)) for s, z in prof])
    m = len(prof)
    for i in range(m):
        j = (i + 1) % m
        bm.faces.new((sides[0][i], sides[0][j], sides[1][j], sides[1][i]))
    bm.faces.new(sides[0])
    bm.faces.new(list(reversed(sides[1])))


def right_end(r):
    return math.radians(end_angle(r))


def left_end(r):
    return math.radians(180.0 - end_angle(r))


def build_section(name, prof, stair_prof, axes_deg, segs_per_rad):
    seats = bmesh.new()
    stairs = bmesh.new()
    axes = [math.radians(a) for a in axes_deg]
    bounds = [right_end] + [(lambda r, a=a: a) for a in axes] + [left_end]
    for k in range(len(bounds) - 1):
        lo_b, hi_b = bounds[k], bounds[k + 1]
        lo = (lambda r, f=lo_b, st=k > 0: f(r) + (math.asin((HW + GAP) / r) if st else 0.0))
        hi = (lambda r, f=hi_b, st=k + 1 < len(bounds) - 1: f(r) - (math.asin((HW + GAP) / r) if st else 0.0))
        r_out = prof[-1][0]
        n = max(2, int((hi(r_out) - lo(r_out)) * segs_per_rad))
        fan_piece(seats, prof, lo, hi, n)
    for a in axes:
        stair_piece(stairs, a, stair_prof)
    bmesh.ops.recalc_face_normals(seats, faces=seats.faces)
    for f in seats.faces:
        f.normal_update()
        f.material_index = 1 if abs(f.normal.z) < 0.5 else 0
    multi(name + 'Seats', seats, [M['seat'], M['riser']], smooth=False)
    finish(name + 'Stairs', stairs, M['stair'], smooth_sides=False)


LOWER_AXES = [-15.0 + 17.5 * k for k in range(1, 12)]
UPPER_AXES = [-15.0 + 8.75 * k for k in range(2, 23)]
build_section('lower', stepped(R1, D1, H1, N1, 0.0, -0.3), stepped(R1, D1 / 2, H1 / 2, 2 * N1, 0.0, -0.3), LOWER_AXES, 30.0)
build_section('upper', stepped(R_DZ1, D2, H2, N2, Z_DZ, Z_DZ - 1.0), stepped(R_DZ1, D2 / 2, H2 / 2, 2 * N2, Z_DZ, Z_DZ - 1.0), UPPER_AXES, 50.0)
dz = bmesh.new()
fan_piece(dz, [(R_DZ0, Z_DZ - 1.0), (R_DZ0, Z_DZ - 0.12), (R_DZ1, Z_DZ - 0.12), (R_DZ1, Z_DZ - 1.0)], right_end, left_end, 160)
finish('diazoma', dz, M['walk'], smooth_sides=False)

# the retaining walls along the fan's two ends, their tops sloping with the seats
walls = bmesh.new()
for side in (1, -1):
    rs = [10.3] + [R1 + 0.8 * i for i in range(int((R_TOP + 1.4 - R1) / 0.8) + 1)]
    rows = []
    for r in rs:
        a = right_end(r) if side > 0 else left_end(r)
        ux, uy = math.cos(a), math.sin(a)
        nx, ny = (uy, -ux) if side > 0 else (-uy, ux)          # outwards, away from the seats
        top = max(0.55, seat_env(r) + (H1 if r < R_DZ1 else H2) + 0.2)
        if r > R_TOP:
            top = Z_TOP + 0.2
        quad = []
        for o, z in ((GAP + 1.3, -0.3), (GAP + 1.3, top), (GAP, top), (GAP, -0.3)):
            quad.append(walls.verts.new(P(r * ux + o * nx, r * uy + o * ny, z)))
        rows.append(quad)
    for A, B in zip(rows, rows[1:]):
        for i in range(4):
            j = (i + 1) % 4
            walls.faces.new((A[i], A[j], B[j], B[i]))
    walls.faces.new(rows[0])
    walls.faces.new(list(reversed(rows[-1])))
finish('analemmata', walls, M['wall'], smooth_sides=False)

# ------------------------------------------------------------------ the orchestra
lathe('orchestra', M['orchestra'], [(0.0, -0.3 * S), (10.0 * S, -0.3 * S), (10.0 * S, 0.03 * S), (0.0, 0.03 * S)], P(0, 0, 0), segs=96)
annulus('kerb', M['kerb'], 10.4 * S, 10.0 * S, Z0 - 0.3 * S, Z0 + 0.14 * S, segs=128, center=(XO * S, YO * S))
cylinder('thymele', M['kerb'], 0.6 * S, 0.43 * S, P(0, 0, -0.3), segs=32)
ring = bmesh.new()
fan_piece(ring, [(10.4, -0.3), (10.4, -0.1), (11.0, -0.1), (11.0, -0.3)], right_end, left_end, 140)
finish('drain', ring, M['drain'], smooth_sides=False)
ring = bmesh.new()
fan_piece(ring, [(11.0, -0.3), (11.0, 0.08), (R1, 0.08), (R1, -0.3)], right_end, left_end, 140)
finish('walkway', ring, M['walk'], smooth_sides=False)

# ------------------------------------------------------------------ the stage building's ruins
sk = bmesh.new()


def ruined(bm, x0, x1, y0, y1, lo, hi, along='x', step=2.2):
    """A wall broken off at uneven heights, as pieces butted end to end."""
    a0, a1 = (x0, x1) if along == 'x' else (y0, y1)
    n = max(1, int(round((a1 - a0) / step)))
    for i in range(n):
        b0, b1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        h = rng.uniform(lo, hi)
        if along == 'x':
            mbox(bm, b0, b1, y0, y1, -0.3, h)
        else:
            mbox(bm, x0, x1, b0, b1, -0.3, h)


ruined(sk, -18.5, 18.5, -23.0, -22.0, 0.9, 2.2)                    # the back wall
ruined(sk, -12.0, 12.0, -16.5, -15.5, 0.6, 1.6)                    # the front wall
for x in (-4.5, 4.5):                                               # the rooms' walls
    ruined(sk, x - 0.45, x + 0.45, -22.0, -16.5, 0.5, 1.3, along='y')
for s_ in (1, -1):                                                  # the two wings (paraskenia)
    xa, xb = sorted((s_ * 12.0, s_ * 13.0))
    ruined(sk, xa, xb, -22.0, -13.0, 0.8, 1.9, along='y', step=2.4)
    xa, xb = sorted((s_ * 17.5, s_ * 18.5))
    ruined(sk, xa, xb, -22.0, -13.0, 0.7, 1.7, along='y', step=2.4)
    xa, xb = sorted((s_ * 13.0, s_ * 17.5))
    ruined(sk, xa, xb, -14.0, -13.0, 0.6, 1.5)
mbox(sk, -12.0, 12.0, -14.0, -12.9, -0.3, 0.35)                     # the proskenion's stylobate
finish('skene', sk, M['wall'], smooth_sides=False)
cols = bmesh.new()
for k in range(14):
    x = -11.05 + 22.1 * k / 13
    h = (2.9, 0.9, 1.6, 0.5, 2.4, 1.1, 0.7, 3.1, 1.3, 0.6, 1.8, 0.8, 2.6, 1.0)[k]
    bmesh.ops.create_cone(cols, cap_ends=True, cap_tris=False, segments=20, radius1=0.33 * S, radius2=0.3 * S, depth=h * S,
                          matrix=Matrix.Translation(P(x, -13.45, 0.3 + h / 2)))
finish('proskenion', cols, M['column'])

# the blocks and drums laid out in rows behind
blocks = bmesh.new()
drums = bmesh.new()
for row, y in enumerate((-27.0, -29.5, -32.0)):
    x = -20.0 + rng.uniform(0.0, 1.0)
    while x < 20.0:
        if rng.random() < 0.3:
            h = rng.uniform(0.5, 0.9)
            bmesh.ops.create_cone(drums, cap_ends=True, cap_tris=False, segments=18, radius1=0.42 * S, radius2=0.42 * S, depth=h * S,
                                  matrix=Matrix.Translation(P(x + 0.45, y, -0.1 + h / 2)))
            x += 1.5
        else:
            w = rng.uniform(0.9, 1.6)
            mbox(blocks, x, x + w, y - rng.uniform(0.3, 0.45), y + rng.uniform(0.3, 0.45), -0.1, rng.uniform(0.35, 0.65))
            x += w + rng.uniform(0.5, 0.9)
finish('blocks', blocks, M['wall'], smooth_sides=False)
finish('drums', drums, M['column'])

# the gateway across the west passage, restored: two doors between piers, with pilasters and an entablature
gate = bmesh.new()
GX = -21.0
for y in (-12.0, -7.9, -3.8):
    mbox(gate, GX - 0.5, GX + 0.5, y - 0.45, y + 0.45, -0.3, 4.2)
    for f in (-1, 1):
        x0, x1 = sorted((GX + f * 0.5, GX + f * 0.62))
        mbox(gate, x0, x1, y - 0.3, y + 0.3, 0.0, 3.85)
        x0, x1 = sorted((GX + f * 0.5, GX + f * 0.7))
        mbox(gate, x0, x1, y - 0.38, y + 0.38, 3.85, 4.2)
mbox(gate, GX - 0.55, GX + 0.55, -12.5, -3.3, 4.2, 4.85)              # architrave
mbox(gate, GX - 0.5, GX + 0.5, -12.45, -3.35, 4.85, 5.35)             # frieze
mbox(gate, GX - 0.75, GX + 0.75, -12.7, -3.1, 5.35, 5.7)              # cornice
mbox(gate, GX - 0.9, GX + 0.9, -12.6, -3.2, -0.3, 0.12)               # the threshold
for y in (-12.0, -7.9, -3.8):                                          # the east one, its piers' stumps
    mbox(gate, -GX - 0.5, -GX + 0.5, y - 0.45, y + 0.45, -0.3, rng.uniform(0.8, 1.6))
finish('gateway', gate, M['wall'], smooth_sides=False)

# ------------------------------------------------------------------ the hillside
def in_fan(u, v, pad=1.5):
    r = math.hypot(u, v)
    if r > R_TOP + 0.6:
        return False
    a = math.degrees(math.atan2(v, u))
    if a < -90.0:
        a += 360.0
    e = end_angle(r)
    return e - pad * 57.3 / max(r, 1.0) <= a <= 180.0 - e + pad * 57.3 / max(r, 1.0)


def ground(u, v):
    """Metres above the orchestra: the hill round the seats, the flat ground of the passages and the
    stage in front, falling away at the base's edge."""
    r = math.hypot(u, v)
    if r <= R_TOP + 2.5:
        b = seat_env(r) - 0.25
    else:
        b = Z_TOP - 0.25 + 0.3 * (r - R_TOP - 2.5)
    if v < -3.6:
        b = max(0.0, b - 0.75 * (-3.6 - v)) * sst(25.0, 35.0, abs(u))
    if b > 0.5:
        b += 0.6 * math.sin(0.21 * u + 0.7) * math.sin(0.17 * v + 1.3) * sst(0.5, 3.0, b)
    if in_fan(u, v):
        b = min(b, max(0.0, seat_env(r) - 0.8))
    rp = math.hypot(u + XO, v + YO)
    return max(0.0, b) * (1.0 - sst(RC - 26.0, RC - 1.5, rp))


def ground_z(u, v):
    rp = math.hypot(u + XO, v + YO)
    return 0.003 / S * (1.0 - sst(RC - 3.0, RC - 0.5, rp)) + ground(u, v)


def plaza(u, v):
    return (u / 34.0) ** 2 + ((v + 16.0) / 23.0) ** 2 < 1.0 + 0.12 * math.sin(0.31 * u + 0.4) * math.sin(0.23 * v)


def pick(z, nz, x, y):
    u, v = x / S - XO, y / S - YO
    if z < 0.4 * S:
        return 0 if plaza(u, v) else 3
    return 2 if nz < 0.62 else 1


terrain('hill', lambda x, y: (ground_z(x / S - XO, y / S - YO) * S),
        [M['plaza'], M['hillGrass'], M['hillEarth'], M['meadow']], pick, rings=150, segs=420)
path = [(10.0, -80.0), (7.0, -62.0), (0.0, -48.0), (-1.0, -37.0)]
left, right = [], []
for n, (x, y) in enumerate(path):
    segs = []
    if n > 0:
        segs.append((x - path[n - 1][0], y - path[n - 1][1]))
    if n < len(path) - 1:
        segs.append((path[n + 1][0] - x, path[n + 1][1] - y))
    nx = sum(-dy / math.hypot(dx, dy) for dx, dy in segs)
    ny = sum(dx / math.hypot(dx, dy) for dx, dy in segs)
    L = math.hypot(nx, ny)
    nx, ny = nx / L, ny / L
    c = sum((-dy * nx + dx * ny) / math.hypot(dx, dy) for dx, dy in segs) / len(segs)
    w = 1.8 / max(0.5, c)
    left.append((x + nx * w, y + ny * w))
    right.append((x - nx * w, y - ny * w))
slab('path', M['plaza'], [(P(x, y, 0).x, P(x, y, 0).y) for x, y in left + list(reversed(right))], Z0 - 0.002, Z0 + 0.08 * S, margin=0.01)

# ------------------------------------------------------------------ pines, maquis, visitors
trunks = bmesh.new()
crowns, scrub = [], []


def open_hill(u, v, m):
    if in_fan(u, v, pad=m):
        return False
    if plaza(u, v) or (v < -3.6 and abs(u) < 26.0 + m and v > -36.0 - m) or (v < -30.0 and abs(u) < 16.0 + m):
        return False
    return math.hypot(u + XO, v + YO) < RC - 5.0


placed = []
k = 0
for n in range(3000):
    u, v = rng.uniform(-80.0, 80.0), rng.uniform(-60.0, 100.0)
    if not open_hill(u, v, 5.0):
        continue
    z = ground(u, v)
    h = rng.uniform(8.0, 12.0)
    bmesh.ops.create_cone(trunks, cap_ends=True, cap_tris=False, segments=8, radius1=0.4 * S, radius2=0.2 * S, depth=h * 0.7 * S,
                          matrix=Matrix.Translation(P(u, v, z - 0.4 + h * 0.35)) @ Matrix.Rotation(rng.uniform(-0.15, 0.15), 4, 'X'))
    for j in range(rng.randint(5, 8)):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(0.5, 3.4)
        q = P(u + d * math.cos(a), v + d * math.sin(a), z + h * rng.uniform(0.6, 0.9) - d * 0.25)
        crowns.append(((q.x, q.y, q.z), rng.uniform(2.0, 3.2) * S, rng.uniform(0.45, 0.6)))
    k += 1
    if k >= 70:
        break
k = 0
for n in range(3000):                                               # a few more on the meadow in front
    u, v = rng.uniform(-70.0, 70.0), rng.uniform(-80.0, -30.0)
    if not open_hill(u, v, 5.0) or ground(u, v) > 0.5:
        continue
    if any(math.hypot(u - c[0], v - c[1]) < 6.0 for c in placed):
        continue
    placed.append((u, v))
    h = rng.uniform(8.0, 12.0)
    bmesh.ops.create_cone(trunks, cap_ends=True, cap_tris=False, segments=8, radius1=0.4 * S, radius2=0.2 * S, depth=h * 0.7 * S,
                          matrix=Matrix.Translation(P(u, v, -0.4 + h * 0.35)) @ Matrix.Rotation(rng.uniform(-0.15, 0.15), 4, 'X'))
    for j in range(rng.randint(5, 8)):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(0.5, 3.4)
        q = P(u + d * math.cos(a), v + d * math.sin(a), h * rng.uniform(0.6, 0.9) - d * 0.25)
        crowns.append(((q.x, q.y, q.z), rng.uniform(2.0, 3.2) * S, rng.uniform(0.45, 0.6)))
    k += 1
    if k >= 16:
        break
for n in range(2500):
    u, v = rng.uniform(-80.0, 80.0), rng.uniform(-60.0, 100.0)
    if not open_hill(u, v, 1.5):
        continue
    z = ground(u, v)
    if z < 0.8 and rng.random() < 0.75:
        continue
    r = rng.uniform(0.8, 1.6)
    q = P(u, v, z + r * 0.2)
    scrub.append(((q.x, q.y, q.z), r * S, 0.7))
finish('pineTrunks', trunks, M['trunk'])
blob_cloud('pineCrowns', M['pine'], crowns, subdivisions=2)
blob_cloud('maquis', M['maquis'], scrub, subdivisions=1)

for i, (u, v, z, rot, shirt) in enumerate((
        (0.0, 0.0, 0.13, 1.3, 'red'), (4.0, 3.0, 0.03, 2.2, 'white'), (6.0, 4.4, 0.03, 2.6, 'blue'),
        (-5.0, 2.5, 0.03, 0.6, 'yellow'), (-19.0, 24.0, None, 4.6, 'green'), (8.0, 31.0, None, 4.2, 'white'),
        (-26.0, 33.0, None, 5.2, 'denim'), (2.0, 38.5, Z_DZ - 0.12, 0.4, 'red'), (-12.0, 37.0, Z_DZ - 0.12, 1.1, 'blue'),
        (30.0, 40.0, None, 3.6, 'yellow'), (23.0, -28.0, 0.0, 1.9, 'white'), (14.0, -8.0, 0.0, 2.8, 'green'),
        (-24.0, -8.0, 0.0, 0.2, 'red'))):
    if z is None:
        r = math.hypot(u, v)
        if r < R_DZ0:
            z = H1 * (int((r - R1) / D1) + 1)
        else:
            z = Z_DZ + H2 * (int((r - R_DZ1) / D2) + 1)
    q = P(u, v, z)
    person(f'visitor{i}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('epidaurus')
