# The Royal Observatory, Greenwich, built to the HQ standard (hq.py, parts.py, scenery.py), seen from Greenwich
# Park below it, to the north: Wren's Flamsteed House of red brick dressed in white Portland stone on the brow
# of the hill, its tall-windowed Octagon Room front with its balustrade between the two turrets, each under a
# lead cupola, the red time ball on its mast over the eastern one; the Meridian Courtyard to its east behind a
# brick wall with the Shepherd Gate Clock, the prime meridian a brass line across its paving; the Meridian
# Building beyond, and behind it the Great Equatorial Building under its ribbed onion dome; the Altazimuth
# Pavilion's white dome and the South Building's at the back; the hilltop terrace with its railings at the
# view's edge, General Wolfe on his pedestal, the escarpment below with its paths, old chestnuts in groups,
# woods round the hilltop, visitors.
# Run: blender -b --factory-startup -P greenwich.py -- out.png 1024 out.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts
from mathutils import Vector, noise as mnoise

setup(base=False)
rng = random.Random(1675)
R = 46.0

AV = math.atan2(0.73, 0.68)
VX, VY = math.cos(AV), math.sin(AV)                                   # south, away from the camera
UX, UY = VY, -VX                                                      # west, to the right on screen
OX, OY = -VX, -VY                                                     # north, the fronts over the park


class RPlan(Plan):
    """The plan laid out in metres with u to the west (right) and v to the south (back), turned onto the tile."""

    def p(self, x, y, z=0.0):
        return Vector(((x * UX + y * VX) * self.S, (x * UY + y * VY) * self.S, G + z * self.S))

    def xy(self, x, y):
        return ((x * UX + y * VX) * self.S, (x * UY + y * VY) * self.S)

    def opening(self, lst, x, y, z, w, h, nx, ny, shape='rect'):
        super().opening(lst, x, y, z, w, h, nx * UX + ny * VX, nx * UY + ny * VY, shape)


PL = RPlan(1.494 / R)
S = PL.S
K = Kit(PL)


def loc(x, y):
    """A tile point's plan metres (u, v)."""
    return ((x * UX + y * UY) / S, (x * VX + y * VY) / S)


def nz(x, y, f, s):
    return mnoise.noise(Vector((x * f, y * f, s)))


def ccw(pts):
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return pts if area > 0.0 else pts[::-1]


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


# ------------------------------------------------------------------ the hill: the hilltop level, the escarpment falling to the park in front
ZP = 5.0                                                              # the hilltop, metres above the park's foot
BROW = -17.0                                                          # the terrace's edge


def brow(u):
    return BROW + 0.5 * math.sin(u * 0.19 + 0.4)


def h_land(x, y):
    u, v = loc(x, y)
    t = sst(-43.0, brow(u), v)
    z = ZP * t + 0.9 * nz(x, y, 5.0, 1.7) * t * (1.0 - t) * 4.0
    return z * S * (1.0 - sst(1.16, 1.42, math.hypot(x, y)))


PATHS = [[(-5.0, -16.5), (-8.0, -24.0), (-15.0, -31.0), (-17.0, -40.0)],
         [(15.0, -16.5), (18.0, -25.0), (26.0, -31.0), (27.0, -38.0)],
         [(-8.0, -24.0), (2.0, -30.0), (6.0, -40.0)]]


def path_d(u, v):
    return min(seg_dist(u, v, *a, *b) for pts in PATHS for a, b in zip(pts, pts[1:]))


def in_court(u, v):
    return -10.0 <= u <= 10.0 and -10.5 <= v <= 12.0


def in_terrace(x, y, u, v):
    return brow(u) <= v <= -10.0 and abs(u) < 31.0 + 2.5 * nz(x, y, 9.0, 2.2)


