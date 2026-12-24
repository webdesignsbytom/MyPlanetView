# Levuka, Fiji's old colonial capital on Ovalau, in the high-quality look (hq.py, parts.py, scenery.py),
# laid out in metres: Beach Street seen from the harbour. At the front the lagoon, turquoise, a timber
# wharf on its piles running out with the inter-island ferry tied up, fishing boats about; the stone
# seawall with coconut palms along it. Behind the road the row of nineteenth-century shopfronts, timber
# two-storey stores in white, cream, mint, sky blue and peach, each with its veranda on posts below and
# its railed balcony above, a parapet front and a corrugated-iron roof in rust, green or zinc grey. In
# the row's gap the Sacred Heart Church, white, its square tower with clock faces, belfry and a pyramid
# cap at the front. Behind the town the steep forested hills of Ovalau rise straight up, colonial
# bungalows on posts among the trees on the lower slopes and the long white flight of the 199 steps
# climbing Mission Hill.
# Run: blender -b --factory-startup -P levuka.py -- levuka-1024.png 1024 levuka.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import wood_material
from parts import *
from scenery import Land, wood
from mathutils import noise as mnoise

setup(base=False)
rng = random.Random(1874)


class ZPlan(Plan):
    """A Plan whose solids can be lifted onto the ground (zoff metres)."""

    def __init__(self, scale, origin=(0.0, 0.0)):
        super().__init__(scale, origin)
        self.zoff = 0.0

    def p(self, x, y, z=0.0):
        return Vector(((x - self.ox) * self.S, (y - self.oy) * self.S, G + (z + self.zoff) * self.S))


PL = ZPlan(0.0135, origin=(0.0, 10.0))
S = PL.S
K = Kit(PL)
SEA = -1.6
SHORE = -50.0                 # the seawall's face
ROAD = (-49.0, -40.0)         # Beach Street
FRONT = -37.0                 # the shopfronts' walls (their verandas run out to the road)
BACK = -23.0
CH = (-8.0, -14.0, 8.0, 18.0)  # the church's nave; its tower in front
TOWER = (-3.5, -21.0, 3.5, -14.0)
STEPS_X = 34.0


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def nz(x, y, f=1.0, s=0.37):
    return mnoise.noise(Vector((x * f, y * f, s)))


def hill(x, y):
    """Ovalau's hills: rising steeply behind the town, valleys running down them, falling to the turf at the rim."""
    r = PL.r(x, y)
    rise = smooth((y + 2.0 + 6.0 * nz(x, 0.0, 0.02)) / 62.0)
    valley = 1.0 - 0.28 * smooth(1.0 - abs(math.sin((x + 12.0 * nz(x, y, 0.01)) / 28.0)) * 1.6)
    h = 50.0 * rise * valley + 4.0 * nz(x, y, 0.04, 1.3) * rise
    return h * smooth((PL.reach - 4.0 - r) / 32.0)


BUNGALOWS = []                # colonial bungalows on the lower slopes, each on its own levelled terrace
for k in range(160):
    if len(BUNGALOWS) >= 18:
        break
    bx, by = rng.uniform(-92.0, 92.0), rng.uniform(BACK + 10.0, 46.0)
    w, d = rng.uniform(7.5, 9.5), rng.uniform(5.8, 6.8)
    if abs(bx - STEPS_X) < w / 2 + 6.0 or (CH[0] - 9.0 < bx < CH[2] + 9.0 and by < CH[3] + 9.0):
        continue
    if any(abs(bx - ox) < (w + ow) / 2 + 6.0 and abs(by - oy) < (d + od) / 2 + 7.0 for ox, oy, ow, od, _ in BUNGALOWS):
        continue
    if PL.r(bx, by) > PL.reach - 16.0:
        continue
    lv = sum(max(0.0, hill(bx + u * w / 2, by + v * d / 2)) for u, v in ((0, 0), (-1, -1), (1, -1), (-1, 1), (1, 1))) / 5.0
    BUNGALOWS.append((bx, by, w, d, lv))
print('LEVUKA bungalows', len(BUNGALOWS))


def ground(x, y):
    if y < SHORE + 1.5 * math.sin(x / 23.0) - 1.0:
        return SEA
    if y < BACK + 4.0:
        return 0.0
    h = max(0.0, hill(x, y))
    for bx, by, w, d, lv in BUNGALOWS:
        e = math.hypot(max(0.0, abs(x - bx) - w / 2 - 2.0), max(0.0, abs(y - by + 1.3) - d / 2 - 3.3))
        if e < 9.0:
            h += (lv - h) * (1.0 - smooth(e / 9.0))
    return h


