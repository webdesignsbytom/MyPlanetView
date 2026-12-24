# Horezu Monastery in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: Constantin
# Brâncoveanu's foundation of 1690 to 1693, the model of the Brâncovenesc style. The church of St Constantine
# and St Helena in the middle of its court: whitewashed, its open porch at the front on carved stone columns
# under trefoil arches with a stone balustrade between them, the porch's walls and the band under the eaves
# painted in soft fresco colours, the cable moulding belting the church between its two tiers of blind
# arches, the triconch with its polygonal apses, the tall octagonal drum tower over the naos with its arched
# windows and faceted roof, all under grey metal. Round the court the monks' ranges: arcaded ground floors,
# wooden galleries above, a projecting wooden foisor, shingle roofs with their ridges; the Dionisie
# Balasache bell tower on the court's side; the low outer walls and the gate; lawns with drifts and flower
# patches, groups of trees, the wooded hills behind; people.
# Laid out with x across the picture and y away from it, then turned to the camera.
# Run: blender -b --factory-startup -P horezu.py -- horezu-1024.png 1024 horezu.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts, RIM_IN
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(436)
PL = Plan(0.0437, origin=(-2.0, 0.0))
S = PL.S
M['hzRender'] = cavity(material('hzRender', '#f0ebe1', 0.85, vary='#e7e1d5', vary_scale=10, bump=0.05, bump_scale=220), 0.02, 0.45)
M['hzTrim'] = cavity(material('hzTrim', '#e2d9c7', 0.7, vary='#d8cebb', vary_scale=14, bump=0.06, bump_scale=200), 0.02, 0.45)
M['hzPanel'] = material('hzPanel', '#d6cfc1', 0.9, vary='#cec6b7', vary_scale=14)
M['hzStone'] = cavity(material('hzStone', '#d9cfbc', 0.6, vary='#cfc4b0', vary_scale=20, bump=0.2, bump_scale=300), 0.02, 0.5)
M['hzMetal'] = material('hzMetal', '#5a6066', 0.45, vary='#50565c', vary_scale=10, metallic=0.4)
M['hzMetalY'] = banded(material('hzMetalY', '#5a6066', 0.45, vary='#50565c', vary_scale=10, metallic=0.4), 'Y', 1.0 / (0.5 * S), strength=0.3)


