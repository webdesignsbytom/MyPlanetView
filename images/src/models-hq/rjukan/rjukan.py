# Rjukan–Notodden industrial heritage in Norway's Vestfjord valley, in the high-quality look (hq.py, parts.py), laid out
# in metres. The Vemork power station of 1911 on its rock shelf at the edge of the Måna's gorge: the long granite
# machine hall on its tall rough plinth, each of its ten bays a tall round-arched recess between pilasters, the
# window cut deep into the recess with its iron glazing bars, frame and stone sill, voussoirs and a keystone round
# the recess's head; the architrave, dentils and cornice; the end pavilion standing forward and taller, the tower
# with its doorway, belfry openings, quoins and slate pyramid; the five-storey hydrogen plant beside it, every
# window recessed with its glazing, lintel and sill. Slate roofs laid in courses, hip and ridge rolls, gutters, the
# louvred lantern along the hall's ridge. Behind it the ten penstocks, round steel pipes with their flanges and
# collars on concrete saddles and anchor blocks, run straight down the steep slope from the valve house at the
# top, a stair beside them. The gorge: the river in its rocky bed with boulders and white water, the rock face
# under the shelf in beds and joints with mossy ledges, talus at its foot, the parapet along its brink, and the
# suspension bridge across to the hill opposite. On the valley floor the railway on ballast, sleepers and rails,
# its electric locomotive and wagons, ending at its buffer stop; a row of Rjukan's two-storey wooden workers'
# houses with real windows, doors, porches, chimneys and slate roofs, their gardens behind picket fences. Spruce
# and birch in groups on the valley sides, tussocks, people.
# Run: blender -b --factory-startup -P rjukan.py -- rjukan-1024.png 1024 rjukan.blend [samples]
import bisect, math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hq
from hq import *
from parts import *
from scenery import _tussock, _block
from mathutils import Vector, Matrix, noise as mnoise

setup(base=False)
S = 0.024
OY = 10.0                                              # the tile's middle, in the plan
PL = Plan(S, origin=(0.0, OY))
REACH = PL.reach
K = Kit(PL)
rng = random.Random(1911)
ROT = math.radians(-4.0)                               # the scene turned on the tile at the end
_ca = math.atan2(-math.cos(math.radians(32.0)), -math.sin(math.radians(32.0))) - ROT
CAMX, CAMY = math.cos(_ca), math.sin(_ca)              # towards the camera, in the plan
TAN_EL = math.tan(math.radians(24.0))


def nz(a, b=0.0, c=0.0):
    return mnoise.noise(Vector((a, b, c)))


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def T(X, Y, Z=0.0):
    return tuple(PL.p(X, Y, Z))


# ------------------------------------------------------------------ materials
def fac(mat, size, stretch=1.0, detail=3.0, seed=0.0):
    """Noise over the model, its features about `size` metres across and `stretch` times as tall."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (size * S), 1.0 / (size * S), 1.0 / (size * stretch * S))
    mp.inputs['Location'].default_value = (seed, 2.0 * seed, 0.5 * seed)
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], mp.inputs['Vector'])
    t = n.new('ShaderNodeTexNoise')
    t.inputs['Detail'].default_value = detail
    l.new(mp.outputs['Vector'], t.inputs['Vector'])
    return t.outputs['Fac']


def tint(mat, src, lo, hi, amount, colour):
    """Mixes `colour` into the base colour where src runs from lo to hi, up to `amount`."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(src, r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = lo, hi
    r.inputs['To Max'].default_value = amount
    base_ = n['Principled BSDF'].inputs['Base Color']
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    l.new(r.outputs['Result'], m.inputs['Factor'])
    if base_.links:
        l.new(base_.links[0].from_socket, m.inputs[6])
    else:
        m.inputs[6].default_value = base_.default_value
    m.inputs[7].default_value = lin(colour)
    l.new(m.outputs[2], base_)
    return mat


def mat(name, base, rough=0.8, vary=None, vs=2.0, bump=0.0, bs=0.3, metallic=0.0, coat=0.0, ao=None):
    """A material with its mottle `vs` and bump `bs` metres across; darkened in its hollows when `ao`."""
    m = material(name, base, rough, vary=vary, vary_scale=1.0 / (vs * S), bump=bump, bump_scale=1.0 / (bs * S), metallic=metallic, coat=coat)
    return cavity(m, 0.012, ao) if ao else m


def gneiss(name, base, light):
    """The gorge's grey gneiss: weathered brown in patches, crusted with pale lichen, streaked dark where water runs."""
    m = material(name, base, 0.86, vary=light, vary_scale=1.0 / (3.0 * S), bump=0.55, bump_scale=1.0 / (0.25 * S))
    tint(m, fac(m, 5.0, 1.0, 3.0, 4.0), 0.55, 0.68, 0.45, '#7a6a55')
    tint(m, fac(m, 1.2, 1.0, 4.0, 5.0), 0.58, 0.67, 0.55, '#b2b39f')
    tint(m, fac(m, 0.7, 8.0, 2.0, 6.0), 0.6, 0.7, 0.45, '#4b4945')
    return cavity(m, 0.02, 0.45)


MATS = {
    'wall': cavity(ashlar('rjWall', '#8d8981', '#b8b4ab', '#85817a', 1.25, 0.55, S), 0.012, 0.5),
    'trim': mat('rjTrim', '#aca89f', 0.72, vary='#a29e95', vs=2.5, bump=0.08, bs=0.3, ao=0.5),
    'plinth': cavity(rubble('rjPlinth', '#7d756d', '#a29b91', 0.95, 0.5, S, vary='#6f6861', joint=0.07), 0.012, 0.5),
    'slate': mat('rjSlate', '#4b5259', 0.55, vary='#424850', vs=2.5, bump=0.12, bs=0.2, ao=0.6),
    'lead': mat('rjLead', '#6f777e', 0.45, metallic=0.35),
    'glass': mat('rjGlass', '#2f3d46', 0.14, vary='#3a4a54', vs=1.5, coat=0.6),
    'bar': mat('rjBar', '#d9d6ce', 0.6),
    'dark': mat('rjDark', '#34373a', 0.9),
    'louvre': mat('rjLouvre', '#6b6660', 0.8),
    'door': mat('rjDoor', '#4f3f31', 0.62, vary='#46372a', vs=0.6),
    'render': mat('rjRender', '#c6c0b3', 0.85, vary='#bcb6a8', vs=3.0, bump=0.1, bs=0.2, ao=0.5),
    'rtrim': mat('rjRenderTrim', '#d8d3c8', 0.8, ao=0.5),
    'concrete': mat('rjConcrete', '#a6a299', 0.88, vary='#9a968d', vs=2.0, bump=0.15, bs=0.2, ao=0.5),
    'pipe': mat('rjPipe', '#4f5251', 0.8, vary='#5e5b54', vs=3.0, bump=0.12, bs=0.5, metallic=0.1),      # weathered steel, matte
    'collar': mat('rjCollar', '#4d504f', 0.78, vary='#5a5852', vs=2.0, metallic=0.1),
    'steel': mat('rjSteel', '#56606a', 0.5, metallic=0.5),
    'deck': mat('rjDeck', '#7d6b57', 0.8, vary='#6f5e4b', vs=0.8),
    'ballast': mat('rjBallast', '#8b857b', 0.95, vary='#7c766c', vs=0.4, bump=0.4, bs=0.08),
    'sleeper': mat('rjSleeper', '#5d5046', 0.85),
    'rail': mat('rjRail', '#8a8c8e', 0.32, metallic=0.7),
    'loco': mat('rjLoco', '#3f5a48', 0.55),
    'wagonA': boarded(mat('rjWagonA', '#6a5544', 0.75), 0.22 * S, strength=0.25, gap=0.2),
    'wagonB': boarded(mat('rjWagonB', '#55625a', 0.75), 0.22 * S, strength=0.25, gap=0.2),
    'wagonC': boarded(mat('rjWagonC', '#7b7d7c', 0.75), 0.22 * S, strength=0.25, gap=0.2),
    'under': mat('rjUnder', '#3a3c3e', 0.7),
    'wheel': mat('rjWheel', '#46484a', 0.5, metallic=0.5),
    'roofg': mat('rjRoofGrey', '#6a6e72', 0.6),
    'htrim': mat('rjHouseTrim', '#f1eee6', 0.7),
    'hglass': mat('rjHouseGlass', '#3e4e5a', 0.18, coat=0.5),
    'hroof': mat('rjHouseRoof', '#53595f', 0.6, vary='#4b5157', vs=2.0, bump=0.1, bs=0.2, ao=0.6),
    'chim': mat('rjChimney', '#a39b90', 0.85, ao=0.5),
    'found': mat('rjFound', '#8f8a82', 0.85, vary='#827d75', vs=0.8, bump=0.2, bs=0.2),
    'fence': mat('rjFence', '#ebe7dd', 0.7),
    'path': mat('rjPath', '#b2aa98', 0.95, vary='#a39b89', vs=0.6, bump=0.3, bs=0.1),
    'iron': mat('rjIron', '#3e4245', 0.5, metallic=0.4),
    'lampGlass': mat('rjLampGlass', '#f0e6c6', 0.3),
    'foam': mat('rjFoam', '#e4ecec', 0.55),
    'finial': mat('rjFinial', '#7c8388', 0.35, metallic=0.6),
}
for k, col in enumerate(('#ebe6d8', '#d9b862', '#a7bb98', '#93a8b5')):     # the workers' houses' paints: white, ochre, green, blue
    MATS[f'h{k}'] = boarded(mat(f'rjHouse{k}', col, 0.8), 0.2 * S, strength=0.25, gap=0.2)
ROCKS = [gneiss('rjRockA', '#7d7a74', '#8a867f'), gneiss('rjRockB', '#86827a', '#948f87'), gneiss('rjRockC', '#6f6c67', '#7b7872')]
MOSS = material('rjMoss', '#6c7f47', 0.92, vary='#7f8b55', vary_scale=1.0 / (1.5 * S), bump=0.4, bump_scale=1.0 / (0.15 * S))
STONES = [gneiss('rjStoneA', '#8a8780', '#97938b'), gneiss('rjStoneB', '#77746e', '#85817a')]

meadow = material('rjMeadow', '#6d9343', 0.93, vary='#7a9e4b', vary_scale=1.0 / (4.0 * S), bump=0.35, bump_scale=1.0 / (0.3 * S))
tint(meadow, fac(meadow, 6.0, 1.0, 3.0, 1.0), 0.55, 0.68, 0.4, '#97985a')
tint(meadow, fac(meadow, 2.5, 1.0, 3.0, 2.0), 0.57, 0.7, 0.4, '#5c8738')
forest_floor = material('rjForestFloor', '#55603a', 0.95, vary='#626b40', vary_scale=1.0 / (2.0 * S), bump=0.4, bump_scale=1.0 / (0.2 * S))
tint(forest_floor, fac(forest_floor, 3.0, 1.0, 3.0, 3.0), 0.55, 0.68, 0.45, '#6b5d43')
rough = material('rjRough', '#7a9249', 0.94, vary='#869a52', vary_scale=1.0 / (2.0 * S), bump=0.45, bump_scale=1.0 / (0.2 * S))
tint(rough, fac(rough, 2.2, 1.0, 3.0, 7.0), 0.58, 0.68, 0.55, '#8f8a78')
water = material('rjWater', '#40767c', 0.07, vary='#4c858a', vary_scale=1.0 / (3.0 * S), bump=0.06, bump_scale=1.0 / (0.6 * S), coat=0.7)
bank = material('rjBank', '#9a9489', 0.95, vary='#86817a', vary_scale=1.0 / (0.5 * S), bump=0.6, bump_scale=1.0 / (0.12 * S))
setts = cavity(ashlar('rjSetts', '#9e998f', '#77736c', '#948f85', 0.5, 0.32, S), 0.01, 0.6)
GROUND = [meadow, forest_floor, ROCKS[0], water, bank, setts, rough, MATS['path']]
W_MEADOW, W_FOREST, W_ROCK, W_WATER, W_BANK, W_SETTS, W_ROUGH, W_PATH = range(8)

# ------------------------------------------------------------------ the ground: the valley floor, the gorge, the shelf, the slope up to the valve house
ZL, ZP = 12.0, 34.0                                    # the shelf Vemork stands on; the top of the penstocks
YS0, YS1 = 20.0, 37.0                                  # the penstocks' slope between them
RIV, NW, TZ = 4.2, 1.4, 0.9                            # the river's half width, the rock face's run, the valley floor
BX = 34.0                                              # the suspension bridge's line
HILL = (34.0, -23.0)                                   # the hill across the gorge the bridge lands on


def yr(X):
    return -13.0 + 1.2 * math.sin(X / 14.0 + 0.5)


def brink(X):
    return yr(X) + RIV + NW


def shelf(X, Y):
    """The north side: the shelf, the slope of the penstocks, the plateau at the top; the woods rolling a little."""
    if Y < YS0:
        z = ZL
    elif Y < YS1:
        z = ZL + (ZP - ZL) * (Y - YS0) / (YS1 - YS0)
    else:
        z = ZP
    if Y > YS0 - 3.0 and abs(X) > 21.0:
        z += 1.4 * nz(X / 11.0, Y / 11.0, 0.7) * smooth((abs(X) - 21.0) / 6.0) * smooth((Y - YS0 + 3.0) / 4.0)
    return z


def hill(X, Y):
    d = math.hypot((X - HILL[0]) / 1.15, Y - HILL[1])
    return TZ + (ZL - TZ) * smooth((13.5 - d) / 8.0)


