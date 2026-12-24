# The Pampulha Modern Ensemble, in the high-quality look (hq.py, parts.py), laid out in metres: Niemeyer's
# Church of St Francis of Assisi on the shore of Pampulha's lake. The nave under its tall parabolic vault,
# narrowing towards the altar, faced in small pale tiles; behind it the row of four smaller parabolic vaults
# whose waves make the back of the church, their ends filled with Portinari's mural of blue and white
# azulejos; the glass front with its brise-soleil; the bell tower widening towards its top with its cross,
# and the sloping canopy from it to the door. Round it lawns with Burle Marx's sweeping beds of coloured
# foliage, imperial palms, the paved forecourt, the lakeside walk and the lake.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P pampulha.py -- pampulha-1024.png 1024 pampulha.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1943)
PL = Plan(0.0439, origin=(-1.0, 6.0))
S = PL.S


def azulejo(name, tile=0.45, figure=2.4):
    """Portinari's panel: square glazed tiles, white, painted in blues in flowing figures."""
    mat = material(name, '#f0f1ee', 0.22, coat=0.4)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    tc = n.new('ShaderNodeTexCoord')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], sep.inputs['Vector'])
    face = n.new('ShaderNodeCombineXYZ')                       # the panel's plane: x across it, z up it
    l.new(sep.outputs['X'], face.inputs['X'])
    l.new(sep.outputs['Z'], face.inputs['Y'])
    l.new(sep.outputs['Y'], face.inputs['Z'])
    noise = n.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 1.0 / (figure * S)
    noise.inputs['Detail'].default_value = 3.0
    l.new(face.outputs['Vector'], noise.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin('#f0f1ee')
    els[1].position, els[1].color = 0.44, lin('#24519c')
    for at, colour in ((0.475, '#8eb0da'), (0.55, '#24519c'), (0.585, '#f0f1ee'), (0.66, '#3d69b0'), (0.69, '#f0f1ee')):
        el = els.new(at)
        el.color = lin(colour)
    l.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    grid = n.new('ShaderNodeTexBrick')
    grid.offset = 0.0
    grid.inputs['Scale'].default_value = 1.0
    grid.inputs['Brick Width'].default_value = tile * S
    grid.inputs['Row Height'].default_value = tile * S
    grid.inputs['Mortar Size'].default_value = 0.035 * S
    l.new(face.outputs['Vector'], grid.inputs['Vector'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(grid.outputs['Fac'], mix.inputs['Factor'])
    l.new(ramp.outputs['Color'], mix.inputs['A'])
    mix.inputs['B'].default_value = lin('#c9ccd0')
    l.new(mix.outputs['Result'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['pmShell'] = cavity(mosaic('pmShell', [(6, '#eef1f2'), (3, '#dfe6ec'), (1, '#c9d7e5')], scale=1.0 / (0.4 * S), mortar='#d3d7d9', rough=0.35), 0.03, 0.55)
M['pmTiles'] = azulejo('pmTiles')
M['pmWhite'] = cavity(material('pmWhite', '#f1f0ec', 0.6, vary='#e8e7e2', vary_scale=14, bump=0.05, bump_scale=220), 0.02, 0.55)
M['pmGlass'] = material('pmGlass', '#4a5e6a', 0.15, vary='#56707d', vary_scale=4, coat=0.5)
M['pmDark'] = material('pmDark', '#2b2d2f', 0.9)
M['pmDoor'] = material('pmDoor', '#6b4a2e', 0.6)
M['pmPalm'] = material('pmPalm', '#4d8a3a', 0.8, vary='#5c9a44', vary_scale=10)
M['pmShrub'] = material('pmShrub', '#3e6e34', 0.85, vary='#4b7e3c', vary_scale=20)
M['pmGrass'] = material('pmGrass', '#6fa645', 0.9, vary='#62983e', vary_scale=12, bump=0.3, bump_scale=200)
M['pmPave'] = ashlar('pmPave', '#dcd6ca', '#bdb7ab', '#d3cdc0', 1.2, 1.2, S)
M['pmWalk'] = mosaic('pmWalk', [(5, '#e7e3d9'), (1, '#4c4f52')], scale=1.0 / (0.3 * S), mortar='#cfcabe', rough=0.6)
M['pmViolet'] = material('pmViolet', '#6e5b8c', 0.85, vary='#5f4e7c', vary_scale=40, bump=0.5, bump_scale=200)
M['pmLime'] = material('pmLime', '#a9c34b', 0.85, vary='#9bb542', vary_scale=40, bump=0.5, bump_scale=200)
M['pmSilver'] = material('pmSilver', '#56806a', 0.85, vary='#4c765f', vary_scale=40, bump=0.5, bump_scale=200)
M['pmDeep'] = material('pmDeep', '#3d6a35', 0.85, vary='#33602d', vary_scale=40, bump=0.5, bump_scale=200)
M['pmGold'] = material('pmGold', '#dcbd47', 0.85, vary='#cfae3b', vary_scale=40, bump=0.5, bump_scale=200)
M['pmLake'] = material('pmLake', '#4f8ea1', 0.1, vary='#5a9aac', vary_scale=4, coat=0.8, bump=0.06, bump_scale=40)
M['pmShore'] = material('pmShore', '#b9ab8a', 0.9, vary='#ab9d7d', vary_scale=30, bump=0.4, bump_scale=200)
M['pmSoil'] = material('pmSoil', '#7a5a40', 0.95, vary='#86654a', vary_scale=12, bump=0.4, bump_scale=120)
M['pmSideSand'] = cavity(banded(material('pmSideSand', '#c79f72', 0.9, vary='#b98f63', vary_scale=8, bump=0.5, bump_scale=70), 'Z', 0.314 / 0.006, strength=0.3), 0.03, 0.5)
M['pmClay'] = banded(material('pmClay', '#a8714d', 0.92, vary='#996545', vary_scale=10, bump=0.4, bump_scale=90), 'Z', 0.314 / 0.005, strength=0.25)

NX = -8.0                                        # the nave's middle
NY0, NY1 = -5.0, 21.0                            # its altar end and its glass front
WAVES = [(-22.0, -13.5, 7.5), (-13.5, -2.5, 10.0), (-2.5, 6.0, 7.5), (6.0, 13.0, 6.5)]   # x0, x1, height
WY0, WY1 = -13.0, -4.5                           # the waves' back (the mural) and front
TOWER = (4.0, 25.0)
LC, LR, WZ = (44.0, -16.0), 26.0, -1.0           # the lake: its middle, radius and level
T = 0.35                                         # the shells' thickness
WAVE_APRON = (-24.0, -15.0, 15.0, -3.0)
FORECOURT = (-20.0, 21.0, 10.0, 31.0)


def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def inside(X, Y, box):
    return box[0] < X < box[2] and box[1] < Y < box[3]


# ------------------------------------------------------------------ the ground: lawns, Burle Marx's beds, the forecourt, the lakeside walk, the lake
def gh(X, Y):
    d = math.hypot(X - LC[0], Y - LC[1])
    rim = smooth(1.34, 1.47, math.hypot(X - PL.ox, Y - PL.oy) * S)   # the lake comes up to the turf's top at the rim: its band the wood's height
    return WZ * (1.0 - smooth(LR - 0.5, LR + 2.5, d)) * (1.0 - rim)


BEDS = [('pmViolet', lambda X, Y: abs(Y - (-20.0 + 2.5 * math.sin(0.22 * X))) < 1.6 and -36.0 < X < 4.0),
        ('pmLime', lambda X, Y: abs(Y - (-24.8 + 2.0 * math.sin(0.25 * X + 1.4))) < 1.3 and -34.0 < X < 2.0),
        ('pmGold', lambda X, Y: abs(Y - (-17.4 + 1.6 * math.sin(0.3 * X + 0.6))) < 0.7 and -30.0 < X < -2.0),
        ('pmSilver', lambda X, Y: abs(X - (-29.0 + 2.0 * math.sin(0.3 * Y))) < 1.5 and -12.0 < Y < 22.0),
        ('pmDeep', lambda X, Y: abs(Y - (35.0 + 1.5 * math.sin(0.3 * X))) < 1.6 and -24.0 < X < 16.0),
        ('pmLime', lambda X, Y: abs(X - (13.0 + 1.6 * math.sin(0.35 * Y))) < 1.2 and 8.0 < Y < 24.0)]
NAMES = ['pmGrass', 'pmPave', 'pmWalk', 'pmLake', 'pmShore', 'pmViolet', 'pmLime', 'pmGold', 'pmSilver', 'pmDeep', 'pmSoil', 'pmSideSand', 'pmClay']


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    d = math.hypot(X - LC[0], Y - LC[1])
    if d < LR + 0.3:
        return NAMES.index('pmLake')
    if d < LR + 2.6:
        return NAMES.index('pmShore')
    if d < LR + 5.4:
        return NAMES.index('pmWalk')
    if inside(X, Y, WAVE_APRON) or abs(X - NX) < 9.5 and -5.0 < Y < 22.5 or inside(X, Y, FORECOURT) or abs(X - 7.0 + 0.25 * (Y - 31.0)) < 1.6 and Y > 28.0:
        return NAMES.index('pmPave')
    for name, test in BEDS:
        if test(X, Y):
            return NAMES.index(name)
    return NAMES.index('pmGrass')


def side(z, x, y):
    """The cut down the base's edge: the ground's cover, its soil, then sands and clays."""
    top = gh(*plan_of(x, y)) * S
    if z > top - 0.008:
        return pick(z, 1.0, x, y)
    if z > top - 0.022:
        return NAMES.index('pmSoil')
    u = z + 0.01 * math.sin(math.atan2(y, x) * 3.0 + 0.8)
    return NAMES.index('pmClay') if math.sin(u * 90.0) + 0.5 * math.sin(u * 215.0 + 1.3) > 0.6 else NAMES.index('pmSideSand')


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M[n] for n in NAMES], pick, rings=320, segs=960, side=side, side_rows=40)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def parabola(w, h, n=28, z0=-0.3):
    """A parabolic arch's curve, w wide at its foot and h high, as (across, z) points from left to right."""
    return [(-w / 2 + w * k / n, z0 + (h - z0) * (1 - (2 * k / n - 1) ** 2)) for k in range(n + 1)]


def shell(role, cx, ya, yb, wa, ha, wb, hb):
    """A parabolic concrete shell from ya (wa wide, ha high) to yb, its section changing evenly."""
    def ring(w, h):
        return parabola(w, h) + list(reversed(parabola(w - 2 * T, h - T)))
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(cx + u, ya, z)) for u, z in ring(wa, ha)], [bm.verts.new(PL.p(cx + u, yb, z)) for u, z in ring(wb, hb)])


