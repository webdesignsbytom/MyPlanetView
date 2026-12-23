# The Colossi of Memnon in the high-quality look (hq.py, parts.py), laid out in metres. The two great
# seated statues of Amenhotep III on the Theban plain at Luxor, worn by three thousand years of floods
# and sandblast to simple blocky masses: each on its pedestal of sandstone blocks, the king seated on
# his throne block, hands on his knees, his lower legs and feet before the throne, the standing figures
# of his wife and mother beside his legs, the worn nemes headdress; the northern one (on the right) with
# the upper body rebuilt in courses of sandstone blocks in Roman times. A low fence round each; the
# sandy ground round them, the road in front, green fields at the sides; behind, the
# excavation of his mortuary temple: rows of loose blocks, column bases, a fallen colossal fragment and
# a row of dark granite Sekhmet statues; palms and visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P colossi-of-memnon.py -- colossi-of-memnon-1024.png 1024 colossi-of-memnon.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *


def weathered(mat, coats):
    """Weathering over a material's own colour: each coat (noise scale, stretch up the stone, from, to,
    most, colour) mixes its colour in where the noise is high; a stretch over 1 draws streaks down."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    base = n['Principled BSDF'].inputs['Base Color']
    colour = base.links[0].from_socket
    for scale, stretch, lo, hi, most, tint in coats:
        mp = n.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (scale, scale, scale / stretch)
        l.new(coord.outputs['Object'], mp.inputs['Vector'])
        tex = n.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = 1.0
        tex.inputs['Detail'].default_value = 5.0
        l.new(mp.outputs['Vector'], tex.inputs['Vector'])
        span = n.new('ShaderNodeMapRange')
        span.inputs['From Min'].default_value = lo
        span.inputs['From Max'].default_value = hi
        span.inputs['To Max'].default_value = most
        l.new(tex.outputs['Fac'], span.inputs['Value'])
        mix = n.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        l.new(span.outputs['Result'], mix.inputs[0])
        l.new(colour, mix.inputs[6])
        mix.inputs[7].default_value = lin(tint)
        colour = mix.outputs[2]
    l.new(colour, base)
    return mat


def crops(name, green, light, furrow, period):
    """Soft rows of a green crop `period` metres apart, running along x: the rows' furrows show a little
    soil between wavering lines of green, and the rows are bumped."""
    mat = material(name, green, 0.92, vary=light, vary_scale=6)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    bsdf = n['Principled BSDF']
    wave = n.new('ShaderNodeTexWave')
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'Y'
    wave.wave_profile = 'SIN'
    wave.inputs['Scale'].default_value = 0.314 / (period * S)
    wave.inputs['Distortion'].default_value = 1.5
    l.new(coord.outputs['Object'], wave.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Max'].default_value = 0.5
    span.inputs['To Min'].default_value = 0.5
    span.inputs['To Max'].default_value = 0.0
    l.new(wave.outputs['Fac'], span.inputs['Value'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(span.outputs['Result'], mix.inputs[0])
    l.new(bsdf.inputs['Base Color'].links[0].from_socket, mix.inputs[6])
    mix.inputs[7].default_value = lin(furrow)
    l.new(mix.outputs[2], bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.4
    bump.inputs['Distance'].default_value = 0.002
    l.new(wave.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


setup(base=False)
PL = Plan(0.09, origin=(0.0, 0.0))
S = PL.S
QUARTZ_COATS = ((5.0, 1.0, 0.38, 0.7, 0.7, '#b79c76'), (9.0, 7.0, 0.58, 0.72, 0.75, '#7a6347'), (14.0, 1.0, 0.64, 0.76, 0.3, '#c2ab86'))
M['cmQuartz'] = cavity(weathered(material('cmQuartz', '#a68a65', 0.9, vary='#957b5a', vary_scale=7, bump=1.0, bump_scale=35), QUARTZ_COATS), 0.08, 0.45)
for key, base, vary, streak in (('cmRepairA', '#b39874', '#a68b67', 8.0), ('cmRepairB', '#a98e69', '#9c8260', 11.0), ('cmRepairC', '#bba17a', '#ad936d', 6.0)):
    M[key] = cavity(weathered(material(key, base, 0.9, vary=vary, vary_scale=6, bump=1.0, bump_scale=35),
                              ((streak, 6.0, 0.56, 0.74, 0.7, '#7d6649'), (streak * 1.7, 1.0, 0.64, 0.78, 0.3, '#c7b08b'))), 0.07, 0.45)
for key, base, vary in (('cmPedA', '#bfa67e', '#b19873'), ('cmPedB', '#b39a73', '#a68d69'), ('cmPedCore', '#a38b67', '#98805e')):
    M[key] = cavity(weathered(material(key, base, 0.9, vary=vary, vary_scale=7, bump=0.9, bump_scale=40), QUARTZ_COATS[1:]), 0.06, 0.5)
REPAIR = [M['cmRepairA'], M['cmRepairB'], M['cmRepairC']]
M['cmSandstone'] = cavity(material('cmSandstone', '#c4aa80', 0.9, vary='#b39a70', vary_scale=10, bump=0.8, bump_scale=40), 0.05, 0.5)
M['cmGranite'] = cavity(material('cmGranite', '#4c4a47', 0.7, vary='#5c5955', vary_scale=30, bump=0.6, bump_scale=120), 0.05, 0.5)
M['cmGrey'] = cavity(material('cmGrey', '#86837d', 0.8, vary='#76736d', vary_scale=24, bump=0.6, bump_scale=90), 0.05, 0.5)
M['cmField'] = crops('cmField', '#6ea242', '#7bad4c', '#7f744c', 0.9)
M['cmFieldCut'] = material('cmFieldCut', '#6ea242', 0.92, vary='#7bad4c', vary_scale=6)
M['cmSand'] = material('cmSand', '#d8c398', 0.95, vary='#ccb68a', vary_scale=18, bump=0.5, bump_scale=500)
M['cmRoad'] = material('cmRoad', '#5e5b56', 0.85, vary='#67635d', vary_scale=40, bump=0.3, bump_scale=600)
M['cmDig'] = material('cmDig', '#c3a678', 0.95, vary='#b39669', vary_scale=14, bump=0.6, bump_scale=400)
M['cmBund'] = material('cmBund', '#a4865e', 0.95, vary='#97794f', vary_scale=30, bump=0.6, bump_scale=400)
M['cmFence'] = material('cmFence', '#46504a', 0.55, metallic=0.3)
M['cmFrond'] = material('cmFrond', '#4f8a36', 0.85, vary='#5e9a40', vary_scale=20)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


DIG_Y, DIG_X = 6.8, 13.0                            # the excavation behind: its front edge and half its width
SAND_X, ROAD = 12.6, (-13.6, -11.0)                 # the sandy ground round the statues; the road in front


def ground(mx, my):
    """The flat plain, the road a little raised, the excavation sunk behind the statues."""
    g = 0.05 + 0.06 * math.sin(0.3 * mx) * math.sin(0.27 * my + 0.5)
    dig = smooth((DIG_X - abs(mx)) / 1.0) * smooth((my - DIG_Y) / 1.0)
    road = smooth((1.3 - abs(my - (ROAD[0] + ROAD[1]) / 2)) / 0.3)
    return g - 0.7 * dig + 0.12 * road


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if ROAD[0] < my < ROAD[1]:
        return 2
    if nz < 0.8 or (abs(mx) < DIG_X + 0.9 and my > DIG_Y - 0.9):
        return 3
    if abs(mx) < SAND_X or ROAD[1] <= my < ROAD[1] + 1.4:
        return 1
    if abs(mx) < SAND_X + 0.6 or abs(my - DIG_Y + 0.6) < 0.3 or my < ROAD[0]:
        return 4
    return 0


def side(z, x, y):
    """The base's edge: the rounded top in the ground's own paint, the cut below it each ground's own
    colour, the field's a plain green (its crop rows would stripe the cut)."""
    k = pick(z, 1.0, x, y)
    if z > ground(x / S + PL.ox, y / S + PL.oy) * S - 0.0115:
        return k
    return 5 if k == 0 else k