def H0(X, Y):
    d = Y - yr(X)
    if d >= RIV:
        return shelf(X, Y) * min(1.0, (d - RIV) / NW)
    if d > -RIV:
        return 0.0
    e = -RIV - d                                       # out from the water's edge on the south side
    low = TZ * smooth(e / 1.3)
    hz = hill(X, Y)
    if hz > TZ:
        hz = min(hz, max(low, TZ + (e - 0.3) * 9.0))   # the hill's steep face to the gorge
    return max(low, hz)


def H(X, Y):
    """The ground's height in metres; whatever stands up comes down to the turf's top over a band inside the rim."""
    h = H0(X, Y)
    r = math.hypot(X, Y - OY)
    return h * smooth((REACH - 0.6 - r) / (4.0 + 0.3 * h))


def ground_at(y):
    """The penstocks' ground along their line."""
    return shelf(0.0, y)


VH = (-15.5, 15.5, 39.5, 46.0)                         # the valve house


def in_forest(X, Y):
    if Y > brink(X) + 2.0:
        return abs(X) > 44.0 or (Y > YS0 + 0.5 and abs(X) > 20.0) or Y > VH[3] + 2.5
    if Y > yr(X) - RIV - 2.0:
        return False
    if abs(X - BX) < 4.5 and Y > -29.0:
        return False
    return hill(X, Y) > 3.0 or X < -36.0 or (X > 19.0 and Y < -27.0)


def pick(z, nzf, x, y):
    X, Y = x / S, y / S + OY
    zm = z / S
    d = Y - yr(X)
    if abs(d) < RIV + 0.05 and zm < 0.1:
        return W_WATER
    if d < 0.0:
        if d > -RIV - 1.9:
            return W_BANK
        if nzf < 0.42:
            return W_ROCK
        return W_FOREST if hill(X, Y) > 4.0 and in_forest(X, Y) else W_MEADOW
    if abs(X) < 19.5 and YS0 - 0.3 < Y < YS1 + 0.6 and zm > ZL - 0.5:
        return W_ROUGH                                 # grass between the penstocks, however steep
    if nzf < 0.62:
        return W_ROCK
    if d > 0.0 and zm > ZL - 1.5:
        if Y < YS0 + 0.3 and -44.0 < X < 44.0:
            return W_SETTS
        if abs(X) < 19.5 and Y < YS1 + 0.6:
            return W_ROUGH
        if abs(X) < 19.5 and Y < VH[3] + 2.5:
            return W_PATH
    if in_forest(X, Y):
        return W_FOREST
    return W_MEADOW


land = ground_tile(lambda x, y: H(x / S, y / S + OY) * S, GROUND, pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)


# ------------------------------------------------------------------ shapes in a wall's plane (u along the wall, z up, d out)
def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def tidy(pts):
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) > 1e-5 or abs(p[1] - out[-1][1]) > 1e-5:
            out.append(p)
    while len(out) > 1 and abs(out[0][0] - out[-1][0]) < 1e-5 and abs(out[0][1] - out[-1][1]) < 1e-5:
        out.pop()
    return out


def area2(pts):
    return 0.5 * sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))


def head(uc, w, h1, shape, n=16):
    """An opening's head from its left springing (uc - w/2, h1) over to its right."""
    hw = w / 2
    if shape == 'rect':
        return [(uc - hw, h1), (uc + hw, h1)]
    if shape == 'round':
        return [(uc - hw * math.cos(math.pi * k / n), h1 + hw * math.sin(math.pi * k / n)) for k in range(n + 1)]
    rs = 0.18 * w                                      # 'seg': a segmental head
    R = (hw * hw + rs * rs) / (2 * rs)
    a0 = math.asin(hw / R)
    return [(uc + R * math.sin(-a0 + 2 * a0 * k / n), h1 + rs - R + R * math.cos(-a0 + 2 * a0 * k / n)) for k in range(n + 1)]


def rise_of(w, shape):
    return {'rect': 0.0, 'round': w / 2}.get(shape, 0.18 * w)


def outline(uc, w, h0, h1, shape, grow=0.0):
    return tidy([(uc - w / 2 - grow, h0 - grow), (uc + w / 2 + grow, h0 - grow)] + head(uc, w + 2 * grow, h1 + (grow if shape == 'rect' else 0.0), shape)[::-1])


def band_u(uc, wo, wi, z0, ho, hi, shape):
    """The band between an outer opening (wo wide, springing at ho) and an inner one (wi, hi), open at z0."""
    return tidy([(uc - wo / 2, z0)] + head(uc, wo, ho, shape) + [(uc + wo / 2, z0), (uc + wi / 2, z0)] + head(uc, wi, hi, shape)[::-1] + [(uc - wi / 2, z0)])


def frame(A, B):
    (ax, ay), (bx, by) = A, B
    L = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L, (by - ay) / L
    return ((ax + bx) / 2, (ay + by) / 2, uy, -ux, L)


def R(role, w, d0, d1, prof):
    K.relief(role, w[0], w[1], w[2], w[3], d0, d1, prof)


def at(w, u, d=0.0):
    cx, cy, nx, ny = w[:4]
    return cx - ny * u + nx * d, cy + nx * u + ny * d


def side(x0, y0, x1, y1, face, ext):
    """A rectangle's face as its two ends, run so its outward normal is on the right, stretched `ext` past its corners."""
    return {'S': ((x0 - ext, y0), (x1 + ext, y0)), 'E': ((x1, y0 - ext), (x1, y1 + ext)),
            'N': ((x1 + ext, y1), (x0 - ext, y1)), 'W': ((x0, y1 + ext), (x0, y0 - ext))}[face]


def pierce(role, A, B, zb, zt, d0, d1, holes):
    """A wall's skin from A to B (its outward normal to the right), d0 to d1 about its face, pierced right through by
    its holes (u from the wall's middle, width, sill, springing, shape)."""
    w = frame(A, B)
    L = w[4]

    def piece(poly):
        poly = tidy(poly)
        if len(poly) >= 3 and abs(area2(poly)) > 1e-4:
            R(role, w, d0, d1, poly)
    cols = []
    for o in sorted(holes, key=lambda o: o[0]):
        a, b = o[0] - o[1] / 2 - 0.06, o[0] + o[1] / 2 + 0.06
        if cols and a < cols[-1][1]:
            cols[-1][1] = max(cols[-1][1], b)
            cols[-1][2].append(o)
        else:
            cols.append([a, b, [o]])
    lo, hi = -L / 2, L / 2
    cur = lo
    for a, b, col in cols:
        a, b = max(a, lo), min(b, hi)
        if a > cur + 1e-4:
            piece(quad(cur, zb, a, zt))
        prev = [(a, zb), (b, zb)]
        for uc, ww, z0, z1, shape in sorted(col, key=lambda o: o[2]):
            piece([(a, prev[0][1])] + prev + [(b, prev[-1][1]), (b, z0), (uc + ww / 2, z0), (uc - ww / 2, z0), (a, z0)])
            piece(quad(a, z0, uc - ww / 2, z1))
            piece(quad(uc + ww / 2, z0, b, z1))
            prev = head(uc, ww, z1, shape)
            prev = [(a, z1)] + prev + [(b, z1)]
        piece(prev + [(b, zt), (a, zt)])
        cur = b
    if hi > cur + 1e-4:
        piece(quad(cur, zb, hi, zt))
    return w


def offset_ring(outline_, d):
    return offset_outline(outline_, d)


def ring_band(role, out, z0, z1, d_in, d_out, gaps=None):
    """A moulding round a block (its outline counter-clockwise) from d_in to d_out about its walls; `gaps` {edge: (a, b)}
    leaves an edge open between a and b metres along it (a doorway through a plinth)."""
    inner, outer = offset_ring(out, d_in), offset_ring(out, d_out)
    n = len(out)
    for k in range(n):
        j = (k + 1) % n
        if gaps and k in gaps:
            (ax, ay), (bx, by) = out[k], out[j]
            L = math.hypot(bx - ax, by - ay)
            ux, uy = (bx - ax) / L, (by - ay) / L
            nx, ny = uy, -ux
            a, b = gaps[k]
            ia = (ax + ux * a + nx * d_in, ay + uy * a + ny * d_in)
            oa = (ax + ux * a + nx * d_out, ay + uy * a + ny * d_out)
            ib = (ax + ux * b + nx * d_in, ay + uy * b + ny * d_in)
            ob = (ax + ux * b + nx * d_out, ay + uy * b + ny * d_out)
            K.solid(role, [inner[k], ia, oa, outer[k]], z0, z1)
            K.solid(role, [ib, inner[j], outer[j], ob], z0, z1)
        else:
            K.solid(role, [inner[k], inner[j], outer[j], outer[k]], z0, z1)


def rect_pts(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def ring_loft(role, rings):
    """Closed rings of plan points (x, y, z) joined into one solid, capped at both ends."""
    bm = K.bm(role)
    vs = [[bm.verts.new(PL.p(x, y, z)) for x, y, z in r] for r in rings]
    n = len(vs[0])
    bm.faces.new(vs[0][::-1])
    bm.faces.new(vs[-1])
    for a, b in zip(vs, vs[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))


def rod(role, a, b, w, h):
    """A bar w x h from a to b (plan metres with z), its h kept upright."""
    A, B = PL.p(*a), PL.p(*b)
    v = B - A
    sd = v.cross(Vector((0, 0, 1)))
    if sd.length < 1e-9:
        sd = Vector((1, 0, 0))
    sd.normalize()
    up = sd.cross(v).normalized()
    sw, sh = sd * (w * S / 2), up * (h * S / 2)
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(A + p) for p in (-sw - sh, sw - sh, sw + sh, -sw + sh)], [bm.verts.new(B + p) for p in (-sw - sh, sw - sh, sw + sh, -sw + sh)])


def cyl(role, X, Y, Z, axis, r, length, segs=16):
    """A cylinder about (X, Y, Z) along 'x', 'y', 'z' or a plan vector."""
    if axis == 'x':
        rot = Matrix.Rotation(math.pi / 2, 4, 'Y')
    elif axis == 'y':
        rot = Matrix.Rotation(math.pi / 2, 4, 'X')
    elif axis == 'z':
        rot = Matrix.Identity(4)
    else:
        rot = Vector(axis).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(K.bm(role), cap_ends=True, cap_tris=False, segments=segs, radius1=r * S, radius2=r * S, depth=length * S,
                          matrix=Matrix.Translation(PL.p(X, Y, Z)) @ rot)


def hip_slate(x0, y0, x1, y1, z, rise, over=1.1, course=0.62, lip=0.13, role='slate', rolls='lead'):
    """A hipped (or pyramid) slate roof over a rectangle: its slates in courses, each standing proud of the one above,
    the fascia at its eaves, lead rolls on the hips and the ridge, a gutter round the eaves. Returns the ridge's top."""
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    smax = min(xb - xa, yb - ya) / 2 - 0.03
    n = max(3, int(round(math.hypot(smax, rise) / course)))

    def rect(s, zz):
        return [(xa + s, ya + s, zz), (xb - s, ya + s, zz), (xb - s, yb - s, zz), (xa + s, yb - s, zz)]
    rings = [rect(0.0, z - 0.32)]
    for k in range(n):
        rings.append(rect(smax * k / n, z + rise * k / n + lip))
        rings.append(rect(smax * (k + 1) / n, z + rise * (k + 1) / n))
    ring_loft(role, rings)
    zt = z + rise
    cx, cy = (xa + xb) / 2, (ya + yb) / 2
    if xb - xa > yb - ya + 0.1:
        ends = [(xa + smax, cy), (xb - smax, cy)]
    elif yb - ya > xb - xa + 0.1:
        ends = [(cx, ya + smax), (cx, yb - smax)]
    else:
        ends = [(cx, cy), (cx, cy)]
    for px, py in ((xa, ya), (xb, ya), (xb, yb), (xa, yb)):
        ex, ey = min(ends, key=lambda e: math.hypot(e[0] - px, e[1] - py))
        sx, sy = (1 if ex > px else -1), (1 if ey > py else -1)
        rod(rolls, (px + 0.08 * sx, py + 0.08 * sy, z + lip + 0.06), (ex, ey, zt + 0.1), 0.3, 0.24)
    if ends[0] != ends[1]:
        rod(rolls, (ends[0][0], ends[0][1], zt + 0.12), (ends[1][0], ends[1][1], zt + 0.12), 0.36, 0.3)
    g = 0.14
    for (px, py), (qx, qy) in zip(((xa - g, ya - g), (xb + g, ya - g), (xb + g, yb + g), (xa - g, yb + g)),
                                  ((xb + g, ya - g), (xb + g, yb + g), (xa - g, yb + g), (xa - g, ya - g))):
        rod(rolls, (px, py, z - 0.05), (qx, qy, z - 0.05), 0.24, 0.24)
    return zt


