# The Great Smoky Mountains in the high-quality look (hq.py): ridge after ridge of the old, rounded
# mountains, each further one higher and bluer in the haze that gives them their name, all of them
# under the thick broadleaf forest, turning in autumn, red maple and yellow poplar among the green;
# the mist lying in the hollows between the ridges; Clingmans Dome, the highest, with its concrete
# observation tower, its long ramp curling up round the column to the round platform at the top;
# and in the valley at the front, the Little River over its boulders. A stylised landscape, drawn
# from shapes, not elevation data.
# Run: blender -b --factory-startup -P great-smoky-mountains.py -- great-smoky-mountains-1024.png 1024 great-smoky-mountains.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from mathutils.noise import noise

setup(base=False)
rng = random.Random(1934)


def smoothstep(a, b, t):
    t = min(1.0, max(0.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def nz2(x, y, s, z=0.29):
    return noise(Vector((x * s, y * s, z)))


def haze(c, t):
    """A colour faded toward the blue haze by t (0 near, 1 the furthest ridge)."""
    a, b = lin(c), lin('#6f8db3')
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def mat_rgb(name, rgb, rough=0.85, bump=0.35, bump_scale=90, alpha=1.0):
    mat = material(name, '#808080', rough, bump=bump, bump_scale=bump_scale)
    bsdf = mat.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*rgb, 1.0)
    if alpha < 1.0:
        bsdf.inputs['Alpha'].default_value = alpha
    return mat


# the ridges, front to back: their line across the tile (y at x = 0), height, width
RIDGES = [(-0.62, 0.2, 0.24), (-0.12, 0.36, 0.26), (0.38, 0.52, 0.27), (0.86, 0.72, 0.3)]
RIVER_Y = -1.0
DOME = (0.18, 0.86)                      # Clingmans Dome, on the back ridge


def ridge_y(i, x):
    y0 = RIDGES[i][0]
    return y0 + 0.11 * math.sin(2.3 * x + i * 1.7) + 0.05 * math.sin(5.1 * x - i)


def river_y(x):
    return RIVER_Y + 0.08 * math.sin(2.0 * x + 0.4)


def H(x, y):
    h = 0.0
    for i, (y0, top, w) in enumerate(RIDGES):
        d = (y - ridge_y(i, x)) / w
        bump = 1.0 + 0.18 * math.sin(3.7 * x + 2.0 * i) + 0.08 * nz2(x, y, 4, i)
        h = max(h, top * bump * math.exp(-d * d * (1.6 if d < 0 else 1.1)))
    dd = math.hypot(x - DOME[0], y - DOME[1])
    h = max(h, 0.82 * math.exp(-(dd / 0.36) ** 2))       # the dome itself, the highest summit
    h += 0.012 * nz2(x, y, 14)
    rv = abs(y - river_y(x))
    if rv < 0.16:                                       # the valley at the front, the river cut into it
        h = min(h, 0.012 + 0.08 * smoothstep(0.05, 0.16, rv)) if rv > 0.05 else -0.012
    return h                                            # cut straight at the edge: no slope down to the rim


def depth_of(y):
    """How far back a point is, 0 at the front, 1 at the back ridge: the haze's strength."""
    return smoothstep(-1.0, 1.1, y)


NAMES = ['near', 'mid', 'far', 'river', 'bank']
M['near'] = mat_rgb('forestNear', haze('#3e6b32', 0.0))
M['mid'] = mat_rgb('forestMid', haze('#3e6b32', 0.22))
M['far'] = mat_rgb('forestFar', haze('#3e6b32', 0.45))
M['river'] = material('littleRiver', '#5c95a8', 0.05, vary='#6aa5b6', vary_scale=4, bump=0.03, bump_scale=40, coat=0.8)
M['bank'] = material('riverBank', '#9c9584', 0.85, vary='#8a8373', vary_scale=20, bump=0.4, bump_scale=160)


def pick(z, nz, x, y):
    if abs(y - river_y(x)) < 0.05:
        return NAMES.index('river')
    if abs(y - river_y(x)) < 0.075:
        return NAMES.index('bank')
    t = depth_of(y)
    return NAMES.index('near' if t < 0.33 else 'mid' if t < 0.66 else 'far')


land = ground_tile(H, [M[n] for n in NAMES], pick, rings=300, segs=900)

# ------------------------------------------------------------------ the forest: rounded broadleaf crowns over every slope, hazier behind
PALETTE = [('#3e6b32', 32), ('#4f7d38', 28), ('#2f5a2e', 24), ('#6f8c3a', 9), ('#b5672f', 3), ('#9e4a32', 2), ('#bf9a45', 3)]
BANDS = 5
groups = {}
total = sum(w for _, w in PALETTE)
for p in scatter_on(land, 90000, (-1.5, 1.5, -1.5, 1.5), lambda p, m: True, seed=12):
    r = math.hypot(p.x, p.y)
    if r > 1.452 or abs(p.y - river_y(p.x)) < 0.085:     # crowns right to the edge, none over it
        continue
    if math.hypot(p.x - DOME[0], p.y - DOME[1]) < 0.09:            # the tower's clearing on the summit
        continue
    if rng.random() < 0.62:
        continue
    band = min(BANDS - 1, int(depth_of(p.y) * BANDS))
    k = rng.uniform(0, total)
    for c, w in PALETTE:
        k -= w
        if k <= 0:
            break
    if band >= 3 and c in ('#b5672f', '#9e4a32', '#bf9a45'):     # the haze washes autumn out of the far ridges
        c = '#4f7d38'
    rad = rng.uniform(0.03, 0.044)
    if r + rad > 1.488:                                    # never hanging over the cut edge
        rad = 1.488 - r
        if rad < 0.018:
            continue
    groups.setdefault((c, band), []).append(((p.x, p.y, p.z + 0.016), rad, rng.uniform(0.7, 0.85)))
for (c, band), blobs in groups.items():
    mat = mat_rgb(f'crown{c[1:]}{band}', haze(c, band / (BANDS - 1) * 0.48), bump=0.25)
    blob_cloud(f'crowns{c[1:]}{band}', mat, blobs, subdivisions=2)
print('CROWNS', sum(len(b) for b in groups.values()))

# boulders in the river
STONES = []
for k in range(70):
    x = rng.uniform(-1.3, 1.3)
    y = river_y(x) + rng.uniform(-0.05, 0.05)
    if math.hypot(x, y) < 1.4:
        STONES.append(((x, y, G - 0.006), rng.uniform(0.008, 0.018), 0.6))
blob_cloud('riverBoulders', M['rockLight'], STONES, subdivisions=1)

# ------------------------------------------------------------------ mist lying in the hollows between the ridges: one layer of fog, thick at
# the bottom and thinning upward, so the ridges rise out of it; none over the river at the front
FOG_H = 0.4


def fog_mat(name, colour, density):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    n, l = mat.node_tree.nodes, mat.node_tree.links
    for node in list(n):
        if node.bl_idname != 'ShaderNodeOutputMaterial':
            n.remove(node)
    out = [x for x in n if x.bl_idname == 'ShaderNodeOutputMaterial'][0]
    coord = n.new('ShaderNodeTexCoord')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    up = n.new('ShaderNodeMapRange')                    # thinning with height
    up.inputs['From Min'].default_value, up.inputs['From Max'].default_value = G + 0.02, G + FOG_H
    up.inputs['To Min'].default_value, up.inputs['To Max'].default_value = 1.0, 0.0
    l.new(sep.outputs['Z'], up.inputs['Value'])
    back = n.new('ShaderNodeMapRange')                  # clear over the front valley
    back.inputs['From Min'].default_value, back.inputs['From Max'].default_value = -0.5, -0.2
    l.new(sep.outputs['Y'], back.inputs['Value'])
    wisp = n.new('ShaderNodeTexNoise')
    wisp.inputs['Scale'].default_value = 5.0
    wisp.inputs['Detail'].default_value = 3.0
    l.new(coord.outputs['Object'], wisp.inputs['Vector'])
    wr = n.new('ShaderNodeMapRange')
    wr.inputs['From Min'].default_value, wr.inputs['From Max'].default_value = 0.35, 0.65
    wr.inputs['To Min'].default_value, wr.inputs['To Max'].default_value = 0.35, 1.0
    l.new(wisp.outputs['Fac'], wr.inputs['Value'])
    m1 = n.new('ShaderNodeMath')
    m1.operation = 'MULTIPLY'
    l.new(up.outputs['Result'], m1.inputs[0])
    l.new(back.outputs['Result'], m1.inputs[1])
    m2 = n.new('ShaderNodeMath')
    m2.operation = 'MULTIPLY'
    l.new(m1.outputs['Value'], m2.inputs[0])
    l.new(wr.outputs['Result'], m2.inputs[1])
    flat = n.new('ShaderNodeVectorMath')                # fading out toward the rim, so no edge of the layer shows
    flat.operation = 'MULTIPLY'
    flat.inputs[1].default_value = (1.0, 1.0, 0.0)
    l.new(coord.outputs['Object'], flat.inputs[0])
    rad = n.new('ShaderNodeVectorMath')
    rad.operation = 'LENGTH'
    l.new(flat.outputs['Vector'], rad.inputs[0])
    rim = n.new('ShaderNodeMapRange')
    rim.inputs['From Min'].default_value, rim.inputs['From Max'].default_value = 0.95, 1.3
    rim.inputs['To Min'].default_value, rim.inputs['To Max'].default_value = 1.0, 0.0
    l.new(rad.outputs['Value'], rim.inputs['Value'])
    m4 = n.new('ShaderNodeMath')
    m4.operation = 'MULTIPLY'
    l.new(m2.outputs['Value'], m4.inputs[0])
    l.new(rim.outputs['Result'], m4.inputs[1])
    m3 = n.new('ShaderNodeMath')
    m3.operation = 'MULTIPLY'
    m3.inputs[1].default_value = density
    l.new(m4.outputs['Value'], m3.inputs[0])
    vol = n.new('ShaderNodeVolumePrincipled')
    vol.inputs['Color'].default_value = lin(colour)
    l.new(m3.outputs['Value'], vol.inputs['Density'])
    l.new(vol.outputs['Volume'], out.inputs['Volume'])
    return mat


cylinder('valleyFog', fog_mat('valleyFog', '#f6f8fb', 42.0), 1.36, FOG_H, (0.0, 0.0, G - 0.02), segs=96)


# ------------------------------------------------------------------ Clingmans Dome tower: a column, a ramp curling up round it, the round platform
M['concrete'] = material('towerConcrete', '#d9d6ce', 0.6, vary='#cbc7bd', vary_scale=20, bump=0.08, bump_scale=200)
tx, ty = DOME
tz = G + H(tx, ty)
TOP = 0.13
cylinder('towerColumn', M['concrete'], 0.011, TOP, (tx, ty, tz - 0.01), segs=24)
lathe('towerPlatform', M['concrete'], [(0.0, 0.0), (0.03, 0.0), (0.036, 0.008), (0.036, 0.016), (0.033, 0.016), (0.033, 0.009), (0.0, 0.009)],
      (tx, ty, tz + TOP - 0.004), segs=48)
bm = bmesh.new()
STEPS, TURNS, RR, W = 120, 1.15, 0.052, 0.012
prev = None
for k in range(STEPS + 1):
    t = k / STEPS
    a = math.radians(200) + t * TURNS * 2 * math.pi
    z = tz + 0.004 + t * (TOP - 0.006)
    inner = (tx + (RR - W / 2) * math.cos(a), ty + (RR - W / 2) * math.sin(a))
    outer = (tx + (RR + W / 2) * math.cos(a), ty + (RR + W / 2) * math.sin(a))
    ring = [bm.verts.new((inner[0], inner[1], z - 0.004)), bm.verts.new((outer[0], outer[1], z - 0.004)),
            bm.verts.new((outer[0], outer[1], z + 0.006)), bm.verts.new((outer[0] - 0.0016 * math.cos(a), outer[1] - 0.0016 * math.sin(a), z + 0.006)),
            bm.verts.new((outer[0] - 0.0016 * math.cos(a), outer[1] - 0.0016 * math.sin(a), z)), bm.verts.new((inner[0], inner[1], z))]
    if prev:
        for i in range(6):
            j = (i + 1) % 6
            bm.faces.new((prev[i], prev[j], ring[j], ring[i]))
    else:
        bm.faces.new(list(reversed(ring)))
    prev = ring
bm.faces.new(prev)
finish('towerRamp', bm, M['concrete'], smooth_sides=False)
for k in range(8):                                    # the ramp's piers
    t = (k + 0.5) / 8
    a = math.radians(200) + t * TURNS * 2 * math.pi
    z = tz + 0.004 + t * (TOP - 0.006)
    cylinder(f'rampPier{k}', M['concrete'], 0.0035, z - tz + 0.006, (tx + RR * math.cos(a), ty + RR * math.sin(a), tz - 0.006), segs=10)
for k in range(5):
    person(f'visitor{k}', tx + 0.024 * math.cos(k * 1.3), ty + 0.024 * math.sin(k * 1.3), k * 1.3, ['red', 'blue', 'yellow', 'white', 'green'][k], scale=0.42, z=tz + TOP + 0.005)
render('great-smoky-mountains')