def end_wall(role, cx, y, w, h, ny, inset):
    """A wall filling a shell's end, set back `inset` from its edge."""
    K.relief(role, cx, y - ny * inset, 0.0, ny, -0.3, 0.0, parabola(w - 2 * T + 0.1, h - T + 0.05))


# ------------------------------------------------------------------ the church: the nave's vault, its glass front and brise-soleil
shell('shell', NX, NY0, NY1, 11.0, 9.5, 14.0, 13.0)
end_wall('glass', NX, NY1, 14.0, 13.0, 1.0, 0.6)
for k in range(15):
    u = -5.6 + 0.8 * k
    top = 13.0 * (1 - (2 * u / 13.3) ** 2) - 0.4
    if top > 3.6:
        K.box('white', NX + u - 0.07, NY1 - 0.55, NX + u + 0.07, NY1 + 0.1, 3.4, top)
K.box('white', NX - 6.3, NY1 - 0.55, NX + 6.3, NY1 + 0.15, 3.2, 3.6)
K.opening('door', NX, NY1 - 0.35, 0.0, 3.2, 3.0, 0.0, 1.0, 'rect', 0.3)

# the waves: four smaller vaults across the back, the mural filling their ends
for x0, x1, h in WAVES:
    w, cx = x1 - x0, (x0 + x1) / 2
    shell('shell', cx, WY0, WY1, w, h, w, h)
    end_wall('tiles', cx, WY0, w, h, -1.0, 0.25)
    if cx != NX:
        end_wall('white', cx, WY1, w, h, 1.0, 0.25)