# ------------------------------------------------------------------ the fillings of the openings, each set back in its reveal
def f_arch_window(w, uc, ww, z0, zs, back, front, mullions=3, transom=1.05):
    """A tall round-arched window: its frame and glass at the back of the reveal, iron glazing bars in a grid with an arc
    and radials in its head, the stone sill standing out at its foot."""
    hw = ww / 2
    R('glass', w, back - 0.03, back + 0.03, outline(uc, ww + 0.04, z0 - 0.02, zs, 'round'))
    R('bar', w, back - 0.02, back + 0.2, band_u(uc, ww + 0.03, ww - 0.28, z0 - 0.02, zs, zs, 'round'))
    wi = ww - 0.28
    for k in range(1, mullions + 1):
        u = uc - wi / 2 + wi * k / (mullions + 1)
        top = zs + math.sqrt(max(0.0, (wi / 2) ** 2 - (u - uc) ** 2))
        R('bar', w, back, back + 0.14, quad(u - 0.08, z0, u + 0.08, top - 0.03))
    z = z0 + transom
    while z < zs - 0.35:
        R('bar', w, back, back + 0.14, quad(uc - wi / 2, z - 0.07, uc + wi / 2, z + 0.07))
        z += transom
    R('bar', w, back, back + 0.17, quad(uc - wi / 2, zs - 0.1, uc + wi / 2, zs + 0.1))
    ri = wi * 0.3
    R('bar', w, back, back + 0.14, band_u(uc, 2 * ri + 0.16, 2 * ri - 0.16, zs, zs, zs, 'round'))
    for a in (30.0, 60.0, 90.0, 120.0, 150.0):
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        r0, r1 = ri, wi / 2 - 0.02
        R('bar', w, back, back + 0.14, [(uc + r0 * c + 0.07 * s_, zs + r0 * s_ - 0.07 * c), (uc + r1 * c + 0.07 * s_, zs + r1 * s_ - 0.07 * c),
                                        (uc + r1 * c - 0.07 * s_, zs + r1 * s_ + 0.07 * c), (uc + r0 * c - 0.07 * s_, zs + r0 * s_ + 0.07 * c)])
    R('trim', w, back - 0.02, front + 0.22, quad(uc - hw - 0.18, z0 - 0.3, uc + hw + 0.18, z0 + 0.05))


def f_voussoirs(w, uc, W, zs, d0=-0.06, d1=0.15, long_=0.62, short=0.45, n=13, key=0.95):
    """Voussoirs round an arch, long and short by turns, its keystone standing out further; impost blocks at its springing."""
    r = W / 2
    gap = 0.012
    for k in range(n):
        if k == n // 2:
            continue
        a0, a1 = math.pi * k / n + gap, math.pi * (k + 1) / n - gap
        ro = r + (long_ if k % 2 == 0 else short)
        pts = [(uc - r * math.cos(a0 + (a1 - a0) * t / 3), zs + r * math.sin(a0 + (a1 - a0) * t / 3)) for t in range(4)]
        pts += [(uc - ro * math.cos(a1 - (a1 - a0) * t / 3), zs + ro * math.sin(a1 - (a1 - a0) * t / 3)) for t in range(4)]
        R('trim', w, d0, d1, pts)
    hk = r * math.sin(math.pi / (2 * n)) + 0.04
    R('trim', w, d0, d1 + 0.18, [(uc - hk, zs + r - 0.04), (uc + hk, zs + r - 0.04), (uc + hk * 1.5, zs + r + key), (uc - hk * 1.5, zs + r + key)])
    for s_ in (-1, 1):
        u0, u1 = sorted((uc + s_ * (r - 0.03), uc + s_ * (r + long_ + 0.08)))
        R('trim', w, d0, d1 + 0.05, quad(u0, zs - 0.38, u1, zs + 0.02))


def f_rect_window(w, uc, ww, z0, z1, back, cols=3, rows=3, frame='rtrim', sill='rtrim', lintel=True, shape='rect'):
    """A window cut into a wall: its frame and glass at the back of the reveal with glazing bars, a sill standing out at
    its foot and a lintel over its head."""
    hw = ww / 2
    top = z1 + rise_of(ww, shape)
    R('glass', w, back - 0.03, back + 0.03, outline(uc, ww + 0.04, z0 - 0.02, z1, shape))
    R('bar', w, back - 0.02, back + 0.16, band_u(uc, ww + 0.03, ww - 0.22, z0 - 0.02, z1 + (0.0 if shape != 'rect' else 0.02), z1 - (0.11 if shape == 'rect' else 0.0), shape))
    wi = ww - 0.22
    for k in range(1, cols):
        u = uc - wi / 2 + wi * k / cols
        R('bar', w, back, back + 0.12, quad(u - 0.07, z0, u + 0.07, top - 0.05))
    for k in range(1, rows):
        z = z0 + (z1 - z0) * k / rows
        R('bar', w, back, back + 0.12, quad(uc - wi / 2, z - 0.06, uc + wi / 2, z + 0.06))
    R(sill, w, back - 0.02, 0.2, quad(uc - hw - 0.16, z0 - 0.22, uc + hw + 0.16, z0 + 0.04))
    if lintel:
        R(frame, w, -0.05, 0.12, quad(uc - hw - 0.25, top + 0.02, uc + hw + 0.25, top + 0.36))


def f_door(w, uc, ww, z0, zs, back, shape='round', leaf_top=None, frame='trim', fan_bars=True):
    """A door set back in its reveal: two leaves with raised panels, the fanlight over them with its bars."""
    hw = ww / 2
    lz = zs if leaf_top is None else leaf_top
    R('door', w, back - 0.03, back + 0.06, quad(uc - hw - 0.02, z0 - 0.02, uc + hw + 0.02, lz))
    R('door', w, back - 0.02, back + 0.12, quad(uc - 0.04, z0, uc + 0.04, lz))
    hh = lz - z0
    for s_ in (-1, 1):
        u0, u1 = sorted((uc + s_ * 0.14, uc + s_ * (hw - 0.14)))
        R('door', w, back - 0.02, back + 0.13, quad(u0, z0 + 0.25, u1, z0 + 0.42 * hh))
        R('door', w, back - 0.02, back + 0.13, quad(u0, z0 + 0.52 * hh, u1, lz - 0.2))
    R('bar', w, back - 0.02, back + 0.14, quad(uc - hw - 0.02, lz - 0.02, uc + hw + 0.02, lz + 0.12))
    R('glass', w, back - 0.03, back + 0.03, outline(uc, ww + 0.04, lz, zs, shape) if shape != 'rect' else quad(uc - hw - 0.02, lz, uc + hw + 0.02, zs + 0.02))
    if fan_bars and shape == 'round':
        for a in (36.0, 72.0, 108.0, 144.0):
            c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
            R('bar', w, back, back + 0.12, [(uc + 0.06 * s_, lz + 0.1), (uc + hw * c + 0.06 * s_, zs + hw * s_ - 0.06 * c),
                                            (uc + hw * c - 0.06 * s_, zs + hw * s_ + 0.06 * c), (uc - 0.06 * s_, lz + 0.1)])


def f_louvre(w, uc, ww, z0, zs, back):
    """A belfry opening: the sill, louvre boards slanting across it, the dark behind them."""
    R('dark', w, back - 0.03, back + 0.03, outline(uc, ww + 0.04, z0 - 0.02, zs, 'round'))
    z = z0 + 0.3
    while z < zs + ww * 0.35:
        hw = ww / 2 if z < zs else math.sqrt(max(0.0, (ww / 2) ** 2 - (z - zs) ** 2))
        if hw > 0.15:
            R('louvre', w, back, back + 0.42, quad(uc - hw - 0.02, z, uc + hw + 0.02, z + 0.13))
        z += 0.42
    R('trim', w, back - 0.02, 0.22, quad(uc - ww / 2 - 0.14, z0 - 0.26, uc + ww / 2 + 0.14, z0 + 0.04))


def quoins(x, y, sx, sy, z0, z1, step=0.82):
    """Quoins up a corner (sx, sy point out of it): blocks long and short by turns on each face, standing proud."""
    k = 0
    z = z0
    while z + step - 0.08 < z1:
        la, lb = (1.15, 0.62) if k % 2 == 0 else (0.62, 1.15)
        xa, xb = sorted((x + sx * 0.12, x - sx * la))
        ya, yb = sorted((y + sy * 0.12, y - sy * lb))
        K.box('trim', xa, ya, xb, yb, z, z + step - 0.08)
        z += step
        k += 1


def entablature(out, top, k=1.0, dentil_edges=(), off=0.0):
    """The architrave, the bed mould, a row of dentils on the edges given, the corona and the cymatium, its top at `top`."""
    ring_band('trim', out, top - 1.5 * k + off, top - 1.12 * k + off, -0.05, 0.3 * k)
    ring_band('trim', out, top - 0.97 * k + off, top - 0.85 * k + off, -0.05, 0.42 * k)
    ring_band('trim', out, top - 0.55 * k + off, top - 0.17 * k + off, -0.05, 0.85 * k)
    ring_band('trim', out, top - 0.17 * k + off, top + off, -0.05, 1.0 * k)
    n = len(out)
    for e in dentil_edges:
        w = frame(out[e], out[(e + 1) % n])
        L = w[4]
        m = int((L - 0.6) / (0.62 * k))
        for j in range(m + 1):
            u = -L / 2 + 0.3 + (L - 0.6) * j / max(1, m)
            R('trim', w, -0.05, 0.5 * k, quad(u - 0.14 * k, top - 0.87 * k + off, u + 0.14 * k, top - 0.53 * k + off))


def plinth(out, z0, z1, off=0.0, gaps=None, role='plinth'):
    """A tall rough plinth and its stepped cap."""
    ring_band(role, out, z0, z1 - 0.3 + off, -0.1, 0.6, gaps)
    ring_band('trim', out, z1 - 0.3 + off, z1 - 0.15 + off, -0.1, 0.66, gaps)
    ring_band('trim', out, z1 - 0.15 + off, z1 + off, -0.1, 0.5, gaps)


# ================================================================== Vemork power station
HX0, HX1, HY0, HY1 = -32.0, 14.0, -3.0, 15.0           # the machine hall
EAVE = ZL + 15.5
NB = 10
BAY = (HX1 - HX0) / NB
TO, TI = 0.45, 1.35                                    # the recessed face's depth, the wall's whole depth
PX0, PX1, PY0, PY1, PE = -40.0, -32.0, -4.0, 16.0, ZL + 17.5      # the end pavilion
TX0, TX1, TY0, TY1, TE = 14.0, 21.0, -3.5, 3.5, ZL + 27.0         # the tower
GX0, GX1, GY0, GY1, GE = 14.0, 40.0, -1.0, 13.0, ZL + 18.5        # the hydrogen plant

# ---- the machine hall: the bays' tall recesses in the outer face, the windows cut deeper in them
hall = rect_pts(HX0, HY0, HX1, HY1)
K.box('wall', HX0 - 0.3, HY0 + TI, HX1 + 0.3, HY1, ZL - 0.8, EAVE - 0.05)
plinth(hall, ZL - 0.8, ZL + 2.85)
bays = [HX0 + BAY * (k + 0.5) for k in range(NB)]
mid = (HX0 + HX1) / 2
REC_W, REC_S, WIN_W, WIN_S = 3.3, ZL + 11.8, 2.4, ZL + 11.3
wf = pierce('wall', *side(HX0, HY0, HX1, HY1, 'S', 0.02), ZL + 2.5, EAVE - 0.02, -TO - 0.05, 0.0, [(x - mid, REC_W, ZL + 2.9, REC_S, 'round') for x in bays])
pierce('wall', *side(HX0, HY0, HX1, HY1, 'S', -0.04), ZL + 2.5, EAVE - 0.02, -TI - 0.05, -TO, [(x - mid, WIN_W, ZL + 3.6, WIN_S, 'round') for x in bays])
for x in bays:
    u = x - mid
    f_arch_window(wf, u, WIN_W, ZL + 3.6, WIN_S, -TI, -TO)
    f_voussoirs(wf, u, REC_W, REC_S)
for k in range(1, NB):                                 # pilasters between the bays, with bases and capitals
    u = HX0 + BAY * k - mid
    R('trim', wf, -0.05, 0.26, quad(u - 0.36, ZL + 2.8, u + 0.36, ZL + 13.6))
    R('trim', wf, -0.05, 0.36, quad(u - 0.48, ZL + 2.8, u + 0.48, ZL + 3.35))
    R('trim', wf, -0.05, 0.38, quad(u - 0.5, ZL + 13.3, u + 0.5, ZL + 13.72))
    R('trim', wf, -0.05, 0.44, quad(u - 0.56, ZL + 13.72, u + 0.56, ZL + 13.98))
entablature(hall, EAVE, 1.0, dentil_edges=(0,))
hall_top = hip_slate(HX0, HY0, HX1, HY1, EAVE, 5.8, over=1.15)
# the louvred lantern along the ridge
LX0, LX1, LCY = -18.0, 0.0, (HY0 + HY1) / 2
K.box('dark', LX0 + 0.2, LCY - 1.15, LX1 - 0.2, LCY + 1.15, hall_top - 0.8, hall_top + 1.4)
for x in (LX0, LX1):
    K.box('slate', x - 0.12, LCY - 1.35, x + 0.12, LCY + 1.35, hall_top - 0.6, hall_top + 1.45)
for s_ in (-1, 1):
    for j in range(4):
        z = hall_top + 0.05 + 0.33 * j
        K.box('louvre', LX0 + 0.1, LCY + s_ * 1.15 - 0.16, LX1 - 0.1, LCY + s_ * 1.15 + 0.16, z, z + 0.14)
    for x in [LX0 + 1.5 * j for j in range(1, 12)]:
        K.box('slate', x - 0.08, LCY + s_ * 1.15 - 0.2, x + 0.08, LCY + s_ * 1.15 + 0.2, hall_top - 0.3, hall_top + 1.42)
K.prism_x('slate', LX0 - 0.4, LX1 + 0.4, coursed_profile(LCY - 1.75, LCY + 1.75, hall_top + 1.38, LCY, hall_top + 2.25, 3, 0.1))
rod('lead', (LX0 - 0.4, LCY, hall_top + 2.3), (LX1 + 0.4, LCY, hall_top + 2.3), 0.3, 0.25)

