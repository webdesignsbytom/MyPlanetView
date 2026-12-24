# Prague Castle in the high-quality look (hq.py, parts.py), seen from the south as from the river, laid out
# in metres and drawn closer together than it stands. The castle's hill rises from the Lesser Town to its
# long plateau. Along the brow the palace front runs over its parapet wall: a grey ground storey of arched
# windows, the piano nobile under alternating pediments and cornices, the storeys above, its pavilions
# standing forward with their giant pilasters, the middle one under a pediment and an arched gate, the
# tiled hipped roofs with dormers; beside it the Old Royal Palace, the great Renaissance windows of the
# Vladislav Hall, under its steep roof. Behind them St Vitus in blackened sandstone: the nave, aisles and
# choir in tracery windows, buttress piers and pinnacles, flying buttresses, two tiers of them round the
# choir; the twin west spires with their ribs and gablets, the rose window and portal between them; the
# south transept's Golden Gate, its three-arched porch and the gold mosaic over it; the Great South Tower
# with its gilded grille, its two clocks, its corner turrets and gallery, and its green copper helm, a
# bell, an open lantern and an onion under the spike. Across the courtyard the obelisk; St George's
# Basilica with its red front and its twin white Romanesque towers; Golden Lane's little coloured houses
# against the wall and the Daliborka tower at its end. Below, the gardens on the slope with their paths
# and groups of trees, the St Wenceslas vineyard on rows following the hill's contours, woods round the
# hill, and at its foot the Lesser Town's roofs and St Nicholas with its green dome and tower; people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P prague-castle.py -- prague-castle-1024.png 1024 prague-castle.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mnoise

setup(base=False)
PL = Plan(0.0136, origin=(0.0, -6.0))
S = PL.S
H = 18.0                                                          # the plateau above the Lesser Town


class Raised(Plan):
    """The plan on the castle's plateau, H metres up."""

    def p(self, x, y, z=0.0):
        return Plan.p(self, x, y, z + H)


PR = Raised(0.0136, origin=(0.0, -6.0))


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


M['pcStone'] = cavity(weathered('pcStone', '#958f84', ((6.0, 1.0, 0.45, 0.6, '#827c72'), (5.0, 2.0, 0.5, 0.64, '#a59e91'), (8.0, 3.0, 0.52, 0.66, '#8b8c84')),
                                '#6a645d', 0.85), 0.9 * S, 0.5)
M['pcTrim'] = weathered('pcTrim', '#948e84', ((5.0, 4.0, 0.46, 0.62, '#857f75'),), '#6a655e', 0.8)
M['pcShade'] = material('pcShade', '#2c2926', 0.9)
M['pcGlass'] = material('pcGlass', '#3a4552', 0.25, vary='#45505e', vary_scale=1.0 / (3.0 * S))
M['pcRose'] = material('pcRose', '#3e5784', 0.25, vary='#4f4a7c', vary_scale=1.0 / (2.0 * S))
M['pcDoor'] = material('pcDoor', '#4f3a2b', 0.7)
M['pcRoof'] = soft('pcRoof', '#3f4649', ((6.0, 5.0, 0.48, 0.64, '#363c3f'),), 0.55)
M['pcCopper'] = soft('pcCopper', '#6f9f88', ((3.0, 6.0, 0.46, 0.62, '#5f8d78'), (4.0, 7.0, 0.52, 0.66, '#82b09a')), 0.5)
M['pcGold'] = material('pcGold', '#d6a648', 0.3, metallic=0.85)
M['pcDial'] = material('pcDial', '#2f3b47', 0.5)
M['pcMosaic'] = soft('pcMosaic', '#d2a44c', ((1.2, 8.0, 0.5, 0.6, '#3d5a86'), (1.0, 9.0, 0.55, 0.64, '#6f8a5c'), (0.9, 10.0, 0.58, 0.66, '#8a5a3e')), 0.35)
M['pcPalace'] = cavity(material('pcPalace', '#ece2c8', 0.75, vary='#e3d7ba', vary_scale=1.0 / (4.0 * S)), 0.5 * S, 0.6)
M['pcPalTrim'] = material('pcPalTrim', '#f7f3e8', 0.6)
M['pcRustic'] = material('pcRustic', '#c8c0b0', 0.8, vary='#bdb4a3', vary_scale=1.0 / (3.0 * S))
M['pcOchre'] = cavity(material('pcOchre', '#d9cba7', 0.8, vary='#cdbe98', vary_scale=1.0 / (4.0 * S)), 0.5 * S, 0.6)
M['pcTileP'] = soft('pcTileP', '#ad6342', ((5.0, 11.0, 0.47, 0.62, '#9c583b'), (4.0, 12.0, 0.52, 0.66, '#b97452')), 0.75)
M['pcTileD'] = soft('pcTileD', '#8a5844', ((5.0, 13.0, 0.47, 0.62, '#7a4e3c'),), 0.75)
M['pcGeorge'] = cavity(material('pcGeorge', '#c0673f', 0.75, vary='#b45e3a', vary_scale=1.0 / (3.0 * S)), 0.5 * S, 0.6)
M['pcWhite'] = cavity(material('pcWhite', '#eee8db', 0.8, vary='#e3dccd', vary_scale=1.0 / (3.0 * S)), 0.5 * S, 0.6)
M['pcSlate'] = soft('pcSlate', '#55595c', ((4.0, 14.0, 0.48, 0.64, '#4b4f52'),), 0.6)
M['pcWall'] = weathered('pcWall', '#a39a88', ((6.0, 15.0, 0.46, 0.62, '#928a79'), (5.0, 16.0, 0.52, 0.66, '#b1a895')), '#7a7266', 0.9)
M['pcTimber'] = material('pcTimber', '#5a4434', 0.8)
for key, base, vary in (('gYellow', '#e8c96a', '#dcbc5e'), ('gBlue', '#8fb2c9', '#82a5bc'), ('gGreen', '#9fbf86', '#92b279'), ('gOchre', '#d9a560', '#cc9853'),
                        ('gCream', '#efe3c4', '#e4d7b6'), ('gOrange', '#d98b5f', '#cc7e52'), ('wCream', '#ece0c3', '#e1d4b5'), ('wYellow', '#ead69c', '#dfca8e'),
                        ('wGreen', '#c6d0ac', '#bac4a0'), ('wBlue', '#c3cdd1', '#b6c0c4'), ('wWhite', '#f1ece2', '#e6e0d4'), ('wOchre', '#dcbd88', '#d0b07b')):
    M['pc' + key] = cavity(material('pc' + key, base, 0.85, vary=vary, vary_scale=1.0 / (3.0 * S)), 0.5 * S, 0.6)
M['pcTileA'] = soft('pcTileA', '#b3683f', ((4.0, 17.0, 0.47, 0.62, '#a45f3a'),), 0.8)
M['pcTileB'] = soft('pcTileB', '#a1593a', ((4.0, 18.0, 0.47, 0.62, '#935236'),), 0.8)
M['pcTileC'] = soft('pcTileC', '#8f877c', ((4.0, 19.0, 0.47, 0.62, '#837b70'),), 0.7)
M['pcLeafA'] = material('pcLeafA', '#4f7a36', 0.85, vary='#45702f', vary_scale=1.0 / (3.0 * S))
M['pcLeafB'] = material('pcLeafB', '#668a3e', 0.85, vary='#5b7f37', vary_scale=1.0 / (3.0 * S))
M['pcLeafC'] = material('pcLeafC', '#3f6a36', 0.85, vary='#37602f', vary_scale=1.0 / (3.0 * S))
M['pcBark'] = material('pcBark', '#5d4b3c', 0.9)
M['pcGrass'] = soft('pcGrass', '#79994b', ((10.0, 21.0, 0.45, 0.6, '#6b8b42'), (8.0, 22.0, 0.52, 0.66, '#87a556')), 0.9)
M['pcPave'] = soft('pcPave', '#b4ac9f', ((6.0, 23.0, 0.46, 0.62, '#a8a093'), (5.0, 24.0, 0.52, 0.66, '#c0b8ab')), 0.85)
M['pcCobble'] = soft('pcCobble', '#8f877c', ((5.0, 25.0, 0.46, 0.62, '#857d72'),), 0.85)
M['pcSoil'] = soft('pcSoil', '#7a6a4c', ((5.0, 26.0, 0.46, 0.62, '#706146'),), 0.95)
M['pcVine'] = soft('pcVine', '#4c6e2e', ((4.0, 27.0, 0.46, 0.62, '#43642a'),), 0.85)
M['pcGravel'] = soft('pcGravel', '#cbbfa6', ((4.0, 28.0, 0.46, 0.62, '#bfb39a'),), 0.9)

