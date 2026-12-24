# San Agustín Archaeological Park in the high-quality look (hq.py, parts.py), laid out in metres. A
# corner of the Mesitas in Colombia's southern Andes: the grassy burial mound with its dolmen-like tomb
# cut into the front, two rough upright slabs under a great capstone and the guardian figure standing
# between them; a second, smaller tomb frame by its own low mound; the carved stone guardians round
# the park, chunky weathered blocks of grey stone with their big heads, ringed eyes, broad noses and
# fanged mouths, arms carved across their bodies and moss on their crowns, some under little
# thatched shelters and one under an iron roof on wooden posts, others out in the grass; the earth
# paths between them, a few trees and shrubs of the cloud forest at the back, and visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P san-agustin.py -- san-agustin-1024.png 1024 san-agustin.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *


def tuff(mat, mottle, buff, patches, lichen):
    """Weathered volcanic tuff: soft mottling towards a buff grey (noise `mottle` in the tile's units) and
    pale lichen patches (noise `patches`) over the stone's own colour."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    base = n['Principled BSDF'].inputs['Base Color']
    colour = base.links[0].from_socket
    for scale, lo, hi, most, tint in ((mottle, 0.36, 0.7, 0.8, buff), (patches, 0.6, 0.7, 0.85, lichen)):
        tex = n.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = scale
        tex.inputs['Detail'].default_value = 5.0
        l.new(coord.outputs['Object'], tex.inputs['Vector'])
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


def layers(mat, period):
    """Courses of thatch `period` metres deep laid over a thatch material's straws (both bumps kept)."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    normal = n['Principled BSDF'].inputs['Normal']
    straws = normal.links[0].from_socket
    banded(mat, 'Z', 0.314 / (period * S), strength=0.55)
    l.new(straws, normal.links[0].from_node.inputs['Normal'])
    return mat


setup(base=False)
PL = Plan(0.11, origin=(0.0, 1.4))
S = PL.S
M['saGrass'] = material('saGrass', '#7cae4c', 0.9, vary='#6fa045', vary_scale=16, bump=0.5, bump_scale=420)
M['saPath'] = material('saPath', '#bda57c', 0.95, vary='#ad9670', vary_scale=40, bump=0.5, bump_scale=600)
M['saSoil'] = material('saSoil', '#7e6146', 0.95, vary='#6f553d', vary_scale=24, bump=0.6, bump_scale=300)
M['saStone'] = cavity(tuff(material('saStone', '#8d8a82', 0.9, vary='#7e7b74', vary_scale=9, bump=0.6, bump_scale=45),
                          14.0, '#a39a83', 26.0, '#c6c5b0'), 0.035, 0.42)
M['saSlab'] = cavity(tuff(material('saSlab', '#96918a', 0.9, vary='#86827b', vary_scale=8, bump=0.6, bump_scale=40),
                         12.0, '#aaa088', 22.0, '#cac8b4'), 0.045, 0.45)
M['saDark'] = material('saDark', '#3c3a34', 0.9)
M['saMoss'] = material('saMoss', '#587a34', 0.95, vary='#6d8f40', vary_scale=30, bump=1.0, bump_scale=300)
M['saThatch'] = cavity(layers(thatch('saThatch', '#c4a66c', '#87693f', scale=230.0, streak=12.0), 0.22), 0.04, 0.5)
M['saIron'] = cavity(banded(material('saIron', '#8b9095', 0.5, vary='#7c8186', vary_scale=14, metallic=0.4), 'X', 0.314 / (0.13 * S), strength=1.4), 0.02, 0.55)
M['saPost'] = material('saPost', '#5b4331', 0.85, vary='#4c3828', vary_scale=40)
M['saLeaf'] = material('saLeaf', '#3f6e36', 0.85, vary='#4c7e3e', vary_scale=12, bump=0.6, bump_scale=150)
M['saLeafLight'] = material('saLeafLight', '#5a8a3e', 0.85, vary='#679848', vary_scale=12, bump=0.6, bump_scale=150)

