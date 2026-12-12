# Knossos in the high-quality look (hq.py), laid out in metres (the palace's wings drawn closer
# together, to fit): the Minoan palace on Crete, on its dry earth: the North Entrance's west bastion
# in front, with Evans' reconstructed portico on top, its red columns widening upwards under their
# black cushion capitals, and the charging bull in painted relief on the wall behind them; the passage
# beside it up to the Central Court's pale flagstones; the reconstructed Throne Room wing on the court's
# west side, its upper storey's three red columns, and the Grand Staircase wing on the east, its
# light well ringed with columns; the west magazines' long rooms lined with tall clay storage jars;
# the great stone horns of consecration; the low walls of the rest of the palace's rooms; cypresses,
# pines and olives, and visitors.
# Run: blender -b --factory-startup -P knossos.py -- knossos-1024.png 1024 knossos.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1900)
S = 0.030                       # scene units per metre


def ashlar(name, base, mortar, vary, w, h, rough=0.82):
    """Coursed ashlar on every face: blocks w x h metres, laid on x and z on the faces turned to y, on
    y and z on those turned to x, and as paving on the tops."""
    mat = material(name, base, rough, vary=vary, vary_scale=12)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    cols, facs = [], []
    for a, b in (('X', 'Z'), ('Y', 'Z'), ('X', 'Y')):
        comb = n.new('ShaderNodeCombineXYZ')
        l.new(sep.outputs[a], comb.inputs['X'])
        l.new(sep.outputs[b], comb.inputs['Y'])
        br = n.new('ShaderNodeTexBrick')
        br.inputs['Color1'].default_value = (1, 1, 1, 1)
        br.inputs['Color2'].default_value = (0.86, 0.85, 0.83, 1)
        br.inputs['Mortar'].default_value = lin(mortar)
        br.inputs['Scale'].default_value = 1.0
        br.inputs['Mortar Size'].default_value = 0.07 * S
        br.inputs['Brick Width'].default_value = w * S
        br.inputs['Row Height'].default_value = h * S
        l.new(comb.outputs['Vector'], br.inputs['Vector'])
        cols.append(br.outputs['Color'])
        facs.append(br.outputs['Fac'])
    nsep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Normal'], nsep.inputs['Vector'])           # the object's own normal, as the blocks are laid in its space
    pick = []
    for axis in ('X', 'Z'):
        ab = n.new('ShaderNodeMath')
        ab.operation = 'ABSOLUTE'
        l.new(nsep.outputs[axis], ab.inputs[0])
        gt = n.new('ShaderNodeMath')
        gt.operation = 'GREATER_THAN'
        gt.inputs[1].default_value = 0.5
        l.new(ab.outputs[0], gt.inputs[0])
        pick.append(gt.outputs[0])

    def choose(kind, outs):
        m1 = n.new('ShaderNodeMix')
        m1.data_type = kind
        l.new(pick[0], m1.inputs['Factor'])
        key = 'A' if kind == 'RGBA' else 2
        sa, sb = (m1.inputs['A'], m1.inputs['B']) if kind == 'RGBA' else (m1.inputs[2], m1.inputs[3])
        l.new(outs[0], sa)
        l.new(outs[1], sb)
        m2 = n.new('ShaderNodeMix')
        m2.data_type = kind
        l.new(pick[1], m2.inputs['Factor'])
        ta, tb = (m2.inputs['A'], m2.inputs['B']) if kind == 'RGBA' else (m2.inputs[2], m2.inputs[3])
        l.new(m1.outputs['Result'] if kind == 'RGBA' else m1.outputs[0], ta)
        l.new(outs[2], tb)
        return m2.outputs['Result'] if kind == 'RGBA' else m2.outputs[0]

    colour = choose('RGBA', cols)
    fac = choose('FLOAT', facs)
    mul = n.new('ShaderNodeMix')
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    src = bsdf.inputs['Base Color'].links[0].from_socket
    l.new(src, mul.inputs['A'])
    l.new(colour, mul.inputs['B'])
    l.new(mul.outputs['Result'], bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.invert = True
    bump.inputs['Strength'].default_value = 0.55
    bump.inputs['Distance'].default_value = 0.0015
    l.new(fac, bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


M['ashlar'] = ashlar('knossosAshlar', '#dccfb0', '#a89a7b', '#cfc19f', 1.6, 0.7)
M['court'] = ashlar('courtFlags', '#e6dfcf', '#b6aa94', '#d9d0bd', 1.7, 1.3)
M['rubble'] = masonry('knossosRubble', '#c9bb9d', '#7c705c', scale=80.0)
M['gypsum'] = material('gypsum', '#ece7dc', 0.35, vary='#dcd5c6', vary_scale=14, bump=0.05, bump_scale=120)
M['ochre'] = material('ochrePlaster', '#d9a558', 0.7, vary='#cc9a50', vary_scale=10, bump=0.06, bump_scale=160)
M['redWall'] = material('redPlaster', '#a9442f', 0.7, vary='#9c3e2b', vary_scale=10, bump=0.06, bump_scale=160)
M['colRed'] = material('columnRed', '#a3301f', 0.55, vary='#952b1c', vary_scale=14)
M['black'] = material('minoanBlack', '#231d1a', 0.5)
M['fresco'] = material('frescoGround', '#a7c0c4', 0.75, vary='#9ab4b9', vary_scale=8)
M['bull'] = material('bull', '#7d4a2e', 0.7)
M['bullLight'] = material('bullLight', '#efe3cc', 0.7)
M['pithos'] = material('pithos', '#b8754c', 0.75, vary='#a96a43', vary_scale=10, bump=0.12, bump_scale=200)
M['earth'] = material('knossosEarth', '#c49c73', 0.92, vary='#b38b63', vary_scale=7, bump=0.25, bump_scale=300)
M['shrub'] = material('phrygana', '#8a925a', 0.9, vary='#78824c', vary_scale=9, bump=0.4, bump_scale=120)
M['olive'] = material('oliveLeaf', '#7f9160', 0.85, vary='#6f8254', vary_scale=14, bump=0.4, bump_scale=90)
M['pine'] = material('pineLeaf', '#3f6b39', 0.85, vary='#365f31', vary_scale=14, bump=0.4, bump_scale=90)
M['roof'] = material('flatRoof', '#d9cfbd', 0.8, vary='#cbc0ac', vary_scale=10, bump=0.1, bump_scale=160)
bpy.data.objects['turf'].data.materials[0] = M['earth']          # the site's dry earth to the edge
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004


XO, YO = 1.5, -7.0              # the plan's middle
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def panel(bm, pts, x0, y, z0, depth=0.06):
    """A flat shape (u, v points in metres) standing on a wall that faces -y, its corner at (x0, z0)."""
    front = [bm.verts.new(P(x0 + u, y - depth, z0 + v)) for u, v in pts]
    back = [bm.verts.new(P(x0 + u, y, z0 + v)) for u, v in pts]
    add_prism(bm, front, back)


def minoan_column(name, x, y, z, h):
    """A Minoan column: a red shaft widening upwards, a black cushion capital and abacus, a black base."""
    lathe(name, M['colRed'], [(r * S, q * S) for r, q in ((0.0, 0.0), (0.27, 0.0), (0.36, h - 0.55), (0.0, h - 0.55))], P(x, y, z + 0.12), segs=20, smooth=True)
    lathe(name + 'Cap', M['black'], [(r * S, q * S) for r, q in ((0.0, 0.0), (0.36, 0.0), (0.5, 0.12), (0.52, 0.22), (0.44, 0.34), (0.0, 0.34))], P(x, y, z + h - 0.47), segs=24, smooth=True)
    bm = bmesh.new()
    mbox(bm, x - 0.56, x + 0.56, y - 0.56, y + 0.56, z + h - 0.13, z + h)
    mbox(bm, x - 0.36, x + 0.36, y - 0.36, y + 0.36, z, z + 0.12)
    finish(name + 'Abacus', bm, M['black'], smooth_sides=False)


# ------------------------------------------------------------------ the Central Court and the ground's shrubs
court, roofs = bmesh.new(), bmesh.new()          # the flat roofs of Evans' reconstructions, in their concrete
mbox(court, -11.0, 11.0, -2.0, 30.0, 0.0, 0.3)
finish('centralCourt', court, M['court'], smooth_sides=False)

# ------------------------------------------------------------------ the North Entrance: the west bastion and its portico
BZ = 3.6                         # the bastion's top
ash, gyp, ochre, red, black = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
mbox(ash, -10.0, 3.0, -17.0, -6.0, 0.0, BZ)
mbox(gyp, -10.1, 3.1, -17.1, -5.9, BZ, BZ + 0.15)
RZ = 9.4                         # the portico's roof
mbox(red, -10.0, 3.0, -10.6, -6.0, BZ + 0.15, RZ)                 # the back wall, red-plastered
mbox(ochre, -10.0, -9.6, -12.4, -10.6, BZ + 0.15, RZ)             # the north end wall, ochre
mbox(gyp, -9.6, 3.0, -10.65, -10.6, BZ + 0.15, BZ + 0.6)          # a gypsum dado along its foot
for k, x in enumerate((-8.8, -5.3, -1.8, 1.7)):
    minoan_column(f'portico{k}', x, -14.4, BZ + 0.15, RZ - BZ - 0.15)
mbox(ochre, -10.4, 3.4, -15.4, -6.0, RZ, RZ + 0.55)               # the flat roof, its edge a band of ochre
mbox(roofs, -10.45, 3.45, -15.45, -5.95, RZ + 0.55, RZ + 0.7)
for k in range(18):                                               # the painted ends of the roof beams
    u = -9.9 + k * 0.76
    mbox(black, u - 0.17, u + 0.17, -15.45, -15.4, RZ + 0.1, RZ + 0.45)
finish('bastion', ash, M['ashlar'], smooth_sides=False)
finish('bastionGypsum', gyp, M['gypsum'], smooth_sides=False)
finish('porticoOchre', ochre, M['ochre'], smooth_sides=False)
finish('porticoRed', red, M['redWall'], smooth_sides=False)
finish('beamEnds', black, M['black'], smooth_sides=False)

# the charging bull, in painted relief on the back wall: head down, horns forward, tail up
fr, bull, eye = bmesh.new(), bmesh.new(), bmesh.new()
panel(fr, [(0, 0), (7.0, 0), (7.0, 2.9), (0, 2.9)], -8.0, -10.6, BZ + 0.7, depth=0.03)
BULL = [(0.0, 1.05), (0.12, 0.82), (0.42, 0.7), (0.68, 0.52), (0.62, 0.0), (0.8, 0.0), (0.92, 0.42), (1.5, 0.4), (2.25, 0.46),
        (2.62, 0.4), (2.7, 0.0), (2.88, 0.0), (2.9, 0.55), (3.18, 1.02), (3.5, 1.55), (3.6, 1.72), (3.42, 1.62), (3.12, 1.32),
        (2.6, 1.45), (1.8, 1.5), (1.1, 1.72), (0.7, 1.6), (0.48, 1.42), (0.38, 1.6), (0.08, 2.05), (0.22, 1.62), (0.26, 1.4)]
panel(bull, [(u * 1.5, v * 1.2) for u, v in BULL], -7.2, -10.63, BZ + 0.8, depth=0.07)
panel(eye, [(0.0, 0.0), (0.24, 0.0), (0.24, 0.2), (0.0, 0.2)], -7.2 + 0.45 * 1.5, -10.7, BZ + 0.8 + 1.36 * 1.2, depth=0.03)
finish('fresco', fr, M['fresco'], smooth_sides=False)
finish('chargingBull', bull, M['bull'], smooth_sides=False)
finish('bullEye', eye, M['bullLight'], smooth_sides=False)

# the passage up to the court, and the east bastion's ruin beside it
pas, rub = bmesh.new(), bmesh.new()
mbox(pas, 3.0, 9.0, -22.0, -2.0, 0.0, 0.18)
mbox(rub, 9.0, 14.0, -17.0, -6.0, 0.0, 2.1)
mbox(rub, -10.0, -1.0, -6.0, -4.6, 0.0, 1.4)
finish('passage', pas, M['court'], smooth_sides=False)
finish('eastBastion', rub, M['rubble'], smooth_sides=False)

# the Royal Road running off from the North Entrance to the Theatral Area's broad steps
road, steps = bmesh.new(), bmesh.new()
mbox(road, 3.5, 8.5, -34.0, -22.0, 0.0, 0.16)
mbox(road, -12.0, 8.5, -38.0, -34.0, 0.0, 0.16)
for k in range(7):                                                # the steps rise away from the road
    mbox(steps, -14.0, 3.0, -34.0 + k * 0.6, -29.0, 0.0, 0.25 + k * 0.22)
for k in range(6):                                                # and along its west end
    mbox(steps, -14.0 - (k + 1) * 0.6, -14.0, -38.0, -29.0, 0.0, 0.25 + k * 0.22)
finish('royalRoad', road, M['court'], smooth_sides=False)
finish('theatralSteps', steps, M['ashlar'], smooth_sides=False)

# ------------------------------------------------------------------ the Throne Room wing on the court's west side
TW = -11.0                        # its front on the court
wing, wingRed, wingGyp = bmesh.new(), bmesh.new(), bmesh.new()
mbox(wing, -26.0, TW, 4.0, 19.0, 0.0, 4.2)                        # the ground storey, ochre
mbox(roofs, -26.1, TW + 0.1, 3.9, 19.1, 4.2, 4.45)
mbox(wingRed, -26.0, -15.0, 4.0, 19.0, 4.45, 8.4)                 # the upper storey behind its loggia
mbox(wing, -26.2, TW + 0.2, 3.8, 19.2, 8.4, 8.9)                  # the roof's edge
mbox(roofs, -26.25, TW + 0.25, 3.75, 19.25, 8.9, 9.05)
finish('throneWing', wing, M['ochre'], smooth_sides=False)
finish('throneWingRed', wingRed, M['redWall'], smooth_sides=False)
finish('throneWingGypsum', wingGyp, M['gypsum'], smooth_sides=False)
for k, y in enumerate((9.5, 13.0, 16.5)):
    minoan_column(f'tricolumnar{k}', -12.2, y, 4.45, 3.95)
windows('throneWingDoors', M['black'], [(*P(TW + 0.02, 7.0, 0)[:2], Z0, 1.6 * S, 2.6 * S, (1, 0), 'rect'), (*P(TW + 0.02, 12.0, 0)[:2], Z0, 1.4 * S, 2.4 * S, (1, 0), 'rect'),
                                        (*P(-17.0, 3.98, 0)[:2], Z0, 1.4 * S, 2.4 * S, (0, -1), 'rect'), (*P(-22.0, 3.98, 0)[:2], Z0 + 4.9 * S, 1.2 * S, 1.6 * S, (0, -1), 'rect')], depth=0.12 * S)

# ------------------------------------------------------------------ the Grand Staircase wing on the east
east, eastRed, eastGyp = bmesh.new(), bmesh.new(), bmesh.new()
mbox(east, 13.0, 29.0, 9.0, 25.0, 0.0, 3.6)
mbox(roofs, 12.9, 29.1, 3.9, 25.1, 3.6, 3.8)
mbox(east, 17.0, 29.0, 15.0, 25.0, 3.8, 7.2)
mbox(roofs, 16.9, 29.1, 11.9, 25.1, 7.2, 7.4)
mbox(eastRed, 19.0, 28.0, 19.0, 25.0, 7.4, 10.4)
mbox(roofs, 18.8, 28.2, 18.8, 25.2, 10.4, 10.6)
finish('eastWing', east, M['ochre'], smooth_sides=False)
finish('eastWingRed', eastRed, M['redWall'], smooth_sides=False)
finish('eastWingGypsum', eastGyp, M['gypsum'], smooth_sides=False)
for k, x in enumerate((18.0, 21.5, 25.0, 28.4)):                  # the loggia's columns along the upper storey
    minoan_column(f'loggia{k}', x, 12.8, 3.8, 3.4)
for k, x in enumerate((13.6, 17.2, 20.8, 24.4, 28.2)):            # the colonnade along the ground storey
    minoan_column(f'colonnade{k}', x, 4.6, 0.0, 3.6)
windows('eastWingDoors', M['black'], [(*P(21.0, 8.98, 0)[:2], Z0, 1.4 * S, 2.4 * S, (0, -1), 'rect'), (*P(21.5, 14.98, 0)[:2], Z0 + 3.8 * S, 1.3 * S, 2.2 * S, (0, -1), 'rect'),
                                      (*P(25.5, 14.98, 0)[:2], Z0 + 3.8 * S, 1.3 * S, 2.2 * S, (0, -1), 'rect')], depth=0.12 * S)

finish('roofs', roofs, M['roof'], smooth_sides=False)

# ------------------------------------------------------------------ the west magazines and their storage jars
mag = bmesh.new()
MX0, MX1 = -36.0, -14.0
MY = [-24.0 + k * 3.4 for k in range(7)]
for y in MY:
    mbox(mag, MX0, MX1, y, y + 0.7, 0.0, 1.5)
mbox(mag, MX1, MX1 + 0.8, MY[0], MY[-1] + 0.7, 0.0, 1.5)
mbox(mag, MX0 - 0.8, MX0, MY[0], MY[-1] + 0.7, 0.0, 1.5)
finish('magazines', mag, M['rubble'], smooth_sides=False)
floors = bmesh.new()
mbox(floors, MX0, MX1, MY[0], MY[-1] + 0.7, 0.0, 0.08)
finish('magazineFloors', floors, M['gypsum'], smooth_sides=False)
PITHOS = [(0.0, 0.0), (0.24, 0.0), (0.42, 0.2), (0.52, 0.55), (0.55, 0.62), (0.52, 0.7), (0.5, 0.95), (0.53, 1.02), (0.5, 1.1),
          (0.4, 1.38), (0.3, 1.52), (0.34, 1.58), (0.3, 1.64), (0.22, 1.5), (0.0, 1.5)]
n = 0
for y in MY[:-1]:
    yc = y + 0.7 + 1.35
    x = MX0 + 1.2
    while x < MX1 - 1.0:
        if rng.random() < 0.85:
            lathe(f'pithos{n}', M['pithos'], [(r * S, z * S) for r, z in PITHOS], P(x, yc, 0.08), segs=24, smooth=True)
            n += 1
        x += 1.3

# ------------------------------------------------------------------ the horns of consecration
HORNS = [(-1.9, 0.0), (1.9, 0.0), (1.9, 0.55), (1.75, 0.7), (1.78, 2.4), (1.62, 2.6), (1.4, 2.1), (1.05, 1.15), (0.6, 0.82), (0.0, 0.72),
         (-0.6, 0.82), (-1.05, 1.15), (-1.4, 2.1), (-1.62, 2.6), (-1.78, 2.4), (-1.75, 0.7), (-1.9, 0.55)]
hp, hn = bmesh.new(), bmesh.new()
mbox(hp, -4.0, 4.0, 31.5, 34.5, 0.0, 1.4)
front = [hn.verts.new(P(1.6 * u, 32.2, 1.4 + 1.6 * v)) for u, v in HORNS]
back = [hn.verts.new(P(1.6 * u, 33.8, 1.4 + 1.6 * v)) for u, v in HORNS]
add_prism(hn, front, back)
finish('hornsPlinth', hp, M['ashlar'], smooth_sides=False)
finish('hornsOfConsecration', hn, M['gypsum'], smooth_sides=False)

# ------------------------------------------------------------------ the rest of the palace: low walls of its rooms
ruin, slabs = bmesh.new(), bmesh.new()


def rooms(x0, x1, y0, y1, nx, ny):
    for i in range(nx + 1):
        x = x0 + (x1 - x0) * i / nx
        mbox(ruin, x - 0.4, x + 0.4, y0, y1, 0.0, rng.uniform(0.6, 1.6))
    for j in range(ny + 1):
        y = y0 + (y1 - y0) * j / ny
        segs = [(x0, x1)] if rng.random() < 0.6 else [(x0, (x0 + x1) / 2 - 0.8), ((x0 + x1) / 2 + 0.8, x1)]
        for a, b in segs:
            mbox(ruin, a, b, y - 0.4, y + 0.4, 0.0, rng.uniform(0.6, 1.6))
    mbox(slabs, x0, x1, y0, y1, 0.0, 0.06)


rooms(-32.0, -13.0, 21.0, 34.0, 4, 3)
rooms(13.0, 30.0, 27.0, 37.0, 3, 2)
rooms(15.0, 33.0, -20.0, 1.0, 3, 3)
rooms(-12.0, -5.0, 32.0, 37.0, 2, 1)
rooms(-26.0, -13.0, 35.0, 44.0, 3, 2)
rooms(12.0, 24.0, -32.0, -22.0, 3, 2)
rooms(5.0, 12.0, 32.0, 37.0, 2, 1)
finish('ruinWalls', ruin, M['rubble'], smooth_sides=False)
finish('ruinFloors', slabs, M['gypsum'], smooth_sides=False)

# ------------------------------------------------------------------ cypresses, pines and olives round the site; shrubs; visitors
spots = []


def inside(x, y):
    return math.hypot(x + XO, y + YO) < RC - 3.0


def free(x, y, r=4.0):
    if not inside(x, y):
        return False
    for x0, x1, y0, y1 in ((-37, 14, -25, 38), (12, 34, -21, 38), (-11, 9, -26, -5), (-22, 26, -40, -21), (-27, -12, 34, 45)):
        if x0 < x < x1 and y0 < y < y1:
            return False
    return all(math.hypot(x - a, y - b) > r for a, b in spots)


tries = 0
while len(spots) < 26 and tries < 6000:
    tries += 1
    x, y = rng.uniform(-60, 60), rng.uniform(-60, 60)
    if not free(x, y):
        continue
    spots.append((x, y))
    kind = rng.random()
    q = P(x, y, 0)
    if kind < 0.4:
        cypress(f'cypress{len(spots)}', q.x, q.y, h=rng.uniform(9.0, 12.0) * S, r=rng.uniform(1.4, 1.8) * S)
    elif kind < 0.7:
        h = rng.uniform(7.0, 9.5)
        cylinder(f'pineTrunk{len(spots)}', M['trunk'], 0.35 * S, h * 0.75 * S, P(x, y, 0), segs=8, r2=0.25 * S)
        blob_cloud(f'pine{len(spots)}', M['pine'], [(P(x + rng.uniform(-1.8, 1.8), y + rng.uniform(-1.8, 1.8), h * rng.uniform(0.75, 0.9)), rng.uniform(2.0, 2.7) * S, 0.5) for _ in range(4)])
    else:
        h = rng.uniform(4.0, 5.5)
        cylinder(f'oliveTrunk{len(spots)}', M['trunk'], 0.3 * S, h * 0.5 * S, P(x, y, 0), segs=8, r2=0.22 * S)
        blob_cloud(f'olive{len(spots)}', M['olive'], [(P(x + rng.uniform(-1.4, 1.4), y + rng.uniform(-1.4, 1.4), h * rng.uniform(0.55, 0.8)), rng.uniform(1.4, 2.0) * S, 0.7) for _ in range(5)])
shrubs = []
tries = 0
while len(shrubs) < 70 and tries < 6000:
    tries += 1
    x, y = rng.uniform(-60, 60), rng.uniform(-60, 60)
    if not free(x, y, 1.5):
        continue
    for _ in range(rng.randint(2, 4)):
        shrubs.append((P(x + rng.uniform(-0.9, 0.9), y + rng.uniform(-0.9, 0.9), 0.2), rng.uniform(0.6, 1.1) * S, 0.7))
blob_cloud('shrubs', M['shrub'], shrubs, subdivisions=2)
for k, (x, y, rot, shirt) in enumerate(((5.0, -18.0, 1.2, 'red'), (6.4, -16.5, 1.4, 'blue'), (4.2, -9.0, 1.7, 'yellow'), (-2.0, 5.0, 0.4, 'white'),
                                        (3.0, 11.0, 2.0, 'green'), (-6.0, 18.0, -0.6, 'red'), (7.0, 24.0, 3.0, 'blue'), (-3.5, 26.0, 1.0, 'white'),
                                        (1.0, 20.0, 0.9, 'yellow'), (6.0, 1.0, 2.5, 'denim'))):
    zb = 0.3 if -2.0 < y < 30.0 and abs(x) < 11 else 0.18
    q = P(x, y, zb)
    person(f'visitor{k}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

R = Matrix.Rotation(math.radians(-54.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('knossos')