def sea_material():
    """The lagoon: deep blue at the front edge shading to clear turquoise over the shallows by the seawall."""
    m = material('lvSea', '#2f9fb0', 0.1, bump=0.04, bump_scale=40.0, coat=0.5)
    n, l = m.node_tree.nodes, m.node_tree.links
    coord = n.new('ShaderNodeTexCoord')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 2.5
    tex.inputs['Detail'].default_value = 3.0
    l.new(coord.outputs['Object'], tex.inputs['Vector'])
    mix = n.new('ShaderNodeMath')
    mix.operation = 'MULTIPLY_ADD'
    mix.inputs[1].default_value = 0.14
    l.new(tex.outputs['Fac'], mix.inputs[0])
    l.new(sep.outputs['Y'], mix.inputs[2])
    rng_ = n.new('ShaderNodeMapRange')
    rng_.inputs['From Min'].default_value = PL.p(0.0, PL.oy - PL.reach).y + 0.07
    rng_.inputs['From Max'].default_value = PL.p(0.0, SHORE).y + 0.07
    l.new(mix.outputs['Value'], rng_.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.05
    ramp.color_ramp.elements[0].color = lin('#1d6491')
    ramp.color_ramp.elements[1].position = 0.95
    ramp.color_ramp.elements[1].color = lin('#62c9c1')
    mid = ramp.color_ramp.elements.new(0.55)
    mid.color = lin('#2b9cb2')
    l.new(rng_.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return m


M['lvSea'] = sea_material()
M['lvGrass'] = material('lvGrass', '#6fa046', 0.92, vary='#62933f', vary_scale=5.0, bump=0.15, bump_scale=320.0)
M['lvRoad'] = material('lvRoad', '#8d8c88', 0.85, vary='#827f7a', vary_scale=1.0 / (4.0 * S), bump=0.2, bump_scale=1.0 / (0.3 * S))
M['lvWall'] = cavity(rubble('lvSeawall', '#a59d8c', '#6b655a', 0.9, 0.5, S, vary='#948c7b'), 0.02, 0.5)
M['lvForest'] = material('lvForest', '#557f37', 0.95, vary='#4b7231', vary_scale=6.0, bump=0.3, bump_scale=300.0)
M['lvPave'] = material('lvPave', '#c9c3b6', 0.85, vary='#bdb6a8', vary_scale=1.0 / (2.0 * S))
M['lvPile'] = material('lvPile', '#5e4a36', 0.85, vary='#4f3d2c', vary_scale=60.0)


def pick(z, nzv, x, y):
    X, Y = x / S + PL.ox, y / S + PL.oy
    if z < SEA * S * 0.6:
        return 0
    if Y > BACK + 6.0 and any(abs(X - bx) < w / 2 + 3.0 + 2.5 * nzv and abs(Y - by + 1.0) < d / 2 + 3.5 + 2.5 * nzv for bx, by, w, d, _ in BUNGALOWS):
        return 1
    if nzv < 0.55 and Y < BACK:
        return 3
    if ROAD[0] < Y < ROAD[1]:
        return 2
    if FRONT - 3.0 < Y < ROAD[1] + 0.01 or (Y < BACK + 2.0 and Y > FRONT - 3.0 and not (CH[0] - 6.0 < X < CH[2] + 6.0)):
        return 5
    return 4 if Y > BACK + 10.0 else 1


ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M['lvSea'], M['lvGrass'], M['lvRoad'], M['lvWall'], M['lvForest'], M['lvPave']], pick,
            rings=300, segs=900)


# ------------------------------------------------------------------ the seawall, the wharf, the ferry and the boats
def edge_pts(y, n=120):
    xs = [-PL.reach + 2.0 + (2 * PL.reach - 4.0) * k / n for k in range(n + 1)]
    return [(x, y + 1.5 * math.sin(x / 23.0)) for x in xs if PL.r(x, y) < PL.reach - 1.5]