def coursed(mat, period, strength=0.4, gap=0.3):
    """Shingle courses on a roof: bands up the slope (`period` the rise of one course in the tile's
    units), each course's lower edge a dark line pressed in."""
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    coord = n.new('ShaderNodeTexCoord')
    wave = n.new('ShaderNodeTexWave')
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'Z'
    wave.wave_profile = 'SAW'
    wave.inputs['Scale'].default_value = math.pi / 10.0 / period
    l.new(coord.outputs['Object'], wave.inputs['Vector'])
    edge = n.new('ShaderNodeMath')
    edge.operation = 'LESS_THAN'
    edge.inputs[1].default_value = 0.14
    l.new(wave.outputs['Fac'], edge.inputs[0])
    dark = n.new('ShaderNodeMath')
    dark.operation = 'MULTIPLY'
    dark.inputs[1].default_value = gap
    l.new(edge.outputs['Value'], dark.inputs[0])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs['B'].default_value = (0.0, 0.0, 0.0, 1.0)
    l.new(bsdf.inputs['Base Color'].links[0].from_socket, mix.inputs['A'])
    l.new(dark.outputs['Value'], mix.inputs['Factor'])
    l.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    bnode = n.new('ShaderNodeBump')
    bnode.inputs['Strength'].default_value = strength
    bnode.inputs['Distance'].default_value = 0.002
    l.new(wave.outputs['Fac'], bnode.inputs['Height'])
    l.new(bsdf.inputs['Normal'].links[0].from_socket, bnode.inputs['Normal'])
    l.new(bnode.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


M['hzShingle'] = coursed(material('hzShingle', '#7c6c5a', 0.88, vary='#685a4a', vary_scale=9, bump=0.3, bump_scale=260), 0.55 * S, strength=0.4, gap=0.3)
M['hzRidge'] = material('hzRidge', '#55493e', 0.85, vary='#4d4238', vary_scale=20)
M['hzWood'] = material('hzWood', '#5f4330', 0.75, vary='#553b2a', vary_scale=30)
M['hzWood2'] = material('hzWood2', '#8a6747', 0.75, vary='#7d5c3f', vary_scale=30)
M['hzCable'] = material('hzCable', '#e4dbc9', 0.7, vary='#d9cfbb', vary_scale=14)
FRESCO = ['#b5915a', '#7b8fa2', '#9c7667', '#90977a']
for k, c in enumerate(FRESCO):
    M[f'hzFresco{k}'] = material(f'hzFresco{k}', c, 0.9, vary=c, vary_scale=8, bump=0.05, bump_scale=200)
M['hzPath'] = material('hzPath', '#d6ccb6', 0.95, vary='#cabfa7', vary_scale=60, bump=0.2, bump_scale=500)
M['hzPave'] = material('hzPave', '#cfc6b4', 0.9, vary='#c4baa6', vary_scale=40, bump=0.2, bump_scale=400)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


def rim_blend(xm, ym):
    return sst(27.0, 33.6, math.hypot(xm - PL.ox, ym - PL.oy))


def ground_m(xm, ym):
    u, v = xm - PL.ox, ym - PL.oy
    hills = 7.0 * sst(18.0, 26.0, v) + 3.5 * sst(24.0, 29.5, abs(u)) * sst(-9.0, 9.0, v)    # the back rise starts under the north range
    rough = 0.4 * sst(22.5, 28.5, max(v, abs(u) - 2.0)) * mnoise.noise(Vector((xm * 0.1, ym * 0.1, 1.3)))
    return (hills + rough) * (1.0 - rim_blend(xm, ym))


# ------------------------------------------------------------------ the plan
CX, HW, H = 0.0, 6.0, 10.0                            # the church: its axis, half width, walls
PY0, PD = -15.0, 4.8                                  # the porch's front and depth
PY1 = PY0 + PD                                        # the church's front wall, inside the porch
NY1 = 6.0                                             # the altar end
TYC = 0.0                                             # the naos: the side apses and the tower over it
GD, H1, H2 = 2.4, 4.2, 8.0                            # the ranges: the gallery's depth, the floor, the eaves
LX0, LX1, LY0, LY1 = -24.0, -16.0, -16.0, 13.0       # the west range, its gallery facing +x
BX0, BX1, BY0, BY1 = -24.0, 20.0, 13.0, 21.0         # the north range, its gallery facing -y
WY = -21.0                                            # the front wall
WX = 20.3                                             # the east wall
TX0, TX1, TY0, TY1 = 15.0, 20.5, -3.5, 2.0           # the Dionisie Balasache bell tower


class Court(Land):
    def pick(self, z, nzv, x, y):
        xm, ym = to_m(x, y)
        if math.hypot(x, y) < RIM_IN:
            if abs(xm - CX) < 1.6 and WY - 6.0 < ym < PY0:
                return IPATH
            if PY0 - 1.2 < ym < PY1 and abs(xm - CX) < HW + 0.6:
                return IPAVE
            if LX1 - 0.3 < xm < LX1 + 1.4 and LY0 < ym < LY1 or BY0 - 1.4 < ym < BY0 + 0.3 and LX1 < xm < BX1:
                return IPAVE                          # the paving along the galleries
            if abs(ym - PY0 - 1.5) < 1.1 and LX1 < xm < CX - HW:
                return IPATH
        return Land.pick(self, z, nzv, x, y)


land = Court(base=lambda x, y: ground_m(*to_m(x, y)) * S, grass=('#78a246', '#84ab4f'), earth='#6f8f40', cut='#6d5a44')
IPATH = land.mat(M['hzPath'])
IPAVE = land.mat(M['hzPave'])
land.build()
K = Kit(PL)


def hz(xm, ym):
    return land.z(*PL.xy(xm, ym)) / S


def trefoil(w, z0):
    """A trefoil arch's intrados from its right springing to its left, at z0: two side lobes and a taller middle one."""
    r1, r2, hc = w * 0.22, w * 0.3, w * 0.22
    right = [(w / 2 - r1 + r1 * math.cos(math.radians(a)), z0 + r1 * math.sin(math.radians(a))) for a in range(0, 111, 22)]
    mid = [(r2 * math.cos(math.radians(a)), z0 + hc + r2 * math.sin(math.radians(a))) for a in range(20, 161, 20)]
    left = [(-u, z) for u, z in reversed(right)]
    return right + mid + left


def trefoil_band(w, zs, za):
    """The wall over one bay: its outline from the springing to za, the trefoil cut out of it."""
    return [(-w / 2, zs), (-w / 2, za), (w / 2, za), (w / 2, zs)] + trefoil(w - 0.5, zs)


def beads(points, z, step=0.5, r=0.26):
    """The cable moulding: a rope of beads along a run of points."""
    for (xa, ya), (xb, yb) in zip(points, points[1:]):
        n = max(1, int(math.hypot(xb - xa, yb - ya) / step))
        for k in range(n):
            t = k / n
            K.blob('cable', xa + (xb - xa) * t, ya + (yb - ya) * t, z, r, 0.8)


def frieze(x0, y0, x1, y1, z, h, nx, ny, w=1.0, gap=0.45, shape='round', seed=0):
    """A painted frieze on a wall face: panels in soft fresco colours."""
    fr = random.Random(seed)
    length = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(length / (w + gap)))
    for k in range(n):
        t = (k + 0.5) / n
        K.opening(f'fresco{fr.randrange(4)}', x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z, w, h, nx, ny, shape, 0.1)


