# The royal hill of Ambohimanga, Madagascar, in the high-quality look (hq.py, parts.py), laid out in
# metres, drawn smaller and closer than it is. The top of the hill, gently domed: inside the ring of
# its old dry-stone wall, the gate Ambatomitsangana, its thick stone block and passage, and the great
# stone disc standing beside it, ready to be rolled across. Within, the wooden palisade of pointed
# stakes and its gate round the royal yard; in the yard Mahandrihono, the king's dark wooden house on
# its stone footing, its plank walls, corner posts, door and shutters, the very steep shingled roof and
# the long crossed horns at both its gables; the later European pavilion with its veranda. Outside the
# palisade the low stone-walled enclosure of the royal tombs, its little wooden tomb houses on their
# stone platforms; the royal bath, its stone rim and water; the great fig trees; the earth path up to
# the gate; people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P ambohimanga.py -- ambohimanga-1024.png 1024 ambohimanga.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.072, origin=(0.0, -0.5))
S = PL.S
M['amStone'] = cavity(rubble('amStone', '#7a7365', '#3f3b35', 1.1, 0.65, S, vary='#a19a8a'), 0.04, 0.6)
M['amCope'] = cavity(material('amCope', '#6f695d', 0.9, vary='#80796b', vary_scale=14, bump=0.6, bump_scale=150), 0.03, 0.5)
M['amGranite'] = cavity(material('amGranite', '#9c978d', 0.8, vary='#8d887e', vary_scale=10, bump=0.4, bump_scale=120), 0.02, 0.45)
M['amWood'] = cavity(banded(material('amWood', '#4a3326', 0.7, vary='#3f2a1f', vary_scale=30, bump=0.15, bump_scale=200), 'X', 0.314 / (0.35 * S), strength=0.25), 0.02, 0.5)
M['amShingle'] = cavity(banded(material('amShingle', '#3f3a34', 0.75, vary='#48423b', vary_scale=20, bump=0.2, bump_scale=200), 'Z', 0.314 / (0.6 * S), strength=0.45), 0.02, 0.5)
M['amHorn'] = material('amHorn', '#3a281d', 0.6)
M['amStake'] = cavity(material('amStake', '#6b5640', 0.85, vary='#5d4a37', vary_scale=40, bump=0.3, bump_scale=200), 0.02, 0.5)
M['amWhite'] = cavity(material('amWhite', '#ece6d6', 0.75, vary='#e2dbc9', vary_scale=12, bump=0.05, bump_scale=200), 0.02, 0.35)
M['amYard'] = material('amYard', '#b48f68', 0.95, vary='#a8825c', vary_scale=40, bump=0.5, bump_scale=500)
M['amPath'] = material('amPath', '#a9805c', 0.95, vary='#9c7451', vary_scale=40, bump=0.5, bump_scale=500)
M['amGrass'] = material('amGrass', '#7fa04c', 0.9, vary='#6f9142', vary_scale=8, bump=0.4, bump_scale=300)
M['amFig'] = material('amFig', '#3f6e35', 0.85, vary='#4c7d3f', vary_scale=14, bump=0.3, bump_scale=120)
M['amBark'] = material('amBark', '#7d7466', 0.85, vary='#6d6558', vary_scale=30, bump=0.5, bump_scale=300)
TOP = 2.4                                                                # the hilltop's level, inside the old wall
WALL = (14.6, 15.6)                                                      # the old wall's inner and outer radii
PAL = (0.0, 1.2, 9.6)                                                   # the palisade: centre and radius
GATE_X = 1.2


def gh(mx, my):
    r = math.hypot(mx, my)
    if r < WALL[1]:
        return TOP
    return TOP * max(0.0, 1.0 - (r - WALL[1]) / 6.5) ** 1.4


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if math.hypot(mx - PAL[0], my - PAL[1]) < PAL[2]:
        return 1
    if abs(mx) < 1.5 + 0.04 * max(0.0, -my - 9.0) and my < -8.4:
        return 2
    return 0