# ------------------------------------------------------------------ the hill
PLAT = (-80.0, -10.0, 72.0, 46.0)
VINE = (36.0, -48.0, 100.0, -11.0)
PATHS = (((-66.0, -11.0), (-30.0, -20.0), (-62.0, -31.0), (-24.0, -44.0)), ((-6.0, -11.0), (30.0, -22.0), (-2.0, -33.0), (26.0, -45.0)))
ROW = 1.4                                                         # the vineyard's rows climb a row every ROW metres


def rect_gap(rc, X, Y):
    x0, y0, x1, y1 = rc
    return math.hypot(max(x0 - X, 0.0, X - x1), max(y0 - Y, 0.0, Y - y1))


def hill(X, Y):
    """The hill without its vine rows: the plateau, dropping 5 m behind its walls, then its slopes
    wandering a little, coming down to the Lesser Town and to the base's edge."""
    d = rect_gap(PLAT, X, Y)
    d += 4.0 * mnoise.noise(Vector((X / 25.0, Y / 25.0, 0.5))) * sst(0.0, 6.0, d)
    return (H - 5.0 * sst(0.0, 1.0, d) - (H - 5.0) * sst(0.0, 34.0, d)) * sst(PL.reach - 0.5, PL.reach - 8.0, PL.r(X, Y))


def in_vineyard(X, Y, h):
    x0, y0, x1, y1 = VINE
    return x0 < X < x1 and y0 < Y < y1 and 0.8 < h < H - 0.8


def vine_row(h):
    return ((math.cos(2 * math.pi * h / ROW) + 1.0) / 2.0) ** 3


