# Sewell, the copper-mining "city of stairs" high in the Andes of Chile, in the high-quality look (hq.py,
# parts.py), laid out in metres: no streets, only the steep slope cut into terraces, each held by its
# wall of big grey stones with a white railing along its top. On every terrace the long wooden
# buildings painted green, yellow, red, blue, orange, teal and cream, their weatherboards, white corner
# posts and floor bands, rows of white-framed sash windows, doors under little canopies, white galleries
# along an upper floor, low-pitched roofs of corrugated iron, grey or rust-red, with their stove pipes.
# Up the middle the great central staircase, flight after flight between its cheek walls and white
# handrails, narrow stairs in the gaps between the buildings. The church, its weatherboards bright
# blue, its tall round-headed windows, the belfry over its door with louvred openings and a spire and
# cross. On the right the concentrator's long sheds of corrugated iron stepping down the slope, block
# below block, their roofs falling in steps, monitor lights along them, rows of factory windows,
# ventilators. The slope's edge cut by the base in bands of rock; visitors on the stairs.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P sewell.py -- sewell-1024.png 1024 sewell.blend [samples]
import os, sys, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.05)
S = PL.S

CA, SA = math.cos(math.radians(32)), math.sin(math.radians(32))   # the camera's turn: u to the right, w away
CT, ST = math.cos(math.radians(12)), math.sin(math.radians(12))   # the site's own frame, turned from the picture's
Z = (0.3, 4.0, 7.7, 11.4, 15.1)                                     # the terraces' levels, from the front up the slope
WALLS = (-13.0, -3.0, 7.0, 17.0)                                    # where each terrace's retaining wall stands (b)
STOREY = 3.0


# ------------------------------------------------------------------ where things are
def plan(u, w):
    """The plan's (x, y) of a point given across the picture (u) and into it (w)."""
    return CA * u + SA * w, -SA * u + CA * w


def view(x, y):
    return CA * x - SA * y, SA * x + CA * y


def vec(nu, nw):
    return CA * nu + SA * nw, -SA * nu + CA * nw


def site(a, b):
    """The plan's (x, y) of a point in the site's own frame: a across the slope, b up it."""
    return plan(CT * a - ST * b, ST * a + CT * b)


def to_site(u, w):
    return CT * u + ST * w, -ST * u + CT * w


def sdir(na, nb):
    return vec(CT * na - ST * nb, ST * na + CT * nb)


SANG = math.atan2(sdir(1, 0)[1], sdir(1, 0)[0])                     # the site frame's turn in the plan


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def tone(hexs, f):
    """A colour darkened (f below 1) or paled towards white (f above 1)."""
    cs = [int(hexs[k:k + 2], 16) for k in (1, 3, 5)]
    cs = [c * f if f < 1 else c + (255 - c) * (f - 1) for c in cs]
    return '#' + ''.join(f'{int(min(255, max(0, c))):02x}' for c in cs)