land = ground_tile(lambda x, y: gh(x / S + PL.ox, y / S + PL.oy) * S, [M['amGrass'], M['amYard'], M['amPath']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def ring_wall(role, r0, r1, z0, z1, a0, a1, n):
    """A stretch of wall following a circle about the hill's centre from angle a0 to a1."""
    for k in range(n):
        a, b = a0 + (a1 - a0) * k / n, a0 + (a1 - a0) * (k + 1) / n
        K.solid(role, [(r0 * math.cos(a), r0 * math.sin(a)), (r1 * math.cos(a), r1 * math.sin(a)), (r1 * math.cos(b), r1 * math.sin(b)),
                       (r0 * math.cos(b), r0 * math.sin(b))], z0, z1)


# ------------------------------------------------------------------ the old stone wall round the hilltop, its gate and the stone disc
GA = math.atan2(3.8, WALL[1])                                            # half the angle the gate block takes
ring_wall('stone', WALL[0], WALL[1], -0.6, TOP + 1.5, -math.pi / 2 + GA, 3 * math.pi / 2 - GA, 64)
ring_wall('cope', WALL[0] - 0.1, WALL[1] + 0.1, TOP + 1.5, TOP + 1.75, -math.pi / 2 + GA, 3 * math.pi / 2 - GA, 64)
GY0, GY1 = -WALL[1] - 1.0, -WALL[0] + 1.2                               # the gate block
for x0, x1 in ((-3.8, -GATE_X), (GATE_X, 3.8)):
    K.box('stone', x0, GY0, x1, GY1, -0.6, TOP + 4.0)
K.box('granite', -GATE_X - 0.3, GY0 - 0.1, GATE_X + 0.3, GY1, TOP + 3.0, TOP + 4.0)          # the lintel slab
K.box('cope', -4.0, GY0 - 0.2, 4.0, GY1 + 0.2, TOP + 4.0, TOP + 4.3)
K.box('granite', -GATE_X, GY0, GATE_X, GY1, TOP - 0.6, TOP + 0.05)                          # the passage's floor
K.box('granite', 1.0, GY0 - 0.9, 3.8, GY0 - 0.1, TOP - 0.6, TOP + 0.25)                     # the disc's slot
disc = bmesh.new()
bmesh.ops.create_cone(disc, cap_ends=True, segments=48, radius1=1.95 * S, radius2=1.95 * S, depth=0.45 * S,
                      matrix=Matrix.Translation(PL.p(2.4, GY0 - 0.5, TOP + 1.6)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
finish('stoneDisc', disc, M['amGranite'], smooth_sides=True)
for k in range(9):                                                       # the steps up through the gate
    y = GY0 - 3.2 + 0.36 * k
    K.box('granite', -GATE_X - 0.2, y, GATE_X + 0.2, GY0, gh(0.0, y) - 0.4, TOP * (k + 1) / 9 + 0.05)


# ------------------------------------------------------------------ the palisade of pointed stakes, and its gate
stakes = K.bm('stake')
n = int(2 * math.pi * PAL[2] / 0.32)
for k in range(n):
    a = 2 * math.pi * k / n
    x, y = PAL[0] + PAL[2] * math.cos(a), PAL[1] + PAL[2] * math.sin(a)
    if y < PAL[1] and abs(x - PAL[0]) < GATE_X + 0.2:
        continue
    h = 2.7 + 0.25 * math.sin(k * 2.3)
    bmesh.ops.create_cone(stakes, cap_ends=True, segments=6, radius1=0.14 * S, radius2=0.13 * S, depth=h * S,
                          matrix=Matrix.Translation(PL.p(x, y, TOP - 0.3 + h / 2)))
    bmesh.ops.create_cone(stakes, cap_ends=True, segments=6, radius1=0.13 * S, radius2=0.0, depth=0.45 * S,
                          matrix=Matrix.Translation(PL.p(x, y, TOP - 0.3 + h + 0.22)))
for a in (0.0, math.pi):                                                 # two rails tying the stakes
    for z in (TOP + 0.6, TOP + 1.9):
        ring_pts = [(PAL[0] + (PAL[2] - 0.15) * math.cos(t), PAL[1] + (PAL[2] - 0.15) * math.sin(t))
                    for t in (a + math.pi / 2 + 0.115 + (math.pi - 0.23) * i / 40 for i in range(41))]
        tube(f'rail{a:.0f}{z:.0f}', M['amStake'], [PL.p(px, py, z).to_tuple() for px, py in ring_pts], 0.06 * S)
for s in (-1, 1):
    K.box('horn', s * GATE_X - 0.2, PAL[1] - PAL[2] - 0.2, s * GATE_X + 0.2, PAL[1] - PAL[2] + 0.2, TOP - 0.3, TOP + 3.6)
K.box('horn', -GATE_X - 0.4, PAL[1] - PAL[2] - 0.22, GATE_X + 0.4, PAL[1] - PAL[2] + 0.22, TOP + 3.2, TOP + 3.55)


# ------------------------------------------------------------------ Mahandrihono, the king's wooden house
def wooden_house(name, cx, cy, w, d, z0, wall_h, rise, horn, scale=1.0):
    """A Merina wooden house about (cx, cy): plank walls on a stone footing, corner posts, the steep
    shingled roof gabled at its ends (x), and the crossed horns at both gables."""
    hw, hd = w / 2, d / 2
    K.box('granite', cx - hw - 0.4, cy - hd - 0.4, cx + hw + 0.4, cy + hd + 0.4, z0 - 0.6, z0)
    K.box('wood', cx - hw, cy - hd, cx + hw, cy + hd, z0, z0 + wall_h)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box('horn', cx + sx * hw - 0.18, cy + sy * hd - 0.18, cx + sx * hw + 0.18, cy + sy * hd + 0.18, z0, z0 + wall_h + 0.1)
    ze, zr = z0 + wall_h, z0 + wall_h + rise
    K.prism_x('wood', cx - hw, cx + hw, [(cy - hd - 0.58 * scale, ze - 0.37 * scale), (cy + hd + 0.58 * scale, ze - 0.37 * scale), (cy, zr - 0.33)])
    K.prism_x('roof', cx - hw - 0.5 * scale, cx + hw + 0.5 * scale, [(cy - hd - 0.6 * scale, ze - 0.35 * scale), (cy - hd - 0.6 * scale, ze - 0.12 * scale),
                                                                      (cy, zr + 0.2), (cy + hd + 0.6 * scale, ze - 0.12 * scale), (cy + hd + 0.6 * scale, ze - 0.35 * scale),
                                                                      (cy, zr - 0.3)])
    slope = (zr + 0.2 - ze + 0.12 * scale) / (hd + 0.6 * scale)
    for sx in (-1, 1):
        x = cx + sx * (hw + 0.5 * scale + 0.05)
        for sy in (-1, 1):
            a = (x, cy + sy * (hd + 0.6 * scale), ze - 0.12 * scale)
            b = (x, cy - sy * horn, zr + 0.2 + horn * slope)
            bar(f'{name}Horn{sx}{sy}', M['amHorn'], PL.p(*a), PL.p(*b), 0.3 * scale * S)


HC = (0.0, 0.8)
wooden_house('mahandrihono', HC[0], HC[1], 8.0, 5.6, TOP + 0.6, 3.6, 6.8, 2.2)
K.opening('door', HC[0] - 1.2, HC[1] - 2.8, TOP + 0.6, 1.1, 2.3, 0.0, -1.0, 'rect', 0.28)
for x in (-3.0, 1.2, 3.0):
    K.opening('shutter', HC[0] + x, HC[1] - 2.8, TOP + 1.9, 0.8, 1.0, 0.0, -1.0, 'rect', 0.26)
K.opening('shutter', HC[0] - 4.0, HC[1], TOP + 1.9, 0.8, 1.0, -1.0, 0.0, 'rect', 0.26)
K.box('granite', HC[0] - 1.9, HC[1] - 3.9, HC[0] - 0.5, HC[1] - 3.2, TOP - 0.2, TOP + 0.3)   # the step at the door

# ------------------------------------------------------------------ the European pavilion with its veranda
EX0, EY0, EX1, EY1 = -7.6, 3.0, -4.9, 5.6
K.box('granite', EX0 - 0.2, EY0 - 1.6, EX1 + 0.2, EY1 + 0.2, TOP - 0.4, TOP + 0.4)
K.box('white', EX0, EY0, EX1, EY1, TOP + 0.4, TOP + 3.6)
for x in (-6.9, -5.6):
    K.window(x, EY0, TOP + 1.2, 0.7, 1.6, 0.0, -1.0, 'rect', frame='white', glass='glass', sill=False, depth=0.2)
for y in (3.8, 4.8):
    K.window(EX0, y, TOP + 1.2, 0.7, 1.6, -1.0, 0.0, 'rect', frame='white', glass='glass', sill=False, depth=0.2)
for x in (EX0 + 0.1, -6.25, EX1 - 0.1):
    K.box('white', x - 0.1, EY0 - 1.5, x + 0.1, EY0 - 1.3, TOP + 0.4, TOP + 3.3)
K.box('white', EX0, EY0 - 1.5, EX1, EY0 - 1.3, TOP + 1.2, TOP + 1.3)
K.hip('roof', EX0, EY0 - 1.5, EX1, EY1, TOP + 3.3, 2.0, over=0.35)

# ------------------------------------------------------------------ the royal tombs' low stone-walled enclosure and its tomb houses
TB = (10.2, -2.2, 14.2, 2.2)
for x0, y0, x1, y1 in ((TB[0], TB[1], TB[2], TB[1] + 0.7), (TB[0], TB[3] - 0.7, TB[2], TB[3]), (TB[2] - 0.7, TB[1] + 0.7, TB[2], TB[3] - 0.7),
                       (TB[0], TB[1] + 0.7, TB[0] + 0.7, -0.5), (TB[0], 0.5, TB[0] + 0.7, TB[3] - 0.7)):
    K.box('stone', x0, y0, x1, y1, TOP - 0.4, TOP + 1.1)
    K.box('cope', x0 - 0.06, y0 - 0.06, x1 + 0.06, y1 + 0.06, TOP + 1.1, TOP + 1.25)
for k, (cx, cy) in enumerate(((12.2, -0.8), (12.2, 0.8))):
    K.box('stone', cx - 1.0, cy - 0.68, cx + 1.0, cy + 0.68, TOP - 0.3, TOP + 0.8)
    wooden_house(f'tomb{k}', cx, cy, 1.3, 0.7, TOP + 1.15, 0.9, 1.4, 0.45, scale=0.3)

# ------------------------------------------------------------------ the royal bath
BX0, BY0, BX1, BY1 = -10.0, -9.0, -6.8, -6.8
for x0, y0, x1, y1 in ((BX0 - 0.5, BY0 - 0.5, BX1 + 0.5, BY0), (BX0 - 0.5, BY1, BX1 + 0.5, BY1 + 0.5), (BX0 - 0.5, BY0, BX0, BY1), (BX1, BY0, BX1 + 0.5, BY1)):
    K.box('granite', x0, y0, x1, y1, TOP - 0.6, TOP + 0.35)
K.box('water', BX0, BY0, BX1, BY1, TOP - 0.6, TOP + 0.15)


# ------------------------------------------------------------------ the great fig trees, people
def fig(name, x, y, h, spread, seed):
    r = random.Random(seed)
    g = gh(x, y)
    tube(name + 'Trunk', M['amBark'], [PL.p(x, y, g - 0.3).to_tuple(), PL.p(x + 0.3, y, g + h * 0.35).to_tuple(), PL.p(x, y + 0.2, g + h * 0.55).to_tuple()], 0.5 * S)
    for j in range(5):
        a = 2 * math.pi * j / 5 + r.uniform(-0.3, 0.3)
        ex, ey = x + math.cos(a) * spread * 0.55, y + math.sin(a) * spread * 0.55
        tube(f'{name}Bough{j}', M['amBark'], [PL.p(x, y, g + h * 0.45).to_tuple(), PL.p(ex, ey, g + h * r.uniform(0.62, 0.72)).to_tuple()], 0.22 * S)
    for j in range(14):
        a = 2 * math.pi * j / 14 + r.uniform(-0.2, 0.2)
        d = spread * r.uniform(0.25, 0.8)
        K.blob('fig', x + math.cos(a) * d, y + math.sin(a) * d, g + h * r.uniform(0.7, 0.85), spread * r.uniform(0.3, 0.42), 0.55)
    K.blob('fig', x, y, g + h * 0.88, spread * 0.5, 0.5)


for k, (x, y, h, sp) in enumerate(((-11.5, 6.5, 8.5, 3.8), (-4.0, 12.0, 9.0, 3.6), (8.5, 10.5, 8.5, 3.8), (10.5, -9.5, 7.5, 3.2))):
    fig(f'fig{k}', x, y, h, sp, 1787 + k)
SPOTS = [(-0.6, -12.5, TOP), (0.8, -19.0, gh(0.8, -19.0)), (-1.5, -4.0, TOP), (2.5, -3.8, TOP), (5.5, 2.5, TOP), (-5.5, -5.0, TOP), (9.0, 5.5, TOP),
         (-4.5, -10.5, TOP)]
K.people(SPOTS, PL.people_scale(), seed=1787)
K.build({'stone': M['amStone'], 'cope': M['amCope'], 'granite': M['amGranite'], 'stake': M['amStake'], 'horn': M['amHorn'], 'wood': M['amWood'],
         'roof': M['amShingle'], 'door': M['amHorn'], 'shutter': M['amHorn'], 'white': M['amWhite'], 'glass': M['glass'], 'water': M['water'], 'fig': M['amFig']})

# turned so the gate and the house's door face the camera
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('ambohimanga')