MX, MY, MA, MB, MH = 0.0, 6.4, 7.5, 4.4, 2.3      # the burial mound: its middle, half its width and depth, its height
TX, TY = 0.0, 2.4                                  # the great tomb, cut into the mound's front
T2X, T2Y = 7.4, 4.2                                # the small tomb by its own low mound
PATHS = [((-1.2, -15.0), (-0.6, -8.0)), ((-0.6, -8.0), (0.0, -3.0)), ((0.0, -3.0), (0.0, 0.8)), ((-0.4, -5.0), (-3.8, -6.4)),
         ((0.0, -3.0), (-4.6, -2.6)), ((-4.6, -2.6), (-7.5, -2.4)), ((0.0, -3.0), (4.4, -3.6)), ((4.4, -3.6), (6.0, -3.8)),
         ((4.4, -3.6), (7.2, 2.6)), ((-0.6, -7.0), (2.6, -8.4))]


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def dome(mx, my, cx, cy, a, b, h):
    q = ((mx - cx) / a) ** 2 + ((my - cy) / b) ** 2
    return h * smooth(1.25 * (1.0 - q))


def ground(mx, my):
    """The gentle floor of the clearing rising a little towards the forest, the burial mound with the
    tomb's bay cut into its front, and the small tomb's mound."""
    g = 0.15 + 0.25 * math.sin(0.17 * mx + 0.4) * math.sin(0.21 * my + 1.2) + 0.03 * max(0.0, my + 4.0)
    mound = dome(mx, my, MX, MY, MA, MB, MH)
    cut = smooth((2.9 - abs(mx - TX)) / 0.4) * smooth((TY + 1.5 - my) / 0.4)
    return g + mound * (1.0 - cut) + dome(mx, my, T2X + 0.2, T2Y + 2.1, 3.0, 2.3, 0.8)