# ------------------------------------------------------------------ the church: walls, plinth, blind arcades, frescoes, cable
CHURCH = rect(CX - HW, PY0, CX + HW, NY1)
K.box('render', CX - HW, PY1, CX + HW, NY1, -0.3, H)
K.plinth('trim', rect(CX - HW, PY1, CX + HW, NY1), h=0.8, out=0.25)
K.cornice('trim', CHURCH, H, out=0.55, h=0.7)
for sx in (-1.0, 1.0):
    x = CX + sx * HW
    for y in (-8.4, -5.6, 4.9):
        K.opening('panel', x, y, 1.0, 1.75, 4.0, sx, 0.0, 'round', 0.14)
        K.relief('trim', x, y, sx, 0.0, -0.1, 0.12, [(u, 1.0 + zz) for u, zz in Kit.arch_band(2.15, 4.2, 1.75, 4.0, 'round')])
        K.opening('panel', x, y, 6.3, 1.75, 2.2, sx, 0.0, 'round', 0.14)
        K.relief('trim', x, y, sx, 0.0, -0.1, 0.12, [(u, 6.3 + zz) for u, zz in Kit.arch_band(2.15, 2.35, 1.75, 2.2, 'round')])
        K.opening(f'fresco{int(y) % 4}', x, y, 6.6, 1.0, 1.0, sx, 0.0, 'round', 0.18)          # a painted medallion in each upper arch
        K.opening('dark', x, y, 2.0, 0.55, 1.7, sx, 0.0, 'round', 0.3)
    frieze(x, PY1 + 0.6, x, -3.6, H - 1.35, 0.7, sx, 0.0, w=1.2, gap=0.35, shape='rect', seed=int(10 + sx))
    frieze(x, 3.8, x, NY1 - 0.2, H - 1.35, 0.7, sx, 0.0, w=1.2, gap=0.35, shape='rect', seed=int(20 + sx))
    frieze(x, PY0 + 0.6, x, PY1 - 0.2, H - 1.35, 0.7, sx, 0.0, w=1.2, gap=0.35, shape='rect', seed=int(30 + sx))
    K.apse(CX + sx * HW, TYC, 3.3, H - 0.5, 1.9, 90.0 - 90.0 * sx, wall='render', roof='metalY', trim='trim', recess='panel', sides=5,
           windows=(0.0,), window_w=0.55, window_h=1.9)
K.apse(CX, NY1, 4.2, H - 0.5, 2.3, 90.0, wall='render', roof='metalY', trim='trim', recess='panel', sides=5, windows=(-36.0, 0.0, 36.0),
       window_w=0.55, window_h=1.9)


def apse_corners(cx, cy, r, facing, sides=5):
    f = math.radians(facing)
    rr = r / math.cos(math.pi / 2 / sides) + 0.18
    return [(cx + rr * math.cos(f - math.pi / 2 + math.pi * k / sides), cy + rr * math.sin(f - math.pi / 2 + math.pi * k / sides)) for k in range(sides + 1)]


ZK = 5.6                                              # the cable's height
O = 0.18
RA = 3.3 / math.cos(math.pi / 10) + O
for sx in (-1.0, 1.0):
    x = CX + sx * (HW + O)
    corners = apse_corners(CX + sx * HW, TYC, 3.3, 90.0 - 90.0 * sx)
    if sx < 0:
        corners.reverse()
    beads([(x, PY0 - O), (x, TYC - RA)] + corners[1:-1] + [(x, TYC + RA), (x, NY1 + O)], ZK)
beads([(CX - HW - O, PY0 - O), (CX + HW + O, PY0 - O)], ZK)
beads(apse_corners(CX, NY1, 4.2, 90.0), ZK)
K.box('trim', CX - HW - 0.05, PY0 - 0.1, CX + HW + 0.05, NY1, ZK - 0.32, ZK + 0.32)

