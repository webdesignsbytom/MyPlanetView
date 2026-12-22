# Boyana Church near Sofia in the high-quality look (hq.py, parts.py), laid out in metres: the church in
# its three parts. At the east the little cross-in-square church of the 10th century: its apse with
# lesenes, an arched brick frieze and slit windows; its walls of cloisonné masonry (stone blocks framed in
# brick, brick courses between) built out round blind arcades of deep round-headed niches, each in a brick
# arch ring with an inner brick order; the gables of its cross with brick sills, dog-teeth and arched
# windows; the octagonal drum with colonnettes on its corners, arched windows in brick arch rings under an
# arched cornice, a dog-tooth course and moulded eaves, under its tiled roof, knop and iron cross. In the
# middle Sebastocrator Kaloyan's two-storey church of 1259: two tiers of blind arcades in the same masonry
# with windows in the upper niches, green glazed ceramic rosettes between the arches, a saw-tooth brick
# course between the storeys, an arched eaves frieze, its doorway in two orders under a brick hood. At the
# west the whitewashed part of the 19th century: its stone plinth and moulded eaves cornice, round-headed
# windows in stone frames with iron grilles and sills, and its porch on wooden posts and brackets over a
# stone floor and step. Every roof of curved tiles in stepped courses with rows of tile rolls, verge and
# ridge tiles. The park round it: textured lawn and gravel paths with stone edging, flower beds by the
# paths, wooden benches on iron legs, lamps, tall firs in tiers of drooping boughs, broadleaf trees, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P boyana.py -- boyana-1024.png 1024 boyana.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import wood_material
from parts import *

setup(base=False)
rng = random.Random(435)
PL = Plan(0.079, origin=(0.0, -1.5))
S = PL.S


def node_of(mat, kind):
    return [x for x in mat.node_tree.nodes if x.bl_idname == kind][0]


