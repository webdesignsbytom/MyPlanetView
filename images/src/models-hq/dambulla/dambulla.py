# The Dambulla cave temple in Sri Lanka, in the high-quality look (hq.py, parts.py), laid out in metres:
# the great dark granite rock with its overhang reaching out over the caves, the drip ledge cut along its
# face, streaked where the rain runs down, its rounded top tufted with shrubs. Under the overhang the white
# front building: a verandah of white pillars under a long hipped roof of clay tiles, arched doors and
# windows in its wall, and three porches with tiled gable roofs and white pediments, a seated Buddha in the
# middle one. At either end the cave mouths stand open: in one the reclining Buddha on his pillow, in the
# other a row of seated Buddhas (all as simple sculpted shapes). In front, the paved terrace with its white
# parapet, the steps down to the lawn, frangipani trees in flower, a small white stupa, visitors.
# Run: blender -b --factory-startup -P dambulla.py -- dambulla-1024.png 1024 dambulla.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(4500)
PL = Plan(0.075, origin=(0.0, -1.0))
S = PL.S
Z0 = 1.4                                          # the terrace stands this high above the lawn, where the base's rim is


def streaked(name, base, vary, streak, unit):
    """Weathered granite: mottled, with darker streaks running down its steep faces where the rain runs off."""
    mat = material(name, base, 0.9, vary=vary, vary_scale=5, bump=0.5, bump_scale=60)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    col = n['Principled BSDF'].inputs['Base Color']
    coord = n.new('ShaderNodeTexCoord')
    stretch = n.new('ShaderNodeVectorMath')
    stretch.operation = 'MULTIPLY'
    stretch.inputs[1].default_value = (1.0 / (0.8 * unit), 1.0 / (0.8 * unit), 1.0 / (7.0 * unit))
    l.new(coord.outputs['Object'], stretch.inputs[0])
    noise = n.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 1.0
    noise.inputs['Detail'].default_value = 3.0
    l.new(stretch.outputs['Vector'], noise.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.5
    ramp.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    ramp.color_ramp.elements[1].position = 0.68
    ramp.color_ramp.elements[1].color = lin(streak)
    l.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    geo = n.new('ShaderNodeNewGeometry')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Normal'], sep.inputs['Vector'])
    flat = n.new('ShaderNodeMath')
    flat.operation = 'ABSOLUTE'
    l.new(sep.outputs['Z'], flat.inputs[0])
    steep = n.new('ShaderNodeMath')
    steep.operation = 'MULTIPLY_ADD'
    steep.inputs[1].default_value = -0.75
    steep.inputs[2].default_value = 1.0
    l.new(flat.outputs['Value'], steep.inputs[0])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    l.new(steep.outputs['Value'], mix.inputs['Factor'])
    l.new(col.links[0].from_socket, mix.inputs[6])
    l.new(ramp.outputs['Color'], mix.inputs[7])
    l.new(mix.outputs[2], col)
    return mat


def tiles(name, base, vary, axis):
    """Clay roof tiles: the rolls running down the slope (spaced along `axis`), the courses across it."""
    mat = material(name, base, 0.7, vary=vary, vary_scale=10)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = n.new('ShaderNodeTexCoord')
    waves = []
    for direction, period in ((axis, 0.32), ('Z', 0.3)):
        w = n.new('ShaderNodeTexWave')
        w.wave_type = 'BANDS'
        w.bands_direction = direction
        w.wave_profile = 'SAW' if direction == 'Z' else 'SIN'
        w.inputs['Scale'].default_value = 2 * math.pi / (20.0 * period * S)
        l.new(coord.outputs['Object'], w.inputs['Vector'])
        waves.append(w)
    add = n.new('ShaderNodeMath')
    add.operation = 'MULTIPLY_ADD'
    add.inputs[1].default_value = 0.8
    l.new(waves[0].outputs['Fac'], add.inputs[0])
    l.new(waves[1].outputs['Fac'], add.inputs[2])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.6
    l.new(add.outputs['Value'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], n['Principled BSDF'].inputs['Normal'])
    return mat


M['dbRock'] = streaked('dbRock', '#716c65', '#67625b', '#48443f', S)
M['dbWhite'] = cavity(material('dbWhite', '#efebe2', 0.8, vary='#e4dfd3', vary_scale=20, bump=0.15, bump_scale=120), 0.03, 0.6)
M['dbTilesX'] = tiles('dbTilesX', '#b4643f', '#a25637', 'X')
M['dbTilesY'] = tiles('dbTilesY', '#b4643f', '#a25637', 'Y')
M['dbDoor'] = material('dbDoor', '#4a3424', 0.7)
M['dbDark'] = material('dbDark', '#241d17', 0.9)
M['dbBase'] = material('dbBase', '#9d988d', 0.85, vary='#8c877c', vary_scale=20)
M['dbPave'] = ashlar('dbPave', '#c9c2b2', '#bab3a4', '#c0b9a9', 1.3, 1.3, S)
M['dbWall'] = rubble('dbWall', '#8f8a80', '#6f6a62', 0.6, 0.35, S, vary='#7f7a71')
M['dbLawn'] = material('dbLawn', '#6f9e45', 0.88, vary='#80ac52', vary_scale=12, bump=0.35, bump_scale=200)
M['dbSand'] = material('dbSand', '#d4c39f', 0.95, vary='#c7b692', vary_scale=40, bump=0.3, bump_scale=300)
M['dbMoss'] = material('dbMoss', '#6d7552', 0.9, vary='#5e6747', vary_scale=8, bump=0.4, bump_scale=120)
M['dbRobe'] = material('dbRobe', '#d69a31', 0.55, vary='#c88a28', vary_scale=6)
M['dbSkin'] = material('dbSkin', '#e2bb72', 0.5)
M['dbHair'] = material('dbHair', '#3b3129', 0.7)
M['dbGold'] = material('dbGold', '#d4a640', 0.35, metallic=0.6)
M['dbPillow'] = material('dbPillow', '#e8e2d2', 0.7)
M['dbBark'] = material('dbBark', '#b8ad99', 0.8, vary='#a39882', vary_scale=20, bump=0.3, bump_scale=200)
M['dbLeafF'] = material('dbLeafF', '#4d7f37', 0.8, vary='#5e8f44', vary_scale=16, bump=0.5, bump_scale=200)
M['dbFlowerW'] = material('dbFlowerW', '#f6f1e4', 0.6)
M['dbShrub'] = material('dbShrub', '#4f6e36', 0.85, vary='#5f7e42', vary_scale=16, bump=0.5, bump_scale=200)


# ------------------------------------------------------------------ the rock, the terrace, the lawn
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def cliff(X):
    """Where the cave's back wall meets the terrace."""
    return 3.0 + 0.3 * math.sin(X / 4.5 + 1.0) + 0.01 * X * X


def env(X):
    """How much of the rock stands at X: all of it along the caves, sinking into the ground at the ends."""
    return 1.0 - smooth((abs(X) - 12.0) / 5.5)


def H(X, Y):
    d = Y - cliff(X)
    if d > 0.0:
        top = max(1.0, 15.0 - 0.05 * max(0.0, d - 0.5) ** 2) + 0.4 * math.sin(X / 3.1) * math.sin(Y / 2.5)
        return env(X) * top * smooth(d / 0.5)
    if Y > -9.6:
        return 0.0
    return -Z0 * smooth((-9.6 - Y) / 0.8)


PATH = [(0.6, -22.0), (0.0, -12.0)]


def seg_dist(X, Y, pts):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(X - ax - t * dx, Y - ay - t * dy))
    return best


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    h = z / S - Z0
    if h > 0.6:
        if nz > 0.8 and math.sin(X / 2.2 + 0.5) * math.sin(Y / 1.9) > 0.25:
            return 4
        return 2
    if Y > -9.7:
        return 1
    if seg_dist(X, Y, PATH) < 1.0:
        return 3
    return 0