# ------------------------------------------------------------------ the open porch: corner piers, carved columns, trefoil arches, balustrade
ZS, ZA = 3.3, 4.9
PIER = 0.9
FB = (2 * HW - 2 * PIER) / 5                           # five bays across the front
SB = (PD - PIER) / 2                                   # two down each side
def side_box(role, inset, y0, y1, z0, z1, sx):
    """A box in the porch's side wall, from its outer face `inset` metres in."""
    a, b = CX + sx * HW, CX + sx * (HW - inset)
    K.box(role, min(a, b), y0, max(a, b), y1, z0, z1)


for sx in (-1.0, 1.0):
    side_box('render', PIER, PY0, PY0 + PIER, -0.3, ZA, sx)
    side_box('render', 0.7, PY0, PY1, ZA, H, sx)
    for k in range(2):
        K.relief('render', CX + sx * HW, PY0 + PIER + SB * (k + 0.5), sx, 0.0, -0.7, 0.0, trefoil_band(SB, ZS, ZA + 0.05))
        y0 = PY0 + PIER + SB * k + 0.25
        side_box('stone', 0.6, y0, y0 + SB - 0.5, -0.3, 0.9, sx)
    x, y = CX + sx * (HW - 0.35), PY0 + PIER + SB
    side_box('stone', 0.6, y - 0.3, y + 0.3, -0.3, 0.9, sx)
    K.colonnade(x, y, x, y, 1, 0.9, ZS - 0.9, 0.24, M['hzStone'], cap_mat=M['hzStone'], name=f'hzSideCol{int(sx)}')
K.box('render', CX - HW, PY0, CX + HW, PY0 + 0.7, ZA, H)
K.box('render', CX - HW + 0.7, PY0 + 0.7, CX + HW - 0.7, PY1, ZA - 0.05, ZA + 0.15)          # the porch's ceiling
for k in range(5):
    x = CX - HW + PIER + FB * (k + 0.5)
    K.relief('render', x, PY0 + 0.7, 0.0, -1.0, 0.0, 0.7, trefoil_band(FB, ZS, ZA + 0.05))
    if k != 2:
        K.box('stone', x - FB / 2 + 0.25, PY0 + 0.05, x + FB / 2 - 0.25, PY0 + 0.65, -0.3, 0.9)
        K.box('stone', x - FB / 2 + 0.2, PY0, x + FB / 2 - 0.2, PY0 + 0.7, 0.9, 1.05)
        for j in range(3):
            K.opening('dark', x - FB / 4 + j * FB / 4, PY0 + 0.05, 0.2, 0.22, 0.55, 0.0, -1.0, 'round', 0.08)
xs = CX - HW + PIER + FB
K.colonnade(xs, PY0 + 0.35, xs + 3 * FB, PY0 + 0.35, 4, 0.9, ZS - 0.9, 0.24, M['hzStone'], cap_mat=M['hzStone'], name='hzPorchCol')
for x in (CX - HW + PIER + FB * 2, CX - HW + PIER + FB * 3):
    K.box('stone', x - 0.3, PY0 + 0.05, x + 0.3, PY0 + 0.65, -0.3, 0.9)
frieze(CX - HW + 0.6, PY0, CX + HW - 0.6, PY0, ZA + 1.2, 2.0, 0.0, -1.0, w=0.85, gap=0.4, shape='round', seed=3)     # saints above the arches
frieze(CX - HW + 0.6, PY0, CX + HW - 0.6, PY0, H - 1.35, 0.7, 0.0, -1.0, w=1.2, gap=0.35, shape='rect', seed=4)
for sx in (-1.0, 1.0):                                 # inside the porch, the painted front wall of the church
    K.opening(f'fresco{1 if sx < 0 else 3}', CX + sx * 3.3, PY1, 0.7, 3.2, 3.6, 0.0, -1.0, 'rect', 0.1)
    K.opening('fresco0', CX + sx * 3.3, PY1, 0.85, 2.6, 0.9, 0.0, -1.0, 'rect', 0.14)
K.opening('fresco2', CX, PY1, 3.4, 2.6, 1.0, 0.0, -1.0, 'round', 0.12)
K.portal(CX, PY1, 0.0, 1.6, 2.9, 0.0, -1.0, orders=2, shape='round', frame='stone', inner='shade', door='door', step=0.2)