wall = edge_pts(SHORE)
for (ax, ay), (bx, by) in zip(wall, wall[1:]):
    K.solid('seawall', [(ax, ay - 0.9), (bx, by - 0.9), (bx, by + 0.6), (ax, ay + 0.6)], SEA - 0.4, 0.7)
    K.solid('coping', [(ax, ay - 1.0), (bx, by - 1.0), (bx, by + 0.7), (ax, ay + 0.7)], 0.65, 0.95)
WX = 58.0
K.box('deck', WX - 3.5, -80.0, WX + 3.5, SHORE - 0.5, 0.35, 0.8)
for k in range(8):
    y = -79.0 + k * 3.9
    for x in (WX - 3.1, WX + 3.1):
        cylinder(f'pile{k}{x:.0f}', M['lvPile'], 0.22 * S, 2.6 * S, PL.p(x, y, SEA - 0.4), segs=8)
K.box('deck', WX - 3.7, -80.0, WX - 3.4, SHORE - 0.5, 0.8, 1.6)
K.box('deck', WX + 3.4, -80.0, WX + 3.7, SHORE - 0.5, 0.8, 1.6)


def hull(name, x, y, head, L, B, D, paint, deck):
    """A boat's hull: a transom stern, full in the middle, a sharp bow sheering up; decked."""
    c, s_ = math.cos(head), math.sin(head)
    rings = []
    for i in range(15):
        t = i / 14
        b = max(0.03, 0.5 * B * (0.8 + 0.2 * sst(0.0, 0.4, t)) * math.sqrt(max(0.0, 1.0 - (max(0.0, t - 0.45) / 0.55) ** 2)))
        sh = D * (1.0 + 0.3 * t ** 2)
        kz = -0.5 * D * (1.0 - 0.7 * t)
        ring_ = [(-b, sh), (-0.96 * b, 0.45 * sh), (-0.6 * b, 0.25 * kz), (0.0, kz), (0.6 * b, 0.25 * kz), (0.96 * b, 0.45 * sh), (b, sh)]
        along = -L / 2 + L * t
        rings.append([PL.p(x + c * along - s_ * a, y + s_ * along + c * a, SEA + z) for a, z in ring_])
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(rings[0])
    for a_, b_ in zip(vs, vs[1:]):
        for j in range(n):
            f = bm.faces.new((a_[j], a_[(j + 1) % n], b_[(j + 1) % n], b_[j]))
            f.material_index = 0 if j < 6 else 1
    bm.faces.new(list(reversed(vs[0])))
    bm.faces.new(vs[-1])
    multi(name, bm, [M[paint], M[deck]], smooth=True)


M['lvHullWhite'] = material('lvHullWhite', '#f1f1ec', 0.35, coat=0.4)
M['lvHullBlue'] = material('lvHullBlue', '#2d5f8a', 0.35, coat=0.4)
M['lvHullYellow'] = material('lvHullYellow', '#e3b53c', 0.4, coat=0.3)
M['lvBoatDeck'] = material('lvBoatDeck', '#b7a58a', 0.7)
FX = WX - 10.5
hull('ferry', FX, -66.0, math.pi / 2, 24.0, 7.5, 2.4, 'lvHullWhite', 'lvBoatDeck')
K.box('cabin', FX - 2.4, -73.0, FX + 2.4, -60.0, SEA + 2.4, SEA + 5.0)
K.box('cabin', FX - 1.6, -70.0, FX + 1.6, -63.0, SEA + 5.0, SEA + 7.0)
K.box('glassBand', FX - 2.45, -72.5, FX + 2.45, -60.5, SEA + 3.7, SEA + 4.5)
for k, (x, y, hd, L, paint) in enumerate(((-40.0, -78.0, 0.5, 8.0, 'lvHullBlue'), (-12.0, -88.0, 2.8, 7.0, 'lvHullYellow'),
                                          (18.0, -70.0, 1.2, 6.5, 'lvHullWhite'), (-70.0, -64.0, 2.2, 6.0, 'lvHullYellow'))):
    hull(f'boat{k}', x, y, hd, L, L * 0.33, 1.0, paint, 'lvBoatDeck')
    K.turned_box('cabin', x - 0.06 * L * math.cos(hd), y - 0.06 * L * math.sin(hd), L * 0.25, L * 0.22, SEA + 1.0, SEA + 2.2, hd)


