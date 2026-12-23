# Skogskyrkogården, Stockholm's Woodland Cemetery (Asplund and Lewerentz), in the high-quality look (hq.py,
# parts.py), laid out in metres: the Woodland Crematorium filling the middle, the Chapel of the Holy Cross
# behind its open loggia, a flat white roof on a grid of slender square pillars, open to the sky over the
# impluvium pool, the chapel's bronze doors behind and its low hipped metal roof above; beside it the
# smaller chapels of Faith and Hope behind their walled forecourts and the crematorium's low wing, white
# render with flat roofs and copings. The Way of the Cross, paved in granite slabs, running up to the
# forecourt beside its rubble-granite wall; the great dark granite cross on its rise beside the loggia;
# the Meditation Grove at the back on the left, a mound with steps up its face to the square of elms on
# top, the lily pond at its foot. Round the front and right edges and behind, the pine wood with its
# headstones in loose rows under the trees and on the open slope by the path; visitors on the walks.
# Run: blender -b --factory-startup -P skogskyrkogarden.py -- skogskyrkogarden-1024.png 1024 skogskyrkogarden.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1940)
PL = Plan(0.054, origin=(0.0, 0.0))
S = PL.S


def metal(name, base, vary):
    """Sheet metal roofing, its standing seams running down each slope: spaced along x on the slopes
    facing +-y, along y on the slopes facing +-x."""
    mat = material(name, base, 0.45, vary=vary, vary_scale=9, metallic=0.4)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    tc = n.new('ShaderNodeTexCoord')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Normal'], sep.inputs[0])

    def op(kind, *args):
        nd = n.new('ShaderNodeMath')
        nd.operation = kind
        for k, v in enumerate(args):
            if isinstance(v, float):
                nd.inputs[k].default_value = v
            else:
                l.new(v, nd.inputs[k])
        return nd.outputs[0]
    faces_y = op('GREATER_THAN', op('ABSOLUTE', sep.outputs['Y']), op('ABSOLUTE', sep.outputs['X']))
    seams = []
    for axis in ('X', 'Y'):
        wave = n.new('ShaderNodeTexWave')
        wave.wave_type = 'BANDS'
        wave.bands_direction = axis
        wave.inputs['Scale'].default_value = 2 * math.pi / (20.0 * 0.8 * S)
        l.new(tc.outputs['Object'], wave.inputs['Vector'])
        seams.append(op('POWER', wave.outputs['Fac'], 4.0))
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.6
    l.new(op('ADD', seams[1], op('MULTIPLY', faces_y, op('SUBTRACT', seams[0], seams[1]))), bump.inputs['Height'])
    l.new(bump.outputs['Normal'], n['Principled BSDF'].inputs['Normal'])
    return mat


M['skMetal'] = metal('skMetal', '#7f8783', '#77807b')
M['skLawn'] = material('skLawn', '#7aa24a', 0.9, vary='#88ad55', vary_scale=9, bump=0.3, bump_scale=220)
M['skNeedle'] = material('skNeedle', '#6b7444', 0.95, vary='#5d683b', vary_scale=14, bump=0.35, bump_scale=200)
M['skPath'] = ashlar('skPath', '#a29c92', '#ccc7be', '#979188', 1.4, 0.9, S)
M['skEarth'] = material('skEarth', '#6f6048', 0.95)
M['skRender'] = material('skRender', '#eeeae1', 0.8, vary='#e5e0d5', vary_scale=7, bump=0.1, bump_scale=160)
M['skPillar'] = material('skPillar', '#f3f0e9', 0.55)
M['skGranite'] = material('skGranite', '#46443f', 0.6, vary='#3a3935', vary_scale=60, bump=0.15, bump_scale=300)
M['skWall'] = rubble('skWall', '#8e877c', '#bdb7ac', 0.5, 0.34, S, vary='#7a746a', joint=0.06)
M['skBronze'] = material('skBronze', '#5c4a35', 0.45, metallic=0.6)
M['skGlass'] = material('skGlass', '#2f383b', 0.12, coat=0.6)
M['skRoof'] = material('skRoof', '#8f908c', 0.7, vary='#868783', vary_scale=10)
M['skWater'] = material('skWater', '#355f68', 0.06, vary='#3f6d77', vary_scale=4, bump=0.05, bump_scale=40, coat=0.8)
M['skPine'] = material('skPine', '#3c5a2f', 0.85, vary='#486937', vary_scale=14)
M['skElm'] = material('skElm', '#537d38', 0.85, vary='#61893f', vary_scale=14)
M['skBark'] = material('skBark', '#6f5f4f', 0.9, vary='#81705d', vary_scale=40)
STONES = {'stoneA': '#94938e', 'stoneB': '#74736e', 'stoneC': '#a9a69e', 'stoneD': '#5f5e5a'}   # headstones, a few greys of granite
for key, col in STONES.items():
    M['sk' + key] = material('sk' + key, col, 0.55, vary='#85847f', vary_scale=90, bump=0.12, bump_scale=400)