# ------------------------------------------------------------------ materials
def weather(mat, pale, tops):
    """Gives a plain material its life, no lines drawn: a broad drift of tone, some stretches darker
    and some paler; the undersides of ledges darker; and with `tops` the worn tops paler."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base = n['Principled BSDF'].inputs['Base Color']
    src = base.links[0].from_socket
    geo = n.new('ShaderNodeNewGeometry')
    nor = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Normal'], nor.inputs['Vector'])

    def mix(kind, fac, a, b):
        m = n.new('ShaderNodeMix')
        m.data_type, m.blend_type = 'RGBA', kind
        if isinstance(fac, float):
            m.inputs['Factor'].default_value = fac
        else:
            l.new(fac, m.inputs['Factor'])
        for idx, v in ((6, a), (7, b)):
            if isinstance(v, tuple):
                m.inputs[idx].default_value = v
            else:
                l.new(v, m.inputs[idx])
        return m.outputs[2]

    def ranged(sock, a, b, lo, hi):
        r = n.new('ShaderNodeMapRange')
        r.clamp = True
        l.new(sock, r.inputs['Value'])
        r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = a, b
        r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = lo, hi
        return r.outputs['Result']

    drift = n.new('ShaderNodeTexNoise')
    l.new(geo.outputs['Position'], drift.inputs['Vector'])
    drift.inputs['Scale'].default_value = 1.0 / (6.0 * S)
    drift.inputs['Detail'].default_value = 2.0
    tone_ = mix('MIX', ranged(drift.outputs['Fac'], 0.36, 0.64, 0.0, 1.0), mix('MULTIPLY', 1.0, src, (0.84, 0.8, 0.76, 1.0)), mix('MIX', 0.22, src, lin(pale)))
    tone_ = mix('MULTIPLY', ranged(nor.outputs['Z'], -0.1, -0.8, 0.0, 1.0), tone_, (0.66, 0.63, 0.6, 1.0))
    if tops:
        tone_ = mix('MIX', ranged(nor.outputs['Z'], 0.6, 0.95, 0.0, 0.28), tone_, lin(pale))
    l.new(tone_, base)


def streaks(mat, dark, amount):
    """Long upright streaks where the rain and the snow-melt have run down a face, darker."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base = n['Principled BSDF'].inputs['Base Color']
    src = base.links[0].from_socket
    geo = n.new('ShaderNodeNewGeometry')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (1.3 * S), 1.0 / (1.3 * S), 1.0 / (9.0 * S))
    l.new(geo.outputs['Position'], mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    nz.inputs['Detail'].default_value = 3.0
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(nz.outputs['Fac'], r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = 0.5, 0.68
    r.inputs['To Max'].default_value = amount
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    l.new(r.outputs['Result'], m.inputs['Factor'])
    l.new(src, m.inputs[6])
    m.inputs[7].default_value = lin(dark)
    l.new(m.outputs[2], base)


def ribbed(mat, period, strength, along_a, profile='SIN'):
    """Ribs pressed into a surface, no lines drawn: weatherboards climbing a wall (along_a False) or
    the corrugations of an iron sheet running across the site's a (along_a True), `period` metres."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    geo = n.new('ShaderNodeNewGeometry')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0.0, 0.0, -SANG)
    l.new(geo.outputs['Position'], mp.inputs['Vector'])
    wave = n.new('ShaderNodeTexWave')
    wave.bands_direction = 'X' if along_a else 'Z'
    wave.wave_profile = profile
    wave.inputs['Scale'].default_value = math.pi / 10.0 / (period * S)
    l.new(mp.outputs['Vector'], wave.inputs['Vector'])
    bn = n.new('ShaderNodeBump')
    bn.inputs['Strength'].default_value = strength
    bn.inputs['Distance'].default_value = 0.002
    l.new(wave.outputs['Fac'], bn.inputs['Height'])
    if bsdf.inputs['Normal'].links:
        l.new(bsdf.inputs['Normal'].links[0].from_socket, bn.inputs['Normal'])
    l.new(bn.outputs['Normal'], bsdf.inputs['Normal'])


def paint(name, col):
    """A painted weatherboard wall."""
    mat = material(name, col, 0.72, vary=tone(col, 0.92), vary_scale=7)
    ribbed(mat, 0.32, 0.3, False, 'SAW')
    weather(mat, tone(col, 1.25), False)
    return cavity(mat, 0.04, 0.55)


def iron(name, col, period=0.35):
    """Corrugated iron sheet, a little rusted in streaks."""
    mat = material(name, col, 0.55, vary=tone(col, 0.9), vary_scale=9, metallic=0.25)
    ribbed(mat, period, 0.4, True)
    weather(mat, tone(col, 1.2), True)
    streaks(mat, tone(col, 0.7), 0.3)
    return mat


WALL_PAINTS = {'green': '#4f9f63', 'yellow': '#e6b437', 'red': '#c24f3c', 'blue': '#3f7cc4', 'orange': '#e07f35', 'teal': '#3a9c95',
               'sky': '#7fb6dc', 'lime': '#93bf52', 'church': '#2b6dcc'}
for role, col in WALL_PAINTS.items():
    M['sw_' + role] = paint('sw_' + role, col)
M['swGrey'] = iron('swGrey', '#80858a')
M['swRust'] = iron('swRust', '#9a4e35')
M['swMoss'] = iron('swMoss', '#4f6d57')
M['swPlant'] = iron('swPlant', '#aeaaa0', 0.3)
M['swPlantRoof'] = iron('swPlantRoof', '#717375')
M['swStone'] = cavity(rubble('swStone', '#a0998d', '#c6c0b5', 10.0, 4.8, S, vary='#8f887c', joint=0.05), 0.04, 0.45)   # stones about 2 x 1 m (the Voronoi's own scale is 5)
weather(M['swStone'], '#bdb6aa', True)
streaks(M['swStone'], '#6f685f', 0.35)
M['swConcrete'] = material('swConcrete', '#b9b4aa', 0.9, vary='#aaa59b', vary_scale=12, bump=0.3, bump_scale=300)
M['swTrim'] = material('swTrim', '#f2efe7', 0.6, vary='#e4e0d6', vary_scale=10)
M['swPlantTrim'] = material('swPlantTrim', '#dcd8cf', 0.6)
M['swShade'] = material('swShade', '#3a3632', 0.9)
M['swMetal'] = material('swMetal', '#55585b', 0.45, metallic=0.5)
M['swWood'] = material('swWood', '#8a6a4a', 0.8, vary='#7a5c3f', vary_scale=40, bump=0.2, bump_scale=200)
M['swEarth'] = material('swEarth', '#8e7c6b', 0.95, vary='#827060', vary_scale=14, bump=0.5, bump_scale=400)
M['swPath'] = material('swPath', '#a8998a', 0.95, vary='#9d8f7f', vary_scale=30, bump=0.3, bump_scale=500)
M['swRock'] = material('swRock', '#776758', 0.95, vary='#6b5c4f', vary_scale=10, bump=0.6, bump_scale=200)
M['swRock2'] = material('swRock2', '#8a7969', 0.95, vary='#7e6d5e', vary_scale=10, bump=0.6, bump_scale=200)


# ------------------------------------------------------------------ the terraced slope
def ground_z(a, b):
    """The slope stepping up in terraces, each step hidden in its wall; near the base's edge, past the
    walls' ends, the steps ease into rough slopes of rock."""
    wide = max(0.0, math.hypot(a, b) - 26.8) * 2.5
    z = Z[0] + 0.1 * math.sin(a * 0.9 + b * 0.4) * math.sin(b * 1.3 - a * 0.3)
    for i, B in enumerate(WALLS):
        z += (Z[i + 1] - Z[i]) * smooth((b - B + 0.2 + wide * 0.5) / (0.6 + wide) + 0.5)
    return z


def height_m(x, y):
    return ground_z(*to_site(*view(x, y)))


def on_path(a, b):
    if abs(a) < 2.4 and b > -26.0:
        return True
    if b < -21.2 and abs(a) < 13.0:
        return True
    return any(B + 0.6 < b < B + 2.5 for B in WALLS)


def pick(z, nz, x, y):
    if nz < 0.6:
        return 2
    return 1 if on_path(*to_site(*view(x / S, y / S))) else 0


def side(z, x, y):
    return 2 if int(z / S / 1.6) % 2 == 0 else 3


land = ground_tile(lambda x, y: height_m(x / S, y / S) * S, [M['swEarth'], M['swPath'], M['swRock'], M['swRock2']], pick,
                   rings=320, segs=960, side=side, side_rows=40)
K = Kit(PL)
FRONT = sdir(0, -1)
LEFT = sdir(-1, 0)
ALONG = sdir(1, 0)


def sbox(role, a0, a1, b0, b1, z0, z1):
    """A box square to the site's frame."""
    K.turned_box(role, *site((a0 + a1) / 2, (b0 + b1) / 2), a1 - a0, b1 - b0, z0, z1, SANG)


def outline(a0, a1, b0, b1):
    return [site(a0, b0), site(a1, b0), site(a1, b1), site(a0, b1)]


# ------------------------------------------------------------------ the retaining walls and their railings
def railing(a0, a1, bf, z):
    """A white railing along a wall's top, its posts every 2 m."""
    n = max(1, round((a1 - a0) / 2.0))
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n
        sbox('trim', a - 0.06, a + 0.06, bf - 0.06, bf + 0.06, z - 0.05, z + 1.05)
    for zr in (z + 0.5, z + 0.95):
        sbox('trim', a0, a1, bf - 0.035, bf + 0.035, zr, zr + 0.07)


def retaining(i, gaps):
    """Terrace i's wall, broken where stairs climb through it: gaps as (a0, a1)."""
    B = WALLS[i]
    b0, b1, top = B - 1.0, B + 0.6, Z[i + 1] + 0.15
    amax = math.sqrt(27.0 ** 2 - max(b0 * b0, b1 * b1))
    edges = [-amax] + [e for g in sorted(gaps) for e in g] + [amax]
    for a0, a1 in zip(edges[::2], edges[1::2]):
        sbox('stone', a0, a1, b0, b1, Z[i] - 0.5, top)
        sbox('concrete', a0 + 0.05, a1 - 0.05, b0 - 0.1, b0 + 0.6, top - 0.05, top + 0.15)
        railing(a0 + 0.3, a1 - 0.3, b0 + 0.2, top + 0.15)


def step_top(i, b):
    """The top of the step at b on the flight climbing terrace i's wall."""
    rise = (Z[i + 1] + 0.02 - Z[i]) / 18
    return Z[i] + (math.floor((b - WALLS[i] - 0.3 + 18 * 0.3) / 0.3) + 1) * rise


def flight(i, a0, a1, cheeks=True):
    """A flight of stairs climbing terrace i's wall, from its foot to the terrace above: steps of
    wood, and on the great stair its cheek walls and white handrails."""
    zl, zh, B = Z[i], Z[i + 1] + 0.02, WALLS[i]
    n = 18
    tread = 0.3
    rise = (zh - zl) / n
    bs = B + 0.3 - n * tread
    for k in range(n):
        sbox('wood', a0, a1, bs + k * tread, bs + (k + 1) * tread, zl - 0.4, zl + (k + 1) * rise)
    if not cheeks:
        return
    for a in (a0, a1):
        K.relief('concrete', *site(a, 0.0), *ALONG, -0.2, 0.2, [(bs - 0.05, zl - 0.4), (B + 0.35, zl - 0.4), (B + 0.35, zh + 0.45), (bs - 0.05, zl + 0.45)])
        for k in range(5):
            t = k / 4
            sbox('trim', a - 0.06, a + 0.06, bs + 0.15 + t * (B - bs), bs + 0.27 + t * (B - bs), zl + 0.3 + t * (zh - zl), zl + 1.45 + t * (zh - zl))
        K.relief('trim', *site(a, 0.0), *ALONG, -0.04, 0.04, [(bs, zl + 1.3), (B + 0.3, zh + 1.3), (B + 0.3, zh + 1.38), (bs, zl + 1.38)])


# ------------------------------------------------------------------ the painted wooden buildings
def gable(wall, roof, a0, a1, b0, b1, zt, rise):
    """A low gable roof of iron, its ridge along a, the gable ends' boarding under it."""
    ac, bc, L, D = (a0 + a1) / 2, (b0 + b1) / 2, a1 - a0, b1 - b0
    k = rise / (D / 2)
    e0 = zt - 0.45 * k
    x, y = site(ac, bc)
    K.relief(roof, x, y, *ALONG, -L / 2 - 0.4, L / 2 + 0.4,
             [(-D / 2 - 0.45, e0), (0.0, zt + rise), (D / 2 + 0.45, e0), (D / 2 + 0.45, e0 + 0.2), (0.0, zt + rise + 0.2), (-D / 2 - 0.45, e0 + 0.2)])
    K.relief(wall, x, y, *ALONG, -L / 2, L / 2, [(-D / 2, zt - 0.05), (-D / 2, zt + 0.03), (0.0, zt + rise + 0.05), (D / 2, zt + 0.03), (D / 2, zt - 0.05)])


def building(wall, roof, a0, a1, b0, b1, z0, floors, gallery, endwin):
    """One of the long wooden buildings: on its concrete footing, weatherboarded and painted, white
    corner posts and floor bands, rows of white sash windows, doors under canopies, perhaps a white
    gallery along the first floor, a low iron roof and its stove pipes."""
    zt = z0 + 0.4 + floors * STOREY
    L, D = a1 - a0, b1 - b0
    sbox(wall, a0, a1, b0, b1, z0 - 0.5, zt)
    K.band('concrete', outline(a0, a1, b0, b1), z0 - 0.5, z0 + 0.4, 0.08)
    for a, b in ((a0, b0), (a1, b0), (a0, b1)):
        sbox('trim', a - 0.15, a + 0.15, b - 0.15, b + 0.15, z0 + 0.4, zt)
    fx, fy = site((a0 + a1) / 2, b0)
    for f in range(1, floors):
        zf = z0 + 0.4 + f * STOREY
        K.relief('trim', fx, fy, *FRONT, -0.05, 0.08, [(-L / 2, zf - 0.1), (L / 2, zf - 0.1), (L / 2, zf + 0.1), (-L / 2, zf + 0.1)])
    K.relief('trim', fx, fy, *FRONT, -0.05, 0.1, [(-L / 2, zt - 0.3), (L / 2, zt - 0.3), (L / 2, zt), (-L / 2, zt)])
    n = max(2, int((L - 1.0) / 1.9))
    doors = (1, n - 2) if n >= 5 else (1,)
    for f in range(floors):
        for k in range(n):
            a = a0 + (k + 0.5) * L / n
            x, y = site(a, b0)
            if f == 0 and k in doors:
                K.opening('trim', x, y, z0 + 0.35, 1.45, 2.45, *FRONT, 'rect', 0.22)
                K.opening('door', x, y, z0 + 0.4, 1.1, 2.25, *FRONT, 'rect', 0.27)
                K.side_prism(roof, x, y, *FRONT, 1.9, [(-0.1, z0 + 2.95), (1.0, z0 + 2.75), (1.0, z0 + 2.85), (-0.1, z0 + 3.12)])
                continue
            K.window(x, y, z0 + 0.4 + f * STOREY + 0.9, 0.95, 1.45, *FRONT, 'rect', frame='trim', glass='glass', depth=0.25)
    for f in range(floors if endwin else 0):
        for t in (0.3, 0.7):
            x, y = site(a0, b0 + t * D)
            K.window(x, y, z0 + 0.4 + f * STOREY + 0.9, 0.95, 1.45, *LEFT, 'rect', frame='trim', glass='glass', depth=0.25)
    if gallery:
        K.balcony(fx, fy, z0 + 0.4 + STOREY, L - 0.6, *FRONT, depth=1.2, slab='trim', rail='trim')
    rise = D * 0.18
    gable(wall, roof, a0, a1, b0, b1, zt, rise)
    for t in (0.25, 0.7):
        sbox('metal', a0 + t * L - 0.14, a0 + t * L + 0.14, b0 + D * 0.62, b0 + D * 0.62 + 0.28, zt, zt + rise + 1.1)


# the rows on each terrace: (paint, roof, a0, a1, floors, gallery, windows in the left end)
ROWS = (
    ((-21.0, -13.9), (('yellow', 'grey', -15.5, -3.2, 2, True, True),)),
    ((-10.4, -3.9), (('green', 'rust', -24.0, -14.0, 3, False, True), ('red', 'grey', -12.8, -3.2, 2, True, False), ('blue', 'grey', 3.2, 11.6, 2, False, True))),
    ((-0.4, 6.1), (('orange', 'grey', -25.5, -13.0, 3, False, True), ('sky', 'rust', 3.2, 11.6, 3, True, True))),
    ((9.6, 16.1), (('teal', 'grey', -21.5, -12.6, 3, False, True), ('lime', 'moss', -11.4, -3.2, 2, True, False), ('red', 'grey', 3.2, 11.6, 2, False, True))),
    ((19.6, 23.8), (('blue', 'rust', -11.5, -3.2, 2, False, True), ('yellow', 'grey', 3.2, 11.5, 2, True, True))),
)
for i, ((b0, b1), rows) in enumerate(ROWS):
    for paint_, roof_, a0, a1, floors, gal, endwin in rows:
        building(paint_, roof_, a0, a1, b0, b1, Z[i], floors, gal, endwin)

# ------------------------------------------------------------------ the church
CA0, CA1, CB0, CB1 = -11.0, -4.6, -1.1, 6.1
CZ = Z[2]
CE = CZ + 0.4 + 6.0                                     # the eaves
cac, cbc, CW = (CA0 + CA1) / 2, (CB0 + CB1) / 2, CA1 - CA0
sbox('church', CA0, CA1, CB0, CB1, CZ - 0.5, CE)
K.band('concrete', outline(CA0, CA1, CB0, CB1), CZ - 0.5, CZ + 0.4, 0.08)
for a, b in ((CA0, CB0), (CA1, CB0), (CA0, CB1)):
    sbox('trim', a - 0.16, a + 0.16, b - 0.16, b + 0.16, CZ + 0.4, CE)
crise = 2.6
ck = crise / (CW / 2)
cx_, cy_ = site(cac, cbc)
K.relief('church', cx_, cy_, *FRONT, -CB1 + cbc, cbc - CB0,
         [(-CW / 2, CE - 0.05), (-CW / 2, CE + 0.03), (0.0, CE + crise + 0.05), (CW / 2, CE + 0.03), (CW / 2, CE - 0.05)])
K.relief('grey', cx_, cy_, *FRONT, -CB1 + cbc - 0.4, cbc - CB0 + 0.4,
         [(-CW / 2 - 0.4, CE - 0.4 * ck), (0.0, CE + crise), (CW / 2 + 0.4, CE - 0.4 * ck), (CW / 2 + 0.4, CE - 0.4 * ck + 0.22),
          (0.0, CE + crise + 0.22), (-CW / 2 - 0.4, CE - 0.4 * ck + 0.22)])
K.relief('trim', cx_, cy_, *FRONT, cbc - CB0 + 0.4, cbc - CB0 + 0.47,
         [(-CW / 2 - 0.4, CE - 0.4 * ck - 0.05), (0.0, CE + crise - 0.05), (CW / 2 + 0.4, CE - 0.4 * ck - 0.05), (CW / 2 + 0.4, CE - 0.4 * ck + 0.25),
          (0.0, CE + crise + 0.25), (-CW / 2 - 0.4, CE - 0.4 * ck + 0.25)])
for s in (-1, 1):
    x, y = site(cac + s * 2.2, CB0)
    K.window(x, y, CZ + 1.6, 0.9, 2.4, *FRONT, 'round', frame='trim', glass='glass', depth=0.25)
for b in (0.9, 2.7, 4.5):
    x, y = site(CA0, b)
    K.window(x, y, CZ + 1.6, 0.9, 2.4, *LEFT, 'round', frame='trim', glass='glass', depth=0.25)
# the belfry over the door
TA0, TA1, TB0, TB1 = cac - 1.25, cac + 1.25, CB0 - 1.1, CB0 + 1.3
TZ = CE + 4.4
sbox('church', TA0, TA1, TB0, TB1, CZ - 0.5, TZ)
K.band('concrete', outline(TA0, TA1, TB0, TB1), CZ - 0.5, CZ + 0.45, 0.1)
for a in (TA0, TA1):
    sbox('trim', a - 0.15, a + 0.15, TB0 - 0.15, TB0 + 0.15, CZ + 0.45, TZ - 0.2)
sbox('trim', TA0 - 0.15, TA0 + 0.15, TB1 - 0.15, TB1 + 0.15, CE + 1.0, TZ - 0.2)
K.band('trim', outline(TA0, TA1, TB0, TB1), CE + 1.3, CE + 1.55, 0.12)
K.cornice('trim', outline(TA0, TA1, TB0, TB1), TZ + 0.3, out=0.35, h=0.5)
tx, ty = site(cac, TB0)
K.opening('trim', tx, ty, CZ + 0.35, 1.9, 3.05, *FRONT, 'round', 0.22)
K.opening('door', tx, ty, CZ + 0.4, 1.5, 2.8, *FRONT, 'round', 0.27)
K.side_prism('grey', tx, ty, *FRONT, 2.4, [(-0.1, CZ + 3.75), (1.1, CZ + 3.5), (1.1, CZ + 3.62), (-0.1, CZ + 3.92)])
K.window(tx, ty, CE - 1.9, 0.75, 1.3, *FRONT, 'round', frame='trim', glass='glass', depth=0.25)
for (px, py), (nx, ny) in ((site(cac, TB0), FRONT), (site(TA0, (TB0 + TB1) / 2), LEFT)):
    K.opening('trim', px, py, CE + 1.85, 1.35, 2.15, nx, ny, 'round', 0.24)
    K.opening('shade', px, py, CE + 1.95, 1.0, 1.9, nx, ny, 'round', 0.3)
    for k in range(1, 5):
        K.opening('trim', px, py, CE + 1.95 + 0.33 * k, 1.0, 0.07, nx, ny, 'rect', 0.36)
sx, sy = site(cac, (TB0 + TB1) / 2)
pyramid('swSpire', M['swGrey'], *PL.xy(sx, sy), PL.p(sx, sy, TZ + 0.25).z, 2.9 * S, 3.6 * S, rot=SANG)
sbox('trim', cac - 0.08, cac + 0.08, (TB0 + TB1) / 2 - 0.08, (TB0 + TB1) / 2 + 0.08, TZ + 3.5, TZ + 5.2)
sbox('trim', cac - 0.42, cac + 0.42, (TB0 + TB1) / 2 - 0.055, (TB0 + TB1) / 2 + 0.055, TZ + 4.5, TZ + 4.64)

# ------------------------------------------------------------------ the concentrator's sheds stepping down the slope
def shed(a0, a1, b0, b1, z0, zf, zb, monitor=True):
    """One block of the concentrator: walls of corrugated iron, its roof falling towards the valley,
    rows of factory windows, a monitor light along its roof, ventilators."""
    ac, bc = (a0 + a1) / 2, (b0 + b1) / 2
    D = b1 - b0
    k = (zb - zf) / D
    cx, cy = site(ac, bc)
    K.relief('plant', cx, cy, *ALONG, a0 - ac, a1 - ac, [(b0 - bc, z0 - 0.5), (b1 - bc, z0 - 0.5), (b1 - bc, zb), (b0 - bc, zf)])
    K.relief('plantRoof', cx, cy, *ALONG, a0 - ac - 0.35, a1 - ac + 0.35,
             [(b0 - bc - 0.5, zf - 0.5 * k - 0.03), (b1 - bc, zb - 0.03), (b1 - bc, zb + 0.22), (b0 - bc - 0.5, zf - 0.5 * k + 0.22)])
    K.band('concrete', outline(a0, a1, b0, b1), z0 - 0.5, z0 + 0.7, 0.1)
    n = max(2, int((a1 - a0) / 2.6))
    fx, fy = site(ac, b0)
    for j in range(n + 1):
        u = a0 - ac + (a1 - a0) * j / n
        K.relief('plantRoof', fx, fy, *FRONT, -0.05, 0.14, [(u - 0.14, z0 + 0.7), (u + 0.14, z0 + 0.7), (u + 0.14, zf - 0.1), (u - 0.14, zf - 0.1)])
    rows = [z0 + 1.5] + ([z0 + 4.2] if zf - z0 > 6.0 else [])
    for zr in rows:
        for j in range(n):
            x, y = site(a0 + (j + 0.5) * (a1 - a0) / n, b0)
            K.window(x, y, zr, 1.5, 1.4, *FRONT, 'rect', frame='plantTrim', glass='glass', sill=False, depth=0.22)
    for j in range(max(1, int(D / 2.8))):
        b = b0 + (j + 0.5) * D / max(1, int(D / 2.8))
        x, y = site(a0, b)
        K.window(x, y, z0 + 1.5, 1.3, 1.4, *LEFT, 'rect', frame='plantTrim', glass='glass', sill=False, depth=0.22)
    if monitor:
        m0, m1 = b0 + D * 0.45, b0 + D * 0.72
        zm0, zm1 = zf + k * (m0 - b0), zf + k * (m1 - b0)
        K.relief('plant', cx, cy, *ALONG, a0 - ac + 1.0, a1 - ac - 1.0, [(m0 - bc, zm0 - 0.1), (m1 - bc, zm1 - 0.1), (m1 - bc, zm1 + 1.4), (m0 - bc, zm1 + 1.4)])
        K.relief('plantRoof', cx, cy, *ALONG, a0 - ac + 0.8, a1 - ac - 0.8,
                 [(m0 - bc - 0.35, zm1 + 1.33), (m1 - bc + 0.35, zm1 + 1.33), (m1 - bc + 0.35, zm1 + 1.5), (m0 - bc - 0.35, zm1 + 1.5)])
        mx, my = site(ac, m0)
        K.relief('glass', mx, my, *FRONT, -0.05, 0.06, [(a0 - ac + 1.4, zm1 + 0.25), (a1 - ac - 1.4, zm1 + 0.25), (a1 - ac - 1.4, zm1 + 1.05), (a0 - ac + 1.4, zm1 + 1.05)])
        for j in range(int((a1 - a0 - 2.8) / 1.2) + 1):
            u = a0 - ac + 1.4 + j * (a1 - a0 - 2.8) / int((a1 - a0 - 2.8) / 1.2)
            K.relief('plantTrim', mx, my, *FRONT, -0.05, 0.1, [(u - 0.06, zm1 + 0.2), (u + 0.06, zm1 + 0.2), (u + 0.06, zm1 + 1.1), (u - 0.06, zm1 + 1.1)])
    for t in (0.2, 0.8):
        a, b = a0 + t * (a1 - a0), b0 + D * 0.25
        zr = zf + k * D * 0.25
        sbox('plant', a - 0.6, a + 0.6, b - 0.6, b + 0.6, zr - 0.3, zr + 1.0)
        sbox('plantRoof', a - 0.8, a + 0.8, b - 0.8, b + 0.8, zr + 0.95, zr + 1.15)


shed(3.2, 14.5, -20.0, -13.9, Z[0], Z[0] + 5.5, Z[0] + 7.0, monitor=False)
shed(12.4, 24.0, -11.2, -3.9, Z[1], Z[1] + 8.0, Z[1] + 9.6)
shed(12.4, 25.0, -1.2, 6.1, Z[2], Z[2] + 8.0, Z[2] + 9.6)
shed(12.4, 20.5, 8.8, 16.1, Z[3], Z[3] + 8.0, Z[3] + 9.8)

# ------------------------------------------------------------------ the walls, the great stair and the narrow ones
SIDE_STAIRS = {1: (-13.95, -12.85), 2: (-12.6, -11.4), 3: (-12.55, -11.45)}
for i in range(4):
    gaps = [(-1.8, 1.8)]
    if i in SIDE_STAIRS:
        s0, s1 = SIDE_STAIRS[i]
        gaps.append((s0 + 0.05, s1 - 0.05))
        flight(i, s0, s1, cheeks=False)
    retaining(i, gaps)
    flight(i, -1.65, 1.65)

# ------------------------------------------------------------------ visitors on the stairs and the terraces' walks
spots = [(0.6, -24.0, Z[0]), (-5.0, -23.0, Z[0]), (7.0, -22.5, Z[0]), (-0.5, -15.5, step_top(0, -15.5)), (0.7, -5.5, step_top(1, -5.5)), (-0.6, 4.6, step_top(2, 4.6)),
         (-8.0, -11.6, Z[1]), (6.5, -1.9, Z[2]), (-18.0, -1.8, Z[2]), (-7.0, 8.0, Z[3]), (7.5, 8.2, Z[3]), (0.4, 18.6, Z[4]), (-9.0, -22.0, Z[0])]
K.people([(*site(a, b), z) for a, b, z in spots], PL.people_scale(), seed=588417)
K.build({'stone': M['swStone'], 'concrete': M['swConcrete'], 'trim': M['swTrim'], 'glass': M['glass'], 'door': M['door'], 'wood': M['swWood'],
         'metal': M['swMetal'], 'shade': M['swShade'], 'plant': M['swPlant'], 'plantRoof': M['swPlantRoof'], 'plantTrim': M['swPlantTrim'],
         'grey': M['swGrey'], 'rust': M['swRust'], 'moss': M['swMoss'], **{role: M['sw_' + role] for role in WALL_PAINTS}})
render('sewell')
