# Strasbourg Cathedral in the high-quality look (hq.py, parts.py), laid out in metres, its old town drawn
# round it closer than it stands. The west front of pink Vosges sandstone, weathered in broad patches and
# rain streaks: its four buttresses climbing in steps to their pinnacles; the three portals in their
# orders of pointed arches, the central one under a tall openwork gable, the statues on either side drawn
# as rows of niches; the great rose window in its tracery within its square of pierced spandrels; the
# harp strings, slender shafts standing free a metre proud of the wall over the whole upper front, tied
# at their heads and feet; the gallery of the apostles, the tall lancets of the towers and the belfry
# between them; the platform with its balustrade and the keepers' lodge. On the north tower the tall
# octagon of lancets, the four openwork stair turrets at its corners with their spiral stairs showing
# through, and Hültz's openwork spire: eight ribs climbing in tiers of little open stair turrets to the
# lantern, its crown and the cross. The nave with its clerestory, the aisles under their lean-to roofs,
# buttress piers with pinnacles and flying buttresses; the transept, the crossing tower, the choir and
# its apse, all under dark copper-grey roofs. Round it the old town: the Place de la Cathédrale and Rue
# Mercière with people; the Maison Kammerzell with its stone arcade, three jettied storeys of carved
# timber and windows, and its great roof of dormers; tall gabled houses, plastered in faded colours or
# half-timbered, under tile and slate roofs with dormers and chimneys.
# Run: blender -b --factory-startup -P strasbourg.py -- strasbourg-1024.png 1024 strasbourg.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.017, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(1439)