# ---- the end pavilion, standing forward and taller
pav = rect_pts(PX0, PY0, PX1, PY1)
K.box('wall', PX0 + TI, PY0 + TI, PX1, PY1, ZL - 0.8, PE - 0.05)
plinth(pav, ZL - 0.8, ZL + 2.85, off=0.02)
pf = pierce('wall', *side(PX0, PY0, PX1, PY1, 'S', 0.02), ZL + 2.5, PE - 0.02, -TO - 0.05, 0.0, [(0.0, 4.6, ZL + 2.92, ZL + 13.2, 'round')])
pierce('wall', *side(PX0, PY0, PX1, PY1, 'S', -0.04), ZL + 2.5, PE - 0.02, -TI - 0.05, -TO, [(0.0, 3.5, ZL + 3.6, ZL + 12.7, 'round')])
f_arch_window(pf, 0.0, 3.5, ZL + 3.6, ZL + 12.7, -TI, -TO, mullions=4)
f_voussoirs(pf, 0.0, 4.6, ZL + 13.2, long_=0.5, short=0.36, n=15, key=0.85)
PB = [6.0 - y for y in (13.5, 8.5, 3.5, -1.5)]           # the west face's bays, u from its middle (u runs south)
pw = pierce('wall', *side(PX0, PY0, PX1, PY1, 'W', 0.02), ZL + 2.5, PE - 0.02, -TO - 0.05, 0.0, [(u, 3.4, ZL + 2.92, ZL + 12.9, 'round') for u in PB])
pierce('wall', *side(PX0, PY0, PX1, PY1, 'W', -0.04), ZL + 2.5, PE - 0.02, -TI - 0.05, -TO, [(u, 2.5, ZL + 3.6, ZL + 12.4, 'round') for u in PB])
for u in PB:                                           # the glass nearer the face here: seen this slantwise, a full-depth reveal would hide it
    f_arch_window(pw, u, 2.5, ZL + 3.6, ZL + 12.4, -TO - 0.32, -TO)
    f_voussoirs(pw, u, 3.4, ZL + 12.9, long_=0.55, short=0.4)
for u in (-5.0, 0.0, 5.0):
    R('trim', pw, -0.05, 0.26, quad(u - 0.36, ZL + 2.8, u + 0.36, ZL + 15.6))
    R('trim', pw, -0.05, 0.36, quad(u - 0.48, ZL + 2.8, u + 0.48, ZL + 3.35))
    R('trim', pw, -0.05, 0.4, quad(u - 0.52, ZL + 15.3, u + 0.52, ZL + 15.85))
quoins(PX0, PY0, -1, -1, ZL + 2.88, PE - 1.55)
quoins(PX1, PY0, 1, -1, ZL + 2.88, PE - 1.55)
entablature(pav, PE, 1.0, dentil_edges=(0, 3), off=0.0)
hip_slate(PX0, PY0, PX1, PY1, PE, 4.4, over=1.15)

# ---- the tower: its doorway, windows and paired belfry openings, quoins, string courses, the slate pyramid
tw_out = rect_pts(TX0, TY0, TX1, TY1)
TT = 1.0
K.box('wall', TX0 + TT, TY0 + TT, TX1, TY1, ZL - 0.8, TE - 0.05)
plinth(tw_out, ZL - 0.8, ZL + 2.85, off=0.04, gaps={0: (1.85, 5.15)})
BELL = (ZL + 20.3, ZL + 23.4)
holes_s = [(0.0, 2.4, ZL + 0.2, ZL + 3.0, 'round'), (0.0, 1.4, ZL + 6.6, ZL + 10.4, 'round'), (0.0, 1.1, ZL + 16.5, ZL + 18.1, 'round'),
           (-0.85, 1.15, BELL[0], BELL[1], 'round'), (0.85, 1.15, BELL[0], BELL[1], 'round')]
holes_w = [(0.0, 1.1, ZL + 16.5, ZL + 18.1, 'round'), (-0.85, 1.15, BELL[0], BELL[1], 'round'), (0.85, 1.15, BELL[0], BELL[1], 'round')]
ts = pierce('wall', *side(TX0, TY0, TX1, TY1, 'S', 0.02), ZL - 0.8, TE - 0.02, -TT - 0.05, 0.0, holes_s)
tws = pierce('wall', *side(TX0, TY0, TX1, TY1, 'W', 0.02), ZL - 0.8, TE - 0.02, -TT - 0.05, 0.0, holes_w)
f_door(ts, 0.0, 2.4, ZL + 0.2, ZL + 3.0, -TT, leaf_top=ZL + 2.95)
f_voussoirs(ts, 0.0, 2.4, ZL + 3.0, long_=0.55, short=0.4, n=11, key=0.7)
R('trim', ts, -0.05, 0.16, quad(-1.85, ZL - 0.2, -1.2, ZL + 3.0))
R('trim', ts, -0.05, 0.16, quad(1.2, ZL - 0.2, 1.85, ZL + 3.0))
K.box('plinth', TX0 + 1.9, TY0 - 1.6, TX1 - 1.9, TY0 + 0.1, ZL - 0.4, ZL + 0.17)            # the step at the door
f_arch_window(ts, 0.0, 1.4, ZL + 6.6, ZL + 10.4, -TT, 0.0, mullions=1, transom=1.0)
f_voussoirs(ts, 0.0, 1.4, ZL + 10.4, long_=0.42, short=0.3, n=9, key=0.55)
for w_ in (ts, tws):
    f_arch_window(w_, 0.0, 1.1, ZL + 16.5, ZL + 18.1, -TT, 0.0, mullions=1, transom=0.8)
    f_voussoirs(w_, 0.0, 1.1, ZL + 18.1, long_=0.38, short=0.28, n=9, key=0.45)
    for u in (-0.85, 0.85):
        f_louvre(w_, u, 1.15, BELL[0], BELL[1], -TT)
    R('trim', w_, -0.05, 0.2, quad(-0.14, BELL[0], 0.14, BELL[1]))            # the colonnette between the pair
    R('trim', w_, -0.05, 0.28, quad(-0.24, BELL[1] - 0.3, 0.24, BELL[1] + 0.02))
    R('trim', w_, -0.05, 0.18, band_u(0.0, 3.5, 2.98, BELL[1], BELL[1], BELL[1], 'round'))          # the hood over the pair
quoins(TX0, TY0, -1, -1, ZL + 2.88, TE - 1.45)
quoins(TX1, TY0, 1, -1, ZL + 2.88, TE - 1.45)
ring_band('trim', tw_out, ZL + 15.42, ZL + 15.84, -0.05, 0.36)
ring_band('trim', tw_out, ZL + 19.86, ZL + 20.18, -0.05, 0.3)
entablature(tw_out, TE, 0.9, dentil_edges=(0, 3), off=0.0)
tw_top = hip_slate(TX0, TY0, TX1, TY1, TE, 8.2, over=0.85, course=0.6)
TCX, TCY = (TX0 + TX1) / 2, (TY0 + TY1) / 2
K.box('finial', TCX - 0.07, TCY - 0.07, TCX + 0.07, TCY + 0.07, tw_top - 0.2, tw_top + 2.6)
K.blob('finial', TCX, TCY, tw_top + 0.5, 0.3)
K.blob('finial', TCX, TCY, tw_top + 2.0, 0.16)
K.box('finial', TCX - 0.03, TCY - 0.6, TCX + 0.03, TCY + 0.6, tw_top + 1.55, tw_top + 1.85)

# ---- the hydrogen plant: five storeys, rendered, every window recessed with its glazing, sill and lintel
gx = rect_pts(GX0, GY0, GX1, GY1)
GT = 0.65
K.box('render', GX0 + 0.3, GY0 + GT, GX1, GY1, ZL - 0.8, GE - 0.05)
ring_band('concrete', gx, ZL - 0.8, ZL + 0.6, -0.1, 0.22)
GBAYS = [22.6 + 3.05 * k for k in range(6)]
gmid = (GX0 + GX1) / 2
gholes = []
for f in range(5):
    base = ZL + 3.6 * f
    for k, x in enumerate(GBAYS):
        if f == 0 and k == 2:
            gholes.append((x - gmid, 2.6, ZL + 0.64, ZL + 3.3, 'rect'))
        else:
            gholes.append((x - gmid, 1.75, base + (1.1 if f == 0 else 0.95), base + 2.95, 'rect'))
gs = pierce('render', *side(GX0, GY0, GX1, GY1, 'S', 0.02), ZL + 0.4, GE - 0.02, -GT - 0.05, 0.0, gholes)
for uc, ww, z0, z1, shape in gholes:
    if ww > 2.0:
        f_door(gs, uc, ww, z0, z1, -GT, shape='rect', leaf_top=z1 - 0.65, frame='rtrim', fan_bars=False)
        R('rtrim', gs, -0.05, 0.16, quad(uc - ww / 2 - 0.3, z1 + 0.02, uc + ww / 2 + 0.3, z1 + 0.45))
    else:
        f_rect_window(gs, uc, ww, z0, z1, -GT, cols=3, rows=4)
for x in [(GBAYS[k] + GBAYS[k + 1]) / 2 for k in range(5)] + [39.5]:
    u = x - gmid
    wd = 0.32 if x < 39.0 else 0.48
    R('rtrim', gs, -0.05, 0.16, quad(u - wd, ZL + 0.55, u + wd, GE - 1.1))
for f in range(1, 5):                                  # floor bands
    R('rtrim', gs, -0.05, 0.1, quad(21.05 - gmid, ZL + 3.6 * f + 0.4, GX1 + 0.02 - gmid, ZL + 3.6 * f + 0.62))
K.box('concrete', GBAYS[2] - 1.8, GY0 - 1.7, GBAYS[2] + 1.8, GY0 + 0.1, ZL - 0.4, ZL + 0.62)   # the loading dock
ring_band('rtrim', gx, GE - 1.05, GE - 0.75, -0.05, 0.2)
ring_band('rtrim', gx, GE - 0.6, GE - 0.2, -0.05, 0.55)
ring_band('rtrim', gx, GE - 0.2, GE, -0.05, 0.7)
hip_slate(GX0, GY0, GX1, GY1, GE, 3.8, over=0.95)

# ---- the yard's parapet along the brink of the rock face, lamps on it
def strip_solid(role, pts, half, z0, z1):
    """A wall along a polyline, half its thickness each side, as one solid."""
    bm = K.bm(role)
    n = len(pts)
    L, Rr = [], []
    for i in range(n):
        ax, ay = pts[max(0, i - 1)]
        bx, by = pts[min(n - 1, i + 1)]
        dx, dy = bx - ax, by - ay
        ln = math.hypot(dx, dy)
        nx_, ny_ = dy / ln, -dx / ln
        L.append((pts[i][0] - nx_ * half, pts[i][1] - ny_ * half))
        Rr.append((pts[i][0] + nx_ * half, pts[i][1] + ny_ * half))
    lo = [bm.verts.new(PL.p(x, y, z0)) for x, y in L] + [bm.verts.new(PL.p(x, y, z0)) for x, y in reversed(Rr)]
    hi = [bm.verts.new(PL.p(x, y, z1)) for x, y in L] + [bm.verts.new(PL.p(x, y, z1)) for x, y in reversed(Rr)]
    m = len(lo)
    for k in range(m):
        j = (k + 1) % m
        bm.faces.new((lo[k], lo[j], hi[j], hi[k]))
    for k in range(n - 1):
        bm.faces.new((hi[k], hi[k + 1], hi[m - 2 - k], hi[m - 1 - k]))
        bm.faces.new((lo[k], lo[m - 1 - k], lo[m - 2 - k], lo[k + 1]))


for xa, xb in ((-43.0, BX - 2.4), (BX + 2.4, 43.0)):
    m = int((xb - xa) / 1.0)
    pts = [(xa + (xb - xa) * i / m, brink(xa + (xb - xa) * i / m) + 0.6) for i in range(m + 1)]
    strip_solid('wall', pts, 0.28, ZL - 0.5, ZL + 0.92)
    strip_solid('trim', pts, 0.38, ZL + 0.9, ZL + 1.12)
for x in (-24.0, -6.0, 8.0, 26.0):
    y = brink(x) + 0.6
    K.box('iron', x - 0.09, y - 0.09, x + 0.09, y + 0.09, ZL + 1.1, ZL + 4.6)
    K.box('iron', x - 0.22, y - 0.22, x + 0.22, y + 0.22, ZL + 4.55, ZL + 4.65)
    K.blob('lampGlass', x, y, ZL + 4.95, 0.3, 1.25)
    K.box('iron', x - 0.25, y - 0.25, x + 0.25, y + 0.25, ZL + 5.3, ZL + 5.42)

# ================================================================== the penstocks, their saddles and anchors, the stair, the valve house
PIPES = [-13.5 + 3.0 * k for k in range(10)]
PR = 0.78
SLOPE = (ZP - ZL) / (YS1 - YS0)


def zc(y):
    if y <= YS0:
        return ZL + 1.6
    if y <= YS1:
        return ZL + 1.6 + SLOPE * (y - YS0)
    return ZP + 1.6


