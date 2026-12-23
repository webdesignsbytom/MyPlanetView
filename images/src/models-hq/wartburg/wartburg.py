# The Wartburg in the high-quality look (hq.py, parts.py), laid out in metres along the narrow top of its
# wooded ridge above Eisenach, the castle drawn a little shorter than it stands. The ridge's top carries
# the castle from end to end, grey-brown rock breaking out under its walls, and the forest falls away on
# both sides: beeches in smooth crowns in three greens, ragged spruces in stands among them. From the
# north the path comes along the spur with visitors on it, over the ditch by the drawbridge on its
# chains to the gatehouse's arch. In the outer bailey the Ritterhaus and the Vogtei, stone below and
# half-timbered above in dark oak on white plaster, the Vogtei with its two-storey Nuremberg oriel; the
# Elisabethengang along the back wall and the timbered gallery along the front wall, all under red
# tiles. Then the Dirnitz with the inner gate, the Neue Kemenate and the square keep with its corbelled
# parapet, slate roof and great cross; the Romanesque Palas on the brow with its arcaded galleries, twin
# windows below, two arcades of five on the first floor and the long arcade of the hall above, on paired
# colonnettes, its Lombard frieze under the eaves and its slate roof; the Gadem and the south tower with
# its battlements; visitors in the courtyards. The stone in broad patches of tone with rain streaks.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P wartburg.py -- wartburg-1024.png 1024 wartburg.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mnoise

setup(base=False)
PL = Plan(0.0135, origin=(0.0, 6.0))
S = PL.S
H = 24.0                                                          # the ridge's top above the woods at the base's edge


class Raised(Plan):
    """The plan on the ridge's top, H metres up."""

    def p(self, x, y, z=0.0):
        return Plan.p(self, x, y, z + H)


PR = Raised(0.0135, origin=(0.0, 6.0))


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
    """Stone weathered in broad patches of other colours, rain streaks of `streak` running down its walls."""
    mat = material(name, base, rough, bump=0.1, bump_scale=1.0 / (0.8 * S))
    n, l = mat.node_tree.nodes, mat.node_tree.links
    col = patches(mat, base, spots)
    stretch = n.new('ShaderNodeMapping')
    stretch.inputs['Scale'].default_value = (1.0 / (0.7 * S), 1.0 / (0.7 * S), 1.0 / (9.0 * S))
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