# ------------------------------------------------------------------ Beach Street's shopfronts
WALLS = ['#f4efe2', '#ead9a6', '#a9cdb9', '#a2c2d8', '#eab991', '#f2e7c8']
ROOFS = ['#9a4a39', '#5f8068', '#9aa2a5', '#7d4636']
for k, c in enumerate(WALLS):
    M[f'lvShopWall{k}'] = material(f'lvShopWall{k}', c, 0.8, vary=c, vary_scale=40.0, bump=0.2, bump_scale=600.0)
for k, c in enumerate(ROOFS):
    M[f'lvIron{k}'] = material(f'lvIron{k}', c, 0.55, vary=c, vary_scale=30.0, metallic=0.3, bump=0.25, bump_scale=900.0)
SHOPS = []
x = -104.0
while x < 104.0:
    w = rng.uniform(11.0, 16.0)
    x1 = x + w
    if not (x1 > CH[0] - 9.0 and x < CH[2] + 9.0) and all(PL.r(px, py) < PL.reach - 6.0 for px in (x, x1) for py in (FRONT - 3.0, BACK)) \
            and not (x1 > STEPS_X - 4.0 and x < STEPS_X + 4.0):
        SHOPS.append((x, x1))
    x = x1 + rng.uniform(0.6, 2.5)
for k, (x0, x1) in enumerate(SHOPS):
    wall_ = f'w{k % len(WALLS)}'
    roof_ = f'r{rng.randrange(len(ROOFS))}'
    y0, y1 = FRONT, BACK
    K.box(wall_, x0, y0, x1, y1, -0.2, 7.2)
    K.box(wall_, x0 - 0.05, y0 - 0.1, x1 + 0.05, y0 + 0.5, 7.0, 9.0)                       # the parapet front
    K.box('trim', x0 - 0.2, y0 - 0.35, x1 + 0.2, y0 + 0.6, 8.9, 9.3)
    K.box('trim', x0 - 0.15, y0 - 0.25, x1 + 0.15, y0 + 0.3, 3.3, 3.6)
    K.prism_x(roof_, x0 + 0.1, x1 - 0.1, [(y0 + 0.4, 7.1), (y1 + 0.5, 7.1), ((y0 + y1) / 2 + 1.0, 10.2)])
    if k % 3 != 2:
        K.chimney(x0 + 2.0, (y0 + y1) / 2 + 3.0, 7.5, 3.0, w=0.7, role='brick', cap='trim')
    n = max(2, int((x1 - x0) / 3.2))
    for j in range(n):                                                                  # shop windows and doors below, sashes above
        u = x0 + (x1 - x0) * (j + 0.5) / n
        if j % 2:
            K.opening('door', u, y0, 0.0, 1.2, 2.5, 0.0, -1.0, 'rect', 0.25)
        else:
            K.opening('trim', u, y0, 0.5, 2.0, 2.3, 0.0, -1.0, 'rect', 0.25)
            K.opening('glass', u, y0, 0.65, 1.7, 2.0, 0.0, -1.0, 'rect', 0.32)
        K.window(u, y0, 4.3, 0.9, 1.7, 0.0, -1.0, frame='trim', glass='glass', depth=0.25)
    yv = FRONT - 2.9                                                                     # the veranda: posts, balcony, rail, roof
    m = max(2, int((x1 - x0) / 3.0))
    for j in range(m + 1):
        u = x0 + 0.25 + (x1 - x0 - 0.5) * j / m
        K.box('post', u - 0.12, yv - 0.12, u + 0.12, yv + 0.12, 0.0, 6.5)
    K.box(wall_, x0, yv - 0.2, x1, y0, 3.3, 3.55)
    K.box('post', x0, yv - 0.2, x1, yv + 0.05, 4.3, 4.45)
    for j in range(int((x1 - x0) / 0.5)):
        u = x0 + 0.25 + j * 0.5
        K.box('post', u - 0.04, yv - 0.1, u + 0.04, yv - 0.02, 3.55, 4.3)
    K.prism_x(roof_, x0, x1, [(yv - 0.4, 6.4), (y0 + 0.05, 6.4), (y0 + 0.05, 6.95)])