DIR = (0.0, YS1 - YS0, ZP - ZL)
YM = (YS0 + YS1) / 2
ANCH = [(YS0 - 1.2, YS0 + 1.4), (YM - 1.0, YM + 1.0), (YS1 - 1.1, YS1 + 1.1)]
COLLARS = [(15.05, True), (VH[2] - 0.05, True)] + [(y, True) for ab in ANCH for y in ab]
SADDLES = [17.7] + [a + (b - a) * f for a, b in ((ANCH[0][1], ANCH[1][0]), (ANCH[1][1], ANCH[2][0])) for f in (0.16, 0.5, 0.84)]
for k, x in enumerate(PIPES):
    tube(f'rjPenstock{k}', MATS['pipe'], [T(x, VH[2] + 1.3, ZP + 1.6), T(x, YS1, ZP + 1.6), T(x, YS0, ZL + 1.6), T(x, 14.6, ZL + 1.6)], PR * S, resolution=4)
    for y, big in COLLARS:
        ax = DIR if YS0 < y < YS1 else 'y'
        cyl('collar', x, y, zc(y), ax, PR + 0.14, 0.3, segs=24)
    for ys in SADDLES:                                 # the saddles: a cradle under each pipe, sheared to its slope
        prof = [(-0.95, -2.3), (0.95, -2.3), (0.95, -0.3)] + [((PR + 0.04) * math.cos(math.radians(a)), (PR + 0.04) * math.sin(math.radians(a)))
                                                              for a in range(-20, -165, -12)] + [(-0.95, -0.3)]
        y0, y1 = ys - 0.42, ys + 0.42
        bm = K.bm('concrete')
        add_prism(bm, [bm.verts.new(PL.p(x + px, y0, zc(y0) + pz)) for px, pz in prof], [bm.verts.new(PL.p(x + px, y1, zc(y1) + pz)) for px, pz in prof])
for ya, yb in ANCH:                                    # the anchor blocks across all ten at the bends
    prof = [(ya, ground_at(ya) - 0.7), (yb, ground_at(yb) - 0.7), (yb, zc(yb) + 1.2), (yb - 0.45, zc(yb - 0.45) + 1.55),
            ((ya + yb) / 2, zc((ya + yb) / 2) + 1.62), (ya + 0.45, zc(ya + 0.45) + 1.55), (ya, zc(ya) + 1.2)]
    K.prism_x('concrete', PIPES[0] - 1.9, PIPES[-1] + 1.9, prof)
NSTEP = 32
SX0, SX1 = -18.4, -16.9                                # the stair beside the pipes, its handrail
for k in range(NSTEP):
    y0 = YS0 + (YS1 - YS0) * k / NSTEP
    y1 = YS0 + (YS1 - YS0) * (k + 1) / NSTEP
    K.box('concrete', SX0, y0, SX1, y1, ground_at(y0) - 0.5, ZL + (ZP - ZL) * (k + 1) / NSTEP)
for k in range(0, NSTEP + 1, 4):
    y = YS0 + (YS1 - YS0) * k / NSTEP
    K.box('iron', SX1 - 0.12, y - 0.06, SX1, y + 0.06, ground_at(y) - 0.1, ground_at(y) + 1.15)
rod('iron', (SX1 - 0.06, YS0, ZL + 1.15), (SX1 - 0.06, YS1, ZP + 1.15), 0.1, 0.1)

# ---- the valve house at the top: granite, its arched windows over the pipes, the door, the slate roof
vh = [(VH[0], VH[2]), (VH[1], VH[2]), (VH[1], VH[3]), (VH[0], VH[3])]
VT, VE = 0.9, ZP + 6.8
vmid = 0.0
K.box('wall', VH[0] + VT, VH[2] + VT, VH[1], VH[3], ZP - 0.8, VE - 0.05)
plinth(vh, ZP - 0.8, ZP + 1.1, gaps={3: ((VH[3] - VH[2]) / 2 - 1.05, (VH[3] - VH[2]) / 2 + 1.05)})
VWIN = [-12.5 + 5.0 * k for k in range(6)]
vs_ = pierce('wall', *side(VH[0], VH[2], VH[1], VH[3], 'S', 0.02), ZP + 0.9, VE - 0.02, -VT - 0.05, 0.0, [(x, 1.7, ZP + 3.1, ZP + 5.1, 'round') for x in VWIN])
vw = pierce('wall', *side(VH[0], VH[2], VH[1], VH[3], 'W', 0.02), ZP - 0.8, VE - 0.02, -VT - 0.05, 0.0, [(0.0, 1.8, ZP + 0.2, ZP + 2.7, 'round')])
for x in VWIN:
    f_arch_window(vs_, x, 1.7, ZP + 3.1, ZP + 5.1, -VT, 0.0, mullions=2, transom=0.75)
    f_voussoirs(vs_, x, 1.7, ZP + 5.1, long_=0.4, short=0.3, n=9, key=0.5)
f_door(vw, 0.0, 1.8, ZP + 0.2, ZP + 2.7, -VT, leaf_top=ZP + 2.65)
f_voussoirs(vw, 0.0, 1.8, ZP + 2.7, long_=0.45, short=0.32, n=11, key=0.55)
K.box('plinth', VH[0] - 1.3, (VH[2] + VH[3]) / 2 - 1.1, VH[0] + 0.1, (VH[2] + VH[3]) / 2 + 1.1, ZP - 0.5, ZP + 0.17)
for x in (VH[0], VH[1]):
    sx = -1 if x < 0 else 1
    quoins(x, VH[2], sx, -1, ZP + 1.12, VE - 1.1, step=0.75)
entablature(vh, VE, 0.72, dentil_edges=(0, 3))
hip_slate(VH[0], VH[2], VH[1], VH[3], VE, 3.4, over=0.95, course=0.55)
for x in (-9.0, 9.0):
    K.chimney(x, VH[3] - 1.9, VE + 1.2, 3.0, w=0.9, role='wall', cap='trim')