NAMES = ['cmField', 'cmSand', 'cmRoad', 'cmDig', 'cmBund', 'cmFieldCut']
land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M[n] for n in NAMES], pick, rings=300, segs=900, side=side)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
rnd = random.Random(1350)


def worn(mat, cx, cy, z0, z1, w0, d0, w1, d1, bite=0.12, dome=0.25, rows=5):
    """A block worn soft by wind and sand: rounded rings from z0 (w0 wide on x, d0 deep on y) to z1 (w1, d1),
    their edges eaten unevenly by up to `bite` metres, the top rounded `dome` metres higher."""
    ph = rnd.uniform(0.0, 6.0)

    def ring(ex, ey, z, j):
        pts = []
        for i in range(40):
            t = 2 * math.pi * i / 40
            c, s = math.cos(t), math.sin(t)
            lam = min(ex / max(abs(c), 1e-6), ey / max(abs(s), 1e-6))
            ox, oy = (0.78 * lam + 0.22 * ex) * c, (0.78 * lam + 0.22 * ey) * s
            nz = 0.55 * math.sin(1.9 * i + 2.7 * j + ph) + 0.45 * math.sin(5.3 * i - 1.1 * j + 2 * ph)
            f = 1.0 - bite * (0.6 + 0.4 * nz) / max(math.hypot(ox, oy), 0.3)
            pts.append(PL.p(cx + ox * f, cy + oy * f, z))
        return pts
    rings = [ring((w0 + (w1 - w0) * j / rows) / 2, (d0 + (d1 - d0) * j / rows) / 2, z0 + (z1 - z0) * j / rows, j) for j in range(rows + 1)]
    rings += [ring(0.42 * w1, 0.42 * d1, z1 + 0.6 * dome, rows + 1), ring(0.24 * w1, 0.24 * d1, z1 + dome, rows + 2)]
    loft(f'worn{len(bpy.data.objects)}', mat, rings)