# ------------------------------------------------------------------ the Sacred Heart Church
cx0, cy0, cx1, cy1 = CH
cxm = (cx0 + cx1) / 2
nave = [(cx0, cy0), (cx1, cy0), (cx1, cy1), (cx0, cy1)]
K.box('church', cx0, cy0, cx1, cy1, -0.2, 9.0)
K.plinth('trim', nave, 0.8, 0.25)
K.cornice('trim', nave, 9.0, 0.5, 0.7)
K.prism_y('churchRoof', cy0 - 0.4, cy1 + 0.6, [(cx0 - 0.7, 8.9), (cx1 + 0.7, 8.9), (cxm, 14.5)])
for k in range(5):
    y = cy0 + 3.5 + k * 6.0
    for x, nx in ((cx0, -1.0), (cx1, 1.0)):
        K.gothic_window(x, y, 2.6, 1.5, 4.6, nx, 0.0, lights=2, frame='trim', glass='glass')
        K.buttress(x, y + 3.0, nx, 0.0, 0.8, 0.9, 6.5, steps=2, role='church')
tx0, ty0, tx1, ty1 = TOWER
tower = [(tx0, ty0), (tx1, ty0), (tx1, ty1), (tx0, ty1)]
K.box('church', tx0, ty0, tx1, ty1 + 0.3, -0.2, 19.0)
K.plinth('trim', tower, 1.0, 0.3)
for z in (8.5, 14.0):
    K.string_course('trim', tower, z, 0.25, 0.4)
K.cornice('trim', tower, 19.0, 0.5, 0.8)
K.portal(cxm, ty0, 0.0, 2.6, 4.8, 0.0, -1.0, orders=3, shape='pointed', frame='trim', inner='dark', door='door')
for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0)):
    fx, fy = cxm + nx * 3.5, (ty0 + ty1) / 2 + ny * 3.5
    K.gothic_window(fx, fy, 15.0, 1.6, 3.0, nx, ny, lights=2, frame='trim', glass='dark')
    K.opening('trim', fx, fy, 10.0, 2.6, 2.6, nx, ny, 'round', 0.3)
    K.opening('clock', fx, fy, 10.2, 2.2, 2.2, nx, ny, 'round', 0.4)
for sx in (tx0, tx1):
    for sy in (ty0, ty1):
        K.pinnacle(sx, sy, 19.0, 2.6, 0.6, shaft='church', top='trim')
K.polygon_roof('churchRoof', offset_outline(tower, 0.2), (cxm, (ty0 + ty1) / 2, 25.0), 19.0)
cylinder('chCross', M['white'], 0.09 * S, 2.4 * S, PL.p(cxm, (ty0 + ty1) / 2, 24.8), segs=6)
bar('chCrossBar', M['white'], PL.p(cxm - 0.6, (ty0 + ty1) / 2, 26.4), PL.p(cxm + 0.6, (ty0 + ty1) / 2, 26.4), 0.15 * S)


# ------------------------------------------------------------------ the 199 steps up Mission Hill, bungalows on the slopes
y = BACK + 1.0
while y < 62.0:
    z = ground(STEPS_X, y + 0.5)
    K.box('steps', STEPS_X - 1.5, y, STEPS_X + 1.5, y + 1.05, z - 1.2, z + 0.18)
    for sx in (-1.7, 1.7):
        K.box('post', STEPS_X + sx - 0.05, y, STEPS_X + sx + 0.05, y + 1.05, z + 0.9, z + 1.0)
    y += 1.0
for k, (bx, by, w, d, lv) in enumerate(BUNGALOWS):
    x0, y0, x1, y1 = bx - w / 2, by - d / 2, bx + w / 2, by + d / 2
    PL.zoff = lv + 0.7
    K.box('stone', x0 - 0.3, y0 - 2.7, x1 + 0.3, y1 + 0.3, -1.6, 0.0)                      # the stone base and veranda floor
    K.house(x0, y0, x1, y1, 3.4, f'w{k % len(WALLS)}', roof=f'r{k % len(ROOFS)}', trim='trim', front=(0.0, -1.0), roof_kind='hip',
            door='door', glass='glass')
    for j in range(5):
        u = x0 + (x1 - x0) * j / 4
        K.box('post', u - 0.1, y0 - 2.3, u + 0.1, y0 - 2.1, 0.0, 2.8)
    K.box('post', x0, y0 - 2.35, x1, y0 - 2.05, 0.9, 1.0)
    K.prism_x(f'r{k % len(ROOFS)}', x0 - 0.2, x1 + 0.2, [(y0 - 2.6, 2.7), (y0 + 0.1, 2.7), (y0 + 0.1, 3.3)])
    PL.zoff = 0.0