# ================================================================== the gorge: the rock face under the shelf, the talus, boulders and white water
def emit(name, V, F, mats, idx=None, smooth_=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.update()
    for m in mats:
        me.materials.append(m)
    if idx is not None:
        me.polygons.foreach_set('material_index', idx)
    me.polygons.foreach_set('use_smooth', [smooth_] * len(me.polygons))
    ob = bpy.data.objects.new(name, me)
    hq.COL.objects.link(ob)
    return ob


cr = random.Random(77)
NBED = 5
BED_FR = [0.0, 0.19, 0.38, 0.58, 0.79, 1.0]
A_BED = [cr.uniform(0.0, 1.0) for _ in range(NBED)]
A_BED[-1] = 0.15
F_BED = [cr.uniform(0.35, 0.8) for _ in range(NBED)]
TONE = [cr.choice((0, 0, 1, 2)) for _ in range(NBED)]
JOINTS = []
p = -66.0
while p < 66.0:
    k0 = cr.randrange(NBED)
    JOINTS.append((p, cr.uniform(0.35, 0.6), cr.uniform(0.4, 1.0), k0, min(NBED, k0 + cr.randint(1, 4))))
    p += cr.uniform(2.5, 7.0)
JPOS = [j[0] for j in JOINTS]
JIT = [[cr.gauss(0.0, 0.35) for _ in range(len(JOINTS) + 1)] for _ in range(NBED)]


def rock_off(X, z, k, foot, zt):
    o = 0.12 + A_BED[k] + JIT[k][bisect.bisect_right(JPOS, X)] + 0.5 * nz(X / 7.0, k * 3.1, 0.4) + 0.22 * nz(X / 2.2, z / 1.6, k + 0.7) + 0.035 * (zt - z)
    if foot:
        o -= F_BED[k]
    for c, wj, dep, k0, k1 in JOINTS:
        if abs(X - c) < wj and k0 <= k < k1:
            o -= dep * (1.0 - abs(X - c) / wj)
    return max(0.0, o)


def face_y(X, z, zt):
    return yr(X) + RIV + NW * min(1.0, max(0.0, z / zt))


xs = [-64.0 + 0.5 * i for i in range(257)]
runs, cur_run = [], []
for X in xs:
    zt = H(X, brink(X) + 0.3)
    if zt > 0.9 and PL.r(X, brink(X)) < REACH - 0.8:
        cur_run.append((X, zt))
    elif cur_run:
        runs.append(cur_run)
        cur_run = []
if cur_run:
    runs.append(cur_run)
CV, CF, CI = [], [], []
for run in runs:
    grid = []
    for X, zt in run:
        bz = [BED_FR[k] * zt + (0.35 * nz(X / 6.0, k * 1.7, 2.2) if 0 < k < NBED else 0.0) for k in range(NBED + 1)]
        col = []
        for k in range(NBED):
            z0b, z1b = bz[k], bz[k + 1]
            spec = [(-0.7, False)] if k == 0 else [(z0b + 0.07, True)]
            spec += [(z0b + (z1b - z0b) * f, False) for f in (0.22, 0.5, 0.78)]
            spec.append((z1b - 0.07, False))
            for z, foot in spec:
                o = rock_off(X, z, k, foot, zt)
                col.append((X, face_y(X, z, zt) - 0.35 - o, z, k))
        yb = brink(X)
        col.append((X, yb - 0.25 - 0.3 * A_BED[-1], zt + 0.1, NBED - 1))
        col.append((X, yb + 0.5, zt + 0.15, NBED - 1))
        col.append((X, yb + 1.4, zt - 0.5, NBED - 1))
        grid.append(col)
    nr = len(grid[0])
    base = len(CV)
    for col in grid:
        for X, Y, z, k in col:
            CV.append(T(X, Y, z))
    for i in range(len(grid) - 1):
        for j in range(nr - 1):
            a, b = base + i * nr + j, base + (i + 1) * nr + j
            CF.append((a, b, b + 1, a + 1))
            p0, p1, p2 = Vector(CV[a]), Vector(CV[b]), Vector(CV[a + 1])
            nrm = (p1 - p0).cross(p2 - p0)
            ln = nrm.length
            up = nrm.z / ln if ln > 1e-12 else 0.0
            zf = (grid[i][j][2] + grid[i][j + 1][2]) / 2
            CI.append(3 if up > 0.5 and zf < grid[i][-1][2] - 0.9 else TONE[grid[i][j][3]])
    for i, sgn in ((0, -1), (len(grid) - 1, 1)):      # close the run's ends back into the ground
        col = grid[i]
        ring = [base + i * nr + j for j in range(nr)]
        back = []
        for X, Y, z, k in col:
            back.append(len(CV))
            CV.append(T(X, max(Y, face_y(X, z, run[i][1])) + 0.5, z))
        CF.append(tuple(ring + back[::-1]) if sgn > 0 else tuple(back + ring[::-1]))
        CI.append(TONE[0])
emit('rjRockFace', CV, CF, ROCKS + [MOSS], CI)

# the talus at the foot of the face, boulders in the river and on the south bank, white water round them
BV, BF, BI = [], [], []
FOAM = []
br = random.Random(5)


def stone(X, Y, z, r):
    n0 = len(BF)
    _block(BV, BF, X * S, (Y - OY) * S, z * S, r * S, br)
    BI.extend([0 if br.random() < 0.55 else 1] * (len(BF) - n0))


for _ in range(260):
    X = br.uniform(-60.0, 60.0)
    if PL.r(X, yr(X)) > REACH - 2.5 or H(X, brink(X) + 0.3) < 2.0:
        continue
    Y = yr(X) + RIV - 0.4 - br.uniform(0.0, 2.4) * br.random()
    stone(X, Y, -0.35, 0.35 + 1.1 * br.random() ** 2)
for _ in range(70):
    X = br.uniform(-60.0, 60.0)
    if PL.r(X, yr(X)) > REACH - 3.0:
        continue
    Y = yr(X) + br.uniform(-RIV + 0.8, RIV - 1.2)
    r = 0.4 + 0.9 * br.random() ** 1.5
    stone(X, Y, -0.45 * r, r)
    for _k in range(br.randint(2, 4)):
        FOAM.append((T(X + r * br.uniform(0.6, 1.8), Y + r * br.uniform(-0.8, 0.8), 0.02), r * br.uniform(0.5, 0.9) * S, 0.12))
for _ in range(120):
    X = br.uniform(-58.0, 30.0)
    if PL.r(X, yr(X) - RIV) > REACH - 2.5:
        continue
    Y = yr(X) - RIV + br.uniform(-1.6, 0.7)
    stone(X, Y, H(X, Y) - 0.25, 0.3 + 0.75 * br.random() ** 2)
for X0 in (-38.0, -15.0, 6.0, 22.0):                 # riffles across the river
    for _k in range(18):
        X = X0 + br.uniform(-1.5, 1.5)
        Y = yr(X) + br.uniform(-RIV + 0.4, RIV - 0.4)
        FOAM.append((T(X, Y, 0.02), br.uniform(0.35, 0.8) * S, 0.12))
emit('rjStones', BV, BF, STONES, BI)
blob_cloud('rjFoam', MATS['foam'], FOAM, subdivisions=1)

# ================================================================== the suspension bridge across the gorge
DECK = ZL + 0.3
BY_S, BY_N = -21.2, -5.2
TW_S, TW_N = -19.7, -6.6
TOP = DECK + 7.0
AN_S, AN_N = -25.0, -3.1
HALF, LEG = 1.6, 1.95
K.box('concrete', BX - 2.4, BY_S - 0.4, BX + 2.4, -18.6, ZL - 1.2, DECK - 0.16)
K.box('concrete', BX - 2.4, -7.2, BX + 2.4, BY_N + 0.4, ZL - 1.2, DECK - 0.16)
for s_ in (-1, 1):
    x = BX + s_ * HALF
    K.box('steel', x - 0.1, BY_S, x + 0.1, BY_N, DECK - 0.62, DECK + 0.14)
    K.box('steel', x + s_ * 0.05 - 0.05, BY_S, x + s_ * 0.05 + 0.05, BY_N, DECK + 1.0, DECK + 1.12)
    K.box('steel', x + s_ * 0.05 - 0.04, BY_S, x + s_ * 0.05 + 0.04, BY_N, DECK + 0.52, DECK + 0.6)
    y = BY_S
    while y <= BY_N + 0.01:
        K.box('steel', x + s_ * 0.05 - 0.05, y - 0.05, x + s_ * 0.05 + 0.05, y + 0.05, DECK + 0.1, DECK + 1.06)
        y += 1.0
K.box('deck', BX - HALF + 0.1, BY_S, BX + HALF - 0.1, BY_N, DECK - 0.14, DECK + 0.0)
for y in [BY_S + 0.5 + 1.0 * k for k in range(16)]:
    K.box('steel', BX - HALF, y - 0.08, BX + HALF, y + 0.08, DECK - 0.55, DECK - 0.15)
for ty, ground in ((TW_S, ZL), (TW_N, ZL)):          # the towers: two legs, their portal beams and arched brace
    for s_ in (-1, 1):
        x = BX + s_ * LEG
        K.box('concrete', x - 0.55, ty - 0.55, x + 0.55, ty + 0.55, ground - 0.6, ground + 0.35)
        K.box('steel', x - 0.24, ty - 0.24, x + 0.24, ty + 0.24, ground + 0.3, TOP + 0.5)
        K.box('steel', x - 0.32, ty - 0.32, x + 0.32, ty + 0.32, TOP + 0.45, TOP + 0.62)
    K.box('steel', BX - LEG - 0.3, ty - 0.2, BX + LEG + 0.3, ty + 0.2, TOP - 0.1, TOP + 0.35)
    K.box('steel', BX - LEG, ty - 0.16, BX + LEG, ty + 0.16, DECK + 4.6, DECK + 4.9)
    pts = [(BX - LEG + 2 * LEG * t / 10, TOP - 0.1 - 1.2 * math.sin(math.pi * t / 10)) for t in range(11)]
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        rod('steel', (xa, ty, za), (xb, ty, zb), 0.16, 0.2)
for ay in (AN_S, AN_N):
    K.box('concrete', BX - 2.7, ay - 0.8, BX + 2.7, ay + 0.8, ZL - 0.6, ZL + 1.25)
CAB_TOP = TOP + 0.62
SAG = CAB_TOP - (DECK + 1.25)
for s_ in (-1, 1):
    x = BX + s_ * LEG
    cab = [T(x, AN_S, ZL + 1.1), T(x, TW_S, CAB_TOP)]
    for t in range(1, 20):
        f = t / 20
        cab.append(T(x, TW_S + (TW_N - TW_S) * f, CAB_TOP - SAG * 4 * f * (1 - f)))
    cab += [T(x, TW_N, CAB_TOP), T(x, AN_N, ZL + 1.1)]
    tube(f'rjCable{s_}', MATS['steel'], cab, 0.14 * S, resolution=2)
    y = TW_S + 1.0
    while y < TW_N - 0.5:
        f = (y - TW_S) / (TW_N - TW_S)
        rod('steel', (x, y, CAB_TOP - SAG * 4 * f * (1 - f)), (BX + s_ * (HALF + 0.08), y, DECK + 0.12), 0.07, 0.07)
        y += 1.0

# ================================================================== the railway on the valley floor, its train and buffer stop
RY = -41.0
RX0, RX1 = -26.5, 26.5
DXT = 8.0                                              # the train's place along the track


def track_piece(role, xa, xb, ya, yb, za, zb):
    """A piece of the track from xa to xb, ya to yb across, standing za to zb above the ground under it, cut on the
    base's circle."""
    pts = clip_to_plinth([PL.xy(xa, ya), PL.xy(xb, ya), PL.xy(xb, yb), PL.xy(xa, yb)], 0.012)
    if len(pts) < 3:
        return
    bm = K.bm(role)
    lo, hi = [], []
    for x, y in pts:
        X, Y = x / S, y / S + OY
        g = TZ
        lo.append(bm.verts.new(PL.p(X, Y, g + za)))
        hi.append(bm.verts.new(PL.p(X, Y, g + zb)))
    add_prism(bm, lo, hi)


x = RX0
while x < RX1:
    xb = min(RX1, x + 0.72)
    track_piece('ballast', x, xb, RY - 2.2, RY + 2.2, -1.1, 0.12)
    track_piece('ballast', x, xb, RY - 1.75, RY + 1.75, 0.1, 0.42)
    track_piece('sleeper', x + 0.2, x + 0.48, RY - 1.3, RY + 1.3, 0.38, 0.6)
    for s_ in (-1, 1):
        yc_ = RY + s_ * 0.75
        track_piece('rail', x, xb, yc_ - 0.1, yc_ + 0.1, 0.58, 0.63)
        track_piece('rail', x, xb, yc_ - 0.03, yc_ + 0.03, 0.62, 0.75)
        track_piece('rail', x, xb, yc_ - 0.065, yc_ + 0.065, 0.74, 0.84)
    x = xb
g = TZ
for xe, sg in ((RX0, -1), (RX1, 1)):                  # the buffer stops at both ends of the siding
    xa, xb = sorted((xe, xe + sg * 1.3))
    K.box('concrete', xa, RY - 1.9, xb, RY + 1.9, g - 1.1, g + 1.25)
    xa, xb = sorted((xe - sg * 0.25, xe + sg * 0.02))
    K.box('sleeper', xa, RY - 1.6, xb, RY + 1.6, g + 1.05, g + 1.55)
RT = g + 0.84                                          # the rails' top


def wheelset(x):
    for s_ in (-1, 1):
        cyl('wheel', x, RY + s_ * 0.75, RT + 0.48, 'y', 0.47, 0.13, segs=18)
        cyl('wheel', x, RY + s_ * 0.88, RT + 0.48, 'y', 0.16, 0.16, segs=10)


def buffers(x, sgn):
    for s_ in (-1, 1):
        cyl('under', x + sgn * 0.25, RY + s_ * 0.85, RT + 0.82, 'x', 0.16, 0.5, segs=12)
        cyl('iron', x + sgn * 0.5, RY + s_ * 0.85, RT + 0.82, 'x', 0.27, 0.06, segs=16)


def arc_roof(role, x0, x1, y0, y1, z, rise_, n=10):
    yc_, hw = (y0 + y1) / 2, (y1 - y0) / 2
    prof = [(y0, z - 0.12)] + [(yc_ - hw * math.cos(math.pi * k / n), z + rise_ * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(y1, z - 0.12)]
    K.prism_x(role, x0, x1, prof)


# the electric locomotive: its box cab body with recessed windows, doors and louvres, the pantographs, the bogies
LO0, LO1 = -1.4 + DXT, 10.6 + DXT
BY0, BY1 = RY - 1.45, RY + 1.45
ZB0, ZB1 = RT + 1.0, RT + 3.75
K.box('under', LO0 + 0.25, RY - 1.2, LO1 - 0.25, RY + 1.2, RT + 0.55, ZB0 + 0.04)
K.box('loco', LO0 + 0.3, BY0 + 0.25, LO1, BY1, ZB0, ZB1)
lholes = [(-5.0, 0.9, ZB0 + 1.55, ZB0 + 2.45, 'rect'), (5.0, 0.9, ZB0 + 1.55, ZB0 + 2.45, 'rect'),
          (-3.9, 0.75, ZB0 + 0.25, ZB0 + 2.45, 'rect'), (3.9, 0.75, ZB0 + 0.25, ZB0 + 2.45, 'rect'),
          (-1.75, 1.3, ZB0 + 1.3, ZB0 + 2.3, 'rect'), (0.0, 1.3, ZB0 + 1.3, ZB0 + 2.3, 'rect'), (1.75, 1.3, ZB0 + 1.3, ZB0 + 2.3, 'rect')]
lw = pierce('loco', *side(LO0, BY0, LO1, BY1, 'S', 0.02), ZB0, ZB1, -0.3, 0.0, lholes)
for uc, ww, z0, z1, shape in lholes:
    if abs(uc) > 4.5:
        R('glass', lw, -0.28, -0.22, quad(uc - ww / 2 - 0.02, z0 - 0.02, uc + ww / 2 + 0.02, z1 + 0.02))
        R('bar', lw, -0.27, -0.12, band_u(uc, ww + 0.02, ww - 0.16, z0 - 0.02, z1 + 0.02, z1 - 0.08, 'rect'))
    elif abs(uc) > 3.0:
        R('loco', lw, -0.3, -0.2, quad(uc - ww / 2 - 0.02, z0 - 0.02, uc + ww / 2 + 0.02, z1 + 0.02))
        R('glass', lw, -0.22, -0.16, quad(uc - 0.25, z1 - 0.8, uc + 0.25, z1 - 0.2))
        R('iron', lw, -0.2, -0.06, quad(uc + 0.18, z0 + 1.0, uc + 0.26, z0 + 1.5))
    else:
        R('dark', lw, -0.3, -0.24, quad(uc - ww / 2 - 0.02, z0 - 0.02, uc + ww / 2 + 0.02, z1 + 0.02))
        z = z0 + 0.12
        while z < z1 - 0.1:
            R('loco', lw, -0.28, -0.06, quad(uc - ww / 2, z, uc + ww / 2, z + 0.09))
            z += 0.2
lwe = pierce('loco', *side(LO0, BY0, LO1, BY1, 'W', 0.02), ZB0, ZB1, -0.3, 0.0, [(-0.72, 0.95, ZB0 + 1.55, ZB0 + 2.45, 'rect'), (0.72, 0.95, ZB0 + 1.55, ZB0 + 2.45, 'rect')])
for uc in (-0.72, 0.72):
    R('glass', lwe, -0.28, -0.22, quad(uc - 0.5, ZB0 + 1.53, uc + 0.5, ZB0 + 2.47))
    R('bar', lwe, -0.27, -0.12, band_u(uc, 0.97, 0.8, ZB0 + 1.53, ZB0 + 2.47, ZB0 + 2.38, 'rect'))
for s_ in (-1, 1):
    K.blob('lampGlass', LO0 - 0.05, RY + s_ * 1.0, ZB0 + 0.55, 0.18)
K.blob('lampGlass', LO0 - 0.05, RY, ZB1 - 0.3, 0.16)
arc_roof('roofg', LO0 + 0.15, LO1 + 0.1, BY0 - 0.08, BY1 + 0.08, ZB1, 0.42)
for px in (1.8, 7.4):                                  # the diamond pantographs on their insulators
    zr = ZB1 + 0.42
    for s_ in (-1, 1):
        cyl('lampGlass', px - 0.6, RY + s_ * 0.55, zr + 0.12, 'z', 0.1, 0.25, segs=8)
        cyl('lampGlass', px + 0.6, RY + s_ * 0.55, zr + 0.12, 'z', 0.1, 0.25, segs=8)
        yy = RY + s_ * 0.55
        pts = [(px - 0.8, zr + 0.25), (px, zr + 0.95), (px + 0.8, zr + 0.25)]
        for (xa, za), (xb, zb) in zip(pts, pts[1:]):
            rod('iron', (xa, yy, za), (xb, yy, zb), 0.08, 0.08)
        pts = [(px - 0.45, zr + 1.1), (px, zr + 0.95), (px + 0.45, zr + 1.1), (px, zr + 1.75), (px - 0.45, zr + 1.1)]
        for (xa, za), (xb, zb) in zip(pts, pts[1:]):
            rod('iron', (xa, yy, za), (xb, yy, zb), 0.08, 0.08)
    K.box('iron', px - 0.08, RY - 1.0, px + 0.08, RY + 1.0, zr + 1.72, zr + 1.84)
    K.box('iron', px - 0.04, RY - 0.6, px + 0.04, RY + 0.6, zr + 0.9, zr + 1.0)
for bx in (LO0 + 2.6, LO1 - 2.6):                     # the bogies
    for wx in (bx - 1.05, bx + 1.05):
        wheelset(wx)
    for s_ in (-1, 1):
        K.box('under', bx - 1.9, RY + s_ * 1.0 - 0.08, bx + 1.9, RY + s_ * 1.0 + 0.08, RT + 0.35, RT + 0.85)
        K.box('under', bx - 0.35, RY + s_ * 1.02 - 0.1, bx + 0.35, RY + s_ * 1.02 + 0.1, RT + 0.2, RT + 0.62)
for xe, sg in ((LO0, -1), (LO1, 1)):
    K.box('under', xe - 0.12, RY - 1.4, xe + 0.12, RY + 1.4, RT + 0.55, RT + 1.05)
    buffers(xe, sg)


def wagon(x0, x1, role):
    """A covered goods wagon: its planked body, corner posts, sliding door on its rail, Z braces, the arched roof, the
    underframe, axles with their springs, buffers."""
    K.box('under', x0 + 0.2, RY - 1.25, x1 - 0.2, RY + 1.25, RT + 0.62, RT + 1.05)
    K.box(role, x0 + 0.25, RY - 1.4, x1 - 0.25, RY + 1.4, RT + 1.02, RT + 3.45)
    w = frame((x0 + 0.25, RY - 1.4), (x1 - 0.25, RY - 1.4))
    L = w[4]
    for u in (-L / 2 + 0.08, -L / 4, L / 4, L / 2 - 0.08):
        R('under', w, -0.02, 0.07, quad(u - 0.08, RT + 1.02, u + 0.08, RT + 3.45))
    R(role, w, -0.02, 0.07, quad(-0.95, RT + 1.12, 0.95, RT + 3.3))
    for u0, u1 in ((-0.95, 0.95),):
        R('under', w, 0.06, 0.1, quad(u0, RT + 1.12, u0 + 0.12, RT + 3.3))
        R('under', w, 0.06, 0.1, quad(u1 - 0.12, RT + 1.12, u1, RT + 3.3))
        R('under', w, 0.06, 0.1, quad(u0, RT + 2.15, u1, RT + 2.27))
        R('under', w, 0.06, 0.1, [(u0 + 0.1, RT + 1.2), (u0 + 0.25, RT + 1.2), (u1 - 0.1, RT + 3.15), (u1 - 0.25, RT + 3.15)])
    R('under', w, 0.0, 0.14, quad(-2.2, RT + 3.32, 2.2, RT + 3.42))
    for sgn in (-1, 1):
        a, b = sorted((sgn * 1.15, sgn * (L / 2 - 0.25)))
        R('under', w, -0.02, 0.06, [(a, RT + 1.15), (a + 0.14, RT + 1.15), (b, RT + 3.3), (b - 0.14, RT + 3.3)] if sgn > 0 else
          [(b - 0.14, RT + 1.15), (b, RT + 1.15), (a + 0.14, RT + 3.3), (a, RT + 3.3)])
    arc_roof('roofg', x0 + 0.15, x1 - 0.15, RY - 1.55, RY + 1.55, RT + 3.45, 0.38)
    for wx in (x0 + 2.0, x1 - 2.0):
        wheelset(wx)
        for s_ in (-1, 1):
            K.box('under', wx - 0.9, RY + s_ * 1.0 - 0.08, wx + 0.9, RY + s_ * 1.0 + 0.08, RT + 0.62, RT + 0.82)
            K.box('under', wx - 0.2, RY + s_ * 1.02 - 0.12, wx + 0.2, RY + s_ * 1.02 + 0.12, RT + 0.3, RT + 0.66)
    for xe, sg in ((x0, -1), (x1, 1)):
        K.box('under', xe + 0.05 * -sg - 0.1, RY - 1.35, xe + 0.05 * -sg + 0.1, RY + 1.35, RT + 0.55, RT + 1.05)
        buffers(xe, sg)


for x0, x1, role in ((-11.18, -2.48, 'wagonA'), (-20.96, -12.26, 'wagonB'), (-30.74, -22.04, 'wagonC')):
    wagon(x0 + DXT, x1 + DXT, role)


# ================================================================== the workers' houses with their gardens
def gable_face(role, w, ze, apex, half, d0, d1, win=None):
    """The gable's triangle over a wall, pierced by its attic window (width, sill, head) when given."""
    def zline(u):
        return ze + (apex - ze) * (1.0 - abs(u) / half)
    if not win:
        R(role, w, d0, d1, [(-half, ze), (half, ze), (0.0, apex)])
        return
    ww, z0, z1 = win
    a, b = -ww / 2 - 0.05, ww / 2 + 0.05
    R(role, w, d0, d1, [(-half, ze), (a, ze), (a, zline(a))])
    R(role, w, d0, d1, [(b, ze), (half, ze), (b, zline(b))])
    R(role, w, d0, d1, quad(a, ze, b, z0))
    R(role, w, d0, d1, [(a, z1), (b, z1), (b, zline(b)), (0.0, apex), (a, zline(a))])
    R(role, w, d0, d1, quad(a, z0, -ww / 2, z1))
    R(role, w, d0, d1, quad(ww / 2, z0, b, z1))


def house_window(w, uc, ww, z0, z1, back):
    """A house window: its white frame and sill standing out, a little hood over it, the glass at the back of the
    reveal in its sash with a cross of glazing bars."""
    hw = ww / 2
    R('hglass', w, back - 0.03, back + 0.03, quad(uc - hw - 0.02, z0 - 0.02, uc + hw + 0.02, z1 + 0.02))
    R('htrim', w, back - 0.02, back + 0.1, band_u(uc, ww + 0.02, ww - 0.2, z0 - 0.02, z1 + 0.02, z1 - 0.1, 'rect'))
    R('htrim', w, back, back + 0.1, quad(uc - 0.06, z0, uc + 0.06, z1))
    R('htrim', w, back, back + 0.1, quad(uc - hw, z0 + (z1 - z0) * 0.58 - 0.06, uc + hw, z0 + (z1 - z0) * 0.58 + 0.06))
    R('htrim', w, -0.04, 0.08, band_u(uc, ww + 0.36, ww + 0.02, z0 - 0.02, z1 + 0.18, z1 + 0.02, 'rect'))
    R('htrim', w, back - 0.02, 0.17, quad(uc - hw - 0.24, z0 - 0.16, uc + hw + 0.24, z0 + 0.04))
    R('htrim', w, -0.04, 0.2, quad(uc - hw - 0.3, z1 + 0.18, uc + hw + 0.3, z1 + 0.32))


def shell(a0, a1, z0, ridge, z1, courses, lip, th=0.3):
    """A gable roof's end profile as a shell `th` thick under its coursed slates, so the gable walls show under it."""
    pts = coursed_profile(a0, a1, z0, ridge, z1, courses, lip)
    run = abs(ridge - a0)
    return pts + [(ridge, z1 - th * math.hypot(run, z1 - z0) / run)]


def house(x0, x1, y0, y1, paint):
    g_ = TZ
    he, rise_ = g_ + 5.9, 3.7
    out = rect_pts(x0, y0, x1, y1)
    ht = 0.3
    K.box(paint, x0 + ht, y0 + ht, x1 - 0.02, y1 - 0.02, g_ - 0.4, he - 0.05)
    ring_band('found', out, g_ - 0.6, g_ + 0.5, -0.06, 0.12)
    xm = (x0 + x1) / 2
    lower = [(-3.2, 0.95, g_ + 1.2, g_ + 2.6, 'rect'), (-1.7, 0.95, g_ + 1.2, g_ + 2.6, 'rect'), (1.7, 0.95, g_ + 1.2, g_ + 2.6, 'rect'),
             (3.2, 0.95, g_ + 1.2, g_ + 2.6, 'rect'), (0.0, 1.1, g_ + 0.64, g_ + 2.85, 'rect')]
    upper = [(u, 0.95, g_ + 3.75, g_ + 5.1, 'rect') for u in (-3.2, -1.7, 0.0, 1.7, 3.2)]
    hs = pierce(paint, *side(x0, y0, x1, y1, 'S', 0.02), g_ + 0.45, he, -ht - 0.05, 0.0, lower + upper)
    for uc, ww, z0, z1, shape in lower + upper:
        if ww > 1.0:
            f_door(hs, uc, ww, z0, z1, -ht, shape='rect', leaf_top=z1 - 0.45, frame='htrim', fan_bars=False)
            R('htrim', hs, -0.04, 0.08, band_u(uc, ww + 0.34, ww + 0.02, z0 - 0.02, z1 + 0.17, z1 + 0.02, 'rect'))
        else:
            house_window(hs, uc, ww, z0, z1, -ht)
    ends = [(-1.6, 0.95, g_ + 1.2, g_ + 2.6, 'rect'), (1.6, 0.95, g_ + 1.2, g_ + 2.6, 'rect'),
            (-1.6, 0.95, g_ + 3.75, g_ + 5.1, 'rect'), (1.6, 0.95, g_ + 3.75, g_ + 5.1, 'rect')]
    hw_ = pierce(paint, *side(x0, y0, x1, y1, 'W', 0.02), g_ + 0.45, he, -ht - 0.05, 0.0, ends)
    for uc, ww, z0, z1, shape in ends:
        house_window(hw_, uc, ww, z0, z1, -ht)
    half = (y1 - y0) / 2
    gable_face(paint, hw_, he - 0.02, he + rise_ - 0.35, half, -ht - 0.05, 0.0, (0.8, he + 0.75, he + 1.75))
    house_window(hw_, 0.0, 0.8, he + 0.75, he + 1.75, -ht)
    K.prism_x(paint, x1 - 0.32, x1 - 0.02, [(y0 + 0.02, he - 0.05), (y1 - 0.02, he - 0.05), ((y0 + y1) / 2, he + rise_ - 0.35)])
    for w_, uu in ((hs, (x1 - x0) / 2 - 0.13), (hs, -(x1 - x0) / 2 + 0.13), (hw_, (y1 - y0) / 2 - 0.13)):
        R('htrim', w_, -0.04, 0.07, quad(uu - 0.13, g_ + 0.5, uu + 0.13, he))
    ring_band('htrim', out, he - 0.3, he - 0.02, -0.06, 0.1)
    K.prism_x('hroof', x0 - 0.45, x1 + 0.45, shell(y0 - 0.55, y1 + 0.55, he - 0.2, (y0 + y1) / 2, he + rise_, 7, 0.14))
    rod('lead', (x0 - 0.45, (y0 + y1) / 2, he + rise_ + 0.08), (x1 + 0.45, (y0 + y1) / 2, he + rise_ + 0.08), 0.3, 0.24)
    for xe in (x0 - 0.5, x1 + 0.5):                    # white bargeboards up the gables
        yc_ = (y0 + y1) / 2
        prof = [(y0 - 0.6, he - 0.12), (yc_, he + rise_ + 0.12), (y1 + 0.6, he - 0.12), (y1 + 0.6, he - 0.42), (yc_, he + rise_ - 0.2), (y0 - 0.6, he - 0.42)]
        K.prism_x('htrim', xe - 0.06, xe + 0.06, prof)
    cxh = x0 + 2.3
    K.chimney(cxh, (y0 + y1) / 2 + 0.4, he + 1.5, rise_ + 0.6, w=0.8, role='chim', cap='found')
    xd = xm                                             # the porch over the door, its posts and steps
    K.prism_y('hroof', y0 - 1.35, y0 + 0.1, [(xd - 1.05, g_ + 3.0), (xd + 1.05, g_ + 3.0), (xd, g_ + 3.62)])
    K.box('htrim', xd - 1.0, y0 - 1.3, xd + 1.0, y0, g_ + 2.86, g_ + 3.02)
    for s_ in (-1, 1):
        K.box('htrim', xd + s_ * 0.82 - 0.08, y0 - 1.24, xd + s_ * 0.82 + 0.08, y0 - 1.08, g_ + 0.6, g_ + 2.88)
    K.box('found', xd - 0.95, y0 - 1.35, xd + 0.95, y0 + 0.02, g_ - 0.2, g_ + 0.3)
    K.box('found', xd - 0.95, y0 - 0.7, xd + 0.95, y0 + 0.02, g_ + 0.28, g_ + 0.6)
    return xd


HOUSES = [(-33.0, -24.0), (-20.0, -11.0), (-7.0, 2.0), (6.0, 15.0)]
HY_0, HY_1 = -31.2, -24.3
FY = -35.4                                             # the garden fence
doors = []
for k, (x0, x1) in enumerate(HOUSES):
    doors.append(house(x0, x1, HY_0, HY_1, f'h{(k + 1) % 4}'))


def fence(xa, ya, xb, yb, gates=()):
    L = math.hypot(xb - xa, yb - ya)
    ux, uy = (xb - xa) / L, (yb - ya) / L
    s = 0.15
    while s < L - 0.1:
        px, py = xa + ux * s, ya + uy * s
        if not any(abs(px - gx) < 0.75 and abs(py - gy) < 0.75 for gx, gy in gates):
            K.box('fence', px - 0.06, py - 0.06, px + 0.06, py + 0.06, TZ - 0.2, TZ + 1.0)
        s += 0.34
    segs_ = []
    a = 0.0
    for gx, gy in sorted(gates):
        t = (gx - xa) * ux + (gy - ya) * uy
        segs_.append((a, t - 0.75))
        a = t + 0.75
    segs_.append((a, L))
    for a, b in segs_:
        if b - a < 0.2:
            continue
        for z in (TZ + 0.3, TZ + 0.75):
            rod('fence', (xa + ux * a, ya + uy * a, z), (xa + ux * b, ya + uy * b, z), 0.07, 0.1)


fence(-34.5, FY, 16.5, FY, gates=[(xd, FY) for xd in doors])
for x in (-34.5, -22.0, -9.0, 4.0, 16.5):
    fence(x, FY, x, HY_0 - 0.2)
for xd in doors:                                       # the gravel paths up to the porches
    K.box('path', xd - 0.65, FY, xd + 0.65, HY_0 - 1.35, TZ - 0.12, TZ + 0.05)
    for s_ in (-1, 1):
        K.box('fence', xd + s_ * 0.75 - 0.09, FY - 0.09, xd + s_ * 0.75 + 0.09, FY + 0.09, TZ - 0.2, TZ + 1.25)
        K.blob('fence', xd + s_ * 0.75, FY, TZ + 1.32, 0.12)

# ================================================================== trees: spruce and birch in groups on the valley sides and round the houses
SAMPLES = []
for x in range(int(HX0), int(HX1) + 1, 3):
    for z in (1.0, 6.0, 11.0, 16.0, 20.0):
        SAMPLES.append((float(x), HY0 - 0.7, ZL + z))
for y in (-3.0, 1.0, 5.0, 9.0, 13.0):
    for z in (1.0, 6.0, 11.0, 16.0, 21.0):
        SAMPLES.append((PX0 - 0.7, y, ZL + z))
for x in (-39.0, -36.0, -33.0):
    for z in (1.0, 6.0, 11.0, 16.0, 21.0):
        SAMPLES.append((x, PY0 - 0.7, ZL + z))
for x in (14.0, 16.0, 18.0, 20.0):
    for z in range(1, 37, 4):
        SAMPLES.append((x, TY0 - 0.7, ZL + z))
for x in range(21, 41, 3):
    for z in range(1, 24, 4):
        SAMPLES.append((float(x), GY0 - 0.7, ZL + z))
for x in (-14.0, -7.0, 0.0, 7.0, 14.0):
    for y in range(15, int(VH[2]) + 1, 3):
        SAMPLES.append((x, float(y), zc(y) + 0.5))
for x in range(-15, 16, 5):
    for z in (1.0, 4.0, 7.0, 10.0):
        SAMPLES.append((float(x), VH[2] - 0.5, ZP + z))
for y in range(-24, -2, 2):
    SAMPLES.append((BX, float(y), ZL + 1.0))
    SAMPLES.append((BX, float(y), ZL + 7.5))
for x in range(-40, 44, 5):
    SAMPLES.append((float(x), brink(x) - 1.0, ZL * 0.35))
    SAMPLES.append((float(x), brink(x) - 0.5, ZL * 0.75))


def blocks_view(X, Y, r, top):
    for px, py, pz in SAMPLES:
        dx, dy = X - px, Y - py
        t = dx * CAMX + dy * CAMY
        if t <= 0.0:
            continue
        lat = abs(-dx * CAMY + dy * CAMX)
        if lat < r + 0.4 and pz + max(0.0, t - r) * TAN_EL < top:
            return True
    return False


SPR = [[] for _ in range(3)]
BIR = [[] for _ in range(3)]
TV, TF = [], []
BKV, BKF = [], []


def stem(V, F, X, Y, z0, z1, r0, r1, sides=6):
    base = len(V)
    for k in range(sides):
        a = 2 * math.pi * k / sides
        V.append(T(X + r0 * math.cos(a), Y + r0 * math.sin(a), z0))
        V.append(T(X + r1 * math.cos(a), Y + r1 * math.sin(a), z1))
    for k in range(sides):
        j = (k + 1) % sides
        F.append((base + 2 * k, base + 2 * j, base + 2 * j + 1, base + 2 * k + 1))


def spruce(X, Y, h, tr, tone):
    """A spruce: a narrow crown, its body a tall smooth swelling with uneven lumps round its skirt and shoulders, its
    top drawn in to a small crown; never a cone or stacked balls."""
    z = H(X, Y)
    stem(TV, TF, X, Y, z - 0.3, z + 0.3 * h, 0.24, 0.14)
    wd = h * tr.uniform(0.15, 0.18)
    L = SPR[tone]
    L.append((T(X, Y, z + 0.5 * h), 0.85 * wd * S, 0.42 * h / (0.85 * wd)))
    for _k in range(tr.randint(4, 5)):
        a, o = tr.uniform(0, 2 * math.pi), wd * tr.uniform(0.45, 0.7)
        L.append((T(X + o * math.cos(a), Y + o * math.sin(a), z + h * tr.uniform(0.18, 0.32)), wd * tr.uniform(0.7, 0.88) * S, tr.uniform(1.05, 1.35)))
    for _k in range(2):
        a, o = tr.uniform(0, 2 * math.pi), wd * tr.uniform(0.2, 0.4)
        L.append((T(X + o * math.cos(a), Y + o * math.sin(a), z + h * tr.uniform(0.52, 0.64)), wd * tr.uniform(0.55, 0.7) * S, tr.uniform(1.2, 1.6)))
    L.append((T(X + tr.uniform(-0.15, 0.15), Y + tr.uniform(-0.15, 0.15), z + 0.84 * h), wd * 0.42 * S, 2.1))


def birch(X, Y, h, tr, tone, z=None):
    """A birch: a white trunk and an oval crown of soft lumps."""
    z = H(X, Y) if z is None else z
    stem(BKV, BKF, X, Y, z - 0.3, z + 0.62 * h, 0.2, 0.1)
    c = z + 0.64 * h
    wd = 0.2 * h
    L = BIR[tone]
    L.append((T(X, Y, c), wd * S, 1.15))
    for _k in range(tr.randint(4, 5)):
        a, o = tr.uniform(0, 2 * math.pi), wd * tr.uniform(0.45, 0.65)
        L.append((T(X + o * math.cos(a), Y + o * math.sin(a), c + wd * tr.uniform(-0.45, 0.3)), wd * tr.uniform(0.55, 0.75) * S, tr.uniform(0.8, 1.0)))
    L.append((T(X + tr.uniform(-0.3, 0.3), Y + tr.uniform(-0.3, 0.3), c + 0.6 * wd), wd * 0.62 * S, 1.0))


def busy(X, Y):
    """Spots kept clear of trees: the buildings, the penstocks' clearing, the yard, the bridge's pad and path."""
    if -43.0 < X < 42.5 and Y < 17.5 and Y > brink(X) - 1.0:
        return True
    if abs(X) < 19.5 and YS0 - 4.0 < Y < VH[3] + 2.5:
        return True
    if abs(X - BX) < 4.5 and -29.5 < Y < -18.0:
        return True
    if RX0 - 2.5 < X < RX1 + 2.5 and RY - 3.0 < Y < RY + 3.2:
        return True
    if -36.0 < X < 17.5 and FY - 0.6 < Y < HY_1 + 1.0:
        return True
    return False


tr = random.Random(31)
placed = []
grid_ = {}
for _ in range(26000):
    X, Y = tr.uniform(-64.0, 64.0), tr.uniform(-56.0, 75.0)
    r0 = PL.r(X, Y)
    if r0 > REACH - 1.2 or not in_forest(X, Y) or busy(X, Y):
        continue
    if nz(X / 9.0, Y / 9.0, 4.4) > 0.38:              # glades
        continue
    birchy = nz(X / 13.0, Y / 13.0, 9.1) > 0.12
    h = tr.uniform(7.0, 10.0) if birchy else tr.uniform(9.5, 14.5)
    h *= 0.75 + 0.25 * smooth((REACH - 2.0 - r0) / 8.0)
    if r0 + 0.27 * h > REACH - 0.6:
        continue
    gx_, gy_ = int(X // 4), int(Y // 4)
    sp = 2.3 if not birchy else 2.6
    if any(math.hypot(X - ox, Y - oy) < sp for i in (-1, 0, 1) for j in (-1, 0, 1) for ox, oy in grid_.get((gx_ + i, gy_ + j), ())):
        continue
    z = H(X, Y)
    if blocks_view(X, Y, 0.2 * h, z + h):
        continue
    grid_.setdefault((gx_, gy_), []).append((X, Y))
    tone = 0 if nz(X / 7.0, Y / 7.0, 2.5) > 0.12 else (2 if nz(X / 7.0, Y / 7.0, 2.5) < -0.15 else 1)
    if birchy and tr.random() < 0.7:
        birch(X, Y, h, tr, tone)
    else:
        spruce(X, Y, h, tr, tone)
    placed.append((X, Y))
print('TREES', len(placed))
for X, Y, h in ((-37.5, -28.5, 8.5), (-36.6, -25.6, 7.2), (-22.0, -22.6, 8.0), (-9.0, -22.4, 7.6), (4.0, -22.8, 8.2), (18.0, -29.5, 8.6),
                (20.6, -33.2, 7.4), (23.0, -30.6, 8.0), (-30.0, -36.8, 7.0), (-38.5, -34.0, 7.8), (17.8, -25.8, 7.0)):
    if PL.r(X, Y) < REACH - 3.5 and not blocks_view(X, Y, 0.2 * h, TZ + h):
        birch(X, Y, h, tr, tr.randrange(3), z=TZ)
for X, Y, h in ((-43.0, -31.0, 11.0), (-45.5, -27.5, 12.0), (-41.0, -35.5, 10.0)):
    if PL.r(X, Y) < REACH - 3.5 and not blocks_view(X, Y, 0.2 * h, H(X, Y) + h):
        spruce(X, Y, h, tr, tr.randrange(3))
SPRUCE_MATS = [material(f'rjSpruce{k}', c, 0.88, vary=v, vary_scale=1.0 / (1.6 * S), bump=0.4, bump_scale=1.0 / (0.25 * S))
               for k, (c, v) in enumerate((('#2f4a33', '#38553b'), ('#36513a', '#3f5c42'), ('#2a432f', '#324d36')))]
BIRCH_MATS = [material(f'rjBirch{k}', c, 0.85, vary=v, vary_scale=1.0 / (1.6 * S), bump=0.35, bump_scale=1.0 / (0.3 * S))
              for k, (c, v) in enumerate((('#7d9e48', '#8aab53'), ('#8aa853', '#97b35e'), ('#6f9343', '#7b9e4b')))]
for k in range(3):
    if SPR[k]:
        blob_cloud(f'rjSpruces{k}', SPRUCE_MATS[k], SPR[k], subdivisions=2)
    if BIR[k]:
        blob_cloud(f'rjBirches{k}', BIRCH_MATS[k], BIR[k], subdivisions=2)
emit('rjTrunks', TV, TF, [material('rjBark', '#5d4d40', 0.9)], smooth_=True)
emit('rjBirchTrunks', BKV, BKF, [material('rjBirchBark', '#e5e2d9', 0.8)], smooth_=True)

# ---- tussocks on the valley floor, in the clearing and at the shelf's ends; rocks in the clearing
TUV, TUF = [[], [], []], [[], [], []]
tu = random.Random(41)
nt = 0
for _ in range(30000):
    if nt >= 1500:
        break
    X, Y = tu.uniform(-62.0, 62.0), tu.uniform(-56.0, 70.0)
    if PL.r(X, Y) > REACH - 1.5:
        continue
    d = Y - yr(X)
    clearing = abs(X) < 19.5 and YS0 - 1.0 < Y < YS1 and not (-19.0 < X < -16.0) and not (abs(X) < 15.8)
    floor = d < -RIV - 2.0 and hill(X, Y) < 2.0 and not (RY - 2.6 < Y < RY + 2.6 and X < RX1 + 1.5) and not (-34.6 < X < 16.6 and FY - 0.3 < Y < HY_1 + 0.5)
    edge = Y > brink(X) + 1.5 and abs(X) > 43.0 and not in_forest(X, Y)
    if not (clearing or floor or edge):
        continue
    D = nz(X / 9.0, Y / 9.0, 6.6) + 0.45 * nz(X / 3.0, Y / 3.0, 7.7)
    front = floor and Y < RY - 2.4
    if tu.random() > (0.4 if front else 0.05) + 0.9 * smooth((D + 0.05) / 0.45):
        continue
    h = tu.uniform(0.65, 1.0) * S
    ti = 0 if D > 0.35 else (1 if D > 0.15 else 2)
    _tussock(TUV[ti], TUF[ti], X * S, (Y - OY) * S, H(X, Y) * S - 0.12 * h, h, tu)
    nt += 1
for k, (c, v) in enumerate((('#86944a', '#93a052'), ('#97974f', '#a3a35b'), ('#6c8a3c', '#789646'))):
    if TUV[k]:
        emit(f'rjTussocks{k}', TUV[k], TUF[k], [material(f'rjTussock{k}', c, 0.9, vary=v, vary_scale=200.0)], smooth_=True)
RV, RF, RI = [], [], []
for _ in range(160):
    X, Y = tu.uniform(-19.0, 19.0), tu.uniform(YS0 + 0.5, YS1 - 0.5)
    if abs(X) < 15.6 or -18.8 < X < -16.6:
        continue
    n0 = len(RF)
    _block(RV, RF, X * S, (Y - OY) * S, (H(X, Y) - 0.3) * S, tu.uniform(0.35, 1.1) * S, tu)
    RI.extend([tu.randrange(2)] * (len(RF) - n0))
nb_ = 0
for _ in range(600):                                   # boulders in the rough grass in front of the siding and at the valley's ends
    if nb_ >= 34:
        break
    X, Y = tu.uniform(-50.0, 50.0), tu.uniform(-52.0, -20.0)
    if PL.r(X, Y) > REACH - 2.5 or Y - yr(X) > -RIV - 2.5 or hill(X, Y) > 1.5:
        continue
    if not (Y < RY - 2.8 or X < -36.5 or X > 27.5):
        continue
    n0 = len(RF)
    _block(RV, RF, X * S, (Y - OY) * S, (H(X, Y) - 0.25) * S, tu.uniform(0.4, 0.95) * S, tu)
    RI.extend([tu.randrange(2)] * (len(RF) - n0))
    nb_ += 1
emit('rjOutcrops', RV, RF, STONES, RI)

# ================================================================== people
spots = [(-20.0, brink(-20.0) + 1.6, ZL), (-6.0, brink(-6.0) + 1.8, ZL), (5.5, brink(5.5) + 1.5, ZL), (24.0, brink(24.0) + 2.0, ZL),
         (-36.5, brink(-36.5) + 1.9, ZL), (BX - 0.6, -12.0, DECK), (BX + 0.5, -15.5, DECK), (-17.6, VH[2] + 1.6, ZP), (17.2, VH[2] + 1.0, ZP),
         (-17.65, YS0 + (YS1 - YS0) * 15.5 / NSTEP, ZL + (ZP - ZL) * 16 / NSTEP), (-22.0, FY + 1.0, TZ), (-4.5, FY - 1.6, TZ), (5.0, FY + 1.2, TZ),
         (-24.5, RY + 2.9, TZ), (21.5, RY + 2.6, TZ), (-27.0, FY - 1.4, TZ)]
K.people(spots, PL.people_scale(1.5), seed=1911)

K.build(MATS)
Rz = Matrix.Rotation(ROT, 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = Rz @ ob.matrix_world
render('rjukan')
