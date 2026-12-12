# The Royal Observatory, Greenwich, in the high-quality look (hq.py), laid out in metres: Wren's
# Flamsteed House of red brick and white stone on the brow of the hill, its tall-windowed Octagon Room
# and balustrade, the two little lead-domed turrets and the red time ball on its mast; the Meridian
# Courtyard with the prime meridian across its paving and the Shepherd Gate Clock in its wall; the
# Meridian Building, the Great Equatorial Building under its brown onion dome, and the Altazimuth
# Pavilion's small dome; the grassy escarpment of Greenwich Park below with its paths, its big
# chestnut trees and visitors.
# Run: blender -b --factory-startup -P greenwich.py -- greenwich-1024.png 1024 greenwich.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1675)
S = 0.031                        # scene units per metre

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

M['brick'] = ashlar('greenwichBrick', '#a4523c', '#c9b8a3', '#b05c45', 0.45, 0.2)
M['portland'] = material('portlandStone', '#ece7dc', 0.5, vary='#e2dccf', vary_scale=30, bump=0.08, bump_scale=300)
M['lead2'] = material('greenwichLead', '#8c9396', 0.5, vary='#82898c', vary_scale=10, metallic=0.25)
M['onion'] = banded(material('onionDome', '#6e4e36', 0.45, vary='#7a5940', vary_scale=10, metallic=0.1, bump=0.1), 'Z', 6.0)
M['ball'] = material('timeBall', '#d23a2a', 0.35)
M['dark'] = material('openingDark', '#2a2a2e', 0.85)
M['sash'] = material('sashWhite', '#f4f2ec', 0.45)
M['setts2'] = masonry('meridianCourt', '#cfc7b8', '#b3ab9c', scale=200, rough=0.8, vary='#c5bdae')
M['meridian'] = material('meridianSteel', '#d9dde0', 0.25, metallic=0.8)
M['park'] = material('parkGrass', '#79ad4c', 0.9, vary='#6da244', vary_scale=25, bump=0.3, bump_scale=600)
M['parkPath'] = material('parkPath', '#d3c3a2', 0.95, vary='#c4b391', vary_scale=60, bump=0.3, bump_scale=700)
M['chestnut'] = material('chestnut', '#4e7d38', 0.8, vary='#5a8a40', vary_scale=40, bump=0.45, bump_scale=300)
M['chestnut2'] = material('chestnutDark', '#3f6d31', 0.8, vary='#4a7a39', vary_scale=40, bump=0.45, bump_scale=300)
M['iron2'] = material('railings', '#2b2d30', 0.5, metallic=0.5)
bpy.data.objects['turf'].data.materials[0] = M['park']
BEFORE = set(bpy.data.objects)
HT = 18.0                                       # the observatory's terrace, above the park's lower lawns
Z0 = G + 0.004
XO, YO = -20.0, -8.0
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def Q(x, y, z):
    return P(x, y, HT + z)


def qbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Q((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def hip(name, mat, x0, x1, y0, y1, z0, rise, over=0.4):
    c = Q((x0 + x1) / 2, (y0 + y1) / 2, z0)
    return hip_roof(name, mat, c.x, c.y, c.z, (x1 - x0) * S, (y1 - y0) * S, rise * S, over=over * S)


SPEC, FRAMES = [], []


def sash(x, y, z, w, h, n, shape='rect', frame=0.35):
    q = Q(x, y, z - frame * 0.5)
    FRAMES.append((q.x, q.y, q.z, (w + frame) * S, (h + frame) * S, n, shape))
    q = Q(x, y, z)
    SPEC.append((q.x, q.y, q.z, w * S, h * S, n, shape))


def balustrade(bm, ax, ay, bx, by, z, h=1.0):
    L = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L, (by - ay) / L
    beam_box(bm, ax, ay, bx, by, z + h - 0.18, z + h, 0.45)
    beam_box(bm, ax, ay, bx, by, z, z + 0.15, 0.45)
    n = int(L / 0.45)
    for k in range(1, n):
        t = k * L / n
        x, y = ax + ux * t, ay + uy * t
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=6, radius1=0.12 * S, radius2=0.09 * S, depth=(h - 0.33) * S,
                              matrix=Matrix.Translation(Q(x, y, z + 0.15 + (h - 0.33) / 2)))


def beam_box(bm, ax, ay, bx, by, z0, z1, t):
    L = math.hypot(bx - ax, by - ay)
    ang = math.atan2(by - ay, bx - ax)
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Q((ax + bx) / 2, (ay + by) / 2, (z0 + z1) / 2)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((L * S, t * S, (z1 - z0) * S, 1)))