# ------------------------------------------------------------------ the roofs and the drum tower over the naos
K.hip('metal', CX - HW, PY0, CX + HW, NY1, H, 4.0, over=0.8)
TR = 3.0
K.box('render', CX - 3.4, TYC - 3.4, CX + 3.4, TYC + 3.4, H - 0.5, H + 4.6)
K.cornice('trim', rect(CX - 3.4, TYC - 3.4, CX + 3.4, TYC + 3.4), H + 4.6, out=0.4, h=0.55)
frieze(CX - 3.0, TYC - 3.4, CX + 3.0, TYC - 3.4, H + 3.0, 0.8, 0.0, -1.0, w=1.0, gap=0.4, shape='round', seed=6)
frieze(CX + 3.4, TYC - 3.0, CX + 3.4, TYC + 3.0, H + 3.0, 0.8, 1.0, 0.0, w=1.0, gap=0.4, shape='round', seed=7)
DRUM = [(CX + TR * math.cos(math.pi / 8 + k * math.pi / 4), TYC + TR * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
K.solid('render', DRUM, H + 4.4, H + 12.6)
K.band('trim', DRUM, H + 7.9, H + 8.3, 0.15)
K.band('trim', DRUM, H + 12.1, H + 12.6, 0.4)
beads([(CX + (TR + 0.16) * math.cos(math.pi / 8 + k * math.pi / 4), TYC + (TR + 0.16) * math.sin(math.pi / 8 + k * math.pi / 4))
       for k in range(9)], H + 8.1, step=0.45, r=0.2)
for k in range(8):
    a = k * math.pi / 4
    c, s_ = math.cos(a), math.sin(a)
    rx, ry = CX + 2.77 * c, TYC + 2.77 * s_
    K.opening('trim', rx, ry, H + 8.7, 1.15, 3.0, c, s_, 'round', 0.3)
    K.opening('dark', rx, ry, H + 8.85, 0.7, 2.65, c, s_, 'round', 0.4)
    K.opening('panel', rx, ry, H + 5.2, 1.15, 2.2, c, s_, 'round', 0.15)
    K.opening(f'fresco{k % 4}', rx, ry, H + 5.45, 0.7, 0.7, c, s_, 'round', 0.2)
K.spire(CX, TYC, H + 12.6, 3.7, 7.6, M['hzMetal'], sides=8, finial='cross', finial_mat=M['gold'], name='hzTowerSpire')


# ------------------------------------------------------------------ the ranges: arcades below, wooden galleries above, shingle roofs
def range_x(x0, x1, y0, y1, bays):
    """A range along x, its gallery on the -y side (y0 .. y0 + GD), the body behind."""
    K.box('render', x0, y0 + GD, x1, y1, -0.3, H2)
    K.plinth('trim', rect(x0, y0 + GD, x1, y1), h=0.5, out=0.15)
    bw = (x1 - x0) / bays
    for k in range(bays):
        x = x0 + bw * (k + 0.5)
        K.relief('render', x, y0 + 0.35, 0.0, -1.0, -0.35, 0.35, Kit.arch_band(bw, H1, bw - 0.6, 3.6, 'round'))
        K.opening('door' if k % 3 == 1 else 'dark', x, y0 + GD, 0.0, 1.1, 2.3 if k % 3 == 1 else 1.3, 0.0, -1.0, 'rect', 0.3)
        K.opening('dark', x, y0 + GD, H1 + 1.2, 0.9, 1.4, 0.0, -1.0, 'rect', 0.3)
    K.box('trim', x0, y0, x1, y0 + 0.7, H1, H1 + 0.4)
    K.box('wood2', x0, y0 + 0.05, x1, y0 + 0.2, H1 + 0.4, H1 + 1.35)
    K.box('wood', x0, y0, x1, y0 + 0.3, H1 + 1.3, H1 + 1.45)
    for k in range(2 * bays + 1):
        x = x0 + bw * k / 2
        K.box('wood', x - 0.13, y0 + 0.05, x + 0.13, y0 + 0.31, H1 + 0.4, H2 - 0.3)
    for k in range(2 * bays):
        for j in range(4):
            sx_ = x0 + bw * k / 2 + bw / 2 * (j + 1) / 5
            K.box('wood', sx_ - 0.04, y0 + 0.02, sx_ + 0.04, y0 + 0.08, H1 + 0.45, H1 + 1.3)
    K.box('wood', x0, y0, x1, y0 + 0.35, H2 - 0.45, H2 - 0.05)
    yc, hw = (y0 + y1) / 2, (y1 - y0) / 2
    K.prism_x('render', x0, x1, [(y0, H2 - 0.05), (y1, H2 - 0.05), (yc, H2 + 3.3)])
    K.prism_x('shingle', x0 - 0.6, x1 + 0.6, [(yc - hw - 0.9, H2 - 0.3), (yc, H2 + 3.7), (yc + hw + 0.9, H2 - 0.3), (yc + hw + 0.9, H2 - 0.55),
                                              (yc, H2 + 3.4), (yc - hw - 0.9, H2 - 0.55)])
    K.prism_x('ridge', x0 - 0.6, x1 + 0.6, [(yc - 0.35, H2 + 3.55), (yc + 0.35, H2 + 3.55), (yc, H2 + 3.95)])
    K.box('render', x1 - 0.6, y0, x1, y0 + GD, -0.3, H2)


def range_y(y0, y1, x0, x1, bays):
    """A range along y, its gallery on the +x side (x1 - GD .. x1), the body behind."""
    K.box('render', x0, y0, x1 - GD, y1, -0.3, H2)
    K.plinth('trim', rect(x0, y0, x1 - GD, y1), h=0.5, out=0.15)
    bw = (y1 - y0) / bays
    for k in range(bays):
        y = y0 + bw * (k + 0.5)
        K.relief('render', x1 - 0.35, y, 1.0, 0.0, -0.35, 0.35, Kit.arch_band(bw, H1, bw - 0.6, 3.6, 'round'))
        K.opening('door' if k % 3 == 1 else 'dark', x1 - GD, y, 0.0, 1.1, 2.3 if k % 3 == 1 else 1.3, 1.0, 0.0, 'rect', 0.3)
        K.opening('dark', x1 - GD, y, H1 + 1.2, 0.9, 1.4, 1.0, 0.0, 'rect', 0.3)
    K.box('trim', x1 - 0.7, y0, x1, y1, H1, H1 + 0.4)
    K.box('wood2', x1 - 0.2, y0, x1 - 0.05, y1, H1 + 0.4, H1 + 1.35)
    K.box('wood', x1 - 0.3, y0, x1, y1, H1 + 1.3, H1 + 1.45)
    for k in range(2 * bays + 1):
        y = y0 + bw * k / 2
        K.box('wood', x1 - 0.31, y - 0.13, x1 - 0.05, y + 0.13, H1 + 0.4, H2 - 0.3)
    for k in range(2 * bays):
        for j in range(4):
            sy_ = y0 + bw * k / 2 + bw / 2 * (j + 1) / 5
            K.box('wood', x1 - 0.08, sy_ - 0.04, x1 - 0.02, sy_ + 0.04, H1 + 0.45, H1 + 1.3)
    K.box('wood', x1 - 0.35, y0, x1, y1, H2 - 0.45, H2 - 0.05)
    xc, hw = (x0 + x1) / 2, (x1 - x0) / 2
    K.prism_y('render', y0, y1, [(x0, H2 - 0.05), (x1, H2 - 0.05), (xc, H2 + 3.3)])
    K.prism_y('shingle', y0 - 0.6, y1 + 0.6, [(xc - hw - 0.9, H2 - 0.3), (xc, H2 + 3.7), (xc + hw + 0.9, H2 - 0.3), (xc + hw + 0.9, H2 - 0.55),
                                              (xc, H2 + 3.4), (xc - hw - 0.9, H2 - 0.55)])
    K.prism_y('ridge', y0 - 0.6, y1 + 0.6, [(xc - 0.35, H2 + 3.55), (xc + 0.35, H2 + 3.55), (xc, H2 + 3.95)])
    K.box('render', x1 - GD, y0, x1, y0 + 0.6, -0.3, H2)


range_x(BX0, BX1, BY0, BY1, 14)
range_y(LY0, LY1 - 0.01, LX0, LX1, 9)
for x, y in ((-12.0, 19.2), (3.0, 19.2), (14.0, 19.2), (-21.5, 2.0)):                # chimneys on the back slopes
    K.box('render', x - 0.45, y - 0.45, x + 0.45, y + 0.45, H2 + 1.0, H2 + 4.4)
    K.box('ridge', x - 0.6, y - 0.6, x + 0.6, y + 0.6, H2 + 4.4, H2 + 4.65)

# the foisor: a wooden loggia standing out from the north range on a stone arcade, under its own roof
FX0, FX1, FY0 = 9.0, 14.0, BY0 - 2.8
K.box('render', FX0, FY0, FX0 + 0.6, BY0, -0.3, H1)
K.box('render', FX1 - 0.6, FY0, FX1, BY0, -0.3, H1)
K.relief('render', (FX0 + FX1) / 2, FY0 + 0.6, 0.0, -1.0, 0.0, 0.6, Kit.arch_band(FX1 - FX0, H1, FX1 - FX0 - 1.2, 3.6, 'round'))
K.box('trim', FX0, FY0, FX1, BY0, H1, H1 + 0.4)
K.box('wood2', FX0 + 0.05, FY0 + 0.05, FX1 - 0.05, FY0 + 0.2, H1 + 0.4, H1 + 1.35)
for x in (FX0 + 0.2, (FX0 + FX1) / 2, FX1 - 0.2):
    K.box('wood', x - 0.14, FY0 + 0.05, x + 0.14, FY0 + 0.33, H1 + 0.4, H2 + 0.6)
for x in (FX0 + 0.2, FX1 - 0.2):
    K.box('wood', x - 0.14, FY0 + 1.16, x + 0.14, FY0 + 1.44, H1 + 0.4, H2 + 0.6)
K.box('wood', FX0, FY0, FX1, FY0 + 0.35, H2 + 0.2, H2 + 0.6)
K.hip('shingle', FX0, FY0, FX1, BY0 + 1.5, H2 + 0.6, 3.0, over=0.7)

# ------------------------------------------------------------------ the Dionisie Balasache bell tower
TCX, TCY = (TX0 + TX1) / 2, (TY0 + TY1) / 2
TO = rect(TX0, TY0, TX1, TY1)
K.box('render', TX0, TY0, TX1, TY1, -0.3, 17.0)
K.plinth('trim', TO, h=0.7, out=0.2)
for z in (6.0, 11.6):
    K.string_course('trim', TO, z, out=0.22, h=0.35)
beads([(TX0 - 0.15, TY0 - 0.15), (TX1 + 0.15, TY0 - 0.15), (TX1 + 0.15, TY1 + 0.15)], 6.0, step=0.45, r=0.2)
K.cornice('trim', TO, 17.0, out=0.5, h=0.6)
for (x, y), (nx, ny) in (((TX0, TCY), (-1.0, 0.0)), ((TX1, TCY), (1.0, 0.0))):
    K.opening('trim', x, y, 0.0, 3.0, 4.6, nx, ny, 'round', 0.35)
    K.opening('dark', x, y, 0.0, 2.4, 4.3, nx, ny, 'round', 0.45)
for (x, y), (nx, ny) in (((TCX, TY0), (0.0, -1.0)), ((TX1, TCY), (1.0, 0.0)), ((TX0, TCY), (-1.0, 0.0)), ((TCX, TY1), (0.0, 1.0))):
    K.opening('panel', x, y, 7.0, 1.6, 3.6, nx, ny, 'round', 0.15)
    K.opening('dark', x, y, 7.9, 0.6, 1.8, nx, ny, 'round', 0.3)
    K.opening('trim', x, y, 12.4, 2.4, 3.9, nx, ny, 'round', 0.3)
    K.opening('dark', x, y, 12.55, 1.9, 3.6, nx, ny, 'round', 0.45)
frieze(TX0 + 0.4, TY0, TX1 - 0.4, TY0, 16.0, 0.5, 0.0, -1.0, w=0.8, gap=0.3, shape='rect', seed=9)
frieze(TX1, TY0 + 0.4, TX1, TY1 - 0.4, 16.0, 0.5, 1.0, 0.0, w=0.8, gap=0.3, shape='rect', seed=10)
K.hip('shingle', TX0, TY0, TX1, TY1, 17.0, 5.2, over=0.6)
K.spire(TCX, TCY, 22.1, 0.06, 1.3, M['gold'], sides=4, finial='cross', finial_mat=M['gold'], name='hzBellCross')


# ------------------------------------------------------------------ the low outer walls under shingle copings, and the gate
def wall_x(x0, x1, y):
    K.box('render', x0, y - 0.3, x1, y + 0.3, -0.3, 2.1)
    K.prism_x('shingle', x0 - 0.2, x1 + 0.2, [(y - 0.55, 2.05), (y + 0.55, 2.05), (y, 2.6)])


def wall_y(y0, y1, x):
    K.box('render', x - 0.3, y0, x + 0.3, y1, -0.3, 2.1)
    K.prism_y('shingle', y0 - 0.2, y1 + 0.2, [(x - 0.55, 2.05), (x + 0.55, 2.05), (x, 2.6)])


wall_x(LX0, CX - 1.9, WY)
wall_x(CX + 1.9, WX + 0.3, WY)
wall_y(WY + 0.3, LY0, LX0 + 0.3)
wall_y(WY + 0.3, TY0, WX)
wall_y(TY1, BY0 + 0.6, WX)
for sx in (-1.0, 1.0):
    K.box('render', CX + sx * 1.9 - 0.4, WY - 0.45, CX + sx * 1.9 + 0.4, WY + 0.45, -0.3, 2.9)
    K.hip('shingle', CX + sx * 1.9 - 0.4, WY - 0.45, CX + sx * 1.9 + 0.4, WY + 0.45, 2.9, 0.6, over=0.15)

# ------------------------------------------------------------------ tree groups, the wooded hills, lawns with drifts and flowers, people
BUILT = [(CX - HW - 1.0, PY0 - 2.0, CX + HW + 1.0, NY1 + 5.5), (CX - HW - 4.5, TYC - 4.5, CX + HW + 4.5, TYC + 4.5), (LX0 - 1.0, LY0 - 1.0, LX1 + 2.0, LY1), (BX0 - 1.0, FY0 - 1.0, BX1 + 1.0, BY1 + 1.5),
         (TX0 - 1.5, TY0 - 1.5, TX1 + 1.0, TY1 + 1.5), (LX0 - 1.0, WY - 1.2, WX + 1.0, WY + 1.2), (WX - 1.0, WY, WX + 1.0, BY0),
         (CX - 2.2, WY - 7.0, CX + 2.2, PY0)]


def keep_clear(x, y, r):
    xm, ym = to_m(x, y)
    m = r / S + 0.5
    return any(p - m < xm < q + m and s_ - m < ym < t_ + m for p, s_, q, t_ in BUILT)


LEAF = ('#4f7d36', '#5e8c3e', '#456f30')
OX = PL.ox
for (gx, gy, gr), seed in (((OX - 16.0, 25.0, 6.0), 51), ((OX - 3.0, 26.5, 6.5), 52), ((OX + 10.0, 25.5, 6.0), 53), ((OX + 21.0, 20.0, 5.0), 54),
                           ((OX - 26.0, 14.0, 5.5), 59), ((OX + 26.0, 9.0, 5.5), 60)):           # the wooded hills behind and at the sides
    cx, cy = PL.xy(gx, gy)
    wood(land, area=(cx, cy, gr * S), kind='mixed', size=0.085, density=3.0, cap=90, seed=seed, gaps=0.04, edge=0.12, avoid=keep_clear)
for (gx, gy, gr), seed in (((OX + 26.0, -8.0, 4.5), 55), ((OX - 27.0, -10.0, 4.5), 56), ((OX + 13.0, -25.0, 4.0), 57), ((14.5, -13.5, 2.6), 58),
                           ((OX - 14.0, -25.0, 3.2), 66)):                                        # broadleaf groups on the lawns
    cx, cy = PL.xy(gx, gy)
    wood(land, area=(cx, cy, gr * S), kind='broadleaf', size=0.075, density=2.4, cap=60, seed=seed, gaps=0.05, edge=0.12, colours=LEAF,
         avoid=keep_clear)
for (gx, gy, gr), seed, cols in (((-10.5, -9.0, 2.4), 61, ('#f1ede0', '#e6cf5a', '#9b86c4')), ((11.0, 7.5, 2.2), 62, ('#f1ede0', '#e2c24f', '#8f7cc0')),
                                 ((-6.5, -25.5, 2.6), 64, ('#f1ede0', '#e6cf5a', '#9b86c4'))):     # flower drifts, few and dense
    cx, cy = PL.xy(gx, gy)
    grass_drifts(land, area=(cx, cy, gr * S), size=0.013, density=12.0, cap=300, seed=seed, colours=cols, avoid=keep_clear)
grass_drifts(land, area=None, size=0.022, density=2.8, cap=800, seed=65, colours=('#6a9440', '#7da64a', '#5e8536'), avoid=keep_clear)
spots = [(CX - 0.6, -18.0), (CX + 0.8, -20.5), (CX - 1.0, -25.0), (CX + 2.6, -13.2), (CX - 2.8, -12.6), (-14.4, -6.0), (-14.6, 4.0), (-5.0, 11.8),
         (6.0, 11.6), (13.5, -9.0), (8.0, -18.0), (-9.0, -18.5), (14.0, 4.5)]
K.people(spots, PL.people_scale(exaggerate=1.5), seed=436)

K.build(dict({'render': M['hzRender'], 'trim': M['hzTrim'], 'panel': M['hzPanel'], 'stone': M['hzStone'], 'metal': M['hzMetal'],
              'metalY': M['hzMetalY'], 'shingle': M['hzShingle'], 'ridge': M['hzRidge'], 'wood': M['hzWood'], 'wood2': M['hzWood2'],
              'cable': M['hzCable'], 'recess': M['hzPanel'], 'glass': M['window'], 'dark': M['shadow'], 'shade': M['shadow'],
              'door': M['door'], 'iron': M['iron']}, **{f'fresco{k}': M[f'hzFresco{k}'] for k in range(4)}))

R = Matrix.Rotation(math.radians(-44.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('horezu')