def path_distance(mx, my):
    best = 99.0
    for (ax, ay), (bx, by) in PATHS:
        dx, dy = bx - ax, by - ay
        t = min(1.0, max(0.0, ((mx - ax) * dx + (my - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(mx - ax - dx * t, my - ay - dy * t))
    return best


SHELTERS = [(-7.5, -0.9, 'thatch', 3.4), (6.0, -2.4, 'iron', 3.5), (-3.8, -8.4, 'thatch', 2.4)]   # where, the roof, its guardian's height


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if nz < 0.7:
        return 2
    if path_distance(mx, my) < 0.85 + 0.15 * math.sin(1.3 * mx + my):
        return 1
    if any(abs(mx - s[0]) < 1.9 and abs(my - s[1]) < 1.8 for s in SHELTERS):
        return 1
    if abs(mx - TX) < 3.2 and TY - 2.2 < my < TY + 1.6:
        return 1
    return 0


NAMES = ['saGrass', 'saPath', 'saSoil']
land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M[n] for n in NAMES], pick, rings=300, segs=900, side=2)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
rnd = random.Random(1937)


# ------------------------------------------------------------------ the carved guardians
def disc(u, z, r, n=12):
    return [(u + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def statue(x, y, h, f, club=False):
    """A guardian: a chunky block of a body under a bigger head, facing f, its face cut in low relief:
    ringed eyes, a broad nose, a wide mouth with fangs, ears; arms folded across the body (one holding a
    club), the head's band, moss on the crown."""
    k = h / 2.2
    z = ground(x, y)
    nx, ny = math.cos(f), math.sin(f)
    a = f + math.pi / 2
    bw, bd, hw, hd = 0.9 * k, 0.62 * k, 1.08 * k, 0.76 * k
    K.turned_box('stone', x, y, bw, bd, z - 0.3, z + 0.56 * h, a)
    K.turned_box('stone', x, y, hw, hd, z + 0.56 * h, z + 0.93 * h, a)
    K.turned_box('stone', x, y, hw * 1.05, hd * 1.05, z + 0.91 * h, z + h, a)
    hx, hy = x + nx * hd / 2, y + ny * hd / 2
    for s in (-1.0, 1.0):
        K.relief('stone', hx, hy, nx, ny, 0.0, 0.05, disc(s * 0.24 * k, z + 0.8 * h, 0.15 * k))
        K.relief('dark', hx, hy, nx, ny, 0.05, 0.07, disc(s * 0.24 * k, z + 0.8 * h, 0.085 * k))
        K.turned_box('stone', x - ny * s * (hw / 2 + 0.03 * k), y + nx * s * (hw / 2 + 0.03 * k), 0.12 * k, 0.32 * k, z + 0.67 * h, z + 0.85 * h, a)
    K.relief('stone', hx, hy, nx, ny, 0.0, 0.11, [(-0.12 * k, z + 0.67 * h), (0.12 * k, z + 0.67 * h), (0.07 * k, z + 0.78 * h), (-0.07 * k, z + 0.78 * h)])
    K.relief('dark', hx, hy, nx, ny, 0.0, 0.03, [(-0.31 * k, z + 0.595 * h), (0.31 * k, z + 0.595 * h), (0.31 * k, z + 0.65 * h), (-0.31 * k, z + 0.65 * h)])
    K.relief('stone', hx, hy, nx, ny, 0.0, 0.06, [(-0.36 * k, z + 0.65 * h), (0.36 * k, z + 0.65 * h), (0.36 * k, z + 0.665 * h), (-0.36 * k, z + 0.665 * h)])
    for u, low in ((-0.18, 0.57), (0.18, 0.57), (-0.07, 0.615), (0.07, 0.615)):
        K.relief('stone', hx, hy, nx, ny, 0.0, 0.05, [(u * k - 0.045 * k, z + 0.652 * h), (u * k + 0.045 * k, z + 0.652 * h), (u * k, z + low * h)])
    bx, by = x + nx * bd / 2, y + ny * bd / 2
    K.relief('stone', bx, by, nx, ny, 0.0, 0.06, [(-0.42 * k, z + 0.5 * h), (-0.29 * k, z + 0.5 * h), (-0.29 * k, z + 0.37 * h), (0.1 * k, z + 0.37 * h),
                                                  (0.1 * k, z + 0.3 * h), (-0.42 * k, z + 0.3 * h)])
    K.relief('stone', bx, by, nx, ny, 0.0, 0.06, [(0.42 * k, z + 0.5 * h), (0.29 * k, z + 0.5 * h), (0.29 * k, z + 0.27 * h), (-0.1 * k, z + 0.27 * h),
                                                  (-0.1 * k, z + 0.2 * h), (0.42 * k, z + 0.2 * h)])
    if club:
        K.relief('stone', bx, by, nx, ny, 0.0, 0.1, [(0.02 * k, z + 0.08 * h), (0.11 * k, z + 0.08 * h), (0.13 * k, z + 0.45 * h), (0.0, z + 0.45 * h)])
    for r in (0.27, 0.23, 0.2):                     # moss: soft cushions on the crown, draping over its edges
        u, v = rnd.uniform(-0.28, 0.28) * hw, rnd.uniform(-0.3, 0.2) * hd
        K.blob('moss', x - ny * u + nx * v, y + nx * u + ny * v, z + h + 0.03 * k, r * k, 0.45)
    for u, v in ((rnd.choice((-0.5, 0.5)) * hw * 1.02, rnd.uniform(-0.3, 0.1) * hd), (rnd.uniform(-0.3, 0.3) * hw, -0.5 * hd * 1.02),
                 (rnd.uniform(-0.25, 0.25) * hw, 0.5 * hd * 1.02)):
        K.blob('moss', x - ny * u + nx * v, y + nx * u + ny * v, z + h - 0.08 * k, rnd.uniform(0.11, 0.15) * k, 1.6)


def upright(x, y, w, d, h, a, z0, tilt=0.0):
    """A rough upright slab: two blocks, the upper a little narrower and leaning."""
    K.turned_box('slab', x, y, w, d, z0 - 0.4, z0 + h * 0.6, a)
    K.turned_box('slab', x + tilt * math.cos(a), y + tilt * math.sin(a), w * 0.92, d * 0.9, z0 + h * 0.6, z0 + h, a)


def tomb(x, y, f, w, h, guard):
    """A dolmen-like tomb frame: two uprights and a heavy capstone, the guardian between them."""
    a = f + math.pi / 2
    ux, uy = math.cos(a), math.sin(a)
    z = ground(x, y)
    for s in (-1.0, 1.0):
        upright(x + ux * s * w / 2, y + uy * s * w / 2, 0.55, 0.95, h, a, z, tilt=0.03 * s)
    K.turned_box('slab', x, y, w + 1.2, 1.7, z + h, z + h + 0.5, a)
    K.turned_box('slab', x + 0.2 * ux, y + 0.2 * uy, w + 0.7, 1.35, z + h + 0.5, z + h + 0.74, a + 0.04)
    statue(x - 0.15 * math.cos(f), y - 0.15 * math.sin(f), guard, f, club=True)


F = math.radians(-102.0)                           # facing the paths and the camera
tomb(TX, TY, F, 3.4, 3.7, 3.25)
tomb(T2X, T2Y, math.radians(-112.0), 2.4, 2.3, 1.9)
for (sx, sy, kind, sh), turn in zip(SHELTERS, (-96.0, -110.0, -90.0)):
    statue(sx, sy, sh, math.radians(turn), club=kind == 'thatch' and sh > 3.0)
statue(-4.1, 0.9, 2.2, math.radians(-98.0))
statue(4.0, 0.7, 2.3, math.radians(-106.0), club=True)
statue(2.6, -7.3, 2.4, math.radians(-114.0), club=True)
statue(9.6, -4.4, 2.3, math.radians(-122.0))
statue(-10.0, -4.8, 2.2, math.radians(-82.0))
statue(10.0, 1.6, 2.0, math.radians(-118.0))

# ------------------------------------------------------------------ the shelters: thatch, and one iron roof, on wooden posts
def thatch_roof(name, sx, sy, ze, ax, ay, rise, thick):
    """A thick thatched roof: eaves `thick` deep with a ragged lower edge, slopes bulging a little on
    their way up to the bound knot at the top; ax, ay are half its width and depth at the eaves."""
    def ring(ex, ey, z, ragged=0.0):
        pts = []
        for i in range(72):
            t = 2 * math.pi * i / 72
            c, s = math.cos(t), math.sin(t)
            lam = min(ex / max(abs(c), 1e-6), ey / max(abs(s), 1e-6))
            dz = ragged * (math.sin(7 * t + sx) + 0.6 * math.sin(17 * t + sy) + rnd.uniform(-0.6, 0.6))
            pts.append(PL.p(sx + (0.82 * lam + 0.18 * ex) * c, sy + (0.82 * lam + 0.18 * ey) * s, z + dz))
        return pts
    rings = [ring(ax - 0.45, ay - 0.45, ze + 0.12), ring(ax, ay, ze, 0.05), ring(ax + 0.04, ay + 0.04, ze + thick, 0.012)]
    for i in range(1, 8):
        f = (1.0 - i / 8) ** 0.8
        rings.append(ring(max(0.2, (ax + 0.04) * f), max(0.2, (ay + 0.04) * f), ze + thick + rise * i / 8))
    rings += [ring(0.2, 0.2, ze + thick + rise + 0.12), ring(0.13, 0.13, ze + thick + rise + 0.32)]
    loft(name, M['saThatch'], rings, smooth=False)


for sx, sy, kind, sh in SHELTERS:
    z = ground(sx, sy)
    ze = z + sh + 0.75                              # the eaves high enough that the guardian's head shows below them
    for px in (sx - 1.35, sx + 1.35):
        for py in (sy - 1.25, sy + 1.25):
            K.box('post', px - 0.08, py - 0.08, px + 0.08, py + 0.08, ground(px, py) - 0.3, ze + 0.1)
    K.box('post', sx - 1.45, sy - 1.35, sx + 1.45, sy + 1.35, ze - 0.12, ze + 0.06)
    if kind == 'thatch':
        thatch_roof(f'thatch{len(bpy.data.objects)}', sx, sy, ze, 1.95, 1.85, 1.35, 0.45)
    else:                                           # corrugated iron in two sheets, a ridge cap along the top
        X0, X1, Y, RISE, T = sx - 1.85, sx + 1.85, 1.75, 0.6, 0.09
        K.prism_x('iron', X0, X1, [(sy - Y, ze), (sy - Y, ze + T), (sy, ze + RISE + T), (sy, ze + RISE)])
        K.prism_x('iron', X0, X1, [(sy, ze + RISE), (sy, ze + RISE + T), (sy + Y, ze + T), (sy + Y, ze)])
        K.prism_x('iron', X0 - 0.03, X1 + 0.03, [(sy - 0.24, ze + RISE + T - 0.085), (sy, ze + RISE + T + 0.05), (sy + 0.24, ze + RISE + T - 0.085)])


# ------------------------------------------------------------------ trees and shrubs of the cloud forest at the back
def tree(x, y, h, cr):
    z = ground(x, y)
    cylinder(f'trunk{len(TRUNKS)}', M['trunk'], 0.25 * S, (h - 1.0) * S, PL.p(x, y, z - 0.2).to_tuple(), segs=10, r2=0.15 * S)
    TRUNKS.append((x, y))
    crowns = CROWNS if rnd.random() < 0.6 else LIGHT
    for i in range(7):
        b = 2 * math.pi * i / 7 + rnd.uniform(-0.3, 0.3)
        crowns.append((PL.p(x + cr * 0.55 * math.cos(b), y + cr * 0.55 * math.sin(b), z + h - cr * rnd.uniform(0.4, 0.7)),
                       cr * rnd.uniform(0.5, 0.62) * S, 0.8))
    crowns.append((PL.p(x, y, z + h - cr * 0.25), cr * 0.62 * S, 0.85))


TRUNKS, CROWNS, LIGHT = [], [], []
for x, y, h, cr in ((-9.6, 5.0, 5.0, 1.9), (-5.4, 9.3, 5.6, 2.0), (4.2, 9.9, 5.2, 1.9), (8.6, 6.9, 4.6, 1.7)):
    tree(x, y, h, cr)
for x, y, r in ((-11.2, 1.8, 0.9), (-7.6, 8.2, 1.0), (-1.6, 11.0, 1.1), (1.8, 11.2, 0.9), (6.9, 9.6, 0.9), (11.3, 3.6, 0.8),
                (-11.0, -2.2, 0.7), (8.4, -6.6, 0.7)):
    z = ground(x, y)
    (CROWNS if rnd.random() < 0.5 else LIGHT).append((PL.p(x, y, z + 0.5 * r), r * S, 0.75))
    LIGHT.append((PL.p(x + 0.5 * r, y - 0.3 * r, z + 0.35 * r), 0.7 * r * S, 0.75))
blob_cloud('forest', M['saLeaf'], CROWNS, subdivisions=2)
blob_cloud('forestLight', M['saLeafLight'], LIGHT, subdivisions=2)

SPOTS = []
for x, y in ((-0.5, -5.2), (0.7, -1.2), (-5.6, -2.7), (3.4, -3.4), (-1.0, -9.4)):
    SPOTS.append((x, y, ground(x, y)))
K.people(SPOTS, PL.people_scale(1.0), seed=1937)
K.build({'stone': M['saStone'], 'slab': M['saSlab'], 'dark': M['saDark'], 'moss': M['saMoss'], 'thatch': M['saThatch'], 'iron': M['saIron'],
         'post': M['saPost']})

# turned a little, so the guardians look towards the camera
R_TURN = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R_TURN @ ob.matrix_world

render('san-agustin')