def coursed(cx, cy, z0, z1, w0, d0, w1, d1, courses, dome):
    """The Roman rebuild: a mass laid in `courses` uneven courses of huge sandstone blocks, each course
    stepped a little off the one below and split into blocks of different stones, their edges worn round
    so the joints are soft."""
    ts = [0.0] + [(k + rnd.uniform(-0.18, 0.18)) / courses for k in range(1, courses)] + [1.0]
    for k, (ta, tb) in enumerate(zip(ts, ts[1:])):
        wa, wb = w0 + (w1 - w0) * ta, w0 + (w1 - w0) * tb
        da, db = d0 + (d1 - d0) * ta, d0 + (d1 - d0) * tb
        dx, dy = rnd.uniform(-0.06, 0.06), rnd.uniform(-0.05, 0.05)
        cut = [0.0, 1.0] if wa < 2.2 or k == courses - 1 else [0.0, rnd.uniform(0.3, 0.7), 1.0]
        for f0, f1 in zip(cut, cut[1:]):
            worn(rnd.choice(REPAIR), cx + dx + ((f0 + f1) / 2 - 0.5) * (wa + wb) / 2, cy + dy, z0 + (z1 - z0) * ta, z0 + (z1 - z0) * tb - 0.03,
                 (f1 - f0) * wa - 0.04, da, (f1 - f0) * wb - 0.04, db, bite=0.06, dome=dome if k == courses - 1 else 0.05, rows=2)


def face_blocks(ox, oy, ux, uy, nx, ny, length, za, zb, first, shove=-1):
    """A course of big pedestal blocks along a face from (ox, oy) for `length` metres (u along it, n out
    of it): blocks of different lengths and stones, some standing a little proud, some with a corner
    chipped, now and then one missing (the core shows) and the `shove`-th pushed out of line."""
    u, k = 0.0, 0
    while u < length - 0.3:
        size = first if k == 0 else rnd.uniform(1.5, 3.4)
        size = length - u if length - u - size < 1.0 else size
        if 0 < k and u + size < length and rnd.random() < 0.08:
            u, k = u + size + 0.04, k + 1
            continue
        o = 0.3 if k == shove else rnd.uniform(0.0, 0.05)
        pts = [(u, o), (u + size, o), (u + size, -0.35), (u, -0.35)]
        if rnd.random() < 0.45:                         # a chipped corner
            c = rnd.uniform(0.12, 0.3)
            pts = [(u, o), (u + size - c, o), (u + size, o - c), (u + size, -0.35), (u, -0.35)]
        K.solid(rnd.choice(('pedA', 'pedB')), [(ox + ux * a + nx * b, oy + uy * a + ny * b) for a, b in pts], za, zb - rnd.uniform(0.0, 0.07))
        u, k = u + size + 0.04, k + 1


