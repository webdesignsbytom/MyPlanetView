# The Tower of London in the high-quality look (hq.py, parts.py), laid out in metres with the Thames to the
# south, then turned a little so it is seen from the river and the west: the White Tower in the middle,
# the Conqueror's keep in pale Kentish ragstone with Caen stone dressings, its pilaster buttresses, its
# paired round-headed windows, its battlements, its three square corner turrets and the round one, each
# under a lead ogee cupola and a gilded weathervane, the apse of St John's Chapel and the timber stair up
# to its door; round it the inner curtain wall and its thirteen towers (the Bell Tower with its little
# white belfry, the Bloody Tower's gate, the great round Wakefield Tower, the Beauchamp, the Lanthorn and
# the rest), the outer curtain wall with Legge's and Brass Mounts at its corners; on the river front St
# Thomas's Tower with Traitors' Gate over its pool, the Byward Tower and, across its causeway over the
# moat, the Middle Tower; inside, the Waterloo Block with its battlements and pointed windows, the Chapel
# of St Peter ad Vincula and its belfry, Tower Green, the Queen's House in Tudor timber framing and the
# Hospital Block; ravens on the green, Yeoman Warders and visitors; the grass moat round the west, north
# and east, Tower Hill beyond it with plane trees; and the wharf with its cannon along the Thames.
# The ground is one piece with the base (ground_tile): its side the Thames, cut flat and matte, and
# soil over beds of London clay and gravel.
# Run: blender -b --factory-startup -P tower-of-london.py -- tower-of-london-1024.png 1024 tower-of-london.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mnoise

setup(base=False)
PL = Plan(0.014, origin=(-2.0, -8.0))
S = PL.S
rng = random.Random(1078)                      # about when the White Tower was begun
ZP = 4.0                                       # the wards', the wharf's and Tower Hill's level over the river


class Raised(Plan):
    """The plan lifted to the wards' level: every building is laid out on it."""

    def p(self, x, y, z=0.0):
        return Plan.p(self, x, y, z + ZP)


PR = Raised(S, origin=(PL.ox, PL.oy))

WT = (-12.0, -12.0, 24.0, 20.0)                # the White Tower: x0, y0, x1, y1
INNER = (-48.0, -54.0, 48.0, 44.0)             # the inner curtain wall's line
OUTER = (-62.0, -70.0, 62.0, 58.0)             # the outer curtain wall's outside faces
RIVER = -94.0                                  # the wharf's edge
POOL = (3.0, -82.0, 19.0, -75.0)               # the pool before Traitors' Gate
MOAT = (0.8, 11.0, 15.0)                       # the moat's floor, the foot and the top of its far bank (metres out from the wall)
INNER_T = [('oct', -48.0, -54.0, 6.5, 18.0), ('sq', -27.0, -54.0, 5.0, 16.0), ('rnd', -12.0, -54.0, 7.5, 16.5), ('rnd', 22.0, -54.0, 5.5, 17.0),
           ('rnd', 48.0, -54.0, 6.5, 15.0), ('rnd', 48.0, -20.0, 5.0, 13.5), ('rnd', 48.0, 12.0, 5.0, 13.5), ('rnd', 48.0, 44.0, 6.5, 15.0),
           ('rnd', 25.0, 44.0, 4.5, 13.0), ('rnd', 0.0, 44.0, 4.5, 13.0), ('rnd', -24.0, 44.0, 4.5, 13.0), ('rnd', -48.0, 44.0, 6.5, 15.0),
           ('rnd', -48.0, -8.0, 6.5, 16.0)]    # Bell, Bloody, Wakefield, Lanthorn, Salt, Broad Arrow, Constable, Martin, Brick, Flint, Bowyer, Devereux, Beauchamp
OUTER_T = [('rnd', -62.0, 58.0, 9.0, 8.5), ('rnd', 62.0, 58.0, 9.0, 8.5), ('rnd', 0.0, 58.0, 5.5, 8.0), ('sq', 36.0, -70.0, 3.8, 10.0),
           ('sq', 50.0, -70.0, 3.4, 9.5), ('rnd', 62.0, -70.0, 4.6, 10.0)]   # Legge's Mount, Brass Mount, North Bastion, Cradle, Well, Develin
LAWNS = [(-42.0, -26.0, -18.0, 4.0), (-14.0, -34.0, 30.0, -17.0), (28.0, -6.0, 40.0, 18.0)]   # Tower Green and the lawns round the keep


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


def stone(name, base, shade, light, course, strength):
    """Rubble or ashlar: its stones varied in tone, weathered darker in patches, its courses faintly lined."""
    mat = material(name, base, 0.85, vary=shade, vary_scale=10, bump=0.12, bump_scale=250)
    mix_in(mat, ranged(mat, noise(mat, 6.0), 0.5, 0.72, 0.45), shade)
    mix_in(mat, ranged(mat, noise(mat, 0.9, 0.5), 0.55, 0.7, 0.35), light)
    return cavity(banded(mat, 'Z', 0.314 / (course * S), strength=strength), 0.012, 0.6)