for nd in M['skPath'].node_tree.nodes:            # big granite slabs, the joints only just pressed in
    if nd.bl_idname == 'ShaderNodeBump':
        nd.inputs['Strength'].default_value = 0.2


# ------------------------------------------------------------------ the ground: the slope up to the crematorium, the cross's rise, the mound, the pond
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


ZB = 2.4                                          # the plateau the crematorium stands on
CRX, CRY = -13.5, -10.5                           # the cross
MX, MY, MR0, MR1, MH = -18.0, 6.5, 2.2, 5.0, 3.6  # the Meditation Grove's mound: its top, its foot, its height
PDX, PDY, PDA, PDB = -14.0, -2.6, 2.7, 1.4        # the lily pond
P0, P1 = (-10.0, -32.0), (-6.0, -9.5)             # the Way of the Cross


def base(X, Y):
    return ZB * smooth((Y + 20.0) / 10.0) + 0.8 * math.exp(-((X - CRX) ** 2 + (Y - CRY) ** 2) / 32.0)


def in_pond(X, Y):
    return ((X - PDX) / PDA) ** 2 + ((Y - PDY) / PDB) ** 2 < 1.0


def H(X, Y):
    h = base(X, Y)
    r = math.hypot(X - MX, Y - MY)
    if r < MR1:
        h += MH * (1.0 - smooth((r - MR0) / (MR1 - MR0)))
    if in_pond(X, Y):
        h -= 0.6
    return h


def path_dist(X, Y):
    (ax, ay), (bx, by) = P0, P1
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(X - ax - t * dx, Y - ay - t * dy)


def woods(X, Y):
    """The pine wood: round the front and right edges and behind the crematorium."""
    return (Y < -15.0 + 1.5 * math.sin(X / 3.1) and X > 15.0) or X > 20.5 + 1.2 * math.sin(Y / 2.9) or Y > 19.0 + 1.2 * math.sin(X / 3.3) \
        or (X > 15.0 and Y < -11.0) or (X < -21.0 and Y < 0.5 + 1.2 * math.sin(Y / 2.5))


def graves_lawn(X, Y):
    """The open slope by the path and in front of the cross, headstones in rows on the grass."""
    return Y < -14.5 + 1.0 * math.sin(X / 2.7) and X <= 15.0


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if in_pond(X, Y):
        return 3
    if path_dist(X, Y) < 2.0 or (-9.0 < X < 17.0 and -10.5 < Y < -7.5):
        return 2
    if woods(X, Y):
        return 1
    return 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['skLawn'], M['skNeedle'], M['skPath'], M['skEarth']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
K.solid('water', [(PDX + PDA * 0.97 * math.cos(2 * math.pi * j / 48), PDY + PDB * 0.97 * math.sin(2 * math.pi * j / 48)) for j in range(48)], ZB - 0.7, ZB - 0.12)

# ------------------------------------------------------------------ the Way of the Cross's wall, the cross
ux, uy = P1[0] - P0[0], P1[1] - P0[1]
L = math.hypot(ux, uy)
ux, uy = ux / L, uy / L
nx, ny = uy, -ux                                  # the path's right-hand side
for k in range(9):
    s0, s1 = 7.0 + 1.43 * k, 7.0 + 1.43 * (k + 1)
    cx, cy = P0[0] + ux * (s0 + s1) / 2 + nx * 3.0, P0[1] + uy * (s0 + s1) / 2 + ny * 3.0
    g = H(cx, cy)
    K.turned_box('wall', cx, cy, 1.43, 0.8, g - 0.5, g + 2.1, math.atan2(uy, ux))
    K.turned_box('granite', cx, cy, 1.43, 0.95, g + 2.1, g + 2.3, math.atan2(uy, ux))

g = H(CRX, CRY)
K.box('granite', CRX - 0.45, CRY - 0.35, CRX + 0.45, CRY + 0.35, g - 0.5, g + 11.0)
K.box('granite', CRX - 2.7, CRY - 0.3, CRX + 2.7, CRY + 0.3, g + 7.6, g + 8.5)