def pedestal(cx, cy, z, z0):
    """The pedestal: a core under two courses of big sandstone blocks, a fallen one on the ground."""
    x0, x1, y0, y1 = cx - 3.6, cx + 3.6, cy - 6.4, cy + 5.6
    K.box('pedCore', x0 + 0.33, y0 + 0.33, x1 - 0.33, y1 - 0.33, z - 0.6, z0)
    for za, zb in ((z - 0.6, z + 0.6), (z + 0.6, z0)):
        lead = rnd.uniform(0.8, 2.0) if za > z else rnd.uniform(2.0, 3.0)
        face_blocks(x0, y0, 1, 0, 0, -1, x1 - x0, za, zb, lead, shove=1 if za > z else -1)
        face_blocks(x1, y1, -1, 0, 0, 1, x1 - x0, za, zb, lead)
        face_blocks(x0, y1 - 0.35, 0, -1, -1, 0, y1 - y0 - 0.7, za, zb, lead + 0.6)
        face_blocks(x1, y0 + 0.35, 0, 1, 1, 0, y1 - y0 - 0.7, za, zb, lead + 0.6, shove=2 if za > z else -1)
    K.turned_box('pedA', cx - 4.15, cy - 5.0, 1.9, 0.9, z - 0.15, z + 0.75, 0.35)


# ------------------------------------------------------------------ the two colossi
def colossus(cx, cy, rebuilt):
    """A seated colossus facing -y: pedestal, throne, feet, legs, lap, body, arms, head and the two
    standing figures by the legs; the `rebuilt` one has its body, arms and head in courses of blocks."""
    z = ground(cx, cy)
    z0 = z + 1.8
    q = M['cmQuartz']
    pedestal(cx, cy, z, z0)
    K.box('quartz', cx - 3.0, cy - 2.6, cx + 3.0, cy + 4.6, z0, z0 + 5.4)
    K.box('quartz', cx - 3.0, cy + 2.2, cx + 3.0, cy + 4.6, z0 + 5.4, z0 + 9.4)
    for s in (-1.0, 1.0):                           # the worn panels on the throne's sides
        for u0, u1, za, zb in ((-3.2, 3.2, 0.6, 0.9), (-3.2, 3.2, 4.7, 5.0), (-3.2, -2.9, 0.9, 4.7), (2.9, 3.2, 0.9, 4.7), (-0.15, 0.15, 0.9, 4.7)):
            K.relief('quartz', cx + s * 3.0, cy + 1.0, s, 0.0, 0.0, 0.08, [(u0, z0 + za), (u1, z0 + za), (u1, z0 + zb), (u0, z0 + zb)])
        worn(q, cx + s * 0.95, cy - 3.5, z0 + 0.7, z0 + 5.2, 1.5, 1.8, 1.4, 1.7, dome=0.1)
        worn(q, cx + s * 2.45, cy - 3.1, z0, z0 + 4.4, 1.0, 1.0, 0.85, 0.85, bite=0.1, dome=0.6)
        worn(q, cx + s * 1.6, cy - 1.8, z0 + 6.5, z0 + 7.3, 1.1, 4.8, 1.0, 4.6, bite=0.1, dome=0.15)
        worn(REPAIR[0] if rebuilt else q, cx + s * 1.55, cy - 0.45, z0 + 9.6, z0 + 11.4, 0.8, 0.5, 0.9, 0.5, bite=0.06, dome=0.1)
        if rebuilt:
            coursed(cx + s * 2.75, cy + 0.8, z0 + 7.4, z0 + 11.0, 0.9, 1.6, 1.1, 1.7, 3, 0.25)
        else:
            worn(q, cx + s * 2.75, cy + 0.8, z0 + 7.4, z0 + 11.0, 0.9, 1.6, 1.1, 1.7, dome=0.3)
    worn(q, cx, cy - 4.6, z0, z0 + 0.8, 4.0, 3.2, 3.8, 3.0, bite=0.1, dome=0.15)
    worn(q, cx, cy - 1.6, z0 + 5.0, z0 + 6.6, 5.7, 5.8, 5.4, 5.6, dome=0.25)
    if rebuilt:
        coursed(cx, cy + 0.9, z0 + 6.2, z0 + 11.4, 4.8, 3.0, 5.6, 2.6, 4, 0.2)
        coursed(cx, cy + 0.8, z0 + 11.2, z0 + 14.6, 4.2, 2.8, 2.9, 2.5, 3, 0.5)
    else:
        worn(q, cx, cy + 0.9, z0 + 6.2, z0 + 11.4, 4.8, 3.0, 5.6, 2.6, dome=0.35)
        worn(q, cx, cy + 0.8, z0 + 11.2, z0 + 14.6, 4.2, 2.8, 2.9, 2.5, bite=0.16, dome=0.6)
    for fx in (cx - 4.8, cx + 4.8):                 # the low fence round the pedestal
        for k in range(7):
            fy = cy - 7.6 + 14.4 * k / 6
            K.box('fence', fx - 0.05, fy - 0.05, fx + 0.05, fy + 0.05, ground(fx, fy) - 0.2, ground(fx, fy) + 1.0)
        K.box('fence', fx - 0.03, cy - 7.6, fx + 0.03, cy + 6.8, z + 0.9, z + 0.97)
    for fy in (cy - 7.6, cy + 6.8):
        for k in range(1, 4):
            fx = cx - 4.8 + 9.6 * k / 4
            K.box('fence', fx - 0.05, fy - 0.05, fx + 0.05, fy + 0.05, ground(fx, fy) - 0.2, ground(fx, fy) + 1.0)
        K.box('fence', cx - 4.8, fy - 0.03, cx + 4.8, fy + 0.03, z + 0.9, z + 0.97)


