# Albi in the high-quality look (hq.py), laid out in metres, seen from across the Tarn: the cathedral of
# Sainte-Cécile, a fortress of red brick, its walls ringed with round buttress towers from the battered foot to the
# parapet, tall lancets high between them, the round apse and the low tiled roof; at its west end the great bell
# tower climbing in four stages, each with its round corner turrets and belfry openings; the Berbie Palace between
# the cathedral and the river, its massive keep, the round Tour Mage and the wings round the formal garden of box
# parterres on the old rampart terrace above the water; the brick arches and cutwaters of the Pont Vieux running
# off the base's edge, a gabarre on the river, the brick town with its red tiled roofs, plane trees on the quay
# and people.
# Run: blender -b --factory-startup -P albi.py -- albi-1024.png 1024 albi.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import TURF

setup()
rng = random.Random(1282)
S = 0.0115              # metres to the tile's units
TURN = -44.0
RC = PLINTH_R * 0.995 / S
T = 10.0                # the town's level over the river
PS = 1.7 * S / 0.077    # a person's scale

M['albiBrick'] = banded(material('albiBrick', '#c06e4a', 0.85, vary='#a95c3d', vary_scale=40, bump=0.15, bump_scale=320), 'Z', 0.314 / (0.9 * S), strength=0.25)
M['albiBrickDark'] = banded(material('albiBrickDark', '#a85a3c', 0.85, vary='#94503a', vary_scale=40, bump=0.15, bump_scale=320), 'Z', 0.314 / (0.9 * S), strength=0.25)
M['tiles'] = banded(material('albiTiles', '#b65a3a', 0.7, vary='#c87050', vary_scale=24, bump=0.1, bump_scale=200), 'X', 0.314 / (0.5 * S), strength=0.5)
M['tilesY'] = banded(material('albiTilesY', '#b65a3a', 0.7, vary='#c87050', vary_scale=24, bump=0.1, bump_scale=200), 'Y', 0.314 / (0.5 * S), strength=0.5)
M['tarn'] = material('tarn', '#3f6655', 0.12, vary='#4a7262', vary_scale=5, bump=0.03, bump_scale=40, coat=0.3)
M['bankRock'] = material('tarnBank', '#857a68', 0.9, vary='#6f6656', vary_scale=30, bump=0.4, bump_scale=200)
M['street'] = material('albiStreet', '#b9a998', 0.8, vary='#a9998a', vary_scale=30, bump=0.1, bump_scale=300)
M['hedge'] = material('boxHedge', '#2f6a32', 0.85, vary='#3a7a3a', vary_scale=60, bump=0.3, bump_scale=300)
M['road'] = material('albiRoad', '#6f6a64', 0.8, vary='#635f59', vary_scale=40)
HOUSE_COLOURS = ['#c06e4a', '#b9654a', '#cf8a64', '#e8d2b0', '#d9b48a', '#c87856', '#ead9be', '#b45f40']
HOUSE_MATS = [material(f'albiHouse{k}', c, 0.8, vary=c, vary_scale=30, bump=0.06, bump_scale=300) for k, c in enumerate(HOUSE_COLOURS)]


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def cube(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def block(name, mat, x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    cube(bm, x0, x1, y0, y1, z0, z1)
    return finish(name, bm, mat, smooth_sides=False)


def hip(name, mat, x0, x1, y0, y1, z, rise, over=0.5):
    return hip_roof(name, mat, (x0 + x1) / 2 * S, (y0 + y1) / 2 * S, G + z * S, (x1 - x0) * S, (y1 - y0) * S, rise * S, over * S)


def spec(x, y, z, w, h, normal, shape='rect'):
    return (x * S, y * S, G + z * S, w * S, h * S, normal, shape)


# ------------------------------------------------------------------ the ground: the Tarn, its banks, the terrace, the town
def bank(X):
    """The Tarn's south bank."""
    return -80.0 + 2.5 * math.sin(X / 23.0)


GARDEN = (-46.0, -6.0, -72.5, -40.0)     # the Berbie's garden terrace
BRIDGE_X = 25.0                         # the Pont Vieux's middle line


def in_rect(X, Y, r, m=0.0):
    return r[0] - m < X < r[1] + m and r[2] - m < Y < r[3] + m


def raw_ground(X, Y):
    if in_rect(X, Y, GARDEN):
        return 8.0
    b = bank(X)
    if Y < b:
        return 0.0
    d = Y - b
    return 3.0 * smooth(d / 2.5) + (T - 3.0) * smooth((d - 8.0) / 16.0)


def ground(X, Y):
    return raw_ground(X, Y) * smooth((RC - math.hypot(X, Y)) / 8.0)


def on_street(X, Y):
    """The street from the bridge up to the cathedral, the squares round it, the street along its north side."""
    if abs(X - BRIDGE_X) < 5.0 and -64.0 < Y < -8.0:
        return True
    if 76.0 < X < 98.0 and -6.0 < Y < 34.0:
        return True
    if -24.0 < X < 76.0 and (-15.0 < Y < -6.0 or 33.0 < Y < 50.0):
        return True
    return False


def pick(z, nz, x, y):
    X, Y = x / S, y / S
    if Y < bank(X):
        return 1
    if nz < 0.55:
        return 2
    if in_rect(X, Y, GARDEN):
        return 3
    zr = raw_ground(X, Y)
    if zr > T - 0.6 and math.hypot(X, Y) < RC - 6.0:
        return 4
    if Y - bank(X) < 8.5:
        return 3
    return 0


land = terrain('ground', lambda x, y: ground(x / S, y / S) * S + 0.0006, [M['lawn'], M['tarn'], M['bankRock'], M['gravel'], M['street']], pick, rings=320, segs=1400)
bpy.data.objects.remove(bpy.data.objects['turf'], do_unlink=True)
turf = lathe('turf', M['lawn'], [(PLINTH_R, 0), (PLINTH_R, TURF - 0.012), (PLINTH_R - 0.003, TURF - 0.005), (PLINTH_R - 0.01, TURF - 0.001), (0.0, TURF)],
             (0, 0, G - TURF), segs=720)
turf.data.materials.append(M['tarn'])
for poly in turf.data.polygons:
    pts = [turf.data.vertices[i].co for i in poly.vertices]
    rim = [q for q in pts if math.hypot(q.x, q.y) > PLINTH_R - 0.02] or pts
    mx, my = sum(q.x for q in rim) / len(rim), sum(q.y for q in rim) / len(rim)
    poly.material_index = 1 if my / S < bank(mx / S) else 0
BEFORE = set(bpy.data.objects)

WIN, DARK, HWIN = [], [], []

# ------------------------------------------------------------------ Sainte-Cécile: the nave and the round apse
CY = 14.0               # the cathedral's middle line
AX = -28.0              # the apse's centre
HW = 17.5               # the half-width of the nave
WX = 50.0               # where the nave meets the tower
Z0, H = 9.5, 48.0       # the walls' foot and top


def outline(off, n_arc=24):
    """The nave and apse's plan pushed out by `off`, anticlockwise from the north-west corner."""
    pts = [(WX, CY - HW - off)]
    pts.append((AX, CY - HW - off))
    for k in range(1, n_arc):
        a = -math.pi / 2 - math.pi * k / n_arc
        pts.append((AX + (HW + off) * math.cos(a), CY + (HW + off) * math.sin(a)))
    pts += [(AX, CY + HW + off), (WX, CY + HW + off)]
    return pts


def plan_loft(name, mat, rings):
    """A solid through plan rings [(points, z)], capped, its faces flat."""
    bm = bmesh.new()
    vs = [[bm.verts.new(P(x, y, z)) for x, y in pts] for pts, z in rings]
    n = len(vs[0])
    for a, b in zip(vs, vs[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(list(reversed(vs[0])))
    bm.faces.new(vs[-1])
    return finish(name, bm, mat, smooth_sides=False)


plan_loft('nave', M['albiBrick'], [(outline(0.0), Z0), (outline(0.0), H)])
plan_loft('naveTalus', M['albiBrickDark'], [(outline(1.4), Z0 - 1.0), (outline(1.4), 13.5), (outline(0.0), 16.5)])
plan_loft('naveCornice', M['albiBrickDark'], [(outline(0.5), H - 2.2), (outline(0.5), H - 0.3), (outline(0.0), H)])

# the round buttress towers, from the battered foot to just over the parapet
BUTTRESSES = [(x, CY - HW) for x in (-24.5 + 6.5 * k for k in range(12))] + [(x, CY + HW) for x in (-24.5 + 6.5 * k for k in range(12))]
BUTTRESSES += [(AX + HW * math.cos(a), CY + HW * math.sin(a)) for a in (-math.pi / 2 - math.pi * k / 8 for k in range(1, 8))]
for k, (x, y) in enumerate(BUTTRESSES):
    lathe(f'buttress{k}', M['albiBrick'], [(3.3 * S, 0), (3.3 * S, (13.5 - Z0 + 1.0) * S), (2.5 * S, (16.5 - Z0 + 1.0) * S), (2.5 * S, (H + 0.8 - Z0 + 1.0) * S),
                                            (2.8 * S, (H + 1.0 - Z0 + 1.0) * S), (2.8 * S, (H + 1.6 - Z0 + 1.0) * S), (0.0, (H + 2.2 - Z0 + 1.0) * S)], P(x, y, Z0 - 1.0), segs=20)

# tall lancets high between the buttresses
for k in range(11):
    x = -21.25 + 6.5 * k
    for sy in (-1, 1):
        WIN.append(spec(x, CY + sy * HW, 26.0, 2.2, 17.0, (0, sy), 'pointed'))
        DARK.append(spec(x, CY + sy * HW, 17.5, 0.5, 2.4, (0, sy), 'rect'))
for k in range(8):
    a = -math.pi / 2 - math.pi * (k + 0.5) / 8
    WIN.append(spec(AX + HW * math.cos(a), CY + HW * math.sin(a), 26.0, 2.0, 16.0, (math.cos(a), math.sin(a)), 'pointed'))

# the low tiled roof, and the apse's half cone
bm = bmesh.new()
add_prism(bm, [bm.verts.new(P(x, y, H - 0.4)) for x, y in ((AX, CY - HW + 0.6), (WX, CY - HW + 0.6), (WX, CY + HW - 0.6), (AX, CY + HW - 0.6))],
          [bm.verts.new(P(x, y, H + 6.5)) for x, y in ((AX, CY - 0.05), (WX, CY - 0.05), (WX, CY + 0.05), (AX, CY + 0.05))])
finish('naveRoof', bm, M['tiles'], smooth_sides=False)
lathe('apseRoof', M['tiles'], [((HW - 0.6) * S, 0), (0.0, 6.5 * S)], P(AX, CY, H - 0.4), segs=48)

# ------------------------------------------------------------------ the bell tower: four stages, each with round corner turrets
TX, TY = 61.0, CY
STAGES = [(11.0, Z0, 56.0, 3.4), (8.0, 56.0, 66.0, 2.5), (6.5, 66.0, 76.0, 2.1), (5.0, 76.0, 86.5, 1.8)]
for j, (hw, z0, z1, tr) in enumerate(STAGES):
    block(f'tower{j}', M['albiBrick'], TX - hw, TX + hw, TY - hw, TY + hw, z0, z1)
    block(f'towerCornice{j}', M['albiBrickDark'], TX - hw - 0.5, TX + hw + 0.5, TY - hw - 0.5, TY + hw + 0.5, z1 - 1.2, z1 + 0.3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = TX + sx * hw, TY + sy * hw
            lathe(f'turret{j}{sx}{sy}', M['albiBrick'], [(tr * S, 0), (tr * S, (z1 - z0 + 1.0) * S), ((tr + 0.4) * S, (z1 - z0 + 1.0) * S), ((tr + 0.4) * S, (z1 - z0 + 1.8) * S),
                                                          (0.0, (z1 - z0 + 1.8) * S)], P(x, y, z0 - (1.0 if j == 0 else 0.0)), segs=20)
    if j:
        for nx, ny in ((0, -1), (1, 0), (0, 1), (-1, 0)):
            for u in (-0.3 * hw, 0.3 * hw):
                DARK.append(spec(TX + nx * hw - ny * u, TY + ny * hw + nx * u, z0 + 1.8, 1.5, (z1 - z0) * 0.58, (nx, ny), 'pointed'))
for nx, ny in ((0, -1), (1, 0), (0, 1)):
    for z in (20.0, 34.0, 46.0):
        DARK.append(spec(TX + nx * 11.0, TY + ny * 11.0, z, 0.6, 3.0, (nx, ny), 'rect'))
    WIN.append(spec(TX + nx * 11.0, TY + ny * 11.0, 26.0, 3.0, 12.0, (nx, ny), 'pointed'))
block('towerTop', M['albiBrickDark'], TX - 5.2, TX + 5.2, TY - 5.2, TY + 5.2, 86.5, 87.6)
for k in range(8):
    for sx in (-1, 1):
        block(f'merlonX{k}{sx}', M['albiBrick'], TX - 4.6 + k * 1.3, TX - 4.0 + k * 1.3, TY + sx * 4.9 - 0.3, TY + sx * 4.9 + 0.3, 87.6, 88.7)
        block(f'merlonY{k}{sx}', M['albiBrick'], TX + sx * 4.9 - 0.3, TX + sx * 4.9 + 0.3, TY - 4.6 + k * 1.3, TY - 4.0 + k * 1.3, 87.6, 88.7)

# ------------------------------------------------------------------ the Berbie Palace and its garden
block('berbieRiverWing', M['albiBrick'], -68.0, -46.0, -68.0, -44.0, 2.5, 27.0)
hip('berbieRiverWingRoof', M['tiles'], -68.0, -46.0, -68.0, -44.0, 27.0, 5.0)
block('berbieKeep', M['albiBrick'], -68.0, -48.0, -44.0, -26.0, Z0, 42.0)
block('berbieKeepCornice', M['albiBrickDark'], -68.6, -47.4, -44.6, -25.4, 40.6, 42.4)
hip('berbieKeepRoof', M['tiles'], -68.0, -48.0, -44.0, -26.0, 42.4, 5.5, over=0.2)
block('berbieSouthWing', M['albiBrick'], -46.0, -8.0, -40.0, -28.0, 7.5, 24.0)
hip('berbieSouthWingRoof', M['tiles'], -46.0, -8.0, -40.0, -28.0, 24.0, 4.5)
lathe('tourMage', M['albiBrick'], [(6.5 * S, 0), (6.5 * S, 27.0 * S), (7.2 * S, 27.0 * S), (7.2 * S, 29.0 * S), (0.0, 29.0 * S)], P(-68.0, -70.0, 2.5), segs=40)
for k in range(16):
    a = 2 * math.pi * k / 16
    box(f'mageMerlon{k}', M['albiBrick'], P(-68.0 + 6.8 * math.cos(a), -70.0 + 6.8 * math.sin(a), 32.1), (1.2 * S, 0.7 * S, 1.2 * S), rot_z=a, bevel=0)
for f in range(5):
    z = 6.0 + f * 4.0
    for k in range(5):
        WIN.append(spec(-65.0 + k * 4.2, -68.0, z, 1.3, 2.0, (0, -1)))
        WIN.append(spec(-46.0, -65.0 + k * 4.2, z, 1.3, 2.0, (1, 0)))
for f in range(3):
    for k in range(8):
        WIN.append(spec(-43.0 + k * 4.6, -40.0, 10.0 + f * 4.4, 1.4, 2.2, (0, -1)))
for z in (14.0, 20.0, 26.0, 32.0, 37.0):
    for u in (-6.0, -2.0, 2.0, 6.0):
        WIN.append(spec(-58.0 + u, -44.0, z, 1.2, 2.2, (0, -1)))
        WIN.append(spec(-48.0, -35.0 + u, z, 1.2, 2.2, (1, 0)))
for z in (8.0, 15.0, 22.0):
    DARK.append(spec(-68.0, -76.5, z, 0.5, 1.8, (0, -1)))

# the garden's retaining walls, crenellated, from the quay up past the terrace
gx0, gx1, gy0, gy1 = GARDEN
block('gardenWallN', M['albiBrick'], gx0, gx1 + 2.0, gy0 - 2.0, gy0, 2.0, 9.2)
block('gardenWallW', M['albiBrick'], gx1, gx1 + 2.0, gy0 - 2.0, gy1, 2.0, 9.2)
for k in range(17):
    block(f'gardenMerlonN{k}', M['albiBrick'], gx0 + 1.0 + k * 2.4, gx0 + 2.2 + k * 2.4, gy0 - 2.0, gy0 - 1.3, 9.2, 10.2)
for k in range(13):
    block(f'gardenMerlonW{k}', M['albiBrick'], gx1 + 1.3, gx1 + 2.0, gy0 + 0.5 + k * 2.4, gy0 + 1.7 + k * 2.4, 9.2, 10.2)

# the parterre: box hedges in six compartments, each with its ring and cross, cones of topiary at the corners
HEDGE = bmesh.new()
for i in range(3):
    for j in range(2):
        cx, cy = -38.0 + i * 13.0, -64.5 + j * 13.5
        for sx, sy, w, d in ((0, -5.5, 11.0, 0.7), (0, 5.5, 11.0, 0.7), (-5.5, 0, 0.7, 11.0), (5.5, 0, 0.7, 11.0)):
            cube(HEDGE, cx + sx - w / 2, cx + sx + w / 2, cy + sy - d / 2, cy + sy + d / 2, 8.0, 8.7)
        for a in (math.pi / 4, -math.pi / 4):
            bmesh.ops.create_cube(HEDGE, size=1.0, matrix=Matrix.Translation(P(cx, cy, 8.3)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((13.0 * S, 0.6 * S, 0.6 * S, 1)))
        annulus(f'hedgeRing{i}{j}', M['hedge'], 3.2 * S, 2.6 * S, G + 8.0 * S, G + 8.75 * S, segs=40, center=(cx * S, cy * S))
        lathe(f'topiary{i}{j}', M['hedge'], [(0.9 * S, 0), (0.9 * S, 0.3 * S), (0.0, 2.6 * S)], P(cx, cy, 8.0), segs=16, smooth=True)
finish('hedges', HEDGE, M['hedge'], smooth_sides=False)

# ------------------------------------------------------------------ the Pont Vieux: brick arches on cutwaters, running off the base's edge
y_end = -math.sqrt(RC ** 2 - (BRIDGE_X + 4.5) ** 2) + 0.4
ys = [-60.0, -66.0] + [-66.0 - 12.5 * k for k in range(1, 6)]
ys = [y for y in ys if y > y_end] + [y_end]
DECK = 10.0
arcade_path('bridge', M['albiBrick'], [(BRIDGE_X * S - 4.0 * S, y * S) for y in ys], 8.0 * S, G - 0.6 * S, (DECK + 0.6) * S, 5.2 * S, pointed=1.2)
for k, y in enumerate(ys[1:-1]):
    for sx in (-1, 1):
        bm = bmesh.new()
        tri = [(BRIDGE_X + sx * 4.0, y - 1.4), (BRIDGE_X + sx * 7.0, y), (BRIDGE_X + sx * 4.0, y + 1.4)]
        add_prism(bm, [bm.verts.new(P(x, yy, -0.6)) for x, yy in tri], [bm.verts.new(P(x, yy, 5.0)) for x, yy in tri])
        finish(f'cutwater{k}{sx}', bm, M['albiBrickDark'], smooth_sides=False)
        pyramid(f'cutwaterCap{k}{sx}', M['albiBrickDark'], (BRIDGE_X + sx * 5.0) * S, y * S, G + 5.0 * S, 2.4 * S, 1.6 * S)
for sx in (-1, 1):
    block(f'bridgeParapet{sx}', M['albiBrick'], BRIDGE_X + sx * 4.0 - 0.5, BRIDGE_X + sx * 4.0 + 0.5, y_end, -60.0, DECK, DECK + 1.1)
block('bridgeRoad', M['road'], BRIDGE_X - 3.5, BRIDGE_X + 3.5, y_end, -58.0, DECK - 0.1, DECK + 0.15)

# a gabarre on the river
bm = bmesh.new()
hull = [(-22.0, -101.0), (-6.0, -101.0), (-2.0, -99.0), (-6.0, -97.0), (-22.0, -97.0), (-24.0, -99.0)]
add_prism(bm, [bm.verts.new(P(x, y, 1.2)) for x, y in hull], [bm.verts.new(P(x, y, -0.2)) for x, y in hull])
finish('gabarre', bm, M['wood'], smooth_sides=False)
block('gabarreCabin', M['white'], -18.0, -9.0, -100.2, -97.8, 1.2, 2.8)
block('gabarreRoof', M['red'], -18.6, -8.4, -100.6, -97.4, 2.8, 3.1)

# ------------------------------------------------------------------ the town: brick and rendered houses with red tiled roofs
HB = [bmesh.new() for _ in HOUSE_MATS]
ROOFS = bmesh.new()
SPOTS = []
KEEP_OUT = [(-50.0, 78.0, -8.0, 36.0), (-76.0, 0.0, -80.0, -20.0), (BRIDGE_X - 7.0, BRIDGE_X + 7.0, -140.0, -6.0), (76.0, 98.0, -6.0, 34.0), (-24.0, 76.0, 32.0, 50.0), (-24.0, 76.0, -15.0, -6.0)]


def house(x, y, w, d, storeys, rot, k):
    ca, sa = math.cos(rot), math.sin(rot)

    def at(u, v):
        return x + u * ca - v * sa, y + u * sa + v * ca

    gs = [raw_ground(*at(u, v)) for u in (-w / 2, w / 2) for v in (-d / 2, d / 2)]
    z0, zt = min(gs) - 0.6, max(gs) + 3.2 * storeys + 0.4
    bmesh.ops.create_cube(HB[k], size=1.0, matrix=Matrix.Translation(P(x, y, (z0 + zt) / 2)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((w * S, d * S, (zt - z0) * S, 1)))
    o, rise = 0.5, min(w, d) * 0.22
    ridge = max(0.1, (w - d) / 2)
    base = [ROOFS.verts.new(P(*at(u, v), zt - 0.1)) for u, v in ((-w / 2 - o, -d / 2 - o), (w / 2 + o, -d / 2 - o), (w / 2 + o, d / 2 + o), (-w / 2 - o, d / 2 + o))]
    top = [ROOFS.verts.new(P(*at(u, v), zt + rise)) for u, v in ((-ridge, -0.05), (ridge, -0.05), (ridge, 0.05), (-ridge, 0.05))]
    add_prism(ROOFS, base, top)
    for (u0, v0), (du, dv), length, (nx, ny) in (((0.0, -d / 2), (1, 0), w, (sa, -ca)), ((0.0, d / 2), (1, 0), w, (-sa, ca)),
                                                 ((-w / 2, 0.0), (0, 1), d, (-ca, -sa)), ((w / 2, 0.0), (0, 1), d, (ca, sa))):
        cols = max(1, int(length / 3.2))
        for c in range(cols):
            off = -length / 2 + length * (c + 0.5) / cols
            px, py = at(u0 + du * off, v0 + dv * off)
            zz = raw_ground(px, py) + 1.2
            while zz + 1.6 < zt - 0.4:
                HWIN.append(spec(px, py, zz, 1.0, 1.5, (nx, ny)))
                zz += 3.2


for gx in range(-125, 126, 12):
    for gy in range(-75, 126, 11):
        x, y = gx + rng.uniform(-2.5, 2.5), gy + rng.uniform(-2.0, 2.0)
        w, d = rng.uniform(7.5, 11.0), rng.uniform(7.0, 9.5)
        if math.hypot(x, y) + max(w, d) / 2 > RC - 11.0:
            continue
        if any(in_rect(x, y, r, max(w, d) / 2 + 1.0) for r in KEEP_OUT):
            continue
        if y - bank(x) < 12.0:
            continue
        if any(math.hypot(x - a, y - b) < (r + max(w, d) / 2) * 0.9 for a, b, r in SPOTS):
            continue
        SPOTS.append((x, y, max(w, d) / 2))
        house(x, y, w, d, rng.choice((2, 3, 3, 4)), math.radians(rng.choice((0.0, 0.0, 90.0)) + rng.uniform(-4.0, 4.0)), rng.randrange(len(HOUSE_MATS)))
for k, bm in enumerate(HB):
    finish(f'houses{k}', bm, HOUSE_MATS[k], smooth_sides=False)
finish('roofs', ROOFS, M['tiles'], smooth_sides=False)

glazed('windows', WIN, M['limestone'], depth=0.3 * S)
windows('openings', M['shadow'], DARK, depth=0.4 * S)
glazed('houseWindows', HWIN, M['white'], depth=0.25 * S)

# ------------------------------------------------------------------ plane trees on the quay, people
for k, x in enumerate(range(36, 104, 9)):
    y = bank(x) + 5.0
    if math.hypot(x, y) < RC - 8.0:
        tree(f'quayTree{k}', x * S, y * S, 11.0 * S, 4.0 * S, mat=('leaf', 'leafDark')[k % 2], z=P(x, y, ground(x, y)).z)
for k, (x, y) in enumerate(((-100.0, -40.0), (-96.0, -56.0), (-84.0, -70.0), (86.0, 40.0), (92.0, -2.0), (92.0, 28.0), (80.0, 30.0))):
    if math.hypot(x, y) < RC - 8.0:
        tree(f'tree{k}', x * S, y * S, 10.0 * S, 4.0 * S, mat='leaf', z=P(x, y, ground(x, y)).z)
for k, (x, y, z, shirt) in enumerate(((BRIDGE_X - 1.5, -80.0, DECK + 0.15, 'red'), (BRIDGE_X + 2.0, -95.0, DECK + 0.15, 'blue'), (BRIDGE_X - 0.5, -110.0, DECK + 0.15, 'yellow'),
                                      (85.0, 10.0, T, 'white'), (88.0, 20.0, T, 'red'), (82.0, 0.0, T, 'blue'), (-26.0, -52.0, 8.0, 'green'), (-20.0, -60.0, 8.0, 'red'),
                                      (10.0, -14.0, T, 'yellow'), (45.0, -75.0, 3.0, 'blue'), (0.0, -10.0, T, 'red'), (30.0, -12.0, T, 'white'), (52.0, -9.0, T, 'blue'),
                                      (-12.0, -12.0, T, 'green'), (66.0, -12.0, T, 'yellow'))):
    person(f'p{k}', x * S, y * S, rng.random() * 6.28, shirt, scale=PS, z=P(x, y, z).z)

R = Matrix.Rotation(math.radians(TURN), 4, 'Z')
for ob in [land, turf] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('albi')
