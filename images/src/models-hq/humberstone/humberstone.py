# Humberstone and Santa Laura, Chile, in the high-quality look (hq.py, parts.py), laid out in metres, the
# works and the town drawn closer together than they stand. At the back, the Santa Laura leaching plant:
# its tall tower and long hall and the boiler house, timber frames clad in corrugated iron, every sheet
# ribbed and lapping the one below, in stretches of rust shading one into the next, an odd sheet newer
# or older, streaked by the rust run down them, here and there a sheet gone (the posts
# and girts and the dark inside showing) or bent loose at its foot, the roofs in sheets too with holes in
# them; the covered conveyor climbing on its braced timber trestles from the crusher house up into the
# tower; the three leaching vats, open riveted tanks on steel trestles, their pipes running back into the
# hall; the tall riveted iron chimney in its plate courses, held by guy wires from two rings; a rusted
# boiler on its saddles, a flywheel; the long grey heaps of spent caliche, flat-topped and scored by
# gullies. Across the narrow-gauge railway with its ore wagons and little engine, the town of
# Humberstone: the square with its bandstand and pepper trees; the theatre's raised false front with
# its pilasters and three arched doors; the white wooden church with its tower, belfry and spire; the
# market with its veranda and the clock tower; the riveted iron swimming pool, empty, with its diving
# stand; rows of workers' houses in faded colours behind their parapets under corrugated roofs. The
# bare Atacama all round in browns and greys, pale crusts of salt, vehicle tracks, fallen sheets, drums
# and timber lying about; visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P humberstone.py -- humberstone-1024.png 1024 humberstone.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mnoise