# ------------------------------------------------------------------ the forest on the hills, palms, people
land = Land(base=lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S)


def clear_of(X, Y, r):
    if Y < BACK + 6.0 + r or abs(X - STEPS_X) < 4.0 + r:
        return False
    if CH[0] - 5.0 - r < X < CH[2] + 5.0 + r and Y < CH[3] + 5.0 + r:
        return False
    return not any(abs(X - bx) < w / 2 + 3.0 + r and abs(Y - by) < d / 2 + 5.0 + r for bx, by, w, d, _ in BUNGALOWS)


wood(land, lambda x, y: min((y / S + PL.oy - BACK - 6.0) / 25.0, 1.0 - math.hypot(x, y) / (PLINTH_R - 0.03)), kind='broadleaf', size=0.055, density=1.3, cap=560,
     seed=33, colours=('#356b2a', '#43792f', '#2b5a26'), avoid=lambda x, y, r: not clear_of(x / S + PL.ox, y / S + PL.oy, r / S), gaps=0.15)
palms = [(x, SHORE + 4.0 + 1.5 * math.sin(x / 23.0)) for x in [-100.0 + 11.0 * k for k in range(19)]]
palms += [(bx + rng.choice((-1, 1)) * (w / 2 + 3.0), by + rng.uniform(-2.0, 2.0)) for bx, by, w, d, _ in BUNGALOWS[:10]]
for k, (x, y) in enumerate(palms):
    if PL.r(x, y) < PL.reach - 8.0 and abs(x - WX) > 5.0:
        K.palm(x, y, rng.uniform(9.0, 12.0), ground(x, y), name=f'palm{k}')
SC = PL.people_scale(exaggerate=1.5)
spots = [(rng.uniform(-95, 95), rng.uniform(FRONT - 2.6, ROAD[1] - 0.5), 0.0) for k in range(16)]
spots += [(rng.uniform(-95, 95), rng.uniform(ROAD[0] + 1.0, SHORE + 3.0), 0.0) for k in range(6)]
spots += [(WX + rng.uniform(-2.5, 2.5), rng.uniform(-78.0, -53.0), 0.8) for k in range(5)]
spots += [(STEPS_X + rng.uniform(-1.0, 1.0), y_, ground(STEPS_X, y_) + 0.18) for y_ in (2.0, 14.0, 31.0)]
spots = [p for p in spots if not any(x0 - 0.3 < p[0] < x1 + 0.3 and FRONT - 3.1 < p[1] < FRONT - 2.7 for x0, x1 in SHOPS)]
K.people(spots, SC, seed=11)

mats = {f'w{k}': M[f'lvShopWall{k}'] for k in range(len(WALLS))}
mats.update({f'r{k}': M[f'lvIron{k}'] for k in range(len(ROOFS))})
mats.update({'seawall': M['lvWall'], 'stone': M['lvWall'],
             'coping': material('lvCoping', '#cfc8b8', 0.85, vary='#c3bcab', vary_scale=60.0),
             'deck': wood_material('lvDeck', '#9b7a55', '#7d6044'),
             'cabin': material('lvCabin', '#eeeee9', 0.4),
             'glassBand': material('lvGlassBand', '#34404a', 0.3),
             'trim': material('lvTrim', '#f7f4ec', 0.75),
             'post': material('lvPost', '#f2efe6', 0.75),
             'door': material('lvDoor', '#4e6a5a', 0.7),
             'glass': material('lvGlass', '#384249', 0.3),
             'dark': material('lvDark', '#2f2c29', 0.9),
             'brick': material('lvBrick', '#9c5a44', 0.85),
             'church': cavity(material('lvChurch', '#f3f1ea', 0.85, vary='#e9e6dc', vary_scale=30.0, bump=0.15, bump_scale=300.0), 0.02, 0.5),
             'churchRoof': material('lvChurchRoof', '#a4473a', 0.6, vary='#953f33', vary_scale=40.0, metallic=0.2),
             'clock': material('lvClock', '#f6f2e2', 0.6),
             'steps': material('lvSteps', '#e8e5dc', 0.8, vary='#dcd8cd', vary_scale=60.0),
             'palm': material('lvFrond', '#4c8a34', 0.75, vary='#5c9a3c', vary_scale=60.0),
             'lampGlass': material('lvLampGlass', '#f1e8c8', 0.4)})
K.build(mats)
render('levuka')