# ------------------------------------------------------------------ the forecourt, the loggia and the Chapel of the Holy Cross
LX0, LX1, LY0, LY1, LH = -8.0, 16.0, -8.0, 5.0, 7.6
K.box('path', LX0 - 0.6, LY0 - 0.6, LX1 + 0.6, LY1, ZB - 0.6, ZB + 0.3)
K.box('path', LX0 - 0.6, LY0 - 1.4, LX1 + 0.6, LY0 - 0.6, ZB - 0.6, ZB + 0.15)        # the step up to it
PX = [LX0 + 0.6 + (LX1 - LX0 - 1.2) * k / 8 for k in range(9)]
pillars = [(x, LY0 + 0.6) for x in PX] + [(x, LY0 + 6.6) for x in PX if not 0.0 < x < 8.0] + [(x, LY1 - 0.6) for x in PX if not -5.0 < x < 13.0]
for x, y in pillars:                              # slender square pillars, a little narrower at the top
    K.solid('pillar', [(x - 0.32, y - 0.32), (x + 0.32, y - 0.32), (x + 0.32, y + 0.32), (x - 0.32, y + 0.32)], ZB + 0.3, ZB + LH - 0.6)
    K.solid('pillar', [(x - 0.27, y - 0.27), (x + 0.27, y - 0.27), (x + 0.27, y + 0.27), (x - 0.27, y + 0.27)], ZB + LH - 0.62, ZB + LH)
IX0, IX1, IY0, IY1 = 1.0, 7.0, LY0 + 3.6, LY0 + 9.6     # the opening in the roof over the impluvium
RX0, RX1, RY0, RY1 = LX0 - 0.4, LX1 + 0.4, LY0 - 0.4, LY1
for x0, y0, x1, y1 in ((RX0, RY0, RX1, IY0), (RX0, IY1, RX1, RY1), (RX0, IY0, IX0, IY1), (IX1, IY0, RX1, IY1)):
    K.box('render', x0, y0, x1, y1, ZB + LH, ZB + LH + 0.85)
for x0, y0, x1, y1 in ((RX0 + 0.25, RY0 + 0.25, RX1 - 0.25, IY0 - 0.25), (RX0 + 0.25, IY1 + 0.25, RX1 - 0.25, RY1 - 0.25),
                       (RX0 + 0.25, IY0 - 0.25, IX0 - 0.25, IY1 + 0.25), (IX1 + 0.25, IY0 - 0.25, RX1 - 0.25, IY1 + 0.25)):
    K.box('roof', x0, y0, x1, y1, ZB + LH + 0.85, ZB + LH + 0.9)          # the roof's covering inside its white edge
POOL = [(1.6, LY0 + 4.2), (6.4, LY0 + 4.2), (6.4, LY0 + 9.0), (1.6, LY0 + 9.0)]
K.band('path', POOL, ZB - 0.2, ZB + 0.75, 0.35)
K.solid('water', POOL, ZB - 0.2, ZB + 0.6)

CX0, CX1, CY0, CY1, CH = -4.0, 12.0, LY1, 18.0, 12.0
OUTL = [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)]
K.box('render', CX0, CY0, CX1, CY1, ZB - 0.3, ZB + CH)
K.band('granite', OUTL, ZB - 0.3, ZB + 0.4, 0.12)
K.band('render', OUTL, ZB + CH - 0.6, ZB + CH, 0.2)                                # the cornice under the eaves
K.hip('metal', CX0, CY0, CX1, CY1, ZB + CH - 0.03, 2.4, over=0.6)                    # its low hipped roof in sheet metal
K.opening('render', 4.0, CY0, ZB + 0.3, 6.2, 7.4, 0.0, -1.0, 'rect', 0.36)        # the great doorway's deep reveal
K.opening('bronze', 4.0, CY0, ZB + 0.3, 5.2, 6.8, 0.0, -1.0, 'rect', 0.42)
for k in range(4):                                # its bronze doors, in panels
    K.opening('render', 4.0 - 1.95 + 1.3 * k, CY0, ZB + 0.3, 0.12, 6.8, 0.0, -1.0, 'rect', 0.46)
for y in (8.0, 11.5, 15.0):                       # tall windows down the chapel's side, over the Chapel of Faith
    K.window(CX0, y, ZB + 8.2, 1.4, 2.6, -1.0, 0.0, frame='pillar', glass='glass', sill=True, bars=False, depth=0.3)