M['tlWhite'] = stone('tlWhite', '#d6cfbb', '#c2baa5', '#e4dece', 0.45, 0.1)
M['tlCaen'] = cavity(material('tlCaen', '#ebe4cf', 0.7, vary='#e0d8c1', vary_scale=12, bump=0.05, bump_scale=300), 0.01, 0.6)
M['tlCurtain'] = stone('tlCurtain', '#b4a98f', '#a0957c', '#c3b9a2', 0.5, 0.12)
M['tlStock'] = stone('tlStock', '#bba67e', '#aa9670', '#c9b68f', 0.08, 0.15)
M['tlLead'] = material('tlLead', '#7f878a', 0.5, vary='#748083', vary_scale=14, bump=0.05, bump_scale=200, metallic=0.2)
M['tlSlate'] = banded(material('tlSlate', '#585d64', 0.7, vary='#62676e', vary_scale=14, bump=0.2, bump_scale=200), 'Z', 120.0, strength=0.2)
M['tlTile'] = banded(material('tlTile', '#7b4c37', 0.75, vary='#86573f', vary_scale=14, bump=0.2, bump_scale=200), 'Z', 120.0, strength=0.2)
M['tlTimber'] = material('tlTimber', '#3d2f24', 0.8, vary='#46372a', vary_scale=40)
M['tlPlaster'] = material('tlPlaster', '#ece3cc', 0.85, vary='#e2d8bf', vary_scale=20)
M['tlDoor'] = material('tlDoor', '#3a2f26', 0.6)
M['tlShade'] = material('tlShade', '#36312b', 0.85)
M['tlIron'] = material('tlIron', '#34373a', 0.5, metallic=0.4)
M['tlRaven'] = material('tlRaven', '#2d3035', 0.45, coat=0.3)
M['tlWater'] = material('tlWater', '#53665d', 0.34, vary='#5b6d62', vary_scale=6, bump=0.05, bump_scale=60)
M['tlWaterCut'] = material('tlWaterCut', '#3e5857', 0.6)
M['tlLawn'] = grass('tlLawn', '#5e8c3c', '#679543', '#83984d', '#4f7a33')
M['tlGrass'] = grass('tlGrass', '#5a8739', '#649141', '#7f944a', '#4b7531')
M['tlCobbles'] = masonry('tlCobbles', '#8e887d', '#6c675f', scale=500, rough=0.85, vary='#837d73')
M['tlPaving'] = material('tlPaving', '#c0b9a9', 0.85, vary='#b4ad9d', vary_scale=60, bump=0.2, bump_scale=400)
M['tlGravel'] = material('tlGravel', '#cdc2a6', 0.9, vary='#c1b699', vary_scale=200, bump=0.4, bump_scale=1500)
M['tlWall'] = stone('tlWall', '#9f978a', '#8d8578', '#aca497', 0.5, 0.15)
M['tlMeadowY'] = material('tlMeadowY', '#a9a443', 0.95, vary='#cdbd4c', vary_scale=900, bump=1.0, bump_scale=1200)
M['tlMeadowO'] = material('tlMeadowO', '#a8893f', 0.95, vary='#cf9a42', vary_scale=900, bump=1.0, bump_scale=1200)
M['tlMeadowW'] = material('tlMeadowW', '#b6b998', 0.95, vary='#dcdac8', vary_scale=900, bump=1.0, bump_scale=1200)
M['tlMeadow'] = material('tlMeadow', '#6f863c', 0.95, vary='#8a9446', vary_scale=600, bump=1.0, bump_scale=1200)
M['tlSoil'] = material('tlSoil', '#5a4a3a', 0.95, vary='#4f4133', vary_scale=30, bump=0.8, bump_scale=400)
M['tlBed'] = material('tlBed', '#8c7a62', 0.9, vary='#82715b', vary_scale=10, bump=0.6, bump_scale=300)
M['tlBed2'] = material('tlBed2', '#7b6c58', 0.9, vary='#726452', vary_scale=10, bump=0.6, bump_scale=300)
M['tlLeaf'] = material('tlLeaf', '#507a35', 0.85, vary='#5a843c', vary_scale=40, bump=0.6, bump_scale=300)
M['tlLeafLight'] = material('tlLeafLight', '#6b9343', 0.85, vary='#759c4a', vary_scale=40, bump=0.6, bump_scale=300)
M['tlBark'] = material('tlBark', '#5a4c3e', 0.85)


# ------------------------------------------------------------------ the ground: the wards, the moat, the wharf and the Thames
def nz2(x, y, f, seed):
    return mnoise.noise(Vector((x * f, y * f, seed)))


def moat_d(x, y):
    """How far (x, y) lies outside the outer wall on its west, north and east (negative inside it)."""
    dx, dy = max(OUTER[0] - x, x - OUTER[2]), y - OUTER[3]
    if dx > 0.0 or dy > 0.0:
        return math.hypot(max(dx, 0.0), max(dy, 0.0))
    return max(dx, dy, OUTER[1] - y)


def in_box(x, y, b):
    return b[0] < x < b[2] and b[1] < y < b[3]