# ------------------------------------------------------------------ materials
def brick(name, c1, c2, mortar, bw, rh, rough=0.85):
    """Brick courses on every wall whichever way the plan turns it (the coordinate runs along u and v alike)."""
    mat = material(name, c1, rough, vary=c2, vary_scale=1.0 / (2.0 * S))
    n, l = mat.node_tree.nodes, mat.node_tree.links
    tc = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], sep.inputs['Vector'])
    mx = n.new('ShaderNodeMath')
    mx.operation = 'MULTIPLY'
    mx.inputs[1].default_value = UX + VX
    l.new(sep.outputs['X'], mx.inputs[0])
    my_ = n.new('ShaderNodeMath')
    my_.operation = 'MULTIPLY_ADD'
    my_.inputs[1].default_value = UY + VY
    l.new(sep.outputs['Y'], my_.inputs[0])
    l.new(mx.outputs['Value'], my_.inputs[2])
    comb = n.new('ShaderNodeCombineXYZ')
    l.new(my_.outputs['Value'], comb.inputs['X'])
    l.new(sep.outputs['Z'], comb.inputs['Y'])
    br = n.new('ShaderNodeTexBrick')
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Brick Width'].default_value = bw
    br.inputs['Row Height'].default_value = rh
    br.inputs['Mortar Size'].default_value = rh * 0.14
    br.inputs['Color1'].default_value = lin(c1)
    br.inputs['Color2'].default_value = lin(c2)
    br.inputs['Mortar'].default_value = lin(mortar)
    l.new(comb.outputs['Vector'], br.inputs['Vector'])
    bsdf = n['Principled BSDF']
    mul = n.new('ShaderNodeMix')
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    src = bsdf.inputs['Base Color'].links[0].from_socket
    l.new(src, mul.inputs['A'])
    l.new(br.outputs['Color'], mul.inputs['B'])
    mul2 = n.new('ShaderNodeMix')
    mul2.data_type = 'RGBA'
    mul2.blend_type = 'MIX'
    l.new(br.outputs['Fac'], mul2.inputs['Factor'])
    l.new(br.outputs['Color'], mul2.inputs['A'])
    l.new(mul.outputs['Result'], mul2.inputs['B'])
    l.new(mul2.outputs['Result'], bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.3
    bump.inputs['Distance'].default_value = 0.0008
    l.new(br.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


M['gwBrick'] = cavity(brick('gwBrick', '#a8492f', '#b9583a', '#d9ccb8', 0.62 * S, 0.24 * S), 0.02, 0.6)
M['gwBrickS'] = cavity(brick('gwBrickS', '#b8633f', '#c4704a', '#dccfbb', 0.62 * S, 0.24 * S), 0.02, 0.6)
M['gwStone'] = cavity(material('gwStone', '#ece6d8', 0.75, vary='#e2dccd', vary_scale=1.0 / (1.0 * S), bump=0.1, bump_scale=1.0 / (0.1 * S)), 0.02, 0.6)
M['gwLead'] = cavity(material('gwLead', '#7f8890', 0.55, vary='#88919a', vary_scale=1.0 / (1.0 * S), metallic=0.2), 0.02, 0.6)
M['gwSlate'] = cavity(banded(material('gwSlate', '#6d747c', 0.7, vary='#646b73', vary_scale=1.0 / (1.0 * S)), 'Z', 0.314 / (0.35 * S), strength=0.25), 0.02, 0.6)
M['gwOnion'] = cavity(material('gwOnion', '#8a5636', 0.45, vary='#7d4c2f', vary_scale=1.0 / (1.0 * S), metallic=0.35, coat=0.3), 0.02, 0.6)
M['gwRib'] = material('gwRib', '#6e4128', 0.5, metallic=0.3)
M['gwWhiteDome'] = cavity(material('gwWhiteDome', '#eeefec', 0.5, vary='#e5e6e3', vary_scale=1.0 / (1.0 * S)), 0.02, 0.6)
M['gwBall'] = material('gwBall', '#c4262a', 0.4, coat=0.4)
M['gwGilt'] = material('gwGilt', '#c9a14a', 0.35, metallic=0.8)
M['gwIron'] = material('gwIron', '#3c4044', 0.6, metallic=0.4)
M['gwGlass'] = material('gwGlass', '#3d4b57', 0.25, vary='#4a5966', vary_scale=4)
M['gwSash'] = material('gwSash', '#f1efe8', 0.6)
M['gwDoor'] = material('gwDoor', '#2f4b3e', 0.6)
M['gwDial'] = material('gwDial', '#3b4148', 0.5)
M['gwBrass'] = material('gwBrass', '#b8934c', 0.3, metallic=0.85)
M['gwBronze'] = material('gwBronze', '#55684f', 0.5, metallic=0.5)
M['gwBench'] = material('gwBench', '#6a4a30', 0.7)


# ------------------------------------------------------------------ the ground's colours: the courtyard's flags, the terrace's gravel, the park's paths
class Grounds:
    order = 5

    def __init__(self):
        self.i_flag = land.mat(cavity(masonry('gwFlags', '#cdc6b6', '#a9a292', scale=1.0 / (1.1 * S), rough=0.8, vary='#c4bdac'), 0.02, 0.6))
        self.i_gravel = land.mat(material('gwGravel', '#c2b79f', 0.95, vary='#b6aa92', vary_scale=1.0 / (2.0 * S), bump=0.4, bump_scale=1.0 / (0.08 * S)))
        self.i_path = land.mat(material('gwPath', '#b3a78e', 0.95, vary='#a69a82', vary_scale=1.0 / (2.0 * S), bump=0.4, bump_scale=1.0 / (0.08 * S)))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        u, v = loc(x, y)
        if in_court(u, v):
            return self.i_flag
        if in_terrace(x, y, u, v):
            return self.i_gravel
        if v < brow(u) + 0.6 and path_d(u, v) < 1.15 + 0.25 * nz(x, y, 30.0, 0.7) and math.hypot(x, y) < 1.28 + 0.06 * nz(x, y, 8.0, 1.9):
            return self.i_path
        return None

    def clear(self, x, y, r):
        u, v = loc(x, y)
        rr = r / S
        if -12.0 - rr < u < 30.0 + rr and brow(u) - 1.0 - rr < v < 26.0 + rr:
            return False
        if -32.0 - rr < u < -8.0 + rr and brow(u) - 1.0 - rr < v < 16.0 + rr:
            return False
        return path_d(u, v) > 2.2 + rr

    def dress(self):
        return None


land = Land(base=h_land, grass=('#5d8a3d', '#689444'), earth='#6e5e45', cut='#625340')
land.add(Grounds())
land.build(rings=360, segs=1080)


# ------------------------------------------------------------------ the details: quoins, sash windows in their stone surrounds, doors
def quoins(x, y, sx, sy, z0, z1, h=0.55, gap=0.1, out=0.1):
    """Stone quoins up a building's corner at (x, y), its faces turned sx (along u) and sy (along v): long
    and short blocks in turn on the two faces, each an L proud of the brick."""
    z, k = z0, 0
    while z + h <= z1 + 0.01:
        la, lb = (1.0, 0.5) if k % 2 == 0 else (0.5, 1.0)
        e = 0.06
        pts = [(x + sx * out, y + sy * out), (x - sx * la, y + sy * out), (x - sx * la, y - sy * e), (x - sx * e, y - sy * e),
               (x - sx * e, y - sy * lb), (x + sx * out, y - sy * lb)]
        K.solid('stone', ccw(pts), z, z + h - gap)
        z += h
        k += 1


def sash(x, y, z, w, h, nx, ny, cols=2, rows=3, key=True, t=0.3):
    """A sash window: its stone surround standing proud, the glass set back inside it, the white glazing
    bars over the glass, a sill and a keystone."""
    K.relief('stone', x, y, nx, ny, -0.05, 0.16, [(-w / 2 - t, z), (-w / 2, z), (-w / 2, z + h), (-w / 2 - t, z + h)])
    K.relief('stone', x, y, nx, ny, -0.05, 0.16, [(w / 2, z), (w / 2 + t, z), (w / 2 + t, z + h), (w / 2, z + h)])
    K.relief('stone', x, y, nx, ny, -0.05, 0.16, [(-w / 2 - t, z + h), (w / 2 + t, z + h), (w / 2 + t, z + h + t), (-w / 2 - t, z + h + t)])
    K.relief('stone', x, y, nx, ny, -0.05, 0.26, [(-w / 2 - t - 0.12, z - 0.2), (w / 2 + t + 0.12, z - 0.2), (w / 2 + t + 0.12, z), (-w / 2 - t - 0.12, z)])
    if key:
        K.relief('stone', x, y, nx, ny, -0.05, 0.22, [(-0.18, z + h - 0.12), (0.18, z + h - 0.12), (0.25, z + h + t + 0.12), (-0.25, z + h + t + 0.12)])
    K.opening('glass', x, y, z, w, h, nx, ny, 'rect', 0.1)
    ax, ay = -ny, nx
    for c in range(1, cols):
        o = -w / 2 + w * c / cols
        K.opening('sash', x + ax * o, y + ay * o, z, 0.08, h, nx, ny, 'rect', 0.16)
    for r_ in range(1, rows):
        K.opening('sash', x, y, z + h * r_ / rows - 0.04, w, 0.08, nx, ny, 'rect', 0.16)


def door(x, y, z, w, h, nx, ny):
    """A panelled door in a stone doorcase under a cornice hood."""
    K.relief('stone', x, y, nx, ny, -0.05, 0.2, [(-w / 2 - 0.4, z), (-w / 2, z), (-w / 2, z + h), (-w / 2 - 0.4, z + h)])
    K.relief('stone', x, y, nx, ny, -0.05, 0.2, [(w / 2, z), (w / 2 + 0.4, z), (w / 2 + 0.4, z + h), (w / 2, z + h)])
    K.relief('stone', x, y, nx, ny, -0.05, 0.2, [(-w / 2 - 0.4, z + h), (w / 2 + 0.4, z + h), (w / 2 + 0.4, z + h + 0.5), (-w / 2 - 0.4, z + h + 0.5)])
    K.relief('stone', x, y, nx, ny, -0.05, 0.45, [(-w / 2 - 0.7, z + h + 0.5), (w / 2 + 0.7, z + h + 0.5), (w / 2 + 0.7, z + h + 0.8), (-w / 2 - 0.7, z + h + 0.8)])
    K.opening('door', x, y, z, w, h, nx, ny, 'rect', 0.08)
    ax, ay = -ny, nx
    for o in (-w / 4, w / 4):
        for zz, hh in ((z + 0.25, h * 0.4), (z + h * 0.52, h * 0.4)):
            K.opening('door', x + ax * o, y + ay * o, zz, w / 2 - 0.25, hh, nx, ny, 'rect', 0.14)


def front_box(role, u0, u1, v0, v1, z0, z1, quoin=True, plinth=True):
    """A block of the plan with its plinth and its corner quoins."""
    K.box(role, u0, v0, u1, v1, z0, z1)
    if plinth:
        K.band('stone', ccw([(u0, v0), (u1, v0), (u1, v1), (u0, v1)]), z0, ZP + 0.7, 0.18)
    if quoin:
        for x, y, sx, sy in ((u0, v0, -1, -1), (u1, v0, 1, -1), (u0, v1, -1, 1), (u1, v1, 1, 1)):
            quoins(x, y, sx, sy, ZP + 0.7, z1 - 0.1)


def disc(name, mat, x, y, z, r, nx, ny, d0, d1, segs=32):
    """A round plate on a wall (its normal nx, ny) at height z, from d0 to d1 out of it."""
    bm = bmesh.new()
    ax, ay = -ny, nx
    ring = [(r * math.cos(2 * math.pi * k / segs), r * math.sin(2 * math.pi * k / segs)) for k in range(segs)]
    add_prism(bm, [bm.verts.new(PL.p(x + ax * a + nx * d1, y + ay * a + ny * d1, z + b)) for a, b in ring],
              [bm.verts.new(PL.p(x + ax * a + nx * d0, y + ay * a + ny * d0, z + b)) for a, b in ring])
    finish(name, bm, mat, smooth_sides=False)


def tile_lathe(name, mat, prof, x, y, z, segs=48):
    """A lathe about plan point (x, y), its profile (r, z) in metres from height z."""
    return lathe(name, mat, [(a * S, b * S) for a, b in prof], PL.p(x, y, z), segs=segs)


Z0 = ZP - 1.5                                                         # the footings, under the ground
NF = (0.0, -1.0)                                                      # the north fronts' normal, in the plan

# ------------------------------------------------------------------ Flamsteed House: wings, the turrets, the Octagon Room front between them
FW0, FW1, FV0, FV1 = 10.0, 28.0, -8.6, 5.0                            # the house
T1 = (12.0, 14.8)                                                     # the eastern turret (the time ball's)
T2 = (23.2, 26.0)
OC = (14.8, 23.2)                                                     # the Octagon Room's front
TV, OV = -10.0, -10.5                                                 # their fronts
EAVE, OCT_TOP, TUR_TOP = ZP + 9.4, ZP + 13.2, ZP + 15.4
front_box('brick', FW0, FW1, FV0, FV1, Z0, EAVE)
K.cornice('stone', ccw([(FW0, FV0), (FW1, FV0), (FW1, FV1), (FW0, FV1)]), EAVE + 0.5, out=0.6, h=0.8)
K.box('brick', FW0 + 0.3, FV0 + 0.3, FW1 - 0.3, FV1 - 0.3, EAVE, EAVE + 0.5)
K.parapet([(FW0 - 0.2, FV1 + 0.2), (FW0 - 0.2, FV0 - 0.2), (T1[0], FV0 - 0.2)], EAVE + 0.5, h=1.0, spacing=0.55, role='stone')
K.parapet([(T2[1], FV0 - 0.2), (FW1 + 0.2, FV0 - 0.2), (FW1 + 0.2, FV1 + 0.2), (FW0 - 0.2, FV1 + 0.2)], EAVE + 0.5, h=1.0, spacing=0.55, role='stone')
K.string_course('stone', ccw([(FW0, FV0), (FW1, FV0), (FW1, FV1), (FW0, FV1)]), ZP + 4.6, out=0.28, h=0.32)
for uu in (11.0, 27.0):                                               # the wings' windows on the front and their sides
    for zz, hh in ((ZP + 1.4, 2.3), (ZP + 5.6, 2.6)):
        sash(uu, FV0, zz, 1.05, hh, *NF)
for vv in (-5.5, -1.5, 2.5):
    for zz, hh in ((ZP + 1.4, 2.3), (ZP + 5.6, 2.6)):
        sash(FW0, vv, zz, 1.05, hh, -1.0, 0.0)
        sash(FW1, vv, zz, 1.05, hh, 1.0, 0.0)
for cx_, cy_ in ((13.0, 1.0), (25.0, 1.0), (19.0, 3.6)):              # chimney stacks
    K.chimney(cx_, cy_, EAVE + 0.5, 2.8, w=1.1, role='brick', cap='stone')

# the Octagon Room's tall front, its balustrade and its door
front_box('brick', OC[0], OC[1], OV, -2.0, Z0, OCT_TOP, quoin=False)
K.cornice('stone', ccw([(OC[0], OV), (OC[1], OV), (OC[1], -2.0), (OC[0], -2.0)]), OCT_TOP + 0.5, out=0.65, h=0.9)
K.box('brick', OC[0] + 0.3, OV + 0.3, OC[1] - 0.3, -2.3, OCT_TOP, OCT_TOP + 0.5)
K.parapet([(OC[0], OV - 0.25), (OC[1], OV - 0.25)], OCT_TOP + 0.5, h=1.05, spacing=0.55, role='stone')
K.string_course('stone', ccw([(OC[0], OV), (OC[1], OV), (OC[1], -2.0), (OC[0], -2.0)]), ZP + 4.6, out=0.3, h=0.36)
for k in range(3):
    uu = OC[0] + (OC[1] - OC[0]) * (k + 0.5) / 3
    sash(uu, OV, ZP + 5.6, 1.5, 5.0, *NF, cols=3, rows=4)
    if k != 1:
        sash(uu, OV, ZP + 1.3, 1.3, 2.4, *NF, cols=2, rows=3)
door((OC[0] + OC[1]) / 2, OV, ZP, 1.6, 3.0, *NF)

# the turrets, square, standing proud of the front and over the roof, their lead cupolas
for (t0, t1), k in ((T1, 0), (T2, 1)):
    front_box('brick', t0, t1, TV, FV0 + 2.5, Z0, TUR_TOP, quoin=True)
    K.cornice('stone', ccw([(t0, TV), (t1, TV), (t1, FV0 + 2.5), (t0, FV0 + 2.5)]), TUR_TOP + 0.5, out=0.5, h=0.7)
    K.box('stone', t0 + 0.15, TV + 0.15, t1 - 0.15, FV0 + 2.35, TUR_TOP, TUR_TOP + 0.5)
    K.string_course('stone', ccw([(t0, TV), (t1, TV), (t1, FV0 + 2.5), (t0, FV0 + 2.5)]), ZP + 4.6, out=0.28, h=0.32)
    tc = ((t0 + t1) / 2, (TV + FV0 + 2.5) / 2)
    for zz, hh in ((ZP + 1.4, 2.2), (ZP + 5.6, 2.6), (ZP + 10.4, 2.4)):
        sash(tc[0], TV, zz, 0.95, hh, *NF, cols=2, rows=3)
    sash(t1 if k == 1 else t0, tc[1], ZP + 10.4, 0.85, 2.2, 1.0 if k == 1 else -1.0, 0.0, cols=2, rows=3)
    K.box('lead', tc[0] - 1.15, tc[1] - 1.15, tc[0] + 1.15, tc[1] + 1.15, TUR_TOP + 0.5, TUR_TOP + 1.2)
    tile_lathe(f'gwCupola{k}', M['gwLead'], [(1.05, 0.0), (1.05, 0.25), (1.18, 0.7), (1.12, 1.15), (0.85, 1.7), (0.45, 2.15), (0.22, 2.5),
                                             (0.12, 2.9), (0.0, 2.95)], tc[0], tc[1], TUR_TOP + 1.2, segs=32)
    tile_lathe(f'gwCupolaBand{k}', M['gwLead'], [(1.12, 0.0), (1.12, 0.18)], tc[0], tc[1], TUR_TOP + 1.2, segs=32)
    if k == 0:                                                        # the time ball: its mast and stays, the red ball, the vane
        TB = TUR_TOP + 1.2 + 2.9
        cylinder('gwMast', M['gwIron'], 0.1 * S, 5.6 * S, PL.p(tc[0], tc[1], TB - 0.3), segs=10)
        for a in range(4):
            ang = math.pi / 4 + a * math.pi / 2
            bar(f'gwStay{a}', M['gwIron'], PL.p(tc[0] + 0.95 * math.cos(ang), tc[1] + 0.95 * math.sin(ang), TUR_TOP + 1.3),
                PL.p(tc[0], tc[1], TB + 2.0), 0.08 * S)
        ball = bpy.data.objects.new('gwTimeBall', None)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=0.85 * S)
        bmesh.ops.translate(bm, vec=PL.p(tc[0], tc[1], TB + 2.6), verts=bm.verts)
        finish('gwTimeBall', bm, M['gwBall'], smooth_sides=True)
        for a in range(2):
            ang = a * math.pi / 2
            bar(f'gwVane{a}', M['gwIron'], PL.p(tc[0] - 0.8 * math.cos(ang), tc[1] - 0.8 * math.sin(ang), TB + 4.9),
                PL.p(tc[0] + 0.8 * math.cos(ang), tc[1] + 0.8 * math.sin(ang), TB + 4.9), 0.07 * S)
    else:
        cylinder('gwFinial', M['gwGilt'], 0.07 * S, 1.2 * S, PL.p(tc[0], tc[1], TUR_TOP + 4.0), segs=8)

# ------------------------------------------------------------------ the Meridian Courtyard: its north wall and gate, the Shepherd Gate Clock, the meridian
CW = -10.5
for u0, u1 in ((-10.0, -6.2), (-2.6, 10.0)):
    K.box('brick', u0, CW - 0.25, u1, CW + 0.25, Z0, ZP + 1.9)
    K.box('stone', u0 - 0.05, CW - 0.38, u1 + 0.05, CW + 0.38, ZP + 1.9, ZP + 2.15)
for gu in (-6.2, -2.6):                                               # the gate's piers and their ball finials
    K.box('brick', gu - 0.5, CW - 0.5, gu + 0.5, CW + 0.5, Z0, ZP + 3.0)
    K.box('stone', gu - 0.62, CW - 0.62, gu + 0.62, CW + 0.62, ZP + 3.0, ZP + 3.3)
    K.blob('stone', gu, CW, ZP + 3.75, 0.42, 1.0)
for k in range(9):                                                    # the iron gates, standing open a little
    gu = -6.2 + 0.4 + k * 0.36
    K.box('iron', gu - 0.04, CW - 0.04, gu + 0.04, CW + 0.04, ZP, ZP + 2.4)
K.box('iron', -5.8, CW - 0.05, -3.0, CW + 0.05, ZP + 2.2, ZP + 2.3)
K.box('iron', -5.8, CW - 0.05, -3.0, CW + 0.05, ZP + 0.3, ZP + 0.4)
CK = (4.0, CW)                                                        # the clock's panel on the wall, the dial standing out
K.box('brick', CK[0] - 1.3, CW - 0.45, CK[0] + 1.3, CW + 0.25, Z0, ZP + 3.6)
K.box('stone', CK[0] - 1.42, CW - 0.57, CK[0] + 1.42, CW + 0.35, ZP + 3.6, ZP + 3.85)
disc('gwClockRim', M['gwStone'], CK[0], CW - 0.45, ZP + 2.3, 1.0, *NF, -0.05, 0.12)
disc('gwClockDial', M['gwDial'], CK[0], CW - 0.45, ZP + 2.3, 0.86, *NF, -0.05, 0.18)
for k in range(24):                                                   # its hour marks and hands
    a = 2 * math.pi * k / 24
    K.relief('gilt', CK[0], CW - 0.45, *NF, 0.15, 0.24, [(0.7 * math.cos(a) - 0.04, ZP + 2.3 + 0.7 * math.sin(a) - 0.04),
                                                          (0.7 * math.cos(a) + 0.04, ZP + 2.3 + 0.7 * math.sin(a) - 0.04),
                                                          (0.7 * math.cos(a) + 0.04, ZP + 2.3 + 0.7 * math.sin(a) + 0.04),
                                                          (0.7 * math.cos(a) - 0.04, ZP + 2.3 + 0.7 * math.sin(a) + 0.04)])
K.relief('gilt', CK[0], CW - 0.45, *NF, 0.15, 0.28, [(-0.04, ZP + 2.25), (0.04, ZP + 2.25), (0.04, ZP + 2.9), (-0.04, ZP + 2.9)])
K.relief('gilt', CK[0], CW - 0.45, *NF, 0.15, 0.3, [(-0.03, ZP + 2.27), (0.45, ZP + 2.0), (0.48, ZP + 2.05), (0.03, ZP + 2.33)])
for k in range(4):                                                    # the standard measures below it, brass rods on stone
    K.box('stone', CK[0] - 1.2, CW - 0.55, CK[0] + 1.2, CW - 0.45, ZP + 0.5, ZP + 1.0)
    K.box('brass', CK[0] - 1.0, CW - 0.6, CK[0] + 1.0, CW - 0.55, ZP + 0.62 + k * 0.1, ZP + 0.66 + k * 0.1)
K.box('brass', -0.13, CW - 0.2, 0.13, 12.0, ZP - 0.05, ZP + 0.035)   # the prime meridian across the courtyard
K.box('brass', -0.13, brow(0.0) + 0.5, 0.13, CW - 0.6, ZP - 0.05, ZP + 0.035)   # and on over the terrace

# ------------------------------------------------------------------ the Meridian Building, and the Great Equatorial Building behind it under its onion dome
MB = (-30.0, -10.0, -8.0, 3.0)
front_box('brick', MB[0], MB[1], MB[2], MB[3], Z0, ZP + 8.6)
K.cornice('stone', ccw([(MB[0], MB[2]), (MB[1], MB[2]), (MB[1], MB[3]), (MB[0], MB[3])]), ZP + 9.1, out=0.55, h=0.75)
K.string_course('stone', ccw([(MB[0], MB[2]), (MB[1], MB[2]), (MB[1], MB[3]), (MB[0], MB[3])]), ZP + 4.3, out=0.26, h=0.3)
K.hip('slate', MB[0], MB[2], MB[1], MB[3], ZP + 9.1, 2.6, over=0.5)
for k in range(7):
    uu = MB[0] + 1.6 + k * (MB[1] - MB[0] - 3.2) / 6
    sash(uu, MB[2], ZP + 1.3, 1.0, 2.2, *NF)
    sash(uu, MB[2], ZP + 5.3, 1.0, 2.3, *NF)
for vv in (-5.0, 0.0):
    sash(MB[0], vv, ZP + 1.3, 1.0, 2.2, -1.0, 0.0)
    sash(MB[0], vv, ZP + 5.3, 1.0, 2.3, -1.0, 0.0)
for uu in (-24.0, -16.0):                                             # the roof's meridian openings: raised shutters across the ridge
    K.box('lead', uu - 0.7, MB[2] + 2.5, uu + 0.7, MB[3] - 2.5, ZP + 9.1, ZP + 12.1)
for vv in (-6.5, 1.5):
    K.chimney(-29.0, vv, ZP + 9.1, 2.6, w=0.9, role='brick', cap='stone')

GE = (-27.0, -15.0, 2.6, 14.0)
GC = ((GE[0] + GE[1]) / 2, (GE[2] + GE[3]) / 2)
GT = ZP + 13.0
front_box('brick', GE[0], GE[1], GE[2], GE[3], Z0, GT)
K.cornice('stone', ccw([(GE[0], GE[2]), (GE[1], GE[2]), (GE[1], GE[3]), (GE[0], GE[3])]), GT + 0.5, out=0.6, h=0.8)
K.box('brick', GE[0] + 0.3, GE[2] + 0.3, GE[1] - 0.3, GE[3] - 0.3, GT, GT + 0.5)
K.string_course('stone', ccw([(GE[0], GE[2]), (GE[1], GE[2]), (GE[1], GE[3]), (GE[0], GE[3])]), ZP + 9.4, out=0.26, h=0.3)
for k in range(4):
    sash(GE[0] + 1.8 + k * (GE[1] - GE[0] - 3.6) / 3, GE[2], ZP + 10.0, 0.95, 2.2, *NF)
for vv in (5.5, 10.5):
    for zz in (ZP + 1.4, ZP + 5.4, ZP + 10.0):
        sash(GE[0], vv, zz, 0.95, 2.2, -1.0, 0.0)
K.parapet([(GE[0] - 0.2, GE[2] - 0.2), (GE[1] + 0.2, GE[2] - 0.2), (GE[1] + 0.2, GE[3] + 0.2), (GE[0] - 0.2, GE[3] + 0.2)], GT + 0.5, closed=True,
          h=0.9, spacing=0.6, role='stone')
DR, DZ = 4.3, GT + 0.5                                                # the drum, the onion dome bulging out over it, its ribs and finial
tile_lathe('gwDrum', M['gwBrick'], [(DR, 0.0), (DR, 2.2)], GC[0], GC[1], DZ, segs=48)
tile_lathe('gwDrumBand', M['gwStone'], [(DR + 0.25, 0.0), (DR + 0.25, 0.4)], GC[0], GC[1], DZ + 1.9, segs=48)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    sash(GC[0] + DR * 0.985 * math.cos(a), GC[1] + DR * 0.985 * math.sin(a), DZ + 0.4, 0.7, 1.2, math.cos(a), math.sin(a), key=False, t=0.2)
ONION = [(4.45, 0.0), (4.85, 0.8), (5.15, 1.9), (5.1, 3.0), (4.6, 4.1), (3.7, 5.1), (2.6, 6.0), (1.5, 6.8), (0.7, 7.5), (0.32, 8.2), (0.15, 8.8)]
tile_lathe('gwOnion', M['gwOnion'], ONION + [(0.0, 8.85)], GC[0], GC[1], DZ + 2.4, segs=64)
for k in range(16):                                                   # the ribs standing proud over the dome
    a = 2 * math.pi * k / 16
    tube(f'gwRib{k}', M['gwRib'], [PL.p(GC[0] + (r_ + 0.06) * math.cos(a), GC[1] + (r_ + 0.06) * math.sin(a), DZ + 2.4 + z_) for r_, z_ in ONION], 0.09 * S)
tile_lathe('gwOnionFoot', M['gwRib'], [(4.6, 0.0), (4.6, 0.25), (4.4, 0.4)], GC[0], GC[1], DZ + 2.2, segs=64)
cylinder('gwOnionSpire', M['gwGilt'], 0.12 * S, 1.6 * S, PL.p(GC[0], GC[1], DZ + 11.2), segs=10)
K.blob('gilt', GC[0], GC[1], DZ + 11.4, 0.3, 1.0)

# ------------------------------------------------------------------ at the courtyard's back: the Altazimuth Pavilion's white dome, the South Building
AP = (2.5, 10.0, 12.0, 18.0)
front_box('brick', AP[0], AP[1], AP[2], AP[3], Z0, ZP + 7.2)
K.cornice('stone', ccw([(AP[0], AP[2]), (AP[1], AP[2]), (AP[1], AP[3]), (AP[0], AP[3])]), ZP + 7.7, out=0.5, h=0.7)
K.box('brick', AP[0] + 0.3, AP[2] + 0.3, AP[1] - 0.3, AP[3] - 0.3, ZP + 7.2, ZP + 7.7)
for uu in (4.4, 8.1):
    sash(uu, AP[2], ZP + 1.2, 0.9, 2.0, *NF)
    sash(uu, AP[2], ZP + 4.4, 0.9, 2.0, *NF)
APC = ((AP[0] + AP[1]) / 2, (AP[2] + AP[3]) / 2)
tile_lathe('gwAltDrum', M['gwStone'], [(2.7, 0.0), (2.7, 1.0)], APC[0], APC[1], ZP + 7.7, segs=48)
tile_lathe('gwAltDome', M['gwWhiteDome'], [(2.85, 0.0)] + [(2.85 * math.cos(t_ * math.pi / 20), 2.85 * math.sin(t_ * math.pi / 20)) for t_ in range(1, 11)],
           APC[0], APC[1], ZP + 8.7, segs=48)
K.box('lead', APC[0] - 0.35, APC[1] - 2.95, APC[0] + 0.35, APC[1] + 0.1, ZP + 8.7, ZP + 11.4)   # the dome's shutter slit

SB = (-9.0, 1.5, 13.5, 24.0)
front_box('brickS', SB[0], SB[1], SB[2], SB[3], Z0, ZP + 9.0)
K.cornice('stone', ccw([(SB[0], SB[2]), (SB[1], SB[2]), (SB[1], SB[3]), (SB[0], SB[3])]), ZP + 9.5, out=0.55, h=0.75)
K.string_course('stone', ccw([(SB[0], SB[2]), (SB[1], SB[2]), (SB[1], SB[3]), (SB[0], SB[3])]), ZP + 4.6, out=0.26, h=0.3)
K.hip('slate', SB[0], SB[2], SB[1], SB[3], ZP + 9.5, 2.4, over=0.5)
for k in range(4):
    uu = SB[0] + 1.6 + k * (SB[1] - SB[0] - 3.2) / 3
    sash(uu, SB[2], ZP + 1.4, 1.0, 2.3, *NF)
    sash(uu, SB[2], ZP + 5.6, 1.0, 2.3, *NF)
SBC = ((SB[0] + SB[1]) / 2, (SB[2] + SB[3]) / 2)
tile_lathe('gwSouthDrum', M['gwLead'], [(2.4, 0.0), (2.4, 1.4)], SBC[0], SBC[1], ZP + 10.6, segs=40)
tile_lathe('gwSouthDome', M['gwLead'], [(2.55, 0.0)] + [(2.55 * math.cos(t_ * math.pi / 20), 2.55 * math.sin(t_ * math.pi / 20)) for t_ in range(1, 11)],
           SBC[0], SBC[1], ZP + 12.0, segs=40)

# ------------------------------------------------------------------ the terrace: railings at the view's edge, benches, lamps, General Wolfe
def rail_line(pts, z_of):
    for (au, av), (bu, bv) in zip(pts, pts[1:]):
        ln = math.hypot(bu - au, bv - av)
        a = math.atan2(bv - av, bu - au)
        cu, cv = (au + bu) / 2, (av + bv) / 2
        z = z_of(cu)
        K.turned_box('iron', cu, cv, ln + 0.06, 0.07, z + 1.0, z + 1.08, a)
        K.turned_box('iron', cu, cv, ln + 0.06, 0.05, z + 0.5, z + 0.56, a)
        K.turned_box('iron', au, av, 0.09, 0.09, z - 0.3, z + 1.12, a)


RAIL = [(uu, brow(uu) + 0.6) for uu in [-27.0 + 1.8 * k for k in range(31)]]
rail_line(RAIL, lambda u: ZP)
for uu in (-21.0, -12.0, 7.0, 21.0):                                  # benches facing the view
    vb = brow(uu) + 1.6
    K.box('bench', uu - 1.0, vb - 0.25, uu + 1.0, vb + 0.25, ZP + 0.42, ZP + 0.5)
    K.box('bench', uu - 1.0, vb + 0.2, uu + 1.0, vb + 0.3, ZP + 0.5, ZP + 1.0)
    for e in (-0.85, 0.85):
        K.box('iron', uu + e - 0.05, vb - 0.22, uu + e + 0.05, vb + 0.25, ZP - 0.1, ZP + 0.45)
for uu in (-16.0, 2.5, 16.5):
    K.lamp(uu, brow(uu) + 1.2, h=3.6, role='iron')
WF = (-26.0, brow(-26.0) + 3.0)                                        # General Wolfe on his pedestal, looking out over the park
K.box('stone', WF[0] - 1.2, WF[1] - 1.2, WF[0] + 1.2, WF[1] + 1.2, ZP - 0.2, ZP + 0.6)
K.box('stone', WF[0] - 0.85, WF[1] - 0.85, WF[0] + 0.85, WF[1] + 0.85, ZP + 0.6, ZP + 3.4)
K.box('stone', WF[0] - 1.0, WF[1] - 1.0, WF[0] + 1.0, WF[1] + 1.0, ZP + 3.4, ZP + 3.7)
tile_lathe('gwWolfe', M['gwBronze'], [(0.55, 0.0), (0.6, 0.4), (0.38, 1.0), (0.34, 1.7), (0.45, 2.1), (0.2, 2.35), (0.0, 2.4)], WF[0], WF[1], ZP + 3.7, segs=16)
K.blob('bronze', WF[0], WF[1], ZP + 6.35, 0.26, 1.1)

# ------------------------------------------------------------------ the ground under it all kept clear of trees and grass
for (u0, u1, v0, v1) in ((FW0, FW1, TV, FV1), MB, GE, AP, SB):
    cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
    x, y = PL.xy(cu, cv)
    land.occupy(x, y, 0.5 * math.hypot(u1 - u0, v1 - v0) * S + 0.02)

# ------------------------------------------------------------------ visitors: on the terrace, astride the meridian, in the courtyard, on the paths
SPOTS = []
for _ in range(16):
    uu = rng.uniform(-26.0, 28.0)
    SPOTS.append((uu, rng.uniform(brow(uu) + 1.0, CW - 0.8), ZP))
for vv in (-7.5, -3.0, 1.0, 5.5):
    SPOTS.append((rng.uniform(-0.3, 0.3), vv, ZP))
for _ in range(6):
    SPOTS.append((rng.uniform(-8.5, 8.5), rng.uniform(-9.0, 10.0), ZP))
for pts in PATHS:
    for (au, av), (bu, bv) in zip(pts[1:], pts[2:]):
        t = rng.uniform(0.2, 0.8)
        uu, vv = au + (bu - au) * t, av + (bv - av) * t
        SPOTS.append((uu, vv, land.z(*PL.xy(uu, vv)) / S))
K.people(SPOTS, PL.people_scale(1.5), seed=1884)

roles = {'brick': M['gwBrick'], 'brickS': M['gwBrickS'], 'stone': M['gwStone'], 'lead': M['gwLead'], 'slate': M['gwSlate'], 'iron': M['gwIron'],
         'glass': M['gwGlass'], 'sash': M['gwSash'], 'door': M['gwDoor'], 'gilt': M['gwGilt'], 'brass': M['gwBrass'], 'bronze': M['gwBronze'],
         'bench': M['gwBench']}
K.build(roles)

# ------------------------------------------------------------------ the park: old chestnuts in groups on the escarpment, woods round the hilltop, grass in drifts
GREENS = ('#4c7a35', '#58873c', '#43702f')
for k, (cu, cv, rr) in enumerate(((-25.0, -29.0, 8.0), (27.0, -27.0, 7.0), (-2.0, -38.0, 4.5), (-36.0, -12.0, 6.5), (37.0, -8.0, 6.0),
                                  (-38.0, 14.0, 7.0), (36.0, 16.0, 7.5), (-22.0, 30.0, 9.0), (12.0, 34.0, 9.0), (30.0, 30.0, 6.0))):
    x, y = PL.xy(cu, cv)
    wood(land, (x, y, rr * S), kind='broadleaf', size=0.05 if cv < 0 else 0.045, density=1.0, cap=24, seed=1700 + k, colours=GREENS, edge=0.4,
         gaps=0.2, trunks=True)


def lawn(x, y):
    u, v = loc(x, y)
    if v < brow(u) - 1.0 or v > 24.0 or abs(u) > 32.0:
        return 0.3 if nz(x, y, 7.0, 3.1) > -0.15 else -1.0
    return -1.0


grass_drifts(land, lawn, size=0.022, density=1.3, cap=900, seed=1701, colours=('#6f9a46', '#7ea551', '#5e8a3c'))
render('greenwich')