def soft(name, base, spots, rough):
    """A plain surface in broad soft patches of other colours."""
    mat = material(name, base, rough)
    col = patches(mat, base, spots)
    mat.node_tree.links.new(col, mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    return mat


M['wbStone'] = cavity(weathered('wbStone', '#bcae95', ((6.0, 1.0, 0.45, 0.6, '#ab9d83'), (5.0, 2.0, 0.5, 0.64, '#c9bda6'), (8.0, 3.0, 0.52, 0.66, '#aba697')),
                                '#8c816f', 0.85), 0.9 * S, 0.5)
M['wbStoneB'] = cavity(weathered('wbStoneB', '#a99a80', ((5.0, 4.0, 0.45, 0.6, '#98896f'), (6.0, 5.0, 0.52, 0.66, '#b8aa91')), '#7d725f', 0.88), 0.9 * S, 0.5)
M['wbTrim'] = weathered('wbTrim', '#d3c8b2', ((5.0, 6.0, 0.46, 0.62, '#c6baa3'),), '#a89c86', 0.8)
M['wbRock'] = soft('wbRock', '#7f7160', ((5.0, 7.0, 0.45, 0.6, '#6f6252'), (7.0, 8.0, 0.52, 0.66, '#8e806c'), (3.0, 9.0, 0.55, 0.68, '#75705f')), 0.95)
M['wbPlaster'] = material('wbPlaster', '#efe9dc', 0.85, vary='#e6dfd0', vary_scale=1.0 / (3.0 * S))
M['wbTimber'] = material('wbTimber', '#4a3528', 0.8)
M['wbSlate'] = soft('wbSlate', '#4d5257', ((5.0, 10.0, 0.47, 0.62, '#43484d'), (4.0, 11.0, 0.53, 0.66, '#575c61')), 0.55)
M['wbTile'] = soft('wbTile', '#a65a3d', ((4.0, 12.0, 0.47, 0.62, '#974f35'), (5.0, 13.0, 0.53, 0.66, '#b36948')), 0.8)
M['wbShade'] = material('wbShade', '#2b2826', 0.9)
M['wbGlass'] = material('wbGlass', '#3b4450', 0.25, vary='#45505c', vary_scale=1.0 / (3.0 * S))
M['wbDoor'] = material('wbDoor', '#5a4331', 0.7)
M['wbIron'] = material('wbIron', '#2e2e30', 0.6)
M['wbGold'] = material('wbGold', '#d8b25a', 0.3, metallic=0.8)
M['wbPave'] = soft('wbPave', '#a39a8b', ((5.0, 14.0, 0.46, 0.62, '#978e80'), (4.0, 15.0, 0.52, 0.66, '#aea596')), 0.85)
M['wbGravel'] = soft('wbGravel', '#b3a587', ((4.0, 16.0, 0.46, 0.62, '#a69879'),), 0.9)
M['wbFloor'] = soft('wbFloor', '#46512f', ((8.0, 17.0, 0.45, 0.6, '#3e4829'), (6.0, 18.0, 0.52, 0.66, '#525c36')), 0.95)
M['wbCanopy'] = cavity(soft('wbCanopy', '#557f37', ((30.0, 19.0, 0.46, 0.62, '#4a7330'), (25.0, 20.0, 0.52, 0.66, '#6b9443'), (18.0, 21.0, 0.55, 0.68, '#41692d')), 0.85),
                      2.5 * S, 0.45)
M['wbSpruce'] = material('wbSpruce', '#2f4c31', 0.85, vary='#2a452c', vary_scale=1.0 / (2.0 * S))
M['wbSpruceB'] = material('wbSpruceB', '#385a38', 0.85, vary='#325233', vary_scale=1.0 / (2.0 * S))
M['wbBark'] = material('wbBark', '#584a3e', 0.9)

# ------------------------------------------------------------------ the ridge: its top, the rock under the walls, the wooded slopes, the spur and the ditch
PLAT = (-84.0, -16.0, 84.0, 16.0)


def rect_gap(rc, X, Y):
    x0, y0, x1, y1 = rc
    return math.hypot(max(x0 - X, 0.0, X - x1), max(y0 - Y, 0.0, Y - y1))


SHOULDER = (-96.0, -7.0, -91.0, 7.0)                              # the knoll before the ditch, where the path reaches the drawbridge
PATH = ((-60.0, -78.0), (-84.0, -52.0), (-98.0, -30.0), (-97.0, -10.0), (-93.0, -1.0))   # the path up through the woods


def fall(d, top):
    """The ground d metres out from a flat top at height top: 7 m of rock, then the wooded slopes down
    to the valley floor."""
    return top - 7.0 * sst(0.0, 5.0, d) - (top - 7.0) * sst(5.0, 50.0, d)


def hill(X, Y):
    """The ridge: its flat top, the rock under the walls and the wooded slopes falling away, wandering
    a little; the knoll before the ditch; coming down at the base's edge."""
    d = rect_gap(PLAT, X, Y)
    d += 5.0 * mnoise.noise(Vector((X / 30.0, Y / 30.0, 0.5))) * sst(3.0, 12.0, d)
    return max(fall(d, H), fall(rect_gap(SHOULDER, X, Y), H - 1.5)) * sst(PL.reach - 0.5, PL.reach - 10.0, PL.r(X, Y))


def path_d(X, Y):
    best = 99.0
    for k in range(len(PATH) - 1):
        (ax, ay), (bx, by) = PATH[k], PATH[k + 1]
        dx, dy = bx - ax, by - ay
        t = min(1.0, max(0.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(X - ax - dx * t, Y - ay - dy * t))
    return best


def forest_d(X, Y):
    """How far into the woods: away from the ridge's rock, the knoll, the path and the base's edge."""
    return min(rect_gap(PLAT, X, Y) - 7.0, rect_gap(SHOULDER, X, Y) - 6.0, path_d(X, Y) - 3.0, PL.reach - 4.0 - PL.r(X, Y))


def level(x, y):
    return hill(x / S + PL.ox, y / S + PL.oy) * S


def pick(z, nz, x, y):
    X, Y = x / S + PL.ox, y / S + PL.oy
    if hill(X, Y) > H - 0.3:
        return 1
    if path_d(X, Y) < 1.4 or rect_gap(SHOULDER, X, Y) == 0.0:
        return 2
    if nz < 0.82:
        return 3
    return 0


ground_tile(level, [M['wbFloor'], M['wbPave'], M['wbGravel'], M['wbRock']], pick, rings=300, segs=900)
KC, KT = Kit(PR), Kit(PL)                                         # the castle on the ridge's top, the woods below


def strut(role, a, b, t):
    """On the ridge's top, a square bar t metres thick from metre point a to b."""
    bm = KC.bm(role)
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = d.orthogonal().normalized() * (t / 2)
    v = d.cross(u)
    corners = (u + v, u - v, -u - v, -u + v)
    add_prism(bm, [bm.verts.new(PR.p(*(a + c))) for c in corners], [bm.verts.new(PR.p(*(b + c))) for c in corners])


def gabled(K, wall, roof, x0, x1, y0, y1, z, rise, over):
    """A roof gabled to the ends, x0 and x1: the end walls carried up as gables under a roof of two
    slabs, its eaves `over` metres out."""
    ym = (y0 + y1) / 2
    slope = rise / (ym - y0)
    K.prism_x(wall, x0, x1, [(y0, z - 0.1), (y1, z - 0.1), (ym, z + rise - 0.5)])
    K.prism_x(roof, x0 - 0.25, x1 + 0.25, [(y0 - over + 0.45, z - over * slope), (ym, z + rise - 0.45 * slope), (y1 + over - 0.45, z - over * slope),
                                           (y1 + over, z - over * slope), (ym, z + rise), (y0 - over, z - over * slope)])


def timber(K, ax, ay, nx, ny, length, zf, fh, us):
    """One storey's timber frame on a plastered wall (from (ax, ay) along (-ny, nx), facing (nx, ny)): its
    sole plate, sill rail and head rail, posts either side of every window at us, a St Andrew's cross under
    each sill, a long brace in every wider panel, and the windows."""
    for z0, z1 in ((zf, zf + 0.28), (zf + 0.78, zf + 0.92), (zf + fh - 0.22, zf + fh)):
        K.relief('timber', ax, ay, nx, ny, -0.05, 0.12, [(0.0, z0), (length, z0), (length, z1), (0.0, z1)])
    posts = [0.12, length - 0.12] + [u + s * 0.75 for u in us for s in (-1.0, 1.0)]
    for p in posts:
        K.relief('timber', ax, ay, nx, ny, -0.05, 0.12, [(p - 0.11, zf), (p + 0.11, zf), (p + 0.11, zf + fh), (p - 0.11, zf + fh)])
    for u in us:
        K.relief('timber', ax, ay, nx, ny, -0.05, 0.11, [(u - 0.64, zf + 0.28), (u - 0.48, zf + 0.28), (u + 0.64, zf + 0.78), (u + 0.48, zf + 0.78)])
        K.relief('timber', ax, ay, nx, ny, -0.05, 0.11, [(u + 0.48, zf + 0.28), (u + 0.64, zf + 0.28), (u - 0.48, zf + 0.78), (u - 0.64, zf + 0.78)])
        K.window(ax - ny * u, ay + nx * u, zf + 0.95, 1.0, fh - 1.35, nx, ny, 'rect', frame='timber', glass='glass', sill=False, bars=True, depth=0.2)
    edges = sorted(posts)
    for k in range(len(edges) - 1):
        a, b = edges[k] + 0.11, edges[k + 1] - 0.11
        if b - a > 0.9:
            K.relief('timber', ax, ay, nx, ny, -0.05, 0.11, [(a, zf + 0.28), (a + 0.2, zf + 0.28), (b, zf + fh - 0.22), (b - 0.2, zf + fh - 0.22)])


def colonnettes(x, y, z0, z1):
    """A pair of slender colonnettes on the wall's face at x, their bases and one capital over both."""
    for u in (-0.2, 0.2):
        KC.box('trim', x + u - 0.12, y - 0.42, x + u + 0.12, y - 0.18, z0, z1)
    KC.box('trim', x - 0.45, y - 0.5, x + 0.45, y - 0.12, z1, z1 + 0.35)
    KC.box('trim', x - 0.4, y - 0.48, x + 0.4, y - 0.12, z0 - 0.2, z0)


def arcade(x0, step, n, y, z, w, h):
    """n round arches on paired colonnettes along the wall's face at y, facing -y, the first centred at x0."""
    spring = z + h - w / 2 - 0.35
    for k in range(n):
        KC.opening('shade', x0 + step * k, y, z, w, h, 0.0, -1.0, 'round', 0.36)
    for k in range(n + 1):
        colonnettes(x0 + step * (k - 0.5), y, z, spring)


# ------------------------------------------------------------------ the walls round the ridge's top
for x0, y0, x1, y1, top in ((-84.0, -16.0, -20.0, -14.0, 7.0), (-6.0, -16.0, 26.0, -14.0, 7.2), (72.0, -16.0, 82.0, -14.0, 6.0),
                            (-84.0, 14.0, 82.0, 16.0, 6.0), (82.0, -16.0, 84.0, 16.0, 6.4)):
    KC.box('stone', x0, y0, x1, y1, -7.0, top)
    KC.box('trim', x0 - 0.1, y0 - 0.15, x1 + 0.1, y1 + 0.15, top, top + 0.35)

# ------------------------------------------------------------------ the drawbridge on its chains and the gatehouse
KC.box('stone', -93.5, -2.2, -91.5, 2.2, -3.5, -0.9)
KC.box('timber', -92.5, -1.8, -84.0, 1.8, -1.0, -0.6)
for y in (-1.7, 1.7):
    KC.box('timber', -92.5, y - 0.12, -84.0, y + 0.12, -0.6, -0.3)
    strut('iron', (-92.2, y, -0.4), (-84.3, y, 6.6), 0.14)
KC.box('stone', -84.0, -12.0, -74.0, 12.0, -7.0, 12.0)
KC.hip('tile', -84.0, -12.0, -74.0, 12.0, 12.0, 5.0, over=0.5)
KC.opening('trim', -84.0, 0.0, -0.6, 4.4, 5.8, -1.0, 0.0, 'round', 0.3)
KC.opening('shade', -84.0, 0.0, -0.6, 3.5, 5.3, -1.0, 0.0, 'round', 0.4)
for y in (-1.7, 1.7):
    KC.box('iron', -84.4, y - 0.25, -84.0, y + 0.25, 6.4, 6.9)
for y in (-7.0, 7.0):
    KC.window(-84.0, y, 7.0, 1.1, 1.8, -1.0, 0.0, 'rect', frame='trim', glass='glass', sill=True, bars=True, depth=0.26)
for x in (-81.0, -77.0):
    for z in (2.0, 7.0):
        KC.window(x, -12.0, z, 1.0, 1.7, 0.0, -1.0, 'rect', frame='trim', glass='glass', sill=True, bars=True, depth=0.26)
KC.chimney(-78.0, 4.0, 12.0, 4.5, 0.9, 'stone', 'trim')

# ------------------------------------------------------------------ the outer bailey: the Ritterhaus, the Vogtei and its oriel, the two timbered galleries
KC.box('stone', -74.0, 2.0, -64.0, 14.0, -0.2, 4.5)
KC.box('plaster', -74.0, 2.0, -64.0, 14.0, 4.5, 7.6)
timber(KC, -74.0, 2.0, 0.0, -1.0, 10.0, 4.5, 3.1, (2.0, 5.0, 8.0))
gabled(KC, 'plaster', 'tile', -74.0, -64.0, 2.0, 14.0, 7.6, 5.5, 0.5)
KC.opening('door', -71.0, 2.0, 0.0, 1.3, 2.4, 0.0, -1.0, 'round', 0.3)
KC.window(-67.0, 2.0, 1.4, 1.0, 1.5, 0.0, -1.0, 'rect', frame='trim', glass='glass', sill=True, bars=True, depth=0.26)

VX0, VX1 = -64.0, -46.0
KC.box('stone', VX0, 2.0, VX1, 14.0, -0.2, 4.2)
KC.box('plaster', VX0, 2.0, VX1, 14.0, 4.2, 10.4)
for zf in (4.2, 7.3):
    timber(KC, VX0, 2.0, 0.0, -1.0, VX1 - VX0, zf, 3.1, (1.6, 4.2, 6.6, 11.4, 13.8, 16.4))
gabled(KC, 'plaster', 'tile', VX0, VX1, 2.0, 14.0, 10.4, 6.5, 0.5)
for x in (-60.0, -50.0):
    KC.dormer(x, 4.4, 12.0, 1.3, 1.5, 0.0, -1.0, wall='plaster', roof='tile', glass='glass', out=0.9)
KC.opening('trim', -59.0, 2.0, 0.0, 1.9, 2.9, 0.0, -1.0, 'round', 0.26)
KC.opening('door', -59.0, 2.0, 0.0, 1.4, 2.6, 0.0, -1.0, 'round', 0.34)
for x in (-62.0, -51.0, -48.0):
    KC.window(x, 2.0, 1.4, 1.0, 1.5, 0.0, -1.0, 'rect', frame='trim', glass='glass', sill=True, bars=True, depth=0.26)
KC.chimney(-49.0, 9.0, 10.4, 6.5, 0.9, 'stone', 'trim')
# the Nuremberg oriel: two timbered storeys standing out on a stone corbel, windows on three sides, its little roof
OX = -55.0
KC.prism_x('stone', OX - 1.3, OX + 1.3, [(2.0, 3.2), (2.0, 4.6), (0.6, 4.6)])
KC.box('plaster', OX - 1.3, 0.6, OX + 1.3, 2.0, 4.6, 10.0)
for zf in (4.6, 7.3):
    timber(KC, OX - 1.3, 0.6, 0.0, -1.0, 2.6, zf, 2.7, (1.3,))
    KC.window(OX - 1.3, 1.3, zf + 0.95, 0.7, 1.3, -1.0, 0.0, 'rect', frame='timber', glass='glass', sill=False, bars=True, depth=0.2)
KC.polygon_roof('tile', [(OX - 1.6, 0.3), (OX + 1.6, 0.3), (OX + 1.6, 2.1), (OX - 1.6, 2.1)], (OX, 1.4, 12.6), 9.9)
KC.box('gold', OX - 0.05, 1.35, OX + 0.05, 1.45, 12.4, 13.6)

# the gallery along the front wall and the Elisabethengang along the back wall
KC.box('plaster', -72.0, -16.0, -22.0, -13.6, 7.0, 9.4)
timber(KC, -72.0, -16.0, 0.0, -1.0, 50.0, 7.0, 2.4, tuple(2.5 + 3.75 * k for k in range(13)))
KC.prism_x('tile', -72.3, -21.7, [(-16.6, 9.3), (-13.3, 9.3), (-13.3, 10.7)])
KC.box('plaster', -46.0, 11.6, -20.0, 14.0, 6.0, 9.2)
timber(KC, -46.0, 11.6, 0.0, -1.0, 26.0, 6.0, 3.2, (2.2, 6.4, 10.6, 15.4, 19.6, 23.8))
KC.prism_x('tile', -46.0, -20.0, [(11.1, 9.1), (16.3, 9.1), (16.3, 10.9)])
for x in (-44.0, -38.0, -32.0, -26.0, -21.0):
    KC.box('timber', x - 0.16, 11.6, x + 0.16, 11.92, -0.2, 6.0)
    strut('timber', (x, 11.75, 4.6), (x, 13.6, 6.0), 0.22)

# ------------------------------------------------------------------ the Dirnitz with the inner gate, the Neue Kemenate, the keep
KC.box('stone', -20.0, -16.0, -6.0, 16.0, -7.0, 15.0)
KC.hip('slate', -20.0, -16.0, -6.0, 16.0, 15.0, 7.5, over=0.5)
KC.opening('trim', -20.0, -4.0, 0.0, 4.4, 5.4, -1.0, 0.0, 'round', 0.3)
KC.opening('shade', -20.0, -4.0, 0.0, 3.6, 4.9, -1.0, 0.0, 'round', 0.4)
for y in (-10.0, 0.0, 6.0):
    for z in (7.5, 11.4):
        KC.window(-20.0, y, z, 1.2, 2.0, -1.0, 0.0, 'rect', frame='trim', glass='glass', sill=True, bars=True, depth=0.26)
for x in (-17.0, -13.0, -9.0):
    for z in (2.6, 7.5, 11.4):
        KC.window(x, -16.0, z, 1.2, 2.0, 0.0, -1.0, 'rect', frame='trim', glass='glass', sill=True, bars=True, depth=0.26)
for x in (-16.0, -10.0):
    KC.dormer(x, -13.4, 16.4, 1.3, 1.5, 0.0, -1.0, wall='stone', roof='slate', glass='glass', out=1.0)

KC.box('stone', -6.0, 0.0, 10.0, 16.0, -0.2, 17.0)
KC.hip('slate', -6.0, 0.0, 10.0, 16.0, 17.0, 7.5, over=0.5)
for x in (-3.0, 1.0, 5.0, 8.4):
    for z in (2.4, 7.4, 12.4):
        KC.window(x, 0.0, z, 1.2, 2.2, 0.0, -1.0, 'rect', frame='trim', glass='glass', sill=True, hood='cornice', bars=True, depth=0.26)
KC.opening('trim', -4.5, 0.0, 0.0, 1.8, 2.8, 0.0, -1.0, 'round', 0.26)
KC.opening('door', -4.5, 0.0, 0.0, 1.3, 2.5, 0.0, -1.0, 'round', 0.34)

KX0, KX1, KY0, KY1, KH = 11.0, 21.0, 3.0, 13.0, 29.0
KXC, KYC = (KX0 + KX1) / 2, (KY0 + KY1) / 2
KC.box('stoneB', KX0, KY0, KX1, KY1, -0.2, KH)
for z in (6.0, 12.5, 19.0, 24.5):
    KC.opening('shade', KXC, KY0, z, 0.9, 1.9, 0.0, -1.0, 'round', 0.3)
for z in (9.0, 21.0):
    KC.opening('shade', KX0, KYC, z, 0.9, 1.9, -1.0, 0.0, 'round', 0.3)
for x0, y0, x1, y1 in ((KX0 - 0.6, KY0 - 0.6, KX1 + 0.6, KY0), (KX0 - 0.6, KY1, KX1 + 0.6, KY1 + 0.6),
                       (KX0 - 0.6, KY0, KX0, KY1), (KX1, KY0, KX1 + 0.6, KY1)):
    KC.box('stoneB', x0, y0, x1, y1, KH, KH + 2.6)
    KC.box('trim', x0 - 0.1, y0 - 0.1, x1 + 0.1, y1 + 0.1, KH + 2.6, KH + 2.9)
for k in range(8):
    u = 0.6 + 1.25 * k
    KC.box('stoneB', KX0 + u - 0.25, KY0 - 0.6, KX0 + u + 0.25, KY0, KH - 1.1, KH)
    KC.box('stoneB', KX0 - 0.6, KY1 - u - 0.25, KX0, KY1 - u + 0.25, KH - 1.1, KH)
KC.polygon_roof('slate', [(KX0 - 0.1, KY0 - 0.1), (KX1 + 0.1, KY0 - 0.1), (KX1 + 0.1, KY1 + 0.1), (KX0 - 0.1, KY1 + 0.1)], (KXC, KYC, KH + 8.5), KH + 0.2)
KC.box('gold', KXC - 0.22, KYC - 0.22, KXC + 0.22, KYC + 0.22, KH + 8.0, KH + 15.5)
KC.box('gold', KXC - 2.0, KYC - 0.22, KXC + 2.0, KYC + 0.22, KH + 12.3, KH + 12.8)

# ------------------------------------------------------------------ the Palas on the brow: its arcaded galleries
PX0, PX1, PF, PB, PH = 26.0, 64.0, -16.0, 0.0, 20.0
KC.box('stone', PX0, PF, PX1, PB, -7.0, PH)
KC.hip('slate', PX0, PF, PX1, PB, PH, 8.0, over=0.6)
for z0, z1 in ((5.8, 6.2), (12.3, 12.7)):
    KC.relief('trim', PX0, PF, 0.0, -1.0, -0.05, 0.3, [(-0.1, z0), (PX1 - PX0 + 0.1, z0), (PX1 - PX0 + 0.1, z1), (-0.1, z1)])
KC.arch_frieze(PX0, PF, PX1, PF, PH - 0.3, 30, h=0.7, role='trim', recess='shade')
for x in (30.0, 35.0, 40.0, 50.0, 55.0, 60.0):
    KC.opening('trim', x, PF, 1.8, 2.4, 2.9, 0.0, -1.0, 'round', 0.26)
    for u in (-0.55, 0.55):
        KC.opening('shade', x + u, PF, 2.0, 0.8, 2.2, 0.0, -1.0, 'round', 0.34)
    KC.box('trim', x - 0.12, PF - 0.3, x + 0.12, PF - 0.05, 2.0, 3.6)
KC.opening('trim', 45.0, PF, 0.0, 2.2, 3.4, 0.0, -1.0, 'round', 0.26)
KC.opening('door', 45.0, PF, 0.0, 1.6, 3.0, 0.0, -1.0, 'round', 0.34)
for xc in (36.0, 54.0):
    KC.relief('trim', xc, PF, 0.0, -1.0, -0.05, 0.12, [(-7.9, 7.2), (7.9, 7.2), (7.9, 11.8), (-7.9, 11.8)])
    arcade(xc - 6.0, 3.0, 5, PF, 7.6, 2.3, 3.6)
KC.relief('trim', 45.0, PF, 0.0, -1.0, -0.05, 0.12, [(-18.4, 13.2), (18.4, 13.2), (18.4, 18.3), (-18.4, 18.3)])
arcade(28.5, 2.75, 13, PF, 13.6, 1.9, 4.0)
for y in (-12.0, -4.0):
    KC.window(PX0, y, 2.2, 1.0, 1.6, -1.0, 0.0, 'round', frame='trim', glass='glass', sill=True, bars=False, depth=0.26)
    KC.window(PX0, y, 8.0, 1.4, 2.6, -1.0, 0.0, 'round', frame='trim', glass='glass', sill=True, bars=False, depth=0.26)
    KC.window(PX0, y, 14.2, 1.4, 2.8, -1.0, 0.0, 'round', frame='trim', glass='glass', sill=True, bars=False, depth=0.26)
for x in (34.0, 45.0, 56.0):
    KC.dormer(x, PF + 2.6, PH + 1.6, 1.4, 1.6, 0.0, -1.0, wall='stone', roof='slate', glass='glass', out=1.0)
KC.chimney(60.0, -6.0, PH, 9.0, 1.0, 'stone', 'trim')

# ------------------------------------------------------------------ the Gadem and the south tower
KC.box('stone', 64.0, -16.0, 72.0, -4.0, -7.0, 8.0)
gabled(KC, 'plaster', 'tile', 64.0, 72.0, -16.0, -4.0, 8.0, 5.0, 0.4)
for x in (66.0, 70.0):
    KC.window(x, -16.0, 2.4, 1.0, 1.6, 0.0, -1.0, 'rect', frame='trim', glass='glass', sill=True, bars=True, depth=0.26)
    KC.window(x, -16.0, 5.4, 1.0, 1.6, 0.0, -1.0, 'rect', frame='trim', glass='glass', sill=True, bars=True, depth=0.26)
KC.box('stoneB', 72.0, -10.0, 82.0, 0.0, -7.0, 22.0)
KC.merlons([(72.0, -10.0), (82.0, -10.0), (82.0, 0.0), (72.0, 0.0)], 22.0, closed=True, w=1.0, h=1.4, step=1.9, depth=0.8, role='stoneB')
for z in (5.0, 11.0, 17.0):
    KC.opening('shade', 77.0, -10.0, z, 0.6, 1.8, 0.0, -1.0, 'rect', 0.3)
KC.band('trim', [(72.0, -10.0), (82.0, -10.0), (82.0, 0.0), (72.0, 0.0)], 21.6, 22.0, 0.25)

# ------------------------------------------------------------------ the woods: one canopy of beech crowns over the slopes, stands of ragged spruce rising out of it
def stand(X, Y):
    return sst(0.12, 0.3, mnoise.noise(Vector((X / 45.0, Y / 45.0, 3.3))))


canopy = bmesh.new()
STEP = 1.0
N = int(PL.reach / STEP) + 1
tops = {}
for i in range(-N, N + 1):
    for j in range(-N, N + 1):
        X, Y = PL.ox + i * STEP, PL.oy + j * STEP
        f = forest_d(X, Y)
        if f > -2.0:
            (d1, _, _, _), _ = mnoise.voronoi(Vector((X / 6.5, Y / 6.5, 0.0)))
            crown = 3.5 * math.sqrt(max(0.0, 1.0 - (d1 / 0.8) ** 2))
            tall = 8.0 + 1.5 * mnoise.noise(Vector((X / 40.0, Y / 40.0, 5.5))) - 3.0 * stand(X, Y)
            tops[(i, j)] = canopy.verts.new(PL.p(X, Y, hill(X, Y) - 0.6 + (tall + crown) * sst(0.0, 6.0, f)))
for (i, j) in tops:
    quad = [tops.get(k) for k in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
    if None not in quad:
        canopy.faces.new(quad)
finish('wbCanopy', canopy, M['wbCanopy'], smooth_all=True)

wr = random.Random(2563)
CELL = 5.0                                                        # no two spruces closer than this
GRID = CELL / 1.42                                                # cells small enough to hold one each
taken = {}
for _ in range(5000):
    x, y = wr.uniform(-PL.reach, PL.reach) + PL.ox, wr.uniform(-PL.reach, PL.reach) + PL.oy
    if forest_d(x, y) < 3.0 or stand(x, y) < 0.5:
        continue
    cx, cy = int(math.floor(x / GRID)), int(math.floor(y / GRID))
    near = [taken[(cx + i, cy + j)] for i in range(-2, 3) for j in range(-2, 3) if (cx + i, cy + j) in taken]
    if any(math.hypot(x - px, y - py) < CELL for px, py in near):
        continue
    taken[(cx, cy)] = (x, y)
    g = hill(x, y)
    h = wr.uniform(15.0, 21.0)
    bm = KT.bm(wr.choice(('spruce', 'spruceB')))
    for i in range(6):
        f = i / 6
        zb = g + 4.0 + f * (h - 5.5)
        rr = (2.8 * (1 - f) + 0.6) * wr.uniform(0.9, 1.1)
        ring = []
        for j in range(12):
            a = j * math.pi / 6 + wr.uniform(-0.12, 0.12)
            rj = rr * (1.0 - 0.3 * (j % 2))
            ring.append(bm.verts.new(PL.p(x + rj * math.cos(a), y + rj * math.sin(a), zb - 0.5 * (1 - j % 2))))
        tip = bm.verts.new(PL.p(x, y, zb + 3.0 * h / 16.0))
        for j in range(12):
            bm.faces.new((ring[j], ring[(j + 1) % 12], tip))
        bm.faces.new(list(reversed(ring)))

# ------------------------------------------------------------------ visitors: on the path along the spur, on the bridge, in the courtyards
pr = random.Random(2564)
path = []
for k in range(len(PATH) - 1):
    (ax, ay), (bx, by) = PATH[k], PATH[k + 1]
    for t in (0.25, 0.6, 0.9):
        x, y = ax + (bx - ax) * t + pr.uniform(-0.5, 0.5), ay + (by - ay) * t + pr.uniform(-0.5, 0.5)
        path.append((x, y, hill(x, y)))
KT.people(path, PL.people_scale(exaggerate=1.5), seed=2565)
court = [(-90.0, -0.6, -0.6), (-87.5, 0.7, -0.6)]
for region, count in (((-72.0, -12.5, -49.0, 0.5), 9), ((-44.0, -12.5, -22.0, 9.5), 6), ((-4.0, -12.5, 24.0, -1.5), 8), ((26.0, 1.5, 80.0, 12.5), 5)):
    x0, y0, x1, y1 = region
    for _ in range(count):
        court.append((pr.uniform(x0, x1), pr.uniform(y0, y1)))
KC.people(court, PR.people_scale(exaggerate=1.5), seed=2566)

# ------------------------------------------------------------------ finish
MATS = {'stone': 'wbStone', 'stoneB': 'wbStoneB', 'trim': 'wbTrim', 'plaster': 'wbPlaster', 'timber': 'wbTimber', 'slate': 'wbSlate', 'tile': 'wbTile',
        'shade': 'wbShade', 'glass': 'wbGlass', 'door': 'wbDoor', 'iron': 'wbIron', 'gold': 'wbGold', 'bark': 'wbBark', 'spruce': 'wbSpruce',
        'spruceB': 'wbSpruceB'}
KC.build({role: M[name] for role, name in MATS.items()}, name='wbC')
KT.build({role: M[name] for role, name in MATS.items()}, name='wbT')

render('wartburg')