def on_path(X, Y):
    for line in PATHS:
        for k in range(len(line) - 1):
            (ax, ay), (bx, by) = line[k], line[k + 1]
            dx, dy = bx - ax, by - ay
            t = min(1.0, max(0.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
            if math.hypot(X - ax - dx * t, Y - ay - dy * t) < 1.3:
                return True
    return False


def level(x, y):
    X, Y = x / S + PL.ox, y / S + PL.oy
    h = hill(X, Y)
    if in_vineyard(X, Y, h):
        h += 0.35 * vine_row(h)
    return h * S


def pick(z, nz, x, y):
    X, Y = x / S + PL.ox, y / S + PL.oy
    h = hill(X, Y)
    if in_vineyard(X, Y, h):
        if vine_row(h) > 0.45:
            return 4
        return 3
    if h > H - 0.25:
        return 1
    if h < 0.25 and Y < -40.0 and X > -90.0:
        return 2
    if on_path(X, Y):
        return 5
    return 0


ground_tile(level, [M['pcGrass'], M['pcPave'], M['pcCobble'], M['pcSoil'], M['pcVine'], M['pcGravel']], pick, rings=300, segs=900)
KC, KT = Kit(PR), Kit(PL)                                         # the castle on its plateau, the town at the hill's foot
ROUND = {}


def pipe(key, a, b, r0, r1, segs, phase):
    """On the plateau, a closed tube from metre point a to b, its radius r0 at a and r1 at b, with `segs`
    sides turned by `phase` radians (a pyramid when r1 is small)."""
    bm = ROUND.setdefault(key, bmesh.new())
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)
    lo = [bm.verts.new(PR.p(*(a + (u * math.cos(phase + 2 * math.pi * k / segs) + v * math.sin(phase + 2 * math.pi * k / segs)) * r0))) for k in range(segs)]
    hi = [bm.verts.new(PR.p(*(b + (u * math.cos(phase + 2 * math.pi * k / segs) + v * math.sin(phase + 2 * math.pi * k / segs)) * r1))) for k in range(segs)]
    for k in range(segs):
        j = (k + 1) % segs
        bm.faces.new((lo[k], lo[j], hi[j], hi[k]))
    bm.faces.new(list(reversed(lo)))
    bm.faces.new(hi)


def turned(key, plan, x, y, z, prof, segs):
    """A smooth solid turned about (x, y) from (radius, height) pairs in metres, bottom to top; a radius
    of 0 closes it to a point."""
    bm = ROUND.setdefault(key, bmesh.new())
    rings = []
    for r, h in prof:
        if r == 0.0:
            rings.append([bm.verts.new(plan.p(x, y, z + h))])
        else:
            rings.append([bm.verts.new(plan.p(x + r * math.cos(2 * math.pi * k / segs), y + r * math.sin(2 * math.pi * k / segs), z + h)) for k in range(segs)])
    for i in range(len(rings) - 1):
        lo, hi = rings[i], rings[i + 1]
        for k in range(segs):
            j = (k + 1) % segs
            if len(hi) == 1:
                bm.faces.new((lo[k], lo[j], hi[0]))
            else:
                bm.faces.new((lo[k], lo[j], hi[j], hi[k]))
    bm.faces.new(list(reversed(rings[0])))
    if len(rings[-1]) > 1:
        bm.faces.new(rings[-1])


def strut(role, a, b, t):
    """On the plateau, a square bar t metres thick from metre point a to b."""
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


def grille(K, x, y, nx, ny, half, z0, z1, step, role):
    """A gilt lattice of crossing bars on a wall, in the rectangle |u| <= half, z0..z1."""
    tall = z1 - z0
    for k in range(int((2 * half + tall) / step) + 1):
        c = -half - tall + step * k
        ta, tb = max(0.0, -half - c), min(tall, half - c)
        if ta < tb:
            for side in (1.0, -1.0):
                ua, ub = side * (c + ta), side * (c + tb)
                K.relief(role, x, y, nx, ny, 0.2, 0.32, [(ua - 0.09, z0 + ta), (ua + 0.09, z0 + ta), (ub + 0.09, z0 + tb), (ub - 0.09, z0 + tb)])


def dial(K, x, y, nx, ny, z, r, hands):
    """A clock on a wall: its gilt ring, its face and its two gilt hands at the given angles."""
    ring = [(r * math.cos(2 * math.pi * k / 24), z + r * math.sin(2 * math.pi * k / 24)) for k in range(24)]
    K.relief('gold', x, y, nx, ny, -0.05, 0.12, [(u * 1.15, z + (v - z) * 1.15) for u, v in ring])
    K.relief('dial', x, y, nx, ny, 0.0, 0.18, ring)
    for length, a in hands:
        s_, c = math.sin(a), math.cos(a)
        K.relief('gold', x, y, nx, ny, 0.18, 0.24, [(-0.12 * c, z + 0.12 * s_), (length * s_ - 0.12 * c, z + length * c + 0.12 * s_),
                                                     (length * s_ + 0.12 * c, z + length * c - 0.12 * s_), (0.12 * c, z - 0.12 * s_)])


# ------------------------------------------------------------------ the parapet wall along the brow, the courtyards' obelisk
for x0, y0, x1, y1 in ((-80.9, -10.9, 72.9, -9.7), (-80.9, -10.9, -79.7, 46.9), (71.7, -10.9, 72.9, 46.9), (-80.9, 45.7, 72.9, 46.9)):
    KC.box('wall', x0, y0, x1, y1, -7.0, 1.3)
pipe('stone', (14.0, -3.0, 0.0), (14.0, -3.0, 1.2), 1.6, 1.6, 4, math.pi / 4)
pipe('trim', (14.0, -3.0, 1.2), (14.0, -3.0, 15.0), 0.85, 0.6, 4, math.pi / 4)
pipe('trim', (14.0, -3.0, 15.0), (14.0, -3.0, 16.4), 0.6, 0.03, 4, math.pi / 4)

# ------------------------------------------------------------------ the palace front along the brow, west of the third courtyard
PX0, PX1, PF, PB = -78.0, -22.0, -8.0, 4.0
PAVILIONS = ((-78.0, -69.0), (-55.0, -42.0), (-31.0, -22.0))
GATE = -48.5
KC.box('palace', PX0 + 0.3, PF, PX1, PB, -0.2, 17.0)                # the west pavilion alone makes the west face
KC.relief('rustic', PX0, PF, 0.0, -1.0, -0.05, 0.15, [(0.0, -0.2), (PX1 - PX0, -0.2), (PX1 - PX0, 5.0), (0.0, 5.0)])
for z0, z1, out in ((4.8, 5.2, 0.3), (9.3, 9.6, 0.2), (16.6, 17.4, 0.55)):
    KC.relief('palTrim', PX0, PF, 0.0, -1.0, -0.05, out, [(-0.2, z0), (PX1 - PX0 + 0.2, z0), (PX1 - PX0 + 0.2, z1), (-0.2, z1)])
for x0, x1 in PAVILIONS:
    KC.box('palace', x0, PF - 1.2, x1, PB, -0.2, 19.6)
    KC.relief('rustic', x0, PF - 1.2, 0.0, -1.0, -0.05, 0.18, [(0.0, -0.2), (x1 - x0, -0.2), (x1 - x0, 5.0), (0.0, 5.0)])
    KC.relief('palTrim', x0, PF - 1.2, 0.0, -1.0, -0.05, 0.5, [(-0.2, 19.0), (x1 - x0 + 0.2, 19.0), (x1 - x0 + 0.2, 19.8), (-0.2, 19.8)])
    KC.pilasters(x0 + 0.5, PF - 1.2, x1 - 0.5, PF - 1.2, max(2, round((x1 - x0) / 3.6)), 5.2, 17.0, w=0.8, out=0.3, role='palTrim')
    KC.hip('tileP', x0, PF - 1.2, x1, PB, 19.8, 6.5, over=0.5)
KC.pediment(-55.0, PF - 1.2, -42.0, PF - 1.2, 19.8, 3.2, out=0.6, role='palTrim', fill='palace')
KC.opening('palTrim', GATE, PF - 1.2, 0.0, 4.6, 5.6, 0.0, -1.0, 'round', 0.3)
KC.opening('shade', GATE, PF - 1.2, 0.0, 3.6, 5.0, 0.0, -1.0, 'round', 0.4)
wings = ((-69.0, -55.0), (-42.0, -31.0))
for x0, x1 in wings:
    KC.hip('tileP', x0 - 0.3, PF, x1 + 0.3, PB, 17.3, 6.0, over=0.5)
bays = []
for x0, x1 in PAVILIONS + wings:
    n = round((x1 - x0) / 3.6)
    face = PF
    if (x0, x1) in PAVILIONS:
        face = PF - 1.2
    for k in range(n):
        bays.append((x0 + (x1 - x0) * (k + 0.5) / n, face, (x0, x1) in PAVILIONS))
for k, (x, face, pav) in enumerate(bays):
    if pav and abs(x - GATE) < 3.0:
        continue
    KC.opening('palTrim', x, face, 1.0, 1.8, 3.0, 0.0, -1.0, 'round', 0.2)
    KC.opening('glass', x, face, 1.15, 1.35, 2.6, 0.0, -1.0, 'round', 0.3)
    hood = 'cornice'
    if k % 2:
        hood = 'pediment'
    KC.window(x, face, 5.8, 1.4, 2.8, 0.0, -1.0, 'rect', frame='palTrim', glass='glass', sill=True, hood=hood, bars=True, depth=0.24)
    KC.window(x, face, 10.2, 1.3, 2.3, 0.0, -1.0, 'rect', frame='palTrim', glass='glass', sill=True, bars=True, depth=0.24)
    KC.window(x, face, 14.3, 1.2, 1.4, 0.0, -1.0, 'rect', frame='palTrim', glass='glass', sill=False, bars=False, depth=0.24)
    if pav:
        KC.window(x, face, 17.6, 1.0, 1.0, 0.0, -1.0, 'rect', frame='palTrim', glass='glass', sill=False, bars=False, depth=0.22)
    elif k % 3 == 1:
        KC.dormer(x, PF + 1.7, 18.4, 1.3, 1.5, 0.0, -1.0, wall='palTrim', roof='tileP', glass='glass', out=0.9)
for x in (-65.0, -59.0, -38.0):
    KC.chimney(x, PB - 2.5, 17.0, 8.2, 1.0, 'palace', 'palTrim')
# the palace's west end, seen across the slope: its rusticated base, bands and three bays of windows
KC.relief('rustic', PX0, PB, -1.0, 0.0, -0.05, 0.18, [(0.0, -0.2), (PB - PF + 1.2, -0.2), (PB - PF + 1.2, 5.0), (0.0, 5.0)])
KC.relief('palTrim', PX0, PB, -1.0, 0.0, -0.05, 0.5, [(-0.2, 19.0), (PB - PF + 1.4, 19.0), (PB - PF + 1.4, 19.8), (-0.2, 19.8)])
for y in (-6.6, -2.6, 1.4):
    KC.opening('palTrim', PX0, y, 1.0, 1.8, 3.0, -1.0, 0.0, 'round', 0.2)
    KC.opening('glass', PX0, y, 1.15, 1.35, 2.6, -1.0, 0.0, 'round', 0.3)
    KC.window(PX0, y, 5.8, 1.4, 2.8, -1.0, 0.0, 'rect', frame='palTrim', glass='glass', sill=True, hood='cornice', bars=True, depth=0.24)
    KC.window(PX0, y, 10.2, 1.3, 2.3, -1.0, 0.0, 'rect', frame='palTrim', glass='glass', sill=True, bars=True, depth=0.24)
    KC.window(PX0, y, 14.3, 1.2, 1.4, -1.0, 0.0, 'rect', frame='palTrim', glass='glass', sill=False, bars=False, depth=0.24)
    KC.window(PX0, y, 17.6, 1.0, 1.0, -1.0, 0.0, 'rect', frame='palTrim', glass='glass', sill=False, bars=False, depth=0.22)

# the Old Royal Palace: the Vladislav Hall's great windows under its steep roof
OX0, OX1, OF, OB = 24.0, 48.0, -8.0, 10.0
KC.box('ochre', OX0, OF, OX1, OB, -0.2, 22.0)
gabled(KC, 'ochre', 'tileD', OX0, OX1, OF, OB, 22.0, 11.5, 0.6)
KC.window(OX0, (OF + OB) / 2, 25.0, 1.4, 2.6, -1.0, 0.0, 'round', frame='palTrim', glass='glass', sill=True, bars=False, depth=0.26)
for y in (-4.0, 1.0, 6.0):
    KC.window(OX0, y, 6.6, 1.1, 1.9, -1.0, 0.0, 'rect', frame='palTrim', glass='glass', sill=True, bars=True, depth=0.24)
    KC.window(OX0, y, 13.0, 1.6, 3.2, -1.0, 0.0, 'rect', frame='palTrim', glass='glass', sill=True, bars=True, depth=0.24)
KC.relief('palTrim', OX0, OF, 0.0, -1.0, -0.05, 0.3, [(-0.2, 21.4), (OX1 - OX0 + 0.2, 21.4), (OX1 - OX0 + 0.2, 22.1), (-0.2, 22.1)])
KC.relief('rustic', OX0, OF, 0.0, -1.0, -0.05, 0.25, [(0.0, 10.6), (OX1 - OX0, 10.6), (OX1 - OX0, 11.2), (0.0, 11.2)])
for x in (28.0, 32.6, 37.2, 41.8, 46.4):
    KC.opening('palTrim', x, OF, 12.2, 3.2, 6.6, 0.0, -1.0, 'rect', 0.26)
    KC.opening('glass', x, OF, 12.5, 2.6, 6.0, 0.0, -1.0, 'rect', 0.34)
    KC.opening('palTrim', x, OF, 12.5, 0.25, 6.0, 0.0, -1.0, 'rect', 0.44)
    KC.opening('palTrim', x, OF, 16.0, 2.6, 0.25, 0.0, -1.0, 'rect', 0.44)
for x in (27.0, 31.4, 39.6, 43.8):
    KC.window(x, OF, 2.4, 1.0, 1.6, 0.0, -1.0, 'rect', frame='palTrim', glass='glass', sill=True, bars=True, depth=0.24)
    KC.window(x, OF, 6.6, 1.1, 1.9, 0.0, -1.0, 'rect', frame='palTrim', glass='glass', sill=True, bars=True, depth=0.24)
for x in (25.0, 34.9, 47.5):
    KC.buttress(x, OF, 0.0, -1.0, 1.4, 1.6, 10.0, steps=2, role='wall')
for x in (30.0, 42.0):
    KC.dormer(x, OF + 2.0, 24.0, 1.6, 1.8, 0.0, -1.0, wall='ochre', roof='tileD', glass='glass', out=1.0)

# ------------------------------------------------------------------ St Vitus: the nave, aisles and choir, their buttresses and flying buttresses
NA, NB, AS, AN = 23.0, 35.0, 16.0, 42.0                           # nave walls, aisle walls (south, north)
for x0, x1 in ((-46.0, 3.0), (3.0, 40.0)):
    KC.prism_x('roof', x0, x1, [(NA - 0.6, 32.9), (NB + 0.6, 32.9), ((NA + NB) / 2, 48.0)])
KC.prism_x('stone', -47.0, -46.0, [(NA - 0.3, 32.9), (NB + 0.3, 32.9), ((NA + NB) / 2, 47.4)])
for x0, x1 in ((-46.0, -4.0), (10.0, 40.0)):
    KC.box('stone', x0, NA, x1, NB, -0.2, 33.0)
    KC.box('stone', x0, AS, x1, NA, -0.2, 14.0)
    KC.box('stone', x0, NB, x1, AN, -0.2, 14.0)
    KC.prism_x('roof', x0, x1, [(AS - 0.6, 13.9), (NA, 13.9), (NA, 20.2)])
    KC.prism_x('roof', x0, x1, [(NB, 13.9), (AN + 0.6, 13.9), (NB, 20.2)])
    KC.parapet([(x0, NA - 0.2), (x1, NA - 0.2)], 33.0, h=1.0, spacing=1.2, role='trim')
NAVE_BAYS = [-43.0 + 6.4 * k for k in range(7)]
CHOIR_BAYS = [12.5 + 6.2 * k for k in range(5)]
for y, ny, wy in ((AS, -1.0, NA), (AN, 1.0, NB)):
    for x in NAVE_BAYS + CHOIR_BAYS:
        if ny < 0 and -21.0 < x < -7.0:
            continue
        top = 20.0
        if x > 10.0:
            top = 26.0
        KC.buttress(x, y, 0.0, ny, 1.8, 2.6, 14.0, steps=2, role='stone')
        KC.box('stone', x - 0.9, y, x + 0.9, y + 2.0 * ny, 13.8, top)
        KC.pinnacle(x, y + 1.0 * ny, top, 6.5, 1.5, 'stone', 'trim')
        KC.flying_buttress(x, y + 0.6 * ny, 19.4, x, wy + 0.2 * ny, 27.0, w=0.9, thick=1.0, drop=3.5, role='stone')
        if x > 10.0:
            KC.flying_buttress(x, y + 0.6 * ny, 25.4, x, wy + 0.2 * ny, 31.2, w=0.8, thick=0.9, drop=2.5, role='stone')
for k in range(len(NAVE_BAYS) - 1):
    x = NAVE_BAYS[k] + 3.2
    if -22.0 < x < -6.0:
        continue
    KC.gothic_window(x, AS, 3.0, 3.6, 8.5, 0.0, -1.0, lights=3, frame='trim', glass='glass')
    KC.gothic_window(x, NA, 20.8, 4.2, 10.2, 0.0, -1.0, lights=3, frame='trim', glass='glass')
for k in range(len(CHOIR_BAYS) - 1):
    x = CHOIR_BAYS[k] + 3.1
    KC.gothic_window(x, NA, 20.8, 4.2, 10.6, 0.0, -1.0, lights=3, frame='trim', glass='glass')
    KC.box('stone', x - 2.4, AS - 4.0, x + 2.4, AS, -0.2, 10.0)
    KC.prism_x('roof', x - 2.6, x + 2.6, [(AS - 4.4, 9.9), (AS, 9.9), (AS, 13.6)])
    KC.gothic_window(x, AS - 4.0, 2.4, 2.6, 6.0, 0.0, -1.0, lights=2, frame='trim', glass='glass')
# the apse and the ambulatory round it
APSE = [(40.0 + 6.0 * math.cos(math.pi * (k / 4 - 0.5)), 29.0 + 6.0 * math.sin(math.pi * (k / 4 - 0.5))) for k in range(5)]
AMB = [(40.0 + 13.0 * math.cos(math.pi * (k / 4 - 0.5)), 29.0 + 13.0 * math.sin(math.pi * (k / 4 - 0.5))) for k in range(5)]
KC.solid('stone', APSE, -0.2, 33.0)
KC.polygon_roof('roof', [(40.0 + 6.6 * math.cos(math.pi * (k / 4 - 0.5)), 29.0 + 6.6 * math.sin(math.pi * (k / 4 - 0.5))) for k in range(5)], (40.0, 29.0, 48.0), 32.9)
KC.solid('stone', AMB, -0.2, 14.0)
KC.polygon_roof('roof', [(40.0 + 13.6 * math.cos(math.pi * (k / 4 - 0.5)), 29.0 + 13.6 * math.sin(math.pi * (k / 4 - 0.5))) for k in range(5)], (40.0, 29.0, 23.0), 13.9)
for k in range(1, 4):
    a = math.pi * (k / 4 - 0.5)
    KC.flying_buttress(40.0 + 13.6 * math.cos(a), 29.0 + 13.6 * math.sin(a), 22.0, 40.0 + 6.2 * math.cos(a), 29.0 + 6.2 * math.sin(a), 29.5, w=0.8, thick=0.9, drop=3.0, role='stone')
    KC.pinnacle(40.0 + 14.0 * math.cos(a), 29.0 + 14.0 * math.sin(a), 14.0, 9.0, 1.5, 'stone', 'trim')

# the transept and the Golden Gate: its three-arched porch and the gold mosaic over it
TX0, TX1, TS = -4.0, 10.0, 8.0
KC.box('stone', TX0, TS, TX1, 46.0, -0.2, 33.0)
KC.prism_y('roof', TS + 0.4, 46.4, [(TX0 - 0.6, 32.9), (TX1 + 0.6, 32.9), (3.0, 48.0)])
KC.prism_y('stone', TS - 0.2, TS + 0.6, [(TX0, 32.8), (TX1, 32.8), (3.0, 47.0)])
KC.opening('trim', 3.0, TS - 0.2, 35.6, 3.8, 3.8, 0.0, -1.0, 'round', 0.3)
KC.opening('glass', 3.0, TS - 0.2, 35.9, 3.2, 3.2, 0.0, -1.0, 'round', 0.4)
KC.box('stone', TX0, TS - 3.6, TX1, TS, -0.2, 9.6)
KC.relief('trim', 3.0, TS - 3.6, 0.0, -1.0, -0.05, 0.35, [(-7.2, 9.2), (7.2, 9.2), (7.2, 9.9), (-7.2, 9.9)])
for x in (-0.6, 3.0, 6.6):
    KC.opening('trim', x, TS - 3.6, 0.0, 3.2, 7.8, 0.0, -1.0, 'pointed', 0.3)
    KC.opening('shade', x, TS - 3.6, 0.0, 2.6, 7.3, 0.0, -1.0, 'pointed', 0.4)
KC.relief('gold', 3.0, TS, 0.0, -1.0, -0.1, 0.35, [(-6.4, 10.3), (6.4, 10.3), (6.4, 17.6), (-6.4, 17.6)])
KC.relief('mosaic', 3.0, TS, 0.0, -1.0, 0.35, 0.42, [(-5.9, 10.7), (5.9, 10.7), (5.9, 17.2), (-5.9, 17.2)])
KC.gothic_window(3.0, TS, 19.2, 6.0, 12.5, 0.0, -1.0, lights=4, frame='trim', glass='glass')
for x in (TX0, TX1):
    KC.buttress(x, TS, 0.0, -1.0, 1.8, 2.4, 30.0, steps=3, role='stone')
    KC.pinnacle(x, TS - 0.4, 30.0, 9.0, 1.5, 'stone', 'trim')

# the Great South Tower: its gilded grille, two clocks, gallery, corner turrets and green copper helm
GX0, GX1, GY0, GY1, GH = -20.0, -8.0, 4.0, 16.0, 56.0
GXC, GYC = (GX0 + GX1) / 2, (GY0 + GY1) / 2
gout = [(GX0, GY0), (GX1, GY0), (GX1, GY1), (GX0, GY1)]
KC.box('stone', GX0, GY0, GX1, GY1, -0.2, GH)
for z in (14.0, 34.0, 47.5):
    KC.band('trim', gout, z, z + 0.6, 0.35)
for x in (GX0, GX1):
    KC.buttress(x, GY0 + 0.8, 0.0, -1.0, 1.8, 2.2, 46.0, steps=3, role='stone')
KC.portal(GXC, GY0, 0.0, 3.0, 6.5, 0.0, -1.0, orders=3, shape='pointed', frame='trim', inner='stone', door='door', step=0.45)
KC.gothic_window(GXC, GY0, 16.0, 5.0, 16.5, 0.0, -1.0, lights=2, frame='trim', glass='glass')
grille(KC, GXC, GY0, 0.0, -1.0, 2.2, 17.0, 27.0, 1.1, 'gold')
for z in (17.0, 27.0):
    KC.relief('gold', GXC, GY0, 0.0, -1.0, 0.1, 0.36, [(-2.5, z - 0.2), (2.5, z - 0.2), (2.5, z + 0.2), (-2.5, z + 0.2)])
dial(KC, GXC, GY0, 0.0, -1.0, 38.0, 2.4, ((2.0, 0.9), (1.4, 3.6)))
dial(KC, GXC, GY0, 0.0, -1.0, 45.0, 1.7, ((1.4, 5.2), (1.0, 2.1)))
dial(KC, GX0, GYC, -1.0, 0.0, 38.0, 2.4, ((2.0, 0.9), (1.4, 3.6)))
KC.gothic_window(GX0, GYC, 16.0, 4.0, 15.0, -1.0, 0.0, lights=2, frame='trim', glass='glass')
for ax, ay, bx, by, nx, ny in ((GX0, GY0, GX1, GY0, 0.0, -1.0), (GX0, GY1, GX0, GY0, -1.0, 0.0)):
    for u in (-3.0, 3.0):
        x, y = (ax + bx) / 2 - ny * u, (ay + by) / 2 + nx * u
        KC.opening('trim', x, y, 49.0, 1.6, 4.0, nx, ny, 'pointed', 0.3)
        KC.opening('shade', x, y, 49.2, 1.1, 3.5, nx, ny, 'pointed', 0.4)
KC.parapet(gout, GH, closed=True, h=1.2, spacing=1.0, role='trim')
for x, y in gout:
    pipe('stone', (x, y, GH - 6.0), (x, y, GH + 2.5), 1.1, 1.1, 8, math.pi / 8)
    pipe('copper', (x, y, GH + 2.5), (x, y, GH + 6.0), 1.25, 0.05, 8, math.pi / 8)
turned('copper', PR, GXC, GYC, GH, [(6.0, 0.0), (6.1, 0.8), (5.6, 3.2), (4.5, 6.0), (3.0, 8.4), (2.4, 9.6), (2.4, 10.2)], 32)
for k in range(8):
    a = math.pi / 4 * k
    strut('gold', (GXC + 2.2 * math.cos(a), GYC + 2.2 * math.sin(a), GH + 10.2), (GXC + 2.2 * math.cos(a), GYC + 2.2 * math.sin(a), GH + 15.6), 0.3)
pipe('copper', (GXC, GYC, GH + 10.2), (GXC, GYC, GH + 15.6), 1.2, 1.2, 24, 0.0)
turned('copper', PR, GXC, GYC, GH + 15.6, [(2.8, 0.0), (3.2, 1.2), (2.8, 2.8), (1.6, 4.0), (0.6, 4.8), (0.35, 5.8), (0.0, 6.6)], 24)
pipe('gold', (GXC, GYC, GH + 22.2), (GXC, GYC, GH + 26.0), 0.14, 0.08, 8, 0.0)
turned('gold', PR, GXC, GYC, GH + 24.0, [(0.2, -0.45), (0.45, -0.25), (0.45, 0.25), (0.0, 0.45)], 24)

# the west front: the twin spires, the rose window and the portal between them
WX = -56.0
KC.box('stone', WX, AS + 8.0, WX + 8.0, AN - 8.0, -0.2, 33.0)          # between the towers, which make their own faces
KC.box('stone', WX + 8.0, AS, -46.0, AN, -0.2, 33.0)
KC.relief('stone', WX, 29.0, -1.0, 0.0, -0.6, 0.0, [(-5.0, 32.9), (5.0, 32.9), (0.0, 41.0)])
KC.relief('trim', WX, 29.0, -1.0, 0.0, 0.0, 0.3, [(-5.4, 32.6), (5.4, 32.6), (5.4, 33.3), (-5.4, 33.3)])
KC.rose(WX, 29.0, 23.5, 4.4, -1.0, 0.0, M['pcTrim'], M['pcRose'], spokes=16, name='rose')
KC.portal(WX, 29.0, 0.0, 3.6, 7.5, -1.0, 0.0, orders=3, shape='pointed', frame='trim', inner='stone', door='door', gable=5.5, step=0.5)
TW = 4.0                                                          # half the west towers' width
for ty, faces in ((AS + TW, ((WX, AS + TW, -1.0, 0.0), (WX + TW, AS, 0.0, -1.0))), (AN - TW, ((WX, AN - TW, -1.0, 0.0),))):
    tout = [(WX, ty - TW), (WX + 2 * TW, ty - TW), (WX + 2 * TW, ty + TW), (WX, ty + TW)]
    KC.box('stone', WX, ty - TW, WX + 2 * TW, ty + TW, -0.2, 52.0)
    for z in (14.0, 30.0, 44.0):
        KC.band('trim', tout, z, z + 0.5, 0.3)
    for mx, my, nx, ny in faces:
        KC.gothic_window(mx, my, 17.0, 3.0, 11.0, nx, ny, lights=2, frame='trim', glass='glass')
        KC.gothic_window(mx, my, 32.0, 3.0, 10.5, nx, ny, lights=2, frame='trim', glass='glass')
        KC.relief('trim', mx, my, nx, ny, 0.0, 0.3, [(-TW, 46.0), (TW, 46.0), (0.0, 51.0)])
    KC.parapet(tout, 52.0, closed=True, h=1.0, spacing=1.0, role='trim')
    for x, y in tout:
        KC.pinnacle(x, y, 52.0, 6.0, 1.2, 'stone', 'trim')
    cx, cy = WX + TW, ty
    pipe('stone', (cx, cy, 52.0), (cx, cy, 82.0), 3.9, 0.15, 8, math.pi / 8)
    for k in range(8):
        a = math.pi / 8 + math.pi / 4 * k
        strut('trim', (cx + 3.95 * math.cos(a), cy + 3.95 * math.sin(a), 52.0), (cx + 0.2 * math.cos(a), cy + 0.2 * math.sin(a), 82.0), 0.35)
    for z in (60.0, 68.0, 75.0):
        r = 3.75 * (82.0 - z) / 30.0 + 0.15
        pipe('trim', (cx, cy, z - 0.25), (cx, cy, z + 0.25), r + 0.12, r + 0.1, 8, math.pi / 8)
    for k in range(4):
        a = math.pi / 2 * k
        KC.relief('trim', cx + 3.4 * math.cos(a), cy + 3.4 * math.sin(a), math.cos(a), math.sin(a), -0.2, 0.6, [(-1.2, 52.2), (1.2, 52.2), (0.0, 55.4)])
    KC.box('gold', cx - 0.08, cy - 0.08, cx + 0.08, cy + 0.08, 82.0, 85.0)
    KC.box('gold', cx - 0.08, cy - 0.7, cx + 0.08, cy + 0.7, 83.6, 83.8)

# ------------------------------------------------------------------ St George's Basilica: its red front and twin white towers
SG0, SG1, SF = 52.0, 70.0, 12.0
KC.box('georgeW', SG0, SF + 1.0, SG1, 30.0, -0.2, 14.0)
KC.prism_y('slate', SF + 1.0, 30.4, [(SG0 - 0.4, 13.9), (SG1 + 0.4, 13.9), ((SG0 + SG1) / 2, 21.0)])
gc = (SG0 + SG1) / 2
KC.box('george', SG0 - 0.5, SF, SG1 + 0.5, SF + 1.2, -0.2, 16.0)
KC.relief('george', gc, SF, 0.0, -1.0, -1.2, 0.0, [(-5.0, 16.0), (5.0, 16.0), (4.6, 17.4), (3.4, 18.2), (2.6, 20.0), (1.2, 21.2), (0.0, 22.2), (-1.2, 21.2),
                                                   (-2.6, 20.0), (-3.4, 18.2), (-4.6, 17.4)])
KC.pilasters(SG0, SF, SG1, SF, 4, 0.6, 15.4, w=0.9, out=0.3, role='palTrim')
KC.relief('palTrim', gc, SF, 0.0, -1.0, -0.05, 0.45, [(-9.6, 15.4), (9.6, 15.4), (9.6, 16.2), (-9.6, 16.2)])
KC.relief('palTrim', gc, SF, 0.0, -1.0, 0.0, 0.25, [(-4.6, 17.3), (-3.4, 18.1), (-2.6, 19.9), (-1.2, 21.1), (0.0, 22.1), (1.2, 21.1), (2.6, 19.9), (3.4, 18.1), (4.6, 17.3),
                                                     (4.6, 16.9), (3.2, 17.7), (2.3, 19.5), (1.0, 20.6), (0.0, 21.5), (-1.0, 20.6), (-2.3, 19.5), (-3.2, 17.7), (-4.6, 16.9)])
KC.opening('palTrim', gc, SF, 0.0, 3.0, 5.0, 0.0, -1.0, 'round', 0.3)
KC.opening('door', gc, SF, 0.0, 2.2, 4.4, 0.0, -1.0, 'round', 0.4)
KC.opening('palTrim', gc, SF, 18.2, 1.6, 1.6, 0.0, -1.0, 'round', 0.3)
KC.opening('glass', gc, SF, 18.4, 1.1, 1.1, 0.0, -1.0, 'round', 0.4)
for u in (-6.75, 6.75):
    KC.window(gc + u, SF, 3.0, 1.3, 2.6, 0.0, -1.0, 'round', frame='palTrim', glass='glass', sill=True, bars=False, depth=0.3)
    KC.window(gc + u, SF, 9.4, 1.3, 2.6, 0.0, -1.0, 'round', frame='palTrim', glass='glass', sill=True, bars=False, depth=0.3)
for u in (-2.25, 2.25):
    KC.window(gc + u, SF, 8.6, 1.2, 3.2, 0.0, -1.0, 'round', frame='palTrim', glass='glass', sill=True, bars=False, depth=0.3)
for tx in (SG0 + 3.5, SG1 - 3.5):
    tout = [(tx - 2.6, 30.0), (tx + 2.6, 30.0), (tx + 2.6, 35.2), (tx - 2.6, 35.2)]
    KC.box('georgeW', tx - 2.6, 30.0, tx + 2.6, 35.2, -0.2, 38.0)
    for z in (14.0, 22.0, 30.0, 37.4):
        KC.band('palTrim', tout, z, z + 0.45, 0.25)
    for ax, ay, bx, by, nx, ny in ((tx - 2.6, 30.0, tx + 2.6, 30.0, 0.0, -1.0), (tx - 2.6, 35.2, tx - 2.6, 30.0, -1.0, 0.0)):
        mx, my = (ax + bx) / 2, (ay + by) / 2
        for u in (-2.35, 2.35):
            KC.relief('palTrim', mx, my, nx, ny, -0.05, 0.25, [(u - 0.25, 0.0), (u + 0.25, 0.0), (u + 0.25, 37.4), (u - 0.25, 37.4)])
        for z in (23.5, 31.2):
            for u in (-0.75, 0.75):
                KC.opening('shade', mx - ny * u, my + nx * u, z, 0.9, 2.8, nx, ny, 'round', 0.35)
            KC.opening('palTrim', mx, my, z, 0.22, 2.4, nx, ny, 'rect', 0.45)
    pipe('slate', (tx, 32.6, 38.4), (tx, 32.6, 46.5), 3.9, 0.08, 4, math.pi / 4)
    KC.box('gold', tx - 0.07, 32.53, tx + 0.07, 32.67, 46.3, 48.0)

# ------------------------------------------------------------------ Golden Lane's little coloured houses against the wall, the Daliborka tower
GLC = ('gYellow', 'gBlue', 'gGreen', 'gOchre', 'gCream', 'gOrange')
KC.box('wall', 49.5, -3.4, 67.0, -1.6, -1.0, 9.0)
KC.prism_x('tileD', 49.5, 67.0, [(-3.8, 8.9), (-1.2, 8.9), (-1.2, 10.2)])
for x in (50.5, 53.5, 56.5, 59.5, 62.5, 65.5):
    KC.box('timber', x - 0.15, -3.9, x + 0.15, -3.6, 6.4, 8.9)
glr = random.Random(871)
x = 50.0
while x < 66.0:
    w = min(glr.uniform(2.6, 3.8), 66.5 - x)
    h = glr.uniform(3.6, 5.4)
    colour = glr.choice(GLC)
    KC.box(colour, x, -8.0, x + w, -3.4, -0.6, h)
    KC.prism_x(glr.choice(('tileP', 'tileD', 'slate')), x - 0.05, x + w + 0.05, [(-8.5, h - 0.1), (-3.4, h + 1.6), (-3.4, h + 1.8), (-8.5, h + 0.1)])
    KC.opening('door', x + w * 0.3, -8.0, 0.0, 0.85, 1.9, 0.0, -1.0, 'rect', 0.26)
    KC.window(x + w * 0.72, -8.0, 0.9, 0.7, 0.9, 0.0, -1.0, 'rect', frame='palTrim', glass='glass', sill=True, bars=True, depth=0.22)
    if h > 4.6:
        KC.window(x + w * 0.5, -8.0, 3.0, 0.6, 0.8, 0.0, -1.0, 'rect', frame='palTrim', glass='glass', sill=False, bars=True, depth=0.22)
    if glr.random() < 0.5:
        KC.chimney(x + w * 0.7, -5.0, h, 2.0, 0.5, 'wall', 'palTrim')
    x += w
turned('wall', PR, 70.5, -3.0, -8.0, [(4.6, 0.0), (4.6, 26.0)], 24)
for k in range(6):
    a = math.pi * (0.75 + k / 4)
    KC.opening('shade', 70.5 + 4.5 * math.cos(a), -3.0 + 4.5 * math.sin(a), 11.0 + 3.0 * (k % 2), 0.6, 1.4, math.cos(a), math.sin(a), 'round', 0.3)
pipe('tileD', (70.5, -3.0, 17.8), (70.5, -3.0, 24.6), 5.2, 0.1, 8, math.pi / 8)

# ------------------------------------------------------------------ the Lesser Town at the hill's foot, St Nicholas
WALLS = ('wCream', 'wYellow', 'wGreen', 'wBlue', 'wWhite', 'wOchre')
TILES = ('tileA', 'tileA', 'tileB', 'tileC')


def town_house(x0, x1, y0, depth, rr):
    """A house of the Lesser Town fronting the street to -y: plastered in a faded colour, its windows in
    rows under little cornices, a cornice under a tiled roof, hipped or gabled to the street, with dormers
    and a chimney now and then."""
    w, y1 = x1 - x0, y0 + depth
    floors = rr.choice((3, 3, 4, 4, 5))
    h = 4.0 + (floors - 1) * 3.2
    wall = rr.choice(WALLS)
    roof = rr.choice(TILES)
    KT.box(wall, x0, y0, x1, y1, -0.2, h)
    KT.relief('palTrim', x0, y0, 0.0, -1.0, -0.05, 0.3, [(-0.1, h - 0.4), (w + 0.1, h - 0.4), (w + 0.1, h), (-0.1, h)])
    n = max(2, int(w / 2.6))
    KT.opening('door', x0 + w * 0.5 / n, y0, 0.0, 1.2, 2.7, 0.0, -1.0, 'round', 0.3)
    for k in range(1, n):
        KT.window(x0 + w * (k + 0.5) / n, y0, 1.0, 1.2, 2.0, 0.0, -1.0, 'rect', frame='palTrim', glass='glass', sill=True, bars=True, depth=0.24)
    for f in range(1, floors):
        for k in range(n):
            hood = None
            if f == 1:
                hood = 'cornice'
            KT.window(x0 + w * (k + 0.5) / n, y0, 4.0 + (f - 1) * 3.2 + 0.8, 1.1, 1.75, 0.0, -1.0, 'rect', frame='palTrim', glass='glass', sill=True, hood=hood,
                      bars=True, depth=0.24)
    if rr.random() < 0.6:
        KT.hip(roof, x0, y0, x1, y1, h - 0.05, min(w, depth) * 0.42, over=0.4)
        if w > 7.0:
            KT.dormer((x0 + x1) / 2, y0 + 1.0, h + 0.6, 1.3, 1.4, 0.0, -1.0, wall='palTrim', roof=roof, glass='glass', out=0.8)
    else:
        gabled(KT, wall, roof, x0, x1, y0, y1, h, depth / 2, 0.4)
        count = max(1, int(w / 4.0))
        for k in range(count):
            KT.dormer(x0 + w * (k + 0.5) / count, y0 + 0.8, h + 0.9, 1.2, 1.3, 0.0, -1.0, wall='palTrim', roof=roof, glass='glass', out=0.8)
    if rr.random() < 0.45:
        KT.chimney(x0 + w * rr.uniform(0.25, 0.75), (y0 + y1) / 2 + 1.0, h, 4.0, 0.8, wall, 'palTrim')


def town_block(x0, y0, x1, y1, seed):
    """Houses side by side along a block's front, kept inside the base and off the hill."""
    rr = random.Random(seed)
    depth = min(13.0, y1 - y0)
    ymax = max(abs(y0 - PL.oy), abs(y0 + depth - PL.oy))
    if ymax > PL.reach - 8.0:
        return
    xlim = math.sqrt((PL.reach - 3.0) ** 2 - ymax ** 2)
    x = max(x0, -xlim)
    while x < min(x1, xlim) - 4.5:
        w = min(rr.uniform(6.5, 11.0), min(x1, xlim) - x)
        if max(hill(px, py) for px in (x, x + w) for py in (y0, y0 + depth)) < 0.4:
            town_house(x, x + w, y0, depth, rr)
        x += w


seed = 300
for y0, y1 in ((-66.0, -51.0), (-84.0, -70.0), (-104.0, -88.0)):
    for x0, x1 in ((-110.0, -84.0), (-79.0, -50.0), (-45.0, -2.0), (3.0, 30.0), (35.0, 62.0), (67.0, 92.0), (97.0, 110.0)):
        seed += 1
        if (x0, y0) in ((-45.0, -84.0), (35.0, -84.0)):
            continue
        town_block(x0, y0, x1, y1, seed)

# the west wing closing the courtyards, seen across the west slope
KC.box('palace', -80.6, 10.0, -74.0, 44.0, -0.2, 10.0)
KC.hip('tileP', -80.6, 10.0, -74.0, 44.0, 10.0, 3.6, over=0.4)
KC.relief('rustic', -80.6, 44.0, -1.0, 0.0, -0.05, 0.15, [(0.0, -0.2), (34.0, -0.2), (34.0, 4.6), (0.0, 4.6)])
KC.relief('palTrim', -80.6, 44.0, -1.0, 0.0, -0.05, 0.4, [(-0.2, 9.5), (34.2, 9.5), (34.2, 10.1), (-0.2, 10.1)])
for k in range(9):
    y = 10.0 + 34.0 * (k + 0.5) / 9
    KC.opening('palTrim', -80.6, y, 1.0, 1.7, 2.8, -1.0, 0.0, 'round', 0.2)
    KC.opening('glass', -80.6, y, 1.15, 1.3, 2.4, -1.0, 0.0, 'round', 0.3)
    KC.window(-80.6, y, 5.6, 1.3, 2.5, -1.0, 0.0, 'rect', frame='palTrim', glass='glass', sill=True, hood='cornice', bars=True, depth=0.24)

# a Gothic tower of the Lesser Town: its slate pyramid roof and four corner spirelets
KT.box('wWhite', 42.0, -84.0, 50.0, -76.0, -0.2, 30.0)
for z in (10.0, 20.0):
    KT.band('palTrim', [(42.0, -84.0), (50.0, -84.0), (50.0, -76.0), (42.0, -76.0)], z, z + 0.5, 0.3)
for z in (12.0, 22.5):
    KT.window(46.0, -84.0, z, 1.6, 4.0, 0.0, -1.0, 'pointed', frame='palTrim', glass='shade', sill=True, bars=False, depth=0.3)
    KT.window(42.0, -80.0, z, 1.6, 4.0, -1.0, 0.0, 'pointed', frame='palTrim', glass='shade', sill=True, bars=False, depth=0.3)
KT.parapet([(42.0, -84.0), (50.0, -84.0), (50.0, -76.0), (42.0, -76.0)], 30.0, closed=True, h=0.9, spacing=0.9, role='wWhite')
KT.polygon_roof('slate', [(42.6, -83.4), (49.4, -83.4), (49.4, -76.6), (42.6, -76.6)], (46.0, -80.0, 43.0), 29.9)
for x, y in ((42.0, -84.0), (50.0, -84.0), (50.0, -76.0), (42.0, -76.0)):
    KT.polygon_roof('slate', [(x - 0.9, y - 0.9), (x + 0.9, y - 0.9), (x + 0.9, y + 0.9), (x - 0.9, y + 0.9)], (x, y, 35.5), 30.8)
    KT.box('wWhite', x - 0.9, y - 0.9, x + 0.9, y + 0.9, 29.0, 30.9)
KT.box('gold', 45.93, -80.07, 46.07, -79.93, 42.6, 45.0)

# St Nicholas: its nave, the drum and green dome over the crossing, the bell tower with its copper helm
KT.box('wCream', -42.0, -86.0, -10.0, -68.0, -0.2, 22.0)
gabled(KT, 'wCream', 'tileA', -42.0, -10.0, -86.0, -68.0, 22.0, 7.0, 0.4)
KT.relief('palTrim', -42.0, -86.0, 0.0, -1.0, -0.05, 0.5, [(-0.2, 21.2), (32.2, 21.2), (32.2, 22.2), (-0.2, 22.2)])
for k in range(5):
    x = -38.5 + 5.5 * k
    KT.window(x, -86.0, 9.0, 1.8, 5.0, 0.0, -1.0, 'round', frame='palTrim', glass='glass', sill=True, bars=False, depth=0.3)
    KT.relief('palTrim', x + 2.75, -86.0, 0.0, -1.0, -0.05, 0.3, [(-0.5, 0.0), (0.5, 0.0), (0.5, 21.2), (-0.5, 21.2)])
turned('wCream', PL, -22.0, -77.0, 22.0, [(9.0, 0.0), (9.0, 8.0), (9.6, 8.0), (9.6, 8.8)], 32)
turned('copper', PL, -22.0, -77.0, 30.8, [(9.4, 0.0), (9.0, 2.8), (7.8, 5.6), (5.6, 8.2), (3.0, 10.0), (2.0, 10.4)], 32)
for k in range(12):
    a = 2 * math.pi * k / 12
    KT.opening('shade', -22.0 + 8.95 * math.cos(a), -77.0 + 8.95 * math.sin(a), 24.0, 1.6, 4.0, math.cos(a), math.sin(a), 'round', 0.35)
turned('wCream', PL, -22.0, -77.0, 41.2, [(1.8, 0.0), (1.8, 3.4)], 24)
turned('copper', PL, -22.0, -77.0, 44.6, [(2.2, 0.0), (1.6, 1.4), (0.5, 2.4), (0.2, 3.6), (0.0, 4.2)], 24)
KT.box('wCream', -6.0, -84.0, 1.0, -77.0, -0.2, 40.0)
for z in (12.0, 24.0, 32.0, 39.4):
    KT.band('palTrim', [(-6.0, -84.0), (1.0, -84.0), (1.0, -77.0), (-6.0, -77.0)], z, z + 0.5, 0.3)
for z in (14.0, 26.0, 33.5):
    KT.window(-2.5, -84.0, z, 1.6, 3.4, 0.0, -1.0, 'round', frame='palTrim', glass='shade', sill=True, bars=False, depth=0.3)
dial(KT, -2.5, -84.0, 0.0, -1.0, 29.0, 1.4, ((1.1, 0.5), (0.8, 2.6)))
turned('copper', PL, -2.5, -80.5, 40.0, [(4.4, 0.0), (4.6, 1.4), (3.4, 3.4), (1.4, 4.4), (1.4, 6.0), (2.2, 7.2), (1.6, 8.6), (0.4, 9.8), (0.25, 12.0), (0.0, 13.0)], 24)

# ------------------------------------------------------------------ groups of trees: the gardens on the slope, the woods round the hill
LEAVES = ('LeafA', 'LeafB', 'LeafC')
blobs = {key: [] for key in LEAVES}
trr = random.Random(872)
GROUPS = [(-56.0, -20.0, 10.0), (-34.0, -30.0, 9.0), (-12.0, -19.0, 7.0), (-50.0, -40.0, 8.0), (6.0, -32.0, 7.0), (-70.0, -32.0, 8.0), (18.0, -17.0, 5.0),
          (-24.0, -42.0, 6.0), (-98.0, 22.0, 12.0), (-100.0, -4.0, 10.0), (-90.0, 44.0, 10.0), (-96.0, -28.0, 8.0), (-96.0, -56.0, 9.0), (-104.0, -76.0, 6.0),
          (-72.0, -46.0, 6.0), (-60.0, 60.0, 10.0), (-30.0, 64.0, 10.0), (4.0, 62.0, 9.0), (36.0, 62.0, 10.0), (66.0, 58.0, 9.0), (86.0, 30.0, 8.0),
          (88.0, 6.0, 7.0), (92.0, 50.0, 8.0)]
for gx, gy, spread in GROUPS:
    leaf = trr.choice(LEAVES)
    for _ in range(int(spread * 2.0)):
        a, d = trr.uniform(0, 2 * math.pi), spread * math.sqrt(trr.random())
        x, y = gx + d * math.cos(a), gy + d * math.sin(a)
        ground = hill(x, y)
        if PL.r(x, y) > PL.reach - 6.0 or rect_gap(PLAT, x, y) < 3.0 or in_vineyard(x, y, ground) or y < -46.0 and x > -88.0:
            continue
        r = trr.uniform(3.2, 4.6)
        z = ground + 1.2 + r * 0.7
        blobs[leaf].append((PL.p(x, y, z), r * S, 0.78))
        KT.box('bark', x - 0.3, y - 0.3, x + 0.3, y + 0.3, ground - 0.4, z - r * 0.5)
for key in LEAVES:
    blob_cloud('pc' + key, M['pc' + key], blobs[key], subdivisions=2)

# ------------------------------------------------------------------ people
spots, lifted = [], []
prr = random.Random(873)
for region, count, up in (((-21.0, -9.0, 22.0, 3.0), 18, True), ((49.0, 0.0, 71.0, 11.0), 6, True), ((50.0, -9.5, 66.0, -8.6), 5, True),
                          ((-73.0, 5.0, -58.0, 15.0), 5, True), ((-100.0, -69.5, 100.0, -67.0), 8, False), ((-100.0, -87.5, 100.0, -85.0), 8, False),
                          ((-60.0, -109.0, 60.0, -105.0), 8, False)):
    x0, y0, x1, y1 = region
    for _ in range(count):
        x, y = prr.uniform(x0, x1), prr.uniform(y0, y1)
        if up:
            lifted.append((x, y))
        else:
            spots.append((x, y))
for line in PATHS:
    for k in range(len(line) - 1):
        (ax, ay), (bx, by) = line[k], line[k + 1]
        for t in (0.3, 0.7):
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            spots.append((x, y, hill(x, y)))
KT.people(spots, PL.people_scale(exaggerate=1.5), seed=870)
KC.people(lifted, PR.people_scale(exaggerate=1.5), seed=871)

# ------------------------------------------------------------------ finish
MATS = {'stone': 'pcStone', 'trim': 'pcTrim', 'shade': 'pcShade', 'glass': 'pcGlass', 'door': 'pcDoor', 'roof': 'pcRoof', 'copper': 'pcCopper',
        'gold': 'pcGold', 'dial': 'pcDial', 'mosaic': 'pcMosaic', 'palace': 'pcPalace', 'palTrim': 'pcPalTrim', 'rustic': 'pcRustic', 'ochre': 'pcOchre',
        'tileP': 'pcTileP', 'tileD': 'pcTileD', 'george': 'pcGeorge', 'georgeW': 'pcWhite', 'slate': 'pcSlate', 'wall': 'pcWall', 'timber': 'pcTimber',
        'gYellow': 'pcgYellow', 'gBlue': 'pcgBlue', 'gGreen': 'pcgGreen', 'gOchre': 'pcgOchre', 'gCream': 'pcgCream', 'gOrange': 'pcgOrange',
        'wCream': 'pcwCream', 'wYellow': 'pcwYellow', 'wGreen': 'pcwGreen', 'wBlue': 'pcwBlue', 'wWhite': 'pcwWhite', 'wOchre': 'pcwOchre',
        'tileA': 'pcTileA', 'tileB': 'pcTileB', 'tileC': 'pcTileC', 'bark': 'pcBark'}
for key, bm in ROUND.items():
    ob = finish(f'pcRound{key}', bm, M[MATS[key]], smooth_all=True)
    ob.data.set_sharp_from_angle(angle=math.radians(25.0))
KC.build({role: M[name] for role, name in MATS.items()}, name='pcC')
KT.build({role: M[name] for role, name in MATS.items()}, name='pcT')
render('prague-castle')
