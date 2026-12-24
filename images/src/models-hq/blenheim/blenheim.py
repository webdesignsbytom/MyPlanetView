# Blenheim Palace in the high-quality look (hq.py, parts.py), laid out in metres with the north front along
# x, then turned so it is seen three-quarters on: Vanbrugh's palace in honey-coloured limestone, its ashlar
# varied in tone from block to block; the giant Corinthian portico of the north front, fluted columns under
# a pediment carrying the Marlborough arms, the Great Hall's clerestory rising behind it under an open
# pediment; the centre's giant pilasters and its arched and pedimented windows; the four corner towers in
# banded rustication, their arched windows and bracketed cornices, crowned by pierced stone finials round
# an open belvedere, each finished with a ducal coronet and a gilded ball; balustrades along every roofline
# with their urns, flaming grenades and trophies of arms; Vanbrugh's arched chimney stacks; the curved
# Doric colonnades sweeping forward to the two long ranges of the kitchen and stable courts and their gate
# towers, the east one with its clock; the Great Court in pale gravel patterned with bands of setts,
# visitors crossing it; beyond its gate the avenue on to Vanbrugh's Grand Bridge, its great arch over
# Capability Brown's lake between rusticated pavilions and two lesser arches, swans and a rowing boat on
# the water; and the park round about, grassy banks falling to the lake, clumps of oak, lime and cedar.
# The ground is one piece with the base (ground_tile): its side the lake's water, cut flat and matte, and
# soil over beds of limestone under the park.
# Run: blender -b --factory-startup -P blenheim.py -- blenheim-1024.png 1024 blenheim.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mnoise

setup(base=False)
PL = Plan(0.0124, origin=(0.0, -45.0))
S = PL.S
rng = random.Random(1705)                      # the year the first stone was laid
ZP = 10.0                                      # the park's level over the lake: the palace's ground


class Raised(Plan):
    """The plan lifted to the park's level: the palace and its court are laid out on it."""

    def p(self, x, y, z=0.0):
        return Plan.p(self, x, y, z + ZP)


PR = Raised(S, origin=(PL.ox, PL.oy))

TX, TY, TH = 48.0, (0.0, 46.0), 7.0           # the corner towers: their centres' x, their two rows' y, their half-width
BX, CX = TX - TH, 22.0                        # the main block's ends between the towers; the half-width of its centre
QC, QR = -17.0, 18.0                          # the curved colonnades: their centre's y (about x = +-55), their columns' radius
RANGE = (71.6, 84.0, -64.0, -17.0)            # the court's two long ranges: |x| inside and out, y from and to
GATE = (65.0, 91.0, -78.0, -64.0)             # their gate towers
NORTH = -76.0                                 # the Great Court's north wall
BW = 8.0                                      # the bridge's half-width to the outside of its parapets
PATHS = [[(96.0, -60.0), (100.0, -84.0), (88.0, -102.0), (76.0, -112.0)], [(-96.0, -56.0), (-94.0, -84.0), (-72.0, -110.0)]]


def mix_in(mat, fac, colour):
    """Mixes `colour` (a hex colour) into the material's colour by the socket `fac`."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base_ = n['Principled BSDF'].inputs['Base Color']
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    l.new(fac, m.inputs['Factor'])
    l.new(base_.links[0].from_socket, m.inputs[6])
    m.inputs[7].default_value = lin(colour)
    l.new(m.outputs[2], base_)


def ranged(mat, src, lo, hi, amount):
    """The socket `src` mapped from lo..hi onto 0..amount."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(src, r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = lo, hi
    r.inputs['To Max'].default_value = amount
    return r.outputs['Result']