def height(x, y):
    if y < RIVER:
        return 0.0
    if in_box(x, y, POOL):
        return 1.0
    if y < OUTER[1]:
        return ZP
    d = moat_d(x, y)
    if d < MOAT[1]:
        h = ZP - (ZP - MOAT[0]) * sst(-0.8, -0.2, d)
    else:
        h = MOAT[0] + (ZP - MOAT[0]) * sst(MOAT[1], MOAT[2], d)
    return h + (ZP - h) * sst(PL.reach - 12.0, PL.reach - 2.0, PL.r(x, y))     # the moat rises to the hill by the rim


def world_h(x, y):
    return height(x / S + PL.ox, y / S + PL.oy) * S


def clear(x, y, m):
    """Whether a tree may stand at (x, y) with m metres of crown round it: on Tower Hill, inside the base,
    clear of the moat's promenade, and not before the Middle Tower."""
    if PL.r(x, y) > PL.reach - m - 1.5 or y < OUTER[1] + m:
        return False
    if moat_d(x, y) < MOAT[2] + 5.0 + m:
        return False
    return not (x < -70.0 and y < -30.0)


CLUMPS = []
for _ in range(4000):                                                   # plane trees in groups on Tower Hill
    if len(CLUMPS) == 18:
        break
    cx, cy, ra = rng.uniform(-PL.reach, PL.reach) + PL.ox, rng.uniform(-PL.reach, PL.reach) + PL.oy, rng.uniform(6.0, 10.0)
    if clear(cx, cy, 3.0) and all(math.hypot(cx - a, cy - b) > ra + rb + 2.0 for a, b, rb in CLUMPS):
        CLUMPS.append((cx, cy, ra))


def pick(z, nz, x, y):
    x, y = x / S + PL.ox, y / S + PL.oy
    if z < 0.03 * S or (in_box(x, y, POOL) and z < 1.03 * S):
        return 0                                                        # the Thames and the pool
    if nz < 0.45 or (y < OUTER[1] and z < (ZP - 0.08) * S):
        return 7                                                        # the river wall, the pool's walls and the moat's end walls
    if y < OUTER[1]:
        return 3                                                        # the wharf
    d = moat_d(x, y)
    if 0.6 < d < MOAT[1] - 0.6:                                         # the moat's floor: a wildflower meadow, a winding path through it
        if abs(d - MOAT[1] / 2 - 2.0 * nz2(x, y, 0.035, 2.0)) < 0.9:
            return 4
        f, g = nz2(x, y, 0.06, 3.0), nz2(x, y, 0.05, 9.0)
        return 11 if f > 0.12 else 12 if f < -0.2 else 13 if g > 0.22 else 14
    if -0.2 < d < MOAT[2]:
        return 1                                                        # its grass banks
    if d >= MOAT[2]:
        return 3 if d < MOAT[2] + 5.0 else 8                            # the promenade round it, then Tower Hill
    if any(in_box(x, y, b) for b in LAWNS):
        return 1
    if in_box(x, y, INNER):
        return 4
    return 2                                                            # the outer ward's cobbles