land = ground_tile(lambda x, y: (H(*plan_of(x, y)) + Z0) * S, [M['dbLawn'], M['dbPave'], M['dbRock'], M['dbSand'], M['dbMoss']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# the overhang: one profile (forward of the cave's back wall, height) swept along the rock, shrinking at its ends
VISOR = [(0.6, 5.8), (-0.6, 7.1), (-2.0, 8.1), (-3.6, 8.9), (-4.9, 9.4), (-5.6, 9.85), (-5.8, 10.4), (-5.5, 11.2), (-4.6, 12.3),
         (-3.0, 13.5), (-1.2, 14.3), (0.5, 14.6), (1.4, 14.6), (1.4, 5.8)]
def bulge(X):
    """How far the overhang's face stands out and its lip rises at X."""
    return 0.45 * math.sin(X / 2.3 + 0.7) + 0.25 * math.sin(X / 1.1 + 2.0), 0.3 * math.sin(X / 1.7 + 1.1)


FREE = (0.0, 0.5, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 0.7, 0.3, 0.0, 0.0)   # how far each point may bulge
bm = bmesh.new()
secs = []
for i in range(71):
    X = -17.5 + 0.5 * i
    e, yc = env(X), cliff(X)
    out, up = bulge(X)
    secs.append([bm.verts.new(PL.p(X, yc + e * (dy - f * out), e * (z + f * up))) for (dy, z), f in zip(VISOR, FREE)])
for a, b in zip(secs, secs[1:]):
    for k in range(len(VISOR)):
        j = (k + 1) % len(VISOR)
        bm.faces.new((a[k], b[k], b[j], a[j]))
bm.faces.new(secs[0])
bm.faces.new(secs[-1][::-1])
finish('overhang', bm, M['dbRock'], smooth_all=True)
ledge = []                                        # the drip ledge cut along the face above the lip
for i in range(93):
    X = -13.8 + 0.3 * i
    out, up = bulge(X)
    ledge.append(PL.p(X, cliff(X) - env(X) * (5.68 + out), env(X) * (10.9 + up)))
tube('dripLedge', M['dbRock'], ledge, 0.12 * S)


# ------------------------------------------------------------------ the white front building
def roof(name, mat, x0, x1, y0, y1, z0, rise, hip):
    """A tiled roof over x0..x1, y0..y1 with its eaves at z0 and its ridge along x `rise` above: hipped by
    `hip` metres at the ends, a solid with its fascia under the eaves."""
    bm = bmesh.new()
    ym = (y0 + y1) / 2
    lo = [bm.verts.new(PL.p(x, y, z0 - 0.2)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    ev = [bm.verts.new(PL.p(x, y, z0)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    r0, r1 = bm.verts.new(PL.p(x0 + hip, ym, z0 + rise)), bm.verts.new(PL.p(x1 - hip, ym, z0 + rise))
    bm.faces.new(lo[::-1])
    for k in range(4):
        j = (k + 1) % 4
        bm.faces.new((lo[k], lo[j], ev[j], ev[k]))
    bm.faces.new((ev[0], ev[1], r1, r0))
    bm.faces.new((ev[2], ev[3], r0, r1))
    bm.faces.new((ev[1], ev[2], r1))
    bm.faces.new((ev[3], ev[0], r0))
    finish(name, bm, mat, smooth_sides=False)
    tube(f'{name}Ridge', mat, [PL.p(x0 + hip, ym, z0 + rise + 0.05), PL.p(x1 - hip, ym, z0 + rise + 0.05)], 0.13 * S)


def gable(name, x, w, y0, y1, z0, rise):
    """A porch's gable roof, its ridge running back from the front (y0): two tiled slopes, the white pediment
    under the front edge with its small arched niche, the ridge tile."""
    for s in (-1, 1):
        bm = bmesh.new()
        top = [bm.verts.new(PL.p(xx, yy, zz)) for xx, yy, zz in ((x + s * (w / 2 + 0.45), y0, z0), (x, y0, z0 + rise), (x, y1, z0 + rise), (x + s * (w / 2 + 0.45), y1, z0))]
        bot = [bm.verts.new(v.co - Vector((0, 0, 0.2 * S))) for v in top]
        bm.faces.new(top)
        bm.faces.new(bot[::-1])
        for k in range(4):
            j = (k + 1) % 4
            bm.faces.new((bot[k], bot[j], top[j], top[k]))
        finish(f'{name}Slope{s + 1}', bm, M['dbTilesY'], smooth_sides=False)
    tube(f'{name}Ridge', M['dbTilesY'], [PL.p(x, y0 - 0.05, z0 + rise + 0.05), PL.p(x, y1, z0 + rise + 0.05)], 0.13 * S)
    K.prism_y('white', y0 + 0.25, y0 + 0.55, [(x - w / 2, z0 - 0.02), (x + w / 2, z0 - 0.02), (x, z0 + rise * (w / 2) / (w / 2 + 0.45) - 0.12)])
    K.opening('dark', x, y0 + 0.22, z0 + 0.35, 0.7, 0.9, 0.0, -1.0, 'arch', 0.08)


PORCHES = [(-5.8, 3.6, 2.2), (0.0, 5.0, 2.7), (5.8, 3.6, 2.2)]      # (x, width, roof rise)
BX, ZE = 9.5, 3.9                               # the main range's half length and its eaves


def in_porch(x, pad=0.0):
    return any(abs(x - px) < pw / 2 + pad for px, pw, _ in PORCHES)


K.box('white', -BX, 0.0, BX, 3.4, -0.1, 4.0)                        # the wall into the caves
K.box('base', -BX - 0.1, -0.08, BX + 0.1, 3.4, -0.1, 0.45)          # its plinth
edges = [-BX - 0.1] + [v for px, pw, _ in PORCHES for v in (px - pw / 2 - 0.1, px + pw / 2 + 0.1)] + [BX + 0.1]
for a, b in zip(edges[::2], edges[1::2]):                            # the verandah between the porches
    K.box('base', a, -2.65, b, -0.08, -0.1, 0.3)
    K.box('white', a + 0.1, -2.45, b - 0.1, -1.95, 3.55, ZE)
cols = [-BX + 0.3 + (2 * BX - 0.6) * k / 10 for k in range(11)]
for x in cols:
    if in_porch(x, 0.5):
        continue
    K.box('white', x - 0.26, -2.46, x + 0.26, -1.94, 0.3, 0.5)
    K.box('white', x - 0.19, -2.39, x + 0.19, -2.01, 0.5, 3.3)
    K.box('white', x - 0.27, -2.47, x + 0.27, -1.93, 3.3, 3.55)
for a, b in zip(cols, cols[1:]):                                     # arched doors and windows in the wall
    x = (a + b) / 2
    if in_porch(x, 0.4):
        continue
    if round(x * 10) % 3:
        K.opening('door', x, 0.04, 0.45, 1.2, 2.5, 0.0, -1.0, 'arch', 0.12)
    else:
        K.opening('door', x, 0.04, 1.3, 0.9, 1.4, 0.0, -1.0, 'arch', 0.12)
roof('mainRoof', M['dbTilesX'], -BX - 0.6, BX + 0.6, -3.0, 3.6, ZE, 2.4, 3.2)
for k, (px, pw, rise) in enumerate(PORCHES):                         # the porches
    y0 = -4.6
    K.box('base', px - pw / 2 - 0.1, y0, px + pw / 2 + 0.1, -0.08, -0.1, 0.35)
    xs = [px - pw / 2 + 0.25, px + pw / 2 - 0.25] + ([px - 0.95, px + 0.95] if pw > 4 else [])
    for x in xs:
        for y in ((y0 + 0.3, -2.2) if abs(x - px) > 1.0 else (y0 + 0.3,)):
            K.box('white', x - 0.26, y - 0.26, x + 0.26, y + 0.26, 0.35, 0.55)
            K.box('white', x - 0.19, y - 0.19, x + 0.19, y + 0.19, 0.55, 3.3)
            K.box('white', x - 0.27, y - 0.27, x + 0.27, y + 0.27, 3.3, 3.55)
    K.box('white', px - pw / 2, y0 + 0.05, px + pw / 2, y0 + 0.55, 3.55, ZE)
    for s in (-1, 1):
        K.box('white', px + s * (pw / 2 - 0.25) - 0.22, y0 + 0.55, px + s * (pw / 2 - 0.25) + 0.22, 0.0, 3.55, ZE)
    K.opening('door', px, 0.04, 0.45, 1.6 if pw > 4 else 1.2, 3.0 if pw > 4 else 2.6, 0.0, -1.0, 'arch', 0.12)
    gable(f'porch{k}', px, pw, y0 - 0.45, 0.2, ZE, rise)


# ------------------------------------------------------------------ the Buddhas, as simple sculpted shapes
def ell(bm, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0):
    """An ellipsoid with its radii in metres, turned by yaw about the vertical and pitch about y."""
    m = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(pitch, 4, 'Y') @ Matrix.Diagonal((rx * S, ry * S, rz * S, 1.0))
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=1.0, matrix=m)


def seated(name, x, y, z, sc):
    """A seated Buddha facing the front: a lotus seat, the crossed legs and robed body, hands in the lap,
    the head with its hair, long ears and the flame on top, a gilded arch behind."""
    lathe(f'{name}Seat', M['dbWhite'], [(0.95 * sc * S, 0.0), (0.95 * sc * S, 0.18 * sc * S), (1.15 * sc * S, 0.32 * sc * S), (0.85 * sc * S, 0.5 * sc * S),
                                        (0.0, 0.5 * sc * S)], PL.p(x, y, z), segs=32)
    zb = z + 0.5 * sc
    bm = bmesh.new()
    ell(bm, x, y, zb + 0.28 * sc, 0.95 * sc, 0.62 * sc, 0.3 * sc)
    ell(bm, x, y + 0.12 * sc, zb + 0.95 * sc, 0.47 * sc, 0.36 * sc, 0.68 * sc)
    ell(bm, x, y + 0.12 * sc, zb + 1.42 * sc, 0.56 * sc, 0.34 * sc, 0.22 * sc)
    for s in (-1, 1):
        ell(bm, x + s * 0.52 * sc, y + 0.02 * sc, zb + 1.0 * sc, 0.17 * sc, 0.2 * sc, 0.5 * sc, pitch=s * 0.15)
    finish(f'{name}Robe', bm, M['dbRobe'], smooth_all=True)
    bm = bmesh.new()
    ell(bm, x, y - 0.3 * sc, zb + 0.58 * sc, 0.34 * sc, 0.2 * sc, 0.13 * sc)
    ell(bm, x, y + 0.1 * sc, zb + 1.92 * sc, 0.27 * sc, 0.27 * sc, 0.33 * sc)
    for s in (-1, 1):
        ell(bm, x + s * 0.28 * sc, y + 0.12 * sc, zb + 1.86 * sc, 0.06 * sc, 0.08 * sc, 0.22 * sc)
    finish(f'{name}Skin', bm, M['dbSkin'], smooth_all=True)
    bm = bmesh.new()
    ell(bm, x, y + 0.14 * sc, zb + 2.08 * sc, 0.28 * sc, 0.27 * sc, 0.24 * sc)
    ell(bm, x, y + 0.14 * sc, zb + 2.3 * sc, 0.14 * sc, 0.14 * sc, 0.12 * sc)
    finish(f'{name}Hair', bm, M['dbHair'], smooth_all=True)
    lathe(f'{name}Flame', M['dbGold'], [(0.08 * sc * S, 0.0), (0.06 * sc * S, 0.14 * sc * S), (0.0, 0.34 * sc * S)], PL.p(x, y + 0.14 * sc, zb + 2.38 * sc), segs=12)
    arch = [(x + 1.3 * sc * math.cos(a), y + 0.75 * sc, zb + 0.2 * sc + 2.3 * sc * math.sin(a) ** 0.8) for a in [math.pi * i / 16 for i in range(17)]]
    tube(f'{name}Arch', M['dbGold'], [PL.p(*p) for p in arch], 0.09 * sc * S)


def reclining(name, x0, x1, y, z):
    """The reclining Buddha on his right side along a plinth, his head to the east on a pillow."""
    L = x1 - x0
    K.box('white', x0 - 0.3, y - 0.9, x1 + 0.3, y + 0.9, z - 0.1, z + 0.55)
    zb = z + 0.55
    bm = bmesh.new()
    ell(bm, x0 + 0.47 * L, y, zb + 0.5, 0.4 * L, 0.55, 0.5)
    ell(bm, x0 + 0.5 * L, y - 0.05, zb + 0.95, 0.33 * L, 0.38, 0.22)
    ell(bm, x0 + 0.13 * L, y, zb + 0.42, 0.14 * L, 0.45, 0.4)
    finish(f'{name}Robe', bm, M['dbRobe'], smooth_all=True)
    bm = bmesh.new()
    ell(bm, x0 + 0.02 * L, y - 0.15, zb + 0.42, 0.06, 0.2, 0.32)
    ell(bm, x1 - 0.1 * L, y, zb + 1.05, 0.36, 0.33, 0.4)
    ell(bm, x1 - 0.1 * L - 0.05, y + 0.05, zb + 0.55, 0.42, 0.22, 0.15)
    finish(f'{name}Skin', bm, M['dbSkin'], smooth_all=True)
    bm = bmesh.new()
    ell(bm, x1 - 0.1 * L + 0.12, y + 0.04, zb + 1.08, 0.33, 0.33, 0.38)
    ell(bm, x1 - 0.1 * L + 0.42, y + 0.04, zb + 1.08, 0.15, 0.14, 0.14)
    finish(f'{name}Hair', bm, M['dbHair'], smooth_all=True)
    bm = bmesh.new()
    ell(bm, x1 - 0.1 * L, y, zb + 0.45, 0.6, 0.6, 0.42)
    finish(f'{name}Pillow', bm, M['dbPillow'], smooth_all=True)


seated('buddhaPorch', 0.0, -1.4, 0.35, 1.0)
reclining('buddhaReclining', -15.0, -11.0, cliff(-13.0) - 1.4, 0.0)
for k, x in enumerate((11.4, 12.8, 14.2)):
    K.box('white', x - 0.85, cliff(x) - 2.0, x + 0.85, cliff(x) - 0.2, -0.1, 0.35)
    seated(f'buddhaCave{k}', x, cliff(x) - 1.2, 0.35, 0.72)

# ------------------------------------------------------------------ the terrace's parapet, the steps, the stupa
XR = math.sqrt((PL.reach - 0.8) ** 2 - (-10.0 - PL.oy) ** 2)
for a, b in ((-XR, -2.5), (2.5, XR)):
    K.box('wall', a, -10.4, b, -9.6, -Z0 - 0.4, 0.0)
    K.box('white', a, -10.25, b, -9.75, 0.0, 0.85)
    K.box('base', a - 0.05, -10.32, b + 0.05, -9.68, 0.85, 1.0)
for j in range(4):                                                   # the steps up from the lawn
    y = -12.0 + 0.6 * j
    K.box('path', -2.0, y, 2.0, y + 0.6, H(0.0, y) - 0.4, -Z0 - 0.02 + 0.35 * (j + 1))
for s in (-1, 1):
    K.prism_x('wall', min(s * 2.0, s * 2.5), max(s * 2.0, s * 2.5), [(-12.2, -Z0 - 0.3), (-9.6, -Z0 - 0.3), (-9.6, 0.85), (-12.2, -Z0 + 0.6)])
ST = (14.6, -5.4)                                                    # the little stupa
lathe('stupa', M['dbWhite'], [(1.9 * S, 0.0), (1.9 * S, 0.5 * S), (1.6 * S, 0.5 * S), (1.6 * S, 0.9 * S), (1.45 * S, 0.9 * S), (1.45 * S, 1.2 * S),
                              (1.35 * S, 1.6 * S), (1.3 * S, 2.3 * S), (1.05 * S, 2.9 * S), (0.6 * S, 3.25 * S), (0.0, 3.35 * S)], PL.p(*ST, 0.0), segs=40, smooth=True)
K.box('white', ST[0] - 0.42, ST[1] - 0.42, ST[0] + 0.42, ST[1] + 0.42, 3.2, 3.75)
lathe('stupaSpire', M['dbGold'], [(0.28 * S, 0.0), (0.2 * S, 0.3 * S), (0.13 * S, 1.2 * S), (0.0, 1.7 * S)], PL.p(*ST, 3.75), segs=16, smooth=True)


# ------------------------------------------------------------------ frangipani, shrubs on the rock, visitors
def frangipani(x, y, sc, seed):
    """A frangipani: a short pale trunk forking into a few bare branches, each with a flat tuft of leaves and white flowers."""
    lr = random.Random(seed)
    z = H(x, y)
    fork = PL.p(x, y, z + 1.3 * sc)
    tube(f'frangTrunk{seed}', M['dbBark'], [PL.p(x, y, z - 0.2), fork], 0.2 * S * sc)
    for j in range(5):
        a = 2 * math.pi * j / 5 + lr.uniform(-0.3, 0.3)
        rr = lr.uniform(1.0, 1.5) * sc
        tip = (x + rr * math.cos(a), y + rr * math.sin(a), z + lr.uniform(2.9, 3.4) * sc)
        tube(f'frangBranch{seed}x{j}', M['dbBark'], [fork, PL.p(x + 0.45 * rr * math.cos(a), y + 0.45 * rr * math.sin(a), z + 2.2 * sc), PL.p(*tip)], 0.1 * S * sc)
        K.blob('leafF', tip[0], tip[1], tip[2] + 0.2 * sc, lr.uniform(0.75, 0.9) * sc, 0.4)
        for i in range(4):
            b = lr.uniform(0.0, 2 * math.pi)
            K.blob('flowerW', tip[0] + 0.45 * sc * math.cos(b), tip[1] + 0.45 * sc * math.sin(b), tip[2] + 0.5 * sc, 0.15, 0.7)
    K.blob('leafF', x, y, z + 3.5 * sc, 0.9 * sc, 0.4)


for k, (x, y, sc) in enumerate(((-9.5, -7.4, 1.0), (8.6, -7.2, 0.95), (-5.6, -14.6, 1.1), (6.0, -15.2, 1.05), (-11.8, -12.8, 0.95))):
    frangipani(x, y, sc, k)
k = 0
while k < 26:                                                        # shrubs tufting the rock's top
    X, Y = rng.uniform(-16.0, 16.0), rng.uniform(5.0, 18.0)
    if math.hypot(X - PL.ox, Y - PL.oy) < PL.reach - 1.5 and Y - cliff(X) > 1.2 and env(X) > 0.3:
        K.blob('shrub', X, Y, H(X, Y) + 0.1, rng.uniform(0.6, 1.1), 0.6)
        k += 1

spots = [(-4.0, -6.0), (3.4, -5.6), (-1.2, -8.4), (1.2, -14.0), (-2.4, -17.0), (-12.6, -3.6), (11.4, -3.2), (-9.0, -3.6)]
K.people([(x, y, H(x, y)) for x, y in spots], PL.people_scale(1.0), seed=4500)

K.build({'white': M['dbWhite'], 'base': M['dbBase'], 'door': M['dbDoor'], 'dark': M['dbDark'], 'wall': M['dbWall'], 'path': M['dbPave'],
         'leafF': M['dbLeafF'], 'flowerW': M['dbFlowerW'], 'shrub': M['dbShrub']})
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the front turned a little to the viewer
land.matrix_world = R @ land.matrix_world
for ob in set(bpy.data.objects) - BEFORE:         # all built on the terrace's level, lifted to stand on the ground
    ob.matrix_world = R @ Matrix.Translation((0.0, 0.0, Z0 * S)) @ ob.matrix_world
render('dambulla')