def patches(mat, base, spots):
    """Mix broad soft patches of other colours into a material: (how wide in metres, seed, where the
    patch starts and is full, its colour) each; returns the colour, for more to go on it."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = n.new('ShaderNodeTexCoord').outputs['Object']
    out = n.new('ShaderNodeRGB')
    out.outputs[0].default_value = lin(base)
    col = out.outputs[0]
    for f, seed, a, b, hexcol in spots:
        tex = n.new('ShaderNodeTexNoise')
        tex.noise_dimensions = '4D'
        tex.inputs['Scale'].default_value = 1.0 / (f * S)
        tex.inputs['Detail'].default_value = 2.0
        tex.inputs['W'].default_value = seed
        l.new(coord, tex.inputs['Vector'])
        span = n.new('ShaderNodeMapRange')
        span.inputs['From Min'].default_value, span.inputs['From Max'].default_value = a, b
        span.inputs['To Max'].default_value = 0.85
        l.new(tex.outputs['Fac'], span.inputs['Value'])
        mix = n.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        l.new(span.outputs['Result'], mix.inputs[0])
        l.new(col, mix.inputs[6])
        mix.inputs[7].default_value = lin(hexcol)
        col = mix.outputs[2]
    return col


def weathered(name, base, spots, streak, rough):
    """Stone weathered in broad patches of other colours, rain streaks of `streak` running down its walls
    (not on its ledges' tops)."""
    mat = material(name, base, rough, bump=0.1, bump_scale=1.0 / (0.8 * S))
    n, l = mat.node_tree.nodes, mat.node_tree.links
    col = patches(mat, base, spots)
    stretch = n.new('ShaderNodeMapping')
    stretch.inputs['Scale'].default_value = (1.0 / (0.6 * S), 1.0 / (0.6 * S), 1.0 / (9.0 * S))
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], stretch.inputs['Vector'])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0
    tex.inputs['Detail'].default_value = 1.0
    l.new(stretch.outputs['Vector'], tex.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value, span.inputs['From Max'].default_value = 0.52, 0.68
    span.inputs['To Max'].default_value = 0.6
    l.new(tex.outputs['Fac'], span.inputs['Value'])
    up = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Normal'], up.inputs['Vector'])
    level = n.new('ShaderNodeMath')
    level.operation = 'ABSOLUTE'
    l.new(up.outputs['Z'], level.inputs[0])
    wall = n.new('ShaderNodeMapRange')
    wall.inputs['From Min'].default_value, wall.inputs['From Max'].default_value = 0.5, 0.85
    wall.inputs['To Min'].default_value, wall.inputs['To Max'].default_value = 1.0, 0.0
    l.new(level.outputs[0], wall.inputs['Value'])
    both = n.new('ShaderNodeMath')
    both.operation = 'MULTIPLY'
    l.new(span.outputs['Result'], both.inputs[0])
    l.new(wall.outputs['Result'], both.inputs[1])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(both.outputs[0], mix.inputs[0])
    l.new(col, mix.inputs[6])
    mix.inputs[7].default_value = lin(streak)
    l.new(mix.outputs[2], n['Principled BSDF'].inputs['Base Color'])
    return mat


def paved(name, base, spots):
    mat = material(name, base, 0.85)
    col = patches(mat, base, spots)
    mat.node_tree.links.new(col, mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    return mat


M['csStone'] = cavity(weathered('csStone', '#b67868', ((6.0, 1.0, 0.45, 0.6, '#a56a5c'), (4.0, 2.0, 0.5, 0.64, '#c48a79'), (9.0, 3.0, 0.52, 0.66, '#977370')),
                                '#875a50', 0.85), 1.0 * S, 0.5)
M['csTrim'] = weathered('csTrim', '#c99484', ((5.0, 4.0, 0.46, 0.62, '#bb8676'), (7.0, 5.0, 0.52, 0.66, '#a98580')), '#9c6a5c', 0.8)
M['csShade'] = material('csShade', '#3a2a27', 0.9)
M['csGlass'] = material('csGlass', '#3b4a5c', 0.25, vary='#46506a', vary_scale=1.0 / (3.0 * S))
M['csRose'] = material('csRose', '#3e5784', 0.25, vary='#4f4a7c', vary_scale=1.0 / (2.0 * S))
M['csDoor'] = material('csDoor', '#5a3d2c', 0.7)
M['csRoof'] = material('csRoof', '#57635e', 0.55, vary='#4d5853', vary_scale=1.0 / (4.0 * S), metallic=0.2)
for key, base, vary in (('wCream', '#ecdfc2', '#e2d4b5'), ('wOchre', '#dcbf87', '#d1b37b'), ('wYellow', '#ecd99c', '#e0cc8e'),
                        ('wGreen', '#c9d1ad', '#bdc5a1'), ('wBlue', '#c2ccd0', '#b5bfc3'), ('wWhite', '#f1ece2', '#e6e0d4')):
    M['cs' + key] = cavity(material('cs' + key, base, 0.85, vary=vary, vary_scale=1.0 / (3.0 * S)), 0.5 * S, 0.6)
M['csTimber'] = material('csTimber', '#553a29', 0.75)
M['csHTrim'] = material('csHTrim', '#f2ede2', 0.6)
M['csGrey'] = material('csGrey', '#b5aa9c', 0.85, vary='#a99e90', vary_scale=1.0 / (2.0 * S))
M['csTileA'] = material('csTileA', '#91563e', 0.8, vary='#84503a', vary_scale=1.0 / (2.5 * S))
M['csTileB'] = material('csTileB', '#a3704f', 0.8, vary='#956548', vary_scale=1.0 / (2.5 * S))
M['csSlate'] = material('csSlate', '#69686b', 0.7, vary='#5f5e61', vary_scale=1.0 / (2.5 * S))
M['csSquare'] = paved('csSquare', '#a48f80', ((6.0, 11.0, 0.46, 0.62, '#98826f'), (4.0, 12.0, 0.52, 0.66, '#ae9a8a')))
M['csStreet'] = paved('csStreet', '#8a8078', ((5.0, 13.0, 0.46, 0.62, '#7f756d'),))

# ------------------------------------------------------------------ the plan
WF, WB, WX = -30.0, -14.0, 23.0                                   # the west block: its front, its back, half its width
XN, XS = -15.5, 15.5                                              # the towers' middles
BUTT = (-23.0, -8.0, 8.0, 23.0)
H1 = 66.0                                                         # the platform
SQUARE = (-36.0, -62.0, 36.0, -33.0)
MERCIERE = (-40.0, -88.0, 14.0, -62.0)                            # the square's foot, where Rue Mercière comes in, kept open


def inside(rc, X, Y):
    x0, y0, x1, y1 = rc
    return x0 <= X <= x1 and y0 <= Y <= y1


def pick(z, nz, x, y):
    X, Y = x / S, y / S
    if inside(SQUARE, X, Y) or inside(MERCIERE, X, Y):
        return 0
    return 1


ground = ground_tile(lambda x, y: 0.0, [M['csSquare'], M['csStreet']], pick, rings=200, segs=640)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
ROUND = {}


def pipe(key, a, b, r0, r1, segs, phase):
    """A closed tube from metre point a to b, its radius r0 at a and r1 at b, with `segs` sides turned by
    `phase` radians (a pyramid when r1 is small)."""
    bm = ROUND.setdefault(key, bmesh.new())
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)
    lo = [bm.verts.new(PL.p(*(a + (u * math.cos(phase + 2 * math.pi * k / segs) + v * math.sin(phase + 2 * math.pi * k / segs)) * r0))) for k in range(segs)]
    hi = [bm.verts.new(PL.p(*(b + (u * math.cos(phase + 2 * math.pi * k / segs) + v * math.sin(phase + 2 * math.pi * k / segs)) * r1))) for k in range(segs)]
    for k in range(segs):
        j = (k + 1) % segs
        bm.faces.new((lo[k], lo[j], hi[j], hi[k]))
    bm.faces.new(list(reversed(lo)))
    bm.faces.new(hi)


def strut(role, a, b, t):
    """A square bar t metres thick from metre point a to b."""
    bm = K.bm(role)
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = d.orthogonal().normalized() * (t / 2)
    v = d.cross(u)
    corners = (u + v, u - v, -u - v, -u + v)
    add_prism(bm, [bm.verts.new(PL.p(*(a + c))) for c in corners], [bm.verts.new(PL.p(*(b + c))) for c in corners])


def cage(x, y, z0, z1, r, sides, rings, post, phase):
    """An open cage of `sides` posts round (x, y) from z0 to z1, ringed `rings` times (an openwork turret)."""
    pts = [(x + r * math.cos(phase + 2 * math.pi * k / sides), y + r * math.sin(phase + 2 * math.pi * k / sides)) for k in range(sides)]
    for px, py in pts:
        strut('trim', (px, py, z0), (px, py, z1), post)
    for j in range(rings + 1):
        z = z0 + (z1 - z0) * j / rings
        for k in range(sides):
            (ax, ay), (bx, by) = pts[k], pts[(k + 1) % sides]
            strut('trim', (ax, ay, z), (bx, by, z), post * 0.9)


# ------------------------------------------------------------------ the west front: its block, buttresses, portals, rose, windows
wout = [(-WX, WF), (WX, WF), (WX, WB), (-WX, WB)]
K.box('stone', -WX, WF, WX, WB, -0.2, H1)
K.band('stone', wout, -0.2, 1.4, 0.35)
for z in (19.2, 40.2, 43.2, 64.6):
    K.band('stone', wout, z, z + 0.6, 0.45)
for bx in BUTT:
    K.buttress(bx, WF, 0.0, -1.0, 3.2, 3.6, 61.0, steps=3, role='stone')
    K.pinnacle(bx, WF - 0.5, 61.0, 9.0, 1.7, 'stone', 'trim')
for sx in (-1.0, 1.0):
    K.buttress(sx * WX, -22.0, sx, 0.0, 3.0, 2.6, 61.0, steps=3, role='stone')
    K.pinnacle(sx * (WX + 0.4), -22.0, 61.0, 8.0, 1.5, 'stone', 'trim')

# the portals, their gables, the statues beside them in rows of niches
K.portal(0.0, WF, 0.0, 6.0, 10.5, 0.0, -1.0, orders=4, shape='pointed', frame='trim', inner='stone', door='door', gable=10.5, step=0.6)
base = 10.5 + 0.66 * 4 - 0.3
K.relief('shade', 0.0, WF, 0.0, -1.0, 1.0, 1.3, [(-4.2, base + 0.9), (4.2, base + 0.9), (0.0, base + 7.8)])
for u in (-2.4, -0.8, 0.8, 2.4):
    top = base + 0.9 + 6.9 * (1.0 - abs(u) / 4.2)
    K.relief('trim', u, WF, 0.0, -1.0, 1.3, 1.45, [(-0.12, base + 0.9), (0.12, base + 0.9), (0.12, top), (-0.12, top)])
for x in (XN, XS):
    K.portal(x, WF, 0.0, 4.2, 8.0, 0.0, -1.0, orders=3, shape='pointed', frame='trim', inner='stone', door='door', gable=7.0, step=0.5)
    base = 8.0 + 0.55 * 3 - 0.3
    K.relief('shade', x, WF, 0.0, -1.0, 0.8, 1.0, [(-2.7, base + 0.7), (2.7, base + 0.7), (0.0, base + 5.0)])
    for u in (-1.0, 1.0):
        top = base + 0.7 + 4.3 * (1.0 - abs(u) / 2.7)
        K.relief('trim', x + u, WF, 0.0, -1.0, 1.0, 1.12, [(-0.1, base + 0.7), (0.1, base + 0.7), (0.1, top), (-0.1, top)])
for x in (-5.95, 5.95, XN - 4.15, XN - 4.95, XN + 4.15, XN + 4.95, XS - 4.15, XS - 4.95, XS + 4.15, XS + 4.95):
    K.opening('trim', x, WF, 1.8, 0.8, 2.5, 0.0, -1.0, 'pointed', 0.18)
    K.opening('shade', x, WF, 2.0, 0.56, 2.1, 0.0, -1.0, 'pointed', 0.26)
    K.relief('trim', x, WF, 0.0, -1.0, -0.05, 0.3, [(-0.42, 1.5), (0.42, 1.5), (0.42, 1.8), (-0.42, 1.8)])
K.row('shade', -WX + 1.5, WF, WX - 1.5, WF, 36, 19.9, 0.55, 1.0, 'pointed', 0.3)

# the rose in its square of pierced spandrels, the towers' lancets, the apostles' gallery, the belfry
K.rose(0.0, WF, 31.0, 6.6, 0.0, -1.0, M['csTrim'], M['csRose'], spokes=16, name='rose')
for sx in (-1.0, 1.0):
    for sz in (-1.0, 1.0):
        arc = [(sx * 7.5 * math.cos(math.pi / 16 * k), 31.0 + sz * 7.5 * math.sin(math.pi / 16 * k)) for k in range(9)]
        K.relief('stone', 0.0, WF, 0.0, -1.0, -0.1, 0.35, [(sx * 8.1, 31.0), (sx * 8.1, 31.0 + sz * 8.1), (0.0, 31.0 + sz * 8.1)] + list(reversed(arc)))
        K.opening('shade', sx * 6.6, WF - 0.35, 31.0 + sz * 6.6 - 0.6, 1.0, 1.2, 0.0, -1.0, 'round', 0.1)
for x in (XN, XS):
    K.gothic_window(x, WF, 22.0, 4.2, 15.5, 0.0, -1.0, lights=3, frame='trim', glass='glass')
K.row('shade', -WX + 1.2, WF, WX - 1.2, WF, 40, 40.9, 0.55, 1.9, 'pointed', 0.3)
for x in (XN - 3.1, XN + 3.1, XS - 3.1, XS + 3.1):
    K.gothic_window(x, WF, 45.0, 2.5, 16.5, 0.0, -1.0, lights=2, frame='trim', glass='glass')
K.gothic_window(0.0, WF, 45.5, 5.0, 15.5, 0.0, -1.0, lights=3, frame='trim', glass='glass')

# the harp strings: shafts standing free a metre proud of the wall, tied at their heads and feet
for z0, z1, spans in ((21.2, 39.8, ((-21.1, -9.9), (9.9, 21.1))), (44.0, 64.2, ((-21.1, -9.9), (-6.1, 6.1), (9.9, 21.1)))):
    for x0, x1 in spans:
        n = round((x1 - x0) / 0.8)
        for k in range(n + 1):
            x = x0 + (x1 - x0) * k / n
            K.box('trim', x - 0.09, WF - 0.96, x + 0.09, WF - 0.78, z0, z1)
        K.box('trim', x0 - 0.12, WF - 1.02, x1 + 0.12, WF - 0.72, z1, z1 + 0.28)
        K.box('trim', x0 - 0.12, WF - 1.02, x1 + 0.12, WF - 0.72, z0 - 0.28, z0)
        for k in range(n):
            x = x0 + (x1 - x0) * (k + 0.5) / n
            K.relief('trim', x, WF - 0.87, 0.0, -1.0, -0.09, 0.09, [(-0.4, z1 - 0.9), (-0.3, z1 - 0.9), (0.0, z1 - 0.35), (0.3, z1 - 0.9), (0.4, z1 - 0.9), (0.0, z1 - 0.2)])

# the platform, its balustrade, the keepers' lodge on the south side
K.parapet(wout, H1, closed=True, h=1.3, spacing=1.0, role='trim')
K.box('stone', 11.0, -26.0, 17.0, -19.0, H1, H1 + 3.6)
K.hip('roof', 11.0, -26.0, 17.0, -19.0, H1 + 3.6, 2.2, over=0.3)
K.opening('shade', 14.0, -26.0, H1 + 0.6, 1.0, 1.8, 0.0, -1.0, 'round', 0.26)

# ------------------------------------------------------------------ the north tower: the octagon, its stair turrets, the spire
OX, OY = XN, -22.0
pipe('stone', (OX, OY, H1), (OX, OY, 99.0), 6.2, 6.0, 8, math.pi / 8)
for i in range(8):
    a = math.pi / 4 * i
    c, s_ = math.cos(a), math.sin(a)
    K.opening('trim', OX + 5.65 * c, OY + 5.65 * s_, 69.0, 3.2, 26.5, c, s_, 'pointed', 0.35)
    K.opening('shade', OX + 5.65 * c, OY + 5.65 * s_, 69.6, 2.4, 25.4, c, s_, 'pointed', 0.45)
    K.opening('trim', OX + 5.65 * c, OY + 5.65 * s_, 69.6, 0.25, 21.0, c, s_, 'rect', 0.55)
pipe('trim', (OX, OY, 98.6), (OX, OY, 99.4), 6.6, 6.6, 8, math.pi / 8)
K.parapet([(OX + 6.4 * math.cos(math.pi / 8 + math.pi / 4 * i), OY + 6.4 * math.sin(math.pi / 8 + math.pi / 4 * i)) for i in range(8)], 99.4, closed=True, h=1.1,
          spacing=1.1, role='trim')
for i in range(4):
    a = math.pi / 4 + math.pi / 2 * i
    tx, ty = OX + 7.6 * math.cos(a), OY + 7.6 * math.sin(a)
    cage(tx, ty, H1 + 0.2, 97.5, 1.35, 6, 10, 0.24, 0.0)
    strut('trim', (tx, ty, H1 + 0.2), (tx, ty, 97.5), 0.3)
    for k in range(52):
        b = 0.52 * k + a
        z = H1 + 0.6 + 0.6 * k
        strut('trim', (tx, ty, z), (tx + 1.2 * math.cos(b), ty + 1.2 * math.sin(b), z), 0.2)
    pipe('trim', (tx, ty, 97.5), (tx, ty, 98.1), 1.6, 1.6, 6, 0.0)
    pipe('stone', (tx, ty, 98.1), (tx, ty, 103.5), 1.4, 0.06, 6, 0.0)

SZ0, SZ1 = 100.0, 131.0


def spire_r(z):
    return 5.6 + (0.9 - 5.6) * (z - SZ0) / (SZ1 - SZ0)


CORNERS = [math.pi / 8 + math.pi / 4 * i for i in range(8)]
for a in CORNERS:
    strut('trim', (OX + 5.6 * math.cos(a), OY + 5.6 * math.sin(a), SZ0), (OX + 0.9 * math.cos(a), OY + 0.9 * math.sin(a), SZ1), 0.5)
for k in range(7):
    z = SZ0 + 5.0 * k
    r = spire_r(z)
    for i in range(8):
        a, b = CORNERS[i], CORNERS[(i + 1) % 8]
        strut('trim', (OX + r * math.cos(a), OY + r * math.sin(a), z), (OX + r * math.cos(b), OY + r * math.sin(b), z), 0.3)
for k in range(6):
    z = SZ0 + 0.3 + 5.0 * k
    r = spire_r(z) + 0.2
    tr, th = 0.78 - 0.07 * k, 4.0 - 0.25 * k
    for a in CORNERS:
        cx, cy = OX + r * math.cos(a), OY + r * math.sin(a)
        cage(cx, cy, z, z + th, tr, 6, 1, 0.13, 0.0)
        pipe('trim', (cx, cy, z + th), (cx, cy, z + th + 1.1), tr + 0.1, 0.04, 6, 0.0)
cage(OX, OY, SZ1, 136.0, 1.1, 8, 2, 0.2, math.pi / 8)
pipe('trim', (OX, OY, 136.0), (OX, OY, 136.6), 1.4, 1.4, 8, math.pi / 8)
for a in CORNERS:
    pipe('trim', (OX + 1.1 * math.cos(a), OY + 1.1 * math.sin(a), 136.6), (OX + 1.1 * math.cos(a), OY + 1.1 * math.sin(a), 138.0), 0.22, 0.03, 4, math.pi / 4)
pipe('trim', (OX, OY, 136.6), (OX, OY, 139.5), 0.45, 0.25, 8, 0.0)
K.box('trim', OX - 0.1, OY - 0.1, OX + 0.1, OY + 0.1, 139.5, 143.0)
K.box('trim', OX - 0.8, OY - 0.1, OX + 0.8, OY + 0.1, 141.4, 141.65)

# ------------------------------------------------------------------ the nave, aisles, buttresses and flying buttresses
NY0, NY1 = WB, 44.0
K.box('stone', -8.0, NY0, 8.0, NY1, -0.2, 32.0)
K.prism_y('roof', NY0 - 0.2, NY1 + 0.2, [(-8.6, 31.9), (8.6, 31.9), (0.0, 44.0)])
BAYS = [-10.6 + 7.2 * k for k in range(8)]
for sx in (-1.0, 1.0):
    K.box('stone', sx * 8.0, NY0, sx * 19.0, NY1, -0.2, 14.0)
    K.prism_y('roof', NY0, NY1, [(sx * 19.6, 13.9), (sx * 8.0, 13.9), (sx * 8.0, 20.2)])
    K.parapet([(sx * 8.2, NY0), (sx * 8.2, NY1)], 32.0, h=1.0, spacing=1.2, role='stone')
    for y in BAYS:
        K.buttress(sx * 19.0, y, sx, 0.0, 1.8, 2.6, 14.0, steps=2, role='stone')
        K.box('stone', sx * 19.0, y - 0.9, sx * 21.0, y + 0.9, 13.8, 20.0)
        K.pinnacle(sx * 20.0, y, 20.0, 6.0, 1.4, 'stone', 'trim')
        K.flying_buttress(sx * 19.6, y, 19.4, sx * 8.2, y, 27.0, w=0.9, thick=1.0, drop=3.5, role='stone')
for k in range(7):
    y = BAYS[k] + 3.6
    K.gothic_window(-19.0, y, 3.5, 4.0, 8.5, -1.0, 0.0, lights=3, frame='trim', glass='glass')
    K.gothic_window(-8.0, y, 21.2, 5.0, 9.4, -1.0, 0.0, lights=3, frame='trim', glass='glass')

# the transept, the crossing tower, the choir and its apse
K.box('stone', -30.0, 44.0, 30.0, 60.0, -0.2, 30.0)
K.prism_x('roof', -30.5, 30.5, [(43.6, 29.9), (60.4, 29.9), (52.0, 39.0)])
for sx in (-1.0, 1.0):
    K.prism_x('stone', sx * 29.9, sx * 30.3, [(44.0, 29.8), (60.0, 29.8), (52.0, 38.6)])
    for y in (44.6, 59.4):
        K.buttress(sx * 30.0, y, sx, 0.0, 2.2, 2.8, 26.0, steps=3, role='stone')
K.gothic_window(-30.0, 52.0, 11.0, 6.0, 14.0, -1.0, 0.0, lights=4, frame='trim', glass='glass')
K.portal(-30.0, 52.0, 0.0, 3.6, 6.0, -1.0, 0.0, orders=3, shape='round', frame='trim', inner='stone', door='door', step=0.45)
K.gothic_window(-24.5, 44.0, 9.0, 4.0, 13.0, 0.0, -1.0, lights=3, frame='trim', glass='glass')
pipe('stone', (0.0, 52.0, 38.0), (0.0, 52.0, 50.0), 7.4, 7.2, 8, math.pi / 8)
for i in range(8):
    a = math.pi / 4 * i
    for u in (-1.2, 1.2):
        x, y = 6.75 * math.cos(a) - u * math.sin(a), 52.0 + 6.75 * math.sin(a) + u * math.cos(a)
        K.opening('trim', x, y, 42.2, 1.6, 4.2, math.cos(a), math.sin(a), 'round', 0.3)
        K.opening('shade', x, y, 42.4, 1.1, 3.7, math.cos(a), math.sin(a), 'round', 0.4)
pipe('trim', (0.0, 52.0, 49.6), (0.0, 52.0, 50.3), 7.8, 7.8, 8, math.pi / 8)
pipe('roof', (0.0, 52.0, 50.3), (0.0, 52.0, 60.0), 7.9, 0.3, 8, math.pi / 8)
pipe('trim', (0.0, 52.0, 59.5), (0.0, 52.0, 62.0), 0.35, 0.1, 8, 0.0)
K.box('stone', -11.0, 60.0, 11.0, 68.0, -0.2, 24.0)
K.prism_y('roof', 60.0, 68.2, [(-11.5, 23.9), (11.5, 23.9), (0.0, 31.0)])
APSE = [(11.0 * math.cos(math.pi * (1.0 - k / 4)), 68.0 + 11.0 * math.sin(math.pi * (1.0 - k / 4))) for k in range(5)]
K.solid('stone', APSE, -0.2, 24.0)
K.polygon_roof('roof', [(11.6 * math.cos(math.pi * (1.0 - k / 4)), 68.0 + 11.6 * math.sin(math.pi * (1.0 - k / 4))) for k in range(5)], (0.0, 68.0, 31.0), 23.9)
for k in range(1, 4):
    a = math.pi * (1.0 - (k - 0.5) / 4)
    K.opening('trim', 10.2 * math.cos(a), 68.0 + 10.2 * math.sin(a), 8.0, 2.4, 6.0, math.cos(a), math.sin(a), 'round', 0.3)
    K.opening('shade', 10.2 * math.cos(a), 68.0 + 10.2 * math.sin(a), 8.3, 1.7, 5.4, math.cos(a), math.sin(a), 'round', 0.4)

# ------------------------------------------------------------------ the old town: the Maison Kammerzell and the gabled houses
WALLS = ('wCream', 'wOchre', 'wYellow', 'wGreen', 'wBlue', 'wWhite')
ROOFS = ('tileA', 'tileA', 'tileB', 'tileB', 'slate')


def timber(ax, ay, nx, ny, length, zf, fh, us):
    """One storey's timber frame on a wall (from (ax, ay) along (-ny, nx), facing (nx, ny)): its sole plate,
    sill rail and head rail, posts either side of every window, a St Andrew's cross under each sill and a
    long brace in every wider panel."""
    for z0, z1 in ((zf, zf + 0.28), (zf + 0.78, zf + 0.92), (zf + fh - 0.22, zf + fh)):
        K.relief('timber', ax, ay, nx, ny, -0.05, 0.12, [(0.0, z0), (length, z0), (length, z1), (0.0, z1)])
    posts = [0.12, length - 0.12] + [u + s * 0.75 for u in us for s in (-1.0, 1.0)]
    for p in posts:
        K.relief('timber', ax, ay, nx, ny, -0.05, 0.12, [(p - 0.11, zf), (p + 0.11, zf), (p + 0.11, zf + fh), (p - 0.11, zf + fh)])
    for u in us:
        K.relief('timber', ax, ay, nx, ny, -0.05, 0.11, [(u - 0.64, zf + 0.28), (u - 0.48, zf + 0.28), (u + 0.64, zf + 0.78), (u + 0.48, zf + 0.78)])
        K.relief('timber', ax, ay, nx, ny, -0.05, 0.11, [(u + 0.48, zf + 0.28), (u + 0.64, zf + 0.28), (u - 0.48, zf + 0.78), (u - 0.64, zf + 0.78)])
    edges = sorted(posts)
    for k in range(len(edges) - 1):
        a, b = edges[k] + 0.11, edges[k + 1] - 0.11
        if b - a > 0.9:
            K.relief('timber', ax, ay, nx, ny, -0.05, 0.11, [(a, zf + 0.28), (a + 0.2, zf + 0.28), (b, zf + fh - 0.22), (b - 0.2, zf + fh - 0.22)])


def house(x0, x1, y0, depth, rr, low, end):
    """A tall house of the old town fronting the street to -y: a stone or shop ground storey, plastered
    storeys in a faded colour or a timber frame, windows in rows, a cornice, and a steep roof, its eaves to
    the street with dormers in rows, or its gable to the street with attic windows; now and then a
    chimney. `end` gives the house windows on its west side too."""
    w, y1 = x1 - x0, y0 + depth
    floors = rr.choice((3, 3, 4, 4, 5))
    if low:
        floors = 2
    fh, g = 3.1, 4.2
    h = g + (floors - 1) * fh
    wall = rr.choice(WALLS)
    roof = rr.choice(ROOFS)
    timbered = rr.random() < 0.5
    frame = 'hTrim'
    if timbered:
        frame = 'timber'
    K.box(wall, x0, y0, x1, y1, -0.2, h)
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    n = max(2, int(w / 2.5))
    us = [w * (k + 0.5) / n for k in range(n)]
    if rr.random() < 0.55:
        K.relief('grey', x0, y0, 0.0, -1.0, -0.05, 0.12, [(0.0, -0.2), (w, -0.2), (w, g), (0.0, g)])
    K.opening('door', x0 + w * 0.5 / n, y0, 0.0, 1.1, 2.6, 0.0, -1.0, 'round', 0.3)
    for k in range(1, n):
        u = w * (k + 0.5) / n
        K.opening('hTrim', x0 + u, y0, 0.45, 1.9, 2.9, 0.0, -1.0, 'round', 0.2)
        K.opening('glass', x0 + u, y0, 0.6, 1.5, 2.6, 0.0, -1.0, 'round', 0.28)
    for f in range(1, floors):
        zf = g + (f - 1) * fh
        if timbered:
            timber(x0, y0, 0.0, -1.0, w, zf, fh, us)
        for u in us:
            K.window(x0 + u, y0, zf + 0.95, 1.0, 1.55, 0.0, -1.0, 'rect', frame=frame, glass='glass', sill=True, bars=True, depth=0.24)
        if end:
            m = max(1, int(depth / 3.4))
            for k in range(m):
                K.window(x0, y0 + depth * (k + 0.5) / m, zf + 0.95, 0.9, 1.45, -1.0, 0.0, 'rect', frame='hTrim', glass='glass', sill=True, bars=True, depth=0.24)
    K.relief('hTrim', x0, y0, 0.0, -1.0, -0.05, 0.3, [(-0.1, h - 0.3), (w + 0.1, h - 0.3), (w + 0.1, h), (-0.1, h)])
    if rr.random() < 0.68:
        half = depth / 2 + 0.5
        rise = 1.2 * half
        K.prism_x(roof, x0 - 0.25, x1 + 0.25, [(y0 - 0.5, h - 0.1), (y1 + 0.5, h - 0.1), (ym, h - 0.1 + rise)])
        count = max(1, int(w / 3.6))
        zd = h + 1.0
        while zd < h + rise - 2.6:
            for j in range(count):
                K.dormer(x0 + w * (j + 0.5) / count, y0 - 0.5 + (zd - h + 0.1) / 1.2, zd, 1.3, 1.5, 0.0, -1.0, wall='hTrim', roof=roof, glass='glass', out=0.9)
            count = 1
            zd += 3.3
        ridge = h + rise
    else:
        rg = 1.3 * (w / 2 + 0.25)
        K.prism_y(roof, y0 - 0.45, y1 + 0.3, [(x0 - 0.25, h - 0.1), (x1 + 0.25, h - 0.1), (xm, h - 0.1 + rg)])
        K.prism_y(wall, y0, y0 + 0.5, [(x0, h - 0.15), (x1, h - 0.15), (xm, h - 0.15 + rg - 0.4)])
        for u in (w * 0.28, w * 0.72):
            K.window(x0 + u, y0, h + 0.5, 0.8, 1.2, 0.0, -1.0, 'rect', frame=frame, glass='glass', sill=False, bars=False, depth=0.22)
        if rg > 5.0:
            K.window(xm, y0, h + 3.0, 0.7, 1.0, 0.0, -1.0, 'rect', frame=frame, glass='glass', sill=False, bars=False, depth=0.22)
        ridge = h + rg
    if rr.random() < 0.4:
        K.chimney(x0 + w * rr.uniform(0.25, 0.75), ym + 1.0, h, ridge - h + 0.6, 0.8, 'grey', 'hTrim')


def block(x0, y0, x1, y1, seed, low):
    """Houses side by side filling a block, fronting the street to -y: one row, or two with a yard between
    when the block is deep. A house goes in only inside the base, built shallower near its edge."""
    rr = random.Random(seed)
    rows = [(y0, min(15.0, y1 - y0))]
    if y1 - y0 >= 26.0:
        rows.append((y0 + 17.0, y1 - y0 - 17.0))
    for ya, depth in rows:
        x, first = x0, True
        while x < x1 - 4.5:
            w = min(rr.uniform(6.0, 10.0), x1 - x)
            for d in (depth, depth - 5.0):
                if max(PL.r(cx, cy) for cx in (x, x + w) for cy in (ya, ya + d)) < PL.reach - 3.0:
                    house(x, x + w, ya, d, rr, low, first)
                    first = False
                    break
            x += w


XCOLS = ((-86.0, -64.0), (-58.0, -40.0), (40.0, 58.0), (64.0, 86.0))
YROWS = ((-84.0, -64.0), (-58.0, -36.0), (-30.0, -8.0), (-2.0, 20.0), (26.0, 48.0), (54.0, 76.0))
seed = 100
for x0, x1 in XCOLS:
    for y0, y1 in YROWS:
        seed += 1
        if (x0, y0) == (-58.0, -58.0):
            continue
        block(x0, y0, x1, y1, seed, False)
for x0, y0, x1, y1, low in ((14.0, -80.0, 40.0, -66.0, False), (-58.0, -44.0, -40.0, -36.0, False),
                            (-36.0, -2.0, -27.0, 20.0, True), (-36.0, 26.0, -27.0, 40.0, True), (27.0, -2.0, 36.0, 20.0, True),
                            (27.0, 26.0, 36.0, 40.0, True), (-34.0, 66.0, -15.0, 84.0, False), (15.0, 66.0, 34.0, 84.0, False)):
    seed += 1
    block(x0, y0, x1, y1, seed, low)

# the Maison Kammerzell: its stone arcade, three jettied storeys of carved timber and windows, its roof of dormers
KX0, KX1, KY0, KD = -54.0, -38.0, -58.0, 11.0
K.box('stone', KX0, KY0, KX1, KY0 + KD, -0.2, 4.4)
for x in (-51.0, -46.0, -41.0):
    K.opening('trim', x, KY0, 0.0, 3.4, 3.95, 0.0, -1.0, 'round', 0.24)
    K.opening('glass', x, KY0, 0.0, 2.7, 3.6, 0.0, -1.0, 'round', 0.32)
K.opening('trim', KX0, KY0 + 5.5, 0.0, 2.6, 3.6, -1.0, 0.0, 'round', 0.24)
K.opening('door', KX0, KY0 + 5.5, 0.0, 1.9, 3.2, -1.0, 0.0, 'round', 0.32)
for f in range(3):
    j, zf = 0.4 * (f + 1), 4.4 + 3.0 * f
    K.box('wCream', KX0 - j, KY0 - j, KX1, KY0 + KD, zf, zf + 3.0)
    us = [16.0 * (k + 0.5) / 9 for k in range(9)]
    timber(KX0 - j, KY0 - j, 0.0, -1.0, KX1 - KX0 + j, zf, 3.0, us)
    K.relief('timber', KX0 - j, KY0 - j, 0.0, -1.0, -0.05, 0.3, [(0.0, zf), (KX1 - KX0 + j, zf), (KX1 - KX0 + j, zf + 0.35), (0.0, zf + 0.35)])
    for u in us:
        K.window(KX0 - j + u, KY0 - j, zf + 0.95, 1.05, 1.75, 0.0, -1.0, 'rect', frame='timber', glass='glass', sill=False, bars=True, depth=0.22)
    side = [KD * (k + 0.5) / 4 for k in range(4)]
    timber(KX0 - j, KY0 + KD, -1.0, 0.0, KD + j, zf, 3.0, side)
    for u in side:
        K.window(KX0 - j, KY0 + KD - u, zf + 0.95, 1.0, 1.7, -1.0, 0.0, 'rect', frame='timber', glass='glass', sill=False, bars=True, depth=0.22)
KH = 4.4 + 9.0
K.prism_x('tileA', KX0 - 1.6, KX1 + 0.3, [(KY0 - 1.6, KH - 0.1), (KY0 + KD + 0.4, KH - 0.1), (KY0 + 5.0, KH + 11.6)])
K.prism_x('wCream', KX0 - 1.25, KX0 - 0.85, [(KY0 - 1.2, KH - 0.15), (KY0 + KD, KH - 0.15), (KY0 + 5.0, KH + 11.0)])
for y, z in ((KY0 + 1.5, KH + 1.0), (KY0 + 5.0, KH + 1.0), (KY0 + 8.5, KH + 1.0), (KY0 + 3.2, KH + 4.6), (KY0 + 6.8, KH + 4.6), (KY0 + 5.0, KH + 8.0)):
    K.window(KX0 - 1.25, y, z, 0.9, 1.4, -1.0, 0.0, 'rect', frame='timber', glass='glass', sill=False, bars=True, depth=0.22)
for z, xs in ((KH + 1.2, (-51.5, -48.0, -44.5, -41.0)), (KH + 4.6, (-49.8, -46.0, -42.2)), (KH + 8.0, (-47.8, -44.2))):
    for x in xs:
        K.dormer(x, KY0 - 1.6 + (z - KH + 0.1) * 6.6 / 11.7, z, 1.3, 1.6, 0.0, -1.0, wall='timber', roof='tileA', glass='glass', out=0.9)

# ------------------------------------------------------------------ people on the square, in Rue Mercière and the streets
spots = []
prr = random.Random(1440)
for region, count in ((SQUARE, 46), ((-38.0, -84.0, 12.0, -63.0), 26), ((-39.0, -60.0, -36.5, -10.0), 5), ((-26.0, -12.0, -23.0, 40.0), 5),
                      ((36.5, -60.0, 39.0, -10.0), 4)):
    x0, y0, x1, y1 = region
    placed = 0
    while placed < count:
        x, y = prr.uniform(x0, x1), prr.uniform(y0, y1)
        if WF - 4.0 < y < WF and abs(x) < WX + 3.0:
            continue
        spots.append((x, y))
        placed += 1
K.people(spots, PL.people_scale(exaggerate=1.5), seed=1439)

# ------------------------------------------------------------------ finish
MATS = {'stone': 'csStone', 'trim': 'csTrim', 'shade': 'csShade', 'glass': 'csGlass', 'door': 'csDoor', 'roof': 'csRoof', 'timber': 'csTimber',
        'hTrim': 'csHTrim', 'grey': 'csGrey', 'tileA': 'csTileA', 'tileB': 'csTileB', 'slate': 'csSlate', 'wCream': 'cswCream',
        'wOchre': 'cswOchre', 'wYellow': 'cswYellow', 'wGreen': 'cswGreen', 'wBlue': 'cswBlue', 'wWhite': 'cswWhite'}
for key, bm in ROUND.items():
    ob = finish(f'csRound{key}', bm, M[MATS[key]], smooth_all=True)
    ob.data.set_sharp_from_angle(angle=math.radians(40.0))
K.build({role: M[name] for role, name in MATS.items()}, name='cs')
R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in [ground] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('strasbourg')