# ------------------------------------------------------------------ the chapels of Faith and Hope with their walled forecourts, the crematorium's wing
def block(x0, y0, x1, y1, h, k):
    """A white rendered block with a flat roof behind its coping and a granite footing."""
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('render', x0, y0, x1, y1, ZB - 0.3, ZB + h)
    K.band('granite', out, ZB - 0.3, ZB + 0.4 + 0.01 * k, 0.12)
    K.band('render', out, ZB + h - 0.5, ZB + h + 0.45, 0.22)
    K.box('roof', x0 + 0.1, y0 + 0.1, x1 - 0.1, y1 - 0.1, ZB + h - 0.3, ZB + h + 0.12)


block(-12.5, 8.0, -8.3, 16.0, 6.6, 1)              # the Chapel of Hope
block(-7.8, 8.0, CX0, 16.0, 7.4, 2)                # the Chapel of Faith
block(CX1, 6.0, 20.0, 17.0, 5.8, 3)                # the crematorium's wing
for x in (-10.4, -5.9):
    K.opening('render', x, 8.0, ZB + 0.3, 2.2, 3.6, 0.0, -1.0, 'rect', 0.36)
    K.opening('bronze', x, 8.0, ZB + 0.3, 1.7, 3.2, 0.0, -1.0, 'rect', 0.42)
    K.window(x, 8.0, ZB + 4.4, 1.4, 1.1, 0.0, -1.0, frame='pillar', glass='glass', sill=False, depth=0.3)
for x0, x1 in ((-12.5, -11.2), (-9.6, -8.3)):     # the Chapel of Hope's forecourt wall, its gate
    K.box('render', x0, 5.4, x1, 6.0, ZB - 0.3, ZB + 2.6)
    K.box('granite', x0 - 0.05, 5.35, x1 + 0.05, 6.05, ZB + 2.6, ZB + 2.75)
for x0, x1, top in ((-12.5, -11.9, 2.6), (-8.3, -7.8, 2.62)):
    K.box('render', x0, 6.0, x1, 8.0, ZB - 0.3, ZB + top)
    K.box('granite', x0 - 0.05, 6.05, x1 + 0.05, 8.0, ZB + top, ZB + top + 0.15)
for x in (14.2, 16.4, 18.6):
    K.window(x, 6.0, ZB + 2.0, 1.6, 1.6, 0.0, -1.0, frame='pillar', glass='glass', sill=False, depth=0.3)

# ------------------------------------------------------------------ the Meditation Grove: the steps up the mound, the square of elms
SY0, SY1 = MY - MR1 + 0.4, MY - MR0 + 0.2
N = 9
for k in range(N):
    y0, y1 = SY0 + (SY1 - SY0) * k / N, SY0 + (SY1 - SY0) * (k + 1) / N
    K.box('path', MX - 1.2, y0, MX + 1.2, y1, H(MX, y0) - 0.6, H(MX, y1) + 0.1)
    for s in (-1, 1):                             # the steps' low granite cheeks
        K.box('granite', MX + s * 1.45 - 0.25, y0, MX + s * 1.45 + 0.25, y1, H(MX, y0) - 0.6, H(MX, y1) + 0.35)


def elm(x, y, z, seed):
    """An elm: a short trunk forking into a high, rounded crown."""
    lr = random.Random(seed)
    tube(f'elmTrunk{seed}', M['skBark'], [PL.p(x, y, z - 0.3), PL.p(x + 0.15, y - 0.1, z + 2.2), PL.p(x - 0.1, y + 0.15, z + 3.4)], 0.22 * S)
    for k in range(6):
        a = 2 * math.pi * k / 6 + lr.uniform(-0.3, 0.3)
        K.blob('elm', x + 0.8 * math.cos(a), y + 0.8 * math.sin(a), z + 4.3 + lr.uniform(-0.3, 0.4), lr.uniform(1.0, 1.25), 0.85)
    K.blob('elm', x, y, z + 5.2, 1.1, 0.8)


ZT = H(MX, MY)
for i, u in enumerate((-1.6, 0.0, 1.6)):
    for j, v in enumerate((-1.6, 0.0, 1.6)):
        if i != 1 or j != 1:
            elm(MX + u, MY + v, ZT, 10 * i + j)