setup(base=False)
PL = Plan(0.033, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(5405)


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


def weathered(name, base, spots, streak, rough, metallic):
    """Iron or timber weathered in broad patches of other colours, streaks of `streak` running down its
    walls (not on its flat tops)."""
    mat = material(name, base, rough, metallic=metallic, bump=0.1, bump_scale=1.0 / (0.6 * S))
    n, l = mat.node_tree.nodes, mat.node_tree.links
    col = patches(mat, base, spots)
    stretch = n.new('ShaderNodeMapping')
    stretch.inputs['Scale'].default_value = (1.0 / (0.3 * S), 1.0 / (0.3 * S), 1.0 / (4.0 * S))
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], stretch.inputs['Vector'])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0
    tex.inputs['Detail'].default_value = 1.0
    l.new(stretch.outputs['Vector'], tex.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value, span.inputs['From Max'].default_value = 0.5, 0.66
    span.inputs['To Max'].default_value = 0.8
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


def earth(name, base, spots, bump):
    """The desert's ground: one colour in broad soft patches of others."""
    mat = material(name, base, 0.95, bump=bump, bump_scale=1.0 / (1.5 * S))
    col = patches(mat, base, spots)
    mat.node_tree.links.new(col, mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    return mat


RIB = 0.3                                                         # the corrugated roofs' rib, metres
RIB_SCALE = math.pi / (10.0 * RIB * S)                            # a wave's bands repeat every 2 pi / 20 of its coordinate
M['hbSheetA'] = weathered('hbSheetA', '#7f4b31', ((4.0, 1.0, 0.45, 0.6, '#8d5735'), (5.0, 4.0, 0.5, 0.64, '#6c4331')), '#4b342a', 0.7, 0.3)
M['hbSheetB'] = weathered('hbSheetB', '#8c5536', ((4.0, 2.0, 0.46, 0.6, '#98603a'), (5.0, 5.0, 0.5, 0.64, '#784a33')), '#5a3b2b', 0.7, 0.3)
M['hbSheetC'] = weathered('hbSheetC', '#776258', ((3.0, 3.0, 0.44, 0.58, '#87583c'), (5.0, 6.0, 0.5, 0.64, '#7c6c62')), '#7e4e31', 0.6, 0.45)
M['hbSheetD'] = weathered('hbSheetD', '#6a4230', ((4.0, 7.0, 0.46, 0.6, '#774a33'), (4.0, 8.0, 0.5, 0.64, '#5a3c2e')), '#3c2a22', 0.75, 0.3)
M['hbRoofGX'] = banded(weathered('hbRoofGX', '#77716b', ((3.0, 9.0, 0.47, 0.62, '#86593c'), (5.0, 10.0, 0.5, 0.64, '#646059')), '#7a4c31', 0.6, 0.4), 'X', RIB_SCALE, strength=0.4)
M['hbRoofGY'] = banded(weathered('hbRoofGY', '#77716b', ((3.0, 9.0, 0.47, 0.62, '#86593c'), (5.0, 10.0, 0.5, 0.64, '#646059')), '#7a4c31', 0.6, 0.4), 'Y', RIB_SCALE, strength=0.4)
M['hbRoofRX'] = banded(weathered('hbRoofRX', '#7e5038', ((3.0, 11.0, 0.47, 0.62, '#946040'), (4.0, 12.0, 0.5, 0.64, '#66453a')), '#4b342a', 0.65, 0.3), 'X', RIB_SCALE, strength=0.4)
M['hbRoofRY'] = banded(weathered('hbRoofRY', '#7e5038', ((3.0, 11.0, 0.47, 0.62, '#946040'), (4.0, 12.0, 0.5, 0.64, '#66453a')), '#4b342a', 0.65, 0.3), 'Y', RIB_SCALE, strength=0.4)
M['hbTimber'] = weathered('hbTimber', '#8b7760', ((3.0, 13.0, 0.46, 0.62, '#7a6853'),), '#5d4e40', 0.85, 0.0)
M['hbTimberD'] = material('hbTimberD', '#5e4c3d', 0.85, vary='#544436', vary_scale=1.0 / (2.0 * S))
M['hbShade'] = material('hbShade', '#2a221d', 0.9)
M['hbTank'] = weathered('hbTank', '#6b4733', ((2.5, 14.0, 0.45, 0.6, '#8a5634'), (4.0, 15.0, 0.5, 0.64, '#55392b')), '#3f2c23', 0.65, 0.4)
M['hbChim'] = weathered('hbChim', '#4f3b30', ((3.0, 16.0, 0.46, 0.6, '#6d4630'), (5.0, 17.0, 0.5, 0.64, '#45342b')), '#7a4b2f', 0.6, 0.45)
M['hbIron'] = material('hbIron', '#4a3e37', 0.55, metallic=0.6)
M['hbWire'] = material('hbWire', '#2f2925', 0.6, metallic=0.5)
M['hbBrine'] = material('hbBrine', '#4c4037', 0.9)
M['hbLoad'] = material('hbLoad', '#b5ab99', 0.95)
M['hbRail'] = material('hbRail', '#5d544c', 0.4, metallic=0.7)
M['hbConcrete'] = material('hbConcrete', '#a59784', 0.9, vary='#988a77', vary_scale=1.0 / (1.5 * S))
M['hbCream'] = cavity(material('hbCream', '#e2d4b4', 0.85, vary='#d6c7a6', vary_scale=1.0 / (2.5 * S)), 0.6 * S, 0.6)
M['hbOchre'] = cavity(material('hbOchre', '#d4b17c', 0.85, vary='#c8a470', vary_scale=1.0 / (2.5 * S)), 0.6 * S, 0.6)
M['hbBlue'] = cavity(material('hbBlue', '#a9bbbc', 0.85, vary='#9caeaf', vary_scale=1.0 / (2.5 * S)), 0.6 * S, 0.6)
M['hbGreen'] = cavity(material('hbGreen', '#b4bc95', 0.85, vary='#a7af88', vary_scale=1.0 / (2.5 * S)), 0.6 * S, 0.6)
M['hbWhite'] = cavity(material('hbWhite', '#ece6d9', 0.85, vary='#e0d9ca', vary_scale=1.0 / (2.5 * S)), 0.6 * S, 0.6)
M['hbSand'] = cavity(material('hbSand', '#cbb593', 0.85, vary='#bfa987', vary_scale=1.0 / (2.5 * S)), 0.6 * S, 0.6)
M['hbTrimW'] = material('hbTrimW', '#f3efe6', 0.6)
M['hbTrimD'] = material('hbTrimD', '#6b5442', 0.7)
M['hbDoor'] = material('hbDoor', '#5a4636', 0.75)
M['hbGlass'] = material('hbGlass', '#3a3f41', 0.25)
M['hbDial'] = material('hbDial', '#f2ede0', 0.4)
M['hbHands'] = material('hbHands', '#2b2622', 0.5)
M['hbPoolIn'] = material('hbPoolIn', '#7d8f8b', 0.8, vary='#8a7a68', vary_scale=1.0 / (2.0 * S))
M['hbLeaf'] = material('hbLeaf', '#7b8a4b', 0.85, vary='#6d7c43', vary_scale=1.0 / (1.5 * S))
M['hbBark'] = material('hbBark', '#6a5847', 0.9)
M['hbLamp'] = material('hbLamp', '#efe6c8', 0.3)
M['hbDesert'] = earth('hbDesert', '#b99c78', ((9.0, 21.0, 0.45, 0.6, '#a99682'), (7.0, 22.0, 0.5, 0.64, '#c4a57a'), (5.0, 23.0, 0.52, 0.66, '#9d8670'),
                                             (6.0, 24.0, 0.55, 0.68, '#c9b99c')), 0.25)
M['hbTrack'] = earth('hbTrack', '#998169', ((5.0, 25.0, 0.46, 0.62, '#8c765f'),), 0.1)
M['hbTailings'] = earth('hbTailings', '#807c76', ((4.0, 26.0, 0.45, 0.6, '#706c66'), (6.0, 27.0, 0.5, 0.64, '#8e887c')), 0.35)
M['hbStreet'] = earth('hbStreet', '#c7b291', ((5.0, 28.0, 0.46, 0.62, '#bba584'),), 0.1)

# ------------------------------------------------------------------ the plan
CRUSHER = (-40.0, -3.0, -33.0, 5.0)
CRUSHER_FRONT = -3.0
TOWER = (-14.0, 9.0, -6.0, 19.0)
HALL = (-6.0, 7.0, 10.0, 21.0)
HALL_FRONT = 7.0
BOILER = (12.0, 11.0, 21.0, 19.0)
CX, CY = 25.5, 12.5                                               # the chimney
VATS = (-12.0, -2.0, 8.0)                                         # each vat's west side; they run to y 5
RAILY, RAILX = -4.5, 37.0
PLAZA = (-4.0, -40.0, 14.0, -26.0)
THEATRE = (-2.0, -23.0, 10.0, -11.0)
CHURCH = (-14.0, -28.0, -8.0, -13.0)
MARKET = (17.0, -35.5, 24.5, -20.0)
POOL = (-29.0, -31.0, -17.0, -24.0)
ROWS = (((-38.0, -19.0), (-18.0, -19.0), 5.0, 'X', 31), ((-36.0, -12.6), (-18.0, -12.6), 4.5, 'X', 32),
        ((28.0, -12.0), (28.0, -28.0), 5.0, 'Y', 33), ((34.0, -8.0), (34.0, -20.0), 4.0, 'Y', 34),
        ((13.0, -18.0), (27.0, -18.0), 6.0, 'X', 35), ((-18.0, -37.5), (-6.0, -37.5), 5.0, 'X', 36))
FOOT = [CRUSHER, TOWER, HALL, BOILER, (CX - 2.2, CY - 2.2, CX + 2.2, CY + 2.2), (-12.0, -1.0, 16.0, 5.0), (-38.0, -6.0, 38.0, -3.0),
        (-31.5, 0.0, -14.0, 15.0), (-30.5, 11.5, -22.5, 14.5), (-22.0, 16.4, -19.0, 18.6), (-13.5, 21.6, -10.5, 24.4),
        (-2.5, -23.6, 10.5, -11.0), (-14.4, -31.4, -7.6, -13.0), (14.4, -35.9, 24.9, -19.6), (-32.0, -31.4, -14.5, -23.6),
        (-38.0, -19.0, -18.0, -14.0), (-36.0, -12.6, -18.0, -8.1), (28.0, -28.0, 33.0, -12.0), (34.0, -20.0, 38.0, -8.0),
        (13.0, -18.0, 27.0, -12.0), (-18.0, -37.5, -6.0, -32.5)]
STREETS = (PLAZA, (-38.0, -23.6, -14.4, -19.0), (24.9, -36.0, 28.0, -12.0), (-14.4, -40.0, -4.0, -37.5), (10.5, -21.6, 28.0, -18.0))
HEAPS = ((-22.0, 25.0, 35.0, 9.5, 7.0, 4.8), (12.0, 30.0, 0.0, 8.5, 6.5, 4.8))   # centre, heading (degrees), half-length, half-width, height
TRACKS = (((-46.0, 6.0), (-40.0, 6.5), (-34.0, 8.5)), ((45.0, 4.0), (36.0, 6.0), (26.0, 4.0), (19.0, 6.5)), ((4.0, -40.0), (3.0, -47.0)),
          ((-46.0, -8.0), (-41.0, -21.0), (-33.0, -36.0)), ((46.0, -12.0), (39.0, -26.0), (29.0, -37.0)))


def rect_gap(rc, X, Y, pad):
    """How far (X, Y) lies outside a rectangle grown by pad (0 inside)."""
    x0, y0, x1, y1 = rc
    return math.hypot(max(x0 - pad - X, 0.0, X - x1 - pad), max(y0 - pad - Y, 0.0, Y - y1 - pad))


def heap(X, Y):
    """The heaps of spent caliche: long and flat-topped, their sides at the angle of rest, scored by gullies."""
    h = 0.0
    for cx, cy, a, hl, hw, top in HEAPS:
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        u, v = (X - cx) * c + (Y - cy) * s_, -(X - cx) * s_ + (Y - cy) * c
        inside = (1.0 - ((u / hl) ** 4 + (v / hw) ** 4) ** 0.25) * hw
        side = top * 1.3
        rise = top * sst(0.0, side, inside)
        gully = abs(math.sin(math.atan2(v / hw, u / hl) * 18.0 + 2.0 * mnoise.noise(Vector((X / 6.0, Y / 6.0, 3.0)))))
        h += rise * (1.0 - 0.25 * (1.0 - gully) ** 3 * sst(0.0, 0.8, inside) * sst(side, 0.6 * side, inside))
    return h


def calm(X, Y):
    """0 on and round the buildings, where the ground lies level, rising to 1 out in the open desert."""
    return sst(1.5, 6.0, min(rect_gap(rc, X, Y, 0.0) for rc in FOOT))


def rut(X, Y):
    """On a vehicle track's two wheel ruts."""
    for line in TRACKS:
        for k in range(len(line) - 1):
            (ax, ay), (bx, by) = line[k], line[k + 1]
            dx, dy = bx - ax, by - ay
            t = min(1.0, max(0.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
            if abs(math.hypot(X - ax - dx * t, Y - ay - dy * t) - 0.85) < 0.28:
                return True
    return False


def level(x, y):
    X, Y = x / S, y / S
    swell = 0.35 * mnoise.noise(Vector((X / 14.0, Y / 14.0, 0.5))) + 0.12 * mnoise.noise(Vector((X / 4.0, Y / 4.0, 1.5)))
    return (heap(X, Y) + swell * calm(X, Y) * sst(PL.reach, PL.reach - 5.0, PL.r(X, Y))) * S


def pick(z, nz, x, y):
    X, Y = x / S, y / S
    if heap(X, Y) > 0.12:
        return 2
    if min(rect_gap(rc, X, Y, 0.0) for rc in STREETS) == 0.0:
        return 3
    if abs(Y - RAILY) < 1.4 and abs(X) < RAILX + 1.0:
        return 1
    if rut(X, Y):
        return 1
    return 0


ground = ground_tile(level, [M['hbDesert'], M['hbTrack'], M['hbTailings'], M['hbStreet']], pick, rings=260, segs=800)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
ROUND = {}                                                        # turned shapes, one smooth mesh per material


def sides(outline):
    """Each side of an outline going round anticlockwise: its ends and its outward normal."""
    n = len(outline)
    for k in range(n):
        (ax, ay), (bx, by) = outline[k], outline[(k + 1) % n]
        length = math.hypot(bx - ax, by - ay)
        yield ax, ay, bx, by, (by - ay) / length, -(bx - ax) / length


def pipe(key, a, b, r0, r1, segs, phase):
    """A closed tube from metre point a to b, its radius r0 at a and r1 at b, with `segs` sides turned by
    `phase` radians (four sides turned a quarter of pi make a square, a pyramid when r1 is small)."""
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


def slanted(role, a, b, side, half, lo, hi):
    """A box along the slope from metre point a to b, `half` metres either side across (`side`, a unit
    vector) and from lo to hi metres above the line."""
    bm = K.bm(role)
    up = Vector((0.0, 0.0, 1.0))
    ring = (side * half + up * lo, -side * half + up * lo, -side * half + up * hi, side * half + up * hi)
    add_prism(bm, [bm.verts.new(PL.p(*(a + c))) for c in ring], [bm.verts.new(PL.p(*(b + c))) for c in ring])


# ------------------------------------------------------------------ corrugated iron: sheets, walls, roofs
RIBS, RIB_DEPTH = 4, 0.09
TONE_BAG = ('sheetA', 'sheetA', 'sheetA', 'sheetA', 'sheetA', 'sheetA', 'sheetB', 'sheetB', 'sheetB', 'sheetC', 'sheetD', 'sheetD')


def sheet(role, p0, p1, q0, q1, n, lean):
    """One corrugated sheet: its foot from p0 to p1, its head from q0 to q1 (metre Vectors), its ribs
    standing out along n, its foot swung out by `lean` metres where it has worked loose."""
    lo, hi = [], []
    steps = 4 * RIBS
    for j in range(steps + 1):
        t = j / steps
        d = RIB_DEPTH * math.sin(math.pi * RIBS * t) ** 2
        lo.append(p0.lerp(p1, t) + n * (d + lean))
        hi.append(q0.lerp(q1, t) + n * d)
    bm = K.bm(role)
    a = [bm.verts.new(PL.p(*p)) for p in lo]
    b = [bm.verts.new(PL.p(*p)) for p in hi]
    for k in range(steps):
        bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))


def tone(p, rr):
    """The rust a sheet at metre point p has gone to: broad stretches of one shade shading into the
    next, and here and there an odd sheet, a newer or an older one."""
    if rr.random() < 0.1:
        return rr.choice(TONE_BAG)
    grade = mnoise.noise(p / 5.0)
    if grade > 0.25:
        return 'sheetB'
    if grade < -0.3:
        return 'sheetD'
    return 'sheetA'


def wall_sheet(rr, a, b, n, fa, fb, za, zb):
    """A sheet on a wall from a to b (ground points), its foot from fa to fb and its head from za to zb:
    most nailed flat, a few gone, a few bent loose at the foot."""
    roll = rr.random()
    if roll < 0.065:
        return
    lean = 0.07
    if roll < 0.11:
        lean = rr.uniform(0.25, 0.8)
    off = n * rr.uniform(0.0, 0.03)
    up = Vector((0.0, 0.0, 1.0))
    sheet(tone((a + b) / 2 + up * ((fa + za) / 2), rr), a + off + up * fa, b + off + up * fb, a + off + up * za, b + off + up * zb, n, lean)


def head(u, length, gable, z1, rise):
    """The top of a wall u metres along it: the eaves, or up and down the gable."""
    if gable:
        return z1 + rise * (1.0 - abs(2.0 * u / length - 1.0))
    return z1


def roof(x0, y0, x1, y1, z1, rise, along, rr):
    """The two slopes in corrugated sheets running down from the ridge, a few gone, and the ridge capped."""
    if along == 'x':
        start, axis, length, half = Vector((x0 - 0.4, (y0 + y1) / 2, z1 + rise)), Vector((1.0, 0.0, 0.0)), x1 - x0 + 0.8, (y1 - y0) / 2
        across = Vector((0.0, 1.0, 0.0))
        K.box('sheetD', x0 - 0.4, (y0 + y1) / 2 - 0.35, x1 + 0.4, (y0 + y1) / 2 + 0.35, z1 + rise - 0.1, z1 + rise + 0.18)
    else:
        start, axis, length, half = Vector(((x0 + x1) / 2, y0 - 0.4, z1 + rise)), Vector((0.0, 1.0, 0.0)), y1 - y0 + 0.8, (x1 - x0) / 2
        across = Vector((1.0, 0.0, 0.0))
        K.box('sheetD', (x0 + x1) / 2 - 0.35, y0 - 0.4, (x0 + x1) / 2 + 0.35, y1 + 0.4, z1 + rise - 0.1, z1 + rise + 0.18)
    cols = max(1, round(length / 0.9))
    w = length / cols
    for side in (-1.0, 1.0):
        down = across * (side * (half + 0.5)) - Vector((0.0, 0.0, rise * (half + 0.5) / half))
        n = down.cross(axis).normalized()
        if n.z < 0:
            n = -n
        rows = math.ceil(down.length / 3.0)
        for c in range(cols):
            for r in range(rows):
                if rr.random() < 0.05:
                    continue
                t0, t1 = r / rows, (r + 1) / rows
                a, b = start + axis * (c * w), start + axis * ((c + 1) * w + 0.05)
                sheet(tone(a + down * t1, rr), a + down * t1, b + down * t1, a + down * (t0 - 0.03), b + down * (t0 - 0.03), n, 0.0)


def clad(rc, z1, rise, along, seed):
    """A timber-framed shed clad in corrugated iron up to its eaves at z1 and gabled `rise` metres along
    `along` ('x' or 'y'): the dark inside, the posts and girts behind the sheets, the sheets in rows and
    columns, every one its own shade of rust, and the roof."""
    x0, y0, x1, y1 = rc
    rr = random.Random(seed)
    if along == 'x':
        K.prism_x('shade', x0 + 0.5, x1 - 0.5, [(y0 + 0.5, 0.0), (y1 - 0.5, 0.0), (y1 - 0.5, z1 - 0.3), ((y0 + y1) / 2, z1 + rise - 0.8), (y0 + 0.5, z1 - 0.3)])
    else:
        K.prism_y('shade', y0 + 0.5, y1 - 0.5, [(x0 + 0.5, 0.0), (x1 - 0.5, 0.0), (x1 - 0.5, z1 - 0.3), ((x0 + x1) / 2, z1 + rise - 0.8), (x0 + 0.5, z1 - 0.3)])
    for ax, ay, bx, by, nx, ny in sides([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]):
        length = math.hypot(bx - ax, by - ay)
        tx, ty = (bx - ax) / length, (by - ay) / length
        gable = (along == 'x' and abs(nx) > 0.5) or (along == 'y' and abs(ny) > 0.5)
        cols = 2 * max(1, round(length / 1.8))
        w = length / cols
        n = Vector((nx, ny, 0.0))
        for c in range(0, cols + 1, 3):
            px, py = ax + tx * w * c - nx * 0.3, ay + ty * w * c - ny * 0.3
            K.box('timber', px - 0.15, py - 0.15, px + 0.15, py + 0.15, -0.1, head(w * c, length, gable, z1, rise) - 0.2)
        zg = 2.4
        while zg < z1 - 0.5:
            K.box('timber', ax - nx * 0.15, ay - ny * 0.15, bx - nx * 0.45, by - ny * 0.45, zg - 0.14, zg + 0.14)
            zg += 2.4
        K.box('sheetD', ax - 0.2 + nx * 0.1, ay - 0.2 + ny * 0.1, ax + 0.2 + nx * 0.1, ay + 0.2 + ny * 0.1, -0.1, z1)
        for c in range(cols):
            u0, u1 = c * w, (c + 1) * w
            h0, h1 = head(u0, length, gable, z1, rise), head(u1, length, gable, z1, rise)
            a = Vector((ax + tx * u0, ay + ty * u0, 0.0))
            b = Vector((ax + tx * (u1 + 0.05), ay + ty * (u1 + 0.05), 0.0))
            z = 0.0
            while z < min(h0, h1) - 0.4:
                za, zb = z + 2.4, z + 2.4
                if za > min(h0, h1) - 0.8:
                    za, zb = h0, h1
                wall_sheet(rr, a, b, n, z - 0.1, z - 0.1, za + 0.08, zb + 0.08)
                z += 2.4
    roof(x0, y0, x1, y1, z1, rise, along, rr)


# ------------------------------------------------------------------ the leaching plant: tower, hall, boiler house, crusher house
clad(TOWER, 22.0, 3.5, 'y', 11)
clad(HALL, 14.0, 4.0, 'x', 12)
clad(BOILER, 8.0, 2.5, 'y', 13)
clad(CRUSHER, 8.0, 2.0, 'y', 14)
for x, w in ((-2.0, 3.6), (5.0, 2.4)):                            # the hall's loading doors, timber on the sheets
    K.relief('timberD', x, HALL_FRONT, 0.0, -1.0, 0.1, 0.25, [(-w / 2, 0.0), (w / 2, 0.0), (w / 2, 3.6), (-w / 2, 3.6)])
    K.relief('timber', x, HALL_FRONT, 0.0, -1.0, 0.25, 0.32, [(-w / 2, 0.0), (-w / 2 + 0.3, 0.0), (w / 2, 3.3), (w / 2, 3.6), (w / 2 - 0.3, 3.6), (-w / 2, 0.3)])
K.relief('timberD', -36.5, CRUSHER_FRONT, 0.0, -1.0, 0.1, 0.25, [(-1.6, 0.0), (1.6, 0.0), (1.6, 3.4), (-1.6, 3.4)])

# the covered conveyor climbing from the crusher house into the tower on its braced timber trestles
G0, G1 = Vector((-33.0, 1.5, 4.8)), Vector((-14.0, 13.5, 18.5))
run = G1 - G0
flat = Vector((run.x, run.y, 0.0)).normalized()
across = Vector((-flat.y, flat.x, 0.0))
slanted('shade', G0, G1, across, 1.1, -0.2, 2.4)
slanted('timberD', G0, G1, across, 1.45, -0.55, -0.3)
slanted('sheetD', G0, G1, across, 1.65, 2.6, 2.8)
grr = random.Random(15)
cols = round(math.hypot(run.x, run.y) / 0.9)
for s in (-1.0, 1.0):
    for c in range(cols):
        a, b = G0 + run * (c / cols) + across * (s * 1.3), G0 + run * ((c + 1.05) / cols) + across * (s * 1.3)
        wall_sheet(grr, Vector((a.x, a.y, 0.0)), Vector((b.x, b.y, 0.0)), across * s, a.z - 0.3, b.z - 0.3, a.z + 2.6, b.z + 2.6)
bents = [G0 + run * (0.12 + 0.127 * k) for k in range(7)]
for k, p in enumerate(bents):
    top = p.z - 0.55
    feet = [p + across * (s * 1.5) for s in (-1.0, 1.0)]
    for f in feet:
        K.box('timber', f.x - 0.18, f.y - 0.18, f.x + 0.18, f.y + 0.18, 0.0, top)
        K.box('concrete', f.x - 0.4, f.y - 0.4, f.x + 0.4, f.y + 0.4, -0.1, 0.35)
    left, right = feet
    z = 0.4
    while z < top - 1.0:
        z2 = min(z + 3.2, top)
        strut('timber', (left.x, left.y, z), (right.x, right.y, z2), 0.2)
        strut('timber', (right.x, right.y, z), (left.x, left.y, z2), 0.2)
        strut('timber', (left.x, left.y, z2), (right.x, right.y, z2), 0.22)
        z = z2
    if k > 0:
        q = bents[k - 1]
        for s in (-1.0, 1.0):
            f0, f1 = q + across * (s * 1.5), p + across * (s * 1.5)
            strut('timber', (f0.x, f0.y, 0.5 * (q.z - 0.55)), (f1.x, f1.y, 0.5 * (p.z - 0.55)), 0.2)

# the leaching vats: open riveted tanks on steel trestles, their pipes running back into the hall
for x0 in VATS:
    x1, y0, y1, z, h = x0 + 8.0, -1.0, 5.0, 4.6, 2.6
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for px in (x0 + 0.4, x0 + 4.0, x1 - 0.4):
        for py in (y0 + 0.4, y1 - 0.4):
            K.box('iron', px - 0.2, py - 0.2, px + 0.2, py + 0.2, 0.0, z)
            K.box('concrete', px - 0.45, py - 0.45, px + 0.45, py + 0.45, -0.1, 0.3)
    K.band('iron', offset_outline(out, -0.6), z - 0.5, z, 0.4)
    for px0, px1 in ((x0 + 0.4, x0 + 4.0), (x0 + 4.0, x1 - 0.4)):
        strut('iron', (px0, y0 + 0.4, 0.4), (px1, y0 + 0.4, z - 0.6), 0.14)
        strut('iron', (px1, y0 + 0.4, 0.4), (px0, y0 + 0.4, z - 0.6), 0.14)
    for x, y, x2, y2 in ((x0, y0, x1, y0 + 0.25), (x0, y1 - 0.25, x1, y1), (x0, y0, x0 + 0.25, y1), (x1 - 0.25, y0, x1, y1)):
        K.box('tank', x, y, x2, y2, z, z + h)
    K.box('tank', x0, y0, x1, y1, z, z + 0.3)
    K.box('brine', x0 + 0.25, y0 + 0.25, x1 - 0.25, y1 - 0.25, z + 0.3, z + 1.1)
    for zb in (z + 0.85, z + 1.75):
        K.band('tank', out, zb, zb + 0.12, 0.05)
    K.band('iron', out, z + h - 0.15, z + h, 0.1)
    for k in range(1, 4):
        K.relief('tank', x0 + 2.0 * k, y0, 0.0, -1.0, 0.0, 0.06, [(-0.07, z), (0.07, z), (0.07, z + h), (-0.07, z + h)])
    K.relief('tank', x0, y0 + 3.0, -1.0, 0.0, 0.0, 0.06, [(-0.07, z), (0.07, z), (0.07, z + h), (-0.07, z + h)])
    pipe('iron', (x0 + 4.0, y1, z + h - 0.4), (x0 + 4.0, HALL_FRONT + 0.3, z + h - 0.4), 0.22, 0.22, 12, 0.0)
    pipe('iron', (x0 + 2.0, y0 - 0.1, z + 0.3), (x0 + 2.0, y0 - 0.1, 0.2), 0.16, 0.16, 10, 0.0)

# the riveted iron chimney in its plate courses on a concrete plinth, held by guy wires from two rings
K.box('concrete', CX - 2.2, CY - 2.2, CX + 2.2, CY + 2.2, -0.2, 1.6)
pipe('chim', (CX, CY, 1.6), (CX, CY, 3.6), 2.0, 1.55, 28, 0.0)
for k in range(16):
    z, r = 3.6 + 2.2 * k, 1.55 - 0.03 * k
    pipe('chim', (CX, CY, z), (CX, CY, z + 2.25), r, r - 0.03, 28, 0.0)
    pipe('chim', (CX, CY, z - 0.05), (CX, CY, z + 0.13), r + 0.07, r + 0.07, 28, 0.0)
ZTOP = 3.6 + 2.2 * 16
pipe('chim', (CX, CY, ZTOP - 0.1), (CX, CY, ZTOP + 0.6), 1.35, 1.4, 28, 0.0)
pipe('shade', (CX, CY, ZTOP + 0.5), (CX, CY, ZTOP + 0.62), 1.15, 1.15, 28, 0.0)
for zr in (24.0, 33.0):
    pipe('iron', (CX, CY, zr), (CX, CY, zr + 0.3), 1.3, 1.3, 28, 0.0)
for k in range(4):
    a = math.radians(45.0 + 90.0 * k)
    ex, ey = CX + 9.2 * math.cos(a), CY + 9.2 * math.sin(a)
    K.box('concrete', ex - 0.45, ey - 0.45, ex + 0.45, ey + 0.45, -0.1, 0.5)
    for zr in (24.0, 33.0):
        strut('wire', (CX + 1.3 * math.cos(a), CY + 1.3 * math.sin(a), zr + 0.15), (ex, ey, 0.5), 0.14)

# rusted machinery: a boiler on its saddles, a flywheel in its bed, a gear wheel lying where it fell
pipe('tank', (-30.0, 13.0, 1.6), (-23.0, 13.0, 1.6), 1.2, 1.2, 24, 0.0)
pipe('iron', (-30.15, 13.0, 1.6), (-29.9, 13.0, 1.6), 1.0, 1.0, 24, 0.0)
pipe('tank', (-26.5, 13.0, 2.6), (-26.5, 13.0, 3.4), 0.45, 0.4, 16, 0.0)
pipe('tank', (-23.8, 13.0, 2.6), (-23.8, 13.0, 4.6), 0.25, 0.25, 12, 0.0)
for x in (-29.0, -24.0):
    K.box('concrete', x - 0.4, 11.8, x + 0.4, 14.2, -0.1, 0.95)
K.box('concrete', -21.8, 16.5, -19.2, 18.5, -0.1, 0.6)
pipe('iron', (-20.5, 17.25, 2.6), (-20.5, 17.75, 2.6), 2.2, 2.2, 36, 0.0)
pipe('shade', (-20.5, 17.2, 2.6), (-20.5, 17.8, 2.6), 1.7, 1.7, 36, 0.0)
pipe('iron', (-20.5, 16.6, 2.6), (-20.5, 18.4, 2.6), 0.35, 0.35, 12, 0.0)
for k in range(6):
    a = math.pi * k / 3
    strut('iron', (-20.5, 17.5, 2.6), (-20.5 + 1.8 * math.cos(a), 17.5, 2.6 + 1.8 * math.sin(a)), 0.18)
pipe('iron', (-12.0, 23.0, 0.0), (-12.0, 23.0, 0.3), 1.3, 1.3, 20, 0.0)
pipe('iron', (-12.0, 23.0, 0.3), (-12.0, 23.0, 0.55), 0.3, 0.3, 10, 0.0)

# ------------------------------------------------------------------ the narrow-gauge railway, its ore wagons and little engine
for k in range(int(2 * RAILX / 0.9)):
    x = -RAILX + 0.45 + 0.9 * k + rng.uniform(-0.06, 0.06)
    K.turned_box('timberD', x, RAILY, 0.36, 1.8, 0.0, 0.16, rng.uniform(-0.05, 0.05))
for s in (-1.0, 1.0):
    K.box('rail', -RAILX, RAILY + s * 0.6 - 0.06, RAILX, RAILY + s * 0.6 + 0.06, 0.16, 0.34)
for x in (-RAILX - 0.3, RAILX + 0.3):
    K.box('timberD', x - 0.3, RAILY - 1.0, x + 0.3, RAILY + 1.0, 0.0, 1.0)


def wheels(x, gap, r):
    for wx in (x - gap, x + gap):
        for s in (-1.0, 1.0):
            pipe('iron', (wx, RAILY + s * 0.55, r + 0.02), (wx, RAILY + s * 0.72, r + 0.02), r, r, 14, 0.0)


for x, loaded in ((-27.0, True), (-23.6, True), (-20.2, False), (9.0, False), (12.4, True)):
    K.box('iron', x - 1.3, RAILY - 0.6, x + 1.3, RAILY + 0.6, 0.55, 0.8)
    K.prism_x('wagon', x - 1.2, x + 1.2, [(RAILY - 0.35, 0.8), (RAILY + 0.35, 0.8), (RAILY + 0.95, 2.0), (RAILY - 0.95, 2.0)])
    if loaded:
        K.blob('load', x, RAILY, 2.0, 1.0, 0.35)
    else:
        K.prism_x('brine', x - 1.1, x + 1.1, [(RAILY - 0.8, 1.96), (RAILY + 0.8, 1.96), (RAILY + 0.8, 2.02), (RAILY - 0.8, 2.02)])
    wheels(x, 0.8, 0.33)
K.box('iron', 15.0, RAILY - 0.7, 19.6, RAILY + 0.7, 0.6, 1.0)
pipe('chim', (15.2, RAILY, 1.75), (18.0, RAILY, 1.75), 0.68, 0.68, 20, 0.0)
pipe('iron', (15.8, RAILY, 2.3), (15.8, RAILY, 3.3), 0.2, 0.3, 12, 0.0)
pipe('tank', (16.9, RAILY, 2.3), (16.9, RAILY, 2.75), 0.3, 0.25, 12, 0.0)
K.box('wagon', 18.0, RAILY - 0.8, 19.6, RAILY + 0.8, 1.0, 2.9)
K.box('shade', 17.95, RAILY - 0.5, 18.2, RAILY + 0.5, 1.9, 2.6)
K.box('iron', 17.8, RAILY - 0.95, 19.8, RAILY + 0.95, 2.9, 3.05)
for wx in (15.6, 16.8, 18.0):
    for s in (-1.0, 1.0):
        pipe('iron', (wx, RAILY + s * 0.55, 0.43), (wx, RAILY + s * 0.72, 0.43), 0.4, 0.4, 14, 0.0)

# ------------------------------------------------------------------ the square: its bandstand, pepper trees, benches and lamps
BX, BY = 5.0, -33.0
pipe('concrete', (BX, BY, -0.1), (BX, BY, 0.8), 3.3, 3.3, 8, 0.0)
for k in range(8):
    a = 2 * math.pi * k / 8
    px, py = BX + 2.85 * math.cos(a), BY + 2.85 * math.sin(a)
    K.box('trimW', px - 0.1, py - 0.1, px + 0.1, py + 0.1, 0.8, 3.7)
pipe('trimW', (BX, BY, 1.6), (BX, BY, 1.72), 3.0, 3.0, 8, 0.0)
pipe('roofG', (BX, BY, 3.65), (BX, BY, 5.1), 3.6, 0.25, 8, 0.0)
pipe('trimW', (BX, BY, 5.05), (BX, BY, 5.7), 0.2, 0.05, 8, 0.0)
for x, y in ((-1.5, -28.0), (11.5, -28.5), (-1.0, -38.0), (12.0, -37.5), (5.5, -27.4)):
    tr = random.Random(int(x * 7 + y))
    strut('bark', (x, y, 0.0), (x + 0.3, y + 0.2, 2.6), 0.35)
    for k in range(4):
        a = 2 * math.pi * k / 4 + tr.uniform(-0.4, 0.4)
        K.blob('leaf', x + 0.3 + 1.1 * math.cos(a), y + 0.2 + 1.1 * math.sin(a), 3.3 + tr.uniform(-0.2, 0.3), tr.uniform(1.4, 1.8), 0.72)
    K.blob('leaf', x + 0.3, y + 0.2, 3.9, 1.7, 0.75)
for x, y, a in ((1.0, -30.0, 0.6), (9.0, -30.0, -0.6), (1.0, -36.0, -0.6), (9.0, -36.0, 0.6)):
    K.turned_box('timberD', x, y, 1.9, 0.5, 0.0, 0.5, a)
for x, y in ((-3.3, -26.7), (13.3, -26.7), (-3.3, -39.3), (13.3, -39.3)):
    K.lamp(x, y, 4.0, 'iron')

# ------------------------------------------------------------------ the theatre: its raised false front, three arched doors, side windows
tx0, ty0, tx1, ty1 = THEATRE
tmid = (tx0 + tx1) / 2
tout = [(tx0, ty0), (tx1, ty0), (tx1, ty1), (tx0, ty1)]
K.box('cream', tx0, ty0, tx1, ty1, -0.2, 7.0)
K.band('trimD', tout, -0.2, 0.6, 0.1)
K.band('trimW', tout, 6.6, 7.0, 0.25)
K.prism_y('roofGY', ty0 + 0.3, ty1 + 0.4, [(tx0 - 0.4, 6.95), (tx1 + 0.4, 6.95), (tmid, 9.6)])
K.prism_y('cream', ty0 - 0.5, ty0 + 0.1, [(tx0 - 0.3, -0.2), (tx1 + 0.3, -0.2), (tx1 + 0.3, 8.6), (tx1 - 1.8, 8.6), (tx1 - 1.8, 9.4),
                                          (tmid + 1.6, 9.4), (tmid, 10.6), (tmid - 1.6, 9.4), (tx0 + 1.8, 9.4), (tx0 + 1.8, 8.6), (tx0 - 0.3, 8.6)])
FY = ty0 - 0.5
K.relief('trimW', tmid, FY, 0.0, -1.0, -0.05, 0.2, [(-6.5, 8.3), (6.5, 8.3), (6.5, 8.75), (-6.5, 8.75)])
K.relief('trimW', tmid, FY, 0.0, -1.0, -0.05, 0.15, [(-4.35, 9.25), (-1.6, 9.25), (0.0, 10.45), (1.6, 9.25), (4.35, 9.25), (4.35, 9.5), (1.7, 9.5), (0.0, 10.75), (-1.7, 9.5), (-4.35, 9.5)])
for u in (-6.0, -2.2, 2.2, 6.0):
    K.relief('trimW', tmid + u, FY, 0.0, -1.0, 0.0, 0.2, [(-0.32, 0.0), (0.32, 0.0), (0.32, 8.3), (-0.32, 8.3)])
K.relief('trimD', tmid, FY, 0.0, -1.0, 0.0, 0.14, [(-2.9, 6.3), (2.9, 6.3), (2.9, 7.3), (-2.9, 7.3)])
K.relief('trimW', tmid, FY, 0.0, -1.0, 0.14, 0.18, [(-2.5, 6.6), (2.5, 6.6), (2.5, 7.0), (-2.5, 7.0)])
for u in (-4.1, 0.0, 4.1):
    K.opening('trimW', tmid + u, FY, -0.05, 2.0, 3.3, 0.0, -1.0, 'round', 0.2)
    K.opening('door', tmid + u, FY, 0.0, 1.5, 3.0, 0.0, -1.0, 'round', 0.3)
    K.opening('trimW', tmid + u, FY, 3.85, 1.5, 2.2, 0.0, -1.0, 'round', 0.2)
    K.opening('glass', tmid + u, FY, 4.0, 1.1, 1.9, 0.0, -1.0, 'round', 0.28)
for k in range(5):
    y = ty0 + 1.6 + 2.2 * k
    K.opening('trimW', tx0, y, 2.0, 1.4, 2.9, -1.0, 0.0, 'rect', 0.2)
    K.opening('glass', tx0, y, 2.15, 1.0, 2.6, -1.0, 0.0, 'rect', 0.28)

# ------------------------------------------------------------------ the church: white wooden nave, the tower with its belfry and spire
cx0, cy0, cx1, cy1 = CHURCH
cmid = (cx0 + cx1) / 2
K.box('white', cx0, cy0, cx1, cy1, -0.2, 6.0)
K.band('trimD', [(cx0, cy0), (cx1, cy0), (cx1, cy1), (cx0, cy1)], -0.2, 0.5, 0.1)
K.prism_y('roofRY', cy0 - 0.3, cy1 + 0.4, [(cx0 - 0.4, 5.95), (cx1 + 0.4, 5.95), (cmid, 9.0)])
K.prism_y('white', cy0 - 0.05, cy0 + 0.3, [(cx0, 5.9), (cx1, 5.9), (cmid, 8.8)])
tw0, tw1, ty_0, ty_1 = cmid - 1.6, cmid + 1.6, cy0 - 3.2, cy0 + 0.2
tower_out = [(tw0, ty_0), (tw1, ty_0), (tw1, ty_1), (tw0, ty_1)]
K.box('white', tw0, ty_0, tw1, ty_1, -0.2, 11.0)
K.band('trimD', tower_out, -0.2, 0.5, 0.1)
K.band('trimW', tower_out, 5.9, 6.2, 0.15)
K.band('trimW', tower_out, 10.6, 11.0, 0.22)
K.box('white', tw0 + 0.2, ty_0 + 0.2, tw1 - 0.2, ty_1 - 0.2, 11.0, 13.6)
K.band('trimW', offset_outline(tower_out, -0.2), 13.4, 13.8, 0.3)
for ax, ay, bx, by, nx, ny in sides(offset_outline(tower_out, -0.2)):
    K.opening('shade', (ax + bx) / 2, (ay + by) / 2, 11.5, 1.2, 1.8, nx, ny, 'pointed', 0.3)
pipe('roofG', (cmid, ty_0 + 1.6, 13.8), (cmid, ty_0 + 1.6, 19.0), 2.4, 0.06, 4, math.pi / 4)
K.box('trimD', cmid - 0.06, ty_0 + 1.54, cmid + 0.06, ty_0 + 1.66, 18.8, 20.4)
K.box('trimD', cmid - 0.4, ty_0 + 1.54, cmid + 0.4, ty_0 + 1.66, 19.7, 19.84)
K.opening('trimW', cmid, ty_0, -0.05, 1.7, 3.0, 0.0, -1.0, 'pointed', 0.2)
K.opening('door', cmid, ty_0, 0.0, 1.3, 2.75, 0.0, -1.0, 'pointed', 0.3)
K.opening('trimW', cmid, ty_0, 4.35, 1.2, 2.1, 0.0, -1.0, 'pointed', 0.2)
K.opening('glass', cmid, ty_0, 4.5, 0.9, 1.8, 0.0, -1.0, 'pointed', 0.28)
K.opening('trimW', cmid, ty_0, 7.6, 1.0, 1.6, 0.0, -1.0, 'pointed', 0.2)
K.opening('shade', cmid, ty_0, 7.75, 0.7, 1.3, 0.0, -1.0, 'pointed', 0.28)
for k in range(5):
    y = cy0 + 2.0 + 2.7 * k
    K.opening('trimW', cx0, y, 1.85, 1.3, 2.75, -1.0, 0.0, 'pointed', 0.2)
    K.opening('glass', cx0, y, 2.0, 1.0, 2.45, -1.0, 0.0, 'pointed', 0.28)

# ------------------------------------------------------------------ the market, its veranda on the square, and the clock tower
mx0, my0, mx1, my1 = MARKET
K.box('ochre', mx0, my0, mx1, my1, -0.2, 5.2)
K.band('trimW', [(mx0, my0), (mx1, my0), (mx1, my1), (mx0, my1)], 4.85, 5.2, 0.2)
K.prism_y('roofGY', my0 - 0.4, my1 + 0.4, [(mx0 - 0.4, 5.15), (mx1 + 0.4, 5.15), ((mx0 + mx1) / 2, 7.6)])
K.prism_y('roofRY', my0, my1, [(14.4, 3.35), (mx0, 3.35), (mx0, 3.95), (14.4, 3.55)])
QX0, QY0, QX1, QY1 = 15.2, -29.55, 18.8, -25.95
for y in (-35.1, -32.6, -30.1, -23.5, -20.6):
    K.box('trimW', 14.62, y - 0.12, 14.88, y + 0.12, 0.0, 3.4)
for y in (-34.0, -31.4, -24.4, -21.8):
    K.opening('trimW', mx0, y, -0.05, 1.5, 2.65, -1.0, 0.0, 'rect', 0.18)
    K.opening('door', mx0, y, 0.0, 1.1, 2.4, -1.0, 0.0, 'rect', 0.26)
for x in (19.0, 23.0):
    K.opening('trimW', x, my0, 1.25, 1.4, 1.7, 0.0, -1.0, 'rect', 0.18)
    K.opening('glass', x, my0, 1.4, 1.1, 1.4, 0.0, -1.0, 'rect', 0.26)
K.opening('door', 21.0, my0, 0.0, 1.3, 2.5, 0.0, -1.0, 'rect', 0.26)
qout = [(QX0, QY0), (QX1, QY0), (QX1, QY1), (QX0, QY1)]
K.box('cream', QX0, QY0, QX1, QY1, -0.2, 12.0)
K.band('trimD', qout, -0.2, 0.5, 0.1)
for zb in (5.2, 8.6):
    K.band('trimW', qout, zb, zb + 0.3, 0.15)
K.band('trimW', qout, 11.6, 12.1, 0.3)
QCX, QCY = (QX0 + QX1) / 2, (QY0 + QY1) / 2
for ax, ay, bx, by, nx, ny in sides(qout):
    x, y = (ax + bx) / 2, (ay + by) / 2
    K.relief('trimD', x, y, nx, ny, -0.02, 0.08, [(1.3 * math.cos(2 * math.pi * k / 24), 10.1 + 1.3 * math.sin(2 * math.pi * k / 24)) for k in range(24)])
    K.relief('dial', x, y, nx, ny, 0.0, 0.13, [(1.1 * math.cos(2 * math.pi * k / 24), 10.1 + 1.1 * math.sin(2 * math.pi * k / 24)) for k in range(24)])
    for length, width, a in ((0.95, 0.07, 0.3), (0.65, 0.09, 4.4)):
        s_, c = math.sin(a), math.cos(a)
        K.relief('hands', x, y, nx, ny, 0.13, 0.19, [(-width * c, 10.1 + width * s_), (length * s_ - width * c, 10.1 + length * c + width * s_),
                                                      (length * s_ + width * c, 10.1 + length * c - width * s_), (width * c, 10.1 - width * s_)])
    K.opening('shade', x, y, 6.2, 0.8, 1.6, nx, ny, 'round', 0.26)
pipe('roofG', (QCX, QCY, 12.1), (QCX, QCY, 15.0), 2.9, 0.06, 4, math.pi / 4)
pipe('trimW', (QCX, QCY, 14.6), (QCX, QCY, 15.8), 0.12, 0.04, 8, 0.0)

# ------------------------------------------------------------------ the riveted iron swimming pool, empty, its diving stand and steps
px0, py0, px1, py1 = POOL
pout = [(px0, py0), (px1, py0), (px1, py1), (px0, py1)]
for x, y, x2, y2 in ((px0, py0, px1, py0 + 0.3), (px0, py1 - 0.3, px1, py1), (px0, py0, px0 + 0.3, py1), (px1 - 0.3, py0, px1, py1)):
    K.box('tank', x, y, x2, y2, -0.1, 1.8)
K.box('poolIn', px0 + 0.3, py0 + 0.3, px1 - 0.3, py1 - 0.3, -0.1, 0.25)
K.band('poolIn', offset_outline(pout, -0.3), 0.25, 1.72, -0.05)
for zb in (0.6, 1.2):
    K.band('tank', pout, zb, zb + 0.1, 0.05)
K.band('iron', pout, 1.72, 1.86, 0.1)
for k in range(1, 6):
    K.relief('tank', px0 + 2.0 * k, py0, 0.0, -1.0, 0.0, 0.06, [(-0.07, -0.1), (0.07, -0.1), (0.07, 1.8), (-0.07, 1.8)])
for k in range(1, 4):
    K.relief('tank', px0, py0 + 2.0 * k, -1.0, 0.0, 0.0, 0.06, [(-0.07, -0.1), (0.07, -0.1), (0.07, 1.8), (-0.07, 1.8)])
for x in (px0 - 2.3, px0 - 0.7):
    for y in (-28.8, -27.2):
        K.box('timberD', x - 0.12, y - 0.12, x + 0.12, y + 0.12, 0.0, 4.4)
K.box('timber', px0 - 2.5, -29.0, px0 - 0.5, -27.0, 4.4, 4.6)
K.box('timber', px0 - 0.6, -28.25, px0 + 2.8, -27.75, 4.5, 4.62)
for y in (-29.0, -27.0):
    K.box('iron', px0 - 2.5, y - 0.04, px0 - 0.5, y + 0.04, 4.6, 5.5)
strut('timberD', (px0 - 2.9, -28.5, 0.0), (px0 - 2.4, -28.5, 4.4), 0.12)
strut('timberD', (px0 - 2.9, -27.5, 0.0), (px0 - 2.4, -27.5, 4.4), 0.12)
for k in range(1, 8):
    z = 0.55 * k
    K.box('timberD', px0 - 2.9 + 0.5 * z / 4.4 - 0.05, -28.5, px0 - 2.9 + 0.5 * z / 4.4 + 0.05, -27.5, z - 0.04, z + 0.04)
K.side_prism('timberD', px1, -28.0, 1.0, 0.0, 1.4, [(0.0, 0.0), (2.4, 0.0), (2.4, 0.3), (1.8, 0.3), (1.8, 0.75), (1.2, 0.75), (1.2, 1.2), (0.6, 1.2), (0.6, 1.8), (0.0, 1.8)])

# ------------------------------------------------------------------ rows of workers' houses behind their parapets
WALLS = ('cream', 'ochre', 'blue', 'green', 'white', 'sand')


def houses(a, b, depth, axis, seed):
    """A row of workers' houses, their fronts on the street from a to b, each its own width, height and
    faded colour: a door and a window in frames, a parapet hiding the corrugated roof sloping down behind,
    here and there a chimney."""
    rr = random.Random(seed)
    (ax, ay), (bx, by) = a, b
    length = math.hypot(bx - ax, by - ay)
    tx, ty = (bx - ax) / length, (by - ay) / length
    nx, ny = ty, -tx
    for p in (a, b, (ax - nx * depth, ay - ny * depth), (bx - nx * depth, by - ny * depth)):
        assert PL.r(*p) < PL.reach - 1.5
    u = 0.0
    while u < length - 2.5:
        w = min(rr.uniform(4.2, 6.0), length - u)
        c0x, c0y, c1x, c1y = ax + tx * u, ay + ty * u, ax + tx * (u + w), ay + ty * (u + w)
        mx, my = ax + tx * (u + w / 2), ay + ty * (u + w / 2)
        h = rr.uniform(3.2, 3.9)
        colour = rr.choice(WALLS)
        K.solid(colour, [(c0x, c0y), (c1x, c1y), (c1x - nx * depth, c1y - ny * depth), (c0x - nx * depth, c0y - ny * depth)], -0.2, h)
        K.relief(colour, mx, my, nx, ny, -0.05, 0.2, [(-w / 2, h - 0.1), (w / 2, h - 0.1), (w / 2, h + 0.55), (-w / 2, h + 0.55)])
        K.relief('trimW', mx, my, nx, ny, -0.05, 0.3, [(-w / 2, h + 0.55), (w / 2, h + 0.55), (w / 2, h + 0.7), (-w / 2, h + 0.7)])
        K.relief('trimD', mx, my, nx, ny, -0.05, 0.14, [(-w / 2, -0.2), (w / 2, -0.2), (w / 2, 0.45), (-w / 2, 0.45)])
        K.side_prism(rr.choice(('roofG', 'roofR')) + axis, mx, my, nx, ny, w + 0.1, [(0.0, h + 0.3), (0.0, h + 0.45), (-depth - 0.5, h - 0.25), (-depth - 0.5, h - 0.4)])
        du = rr.uniform(-0.3, -0.12) * w
        K.opening('trimW', mx + tx * du, my + ty * du, -0.05, 1.3, 2.45, nx, ny, 'rect', 0.16)
        K.opening('door', mx + tx * du, my + ty * du, 0.0, 1.0, 2.3, nx, ny, 'rect', 0.24)
        wu = rr.uniform(0.15, 0.3) * w
        K.opening('trimW', mx + tx * wu, my + ty * wu, 0.85, 1.35, 1.55, nx, ny, 'rect', 0.16)
        K.opening('glass', mx + tx * wu, my + ty * wu, 1.0, 1.0, 1.25, nx, ny, 'rect', 0.24)
        if rr.random() < 0.45:
            K.chimney(mx - nx * depth * 0.6 + tx * w * 0.3, my - ny * depth * 0.6 + ty * w * 0.3, h - 0.5, 1.6, 0.6, colour, 'trimW')
        u += w


for a, b, depth, axis, seed in ROWS:
    houses(a, b, depth, axis, seed)

# ------------------------------------------------------------------ what lies about: fallen sheets, drums, timber
drr = random.Random(77)


def free(x, y, pad):
    return (PL.r(x, y) < PL.reach - 3.0 and heap(x, y) < 0.05 and min(rect_gap(rc, x, y, pad) for rc in FOOT) > 0.0
            and min(rect_gap(rc, x, y, 0.5) for rc in STREETS) > 0.0)


laid = 0
while laid < 24:
    x, y = drr.uniform(-44.0, 44.0), drr.uniform(-44.0, 44.0)
    if not free(x, y, 1.2):
        continue
    a = drr.uniform(0.0, math.pi)
    t, s_ = Vector((math.cos(a), math.sin(a), 0.0)), Vector((-math.sin(a), math.cos(a), 0.0))
    p = Vector((x, y, 0.06))
    lift = Vector((0.0, 0.0, drr.uniform(0.0, 0.5)))
    sheet(drr.choice(TONE_BAG), p, p + t * 0.9, p + s_ * 2.3 + lift, p + t * 0.9 + s_ * 2.3 + lift, Vector((0.0, 0.0, 1.0)), 0.0)
    laid += 1
laid = 0
while laid < 16:
    x, y = drr.uniform(-44.0, 44.0), drr.uniform(-44.0, 44.0)
    if not free(x, y, 0.8):
        continue
    if drr.random() < 0.35:
        a = drr.uniform(0.0, math.pi)
        pipe('drum', (x, y, 0.3), (x + 0.9 * math.cos(a), y + 0.9 * math.sin(a), 0.3), 0.3, 0.3, 14, 0.0)
    else:
        pipe('drum', (x, y, 0.0), (x, y, 0.9), 0.3, 0.3, 14, 0.0)
    laid += 1
laid = 0
while laid < 8:
    x, y = drr.uniform(-44.0, 44.0), drr.uniform(-44.0, 44.0)
    if not free(x, y, 1.8):
        continue
    a = drr.uniform(0.0, math.pi)
    for k in range(drr.randint(3, 5)):
        K.turned_box('timberD', x + drr.uniform(-0.2, 0.2), y + drr.uniform(-0.2, 0.2), 3.2, 0.28, 0.13 * k, 0.13 * k + 0.13, a + drr.uniform(-0.12, 0.12))
    laid += 1

# ------------------------------------------------------------------ visitors
spots = []
prr = random.Random(5406)
for region, count in (((-3.0, -39.0, 13.0, -27.0), 14), ((-36.0, -23.0, -15.0, -20.0), 5), ((17.0, -1.0, 23.0, 9.0), 5),
                      ((-32.0, 8.0, -26.0, 11.0), 4), ((-15.0, -7.4, -3.0, -6.6), 4), ((15.2, -35.0, 16.4, -31.0), 3), ((-28.0, -23.4, -18.0, -22.8), 3)):
    x0, y0, x1, y1 = region
    placed = 0
    while placed < count:
        x, y = prr.uniform(x0, x1), prr.uniform(y0, y1)
        if math.hypot(x - BX, y - BY) < 3.8:
            continue
        spots.append((x, y))
        placed += 1
K.people(spots, PL.people_scale(exaggerate=1.5), seed=5405)

# ------------------------------------------------------------------ finish
MATS = {'sheetA': 'hbSheetA', 'sheetB': 'hbSheetB', 'sheetC': 'hbSheetC', 'sheetD': 'hbSheetD', 'roofGX': 'hbRoofGX', 'roofGY': 'hbRoofGY',
        'roofRX': 'hbRoofRX', 'roofRY': 'hbRoofRY', 'roofG': 'hbSheetC', 'timber': 'hbTimber', 'timberD': 'hbTimberD', 'shade': 'hbShade',
        'tank': 'hbTank', 'chim': 'hbChim', 'iron': 'hbIron', 'wire': 'hbWire', 'brine': 'hbBrine', 'load': 'hbLoad', 'rail': 'hbRail',
        'concrete': 'hbConcrete', 'wagon': 'hbTank', 'cream': 'hbCream', 'ochre': 'hbOchre', 'blue': 'hbBlue', 'green': 'hbGreen',
        'white': 'hbWhite', 'sand': 'hbSand', 'trimW': 'hbTrimW', 'trimD': 'hbTrimD', 'door': 'hbDoor', 'glass': 'hbGlass', 'dial': 'hbDial',
        'hands': 'hbHands', 'poolIn': 'hbPoolIn', 'leaf': 'hbLeaf', 'bark': 'hbBark', 'lampGlass': 'hbLamp', 'drum': 'hbSheetB'}
for key, bm in ROUND.items():
    ob = finish(f'hbRound{key}', bm, M[MATS[key]], smooth_all=True)
    ob.data.set_sharp_from_angle(angle=math.radians(40.0))
K.build({role: M[name] for role, name in MATS.items()}, name='hb')
R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in [ground] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('humberstone')