def noise(mat, size, stretch=1.0, detail=3.0):
    """Noise over the model, its features about `size` metres across and `stretch` times as tall."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (size * S), 1.0 / (size * S), 1.0 / (size * stretch * S))
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Detail'].default_value = detail
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    return nz.outputs['Fac']


def grass(name, base, light, dry, lush):
    """Grass: paler and drier in patches, lusher in the hollows, in tufts close to."""
    mat = material(name, base, 0.95, vary=light, vary_scale=14, bump=0.9, bump_scale=900)
    mix_in(mat, ranged(mat, noise(mat, 9.0), 0.55, 0.68, 0.5), dry)
    mix_in(mat, ranged(mat, noise(mat, 5.0), 0.58, 0.7, 0.45), lush)
    return mat


def ashlar(name, base, shade, light, course, strength):
    """Honey limestone: its blocks varied in tone, weathered darker in patches, its courses faintly lined."""
    mat = material(name, base, 0.8, vary=shade, vary_scale=10, bump=0.1, bump_scale=250)
    mix_in(mat, ranged(mat, noise(mat, 7.0), 0.5, 0.72, 0.4), shade)
    mix_in(mat, ranged(mat, noise(mat, 1.6, 0.4), 0.56, 0.7, 0.3), light)
    return cavity(banded(mat, 'Z', 0.314 / (course * S), strength=strength), 0.012, 0.6)


M['blStone'] = ashlar('blStone', '#d8bd84', '#c4a56e', '#e5ce9b', 0.7, 0.12)
M['blRustic'] = ashlar('blRustic', '#d3b77d', '#be9f68', '#e0c894', 1.25, 0.5)
M['blTrim'] = cavity(material('blTrim', '#e6d3a4', 0.7, vary='#dac592', vary_scale=12, bump=0.06, bump_scale=300), 0.01, 0.6)
M['blLead'] = material('blLead', '#8c9295', 0.55, vary='#80878b', vary_scale=14, bump=0.05, bump_scale=200, metallic=0.15)
M['blSash'] = material('blSash', '#efece4', 0.5)
M['blDoor'] = material('blDoor', '#3b3229', 0.6)
M['blShade'] = material('blShade', '#3a3229', 0.85)
M['blIron'] = material('blIron', '#2b2b2c', 0.5, metallic=0.4)
M['blWater'] = material('blWater', '#3d6670', 0.15, vary='#46717a', vary_scale=6, bump=0.06, bump_scale=60, coat=0.2)
M['blWaterCut'] = material('blWaterCut', '#2d515a', 0.6)
M['blGravel'] = material('blGravel', '#d5cdb9', 0.9, vary='#c9c0ab', vary_scale=200, bump=0.4, bump_scale=1500)
M['blSetts'] = masonry('blSetts', '#948a7b', '#6f675c', scale=500, rough=0.85, vary='#8a8072')
M['blPath'] = material('blPath', '#c9b993', 0.9, vary='#bdac86', vary_scale=200, bump=0.4, bump_scale=1500)
M['blGrass'] = grass('blGrass', '#5f8c3d', '#699644', '#87994f', '#4f7a33')
M['blLawn'] = grass('blLawn', '#6a9a44', '#74a44b', '#89a554', '#5c8a3a')
M['blShore'] = material('blShore', '#5d6941', 0.9, vary='#67714b', vary_scale=30)
M['blFloor'] = material('blFloor', '#46602f', 0.95, vary='#4e6835', vary_scale=30)
M['blSoil'] = material('blSoil', '#5a4a3a', 0.95, vary='#4f4133', vary_scale=30, bump=0.8, bump_scale=400)
M['blBed'] = material('blBed', '#a89572', 0.9, vary='#a99470', vary_scale=10, bump=0.6, bump_scale=300)
M['blBed2'] = material('blBed2', '#9a8766', 0.9, vary='#907e5e', vary_scale=10, bump=0.6, bump_scale=300)
M['blOak'] = material('blOak', '#4a7431', 0.85, vary='#547e38', vary_scale=40, bump=0.6, bump_scale=300)
M['blLime'] = material('blLime', '#6a9342', 0.85, vary='#749c49', vary_scale=40, bump=0.6, bump_scale=300)
M['blCedar'] = material('blCedar', '#2f4e33', 0.85, vary='#375738', vary_scale=40, bump=0.6, bump_scale=300)
M['blBark'] = material('blBark', '#4a3d30', 0.85)
M['blHull'] = material('blHull', '#2f5a45', 0.5, coat=0.2)
M['blSwan'] = material('blSwan', '#f3f2ed', 0.5)
M['blBill'] = material('blBill', '#d88f2e', 0.5)


# ------------------------------------------------------------------ the ground: the park's level, the lake in its valley
def nz2(x, y, f, seed):
    return mnoise.noise(Vector((x * f, y * f, seed)))


def seg_d(x, y, pts):
    """How far (x, y) is from a line through the points."""
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def lake_in(x):
    """The lake's near shore, on the palace's side."""
    return -100.0 - 0.0025 * x * x + 2.0 * nz2(x, 0.0, 0.035, 3.0)


def lake_out(x):
    """Its far shore, curving away out of the base on either hand."""
    return -136.0 - 0.004 * x * x + 2.0 * nz2(x, 0.0, 0.04, 5.0)


YC = (lake_in(0.0) + lake_out(0.0)) / 2        # the bridge's great arch stands over the lake's middle
YS, YN = lake_in(0.0) + 19.0, lake_out(0.0) - 15.0   # the bridge's two ends, on the park's level


def height(x, y):
    a, b = lake_in(x), lake_out(x)
    if b < y < a:
        return 0.0
    if y >= a:
        s = sst(0.0, 18.0, y - a)
    else:                                                               # the far bank, falling away again towards the base's edge
        s = sst(0.0, 14.0, b - y) * (1.0 - 0.75 * sst(PL.reach - 15.0, PL.reach - 1.0, PL.r(x, y)))
    return max(0.0, ZP * s + 0.8 * nz2(x, y, 0.04, 2.0) * 4.0 * s * (1.0 - s))


def world_h(x, y):
    return height(x / S + PL.ox, y / S + PL.oy) * S


def clear(x, y, m):
    """Whether a tree may stand at (x, y) with m metres of crown round it: inside the base, off the palace
    and its lawns, out of the view down the avenue to the bridge, and off the lake."""
    if PL.r(x, y) > PL.reach - m - 1.5:
        return False
    if -96.0 - m < x < 96.0 + m and NORTH - 8.0 - m < y < 58.0:
        return False
    if (abs(x) < 20.0 + m or x < 40.0 and y > lake_in(x) + 9.0) and y < NORTH:   # only low by the water before the court
        return False
    return not (lake_out(x) - 3.0 < y < lake_in(x) + 3.0)


CLUMPS = []
for _ in range(5000):                                                   # Capability Brown's clumps about the park
    if len(CLUMPS) == 18:
        break
    cx, cy, ra = rng.uniform(-PL.reach, PL.reach) + PL.ox, rng.uniform(-PL.reach, PL.reach) + PL.oy, rng.uniform(7.0, 14.0)
    if clear(cx, cy, 4.0) and all(math.hypot(cx - a, cy - b) > ra + rb + 5.0 for a, b, rb in CLUMPS):
        CLUMPS.append((cx, cy, ra))


def in_clump(x, y):
    return any(math.hypot(x - a, y - b) < ra + 1.5 * nz2(x, y, 0.2, a) for a, b, ra in CLUMPS)


def court(x, y):
    """The Great Court's pattern: bands of setts down the middle and across it, an oval where they cross,
    and a panel in each quarter edged in setts with a lozenge in it; the rest pale gravel."""
    ax, dy = abs(x), y + 47.0
    if (ax < 4.0 and y < -13.0) or abs(dy) < 1.8 or abs(math.hypot(x / 16.0, dy / 11.0) - 1.0) < 0.1:
        return 3
    for y0, y1 in ((-72.0, -52.0), (-42.0, -18.0)):
        if y0 < y < y1 and 18.0 < ax < 60.0:
            if min(ax - 18.0, 60.0 - ax, y - y0, y1 - y) < 1.2:
                return 3
            if abs(abs(ax - 39.0) / 21.0 + abs(y - (y0 + y1) / 2) / ((y1 - y0) / 2) - 0.75) < 0.05:
                return 3
    return 2


def pick(z, nz, x, y):
    x, y = x / S + PL.ox, y / S + PL.oy
    a, b = lake_in(x), lake_out(x)
    if b < y < a:
        return 0
    if min(abs(y - a), abs(y - b)) < 1.2:
        return 6
    if abs(x) < 6.5 and (y < YN or YS < y < NORTH):
        return 4                                                        # the avenue on to the bridge, and on beyond it
    if abs(x) < RANGE[0] and NORTH < y < 0.0:
        return court(x, y)
    if any(seg_d(x, y, p) < 1.6 for p in PATHS):
        return 4
    if -96.0 < x < 96.0 and -92.0 < y < 60.0:
        return 5
    if in_clump(x, y):
        return 7
    return 1


def side(z, x, y):
    """The lake's water, cut flat and matte; under the park a layer of soil over beds of limestone."""
    top = world_h(x, y)
    if top < 0.02 * S and z > -2.5 * S:
        return 9
    if z > top - 1.0 * S:
        return 8
    return 11 if int((z / S + 1.2 * nz2(x / S, y / S, 0.05, 6.0)) // 2.2) % 2 else 10


land = ground_tile(world_h, [M['blWater'], M['blGrass'], M['blGravel'], M['blSetts'], M['blPath'], M['blLawn'], M['blShore'], M['blFloor'],
                             M['blSoil'], M['blWaterCut'], M['blBed'], M['blBed2']], pick, rings=360, segs=1100, side=side, side_rows=70)
BEFORE = set(bpy.data.objects)
KP, KG = Kit(PR), Kit(PL)                      # the palace on the park's level; the bridge and the lake
LIMBS = {}


# ------------------------------------------------------------------ small parts
def pipe(bm, pts, r0, r1, sides=8):
    """A tapering round pipe along points in the model into a shared mesh, its radii in metres."""
    rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = t.cross(Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))).normalized()
        b = t.cross(a)
        r = (r0 + (r1 - r0) * i / (len(pts) - 1)) * S
        rings.append([bm.verts.new(p + (a * math.cos(2 * math.pi * k / sides) + b * math.sin(2 * math.pi * k / sides)) * r) for k in range(sides)])
    for ra, rb in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new((ra[k], ra[j], rb[j], rb[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def limb(key, pts, r0, r1, sides=8):
    pipe(LIMBS.setdefault(key, bmesh.new()), pts, r0, r1, sides)


def cone(K, x, y, r1, r2, za, zb, n=12, role='trim', turn=Matrix.Identity(4)):
    """A round piece (a drum, a cone, a disc) on (x, y) from za to zb, its radius r1 below and r2 above,
    turned by `turn` about its middle."""
    bmesh.ops.create_cone(K.bm(role), cap_ends=True, cap_tris=False, segments=n, radius1=r1 * S, radius2=r2 * S, depth=(zb - za) * S,
                          matrix=Matrix.Translation(K.pl.p(x, y, (za + zb) / 2)) @ turn)


def ball(K, x, y, z, r, role='trim'):
    bmesh.ops.create_icosphere(K.bm(role), subdivisions=2, radius=r * S, matrix=Matrix.Translation(K.pl.p(x, y, z)))


def bar(K, x, y, z, w, d, h, turn, role='trim'):
    """A w x d x h block about (x, y, z), turned by `turn`."""
    bmesh.ops.create_cube(K.bm(role), size=1.0, matrix=Matrix.Translation(K.pl.p(x, y, z)) @ turn @ Matrix.Diagonal((w * S, d * S, h * S, 1.0)))


def urn(K, x, y, z, s=1.0):
    """A stone urn on its plinth, 2.2 s metres tall."""
    K.box('trim', x - 0.45 * s, y - 0.45 * s, x + 0.45 * s, y + 0.45 * s, z, z + 0.3 * s)
    for r1, r2, za, zb in ((0.2, 0.3, 0.3, 0.5), (0.3, 0.56, 0.5, 0.98), (0.56, 0.4, 0.98, 1.32), (0.42, 0.2, 1.32, 1.56), (0.13, 0.0, 1.56, 1.85)):
        cone(K, x, y, r1 * s, r2 * s, z + za * s, z + zb * s, 10)


def grenade(K, x, y, z, s=1.0):
    """A flaming grenade: a stone ball on a foot, flames licking up from it."""
    K.box('trim', x - 0.45 * s, y - 0.45 * s, x + 0.45 * s, y + 0.45 * s, z, z + 0.35 * s)
    cone(K, x, y, 0.2 * s, 0.3 * s, z + 0.35 * s, z + 0.55 * s, 8)
    ball(K, x, y, z + 1.0 * s, 0.48 * s)
    cone(K, x, y, 0.3 * s, 0.0, z + 1.3 * s, z + 2.4 * s, 5, turn=Matrix.Rotation(0.3, 4, 'Z'))
    for t in (-1, 1):
        cone(K, x + 0.24 * s * t, y, 0.17 * s, 0.0, z + 1.3 * s, z + 1.95 * s, 5, turn=Matrix.Rotation(0.45 * t, 4, 'Y'))


def trophy(K, x, y, z, s=1.0, nx=0.0, ny=-1.0):
    """A trophy of arms carved in stone, facing (nx, ny): a breastplate and plumed helmet before a fan of
    standards and pikes, a shield on either hand, on a pedestal."""
    face = Matrix.Rotation(math.atan2(ny, nx) + math.pi / 2, 4, 'Z')    # its x along the wall, its -y out
    ux, uy = -ny, nx
    K.box('trim', x - 0.8 * s, y - 0.8 * s, x + 0.8 * s, y + 0.8 * s, z, z + 0.9 * s)
    cone(K, x, y, 0.55 * s, 0.75 * s, z + 0.9 * s, z + 2.0 * s, 8)
    ball(K, x, y, z + 2.4 * s, 0.45 * s)
    bar(K, x, y, z + 2.95 * s, 0.7 * s, 0.16 * s, 0.35 * s, face)
    for t, ln in ((-0.5, 3.4), (0.5, 3.4), (-0.22, 3.0), (0.22, 3.0)):
        sn, cs = math.sin(t), math.cos(t)
        bar(K, x + ux * sn * ln * s / 2 - nx * 0.25 * s, y + uy * sn * ln * s / 2 - ny * 0.25 * s, z + 0.9 * s + cs * ln * s / 2,
            0.12 * s, 0.12 * s, ln * s, face @ Matrix.Rotation(t, 4, 'Y'))
        if abs(t) > 0.3:                                                # the standards' colours, hanging beside their staffs' tops
            off = (sn * (ln - 0.5) + 0.4 * math.copysign(1.0, t)) * s
            bar(K, x + ux * off - nx * 0.25 * s, y + uy * off - ny * 0.25 * s, z + 0.6 * s + cs * (ln - 0.5) * s, 0.8 * s, 0.08 * s, 0.6 * s, face)
    for t in (-1, 1):
        cone(K, x + ux * 0.78 * s * t + nx * 0.15 * s, y + uy * 0.78 * s * t + ny * 0.15 * s, 0.5 * s, 0.5 * s,
             z + 1.49 * s, z + 1.61 * s, 12, turn=face @ Matrix.Rotation(math.pi / 2, 4, 'X'))


def pierced(K, x, y, z, w, h, p):
    """An open stone frame w metres square on (x, y) from z, h high: a pier p thick at each corner, an arch
    springing between them on every side, a slab over all."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box('trim', x + sx * w / 2, y + sy * w / 2, x + sx * (w / 2 - p), y + sy * (w / 2 - p), z, z + h)
    ra, zt = w / 2 - p, z + h - 0.16 * w
    zc = zt - ra - 0.1 * w
    K.box('trim', x - w / 2, y - w / 2, x + w / 2, y + w / 2, zt, z + h)
    for nx, ny in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        for t in (-1, 1):
            prof = [(t * ra * math.cos(k * math.pi / 12), zc + ra * math.sin(k * math.pi / 12)) for k in range(7)] + [(0.0, zt), (t * ra, zt)]
            K.relief('trim', x + nx * w / 2, y + ny * w / 2, nx, ny, -p, 0.0, prof)


def coronet(K, x, y, z, r, gilt):
    """A ducal coronet in stone, its circlet set with strawberry leaves, a gilded ball over it."""
    cone(K, x, y, 0.85 * r, r, z, z + 0.4 * r, 16)
    cone(K, x, y, 0.8 * r, 0.25 * r, z + 0.4 * r, z + 0.95 * r, 12)
    for k in range(8):
        a = k * math.pi / 4
        cone(K, x + 0.9 * r * math.cos(a), y + 0.9 * r * math.sin(a), 0.2 * r, 0.0, z + 0.4 * r, z + 0.8 * r, 5)
    K.blob('gold', x, y, z + 0.95 * r + 0.85 * gilt, gilt)


def pillar(K, x, y, z0, h, r, corinthian=True):
    """A column: its plinth and base, the shaft tapering (fluted: its many facets), the capital (a bell of
    leaves, or the plain Doric echinus) and the abacus."""
    K.box('trim', x - 1.3 * r, y - 1.3 * r, x + 1.3 * r, y + 1.3 * r, z0, z0 + 0.35 * r)
    cone(K, x, y, 1.2 * r, 1.02 * r, z0 + 0.35 * r, z0 + 0.8 * r, 16)
    zc = z0 + h * (0.88 if corinthian else 0.93)
    cone(K, x, y, r, 0.86 * r, z0 + 0.8 * r, zc, 20)
    cone(K, x, y, 0.86 * r, (1.3 if corinthian else 1.15) * r, zc, z0 + h * 0.97, 12)
    K.box('trim', x - 1.4 * r, y - 1.4 * r, x + 1.4 * r, y + 1.4 * r, z0 + h * 0.97, z0 + h)


def win(x, y, z, w, h, nx, ny, shape='rect', hood=None):
    """A window of the palace: its stone surround, the glass, the white sash bars dividing its panes."""
    KP.window(x, y, z, w, h, nx, ny, shape, frame='trim', glass='glass', sill=shape == 'rect', hood=hood, bars=False, depth=0.3)
    top = h - w / 2 if shape == 'round' else h
    for t in (-1, 1):
        KP.opening('sash', x - ny * t * w / 6, y + nx * t * w / 6, z, 0.12, top, nx, ny, 'rect', 0.44)
    rows = max(2, round(top / 1.0))
    for k in range(1, rows):
        KP.opening('sash', x, y, z + top * k / rows, w, 0.1, nx, ny, 'rect', 0.44)


def sector(K, role, cx, cy, r0, r1, a0, a1, z0, z1, n=18):
    """A curved slab: the ring between radii r0 and r1 from angle a0 to a1 about (cx, cy)."""
    pts = [(cx + r1 * math.cos(a0 + (a1 - a0) * k / n), cy + r1 * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    pts += [(cx + r0 * math.cos(a1 - (a1 - a0) * k / n), cy + r0 * math.sin(a1 - (a1 - a0) * k / n)) for k in range(n + 1)]
    K.solid(role, pts, z0, z1)


def square(x, y, h):
    return [(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)]


# ------------------------------------------------------------------ the main block
FRONT = [(-BX, 0.0), (-CX, 0.0), (-CX, -2.0), (CX, -2.0), (CX, 0.0), (BX, 0.0), (BX, 46.0), (-BX, 46.0)]
KP.solid('stone', FRONT, -0.3, 21.0)
KP.plinth('trim', FRONT, h=1.4, out=0.35)
KP.string_course('trim', FRONT, 8.8, out=0.25, h=0.4)
KP.cornice('trim', FRONT, 21.0, out=0.9, h=1.3)
KP.hip('lead', -BX + 0.6, 0.6, BX - 0.6, 45.4, 21.0, 4.5, over=0.0)
for pts in ([(-BX, -0.4), (-CX - 0.4, -0.4), (-CX - 0.4, -2.4), (-12.8, -2.4)], [(12.8, -2.4), (CX + 0.4, -2.4), (CX + 0.4, -0.4), (BX, -0.4)],
            [(-BX - 0.4, TH), (-BX - 0.4, 46.0 - TH)], [(BX + 0.4, TH), (BX + 0.4, 46.0 - TH)]):
    KP.parapet(pts, 21.0, h=1.3, spacing=0.85)
ORN = ([(x, -0.4) for x in (-37.0, -31.5, -26.0, 26.0, 31.5, 37.0)] + [(x, -2.4) for x in (-17.0, 17.0)]
       + [(sx * (BX + 0.4), y) for sx in (-1, 1) for y in (15.0, 23.0, 31.0)])
for k, (x, y) in enumerate(ORN):                                        # the roofline's urns and flaming grenades on their piers
    KP.box('trim', x - 0.65, y - 0.65, x + 0.65, y + 0.65, 21.0, 22.6)
    (urn if k % 2 else grenade)(KP, x, y, 22.6, 1.1)
for t in (-1, 1):                                                       # trophies of arms over the centre's corners
    KP.box('trim', t * (CX + 0.4) - 0.9, -3.3, t * (CX + 0.4) + 0.9, -1.5, 21.0, 22.8)
    trophy(KP, t * (CX + 0.4), -2.4, 22.8, 1.0)
for sx in (-1, 1):                                                      # Vanbrugh's chimney stacks, two joined by an arch
    for x, y in ((27.0, 12.0), (27.0, 34.0), (34.5, 23.0)):
        cx = sx * x
        for t in (-1, 1):
            KP.box('stone', cx + t * 1.0, y - 1.4, cx + t * 2.6, y + 1.4, 21.0, 29.6)
            arch = [(cx + t * math.cos(k * math.pi / 12), 27.0 + math.sin(k * math.pi / 12)) for k in range(7)] + [(cx, 28.4), (cx + t, 28.4)]
            KP.prism_y('stone', y - 1.4, y + 1.4, arch)
        KP.box('stone', cx - 2.6, y - 1.4, cx + 2.6, y + 1.4, 28.4, 29.6)
        KP.box('trim', cx - 2.9, y - 1.7, cx + 2.9, y + 1.7, 29.6, 30.3)

# the centre's giant pilasters and windows, the wings' windows, the ends'
for t in (-1, 1):
    KP.pilasters(min(t * 12.0, t * 21.4), -2.0, max(t * 12.0, t * 21.4), -2.0, 2, 1.4, 19.8, w=1.3, out=0.4)
    for x in (t * 14.35, t * 19.05):
        win(x, -2.0, 2.6, 2.0, 4.8, 0, -1, 'round')
        win(x, -2.0, 10.4, 2.0, 5.4, 0, -1, hood='pediment')
        win(x, -2.0, 17.0, 1.5, 1.5, 0, -1)
    for x in (t * 26.0, t * 31.5, t * 37.0):
        win(x, 0.0, 2.6, 2.0, 4.6, 0, -1, 'round')
        win(x, 0.0, 10.4, 2.0, 5.4, 0, -1, hood='cornice')
        win(x, 0.0, 17.0, 1.5, 1.5, 0, -1)
    for y in (14.0, 20.0, 26.0, 32.0):
        win(t * BX, y, 2.6, 2.0, 4.6, t, 0, 'round')
        win(t * BX, y, 10.4, 2.0, 5.4, t, 0, hood='cornice')

# the Great Hall's clerestory, rising behind the portico under an open pediment
HALL = [(-12.5, -1.5), (12.5, -1.5), (12.5, 26.0), (-12.5, 26.0)]
KP.solid('stone', HALL, 18.0, 31.0)
KP.cornice('trim', HALL, 31.0, out=0.7, h=1.0)
KP.prism_y('lead', -0.9, 26.6, [(-13.0, 30.9), (13.0, 30.9), (0.0, 35.4)])
KP.prism_y('stone', -1.5, -0.8, [(-12.5, 31.0), (12.5, 31.0), (0.0, 35.4)])
for t in (-1, 1):                                                       # its raking cornices, broken open at the top
    KP.relief('trim', 0.0, -1.5, 0, -1, -0.3, 0.7, [(t * 13.3, 30.7), (t * 2.4, 34.54), (t * 2.4, 35.34), (t * 13.3, 31.5)])
    for y in (5.0, 11.5, 18.0):
        win(t * 12.5, y, 24.6, 2.4, 5.4, t, 0, 'round')
for x in (-6.5, 0.0, 6.5):
    win(x, -1.5, 22.2, 2.8, 6.4, 0, -1, 'round')
KP.box('trim', -1.6, -2.3, 1.6, -0.8, 33.4, 34.8)
trophy(KP, 0.0, -1.6, 34.8, 1.1)

# the portico: its steps, the giant Corinthian columns, the entablature and the pediment with the arms
for k in range(4):
    KP.box('trim', -12.6, -15.6 + 0.6 * k, 12.6, -11.0, -0.2, 0.4 * (k + 1))
KP.box('trim', -11.6, -12.8, 11.6, -2.0, -0.2, 1.6)
for x in (-9.45, -3.15, 3.15, 9.45):
    pillar(KP, x, -11.6, 1.6, 17.0, 0.85)
for t in (-1, 1):
    pillar(KP, t * 9.45, -6.8, 1.6, 17.0, 0.85)
    KP.relief('trim', t * 9.45, -2.0, 0, -1, -0.2, 0.45, [(-0.65, 1.6), (0.65, 1.6), (0.65, 18.6), (-0.65, 18.6)])
    win(t * 6.3, -2.0, 2.6, 2.0, 4.8, 0, -1, 'round')
    win(t * 6.3, -2.0, 10.4, 2.0, 5.4, 0, -1, hood='pediment')
    grenade(KP, t * 10.8, -12.4, 21.0, 1.0)
    KP.relief('trim', 0.0, -12.9, 0, -1, -0.3, 0.6, [(t * 11.6, 20.8), (0.0, 26.48), (0.0, 27.28), (t * 11.6, 21.6)])
win(0.0, -2.0, 11.0, 2.2, 5.0, 0, -1, hood='cornice')
KP.opening('trim', 0.0, -2.0, 1.4, 4.4, 8.0, 0, -1, 'round', 0.36)
KP.opening('door', 0.0, -2.0, 1.6, 3.6, 7.2, 0, -1, 'round', 0.44)
KP.box('trim', -10.6, -12.6, 10.6, -2.0, 18.6, 20.0)
KP.box('trim', -11.3, -13.2, 11.3, -2.0, 20.0, 21.0)
KP.prism_y('stone', -12.9, -2.0, [(-11.0, 21.0), (11.0, 21.0), (0.0, 26.4)])
KP.prism_y('lead', -13.2, -2.0, [(-11.8, 20.95), (0.0, 26.75), (11.8, 20.95), (11.8, 21.35), (0.0, 27.15), (-11.8, 21.35)])
KP.relief('trim', 0.0, -12.9, 0, -1, -0.2, 0.35, [(1.9 * math.cos(k * math.pi / 8), 23.0 + 1.5 * math.sin(k * math.pi / 8)) for k in range(16)])
coronet(KP, 0.0, -13.3, 24.4, 0.6, 0.25)
trophy(KP, 0.0, -12.6, 27.2, 1.0)

# the four corner towers: banded rustication, arched windows, bracketed cornices; on top pierced finials
# round an open belvedere, each finished with a coronet and a gilded ball
for sx in (-1, 1):
    for ty in TY:
        tx = sx * TX
        SQ = square(tx, ty, TH)
        KP.solid('rustic', SQ, -0.3, 28.5)
        KP.plinth('trim', SQ, h=1.4, out=0.35)
        KP.cornice('trim', SQ, 28.5, out=1.0, h=1.4)
        for nx, ny in [(sx, 0)] + ([(0, -1)] if ty == TY[0] else []):
            fx, fy = tx + nx * TH, ty + ny * TH
            for u in (-4.2, 0.0, 4.2):
                win(fx - ny * u, fy + nx * u, 2.6, 1.7, 3.8, nx, ny)
                win(fx - ny * u, fy + nx * u, 10.6, 2.0, 5.8, nx, ny, 'round')
            win(fx, fy, 19.6, 2.6, 5.4, nx, ny, 'round')
            for k in range(9):
                u = -5.6 + 1.4 * k
                KP.relief('trim', fx - ny * u, fy + nx * u, nx, ny, -0.2, 0.75, [(-0.22, 26.0), (0.22, 26.0), (0.22, 27.1), (-0.22, 27.1)])
        KP.parapet(square(tx, ty, 6.6), 28.5, closed=True, h=1.2, spacing=0.8)
        for cx in (-1, 1):
            for cy in (-1, 1):
                fx, fy = tx + cx * 5.4, ty + cy * 5.4
                KP.box('trim', fx - 1.25, fy - 1.25, fx + 1.25, fy + 1.25, 28.5, 30.2)
                pierced(KP, fx, fy, 30.2, 2.1, 3.8, 0.5)
                KP.box('trim', fx - 1.3, fy - 1.3, fx + 1.3, fy + 1.3, 34.0, 34.5)
                coronet(KP, fx, fy, 34.5, 0.9, 0.45)
        pierced(KP, tx, ty, 28.5, 5.8, 7.2, 1.1)
        KP.box('trim', tx - 3.3, ty - 3.3, tx + 3.3, ty + 3.3, 35.7, 36.5)
        KP.box('trim', tx - 2.4, ty - 2.4, tx + 2.4, ty + 2.4, 36.5, 37.2)
        coronet(KP, tx, ty, 37.2, 1.6, 0.95)
        cone(KP, tx, ty, 0.14, 0.0, 39.9, 41.8, 6, role='gold')

# ------------------------------------------------------------------ the colonnades, the court's two ranges and their gate towers
for sx in (-1, 1):
    qx = sx * (TX + TH)
    a0, a1 = math.pi / 2, (0.0 if sx > 0 else math.pi)
    sector(KP, 'stone', qx, QC, 21.4, 23.0, a0, a1, -0.3, 9.2)          # the back wall
    sector(KP, 'trim', qx, QC, 16.6, 23.3, a0, a1, 8.0, 9.4)            # the entablature
    sector(KP, 'trim', qx, QC, 16.8, 22.8, a0, a1, -0.3, 0.5)           # the floor
    sector(KP, 'lead', qx, QC, 16.4, 23.4, a0, a1, 9.4, 10.1)
    for k in range(7):
        a = a0 + (a1 - a0) * (k + 0.5) / 7
        pillar(KP, qx + QR * math.cos(a), QC + QR * math.sin(a), 0.5, 7.5, 0.5, corinthian=False)
    for k in (1, 3, 5):
        a = a0 + (a1 - a0) * k / 6
        urn(KP, qx + 17.2 * math.cos(a), QC + 17.2 * math.sin(a), 10.1, 0.9)

    xi, xo, y0, y1 = RANGE
    xa, xb = sorted((sx * xi, sx * xo))
    RG = [(xa, y0), (xb, y0), (xb, y1), (xa, y1)]
    KP.solid('stone', RG, -0.3, 13.6)
    KP.plinth('trim', RG, h=1.2, out=0.3)
    KP.string_course('trim', RG, 6.4, out=0.2, h=0.35)
    KP.cornice('trim', RG, 13.6, out=0.7, h=1.0)
    KP.hip('lead', xa + 0.5, y0 + 0.5, xb - 0.5, y1 - 0.5, 13.6, 3.6, over=0.0)
    KP.parapet([(sx * (xi - 0.3), y0 + 1.0), (sx * (xi - 0.3), y1 - 1.0)], 13.6, h=1.1, spacing=0.8)
    for k in range(5):
        y = -60.0 + 10.0 * k
        KP.box('trim', sx * (xi - 0.3) - 0.55, y - 0.55, sx * (xi - 0.3) + 0.55, y + 0.55, 13.6, 15.0)
        (grenade if k % 2 else urn)(KP, sx * (xi - 0.3), y, 15.0, 0.9)
    for fx, nx in ((sx * xi, -sx), (sx * xo, sx)):
        for k in range(7):
            win(fx, -22.0 - 6.0 * k, 1.8, 1.8, 3.8, nx, 0, 'round')
            win(fx, -22.0 - 6.0 * k, 8.0, 1.7, 3.6, nx, 0, hood='cornice')

    gx0, gx1, y0, y1 = GATE
    xa, xb = sorted((sx * gx0, sx * gx1))
    gc, gy = (xa + xb) / 2, (y0 + y1) / 2
    GB = [(xa, y0), (xb, y0), (xb, y1), (xa, y1)]
    KP.solid('stone', GB, -0.3, 17.6)
    KP.plinth('trim', GB, h=1.2, out=0.3)
    KP.cornice('trim', GB, 17.6, out=0.8, h=1.1)
    KP.parapet([(xa - 0.3, y0 - 0.3), (xb + 0.3, y0 - 0.3), (xb + 0.3, y1 + 0.3), (xa - 0.3, y1 + 0.3)], 17.6, closed=True, h=1.1, spacing=0.8)
    for nx in (-1, 1):                                                  # the carriage arch through it
        KP.opening('trim', gc + nx * 13.0, gy, -0.2, 8.4, 11.2, nx, 0, 'round', 0.4)
        KP.opening('shade', gc + nx * 13.0, gy, -0.2, 7.0, 10.2, nx, 0, 'round', 0.5)
    for t in (-1, 1):
        win(gc + t * 7.5, y0, 2.4, 1.8, 3.8, 0, -1)
        win(gc + t * 7.5, y0, 9.4, 2.0, 5.0, 0, -1, 'round')
    win(gc, y0, 8.6, 2.6, 6.2, 0, -1, 'round')
    UP = [(gc - 6.5, y0 + 1.0), (gc + 6.5, y0 + 1.0), (gc + 6.5, y1 - 1.0), (gc - 6.5, y1 - 1.0)]
    KP.solid('rustic', UP, 17.0, 30.0)
    KP.cornice('trim', UP, 30.0, out=0.8, h=1.0)
    for nx, ny in ((0, -1), (1, 0), (-1, 0)):                           # the belfry's arches, lower under the clock
        fx, fy = gc + nx * 6.5, gy + ny * 6.0
        z, h = (18.6, 4.4) if (sx < 0 and ny < 0) else (20.4, 6.0)
        KP.opening('trim', fx, fy, z - 0.3, 3.4, h + 0.6, nx, ny, 'round', 0.36)
        KP.opening('shade', fx, fy, z, 2.6, h, nx, ny, 'round', 0.44)
    if sx < 0:                                                          # the east gate's clock
        face = Matrix.Rotation(math.pi / 2, 4, 'X')
        cone(KP, gc, y0 + 0.9, 2.5, 2.5, 26.1, 26.3, 32, role='gold', turn=face)
        cone(KP, gc, y0 + 0.75, 2.2, 2.2, 26.1, 26.3, 32, role='white', turn=face)
        for a, ln in ((math.radians(70.0), 1.4), (math.radians(-20.0), 1.9)):
            bar(KP, gc + math.cos(a) * ln / 2, y0 + 0.6, 26.2 + math.sin(a) * ln / 2, ln, 0.12, 0.2, Matrix.Rotation(-a, 4, 'Y'), role='iron')
    KP.parapet([(gc - 6.1, y0 + 1.4), (gc + 6.1, y0 + 1.4), (gc + 6.1, y1 - 1.4), (gc - 6.1, y1 - 1.4)], 30.0, closed=True, h=1.1, spacing=0.8)
    for cx in (-1, 1):
        for cy in (-1, 1):
            fx, fy = gc + cx * 5.3, gy + cy * 4.8
            KP.box('trim', fx - 1.0, fy - 1.0, fx + 1.0, fy + 1.0, 30.0, 31.4)
            pierced(KP, fx, fy, 31.4, 1.7, 3.0, 0.42)
            KP.box('trim', fx - 1.05, fy - 1.05, fx + 1.05, fy + 1.05, 34.4, 34.8)
            coronet(KP, fx, fy, 34.8, 0.7, 0.35)
    pierced(KP, gc, gy, 30.0, 4.6, 5.8, 0.9)
    KP.box('trim', gc - 2.7, gy - 2.7, gc + 2.7, gy + 2.7, 35.8, 36.5)
    cone(KP, gc, gy, 2.3, 0.9, 36.5, 38.2, 16)
    coronet(KP, gc, gy, 38.2, 1.1, 0.7)

# the court's north wall: a balustrade on a low wall, urns on its piers, trophies on the gate piers
for t in (-1, 1):
    xa, xb = sorted((t * 8.0, t * GATE[0]))
    KP.box('stone', xa, NORTH - 0.6, xb, NORTH + 0.6, -0.3, 1.1)
    KP.box('trim', xa, NORTH - 0.75, xb, NORTH + 0.75, 1.1, 1.35)
    KP.parapet([(xa, NORTH), (xb, NORTH)], 1.35, h=0.9, spacing=0.7)
    for k in range(1, 6):
        x = t * (8.0 + 9.5 * k)
        KP.box('trim', x - 0.5, NORTH - 0.5, x + 0.5, NORTH + 0.5, 1.35, 2.6)
        urn(KP, x, NORTH, 2.6, 0.8)
    KP.box('rustic', t * 8.0 - 1.3, NORTH - 1.3, t * 8.0 + 1.3, NORTH + 1.3, -0.3, 6.0)
    KP.box('trim', t * 8.0 - 1.55, NORTH - 1.55, t * 8.0 + 1.55, NORTH + 1.55, 6.0, 6.6)
    trophy(KP, t * 8.0, NORTH, 6.6, 0.9)


# ------------------------------------------------------------------ the Grand Bridge
def arc(yc, zc, r, z0, n=16):
    """An arch's underside, from its springing at z0 on the near side over to the far."""
    h = math.sqrt(r * r - (z0 - zc) ** 2)
    a0, a1 = math.atan2(z0 - zc, -h), math.atan2(z0 - zc, h)
    return [(yc + r * math.cos(a0 + (a1 - a0) * k / n), zc + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


ARCHES = [(YC - 21.2, -0.5, 3.5, 0.8), (YC, -5.5, 13.0, 1.4), (YC + 21.2, -0.5, 3.5, 0.8)]   # centre, its height, radius, the ring's depth
prof = [(YS, 10.0), (YN, 10.0), (YN, -1.0)]
for yc, zc, r, _ in ARCHES:
    prof += arc(yc, zc, r, -1.0)
prof.append((YS, -1.0))
KG.prism_x('stone', -BW, BW, prof)
for nx in (-1, 1):
    for yc, zc, r, w in ARCHES:                                         # the voussoirs round each arch
        ring = arc(yc, zc, r + w, -1.0) + arc(yc, zc, r, -1.0)[::-1]
        KG.relief('trim', nx * BW, yc, nx, 0, -0.2, 0.3, [(nx * (y - yc), z) for y, z in ring])
    KG.relief('trim', nx * BW, YC, nx, 0, -0.2, 0.55, [(-0.9, 6.6), (0.9, 6.6), (1.2, 9.0), (-1.2, 9.0)])
    KG.box('stone', nx * (BW - 1.0), YN, nx * BW, YS, 10.0, 11.3)                # the parapets
    KG.box('trim', nx * (BW - 1.15), YN, nx * (BW + 0.15), YS, 11.3, 11.55)
    for y in (YN + 0.8, YS - 0.8):
        KG.box('rustic', nx * (BW - 1.6), y - 0.8, nx * (BW + 0.1), y + 0.8, 10.0, 12.4)
        urn(KG, nx * (BW - 0.75), y, 12.4, 1.0)
    for ya, yb in ((YC - 17.7, YC - 12.2), (YC + 12.2, YC + 17.7)):     # the rusticated pavilions over the piers
        xa, xb = sorted((nx * (BW - 1.0), nx * (BW + 2.6)))
        fx, ym = nx * (BW + 2.6), (ya + yb) / 2
        KG.box('rustic', xa, ya, xb, yb, -1.0, 12.2)
        KG.box('trim', xa - 0.4, ya - 0.4, xb + 0.4, yb + 0.4, 12.2, 12.8)
        ends = (ya + 0.6, yb - 0.6) if nx > 0 else (yb - 0.6, ya + 0.6)
        KG.pilasters(fx, ends[0], fx, ends[1], 1, 0.0, 11.6, w=0.8, out=0.3)
        KG.opening('trim', fx, ym, 2.9, 2.5, 4.9, nx, 0, 'round', 0.24)
        KG.opening('shade', fx, ym, 3.2, 1.8, 4.2, nx, 0, 'round', 0.3)
        grenade(KG, (xa + xb) / 2, ym, 12.8, 1.0)
KG.box('trim', -BW - 0.5, YN, BW + 0.5, YS, 8.6, 9.3)                     # the cornice under the parapets
KG.box('gravel', -BW + 1.0, YN, BW - 1.0, YS, 9.98, 10.05)


# ------------------------------------------------------------------ on the lake: a rowing boat and swans
def skiff(name, x, y, a, L):
    """A rowing boat, L metres long, lying on the water."""
    bm = bmesh.new()
    c, s_ = math.cos(a), math.sin(a)
    rings = []
    for i in range(9):
        t = i / 8
        al, half, top = L * (t - 0.5), 0.2 * L * math.sin(math.pi * t) ** 0.6 + 0.02, 0.4 + 0.25 * abs(2 * t - 1) ** 2
        rings.append([bm.verts.new(PL.p(x + c * al - s_ * w, y + s_ * al + c * w, z))
                      for w, z in ((-half, top), (-0.75 * half, 0.05), (0.0, -0.15), (0.75 * half, 0.05), (half, top))])
    for ra, rb in zip(rings, rings[1:]):
        for k in range(4):
            bm.faces.new((ra[k], ra[k + 1], rb[k + 1], rb[k]))
    finish(name, bm, M['blHull'], smooth_all=True)


def swan(k, x, y, a):
    """A swan, drawn half as large again so it reads: its body, the curved neck, the head and the bill."""
    bm, bill = bmesh.new(), bmesh.new()
    c, s_ = math.cos(a), math.sin(a)
    turn = Matrix.Rotation(a, 4, 'Z')
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation(PL.p(x, y, 0.2)) @ turn @ Matrix.Diagonal((0.95 * S, 0.45 * S, 0.35 * S, 1.0)))
    pipe(bm, [PL.p(x + c * 0.6, y + s_ * 0.6, 0.35), PL.p(x + c * 0.9, y + s_ * 0.9, 0.95), PL.p(x + c * 0.82, y + s_ * 0.82, 1.45)], 0.15, 0.1, 6)
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation(PL.p(x + c * 0.95, y + s_ * 0.95, 1.5)) @ turn @ Matrix.Diagonal((0.24 * S, 0.14 * S, 0.14 * S, 1.0)))
    bmesh.ops.create_cone(bill, cap_ends=True, cap_tris=False, segments=6, radius1=0.07 * S, radius2=0.0, depth=0.3 * S,
                          matrix=Matrix.Translation(PL.p(x + c * 1.25, y + s_ * 1.25, 1.46)) @ turn @ Matrix.Rotation(math.pi / 2 + 0.2, 4, 'Y'))
    finish(f'swan{k}', bm, M['blSwan'], smooth_all=True)
    finish(f'swanBill{k}', bill, M['blBill'], smooth_all=True)


BOAT = (34.0, (lake_in(34.0) + lake_out(34.0)) / 2 + 2.0, 0.4)
skiff('rowingBoat', *BOAT, 4.6)
for k, (x, y, a) in enumerate(((-30.0, -127.0, 2.6), (-26.5, -129.5, 2.3), (52.0, -134.0, -0.6))):
    swan(k, x, y, a)

# ------------------------------------------------------------------ the park's trees: clumps of oak, lime and cedar, and a few alone
TREES = []
for cx, cy, ra in CLUMPS:
    for _ in range(int(ra * ra * 1.5)):
        a, dd = rng.uniform(0.0, 2 * math.pi), ra * math.sqrt(rng.random())
        tx, ty = cx + dd * math.cos(a), cy + dd * math.sin(a)
        kind = rng.choice(('oak', 'oak', 'lime', 'cedar'))
        cr = rng.uniform(3.6, 5.6) if kind == 'cedar' else rng.uniform(3.0, 4.8)
        if clear(tx, ty, cr) and all(math.hypot(tx - px, ty - py) > 0.58 * (cr + pr) for px, py, pr, _ in TREES):
            TREES.append((tx, ty, cr, kind))
LONE = []
for _ in range(600):                                                    # a few great trees standing alone in the park
    if len(LONE) == 8:
        break
    tx, ty, cr = rng.uniform(-PL.reach, PL.reach) + PL.ox, rng.uniform(-PL.reach, PL.reach) + PL.oy, rng.uniform(5.0, 6.5)
    if clear(tx, ty, cr) and not in_clump(tx, ty) and all(math.hypot(tx - px, ty - py) > cr + pr + 6.0 for px, py, pr, _ in TREES + LONE):
        LONE.append((tx, ty, cr, rng.choice(('oak', 'cedar'))))
CROWNS = {'blOak': [], 'blLime': [], 'blCedar': []}
for tx, ty, cr, kind in TREES + LONE:
    z = height(tx, ty)
    q = rng.uniform(0.0, 2 * math.pi)
    if kind == 'cedar':                                                 # flat tiers, dark
        for dz, rr, off in ((0.0, 1.0, 0.0), (0.6, 0.74, 0.25)):
            CROWNS['blCedar'].append((PL.p(tx + off * cr * math.cos(q), ty + off * cr * math.sin(q), z + 2.2 + dz * cr), rr * cr * S, 0.5))
        top = z + 2.2 + 0.5 * cr
    elif kind == 'lime':                                                # tall and rounded, paler
        top = z + 1.7 * cr + 0.8
        CROWNS['blLime'].append((PL.p(tx, ty, top), cr * S, 1.15))
        CROWNS['blLime'].append((PL.p(tx + 0.3 * cr * math.cos(q), ty + 0.3 * cr * math.sin(q), top + 0.7 * cr), 0.7 * cr * S, 1.1))
    else:                                                               # broad oaks
        top = z + 1.3 * cr + 1.2
        CROWNS['blOak'].append((PL.p(tx, ty, top), cr * S, 0.8))
        for t in (-1, 1):
            CROWNS['blOak'].append((PL.p(tx + t * 0.45 * cr * math.cos(q), ty + t * 0.45 * cr * math.sin(q), top + 0.25 * cr), 0.72 * cr * S, 0.8))
    limb('blBark', [PL.p(tx, ty, z - 0.3), PL.p(tx, ty, top)], 0.12 * cr + 0.15, 0.07 * cr + 0.08, 6)
for key, blobs in CROWNS.items():
    blob_cloud(key + 'Crowns', M[key], blobs, subdivisions=2)

# ------------------------------------------------------------------ visitors: in the court, on the steps, on the bridge, by the lake
spots = [(rng.uniform(-62.0, 62.0), rng.uniform(-74.0, -18.0)) for _ in range(26)]
spots += [(rng.uniform(-3.0, 3.0), rng.uniform(-74.0, -18.0)) for _ in range(8)]
spots += [(rng.uniform(-10.0, 10.0), rng.uniform(-15.0, -13.2), 1.2) for _ in range(6)]
KP.people(spots, PR.people_scale(exaggerate=1.5), seed=1705)
shore = [(x, lake_in(x) + 2.5) for x in (-70.0, -66.0, 72.0, 75.5, 40.0)]
spots = [(rng.uniform(-5.5, 5.5), rng.uniform(YN + 3.0, YS - 3.0), 10.05) for _ in range(8)]
spots += [(x, y, height(x, y)) for x, y in shore] + [(2.5, YN - 3.0, ZP), (-2.0, YN - 4.5, ZP)]
spots += [(BOAT[0] + t * 0.85 * math.cos(BOAT[2]), BOAT[1] + t * 0.85 * math.sin(BOAT[2]), -0.5) for t in (-1, 1)]
KG.people(spots, PL.people_scale(exaggerate=1.5), seed=1722)

MATS = {'stone': M['blStone'], 'rustic': M['blRustic'], 'trim': M['blTrim'], 'lead': M['blLead'], 'glass': M['glass'], 'sash': M['blSash'],
        'door': M['blDoor'], 'shade': M['blShade'], 'gold': M['gold'], 'white': M['white'], 'iron': M['blIron'], 'gravel': M['blPath']}
KP.build(MATS, 'palace')
KG.build(MATS, 'bridge')
for key, bm in LIMBS.items():
    finish(key + 'Limbs', bm, M[key], smooth_sides=True)

# laid out with the north front along x: turned so it is seen three-quarters on, the bridge nearest
R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('blenheim')