K.box('white', WAVES[0][0] - 0.2, WY0 - 0.6, WAVES[-1][1] + 0.2, WY0 - 0.25, -0.3, 0.25)

# the bell tower widening towards its top, its belfry and cross; the sloping canopy to the door
tx, ty = TOWER
bm = K.bm('shell')
add_prism(bm, [bm.verts.new(PL.p(tx + sx * 0.6, ty + sy * 0.9, -0.2)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
          [bm.verts.new(PL.p(tx + sx * 1.8, ty + sy * 0.9, 15.4)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
K.box('white', tx - 1.95, ty - 1.05, tx + 1.95, ty + 1.05, 15.35, 15.7)
for ny in (-1.0, 1.0):
    K.opening('dark', tx, ty + ny * 0.9, 12.6, 2.4, 1.7, 0.0, ny, 'rect', 0.2)
    for k in range(4):
        K.opening('white', tx, ty + ny * 0.9, 12.75 + 0.4 * k, 2.4, 0.08, 0.0, ny, 'rect', 0.26)
K.box('white', tx - 0.12, ty - 0.12, tx + 0.12, ty + 0.12, 15.7, 18.2)
K.box('white', tx - 0.75, ty - 0.12, tx + 0.75, ty + 0.12, 17.2, 17.45)
bm = K.bm('white')
slab = [(NX + 1.0, 22.6), (tx - 0.6, 23.8), (tx - 0.6, 26.4), (NX + 1.0, 25.2)]
add_prism(bm, [bm.verts.new(PL.p(x, y, 3.05 + 0.1 * (x - NX))) for x, y in slab], [bm.verts.new(PL.p(x, y, 3.3 + 0.1 * (x - NX))) for x, y in slab])
for x, y in ((NX + 4.0, 24.2), (NX + 8.0, 24.6)):
    K.box('white', x - 0.1, y - 0.1, x + 0.1, y + 0.1, 0.0, 3.1 + 0.1 * (x - NX))


# ------------------------------------------------------------------ the gardens: palms, shrubs in the beds, the walk's benches; people
PALMS = [(-27.0, 10.0, 12.5), (-29.0, 0.0, 11.5), (-20.0, 26.0, 13.0), (-12.0, 30.0, 12.0), (12.0, 30.0, 12.5), (17.0, 14.0, 12.0),
         (19.0, 2.0, 11.0), (-24.0, 19.0, 11.5)]
for k, (x, y, h) in enumerate(PALMS):
    K.palm(x, y, h, gh(x, y), name=f'palm{k}')
for name, test in BEDS:
    role = 'shrub' if name in ('pmDeep', 'pmSilver') else name
    for k in range(700):
        X, Y = rng.uniform(-38.0, 26.0), rng.uniform(-30.0, 38.0)
        if test(X, Y) and PL.r(X, Y) < PL.reach - 1.5:
            K.blob(role, X, Y, 0.25, rng.uniform(0.45, 0.75), 0.7)
for a in (-0.5, -0.2, 0.1):
    x, y = LC[0] + (LR + 4.0) * math.cos(a + math.pi), LC[1] + (LR + 4.0) * math.sin(a + math.pi)
    K.turned_box('pave', x, y, 2.0, 0.5, 0.4, 0.5, a + math.pi / 2)
spots = [(rng.uniform(-18.0, 8.0), rng.uniform(22.0, 30.0)) for _ in range(6)] + [(rng.uniform(-30.0, 8.0), rng.uniform(-16.0, -14.6)) for _ in range(5)]
spots += [(LC[0] + (LR + 3.4) * math.cos(a), LC[1] + (LR + 3.4) * math.sin(a)) for a in (2.6, 2.85, 3.1, 3.35, 3.6)]
spots += [(-14.0, -22.5), (-4.0, -24.0), (-20.0, -10.0)]
K.people(spots, PL.people_scale(), seed=1943)

K.build({'shell': M['pmShell'], 'tiles': M['pmTiles'], 'white': M['pmWhite'], 'glass': M['pmGlass'], 'dark': M['pmDark'], 'door': M['pmDoor'],
         'palm': M['pmPalm'], 'shrub': M['pmShrub'], 'pmViolet': M['pmViolet'], 'pmLime': M['pmLime'], 'pmGold': M['pmGold'], 'pave': M['pmPave']})
TURN = Matrix.Rotation(math.radians(-15.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('pampulha')