# ------------------------------------------------------------------ Flamsteed House
br, st = bmesh.new(), bmesh.new()
FY = -2.0                                       # its north front, over the park
qbox(br, -10.0, 6.0, FY, 10.0, -4.0, 10.5)                  # the house
qbox(br, -5.0, 1.0, FY - 0.6, 8.0, -4.0, 14.5)              # the Octagon Room, raised over the middle
for x0, x1 in ((-10.0, -6.6), (2.6, 6.0)):                  # the end bays, rising as little turrets
    qbox(br, x0, x1, FY - 0.3, FY + 3.4, 10.5, 14.0)
qbox(st, -10.3, 6.3, FY - 0.35, 10.3, 10.2, 10.9)          # the cornice
qbox(st, -5.3, 1.3, FY - 0.95, 8.3, 14.2, 14.7)
qbox(st, -10.3, 6.3, FY - 0.3, 10.3, 4.6, 5.0)             # the string course
for x0, x1 in ((-10.0, -6.6), (2.6, 6.0)):
    qbox(st, x0 - 0.25, x1 + 0.25, FY - 0.55, FY + 3.65, 13.8, 14.3)
for x, y in ((-10.0, FY), (6.0, FY), (-5.0, FY - 0.6), (1.0, FY - 0.6)):   # white stone quoins
    for k in range(9):
        z = -3.6 + k * 1.6
        if z > (14.0 if abs(x) < 5.5 else 10.2):
            break
        w = 0.6 if k % 2 else 0.4
        qbox(st, x - 0.15 if x < 0 else x - w + 0.15, x + w - 0.15 if x < 0 else x + 0.15, y - 0.15, y + 0.8, z, z + 0.7)
balustrade(st, -4.8, FY - 0.55, 0.8, FY - 0.55, 14.7, 1.0)
balustrade(st, -4.8, 7.8, 0.8, 7.8, 14.7, 1.0)
balustrade(st, -4.8, FY - 0.55, -4.8, 7.8, 14.7, 1.0)
balustrade(st, 0.8, FY - 0.55, 0.8, 7.8, 14.7, 1.0)
finish('flamsteedBrick', br, M['brick'], smooth_sides=False)
finish('flamsteedStone', st, M['portland'], smooth_sides=False)
for x in (-3.4, -2.0, -0.6):                                # the Octagon Room's tall windows
    sash(x, FY - 0.6, 8.0, 1.0, 4.6, (0, -1), 'round', frame=0.3)
for x in (-8.3, 4.3):
    sash(x, FY, 0.6, 1.2, 2.6, (0, -1))
    sash(x, FY, 6.0, 1.2, 2.8, (0, -1))
    sash(x, FY, 11.3, 0.8, 1.6, (0, -1), 'round', frame=0.25)
for x in (-3.4, -0.6):
    sash(x, FY - 0.6, 0.6, 1.2, 2.6, (0, -1))
    sash(x, FY - 0.6, 4.4 + 0.6, 1.0, 1.6, (0, -1))
sash(-2.0, FY - 0.6, 0.0, 1.6, 3.2, (0, -1), 'round')
for y in (1.0, 4.5, 8.0):
    sash(-10.0, y, 0.6, 1.2, 2.6, (-1, 0))
    sash(-10.0, y, 6.0, 1.2, 2.8, (-1, 0))
# the turrets' lead cupolas, and the time ball's mast on the eastern one
for cx in (-8.3, 4.3):
    prof = [(1.95, 0.0), (1.95, 0.35), (1.7, 0.35)] + [(1.7 * math.cos(math.pi / 2 * k / 8), 0.35 + 1.7 * math.sin(math.pi / 2 * k / 8)) for k in range(1, 8)] + \
           [(0.35, 2.05), (0.35, 2.6), (0.55, 2.75), (0.35, 2.95), (0.12, 3.4), (0.0, 3.6)]
    lathe(f'cupola{cx}', M['lead2'], [(r * S, z * S) for r, z in prof], Q(cx, FY + 1.55, 14.3), segs=24, smooth=True)
