# The Longmen Grottoes in the high-quality look (hq.py, parts.py), laid out in metres: a short section of
# the limestone cliff over the Yi River near Luoyang, cut square like a museum model. In it the great open
# niche of the Fengxian shrine: the giant seated Vairocana Buddha on his lotus throne, a flame-edged
# aureole and haloes carved on the wall behind him; on either side a disciple, a crowned bodhisattva, a
# heavenly king holding a stupa and a muscled guardian, standing on lotus pedestals. The niche's paved
# floor and its balustraded front, the long stair down to the riverside walk and its railing, the river.
# Either side, the cliff honeycombed with small niches and a few caves with seated Buddhas; scrub and
# trees along its top. Visitors. The cliff is drawn lower than it is (cut just above the aureole), the
# niche a little narrower and shallower.
# Run: blender -b --factory-startup -P longmen.py -- longmen-1024.png 1024 longmen.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(273834)
PL = Plan(0.0400, origin=(0.0, 0.0))
S = PL.S


def masonry(name, shades, mortar, w, h, joint=0.05, rough=0.9):
    """Coursed stone: uneven courses about h metres high of blocks about w metres long, each one of
    `shades`, the joints `mortar`; flags on the tops."""
    mat = material(name, shades[0], rough)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links

    def op(kind, *ins):
        m = n.new('ShaderNodeMath')
        m.operation = kind
        for i, v in enumerate(ins):
            if isinstance(v, float):
                m.inputs[i].default_value = v
            else:
                l.new(v, m.inputs[i])
        return m.outputs[0]

    def voronoi(dims, socket, src, feature='F1'):
        v = n.new('ShaderNodeTexVoronoi')
        v.voronoi_dimensions, v.feature = dims, feature
        v.inputs['Scale'].default_value = 1.0
        l.new(src, v.inputs[socket])
        return v

    def red(v):
        c = n.new('ShaderNodeSeparateColor')
        l.new(v.outputs['Color'], c.inputs['Color'])
        return c.outputs['Red']

    def blend(a, b, f):
        return op('ADD', a, op('MULTIPLY', op('SUBTRACT', b, a), f))

    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], sep.inputs['Vector'])
    zh = op('DIVIDE', sep.outputs['Z'], h * S)
    course = op('ADD', zh, op('MULTIPLY', op('SINE', op('MULTIPLY', zh, 2.3)), 0.15))
    run = op('ADD', op('DIVIDE', op('ADD', sep.outputs['X'], sep.outputs['Y']), w * S), op('MULTIPLY', op('FLOOR', course), 13.1))
    units, unit_ends = voronoi('1D', 'W', run), voronoi('1D', 'W', run, 'DISTANCE_TO_EDGE')
    vec = n.new('ShaderNodeCombineXYZ')
    l.new(op('DIVIDE', sep.outputs['X'], w * S), vec.inputs['X'])
    l.new(op('DIVIDE', sep.outputs['Y'], w * S), vec.inputs['Y'])
    flags, flag_edges = voronoi('2D', 'Vector', vec.outputs['Vector']), voronoi('2D', 'Vector', vec.outputs['Vector'], 'DISTANCE_TO_EDGE')
    up = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Normal'], up.inputs['Vector'])
    flat = n.new('ShaderNodeMapRange')               # 0 on a wall, 1 on a top
    flat.inputs['From Min'].default_value, flat.inputs['From Max'].default_value = 0.6, 0.8
    l.new(op('ABSOLUTE', up.outputs['Z']), flat.inputs['Value'])
    flat = flat.outputs['Result']
    shade = n.new('ShaderNodeValToRGB')
    shade.color_ramp.interpolation = 'CONSTANT'
    els = shade.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin(shades[0])
    els[1].position, els[1].color = 1.0 / len(shades), lin(shades[1])
    for i, c in enumerate(shades[2:], 2):
        els.new(i / len(shades)).color = lin(c)
    l.new(blend(red(units), red(flags), flat), shade.inputs['Fac'])
    gap = blend(op('MINIMUM', op('MULTIPLY', unit_ends.outputs['Distance'], w), op('MULTIPLY', op('PINGPONG', course, 0.5), h)),
                op('MULTIPLY', flag_edges.outputs['Distance'], w), flat)
    face = n.new('ShaderNodeMapRange')
    face.inputs['From Min'].default_value = joint * 0.3
    face.inputs['From Max'].default_value = joint
    l.new(gap, face.inputs['Value'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs['A'].default_value = lin(mortar)
    l.new(shade.outputs['Color'], mix.inputs['B'])
    l.new(face.outputs['Result'], mix.inputs['Factor'])
    l.new(mix.outputs['Result'], n['Principled BSDF'].inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.6
    bump.inputs['Distance'].default_value = 0.003
    l.new(face.outputs['Result'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], n['Principled BSDF'].inputs['Normal'])
    return mat


def rock(name, colours, patch, rough=0.95):
    """Weathered limestone: patches of several greys and buffs, drawn out downwards into rain streaks."""
    mat = material(name, colours[0], rough, bump=0.8, bump_scale=600)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0, 1.0, 0.3)
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], mp.inputs['Vector'])
    noise = n.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 1.0 / (patch * S)
    noise.inputs['Detail'].default_value = 8.0
    noise.inputs['Roughness'].default_value = 0.6
    l.new(mp.outputs['Vector'], noise.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.3, lin(colours[0])
    els[1].position, els[1].color = 0.7, lin(colours[-1])
    for i, c in enumerate(colours[1:-1], 1):
        els.new(0.3 + 0.4 * i / (len(colours) - 1)).color = lin(c)
    l.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['lmCliff'] = rock('lmCliff', ['#958c7a', '#a59c89', '#8b8372', '#ada490', '#9a917e', '#837c6d'], 2.2)
M['lmCarve'] = material('lmCarve', '#cdc3ad', 0.9, vary='#c0b59e', vary_scale=60, bump=0.5, bump_scale=400)
M['lmHalo'] = material('lmHalo', '#bfb49e', 0.9, vary='#b4a993', vary_scale=60, bump=0.4, bump_scale=400)
M['lmShade'] = material('lmShade', '#756c5f', 0.9)
M['lmNiche'] = material('lmNiche', '#4d473f', 0.95)
M['lmPave'] = masonry('lmPave', ['#bab3a3', '#afa896', '#c3bcaa', '#a9a191'], '#9d9686', 1.2, 0.5)
M['lmRail'] = material('lmRail', '#d8d3c6', 0.6, vary='#ccc6b8', vary_scale=40)
M['lmWater'] = material('lmWater', '#5d8789', 0.06, vary='#678f8f', vary_scale=4, coat=0.7)
M['lmGrass'] = material('lmGrass', '#86935a', 0.95, vary='#7c8a52', vary_scale=40, bump=0.4, bump_scale=300)
M['lmWalk'] = material('lmWalk', '#bfb8a7', 0.9, vary='#b4ad9c', vary_scale=60, bump=0.3, bump_scale=400)
M['lmBed'] = material('lmBed', '#6f7560', 0.95)
M['lmSoil'] = material('lmSoil', '#7d8650', 0.95, vary='#8a7f5a', vary_scale=40, bump=0.5, bump_scale=300)
M['lmScrub'] = material('lmScrub', '#5f7440', 0.9, vary='#6b7f49', vary_scale=14)
M['lmPine'] = material('lmPine', '#4e6838', 0.9, vary='#5a7442', vary_scale=12)
M['lmBark'] = material('lmBark', '#5a4a3c', 0.9)

# ------------------------------------------------------------------ the plan
ZK, YQ = 1.6, -21.5                               # the riverside walk and its quay's edge
ZF = 7.0                                          # the niche's floor
ZT = ZF + 21.0                                    # the cliff's top


def wig(x):
    """How far the rough cliff face stands out (negative) or back from its line, x metres along."""
    return (0.45 * math.sin(x / 2.3 + 1.0) + 0.3 * math.sin(x / 1.1 + 2.0) - 0.1) * min(1.0, (abs(x) - 16.0) / 2.0)


LEFT = [(-30.0 + k, wig(-30.0 + k)) for k in range(14)]
RIGHT = [(17.0 + k, wig(17.0 + k)) for k in range(14)]
FRONT = LEFT + [(-16.0, 0.0)] + [(16.0, 0.0)] + RIGHT
NOTCH = LEFT + [(-16.0, 0.0), (-10.5, 11.0), (10.5, 11.0), (16.0, 0.0)] + RIGHT + [(30.0, 17.0), (-30.0, 17.0)]


def face(x):
    """The cliff face at x: the y of its surface and its outward normal."""
    for (ax, ay), (bx, by) in zip(FRONT, FRONT[1:]):
        if ax <= x <= bx:
            L = math.hypot(bx - ax, by - ay)
            return ay + (by - ay) * (x - ax) / (bx - ax), (by - ay) / L, -(bx - ax) / L
    return 0.0, 0.0, -1.0
PLAT = [(-18.0, -3.0), (18.0, -3.0), (18.0, 0.0), (16.0, 0.0), (10.5, 11.0), (-10.5, 11.0), (-16.0, 0.0), (-18.0, 0.0)]
SW = 3.2                                          # the stair's half-width


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def H(X, Y):
    if Y < YQ - 0.4:
        return -1.5
    if Y < -15.0:
        return ZK
    return ZK + 0.6 * min(1.0, (Y + 15.0) / 15.0)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y < YQ - 0.4:
        return 2
    if Y < -15.0 or (abs(X) < SW + 1.2 and Y < -2.0):
        return 1
    return 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['lmGrass'], M['lmWalk'], M['lmBed']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the cliff, cut square, its soil and scrub on top
K.solid('cliff', NOTCH, -0.5, ZT)
K.solid('soil', offset_outline(NOTCH, -0.3), ZT - 0.1, ZT + 0.35)
for x0, x1 in ((-29.0, -16.5), (16.5, 29.0), (-10.0, 10.0)):              # boulders along the top's front edge
    for _ in range(6):
        x = rng.uniform(x0, x1)
        y = (11.0 if abs(x) < 10.5 else face(x)[0]) + rng.uniform(0.9, 1.6)
        K.blob('rock', x, y, ZT + 0.2, rng.uniform(0.7, 1.3), 0.55)
for _ in range(80):                                                        # scrub on top
    x, y = rng.uniform(-29.0, 29.0), rng.uniform(1.2, 16.2)
    if abs(x) < 17.0 and y < 12.0:
        continue
    K.blob('scrub', x, y, ZT + 0.55, rng.uniform(0.6, 1.2), 0.6)


def tree(x, y, z, h, r):
    lathe(f'lmTrunk{x:.0f}{y:.0f}', M['lmBark'], [(0.0, 0.0), (0.3 * S, 0.0), (0.2 * S, (h - r) * S), (0.0, (h - r) * S)], PL.p(x, y, z - 0.2), segs=8)
    blob_cloud(f'lmCrown{x:.0f}{y:.0f}', M['lmPine'], [(PL.p(x + dx * r, y + dy * r, z + h - r * (0.5 - dz)), rr * r * S, 0.7)
                                                       for dx, dy, dz, rr in ((0.0, 0.0, 0.2, 0.8), (0.45, 0.2, 0.0, 0.6), (-0.4, 0.25, 0.05, 0.6), (0.1, -0.35, 0.0, 0.55))],
               subdivisions=3)


for x, y, z, h, r in ((-25.0, 12.5, ZT + 0.35, 7.0, 2.6), (23.5, 13.0, ZT + 0.35, 6.5, 2.4), (-19.5, 14.5, ZT + 0.35, 5.5, 2.0), (6.0, 15.0, ZT + 0.35, 5.0, 2.0)):
    tree(x, y, z, h, r)

# ------------------------------------------------------------------ the honeycomb of small niches and the caves either side
CAVES = [(-23.5, 2.6, 5.4, 7.0), (-27.6, 12.0, 2.6, 3.4), (-19.4, 14.0, 2.8, 3.6), (-24.0, 18.6, 2.4, 3.0), (21.5, 2.8, 3.4, 4.4), (26.6, 9.5, 2.6, 3.4),
         (19.6, 13.0, 2.4, 3.2), (25.0, 17.4, 2.6, 3.4)]                     # (x, sill, width, height)


def seated(name, x, y, z, h, ny=-1.0):
    """A small seated Buddha h metres tall carved in a cave, facing the front."""
    lathe(f'{name}Legs', M['lmCarve'], [(0.0, 0.0), (0.33 * h * S, 0.0), (0.34 * h * S, 0.12 * h * S), (0.25 * h * S, 0.24 * h * S), (0.0, 0.26 * h * S)],
          PL.p(x, y + ny * 0.05 * h, z), segs=16, sy=0.55)
    lathe(f'{name}Body', M['lmCarve'], [(0.0, 0.0), (0.2 * h * S, 0.0), (0.22 * h * S, 0.3 * h * S), (0.2 * h * S, 0.48 * h * S), (0.08 * h * S, 0.55 * h * S),
                                        (0.0, 0.56 * h * S)], PL.p(x, y - ny * 0.02 * h, z + 0.15 * h), segs=16, sy=0.65)
    lathe(f'{name}Head', M['lmCarve'], [(0.0, 0.0), (0.09 * h * S, 0.02 * h * S), (0.11 * h * S, 0.1 * h * S), (0.09 * h * S, 0.18 * h * S), (0.04 * h * S, 0.24 * h * S),
                                        (0.0, 0.25 * h * S)], PL.p(x, y, z + 0.7 * h), segs=16, smooth=True)


for k, (x, z, w, h) in enumerate(CAVES):
    y, nx, ny = face(x)
    K.opening('niche', x, y, z, w, h, nx, ny, shape='round', depth=0.3 + 0.12 * w)
    K.relief('carve', x, y, nx, ny, 0.0, 0.25 + 0.06 * w, [(-w / 2 - 0.45, z - 0.35), (w / 2 + 0.45, z - 0.35), (w / 2 + 0.45, z), (-w / 2 - 0.45, z)])   # the sill
    seated(f'lmCave{k}', x, y - 0.2 - 0.12 * h, z, h * 0.72)
TAKEN = list(CAVES)


def free(x, z, w, h):
    return all(abs(x - cx) > (cw + w) / 2 + 0.3 or z + h < cz - 0.3 or z > cz + ch + 0.3 for cx, cz, cw, ch in TAKEN)


for x0, x1 in ((-29.3, -16.9), (16.9, 29.3)):                              # niches in clusters, and odd ones between
    for _ in range(14):
        gx, gz = rng.uniform(x0 + 1.0, x1 - 1.0), rng.uniform(3.0, ZT - 3.0)
        for _ in range(rng.randint(4, 9)):
            w = rng.uniform(0.4, 1.1)
            h = w * rng.uniform(1.1, 1.6)
            x, z = gx + rng.uniform(-2.2, 2.2), gz + rng.uniform(-2.0, 2.0)
            if x0 < x - w / 2 and x + w / 2 < x1 and 2.8 < z and z + h < ZT - 1.0 and free(x, z, w, h):
                y, nx, ny = face(x)
                K.opening('niche', x, y, z, w, h, nx, ny, shape='round' if rng.random() < 0.5 else 'rect', depth=0.4)
                TAKEN.append((x, z, w, h))
    for _ in range(45):
        w = rng.uniform(0.3, 0.5)
        x, z = rng.uniform(x0 + 0.4, x1 - 0.4), rng.uniform(2.8, ZT - 1.5)
        if free(x, z, w, w * 1.3):
            y, nx, ny = face(x)
            K.opening('niche', x, y, z, w, w * 1.3, nx, ny, shape='rect', depth=0.4)
            TAKEN.append((x, z, w, w * 1.3))

# ------------------------------------------------------------------ the Fengxian niche: its floor, balustrade and stair
K.solid('pave', PLAT, -0.5, ZF)
for x0, x1 in ((-18.0, -SW - 0.5), (SW + 0.5, 18.0)):
    n = max(1, round((x1 - x0) / 2.0))
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        K.box('rail', x - 0.18, -2.95, x + 0.18, -2.59, ZF, ZF + 1.05)
    K.box('rail', x0, -2.9, x1, -2.64, ZF + 0.85, ZF + 1.0)
NST = 18
for j in range(NST):
    y0, y1 = -15.0 + 12.0 * j / NST, -15.0 + 12.0 * (j + 1) / NST
    top = ZK + (ZF - ZK) * (j + 1) / NST
    K.box('pave', -SW, y0, SW, y1, ZK - 0.5, top)
    for s in (-1, 1):
        K.box('pave', s * SW, y0, s * (SW + 0.5), y1, ZK - 0.5, top + 0.9)

# the riverside walk: its quay, railing, and the river
K.clipped('pave', [(-40.0, YQ - 0.8), (40.0, YQ - 0.8), (40.0, YQ), (-40.0, YQ)], -1.6, ZK + 0.05)
posts = [x for x in [-36.0 + 2.4 * k for k in range(31)] if PL.r(x, YQ - 0.4) < PL.reach - 1.6]
for x in posts:
    K.box('rail', x - 0.15, YQ - 0.55, x + 0.15, YQ - 0.25, ZK, ZK + 1.0)
K.box('rail', posts[0], YQ - 0.5, posts[-1], YQ - 0.3, ZK + 0.82, ZK + 0.97)
K.clipped('water', [(-40.0, -45.0), (40.0, -45.0), (40.0, YQ - 0.7), (-40.0, YQ - 0.7)], -1.6, 0.0)
for x in (-30.0, -26.0, -21.0, 20.0, 24.5, 28.5):                          # shrubs at the cliff's foot
    for _ in range(3):
        bx = x + rng.uniform(-1.0, 1.0)
        K.blob('scrub', bx, rng.uniform(-2.2, -1.0), H(bx, -1.5) + 0.4, rng.uniform(0.6, 0.9), 0.7)


# ------------------------------------------------------------------ the great carvings
def frame(x, y, f):
    """Maps (a to the side, b forward, z) in metres round a figure at (x, y) facing f to the tile."""
    fx, fy = f
    return lambda a, b, z: PL.p(x + a * fy + b * fx, y - a * fx + b * fy, z)


def turned(x, y, z, f):
    return Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(math.atan2(f[1], f[0]) + math.pi / 2, 4, 'Z')


BODIES = {'monk': [(0.0, 0.0), (0.15, 0.0), (0.155, 0.05), (0.13, 0.35), (0.115, 0.55), (0.125, 0.7), (0.135, 0.79), (0.08, 0.84), (0.045, 0.86), (0.0, 0.87)],
          'bodhi': [(0.0, 0.0), (0.14, 0.0), (0.13, 0.1), (0.11, 0.4), (0.09, 0.55), (0.115, 0.72), (0.125, 0.8), (0.06, 0.85), (0.0, 0.86)],
          'king': [(0.0, 0.0), (0.16, 0.0), (0.17, 0.12), (0.12, 0.3), (0.135, 0.5), (0.165, 0.72), (0.175, 0.8), (0.07, 0.85), (0.0, 0.86)],
          'guard': [(0.0, 0.0), (0.15, 0.0), (0.12, 0.3), (0.12, 0.5), (0.145, 0.6), (0.195, 0.78), (0.12, 0.84), (0.0, 0.86)]}
ARMS = {'monk': ([(-0.15, 0.0, 0.79), (-0.17, 0.06, 0.62), (-0.04, 0.12, 0.6)], [(0.15, 0.0, 0.79), (0.17, 0.06, 0.62), (0.04, 0.12, 0.6)]),
        'bodhi': ([(-0.13, 0.0, 0.78), (-0.17, 0.06, 0.65), (-0.1, 0.12, 0.72)], [(0.13, 0.0, 0.78), (0.16, 0.03, 0.6), (0.15, 0.06, 0.45)]),
        'king': ([(-0.16, 0.0, 0.79), (-0.24, 0.03, 0.64), (-0.14, 0.06, 0.55)], [(0.16, 0.0, 0.79), (0.26, 0.03, 0.85), (0.26, 0.06, 1.0)]),
        'guard': ([(-0.18, 0.0, 0.78), (-0.25, 0.06, 0.6), (-0.22, 0.1, 0.46)], [(0.18, 0.0, 0.78), (0.3, 0.05, 0.82), (0.28, 0.1, 0.98)])}


def figure(name, x, y, h, kind, f):
    """A standing carved figure h metres tall on a lotus pedestal on the niche floor, facing f."""
    pr = 0.15 * h
    lathe(f'{name}Lotus', M['lmCarve'], [(0.0, 0.0), (pr * S, 0.0), (pr * 1.05 * S, 0.3 * S), (pr * 0.85 * S, 0.5 * S), (pr * S, 0.8 * S), (pr * 1.1 * S, 1.0 * S),
                                         (0.0, 1.0 * S)], (0.0, 0.0, 0.0), segs=24, matrix=turned(x, y, ZF, f), sy=0.8)
    zb, hb = ZF + 1.0, h - 1.0
    lathe(f'{name}Body', M['lmCarve'], [(r * hb * S, z * hb * S) for r, z in BODIES[kind]], (0.0, 0.0, 0.0), segs=24, matrix=turned(x, y, zb, f), sy=0.72, smooth=True)
    zh = zb + 0.845 * hb
    lathe(f'{name}Head', M['lmCarve'], [(r * hb * S, z * hb * S) for r, z in ((0.0, 0.0), (0.05, 0.0), (0.072, 0.03), (0.078, 0.07), (0.07, 0.11), (0.045, 0.14),
                                                                            (0.0, 0.15))], PL.p(x, y, zh), segs=20, smooth=True)
    if kind == 'bodhi':
        lathe(f'{name}Crown', M['lmCarve'], [(r * hb * S, z * hb * S) for r, z in ((0.0, 0.0), (0.06, 0.0), (0.075, 0.06), (0.05, 0.08), (0.0, 0.09))],
              PL.p(x, y, zh + 0.12 * hb), segs=12)
    if kind == 'king':
        lathe(f'{name}Helm', M['lmCarve'], [(r * hb * S, z * hb * S) for r, z in ((0.0, 0.0), (0.085, 0.0), (0.082, 0.05), (0.035, 0.09), (0.0, 0.1))],
              PL.p(x, y, zh + 0.07 * hb), segs=12)
    to = frame(x, y, f)
    for k, arm in enumerate(ARMS[kind]):
        tube(f'{name}Arm{k}', M['lmCarve'], [to(a * hb, b * hb, zb + z * hb) for a, b, z in arm], (0.055 if kind == 'guard' else 0.045) * hb * S)
    if kind == 'bodhi':
        tube(f'{name}Jewels', M['lmCarve'], [to(0.1 * hb * math.sin(t), 0.09 * hb, zb + (0.8 - 0.09 * math.cos(t)) * hb) for t in [-1.2 + 0.3 * k for k in range(9)]],
             0.012 * hb * S)
    if kind == 'king':
        a, b, z = ARMS['king'][1][-1]
        lathe(f'{name}Stupa', M['lmCarve'], [(0.0, 0.0), (0.06 * hb * S, 0.0), (0.06 * hb * S, 0.03 * hb * S), (0.045 * hb * S, 0.07 * hb * S), (0.012 * hb * S, 0.1 * hb * S),
                                             (0.0, 0.12 * hb * S)], to(a * hb, b * hb, zb + z * hb + 0.03 * hb), segs=12)
        blob_cloud(f'{name}Demon', M['lmCarve'], [(to(0.0, 0.17 * h, ZF + 0.55), 0.75 * S, 0.6), (to(0.45, 0.2 * h, ZF + 0.9), 0.45 * S, 1.0)], subdivisions=2)


# the wall behind the Buddha: a flame-edged aureole, his body's halo and his head's
BX, BY = 0.0, 7.0                                 # the Buddha's middle
ZS = ZF + 3.2                                     # his seat
flame = [((8.4 + 0.6 * (k % 2)) * math.sin(2 * math.pi * k / 48), ZF + 11.2 - (9.0 + 0.6 * (k % 2)) * math.cos(2 * math.pi * k / 48)) for k in range(48)]
K.relief('halo', 0.0, 11.0, 0.0, -1.0, 0.0, 0.3, flame)
K.relief('halo', 0.0, 11.0, 0.0, -1.0, 0.0, 0.5, [(7.4 * math.sin(2 * math.pi * k / 48), ZF + 11.1 - 8.2 * math.cos(2 * math.pi * k / 48)) for k in range(48)])
for r, d in ((3.7, 0.75), (2.6, 0.95)):
    K.relief('halo', 0.0, 11.0, 0.0, -1.0, 0.0, d, [(r * math.sin(2 * math.pi * k / 40), ZS + 10.3 - r * math.cos(2 * math.pi * k / 40)) for k in range(40)])

# Vairocana on his lotus throne
lathe('lmThrone', M['lmCarve'], [(0.0, 0.0), (4.8 * S, 0.0), (4.8 * S, 0.8 * S), (4.0 * S, 1.05 * S), (3.6 * S, 2.2 * S), (4.4 * S, 2.6 * S), (4.7 * S, 3.2 * S),
                                 (0.0, 3.2 * S)], PL.p(BX, BY + 0.2, ZF), segs=8, sy=0.85)
lathe('lmLegs', M['lmCarve'], [(0.0, 0.0), (4.6 * S, 0.0), (4.75 * S, 1.2 * S), (4.25 * S, 2.3 * S), (3.0 * S, 2.9 * S), (0.0, 3.1 * S)], PL.p(BX, BY - 0.6, ZS), segs=36,
      sy=0.55, smooth=True)
TORSO = [(0.0, 0.0), (2.6, 0.0), (2.9, 1.6), (3.15, 3.4), (3.4, 5.0), (2.9, 5.9), (1.3, 6.5), (1.1, 6.9), (0.0, 7.0)]
lathe('lmTorso', M['lmCarve'], [(r * S, z * S) for r, z in TORSO], PL.p(BX, BY + 0.6, ZS + 1.4), segs=36, sy=0.62, smooth=True)
ZN = ZS + 8.2                                     # his neck
lathe('lmHead', M['lmCarve'], [(r * S, z * S) for r, z in ((0.0, 0.0), (1.1, 0.05), (1.6, 0.6), (1.85, 1.6), (1.9, 2.5), (1.65, 3.3), (1.15, 3.75), (0.0, 3.9))],
      PL.p(BX, BY + 0.4, ZN - 0.1), segs=32, sy=0.9, smooth=True)
lathe('lmTopknot', M['lmCarve'], [(r * S, z * S) for r, z in ((0.0, 0.0), (1.15, 0.0), (1.2, 0.4), (0.9, 0.9), (0.0, 1.05))], PL.p(BX, BY + 0.5, ZN + 3.55), segs=24,
      smooth=True)
for s in (-1, 1):
    tube(f'lmEar{s}', M['lmCarve'], [PL.p(BX + s * 1.8, BY + 0.7, ZN + 2.8), PL.p(BX + s * 1.98, BY + 0.6, ZN + 1.7), PL.p(BX + s * 1.9, BY + 0.5, ZN + 0.55),
                                     PL.p(BX + s * 1.7, BY + 0.45, ZN + 0.3)], 0.24 * S)
    K.box('shade', BX + s * 0.75 - 0.45, BY + 0.4 - 1.8, BX + s * 0.75 + 0.45, BY + 0.4 - 1.5, ZN + 2.15, ZN + 2.33)           # his downcast eyes
    tube(f'lmArm{s}', M['lmCarve'], [PL.p(BX + s * 3.2, BY + 0.6, ZS + 6.2), PL.p(BX + s * 3.7, BY - 0.2, ZS + 4.0), PL.p(BX + s * 3.0, BY - 1.2, ZS + 2.6),
                                     PL.p(BX + s * 1.0, BY - 1.6, ZS + 2.5)], 0.95 * S)
blob_cloud('lmNose', M['lmCarve'], [(PL.p(BX, BY + 0.4 - 1.72, ZN + 1.6), 0.3 * S, 1.3)], subdivisions=2)
for k in range(3):                                # the robe's folds, falling in loops from his shoulders
    zk = ZS + 6.4 - 0.75 * k
    pts = []
    for j in range(13):
        t = -1.2 + 2.4 * j / 12
        r = 3.3 - 0.12 * k - 0.25 * math.cos(t * math.pi / 2.4)
        pts.append(PL.p(BX + r * math.sin(t), BY + 0.6 - 0.62 * r * math.cos(t) - 0.06, zk - (1.9 - 0.2 * k) * math.cos(t * math.pi / 2.4)))
    tube(f'lmFold{k}', M['lmCarve'], pts, 0.11 * S)

# disciples, bodhisattvas, heavenly kings and guardians either side
for s in (-1, 1):
    figure(f'lmDisciple{s}', s * 6.6, 9.4, 10.5, 'monk', (0.0, -1.0))
    for t, h, kind in ((0.2, 13.0, 'bodhi'), (0.55, 11.5, 'king'), (0.86, 10.5, 'guard')):
        wx, wy = s * (10.5 + 5.5 * t), 11.0 - 11.0 * t                    # a point on the side wall
        nx, ny = -s * 0.894, -0.447                                        # the wall's normal, into the niche
        f = (nx * 0.65, ny * 0.65 - 0.35)
        fl = math.hypot(*f)
        figure(f'lmSide{s}{kind}', wx + nx * 1.5, wy + ny * 1.5, h, kind, (f[0] / fl, f[1] / fl))


def step_z(y):
    return ZK + (ZF - ZK) * (int((y + 15.0) / 12.0 * NST) + 1) / NST


spots = [(-12.0, -18.0, ZK), (9.0, -19.0, ZK), (-24.0, -17.5, ZK), (0.9, -10.0, step_z(-10.0)), (-1.0, -6.0, step_z(-6.0)), (-2.0, -1.5, ZF), (3.5, 2.5, ZF),
         (-5.0, 3.5, ZF), (12.0, -1.8, ZF)]
K.people(spots, PL.people_scale(1.0), seed=273834)

K.build({'cliff': M['lmCliff'], 'rock': M['lmCliff'], 'soil': M['lmSoil'], 'scrub': M['lmScrub'], 'niche': M['lmNiche'], 'carve': M['lmCarve'], 'halo': M['lmHalo'],
         'shade': M['lmShade'], 'pave': M['lmPave'], 'rail': M['lmRail'], 'water': M['lmWater']})
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the niche turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('longmen')