def side(z, x, y):
    """The Thames, cut flat and matte; soil over beds of clay and gravel under the land."""
    top = world_h(x, y)
    if top < 0.02 * S and z > -2.5 * S:
        return 6
    if z > top - 1.0 * S:
        return 5
    return 10 if int((z / S + 1.0 * nz2(x / S, y / S, 0.05, 6.0)) // 2.0) % 2 else 9


land = ground_tile(world_h, [M['tlWater'], M['tlLawn'], M['tlCobbles'], M['tlPaving'], M['tlGravel'], M['tlSoil'], M['tlWaterCut'], M['tlWall'],
                             M['tlGrass'], M['tlBed'], M['tlBed2'], M['tlMeadowY'], M['tlMeadowO'], M['tlMeadowW'], M['tlMeadow']], pick, rings=340, segs=1000, side=side, side_rows=50)
BEFORE = set(bpy.data.objects)
K = Kit(PR)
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


def cone(x, y, r1, r2, za, zb, n=12, role='caen', turn=Matrix.Identity(4)):
    """A round piece on (x, y) from za to zb, its radius r1 below and r2 above, turned by `turn` about its middle."""
    bmesh.ops.create_cone(K.bm(role), cap_ends=True, cap_tris=False, segments=n, radius1=r1 * S, radius2=r2 * S, depth=(zb - za) * S,
                          matrix=Matrix.Translation(PR.p(x, y, (za + zb) / 2)) @ turn)


def bar(x, y, z, w, d, h, turn, role):
    bmesh.ops.create_cube(K.bm(role), size=1.0, matrix=Matrix.Translation(PR.p(x, y, z)) @ turn @ Matrix.Diagonal((w * S, d * S, h * S, 1.0)))


def square(x, y, h):
    return [(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def ring(x, y, r, n=20, phase=0.0):
    return [(x + r * math.cos(phase + 2 * math.pi * k / n), y + r * math.sin(phase + 2 * math.pi * k / n)) for k in range(n)]


def battlements(outline, z, role='curtain'):
    """Merlons along the outside of a wall top, a little in from its face."""
    K.merlons(offset_outline(outline, -0.35), z, closed=True, w=0.95, h=1.2, step=1.9, depth=0.7, role=role)


def tower(kind, x, y, r, h, z0=-0.3, role='curtain'):
    """A tower of the curtain walls: round, square or eight-sided, its arrow slits and its battlements."""
    outline = square(x, y, r) if kind == 'sq' else ring(x, y, r, 8, math.pi / 8) if kind == 'oct' else ring(x, y, r)
    K.solid(role, outline, z0, h)
    K.band(role, outline, h - 1.4, h - 0.9, 0.3)
    battlements(outline, h, role)
    for k in range(6):
        a = -math.pi * (k + 0.5) / 6 - 0.3
        for z in (h * 0.35, h * 0.62):
            K.opening('tlShade', x + r * math.cos(a), y + r * math.sin(a), z, 0.4, 1.9, math.cos(a), math.sin(a), 'rect', 0.3)


def cupola(name, x, y, z, r):
    """A lead ogee cupola with a gilded vane over it."""
    prof = [(0.0, 0.0), (r, 0.0), (1.08 * r, 0.12 * r), (r, 0.45 * r), (0.7 * r, 0.95 * r), (0.35 * r, 1.45 * r), (0.12 * r, 1.85 * r), (0.0, 2.0 * r)]
    lathe(name, M['tlLead'], [(a * S, b * S) for a, b in prof], PR.p(x, y, z), segs=24, smooth=True)
    cone(x, y, 0.09, 0.05, z + 1.9 * r, z + 2.0 * r + 3.2, 6, role='gold')
    K.blob('gold', x, y, z + 2.0 * r + 0.5, 0.32)
    bar(x + 0.75, y, z + 2.0 * r + 2.6, 1.4, 0.06, 0.7, Matrix.Identity(4), 'gold')
    bar(x, y, z + 2.0 * r + 1.6, 1.6, 0.06, 0.06, Matrix.Identity(4), 'gold')
    bar(x, y, z + 2.0 * r + 1.6, 0.06, 1.6, 0.06, Matrix.Identity(4), 'gold')


def timber_face(x0, y0, x1, y1, z0, z1, nx, ny, studs=0.9):
    """Close studding on a timber-framed wall: posts every `studs` metres, a rail top and bottom, a brace at each end."""
    length = math.hypot(x1 - x0, y1 - y0)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    n = max(2, int(length / studs))
    for k in range(n + 1):
        u = -length / 2 + length * k / n
        K.relief('timber', cx, cy, nx, ny, -0.1, 0.14, [(u - 0.11, z0), (u + 0.11, z0), (u + 0.11, z1), (u - 0.11, z1)])
    for z in (z0, z1 - 0.25):
        K.relief('timber', cx, cy, nx, ny, -0.1, 0.16, [(-length / 2, z), (length / 2, z), (length / 2, z + 0.25), (-length / 2, z + 0.25)])
    for t in (-1, 1):
        K.relief('timber', cx, cy, nx, ny, -0.1, 0.15, [(t * length / 2, z0 + 0.2), (t * (length / 2 - 0.25), z0 + 0.2), (t * (length / 2 - 1.4), z1 - 0.2), (t * (length / 2 - 1.15), z1 - 0.2)])


# ------------------------------------------------------------------ the White Tower
x0, y0, x1, y1 = WT
WTO = rect(x0, y0, x1, y1)
K.solid('wt', WTO, -0.3, 28.5)
K.plinth('caen', WTO, h=1.2, out=0.5)
K.solid('wt', ring(x1, -5.5, 6.5, 24)[18:] + ring(x1, -5.5, 6.5, 24)[:7], -0.3, 28.5)        # the apse of St John's Chapel
battlements(WTO, 28.5, 'wt')
K.merlons([(x1 + 6.15 * math.cos(a), -5.5 + 6.15 * math.sin(a)) for a in [-math.pi / 2 + math.pi * k / 10 for k in range(11)]], 28.5,
          closed=False, w=0.95, h=1.2, step=1.9, depth=0.7, role='wt')
for nx, ny, us in ((0, -1, (-3.0, 6.0, 15.0)), (-1, 0, (-4.0, 4.0, 12.0)), (0, 1, (-3.0, 6.0, 15.0)), (1, 0, (4.0, 12.0))):
    fx, fy = (x0 if nx < 0 else x1), (y0 if ny < 0 else y1)
    for u in us:                                                        # the pilaster buttresses
        bx, by = (u, fy) if ny else (fx, u)
        K.relief('caen', bx, by, nx, ny, -0.2, 0.6, [(-1.2, -0.3), (1.2, -0.3), (1.2, 28.5), (-1.2, 28.5)])
    if ny < 0 or nx < 0:                                                # paired round-headed windows in each bay, on the faces seen
        edges = (x0, x1) if ny else (y0, y1)
        stops = [edges[0]] + list(us) + [edges[1]]
        for a, b in zip(stops, stops[1:]):
            m = (a + b) / 2
            for z, w, h, pair in ((6.0, 1.5, 3.0, False), (13.0, 1.3, 3.8, True), (20.8, 1.4, 4.4, True)):
                for du in ((-1.1, 1.1) if pair else (0.0,)):
                    wx, wy = (m + du, fy) if ny else (fx, m + du)
                    K.window(wx, wy, z, w, h, nx, ny, 'round', frame='caen', glass='glass', sill=False, bars=False, depth=0.3)
for cx, cy in ((x0, y0), (x0, y1), (x1, y0)):                           # the square corner turrets
    t = square(cx, cy, 3.6)
    K.solid('wt', t, -0.3, 34.5)
    K.band('caen', t, 28.3, 28.8, 0.2)
    battlements(t, 34.5, 'wt')
    cupola(f'cupola{cx:+.0f}{cy:+.0f}', cx, cy, 34.5, 3.0)
t = ring(x1, y1, 4.6)                                                   # and the round one
K.solid('wt', t, -0.3, 34.5)
K.band('caen', t, 28.3, 28.8, 0.2)
battlements(t, 34.5, 'wt')
cupola('cupolaRound', x1, y1, 34.5, 3.3)

# the timber stair up to the door on the south side, under its little roof
for k in range(13):
    K.box('timber', 14.0 - (k + 1) * 1.15, -17.4, 14.0 - k * 1.15, -14.6, 0.0, 0.58 * (k + 1))
K.box('timber', -8.0, -17.4, -0.9, -12.0, 7.2, 7.6)
for px, py in ((-8.0, -17.4), (-1.0, -17.4), (-8.0, -12.2)):
    K.box('timber', px, py, px + 0.3, py + 0.3, 0.0, 10.6)
K.prism_x('timber', -8.4, -0.5, [(-17.9, 10.4), (-12.0, 11.9), (-12.0, 12.3), (-17.9, 10.8)])
for k in range(13):
    K.box('timber', 14.0 - (k + 1) * 1.15, -17.5, 14.0 - k * 1.15, -17.35, 0.58 * (k + 1), 0.58 * (k + 1) + 1.0)
K.opening('tlDoor', -4.5, y0, 7.6, 1.8, 3.2, 0, -1, 'round', 0.4)

# ------------------------------------------------------------------ the inner curtain wall and its towers
a0, b0, a1, b1 = INNER
for bx0, by0, bx1, by1 in ((a0 - 1.5, b0 - 1.5, a1 + 1.5, b0 + 1.5), (a0 - 1.5, b1 - 1.5, a1 + 1.5, b1 + 1.5), (a0 - 1.5, b0, a0 + 1.5, b1), (a1 - 1.5, b0, a1 + 1.5, b1)):
    K.box('curtain', bx0, by0, bx1, by1, -0.3, 10.0)
battlements(rect(a0 - 1.5, b0 - 1.5, a1 + 1.5, b1 + 1.5), 10.0)
for kind, x, y, r, h in INNER_T:
    tower(kind, x, y, r, h)
K.opening('tlShade', -27.0, b0 - 5.0, 0.0, 3.6, 5.4, 0, -1, 'round', 0.4)          # the Bloody Tower's gate
K.opening('tlShade', -27.0, b0 + 5.0, 0.0, 3.6, 5.4, 0, 1, 'round', 0.4)
K.box('white', -49.2, -55.2, -46.8, -52.8, 18.0, 20.6)                             # the Bell Tower's white timber belfry
K.opening('tlShade', -48.0, -55.2, 18.6, 1.0, 1.4, 0, -1, 'round', 0.3)
cupola('belfryCupola', -48.0, -54.0, 20.6, 1.4)
t = ring(22.0, -54.0, 2.0, 12)                                                      # the Lanthorn Tower's turret
K.solid('curtain', t, 17.0, 20.5)
battlements(t, 20.5)

# ------------------------------------------------------------------ the outer curtain wall, the river front and the west gates
a0, b0, a1, b1 = OUTER
for bx0, by0, bx1, by1, z0 in ((a0, b0, a1, b0 + 2.5, -0.3), (a0, b1 - 2.5, a1, b1, -3.6), (a0, b0, a0 + 2.5, b1, -3.6), (a1 - 2.5, b0, a1, b1, -3.6)):
    K.box('curtain', bx0, by0, bx1, by1, z0, 7.0)
battlements(rect(a0, b0, a1, b1), 7.0)
for kind, x, y, r, h in OUTER_T:
    tower(kind, x, y, r, h, z0=-3.6)

# St Thomas's Tower over Traitors' Gate: the great arch over the pool, its timber gate, its corner turrets
ST = rect(-2.0, -75.0, 24.0, -61.0)
K.solid('curtain', ST, -3.6, 12.0)
battlements(ST, 12.0)
K.opening('curtain', 11.0, -75.0, -3.0, 17.4, 11.6, 0, -1, 'round', 0.5)
K.opening('tlShade', 11.0, -75.0, -3.0, 15.0, 10.2, 0, -1, 'round', 0.6)
for k in range(11):                                                     # Traitors' Gate's timber lattice, inside the arch
    u = -6.5 + 1.3 * k
    K.opening('timber', 11.0 + u, -75.0, -3.0, 0.32, min(9.0, 2.5 + math.sqrt(7.2 ** 2 - u * u)), 0, -1, 'rect', 0.72)
for k in range(1, 5):
    K.opening('timber', 11.0, -75.0, -3.0 + 1.6 * k, 2.0 * math.sqrt(7.2 ** 2 - max(0.0, 1.6 * k - 2.7) ** 2) - 0.4, 0.3, 0, -1, 'rect', 0.74)
for x in (1.5, 20.5):
    K.window(x, -75.0, 8.0, 1.5, 2.2, 0, -1, 'rect', frame='caen', glass='glass', sill=True, bars=True, depth=0.3)
for x in (-2.0, 24.0):
    t = ring(x, -75.0, 3.0, 14)
    K.solid('curtain', t, -3.6, 15.0)
    battlements(t, 15.0)
K.parapet([(POOL[0] - 0.3, POOL[3]), (POOL[0] - 0.3, POOL[1] - 0.3), (POOL[2] + 0.3, POOL[1] - 0.3), (POOL[2] + 0.3, POOL[3])], 0.0, h=1.1, spacing=1.2, role='tlIron')

# the Byward Tower, the causeway over the moat, and the Middle Tower beyond
BY = rect(-62.0, -70.0, -51.0, -59.0)
K.solid('curtain', BY, -0.3, 12.0)
battlements(BY, 12.0)
MT = rect(-82.0, -69.0, -74.0, -60.0)
K.solid('wt', MT, -3.6, 11.0)
battlements(MT, 11.0, 'wt')
for x, ys, r, h, role in ((-62.0, (-68.0, -61.0), 4.0, 14.0, 'curtain'), (-82.0, (-67.5, -61.5), 3.4, 13.0, 'wt')):
    for y in ys:
        t = ring(x, y, r)
        K.solid(role, t, -3.6, h)
        battlements(t, h, role)
for x, n in ((-62.0, -1), (-51.0, 1), (-82.0, -1), (-74.0, 1)):
    K.opening('tlShade', x, -64.5, 0.0, 3.4, 5.2, n, 0, 'round', 0.4)
for x in (-80.0, -76.0):
    K.window(x, -69.0, 6.0, 1.3, 2.0, 0, -1, 'rect', frame='caen', glass='glass', sill=True, bars=True, depth=0.3)
prof = [(-74.0, 0.0), (-62.0, 0.0), (-62.0, -3.6)]
for xc in (-65.5, -70.5):                                               # the causeway's two arches
    prof += [(xc + 2.0 * math.cos(-k * math.pi / 10), -3.0 + 2.0 * math.sin(k * math.pi / 10)) for k in range(11)]
prof.append((-74.0, -3.6))
K.prism_y('curtain', -68.5, -60.5, prof)
for y in (-68.5, -61.1):
    K.box('curtain', -74.0, y, -62.0, y + 0.6, 0.0, 1.2)

# ------------------------------------------------------------------ inside: the Waterloo Block, the chapel, the Queen's House, the Hospital Block
WB = rect(-36.0, 26.0, 28.0, 40.0)
K.solid('curtain', WB, -0.3, 15.0)
K.band('caen', WB, 14.0, 14.5, 0.25)
battlements(WB, 15.0, 'caen')
K.hip('slate', -35.5, 26.5, 27.5, 39.5, 15.0, 2.8, over=0.0)
for x in range(-33, 27, 4):
    for z in (1.6, 6.0, 10.4):
        K.window(float(x), 26.0, z, 1.4, 2.6, 0, -1, 'pointed', frame='caen', glass='glass', sill=True, bars=False, depth=0.3)
for cx, cy in ((-36.0, 26.0), (28.0, 26.0), (-36.0, 40.0), (28.0, 40.0)):
    t = square(cx, cy, 1.8)
    K.solid('curtain', t, -0.3, 18.0)
    battlements(t, 18.0, 'caen')
JP = rect(-6.0, 22.5, 4.0, 26.2)                                        # the porch to the Jewel House
K.solid('caen', JP, -0.3, 9.0)
battlements(JP, 9.0, 'caen')
K.opening('tlDoor', -1.0, 22.5, 0.0, 3.0, 5.0, 0, -1, 'pointed', 0.4)

CH = rect(-41.0, 8.0, -23.0, 20.0)                                      # the Chapel of St Peter ad Vincula
K.solid('curtain', CH, -0.3, 8.5)
battlements(CH, 8.5, 'caen')
K.prism_x('slate', -41.0, -23.0, [(8.2, 8.3), (19.8, 8.3), (14.0, 10.8)])
for x in (-38.0, -33.5, -29.0, -24.5):
    K.window(x, 8.0, 2.6, 2.2, 3.0, 0, -1, 'rect', frame='caen', glass='glass', sill=True, bars=True, depth=0.3)
K.window(-23.0, 14.0, 2.4, 3.6, 4.0, 1, 0, 'pointed', frame='caen', glass='glass', sill=True, bars=False, depth=0.3)
t = square(-43.5, 14.0, 2.5)
K.solid('curtain', t, -0.3, 13.5)
battlements(t, 13.5, 'caen')
K.box('white', -44.4, 13.1, -42.6, 14.9, 13.5, 15.4)
cupola('chapelCupola', -43.5, 14.0, 15.4, 1.1)

# the Queen's House: three jettied storeys of close-studded timber framing under three gables, its tiled roofs
QX, QY0, QY1 = (-40.0, -33.3, -26.6, -20.0), -48.0, -38.0
for k, (za, zb, jet) in enumerate(((0.0, 3.8, 0.0), (3.8, 7.2, 0.5), (7.2, 10.6, 1.0))):
    q = rect(QX[0] - jet, QY0 - jet, QX[3] + jet, QY1 + jet)
    K.solid('plaster', q, za, zb)
    K.band('timber', q, zb - 0.3, zb, 0.2)
    for nx, ny in ((0, -1), (-1, 0), (0, 1)):
        fx0, fy0, fx1, fy1 = ((QX[0] - jet, QY0 - jet, QX[3] + jet, QY0 - jet) if ny < 0 else
                              (QX[0] - jet, QY1 + jet, QX[3] + jet, QY1 + jet) if ny > 0 else (QX[0] - jet, QY0 - jet, QX[0] - jet, QY1 + jet))
        timber_face(fx0, fy0, fx1, fy1, za + 0.1, zb - 0.1, nx, ny)
    for x in (QX[0] + 3.3, (QX[0] + QX[3]) / 2, QX[3] - 3.3):
        K.window(x, QY0 - jet, za + 1.1, 2.4, 1.7, 0, -1, 'rect', frame='timber', glass='glass', sill=False, bars=True, depth=0.34)
for xa, xb in zip(QX, QX[1:]):
    xm = (xa + xb) / 2
    K.prism_y('plaster', QY0 - 1.0, QY1 + 1.0, [(xa - 1.0, 10.6), (xb + 1.0, 10.6), (xm, 14.4)])
    K.prism_y('tile', QY0 - 1.5, QY1 + 1.5, [(xa - 1.4, 10.4), (xm, 14.8), (xb + 1.4, 10.4), (xb + 1.4, 10.8), (xm, 15.2), (xa - 1.4, 10.8)])
    K.relief('timber', xm, QY0 - 1.0, 0, -1, -0.1, 0.15, [(-0.12, 10.6), (0.12, 10.6), (0.12, 14.2), (-0.12, 14.2)])
    K.window(xm, QY0 - 1.0, 11.2, 1.6, 1.4, 0, -1, 'rect', frame='timber', glass='glass', sill=False, bars=True, depth=0.34)
for x in (-36.0, -24.0):
    K.box('stock', x - 0.7, QY1 - 1.0, x + 0.7, QY1 + 0.4, 10.0, 17.0)

HB = rect(32.0, -44.0, 44.0, -14.0)                                    # the Hospital Block, in stock brick
K.solid('stock', HB, -0.3, 11.0)
K.band('caen', HB, 10.4, 11.0, 0.3)
K.prism_y('slate', -44.5, -13.5, [(31.6, 10.9), (44.4, 10.9), (38.0, 14.6)])
for y in range(-41, -15, 4):
    for z in (1.8, 6.2):
        K.window(32.0, float(y), z, 1.3, 2.4, -1, 0, 'rect', frame='caen', glass='glass', sill=True, bars=True, depth=0.3)
FM = rect(32.0, 20.0, 44.0, 36.0)                                      # the Fusiliers' building
K.solid('curtain', FM, -0.3, 11.0)
battlements(FM, 11.0, 'caen')
K.hip('slate', 32.5, 20.5, 43.5, 35.5, 11.0, 2.2, over=0.0)
for x in (35.0, 38.0, 41.0):
    K.window(x, 20.0, 5.6, 1.4, 2.6, 0, -1, 'pointed', frame='caen', glass='glass', sill=True, bars=False, depth=0.3)

# ------------------------------------------------------------------ the wharf's cannon and its railing along the river
for x in (-50.0, -36.0, -22.0, 34.0, 48.0, 62.0):
    y = RIVER + 5.0
    K.box('timber', x - 0.75, y - 0.9, x + 0.75, y + 1.2, 0.0, 0.7)
    for t in (-1, 1):
        cone(x + t * 0.85, y + 0.5, 0.6, 0.6, 0.6 - 0.09, 0.6 + 0.09, 12, role='tlIron', turn=Matrix.Rotation(math.pi / 2, 4, 'Y'))
    cone(x, y - 0.4, 0.34, 0.22, 1.05 - 1.4, 1.05 + 1.4, 12, role='tlIron', turn=Matrix.Rotation(math.pi / 2, 4, 'X'))
XR = math.sqrt((PL.reach - 1.5) ** 2 - (RIVER + 0.4 - PL.oy) ** 2)    # the railing along the river, from rim to rim
K.parapet([(PL.ox - XR, RIVER + 0.4), (PL.ox + XR, RIVER + 0.4)], 0.0, h=1.1, spacing=2.4, role='tlIron')


# ------------------------------------------------------------------ ravens on the green, drawn half as large again
def raven(k, x, y, a):
    bm = bmesh.new()
    c, s_ = math.cos(a), math.sin(a)
    turn = Matrix.Rotation(a, 4, 'Z')
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation(PR.p(x, y, 0.5)) @ turn @ Matrix.Rotation(-0.35, 4, 'Y')
                               @ Matrix.Diagonal((0.46 * S, 0.19 * S, 0.2 * S, 1.0)))
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.15 * S, matrix=Matrix.Translation(PR.p(x + 0.38 * c, y + 0.38 * s_, 0.78)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=6, radius1=0.07 * S, radius2=0.0, depth=0.24 * S,
                          matrix=Matrix.Translation(PR.p(x + 0.58 * c, y + 0.58 * s_, 0.76)) @ turn @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    for t in (-1, 1):
        pipe(bm, [PR.p(x - 0.05 * s_ * t, y + 0.05 * c * t, 0.0), PR.p(x - 0.05 * s_ * t, y + 0.05 * c * t, 0.4)], 0.03, 0.03, 4)
    finish(f'raven{k}', bm, M['tlRaven'], smooth_all=True)


for k in range(6):
    raven(k, rng.uniform(-40.0, -20.0), rng.uniform(-24.0, 2.0), rng.uniform(0.0, 2 * math.pi))

# ------------------------------------------------------------------ plane trees on Tower Hill, in groups
CROWNS = {'tlLeaf': [], 'tlLeafLight': []}
pts = []
for cx, cy, ra in CLUMPS:
    for _ in range(int(ra * ra * 1.4)):
        a, dd = rng.uniform(0.0, 2 * math.pi), ra * math.sqrt(rng.random())
        tx, ty, cr = cx + dd * math.cos(a), cy + dd * math.sin(a), rng.uniform(3.0, 4.6)
        if clear(tx, ty, cr) and all(math.hypot(tx - px, ty - py) > 0.6 * (cr + pr) for px, py, pr in pts):
            pts.append((tx, ty, cr))
            top = ZP + 1.4 * cr + 1.6
            key = rng.choice(('tlLeaf', 'tlLeaf', 'tlLeafLight'))
            CROWNS[key].append((PL.p(tx, ty, top), cr * S, 0.85))
            CROWNS[key].append((PL.p(tx + 0.4 * cr * math.cos(a), ty + 0.4 * cr * math.sin(a), top + 0.35 * cr), 0.72 * cr * S, 0.85))
            pipe(LIMBS.setdefault('tlBark', bmesh.new()), [PL.p(tx, ty, ZP - 0.3), PL.p(tx, ty, top)], 0.12 * cr + 0.15, 0.07 * cr + 0.08, 6)
for key, blobs in CROWNS.items():
    blob_cloud(key + 'Crowns', M[key], blobs, subdivisions=2)

# ------------------------------------------------------------------ visitors, and Yeoman Warders at the gates and on the green
spots = [(rng.uniform(-70.0, 70.0), rng.uniform(RIVER + 2.0, OUTER[1] - 2.0)) for _ in range(14)]
spots += [(rng.uniform(-48.0, 40.0), rng.uniform(-66.0, -60.0)) for _ in range(7)]
spots += [(rng.uniform(-40.0, 40.0), rng.uniform(-46.0, 22.0)) for _ in range(22)]
spots += [(rng.uniform(-50.0, 50.0), rng.uniform(74.0, 77.0)) for _ in range(6)]
FLOOR = MOAT[0] - ZP                                                    # visitors down in the moat's meadow
spots += [(-62.0 - MOAT[1] / 2, rng.uniform(-50.0, 50.0), FLOOR) for _ in range(4)] + [(62.0 + MOAT[1] / 2, rng.uniform(-50.0, 50.0), FLOOR) for _ in range(4)]
spots += [(rng.uniform(-50.0, 50.0), 58.0 + MOAT[1] / 2, FLOOR) for _ in range(4)]
spots = [s for s in spots if PL.r(s[0], s[1]) < PL.reach - 4.0 and not any(in_box(s[0], s[1], b) for b in ((-13.0, -18.0, 31.0, 21.0), (-41.0, 8.0, -23.0, 20.0), (-41.0, -49.0, -19.0, -37.0),
                                                                     (32.0, -44.0, 44.0, -14.0), (-3.0, -76.0, 25.0, -60.0), POOL))]
spots += [(14.0 - (i + 0.5) * 1.15, -16.0, 0.58 * (i + 1)) for i in (2, 6, 10)]
K.people(spots, PR.people_scale(exaggerate=1.5), seed=1078)
for k, (x, y, a) in enumerate(((-48.0, -64.5, 1.6), (-27.0, -61.5, 1.5), (-30.0, -10.0, 0.4), (0.0, -80.0, 1.4))):
    person(f'warder{k}', *PR.xy(x, y), a, 'blue', scale=PR.people_scale(exaggerate=1.5), z=PR.p(0, 0, 0).z)

K.build({'wt': M['tlWhite'], 'caen': M['tlCaen'], 'curtain': M['tlCurtain'], 'stock': M['tlStock'], 'lead': M['tlLead'], 'slate': M['tlSlate'],
         'tile': M['tlTile'], 'timber': M['tlTimber'], 'plaster': M['tlPlaster'], 'tlDoor': M['tlDoor'], 'tlShade': M['tlShade'], 'tlIron': M['tlIron'],
         'glass': M['glass'], 'gold': M['gold'], 'white': M['white']})
for key, bm in LIMBS.items():
    finish(key + 'Limbs', bm, M[key], smooth_sides=True)

# laid out with the river to the south: turned a little so the river front and the west gates both show
R = Matrix.Rotation(math.radians(-30.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('tower-of-london')