cylinder('timeBallMast', M['iron2'], 0.14 * S, 6.0 * S, Q(4.3, FY + 1.55, 17.6), segs=8)
lathe('timeBall', M['ball'], [(0.0, -1.0 * S)] + [(1.0 * S * math.sin(math.pi * k / 12), -1.0 * S * math.cos(math.pi * k / 12)) for k in range(1, 12)] + [(0.0, 1.0 * S)],
      Q(4.3, FY + 1.55, 21.6), segs=24, smooth=True)

# ------------------------------------------------------------------ the Meridian Courtyard, the Meridian and Equatorial buildings
ct = bmesh.new()
qbox(ct, 6.0, 30.0, FY - 0.8, 10.0, -0.25, 0.05)
finish('courtyard', ct, M['setts2'], smooth_sides=False)
ml = bmesh.new()
qbox(ml, 16.85, 17.3, FY - 0.8, 10.0, 0.05, 0.12)
finish('primeMeridian', ml, M['meridian'], smooth_sides=False)
mb, ms = bmesh.new(), bmesh.new()
qbox(mb, 6.0, 30.0, FY - 1.2, FY - 0.5, -4.0, 2.2)          # the courtyard's wall, with the gate
qbox(ms, 6.0, 30.0, FY - 1.35, FY - 0.35, 2.2, 2.5)
for x in (10.0, 12.6):
    qbox(ms, x - 0.5, x + 0.5, FY - 1.5, FY - 0.3, -0.3, 3.2)
qbox(mb, 30.0, 52.0, FY - 1.0, 9.0, -4.0, 7.5)              # the Meridian Building
qbox(ms, 29.7, 52.3, FY - 1.3, 9.3, 7.2, 7.8)
hip('meridianRoof', M['lead2'], 30.0, 52.0, FY - 1.0, 9.0, 7.8, 2.4)
for x in (33.0, 37.5, 42.0, 46.5, 50.0):
    sash(x, FY - 1.0, 1.0, 1.2, 2.6, (0, -1))
    sash(x, FY - 1.0, 4.4, 1.1, 2.0, (0, -1))
qbox(mb, 36.0, 47.0, 9.0, 21.0, -0.3, 10.5)                  # the Great Equatorial Building
qbox(ms, 35.7, 47.3, 8.7, 21.3, 10.2, 10.8)
for x in (38.5, 44.5):
    sash(x, 9.0, 1.0, 1.2, 2.6, (0, -1))
    sash(x, 9.0, 5.8, 1.2, 2.6, (0, -1))
sash(36.0, 15.0, 5.8, 1.2, 2.6, (-1, 0))
sash(36.0, 15.0, 1.0, 1.2, 2.6, (-1, 0))
finish('meridianBrick', mb, M['brick'], smooth_sides=False)
finish('meridianStone', ms, M['portland'], smooth_sides=False)
EX, EY = 41.5, 15.0
dr = bmesh.new()
pts = [(EX + 5.0 * math.cos(math.pi / 8 + math.pi / 4 * k), EY + 5.0 * math.sin(math.pi / 8 + math.pi / 4 * k)) for k in range(8)]
add_prism(dr, [dr.verts.new(Q(x, y, 10.8)) for x, y in pts], [dr.verts.new(Q(x, y, 14.0)) for x, y in pts])
finish('equatorialDrum', dr, M['brick'], smooth_sides=False)
prof = [(5.0, 0.0), (5.6, 0.9), (5.9, 2.0), (5.6, 3.3), (4.7, 4.6), (3.3, 5.9), (1.9, 7.0), (0.9, 8.0), (0.35, 9.0), (0.0, 9.6)]
lathe('onionDome', M['onion'], [(r * S, z * S) for r, z in prof], Q(EX, EY, 14.0), segs=48, smooth=True)
for k in range(16):                             # its ribs
    a = 2 * math.pi * k / 16
    tube(f'onionRib{k}', M['onion'], [tuple(Q(EX + (r + 0.08) * math.cos(a), EY + (r + 0.08) * math.sin(a), 14.0 + z)) for r, z in prof[:-1]], 0.12 * S)