colossus(-8.0, -1.0, False)
colossus(8.0, -1.0, True)

# ------------------------------------------------------------------ the excavation of the mortuary temple behind
for k in range(5):                                  # column bases in a row along the back
    bx = -7.6 + 3.8 * k
    cylinder(f'base{k}', M['cmSandstone'], 1.0 * S, 0.5 * S, PL.p(bx, 13.4, ground(bx, 13.4) - 0.05).to_tuple(), segs=24)
ROLES = ('sand', 'sand', 'quartz', 'grey')
for row in (8.8, 11.2):                             # loose blocks laid out in rows
    bx = -11.2
    while bx < 11.0:
        w, d, h = rnd.uniform(0.9, 2.4), rnd.uniform(0.7, 1.3), rnd.uniform(0.5, 1.2)
        by = row + rnd.uniform(-0.3, 0.3)
        if not (row < 10 and bx > 2.0):
            K.turned_box(rnd.choice(ROLES), bx + w / 2, by, w, d, ground(bx + w / 2, by) - 0.1, ground(bx + w / 2, by) + h, rnd.uniform(-0.12, 0.12))
        bx += w + rnd.uniform(0.4, 1.0)
for k in range(5):                                  # the seated Sekhmet statues of dark granite
    sx, sy = 3.6 + 1.9 * k, 8.4
    zs = ground(sx, sy)
    K.box('granite', sx - 0.45, sy - 0.75, sx + 0.45, sy + 0.75, zs - 0.1, zs + 0.3)
    worn(M['cmGranite'], sx, sy + 0.15, zs + 0.3, zs + 1.5, 0.7, 0.9, 0.62, 0.7, bite=0.05, dome=0.1)
    worn(M['cmGranite'], sx, sy + 0.05, zs + 1.55, zs + 2.05, 0.55, 0.55, 0.5, 0.5, bite=0.04, dome=0.2)
zf = ground(-5.5, 12.6)
worn(M['cmQuartz'], -5.5, 12.6, zf - 0.2, zf + 1.9, 5.6, 2.6, 5.2, 2.3, bite=0.18, dome=0.4)     # a fallen colossal fragment
worn(M['cmQuartz'], -1.8, 12.4, zf - 0.2, zf + 1.3, 1.9, 1.8, 1.6, 1.5, bite=0.15, dome=0.5)

# ------------------------------------------------------------------ palms
for px, py, ph in ((-11.8, 3.0, 10.0), (12.0, 2.4, 9.0), (4.5, 11.0, 9.0)):
    K.palm(px, py, ph, z=ground(px, py))

SPOTS = []
for x, y in ((-4.0, -9.2), (-2.6, -8.7), (3.0, -9.8), (6.2, -9.0), (-9.4, -9.3), (10.6, -9.6), (0.4, 9.6)):
    SPOTS.append((x, y, ground(x, y)))
K.people(SPOTS, PL.people_scale(1.0), seed=1350)
K.build({'pedA': M['cmPedA'], 'pedB': M['cmPedB'], 'pedCore': M['cmPedCore'], 'quartz': M['cmQuartz'], 'sand': M['cmSandstone'],
         'grey': M['cmGrey'], 'granite': M['cmGranite'], 'fence': M['cmFence'], 'palm': M['cmFrond']})

# turned a little, so the statues look towards the camera
R_TURN = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R_TURN @ ob.matrix_world

render('colossi-of-memnon')