# ------------------------------------------------------------------ the pine wood, headstones in rows among the trees and on the slope
def pine(x, y, h, seed):
    """A Scots pine: a tall straight trunk, bare to two thirds of its height, a ragged crown on top."""
    lr = random.Random(seed)
    z = H(x, y)
    tube(f'pineTrunk{seed}', M['skBark'], [PL.p(x, y, z - 0.3), PL.p(x + lr.uniform(-0.25, 0.25), y + lr.uniform(-0.25, 0.25), z + h * 0.6),
                                            PL.p(x + lr.uniform(-0.3, 0.3), y + lr.uniform(-0.3, 0.3), z + h * 0.92)], 0.22 * S)
    for k in range(5):
        a = 2 * math.pi * k / 5 + lr.uniform(-0.4, 0.4)
        d = lr.uniform(0.5, 1.1)
        K.blob('pine', x + d * math.cos(a), y + d * math.sin(a), z + h * lr.uniform(0.74, 0.9), lr.uniform(1.0, 1.35), 0.6)
    K.blob('pine', x, y, z + h * 0.95, 0.95, 0.7)


def headstone(x, y, h, rounded, a, role):
    """An upright headstone h metres tall, its top rounded or flat with eased corners, facing angle a."""
    w = 0.62
    if rounded:
        top = [(w / 2 * math.cos(math.pi * j / 8), h - 0.3 + 0.21 * math.sin(math.pi * j / 8)) for j in range(9)]
    else:
        top = [(w / 2, h - 0.06), (w / 2 - 0.06, h), (-w / 2 + 0.06, h), (-w / 2, h - 0.06)]
    z = H(x, y)
    K.relief(role, x, y, math.cos(a), math.sin(a), -0.07, 0.07, [(-w / 2, z - 0.25), (w / 2, z - 0.25)] + [(u, z + v) for u, v in top])


SIGHT = (-21.0, 16.5)                             # no pines in front of the cross and the loggia, from the camera's side
placed = []
for k in range(900):
    x, y = rng.uniform(-28.0, 28.0), rng.uniform(-28.0, 28.0)
    if PL.r(x, y) > PL.reach - 2.0 or not woods(x, y) or path_dist(x, y) < 3.5:
        continue
    if (SIGHT[0] < x < SIGHT[1] and y < -6.0) or (-13.0 < x < 20.5 and -11.0 < y < 18.5) or math.hypot(x - MX, y - MY) < MR1 + 1.0:
        continue
    if any(math.hypot(x - px, y - py) < 3.2 for px, py in placed):
        continue
    placed.append((x, y))
for k, (x, y) in enumerate(placed):
    pine(x, y, rng.uniform(9.0, 12.0), k)

stones = 0
for j in range(16):                               # loose rows across the slope and through the wood
    y = -27.0 + 2.1 * j
    for i in range(40):
        x = -27.0 + 1.45 * i + rng.uniform(-0.25, 0.25) + (0.7 if j % 2 else 0.0)
        yy = y + rng.uniform(-0.25, 0.25)
        if rng.random() < 0.22 or PL.r(x, yy) > PL.reach - 1.0 or not (woods(x, yy) or graves_lawn(x, yy)):
            continue
        if path_dist(x, yy) < 3.8 or any(math.hypot(x - px, yy - py) < 0.8 for px, py in placed) or (-13.0 < x < 20.5 and -11.0 < yy < 18.5):
            continue
        headstone(x, yy, rng.uniform(0.6, 0.9), rng.random() < 0.5, -math.pi / 2 + rng.uniform(-0.12, 0.12), rng.choice(list(STONES)))
        stones += 1
print('PINES', len(placed), 'STONES', stones)

spots = [(-8.4, -25.0), (-7.6, -20.0), (-6.8, -15.5), (-7.2, -17.5), (-4.0, -9.0), (10.0, -9.2), (-11.5, -11.5), (-12.0, -1.0), (-15.5, 0.0), (5.0, -20.0)]
spots = [(x, y, H(x, y)) for x, y in spots] + [(-6.0, -5.0, ZB + 0.3), (12.0, -2.0, ZB + 0.3), (MX + 0.4, MY - 3.2, H(MX, MY - 3.2) + 0.1)]
K.people(spots, PL.people_scale(1.0), seed=1940)

K.build({'wall': M['skWall'], 'granite': M['skGranite'], 'path': M['skPath'], 'pillar': M['skPillar'], 'render': M['skRender'], 'roof': M['skRoof'],
         'metal': M['skMetal'], 'bronze': M['skBronze'], 'glass': M['skGlass'], 'water': M['skWater'], 'elm': M['skElm'], 'pine': M['skPine'],
         **{key: M['sk' + key] for key in STONES}})
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the path's foot turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('skogskyrkogarden')