lathe('onionFinial', M['gold'], [(0.0, 0.0), (0.25 * S, 0.2 * S), (0.3 * S, 0.6 * S), (0.0, 1.4 * S)], Q(EX, EY, 23.5), segs=12, smooth=True)
# the Altazimuth Pavilion behind Flamsteed House
ap = bmesh.new()
qbox(ap, 10.0, 18.0, 16.0, 24.0, -0.3, 8.0)
finish('altazimuth', ap, M['brick'], smooth_sides=False)
lathe('altazimuthDome', M['portland'], [(3.6 * S, 0.0)] + [(3.6 * S * math.cos(math.pi / 2 * k / 10), 3.6 * S * math.sin(math.pi / 2 * k / 10)) for k in range(1, 11)],
      Q(14.0, 20.0, 8.0), segs=36, smooth=True)
sash(14.0, 16.0, 2.0, 1.2, 2.6, (0, -1))

# the Shepherd Gate Clock on the courtyard's wall
ck = bmesh.new()
for r, x0, x1, mat in ((1.25, FY - 1.55, FY - 1.25, 'frame'), (1.0, FY - 1.62, FY - 1.25, 'face')):
    bmesh.ops.create_cone(ck, cap_ends=True, cap_tris=False, segments=28, radius1=r * S, radius2=r * S, depth=(x1 - x0) * S,
                          matrix=Matrix.Translation(Q(21.0, (x0 + x1) / 2, 0.9)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    finish(f'clock{mat}', ck, M['iron2'] if mat == 'frame' else M['sash'], smooth_sides=False)
    ck = bmesh.new()
bmesh.ops.create_cube(ck, size=1.0, matrix=Matrix.Translation(Q(21.0, FY - 1.65, 1.15)) @ Matrix.Diagonal((0.1 * S, 0.06 * S, 0.55 * S, 1)))
bmesh.ops.create_cube(ck, size=1.0, matrix=Matrix.Translation(Q(21.25, FY - 1.65, 0.9)) @ Matrix.Diagonal((0.5 * S, 0.06 * S, 0.1 * S, 1)))
finish('clockHands', ck, M['iron2'], smooth_sides=False)
# railings along the brow in front of Flamsteed House
rl = bmesh.new()
for (ax, bx) in ((-16.0, 6.0),):
    beam_box(rl, ax, FY - 4.0, bx, FY - 4.0, 1.0, 1.08, 0.08)
    for k in range(int((bx - ax) / 1.2) + 1):
        x = ax + k * 1.2
        bmesh.ops.create_cube(rl, size=1.0, matrix=Matrix.Translation(Q(x, FY - 4.0, 0.5)) @ Matrix.Diagonal((0.07 * S, 0.07 * S, 1.1 * S, 1)))
finish('railings', rl, M['iron2'], smooth_sides=False)

# ------------------------------------------------------------------ the park: the brow, the escarpment, paths
EDGE = FY - 6.0


def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def ground_m(u, v):
    e = EDGE + 2.5 * math.sin(u * 0.05 + 0.6) + 1.5 * math.sin(u * 0.13)
    if v >= e:
        h = HT
    else:
        h = 0.4 + (HT - 0.4) * (1.0 - sst(0.0, 27.0, e - v))
    r = math.hypot(u + XO, v + YO)
    return 0.4 + (h - 0.4) * (1.0 - sst(RC - 8.0, RC - 0.6, r))


PATHS = [[(-20.0, -50.0), (-16.0, -34.0), (-24.0, -22.0), (-10.0, -10.0)],
         [(44.0, -52.0), (36.0, -32.0), (42.0, -20.0), (30.0, -11.0)],
         [(-50.0, -8.0), (-24.0, -9.5), (-10.0, -10.0), (8.0, -9.0), (30.0, -11.0), (80.0, -12.0)]]


def near_path(u, v, width=1.8):
    for pl in PATHS:
        for (ax, ay), (bx, by) in zip(pl, pl[1:]):
            dx, dy = bx - ax, by - ay
            t = max(0.0, min(1.0, ((u - ax) * dx + (v - ay) * dy) / (dx * dx + dy * dy)))
            if math.hypot(u - ax - t * dx, v - ay - t * dy) < width:
                return True
    return False


def ground(x, y):
    return ground_m(x / S - XO, y / S - YO) * S


def pick(z, nz, x, y):
    u, v = x / S - XO, y / S - YO
    return 1 if near_path(u, v) else 0


terrain('park', ground, [M['park'], M['parkPath']], pick, rings=150, segs=360)

# ------------------------------------------------------------------ chestnuts, visitors
crowns, crowns2 = [], []
trunks = bmesh.new()
spots = [(-22.0, 22.0), (-6.0, 34.0), (24.0, 36.0), (56.0, 30.0), (60.0, 8.0), (-28.0, 4.0), (-24.0, -28.0), (56.0, -30.0), (8.0, -38.0),
         (-12.0, -44.0), (64.0, -16.0)]
for i, (u, v) in enumerate(spots):
    if math.hypot(u + XO, v + YO) > RC - 7.5 or near_path(u, v, 3.5):
        continue
    g = ground_m(u, v)
    hgt = rng.uniform(11.0, 14.0)
    rad = rng.uniform(4.0, 5.2)
    bmesh.ops.create_cone(trunks, cap_ends=True, cap_tris=False, segments=8, radius1=0.6 * S, radius2=0.4 * S, depth=hgt * 0.6 * S,
                          matrix=Matrix.Translation(P(u, v, g + hgt * 0.3 - 0.3)))
    target = crowns if i % 2 else crowns2
    for k in range(7):
        a = rng.uniform(0, 2 * math.pi)
        dd = rng.uniform(0.0, rad * 0.6)
        q = P(u + dd * math.cos(a), v + dd * math.sin(a), g + hgt * 0.62 + rng.uniform(-1.0, 1.5))
        target.append(((q.x, q.y, q.z), rad * rng.uniform(0.62, 0.8) * S, 0.85))
for i, (u, v) in enumerate(((16.0, -30.0), (26.0, -24.0), (2.0, -27.0), (50.0, -22.0), (-12.0, -20.0))):
    if math.hypot(u + XO, v + YO) > RC - 6.0 or near_path(u, v, 2.6):
        continue
    g = ground_m(u, v)
    bmesh.ops.create_cone(trunks, cap_ends=True, cap_tris=False, segments=8, radius1=0.35 * S, radius2=0.25 * S, depth=3.6 * S,
                          matrix=Matrix.Translation(P(u, v, g + 1.5)))
    for k in range(5):
        a = rng.uniform(0, 2 * math.pi)
        q = P(u + 1.2 * math.cos(a), v + 1.2 * math.sin(a), g + 4.6 + rng.uniform(-0.4, 0.6))
        crowns.append(((q.x, q.y, q.z), 2.0 * S, 0.88))
finish('chestnutTrunks', trunks, M['trunk'])
blob_cloud('chestnuts', M['chestnut'], crowns, subdivisions=2)
blob_cloud('chestnutsDark', M['chestnut2'], crowns2, subdivisions=2)
for i, (u, v, rot, shirt) in enumerate(((16.7, 2.0, 0.0, 'red'), (17.5, 5.0, 3.1, 'blue'), (15.5, -1.0, 1.4, 'yellow'), (22.0, 6.0, 2.2, 'white'),
                                        (-12.0, -10.0, 0.8, 'green'), (-2.0, -21.0, 2.0, 'denim'), (38.0, -26.0, 4.0, 'red'), (8.0, -18.0, 0.4, 'white'),
                                        (-2.0, -9.6, 1.5, 'blue'), (40.0, -10.5, 3.2, 'yellow'), (36.0, -18.0, 2.4, 'green'))):
    z = HT + 0.05 if 6.0 < u < 30.0 and v > FY - 0.8 else ground_m(u, v)
    q = P(u, v, z)
    person(f'visitor{i}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

windows('sashFrames', M['sash'], FRAMES, depth=0.004)
windows('openings', M['dark'], SPEC, depth=0.006)

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('greenwich')