def colour_mix(mat, b, factor):
    """Mixes colour b (a socket or a hex string) into a material's own colour by `factor` (a socket)."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    base = bsdf.inputs['Base Color']
    if base.links:
        l.new(base.links[0].from_socket, mix.inputs[6])
    else:
        mix.inputs[6].default_value = base.default_value
    if isinstance(b, str):
        mix.inputs[7].default_value = lin(b)
    else:
        l.new(b, mix.inputs[7])
    l.new(factor, mix.inputs[0])
    l.new(mix.outputs[2], base)


def mottle(mat, colour, scale, lo=0.5, hi=0.68):
    """Flecks of a second colour (tufts, clover, worn spots) over a material's own."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = scale
    tex.inputs['Detail'].default_value = 4.0
    l.new(node_of(mat, 'ShaderNodeTexCoord').outputs['Object'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = lo
    ramp.color_ramp.elements[1].position = hi
    l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    colour_mix(mat, colour, ramp.outputs['Color'])
    return mat


def cloisonne(name, stone, vary, brick, joint=0.075):
    """Cloisonné masonry: stone blocks each framed in brick (wide brick joints), and every 1.25 m a band
    of three brick courses across the wall."""
    mat = ashlar(name, stone, brick, vary, 0.5, 0.34, S)
    for nd in mat.node_tree.nodes:
        if nd.bl_idname == 'ShaderNodeTexBrick':
            nd.inputs['Mortar Size'].default_value = joint * S
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = node_of(mat, 'ShaderNodeTexCoord').outputs['Object']
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord, sep.inputs['Vector'])
    per = n.new('ShaderNodeMath')
    per.operation = 'MULTIPLY'
    per.inputs[1].default_value = 1.0 / (1.25 * S)
    l.new(sep.outputs['Z'], per.inputs[0])
    fr = n.new('ShaderNodeMath')
    fr.operation = 'FRACT'
    l.new(per.outputs[0], fr.inputs[0])
    band = n.new('ShaderNodeMath')
    band.operation = 'LESS_THAN'
    band.inputs[1].default_value = 0.22
    l.new(fr.outputs[0], band.inputs[0])
    courses = n.new('ShaderNodeTexWave')
    courses.wave_type = 'BANDS'
    courses.bands_direction = 'Z'
    courses.inputs['Scale'].default_value = 0.314 / (0.092 * S)
    l.new(coord, courses.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.12
    ramp.color_ramp.elements[0].color = lin('#9a6544')
    ramp.color_ramp.elements[1].position = 0.2
    ramp.color_ramp.elements[1].color = lin('#bd7a4c')
    l.new(courses.outputs['Fac'], ramp.inputs['Fac'])
    colour_mix(mat, ramp.outputs['Color'], band.outputs[0])
    return cavity(mat, 0.02, 0.45)


M['bwWall'] = cloisonne('bwWall', '#d8c7a2', '#c6b38e', '#b8754a')
M['bwRecess'] = cloisonne('bwRecess', '#ad9a77', '#9f8b69', '#9a6443')
M['bwBrick'] = cavity(ashlar('bwBrick', '#c47d4f', '#b58663', '#b87148', 0.24, 0.075, S), 0.02, 0.55)
M['bwRender'] = cavity(material('bwRender', '#eee7d8', 0.85, vary='#e2d9c6', vary_scale=40, bump=0.08, bump_scale=300), 0.02, 0.45)
M['bwDressing'] = cavity(material('bwDressing', '#c9c1b0', 0.8, vary='#b9b09e', vary_scale=30, bump=0.15, bump_scale=200), 0.02, 0.45)
M['bwTiles'] = cavity(banded(material('bwTiles', '#b8623f', 0.75, vary='#a3553b', vary_scale=40, bump=0.25, bump_scale=300), 'Z', 0.314 / (0.33 * S), strength=0.3), 0.02, 0.4)
M['bwCeramic'] = material('bwCeramic', '#3c7a63', 0.25, vary='#2d6552', vary_scale=60, coat=0.5)
M['bwIron'] = material('bwIron', '#2f3032', 0.5, metallic=0.6)
M['bwWood'] = cavity(wood_material('bwWood', '#8a6a48', '#6a4f35'), 0.02, 0.5)
M['bwDoor'] = material('bwDoor', '#5a3b26', 0.7, vary='#4b3120', vary_scale=40, bump=0.2, bump_scale=200)
M['bwGlass'] = material('bwGlass', '#43505a', 0.35, vary='#53616b', vary_scale=8)
M['bwGrass'] = mottle(mottle(mottle(material('bwGrass', '#5c9140', 0.92, vary='#4c7e35', vary_scale=60, bump=0.6, bump_scale=800),
                                    '#82ad55', 300, 0.52, 0.66), '#43692e', 120, 0.6, 0.72), '#9dbb63', 700, 0.62, 0.7)
M['bwGravel'] = mottle(material('bwGravel', '#d3c7ad', 0.95, vary='#c2b59a', vary_scale=150, bump=0.5, bump_scale=900), '#b3a68c', 420, 0.55, 0.7)
M['bwSoil'] = material('bwSoil', '#5e4632', 0.95, vary='#4e3a29', vary_scale=200, bump=0.6, bump_scale=800)
M['bwEdge'] = material('bwEdge', '#b2ab9c', 0.85, vary='#a19a8b', vary_scale=60, bump=0.2, bump_scale=300)
M['bwFir'] = material('bwFir', '#284c30', 0.85, vary='#1f3f27', vary_scale=60, bump=0.55, bump_scale=700)
M['bwFirLight'] = material('bwFirLight', '#3a663c', 0.85, vary='#2f5733', vary_scale=60, bump=0.55, bump_scale=700)
M['bwLeaf'] = material('bwLeaf', '#4f8a3a', 0.85, vary='#447a31', vary_scale=40, bump=0.4, bump_scale=400)
M['bwLeafLight'] = material('bwLeafLight', '#76a54b', 0.85, vary='#689842', vary_scale=40, bump=0.4, bump_scale=400)
M['bwLeafDark'] = material('bwLeafDark', '#3b6c2f', 0.85, vary='#335f29', vary_scale=40, bump=0.4, bump_scale=400)
M['bwBloomA'] = material('bwBloomA', '#e2b23c', 0.7)
M['bwBloomB'] = material('bwBloomB', '#f2ede2', 0.7)
M['bwBloomC'] = material('bwBloomC', '#c9667c', 0.7)
M['bwLampGlass'] = material('bwLampGlass', '#f3e6c2', 0.3)
M['trunk'] = material('bwTrunk', '#5b4636', 0.9, vary='#4a382b', vary_scale=60, bump=0.4, bump_scale=500)

# ------------------------------------------------------------------ the ground: lawn, gravel paths, flower beds
FRONT = (1.6, 3.6)                    # the path from the front to Kaloyan's door, between these x
CROSS = (-8.2, -6.6)                  # the path along the church's front, between these y
PORCH = (7.8, 9.7)                    # the apron up to the porch, between these x
PATHS = [((FRONT[0], -30.0), (FRONT[1], -30.0), (FRONT[1], -4.6), (FRONT[0], -4.6)),
         ((-13.5, CROSS[0]), (15.5, CROSS[0]), (15.5, CROSS[1]), (-13.5, CROSS[1])),
         ((PORCH[0], CROSS[1]), (PORCH[1], CROSS[1]), (PORCH[1], -5.5), (PORCH[0], -5.5))]
BEDS = [(-1.6, -10.3, 1.4), (6.8, -10.3, 1.4)]
R10 = math.radians(10.0)              # the scene is turned 10 degrees at the end; the ground is laid unturned


def plan_of(x, y):
    xr, yr = x * math.cos(R10) + y * math.sin(R10), -x * math.sin(R10) + y * math.cos(R10)
    return xr / S + PL.ox, yr / S + PL.oy


def in_poly(x, y, poly):
    inside = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            inside = not inside
    return inside


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    for bx, by, br in BEDS:
        if math.hypot(X - bx, Y - by) < br:
            return 2
    if any(in_poly(X, Y, p) for p in PATHS):
        return 1
    return 0


land = ground_tile(lambda x, y: 0.0, [M['bwGrass'], M['bwGravel'], M['bwSoil']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def roll(role, p0, p1, r):
    """A tile roll (a course of curved tiles) from p0 to p1, points in metres."""
    a, b = PL.p(*p0), PL.p(*p1)
    d = b - a
    bmesh.ops.create_cone(K.bm(role), cap_ends=True, cap_tris=False, segments=6, radius1=r * S, radius2=r * S, depth=d.length,
                          matrix=Matrix.Translation((a + b) / 2) @ d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4())


def tiled_gable(axis, a0, a1, mid, hw, h, ridge, wall, over=0.45, eave=0.6, step=0.42):
    """A gabled roof of curved tiles along `axis` from a0 to a1 over walls hw either side of `mid`: its
    gable ends filled in the wall's material (when given), its slopes stepped in courses, rows of tile
    rolls down them, the verges' and the ridge's tiles."""
    prism = K.prism_x if axis == 'x' else K.prism_y
    P = (lambda u, v, z: (u, v, z)) if axis == 'x' else (lambda u, v, z: (v, u, z))
    w = hw + eave
    if wall:
        prism(wall, a0, a1, [(mid - hw, h - 0.05), (mid + hw, h - 0.05), (mid, ridge - 0.3)])
    top = coursed_profile(mid - w, mid + w, h - 0.2, mid, ridge, max(4, round(w / 0.55)), lip=0.1)
    prism('tiles', a0 - over, a1 + over, top + [(mid + w, h - 0.45), (mid, ridge - 0.25), (mid - w, h - 0.45)])
    span = a1 - a0 + 2 * over - 0.3
    n = int(span / step)
    for k in range(n + 1):
        u = a0 - over + 0.15 + span * k / n
        for s in (-1, 1):
            roll('tiles', P(u, mid + s * (w - 0.05), h - 0.07), P(u, mid + s * 0.22, ridge + 0.07), 0.085)
    roll('tiles', P(a0 - over - 0.05, mid, ridge + 0.04), P(a1 + over + 0.05, mid, ridge + 0.04), 0.17)
    for u in (a0 - over, a1 + over):
        for s in (-1, 1):
            roll('tiles', P(u, mid + s * w, h - 0.15), P(u, mid + s * 0.15, ridge + 0.02), 0.1)


def niche_frame(w, h, bay, z0, top, steps=10):
    """The wall built out round a round-headed niche, as (u, z) points: a bay `bay` wide from z0 to
    `top` with the niche w wide and reaching z0 + h cut from its foot."""
    arc = [(w / 2 * math.cos(math.pi * (1 - k / steps)), z0 + h - w / 2 + w / 2 * math.sin(math.pi * (1 - k / steps))) for k in range(steps + 1)]
    return [(-bay / 2, z0), (-w / 2, z0)] + arc + [(w / 2, z0), (bay / 2, z0), (bay / 2, top), (-bay / 2, top)]


OUT = 0.4                       # how far the walls are built out round the blind arcades


def arcade(x0, x1, y, ny, z, h, n, w, top, foot=-0.1, skip=(), rosettes=True, glazed=()):
    """Blind arcades on the wall at y (normal ny) from x0 to x1: n deep round-headed niches w wide from z
    up to z + h, the wall built out OUT round them from `foot` to `top`; each niche's back in darker
    masonry, a brick arch ring round it and an inner brick order; green ceramic rosettes between the
    arches; a window in the niches listed in `glazed`; the bays in `skip` left solid."""
    bay = (x1 - x0) / n
    for k in range(n):
        x = x0 + bay * (k + 0.5)
        if k in skip:
            K.relief('wall', x, y, 0.0, ny, -0.1, OUT, [(-bay / 2, foot), (bay / 2, foot), (bay / 2, top), (-bay / 2, top)])
            continue
        K.relief('wall', x, y, 0.0, ny, -0.1, OUT, niche_frame(w, h, bay, foot, top))
        K.opening('recess', x, y, z, w + 0.1, h + 0.05, 0.0, ny, 'round', 0.04)
        K.relief('brick', x, y, 0.0, ny, -0.1, OUT + 0.08, [(u, z + v) for u, v in Kit.arch_band(w + 0.55, h + 0.28, w - 0.04, h - 0.02, 'round')])
        K.relief('brick', x, y, 0.0, ny, -0.1, OUT - 0.18, [(u, z + v) for u, v in Kit.arch_band(w - 0.01, h, w - 0.42, h - 0.21, 'round')])
        if k in glazed:
            K.window(x, y, z + h * 0.3, w * 0.42, h * 0.45, 0.0, ny, shape='round', frame='brick', glass='glass', sill=False, bars=False, depth=0.2)
        if rosettes and k < n - 1:
            K.blob('ceramic', x + bay / 2, y + ny * (OUT + 0.02), z + h - 0.05, 0.2)
            K.blob('ceramic', x + bay / 2, y + ny * (OUT + 0.1), z + h - 0.05, 0.09)


# ------------------------------------------------------------------ the east church of the 10th century
EX0, EX1, EW, EH = -10.0, -3.0, 3.4, 6.4
K.box('wall', EX0, -EW, EX1, EW, -0.2, EH)
K.plinth('brick', rect(EX0, -EW, EX1, EW), h=0.5, out=OUT + 0.2)
K.band('brick', offset_outline(rect(EX0, -EW, EX1, EW), OUT), EH - 0.35, EH, 0.18)
tiled_gable('x', EX0, EX1, 0.0, EW, EH, EH + 2.8, 'wall')
tiled_gable('y', -EW, EW, -6.5, 2.1, EH, EH + 2.55, 'wall', over=0.45 + OUT)
for sy in (-1.0, 1.0):
    arcade(EX0 + 0.02, EX1 - 0.02, sy * EW, sy, 0.9, 3.7, 2, 1.7, EH, rosettes=False)
    y = sy * (EW + OUT)
    K.relief('wall', -6.5, sy * EW, 0.0, sy, -0.2, OUT, [(-2.1, EH - 0.05), (2.1, EH - 0.05), (0.0, EH + 2.3)])     # the cross's gables
    K.relief('brick', -6.5, y, 0.0, sy, -0.1, 0.18, [(-2.35, EH - 0.12), (2.35, EH - 0.12), (2.35, EH + 0.12), (-2.35, EH + 0.12)])
    K.relief('brick', -6.5, y, 0.0, sy, -0.1, 0.14, [(u, EH + 0.35 + v) for u, v in Kit.arch_band(1.35, 1.75, 0.85, 1.45, 'round')])
    K.opening('dark', -6.5, y, EH + 0.45, 0.6, 1.15, 0.0, sy, 'round', 0.1)
    for s in (-1, 1):                                                                # brick dog-teeth up the gable's edges
        for j in range(6):
            t = (j + 0.5) / 6
            K.turned_box('brick', -6.5 + s * 1.95 * (1 - t), y + sy * 0.03, 0.22, 0.12, EH + 2.1 * t - 0.05, EH + 2.1 * t + 0.12, 0.0)
K.apse(EX0, 0.0, 2.1, 5.2, 1.5, 180.0, wall='wall', roof='tiles', trim='brick', bays=4, windows=(-36.0, 0.0, 36.0), window_w=0.35, window_h=1.3, frieze=2,
       plinth=0.7)
for k in range(11):                                                                  # the apse roof's tile rolls
    a = math.pi / 2 + math.pi * (k + 0.5) / 11
    roll('tiles', (EX0 + 2.55 * math.cos(a), 2.55 * math.sin(a), 5.25), (EX0 + 0.5 * math.cos(a), 0.5 * math.sin(a), 6.43), 0.08)

# the dome on its octagonal drum
DX, DR = -6.5, 1.6


def corner(r, k):
    return (DX + r * math.cos(math.pi / 8 + k * math.pi / 4), r * math.sin(math.pi / 8 + k * math.pi / 4))


DRUM = [corner(DR, k) for k in range(8)]
K.box('wall', DX - 1.9, -1.9, DX + 1.9, 1.9, EH, EH + 2.6)
K.band('brick', rect(DX - 1.9, -1.9, DX + 1.9, 1.9), EH + 2.35, EH + 2.6, 0.12)
K.solid('wall', DRUM, EH + 2.5, EH + 5.2)
K.band('brick', DRUM, EH + 2.5, EH + 2.8, 0.14)
for k in range(8):
    cx, cy = corner(DR + 0.02, k)
    K.turned_box('brick', cx, cy, 0.22, 0.22, EH + 2.8, EH + 4.55, math.pi / 8 + k * math.pi / 4)        # colonnettes on its corners
    K.turned_box('brick', cx, cy, 0.34, 0.34, EH + 4.45, EH + 4.6, math.pi / 8 + k * math.pi / 4)
    a = k * math.pi / 4
    c, s_ = math.cos(a), math.sin(a)
    fx, fy = DX + 1.478 * c, 1.478 * s_
    K.window(fx, fy, EH + 3.0, 0.5, 1.35, c, s_, shape='round', frame='brick', glass='glass', sill=False, bars=False, depth=0.22)
    K.relief('brick', fx, fy, c, s_, -0.1, 0.2, [(u, EH + 2.95 + v) for u, v in Kit.arch_band(1.1, 1.75, 0.82, 1.6, 'round')])
    K.relief('brick', fx, fy, c, s_, -0.1, 0.16, [(u, EH + 4.55 + v) for u, v in Kit.arch_band(1.18, 0.5, 0.9, 0.36, 'round')])   # the arched cornice
for k in range(32):                                                                 # the dog-tooth course under the eaves
    a = 2 * math.pi * k / 32
    K.turned_box('brick', DX + 1.5 * math.cos(a), 1.5 * math.sin(a), 0.2, 0.2, EH + 4.92, EH + 5.08, a + math.pi / 4)
K.band('brick', DRUM, EH + 5.0, EH + 5.22, 0.24)
K.band('brick', DRUM, EH + 5.18, EH + 5.32, 0.36)
ROOF = [corner(2.05, k) for k in range(8)]
K.polygon_roof('tiles', ROOF, (DX, 0.0, EH + 6.6), EH + 5.35)
for k in range(8):
    (ax, ay), (bx, by) = ROOF[k], ROOF[(k + 1) % 8]
    roll('tiles', (ax, ay, EH + 5.4), (DX + (ax - DX) * 0.1, ay * 0.1, EH + 6.55), 0.1)                  # the hips
    for t in (0.22, 0.5, 0.78):
        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
        roll('tiles', (px, py, EH + 5.45), (DX + (px - DX) * 0.25, py * 0.25, EH + 6.35), 0.075)
lathe('domeKnop', M['bwBrick'], [(0.32 * S, 0.0), (0.32 * S, 0.25 * S), (0.18 * S, 0.45 * S), (0.0, 0.5 * S)], PL.p(DX, 0.0, EH + 6.45), segs=12)
K.spire(DX, 0.0, EH + 6.85, 0.05, 0.9, M['bwIron'], sides=4, finial='cross', finial_mat=M['bwIron'], name='domeCross')

# ------------------------------------------------------------------ Kaloyan's church of 1259, in two storeys
MX0, MX1, MW, MH = -3.0, 6.0, 4.0, 9.0
DOOR_X = MX0 + 0.02 + (MX1 - MX0 - 0.04) / 4 * 2.5
K.box('wall', MX0, -MW, MX1, MW, -0.2, MH)
K.plinth('brick', rect(MX0, -MW, MX1, MW), h=0.5, out=OUT + 0.2)
K.string_course('brick', rect(MX0, -MW, MX1, MW), 4.65, out=OUT + 0.16, h=0.28)
for k in range(44):                                                                  # a saw-tooth brick course over it
    x = MX0 + 0.1 + (MX1 - MX0 - 0.2) * (k + 0.5) / 44
    for sy in (-1, 1):
        K.turned_box('brick', x, sy * (MW + OUT + 0.02), 0.15, 0.15, 4.85, 5.0, math.pi / 4)
K.lombard(offset_outline(rect(MX0, -MW, MX1, MW), OUT), MH - 0.1, size=0.9, h=0.5, skip=(1, 3), role='brick', course=False)
K.band('brick', offset_outline(rect(MX0, -MW, MX1, MW), OUT), MH - 0.25, MH + 0.05, 0.22)
tiled_gable('x', MX0, MX1, 0.0, MW, MH, MH + 3.0, 'wall', eave=0.6 + OUT)
for sy in (-1.0, 1.0):
    arcade(MX0 + 0.02, MX1 - 0.02, sy * MW, sy, 1.0, 2.75, 4, 1.25, 4.6, skip=(2,) if sy < 0 else ())
    arcade(MX0 + 0.02, MX1 - 0.02, sy * MW, sy, 5.35, 2.4, 4, 1.25, MH, foot=4.55, glazed=(1, 2))
K.portal(DOOR_X, -MW - OUT, 0.0, 1.4, 2.6, 0.0, -1.0, orders=2, shape='round', frame='brick', inner='dressing', door='door', step=0.25)
K.relief('brick', DOOR_X, -MW - OUT, 0.0, -1.0, -0.1, 0.75, [(-1.05, 3.25), (1.05, 3.25), (1.05, 3.45), (-1.05, 3.45)])
for j in range(3):                                                                   # the door's iron studs in rows
    for k in range(4):
        K.blob('iron', DOOR_X + (k - 1.5) * 0.3, -MW - OUT - 0.11, 0.6 + 0.6 * j, 0.05)
K.relief('wall', MX0, 0.0, -1.0, 0.0, -0.2, 0.12, [(-MW, MH), (MW, MH), (0.0, MH + 2.75)])       # its east gable over the old church
K.relief('brick', MX0, 0.0, -1.0, 0.0, -0.1, 0.2, [(u, MH + 0.45 + v) for u, v in Kit.arch_band(1.0, 1.4, 0.6, 1.2, 'round')])
K.opening('dark', MX0, 0.0, MH + 0.55, 0.55, 1.05, -1.0, 0.0, 'round', 0.3)

# ------------------------------------------------------------------ the whitewashed west part of the 19th century and its porch
WX0, WX1, WW, WH = 6.0, 11.5, 3.6, 6.0
PCX = (PORCH[0] + PORCH[1]) / 2                # the porch's middle
K.box('render', WX0, -WW, WX1, WW, -0.2, WH)
K.plinth('dressing', rect(WX0, -WW, WX1, WW), h=0.7, out=0.18)
K.cornice('dressing', rect(WX0, -WW, WX1, WW), WH, out=0.45, h=0.55)
tiled_gable('x', WX0, WX1, 0.0, WW, WH, WH + 2.6, 'render')
for sy in (-1.0, 1.0):
    for x in ((6.85, 10.7) if sy < 0 else (7.6, 10.0)):
        K.window(x, sy * WW, 2.0, 0.8, 1.7, 0.0, sy, shape='round', frame='dressing', glass='glass', sill=True, hood='cornice', bars=False, depth=0.3)
        for j in range(4):                                                           # the iron grille
            K.opening('iron', x - 0.27 + 0.18 * j, sy * WW, 2.0, 0.05, 1.5, 0.0, sy, 'rect', 0.42)
        for j in range(3):
            K.opening('iron', x, sy * WW, 2.3 + 0.45 * j, 0.8, 0.05, 0.0, sy, 'rect', 0.42)
# the porch on the south side: its door in a stone frame, stone floor and step, wooden posts, brackets and beams, its tiled gable
PY0 = -WW - 1.9                                # the porch's front
K.window(PCX, -WW, 0.2, 1.15, 2.3, 0.0, -1.0, shape='round', frame='dressing', glass='door', sill=False, bars=False, depth=0.25)
K.box('dressing', PCX - 1.4, PY0 - 0.25, PCX + 1.4, -WW, -0.2, 0.15)
K.box('dressing', PCX - 1.1, PY0 - 0.55, PCX + 1.1, PY0 - 0.25, -0.2, 0.03)
for s in (-1, 1):
    px = PCX + s * 1.15
    K.box('wood', px - 0.12, PY0 - 0.12, px + 0.12, PY0 + 0.12, 0.15, 2.9)
    K.box('dressing', px - 0.22, PY0 - 0.22, px + 0.22, PY0 + 0.22, 0.15, 0.4)
    K.side_prism('wood', px, PY0, -s, 0.0, 0.14, [(0.0, 2.25), (0.12, 2.25), (0.75, 2.9), (0.0, 2.9)])
    K.side_prism('wood', px, PY0, 0.0, 1.0, 0.14, [(0.0, 2.25), (0.12, 2.25), (0.75, 2.9), (0.0, 2.9)])
    K.box('wood', px - 0.12, PY0 - 0.12, px + 0.12, -WW, 2.9, 3.15)
K.box('wood', PCX - 1.4, PY0 - 0.14, PCX + 1.4, PY0 + 0.14, 2.9, 3.15)
tiled_gable('y', PY0 - 0.1, -WW, PCX, 1.45, 3.15, 4.45, None, over=0.2, eave=0.3, step=0.38)
K.relief('wood', PCX, PY0 - 0.14, 0.0, -1.0, -0.1, 0.04, [(-1.45, 3.1), (1.45, 3.1), (0.0, 4.3)])
K.relief('render', PCX, PY0 - 0.14, 0.0, -1.0, -0.1, 0.08, [(-1.15, 3.25), (1.15, 3.25), (0.0, 4.1)])
K.blob('dressing', PCX, PY0 - 0.25, 3.6, 0.22)

# ------------------------------------------------------------------ the park: edging, beds and flowers, benches, lamps, firs, trees, people


def edge(x0, y0, x1, y1):
    """A kerb of stone along a path's side from (x0, y0) to (x1, y1)."""
    L = math.hypot(x1 - x0, y1 - y0)
    px, py = -(y1 - y0) / L * 0.08, (x1 - x0) / L * 0.08
    K.clipped('edge', [(x0 - px, y0 - py), (x1 - px, y1 - py), (x1 + px, y1 + py), (x0 + px, y0 + py)], -0.05, 0.08)


for x in FRONT:
    edge(x, -30.0, x, CROSS[0])
    edge(x, CROSS[1], x, -4.7)
edge(-13.5, CROSS[0], FRONT[0], CROSS[0])
edge(FRONT[1], CROSS[0], 15.5, CROSS[0])
edge(-13.5, CROSS[1], FRONT[0], CROSS[1])
edge(FRONT[1], CROSS[1], PORCH[0], CROSS[1])
edge(PORCH[1], CROSS[1], 15.5, CROSS[1])
for x in (-13.5, 15.5):
    edge(x, CROSS[0], x, CROSS[1])
for x in PORCH:
    edge(x, CROSS[1], x, PY0 - 0.55)
FLOWERS = {'bwBloomA': [], 'bwBloomB': [], 'bwBloomC': [], 'bwLeafDark': []}
for bx, by, br in BEDS:
    K.solid('edge', [(bx + (br + 0.12) * math.cos(2 * math.pi * k / 24), by + (br + 0.12) * math.sin(2 * math.pi * k / 24)) for k in range(24)], -0.05, 0.1)
    K.solid('edge', [(bx + br * math.cos(2 * math.pi * k / 24), by + br * math.sin(2 * math.pi * k / 24)) for k in range(24)], -0.06, 0.02)
    for _ in range(80):
        a, d = rng.uniform(0, 2 * math.pi), br * math.sqrt(rng.random()) * 0.9
        FLOWERS['bwLeafDark'].append((PL.p(bx + d * math.cos(a), by + d * math.sin(a), 0.12), 0.17 * S, 0.7))
        FLOWERS[rng.choice(('bwBloomA', 'bwBloomB', 'bwBloomC'))].append((PL.p(bx + d * math.cos(a), by + d * math.sin(a), 0.32), 0.08 * S, 0.8))


def bench(x, y, a):
    """A park bench facing the angle a: three wooden seat slats and two back slats on cast-iron ends."""
    c, s_ = math.cos(a), math.sin(a)
    for off in (-0.2, 0.0, 0.2):
        K.turned_box('wood', x - c * off, y - s_ * off, 0.12, 1.8, 0.42, 0.47, a)
    for z in (0.62, 0.8):
        K.turned_box('wood', x - c * 0.33, y - s_ * 0.33, 0.04, 1.8, z, z + 0.12, a)
    for u in (-0.75, 0.75):
        px, py = x - s_ * u, y + c * u
        K.turned_box('iron', px, py, 0.6, 0.06, 0.0, 0.42, a)
        K.turned_box('iron', px - c * 0.33, py - s_ * 0.33, 0.06, 0.06, 0.0, 0.95, a)


for x in (-11.0, -6.5, 10.5, 13.5):
    bench(x, CROSS[0] - 0.6, math.pi / 2)
for x, y in ((-13.0, CROSS[0] - 0.5), (FRONT[0] - 0.6, CROSS[0] - 0.5), (FRONT[1] + 0.6, CROSS[0] - 0.5), (12.0, CROSS[0] - 0.5)):
    K.lamp(x, y, h=3.4, role='iron')


def conifer(name, x, y, h, r, seed):
    """A fir: its trunk, then ten tiers of drooping boughs narrowing to the tip, each tier's hem ragged
    with bough tips, the tiers in two greens."""
    lr = random.Random(seed)
    cylinder(name + 'Trunk', M['trunk'], r * 0.11 * S, h * 0.55 * S, PL.p(x, y, -0.2), segs=8, r2=r * 0.04 * S)
    for k in range(10):
        t = k / 10
        zb = h * (0.1 + 0.8 * t)
        rr = r * (1 - t) ** 0.9 * lr.uniform(0.92, 1.05) + 0.25
        th = h * 0.2 * (1 - 0.45 * t)
        bm = K.bm('fir' if (k + seed) % 3 else 'firLight')
        n = 18
        ph = lr.uniform(0, 2 * math.pi)
        hem = []
        for j in range(n):
            a = ph + 2 * math.pi * j / n + lr.uniform(-0.06, 0.06)
            tip = j % 2 == 0
            rj = rr * (1.0 if tip else 0.74) * lr.uniform(0.9, 1.08)
            zj = zb - (0.16 * th if tip else -0.06 * th) + lr.uniform(-0.04, 0.04) * th
            hem.append(bm.verts.new(PL.p(x + rj * math.cos(a), y + rj * math.sin(a), zj)))
        apex = bm.verts.new(PL.p(x + lr.uniform(-0.05, 0.05), y, zb + th))
        under = bm.verts.new(PL.p(x, y, zb + th * 0.25))
        for j in range(n):
            bm.faces.new((apex, hem[j], hem[(j + 1) % n]))
            bm.faces.new((under, hem[(j + 1) % n], hem[j]))
    bmesh.ops.create_cone(K.bm('fir'), cap_ends=True, segments=6, radius1=0.12 * S, radius2=0.0, depth=h * 0.06 * S,
                          matrix=Matrix.Translation(PL.p(x, y, h * 1.02)))


def broadleaf(name, x, y, h, r, seed):
    """A broadleaf tree: its trunk, seven branches out to clusters of leaves in three greens."""
    lr = random.Random(seed)
    tube(name + 'Trunk', M['trunk'], [PL.p(x, y, -0.2), PL.p(x + 0.1 * r, y, h * 0.4), PL.p(x, y + 0.08 * r, h * 0.7)], h * 0.03 * S, 2)
    groups = ([], [], [])
    for j in range(7):
        a, d = j * 2 * math.pi / 7 + lr.uniform(-0.2, 0.2), r * lr.uniform(0.45, 0.7)
        cx, cy, cz = x + d * math.cos(a), y + d * math.sin(a), h * lr.uniform(0.6, 0.82)
        tube(name + 'Branch', M['trunk'], [PL.p(x, y, h * 0.4), PL.p((x + cx) / 2, (y + cy) / 2, h * 0.55), PL.p(cx, cy, cz)], h * 0.012 * S, 1)
        for i in range(6):
            b, e = lr.uniform(0, 2 * math.pi), r * lr.uniform(0.05, 0.32)
            groups[(i + j) % 3].append((PL.p(cx + e * math.cos(b), cy + e * math.sin(b), cz + r * lr.uniform(-0.12, 0.2)), r * lr.uniform(0.24, 0.38) * S, 0.85))
    for i in range(5):
        groups[i % 3].append((PL.p(x + r * lr.uniform(-0.3, 0.3), y + r * lr.uniform(-0.3, 0.3), h * lr.uniform(0.82, 0.95)), r * 0.4 * S, 0.85))
    for g, m in zip(groups, ('bwLeaf', 'bwLeafLight', 'bwLeafDark')):
        blob_cloud(name + m, M[m], g, subdivisions=2)


for k, (x, y, h) in enumerate(((-15.0, 3.0, 15.0), (12.5, 8.0, 16.0), (-3.0, 12.5, 18.0), (5.5, 12.0, 15.0))):
    if PL.r(x, y) + 2.95 < PL.reach - 0.25:
        conifer(f'fir{k}', x, y, h, 2.5, 11 + k)
for k, (x, y, h) in enumerate(((13.5, -9.6, 7.0), (-11.0, 9.0, 8.0))):
    if PL.r(x, y) + 2.6 < PL.reach - 0.3:
        broadleaf(f'tree{k}', x, y, h, 2.3, 70 + k)
K.people([(rng.uniform(1.9, 3.3), rng.uniform(-15.0, -9.0)) for _ in range(4)] + [(-1.5, -7.4), (5.5, -7.3), (-8.0, -7.5), (PCX + 0.4, -6.0)],
         PL.people_scale(), seed=435)

for m, pts in FLOWERS.items():
    blob_cloud(f'bed{m}', M[m], pts, subdivisions=1)
K.build({'wall': M['bwWall'], 'brick': M['bwBrick'], 'render': M['bwRender'], 'recess': M['bwRecess'], 'tiles': M['bwTiles'], 'ceramic': M['bwCeramic'],
         'dressing': M['bwDressing'], 'glass': M['bwGlass'], 'dark': M['shadow'], 'door': M['bwDoor'], 'iron': M['bwIron'], 'wood': M['bwWood'],
         'edge': M['bwEdge'], 'fir': M['bwFir'], 'firLight': M['bwFirLight'], 'lampGlass': M['bwLampGlass']})

Rz = Matrix.Rotation(R10, 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = Rz @ ob.matrix_world
render('boyana')
