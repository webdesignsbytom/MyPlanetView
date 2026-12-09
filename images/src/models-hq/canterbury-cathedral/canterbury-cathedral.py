# Canterbury Cathedral in the high-quality look (hq.py), laid out in metres and seen from the south-west, as
# from the precincts' lawn: Bell Harry Tower over the crossing, with its corner turrets and its two stages of
# tall lancets; the west front's two pinnacled towers and its great window; the south-west porch; the long
# Perpendicular nave and its aisles under their low lead roofs behind battlements, the flying buttresses, the
# western and eastern transepts and their small towers, the older choir under its steep roof, the Trinity
# Chapel and the round Corona at the east end; Christ Church Gate with its two turrets, the town's houses
# round the close, trees on the lawn, and people.
# Run: blender -b --factory-startup -P canterbury-cathedral.py -- canterbury-cathedral-1024.png 1024 canterbury-cathedral.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='lawn')
rng = random.Random(1834)
M['cb'] = material('cbStone', '#dacfb7', 0.7, vary='#cbbfa5', vary_scale=22, bump=0.08, bump_scale=180)
M['cbOld'] = material('cbStoneOld', '#cbbfa6', 0.74, vary='#bcaf95', vary_scale=22, bump=0.1, bump_scale=180)
M['cbGlass'] = material('cbGlass', '#3b5578', 0.35, vary='#544a7c', vary_scale=60)
M['cbShadow'] = material('cbShadow', '#4a443d', 0.9)
M['walk'] = material('cbWalk', '#d8cdb8', 0.8, vary='#c9bda6', vary_scale=40, bump=0.15, bump_scale=400)
M['herald'] = material('cbHerald', '#2f5aa0', 0.6)
WALLS = [material(f'cbHouse{k}', c, 0.8, vary=c, vary_scale=30, bump=0.06, bump_scale=200) for k, c in enumerate(('#efe6d2', '#e6d2b2', '#f3ecdf', '#dcc6a4', '#ead9bf'))]
ROOFS = [banded(material('cbTile', '#9c5a40', 0.7, vary='#8a4f38', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 380.0, strength=0.25), M['slate']]

S = 0.0170             # metres to the tile's units
Z0 = G + 0.004
XO = -1.5              # the cathedral's middle along its length


def P(x, y, z):
    return Vector(((x + XO) * S, y * S, Z0 + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0003):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cubes(bm, centre, size, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(centre) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((size[0], size[1], size[2], 1)))


BEFORE = set(bpy.data.objects)
WIN, DARK, PIN, BAT = [], [], bmesh.new(), bmesh.new()


def win(x, y, z, w, h, nrm, shape='pointed', dark=False):
    c = P(x, y, 0)
    (DARK if dark else WIN).append((c.x, c.y, Z0 + z * S, w * S, h * S, nrm, shape))


def pinnacle(x, y, z, r, h):
    """A stone pinnacle: a square shaft and its pointed top."""
    cubes(PIN, P(x, y, z + h * 0.25 - 0.1), (2 * r * S, 2 * r * S, (h * 0.5 + 0.2) * S))
    bmesh.ops.create_cone(PIN, cap_ends=True, segments=4, radius1=r * 1.3 * S, radius2=0.0, depth=h * 0.55 * S,
                          matrix=Matrix.Translation(P(x, y, z + h * 0.5 + h * 0.275)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))


def parapet(x0, y0, x1, y1, z, t=0.7, ph=0.9, mh=1.1, mw=1.1, gap=0.9):
    """A parapet along a wall's top from (x0, y0) to (x1, y1), and its merlons, sunk into what they sit on."""
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    a = math.atan2(uy, ux)
    cubes(BAT, P((x0 + x1) / 2, (y0 + y1) / 2, z - 0.1 + ph / 2), (L * S, t * S, ph * S), a)
    n = max(1, int((L + gap) // (mw + gap)))
    off = (L - (n * mw + (n - 1) * gap)) / 2
    for k in range(n):
        d = off + mw / 2 + k * (mw + gap)
        cubes(BAT, P(x0 + ux * d, y0 + uy * d, z - 0.2 + ph + mh / 2), (mw * S, t * S, mh * S), a)


def ring_parapet(x0, x1, y0, y1, z, t=0.7):
    """Battlements round a rectangle's top: the long sides whole, the short ones between them."""
    for y in (y0, y1):
        parapet(x0 - t / 2, y, x1 + t / 2, y, z, t)
    for x in (x0, x1):
        parapet(x, y0 + t / 2, x, y1 - t / 2, z, t)


def lean_to(name, x0, x1, y_out, y_in, z_out, z_in):
    """An aisle's lead roof leaning on the nave's wall."""
    bm = bmesh.new()
    sec = [(y_out, z_out), (y_in, z_in), (y_in, z_out)]
    add_prism(bm, [bm.verts.new(P(x0, y, z)) for y, z in sec], [bm.verts.new(P(x1, y, z)) for y, z in sec])
    finish(name, bm, M['leadX'], smooth_sides=False)


FLY = bmesh.new()


def flyer(x, y_pier, y_wall, z_pier, z_wall, thick=1.1):
    """A flying buttress across from a pier's top to the clerestory: a straight top and a curved underside."""
    top = [(y_pier, z_pier + 1.8), (y_wall, z_wall + 1.6)]
    under = [(y_pier + (y_wall - y_pier) * t, z_pier + (z_wall - z_pier) * t - 2.2 * math.sin(math.pi * t)) for t in [j / 8 for j in range(8, -1, -1)]]
    outline = top + under
    add_prism(FLY, [FLY.verts.new(P(x - thick / 2, y, z)) for y, z in outline], [FLY.verts.new(P(x + thick / 2, y, z)) for y, z in outline])


# ------------------------------------------------------------------ the nave and its aisles, from the west towers to the crossing
NX0, NX1 = -68.0, -14.0
NH, AH = 26.0, 14.0
block('nave', M['cb'], NX0 - 0.5, NX1 + 0.5, -7.0, 7.0, 0.0, NH)
gable_roof('naveRoof', M['leadX'], (NX0 + XO) * S, (NX1 + XO) * S, -7.0 * S, 7.0 * S, Z0 + (NH - 0.1) * S, 2.6 * S, over=0.0, along='x')
for sy in (-1, 1):
    parapet(NX0, sy * 7.0, NX1, sy * 7.0, NH)
    block(f'aisle{sy}', M['cb'], NX0 - 0.5, NX1 + 0.5, *sorted((sy * 6.9, sy * 16.0)), 0.0, AH)
    lean_to(f'aisleRoof{sy}', NX0, NX1, sy * 16.2, sy * 6.9, AH - 0.1, AH + 3.0)
    parapet(NX0, sy * 16.0, NX1, sy * 16.0, AH)
    bays = [NX0 + 4.0 + 6.0 * k for k in range(9)]
    for x in bays:
        win(x + 3.0, sy * 7.05, 16.6, 3.6, 7.6, (0, sy))
        win(x + 3.0, sy * 16.05, 3.0, 3.6, 9.0, (0, sy))
        block(f'pier{sy}{x:.0f}', M['cbOld'], x - 0.8, x + 0.8, *sorted((sy * 15.8, sy * 19.6)), 0.0, 15.6)
        pinnacle(x, sy * 18.6, 15.5, 0.65, 5.5)
        flyer(x, sy * 18.0, sy * 7.0, 13.2, 19.4)
# the west front: the great window between the towers, its door, its battlements
block('westFront', M['cb'], NX0 - 8.0, NX0 + 0.5, -6.2, 6.2, 0.0, 30.0)
win(NX0 - 8.05, 0.0, 9.5, 9.0, 18.0, (-1, 0))
win(NX0 - 8.05, 0.0, 0.0, 4.0, 7.6, (-1, 0), dark=True)
parapet(NX0 - 8.0, -5.85, NX0 - 8.0, 5.85, 30.0)
# the two west towers, pinnacled and battlemented
TX0, TX1, TH = NX0 - 10.0, NX0, 40.0
for sy in (-1, 1):
    y0, y1 = sorted((sy * 6.0, sy * 16.6))
    block(f'westTower{sy}', M['cb'], TX0, TX1, y0, y1, 0.0, TH)
    ring_parapet(TX0, TX1, y0, y1, TH)
    for cx in (TX0, TX1):
        for cy in (y0, y1):
            pinnacle(cx, cy, TH - 0.2, 0.8, 9.0)
    for k, (z1, w) in enumerate(((12.0, 2.4), (24.0, 1.9), (36.0, 1.4))):
        block(f'towerButtress{sy}{k}', M['cbOld'], TX0 - w, TX0 + 0.4, (y0 + y1) / 2 + sy * 5.3 - 0.9, (y0 + y1) / 2 + sy * 5.3 + 0.9, 0.0, z1)
    yc = (y0 + y1) / 2
    for u in (-2.3, 2.3):
        win(TX0 - 0.05, yc + u, 27.0, 2.2, 10.0, (-1, 0), dark=True)
        win(TX0 + 5.0 + u, sy * 16.65, 27.0, 2.2, 10.0, (0, sy), dark=True)
    win(TX0 - 0.05, yc, 14.0, 3.0, 8.0, (-1, 0))
    win(TX0 + 5.0, sy * 16.65, 14.0, 3.0, 8.0, (0, sy))
# the south-west porch, the way in
block('swPorch', M['cbOld'], -63.0, -55.0, -24.0, -15.6, 0.0, 17.0)
ring_parapet(-63.0, -55.0, -24.0, -15.6, 17.0, t=0.6)
win(-59.0, -24.05, 0.0, 3.6, 8.5, (0, -1), dark=True)
for u in (-2.6, 2.6):
    win(-59.0 + u, -24.05, 10.0, 1.2, 3.6, (0, -1), dark=True)
for cx in (-63.0, -55.0):
    pinnacle(cx, -24.0, 16.8, 0.6, 5.5)

# ------------------------------------------------------------------ the western transepts and Bell Harry Tower over the crossing
CX0, CX1, CY = -14.0, 0.0, 30.0
block('transept', M['cb'], CX0, CX1, -CY, CY, 0.0, NH)
gable_roof('transeptRoof', M['leadY'], (CX0 + XO) * S, (CX1 + XO) * S, -CY * S, CY * S, Z0 + (NH - 0.1) * S, 2.6 * S, over=0.0, along='y')
ring_parapet(CX0, CX1, -CY, CY, NH)
for sy in (-1, 1):
    win((CX0 + CX1) / 2, sy * (CY + 0.05), 7.0, 8.0, 16.0, (0, sy))
    for cx in (CX0, CX1):
        pinnacle(cx, sy * CY, NH - 0.2, 0.7, 7.0)
    for x in (CX0 - 0.05, CX1 + 0.05):
        for yy in (sy * 11.0, sy * 21.0):
            win(x, yy, 13.0, 3.4, 9.0, (-1 if x < CX0 else 1, 0))
BX, BH, BW = -7.0, 63.0, 6.0          # Bell Harry: its middle, its walls' height, its half width
block('bellHarry', M['cb'], BX - BW, BX + BW, -BW, BW, 0.0, BH)
block('bellHarryBand', M['cbOld'], BX - BW - 0.4, BX + BW + 0.4, -BW - 0.4, BW + 0.4, 44.6, 45.6, bevel=0)
block('bellHarryBase', M['cbOld'], BX - BW - 0.4, BX + BW + 0.4, -BW - 0.4, BW + 0.4, 28.0, 29.0, bevel=0)
ring_parapet(BX - BW, BX + BW, -BW, BW, BH, t=0.8)
for cx in (BX - BW, BX + BW):
    for cy in (-BW, BW):
        cylinder(f'bhTurret{cx:.0f}{cy:.0f}', M['cb'], 1.6 * S, (BH + 4.0 - 24.0) * S, P(cx, cy, 24.0), segs=8)
        lathe(f'bhTurretTop{cx:.0f}{cy:.0f}', M['cb'], [(1.9 * S, 0.0), (1.9 * S, 1.0 * S), (1.2 * S, 1.0 * S), (0.0, 9.0 * S)], P(cx, cy, BH + 3.9), segs=8)
        lathe(f'bhTurretVane{cx:.0f}{cy:.0f}', M['gold'], [(0.35 * S, 0.0), (0.0, 1.4 * S)], P(cx, cy, BH + 12.8), segs=6)
for nx, ny in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    for u in (-2.4, 2.4):
        x, y = (BX + nx * (BW + 0.05), u) if nx else (BX + u, ny * (BW + 0.05))
        win(x, y, 30.0, 2.3, 13.5, (nx, ny))
        win(x, y, 47.0, 2.3, 13.0, (nx, ny), dark=True)
    for u in (-4.6, 0.0, 4.6):           # the thin buttresses panelling each face
        x0, y0 = (BX + nx * BW, u) if nx else (BX + u, ny * BW)
        bx, by = (0.8, 0.5) if nx else (0.5, 0.8)
        block(f'bhRib{nx}{ny}{u:.0f}', M['cbOld'], x0 - bx, x0 + bx, y0 - by, y0 + by, 26.0, BH - 0.2, bevel=0)

# ------------------------------------------------------------------ the choir, the eastern transepts and their towers, the Trinity Chapel and the Corona
QX0, QX1, QH = 0.0, 60.0, 24.0
block('choir', M['cbOld'], QX0 - 0.5, QX1, -6.5, 6.5, 0.0, QH)
gable_roof('choirRoof', M['leadX'], (QX0 - 0.5 + XO) * S, (QX1 + XO) * S, -6.9 * S, 6.9 * S, Z0 + (QH - 0.1) * S, 8.5 * S, over=0.0, along='x')
for sy in (-1, 1):
    block(f'choirAisle{sy}', M['cbOld'], QX0 - 0.5, QX1, *sorted((sy * 6.4, sy * 13.0)), 0.0, 12.0)
    lean_to(f'choirAisleRoof{sy}', QX0 - 0.5, QX1, sy * 13.2, sy * 6.4, 11.9, 15.0)
    for x in [4.0 + 6.5 * k for k in range(9)]:
        if 20.0 < x < 34.0:
            continue
        win(x, sy * 6.55, 16.4, 2.2, 5.6, (0, sy), shape='round')
        win(x, sy * 13.05, 3.0, 2.2, 6.0, (0, sy), shape='round')
    # St Anselm's and St Andrew's towers, beside the eastern transepts
    y0, y1 = sorted((sy * 13.0, sy * 19.0))
    block(f'chapelTower{sy}', M['cbOld'], 14.0, 20.0, y0, y1, 0.0, 22.0)
    pyramid(f'chapelTowerRoof{sy}', M['lead'], P(17.0, (y0 + y1) / 2, 0).x, P(17.0, (y0 + y1) / 2, 0).y, Z0 + 21.9 * S, 6.6 * S, 6.0 * S)
    win(17.0, sy * 19.05, 12.0, 1.8, 5.0, (0, sy), shape='round')
block('eastTransept', M['cbOld'], 23.0, 33.0, -24.0, 24.0, 0.0, 22.0)
gable_roof('eastTransepteRoof', M['leadY'], (23.0 + XO) * S, (33.0 + XO) * S, -24.4 * S, 24.4 * S, Z0 + 21.9 * S, 7.5 * S, over=0.0, along='y')
for sy in (-1, 1):
    for k, yy in enumerate((-1, 1)):
        win(28.0 + yy * 2.4, sy * 24.05, 6.0, 2.0, 7.0, (0, sy), shape='round')
    WIN.append((P(28.0, sy * 24.05, 0).x, P(28.0, sy * 24.05, 0).y, Z0 + 15.0 * S, 3.4 * S, 3.4 * S, (0, sy), 'round'))
cylinder('trinityApse', M['cbOld'], 6.5 * S, QH * S, P(QX1, 0.0, 0.0), segs=24)
lathe('trinityApseRoof', M['lead'], [(6.9 * S, 0.0), (0.0, 8.5 * S)], P(QX1, 0.0, QH - 0.1), segs=24)
cylinder('ambulatory', M['cbOld'], 13.0 * S, 12.0 * S, P(QX1, 0.0, 0.0), segs=32)
lathe('ambulatoryRoof', M['lead'], [(13.3 * S, 0.0), (6.4 * S, 3.2 * S)], P(QX1, 0.0, 11.9), segs=32)
for k in range(7):
    a = math.radians(-75 + 25 * k)
    win(QX1 + 13.05 * math.cos(a), 13.05 * math.sin(a), 3.0, 2.0, 6.0, (math.cos(a), math.sin(a)))
    win(QX1 + 6.55 * math.cos(a), 6.55 * math.sin(a), 15.0, 1.6, 6.0, (math.cos(a), math.sin(a)))
cylinder('corona', M['cbOld'], 6.5 * S, 20.0 * S, P(73.5, 0.0, 0.0), segs=24)
lathe('coronaRoof', M['lead'], [(6.4 * S, 0.0), (0.0, 3.0 * S)], P(73.5, 0.0, 19.9), segs=24)
for k in range(16):
    a = 2 * math.pi * k / 16
    cubes(BAT, P(73.5 + 6.3 * math.cos(a), 6.3 * math.sin(a), 20.4), (1.1 * S, 0.7 * S, 1.2 * S), a + math.pi / 2)
for k in range(5):
    a = math.radians(-60 + 30 * k)
    win(73.5 + 6.55 * math.cos(a), 6.55 * math.sin(a), 8.0, 1.8, 7.0, (math.cos(a), math.sin(a)))

finish('pinnacles', PIN, M['cb'], smooth_sides=False)
finish('battlements', BAT, M['cb'], smooth_sides=False)
finish('flyers', FLY, M['cbOld'], smooth_sides=False)
glazed('windows', WIN, M['cb'], glass=M['cbGlass'], depth=0.35 * S)
windows('openings', M['cbShadow'], DARK, depth=0.3 * S)

# ------------------------------------------------------------------ Christ Church Gate, the way into the precincts from the town
GX, GY = -46.0, -56.0
BAT = bmesh.new()
block('gate', M['cbOld'], GX - 7.0, GX + 7.0, GY - 3.0, GY + 4.0, 0.0, 13.0)
ring_parapet(GX - 7.0, GX + 7.0, GY - 3.0, GY + 4.0, 13.0, t=0.6)
win(GX, GY - 3.05, 0.0, 4.6, 8.4, (0, -1), dark=True)
for u in (-3.6, -1.2, 1.2, 3.6):
    box(f'shield{u:.0f}', M['herald'] if u < 0 else M['red'], P(GX + u, GY - 3.15, 10.4), (1.2 * S, 0.3 * S, 1.4 * S), bevel=0)
for sx in (-1, 1):
    cylinder(f'gateTurret{sx}', M['cbOld'], 2.3 * S, 18.0 * S, P(GX + sx * 7.0, GY - 2.2, 0.0), segs=8)
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 8
        cubes(BAT, P(GX + sx * 7.0 + 2.1 * math.cos(a), GY - 2.2 + 2.1 * math.sin(a), 18.4), (1.0 * S, 0.6 * S, 1.0 * S), a + math.pi / 2)
    win(GX + sx * 7.0, GY - 4.55, 11.0, 0.8, 2.6, (0, -1), dark=True)
finish('gateBattlements', BAT, M['cbOld'], smooth_sides=False)

# ------------------------------------------------------------------ the precincts: walks round the cathedral, the lawn, trees, the town's houses
slab('walkSouth', M['walk'], rect(P(-10.0, -22.0, 0).x, P(-10.0, -22.0, 0).y, 120.0 * S, 7.0 * S), Z0 - 0.002, Z0 + 0.15 * S)
gx0, gy0, gx1, gy1 = -59.0, -24.0, GX, GY - 4.0
slab('walkGate', M['walk'], rect(P((gx0 + gx1) / 2, (gy0 + gy1) / 2, 0).x, P((gx0 + gx1) / 2, (gy0 + gy1) / 2, 0).y, math.hypot(gx1 - gx0, gy1 - gy0) * S, 6.0 * S,
                                 math.atan2(gy1 - gy0, gx1 - gx0)), Z0 - 0.002, Z0 + 0.15 * S)
FOOT = [(-79.0, 81.0, -20.0, 20.0), (-15.0, 1.0, -31.0, 31.0), (13.0, 34.0, -25.0, 25.0), (-64.0, -54.0, -25.0, -15.0), (GX - 10.0, GX + 10.0, GY - 6.0, GY + 5.0)]
slab('walkWest', M['walk'], rect(P(-83.0, 0.0, 0).x, P(-83.0, 0.0, 0).y, 8.0 * S, 40.0 * S), Z0 - 0.002, Z0 + 0.15 * S)
R_MAX = (PLINTH_R - 0.05) / S
k = 0
for ring_r, step in ((78.0, 9.5),):
    n = int(2 * math.pi * ring_r / step)
    for j in range(n):
        a = 2 * math.pi * j / n
        x, y = ring_r * math.cos(a) - XO, ring_r * math.sin(a)
        if y < 12.0:                      # the lawn before the south side and the east end stay open
            continue
        w, d, h = rng.uniform(7.0, 9.0), rng.uniform(8.0, 10.0), rng.uniform(8.0, 11.0)
        if math.hypot((x + XO), y) + math.hypot(w, d) / 2 > R_MAX:
            continue
        if any(x0 - 7.0 < x < x1 + 7.0 and y0 - 7.0 < y < y1 + 7.0 for x0, x1, y0, y1 in FOOT):
            continue
        mat, roof = WALLS[k % len(WALLS)], ROOFS[(k // 3) % 2]
        bm = bmesh.new()
        cubes(bm, Vector((0, 0, Z0 + h / 2 * S)), (w * S, d * S, h * S))
        house = finish(f'house{k}', bm, mat, smooth_sides=False)
        rf = gable_roof(f'houseRoof{k}', roof, -w / 2 * S, w / 2 * S, -d / 2 * S, d / 2 * S, Z0 + (h - 0.05) * S, rng.uniform(4.5, 6.5) * S, over=0.3 * S, along='x')
        wins = []
        for row in range(int(h / 3.2)):
            for u in (-w * 0.25, w * 0.25):
                wins.append((u * S, (-d / 2 - 0.02) * S, Z0 + (1.0 + 3.2 * row) * S, 1.0 * S, 1.6 * S, (0, -1), 'rect'))
        gw = windows(f'houseWin{k}', M['window'], wins, depth=0.25 * S)
        m = Matrix.Translation(P(x, y, 0) - Vector((0, 0, Z0))) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z')
        for ob in (house, rf, gw):
            ob.matrix_world = m
        k += 1
for j, (x, y, h) in enumerate(((-30.0, -46.0, 13.0), (-2.0, -50.0, 12.0), (30.0, -44.0, 14.0), (52.0, -36.0, 12.0), (-18.0, -42.0, 11.0),
                                (40.0, 40.0, 14.0), (10.0, 44.0, 13.0), (-40.0, 40.0, 13.0), (66.0, 30.0, 12.0))):
    c = P(x, y, 0.0)
    tree(f'tree{j}', c.x, c.y, h=h * S, r=4.6 * S, mat='leaf' if j % 2 else 'leafDark', z=Z0)
for j in range(22):
    if j < 12:
        x, y = rng.uniform(-62.0, 40.0), rng.uniform(-24.5, -19.5)
    else:
        t = rng.uniform(0.1, 0.9)
        x, y = gx0 + (gx1 - gx0) * t + rng.uniform(-1.5, 1.5), gy0 + (gy1 - gy0) * t
    c = P(x, y, 0.0)
    person(f'p{j}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white')[j % 5], z=c.z, scale=1.3)

R = Matrix.Rotation(math.radians(20.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('canterbury-cathedral')
