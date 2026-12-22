# Cartagena in the high-quality look (hq.py, parts.py), laid out in metres: the walled city's Clock
# Tower Gate (Puerta del Reloj), its yellow front with paired white pilasters, the wide middle passage
# between two smaller ones, its entablature and balustrade with urns; the clock tower over it with a
# framed clock on each face, the arched belfry, its balustrade and the ribbed cupola with its lantern;
# the battered coral-stone walls running off either side with their cordon, rounded parapet and
# embrasures, and the round sentry boxes on their corbels; inside, the Plaza de los Coches with its
# statue and the colonial houses round it in bright colours, tall shuttered doors, wooden balconies on
# turned balusters under little tiled roofs, the bougainvillea pouring over them, an arcade on one side;
# in front, the Plaza de la Paz with royal palms in their beds, lamps, the road at the rim, and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P cartagena.py -- cartagena-1024.png 1024 cartagena.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1533)
PL = Plan(0.032, origin=(0.0, 5.0))
S = PL.S

M['ctYellow'] = cavity(material('ctYellow', '#ecc451', 0.7, vary='#e3b946', vary_scale=14, bump=0.06, bump_scale=220), 0.02, 0.5)
M['ctTrim'] = cavity(material('ctTrim', '#f4efe3', 0.6, vary='#ebe5d6', vary_scale=14, bump=0.05, bump_scale=220), 0.02, 0.55)
M['ctCoral'] = cavity(rubble('ctCoral', '#bfae8e', '#9c8d70', 0.9, 0.5, S, vary='#b2a281'), 0.03, 0.45)
M['ctCoralDark'] = cavity(material('ctCoralDark', '#a89878', 0.9, vary='#9a8a6b', vary_scale=20, bump=0.3, bump_scale=160), 0.02, 0.5)
M['ctShade'] = material('ctShade', '#3b3127', 0.9)
M['ctDark'] = material('ctDark', '#2c2722', 0.9)
M['ctWood'] = cavity(material('ctWood', '#5a3a22', 0.7, vary='#4c3019', vary_scale=40), 0.02, 0.5)
M['ctDoor'] = material('ctDoor', '#6b4428', 0.7, vary='#5c3a22', vary_scale=30)
M['ctGlass'] = material('ctGlass', '#41505c', 0.3, vary='#4d5e6b', vary_scale=4)
M['ctRoof'] = cavity(banded(material('ctRoof', '#b65a36', 0.75, vary='#a54c2c', vary_scale=9, bump=0.15, bump_scale=160), 'Z', 0.314 / (0.3 * S), strength=0.35), 0.02, 0.5)
M['ctBoug'] = material('ctBoug', '#d23d8b', 0.8, vary='#e4569e', vary_scale=40, bump=0.3, bump_scale=200)
M['ctBougLeaf'] = material('ctBougLeaf', '#4f8a3a', 0.8, vary='#5c9a44', vary_scale=30, bump=0.3, bump_scale=200)
M['ctPave'] = ashlar('ctPave', '#d9cfbb', '#b8ad97', '#cfc4ae', 1.0, 0.7, S)
M['ctCobble'] = ashlar('ctCobble', '#c2b49a', '#9f927a', '#b7a98f', 0.5, 0.35, S)
M['ctGrass'] = material('ctGrass', '#6fa04c', 0.9, vary='#62913f', vary_scale=12, bump=0.3, bump_scale=200)
M['ctAsphalt'] = material('ctAsphalt', '#5d5d60', 0.85, vary='#55555a', vary_scale=40, bump=0.1, bump_scale=300)
M['ctIron'] = material('ctIron', '#2e3134', 0.5, metallic=0.6)
M['ctBronze'] = material('ctBronze', '#5f6b52', 0.45, metallic=0.6)
M['ctLampGlass'] = material('ctLampGlass', '#f4e7c4', 0.3)
M['ctClock'] = material('ctClock', '#fbf8ef', 0.4)
M['ctTrunk'] = banded(material('ctTrunk', '#a89e8a', 0.8, vary='#968c78', vary_scale=40), 'Z', 0.314 / (0.4 * S), strength=0.4)
M['ctCrown'] = material('ctCrown', '#7aa05a', 0.6)
M['ctFrond'] = material('ctFrond', '#4f8f36', 0.75, vary='#5c9c40', vary_scale=20)
HOUSE = ('#f2b53d', '#e47a48', '#4f9fd1', '#e780a1', '#86bf74', '#f4d65e', '#8e7bc9')
for k, c in enumerate(HOUSE):
    M[f'ctHouse{k}'] = cavity(material(f'ctHouse{k}', c, 0.8, vary=c, vary_scale=30, bump=0.06, bump_scale=200), 0.02, 0.55)

PALMS = [(-15.0, -17.0), (15.0, -17.0), (-27.0, -14.0), (27.0, -14.0), (-21.0, -27.0), (21.0, -27.0)]
YW0, YW1, WH = -6.0, 4.0, 9.0          # the walls' foot (front), back and walk


# ------------------------------------------------------------------ the ground: the Plaza de la Paz, the palm beds, the road, the Plaza de los Coches
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y > YW1:
        return 1
    if any(math.hypot(X - px, Y - py) < 2.4 for px, py in PALMS):
        return 2
    return 3 if Y < -33.0 else 0


land = ground_tile(lambda x, y: 0.0, [M['ctPave'], M['ctCobble'], M['ctGrass'], M['ctAsphalt']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
for px, py in PALMS:                                                     # the beds' kerbs
    K.band('trim', [(px - 2.4, py - 2.4), (px + 2.4, py - 2.4), (px + 2.4, py + 2.4), (px - 2.4, py + 2.4)], -0.1, 0.25, 0.25)

# ------------------------------------------------------------------ the walls: battered coral stone, cordon, rounded parapet, embrasures, sentry boxes
XE = 44.0
for sx in (-1.0, 1.0):
    xa, xb = sorted((sx * 12.0, sx * XE))
    K.prism_x('coral', xa, xb, [(YW0, -0.3), (YW1, -0.3), (YW1, WH), (YW0 + 1.6, WH)])
    K.prism_x('coralDark', xa, xb, [(YW0 + 1.44, WH - 0.9), (YW0 + 1.05, WH - 0.7), (YW0 + 1.0, WH - 0.45), (YW0 + 1.05, WH - 0.2), (YW0 + 1.6, WH)])
    K.prism_x('coral', xa, xb, [(YW0 + 1.6, WH), (YW0 + 3.2, WH), (YW0 + 3.2, WH + 1.5), (YW0 + 3.0, WH + 1.85), (YW0 + 2.4, WH + 2.0), (YW0 + 1.8, WH + 1.85),
                                (YW0 + 1.6, WH + 1.5)])
    K.box('coral', xa, YW1 - 0.6, xb, YW1, WH, WH + 0.9)
    for k in range(5):
        K.opening('shade', sx * (16.5 + 6.5 * k), YW0 + 1.6, WH + 0.3, 1.1, 1.1, 0.0, -1.0, 'rect', 0.4)
    gx, gy = sx * 31.0, YW0 + 1.2                                        # the sentry box on its corbel
    lathe(f'garitaCorbel{sx:+.0f}', M['ctCoralDark'], [(0.0, 0.0), (0.35 * S, 0.0), (1.0 * S, 1.3 * S), (1.6 * S, 2.1 * S), (1.6 * S, 2.4 * S), (0.0, 2.4 * S)],
          PL.p(gx, gy, WH - 2.4), segs=24)
    lathe(f'garita{sx:+.0f}', M['ctCoral'], [(1.45 * S, 0.0), (1.45 * S, 3.4 * S), (0.0, 3.4 * S)], PL.p(gx, gy, WH), segs=24)
    lathe(f'garitaBand{sx:+.0f}', M['ctCoralDark'], [(1.65 * S, 0.0), (1.65 * S, 0.35 * S), (0.0, 0.35 * S)], PL.p(gx, gy, WH + 3.3), segs=24)
    lathe(f'garitaDome{sx:+.0f}', M['ctCoralDark'], [(1.5 * S, 0.0), (1.4 * S, 0.5 * S), (0.8 * S, 1.4 * S), (0.2 * S, 1.9 * S), (0.0, 2.0 * S)], PL.p(gx, gy, WH + 3.6),
          segs=24, smooth=True)
    lathe(f'garitaFinial{sx:+.0f}', M['ctCoralDark'], [(0.0, 0.0), (0.3 * S, 0.2 * S), (0.0, 0.7 * S)], PL.p(gx, gy, WH + 5.5), segs=12, smooth=True)
    for a in (-0.6, 0.0, 0.6):
        nx, ny = math.sin(a), -math.cos(a)
        K.opening('shade', gx + 1.45 * nx, gy + 1.45 * ny, WH + 1.4, 0.25, 1.2, nx, ny, 'rect', 0.2)

# ------------------------------------------------------------------ the gate: paired pilasters, three passages, entablature, balustrade and urns
GX, GY0, GY1, GH = 12.0, -9.0, 6.0, 13.0
GATE = [(-GX, GY0), (GX, GY0), (GX, GY1), (-GX, GY1)]
K.box('yellow', -GX, GY0, GX, GY1, -0.2, GH)
K.band('trim', GATE, -0.2, 1.1, 0.18)
for xa, xb in ((-11.5, -10.3), (-4.7, -3.5), (3.5, 4.7), (10.3, 11.5)):
    K.pilasters(xa, GY0, xb, GY0, 1, 1.1, GH - 1.6, w=0.9, out=0.4, role='trim')
K.portal(0.0, GY0, 0.0, 4.8, 8.0, 0.0, -1.0, orders=1, shape='round', frame='trim', inner='shade', door='shade')
for x in (-7.5, 7.5):
    K.portal(x, GY0, 0.0, 2.6, 5.4, 0.0, -1.0, orders=1, shape='round', frame='trim', inner='shade', door='shade')
    K.relief('trim', x, GY0, 0.0, -1.0, -0.1, 0.15, [(-1.3, 7.2), (1.3, 7.2), (1.3, 8.6), (-1.3, 8.6)])          # the panels over the side passages
K.relief('trim', 0.0, GY0, 0.0, -1.0, -0.1, 0.2, [(-2.4, 9.6), (2.4, 9.6), (2.4, 10.8), (-2.4, 10.8)])             # the plaque over the middle one
K.band('trim', GATE, GH - 1.6, GH - 0.9, 0.3)
K.cornice('trim', GATE, GH, out=0.7, h=0.9)
K.parapet(GATE, GH, closed=True, h=1.2, spacing=0.55, role='trim')
for x in (-10.9, -4.1, 4.1, 10.9):
    lathe(f'urn{x:+.0f}', M['ctTrim'], [(0.0, 0.0), (0.4 * S, 0.0), (0.4 * S, 0.3 * S), (0.55 * S, 0.7 * S), (0.3 * S, 1.1 * S), (0.45 * S, 1.3 * S), (0.0, 1.8 * S)],
          PL.p(x, GY0 + 0.25, GH + 1.2), segs=12, smooth=True)
for x in (-7.5, 0.0, 7.5):                                                # the passages again on the plaza side
    K.portal(x, GY1, 0.0, 4.8 if x == 0.0 else 2.6, 8.0 if x == 0.0 else 5.4, 0.0, 1.0, orders=1, shape='round', frame='trim', inner='shade', door='shade')

# ------------------------------------------------------------------ the clock tower, the belfry and the cupola
TY = -1.5
T1 = [(-3.6, TY - 3.6), (3.6, TY - 3.6), (3.6, TY + 3.6), (-3.6, TY + 3.6)]
K.box('yellow', -3.6, TY - 3.6, 3.6, TY + 3.6, GH - 0.5, 22.0)
FACES = (((-3.6, TY - 3.6), (3.6, TY - 3.6), (0.0, -1.0)), ((3.6, TY - 3.6), (3.6, TY + 3.6), (1.0, 0.0)),
         ((3.6, TY + 3.6), (-3.6, TY + 3.6), (0.0, 1.0)), ((-3.6, TY + 3.6), (-3.6, TY - 3.6), (-1.0, 0.0)))
for (ax, ay), (bx, by), (nx, ny) in FACES:
    K.pilasters(ax, ay, bx, by, 1, GH + 1.2, 21.4, w=0.8, out=0.3, role='trim')
    cx, cy = (ax + bx) / 2, (ay + by) / 2
    K.relief('trim', cx, cy, nx, ny, -0.1, 0.12, [(-2.5, 16.8), (2.5, 16.8), (2.5, 21.4), (-2.5, 21.4)])
    K.window(cx, cy, GH + 1.3, 1.3, 2.2, nx, ny, shape='round', frame='trim', glass='glass', sill=True, bars=False)
    c = PL.p(cx + nx * 0.2, cy + ny * 0.2, 19.1)
    rot = Matrix.Rotation(math.atan2(ny, nx) - math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
    cylinder(f'clockRing{cx:.0f}{cy:.0f}', M['ctIron'], 2.15 * S, 0.3 * S, (0, 0, 0), segs=32, matrix=Matrix.Translation(c) @ rot)
    face = c + Vector((nx, ny, 0)) * 0.12 * S
    cylinder(f'clockFace{cx:.0f}{cy:.0f}', M['ctClock'], 1.9 * S, 0.3 * S, (0, 0, 0), segs=32, matrix=Matrix.Translation(face) @ rot)
    hub = face + Vector((nx, ny, 0)) * 0.2 * S
    for ang, ln in ((0.35, 1.45), (2.3, 1.0)):
        tip = hub + (Vector((-ny, nx, 0)) * math.sin(ang) + Vector((0, 0, 1)) * math.cos(ang)) * ln * S
        bar(f'hand{cx:.0f}{cy:.0f}{ang:.1f}', M['ctIron'], hub, tip, 0.14 * S)
K.cornice('trim', T1, 22.6, out=0.6, h=0.8)
B1 = [(-2.9, TY - 2.9), (2.9, TY - 2.9), (2.9, TY + 2.9), (-2.9, TY + 2.9)]
K.box('yellow', -2.9, TY - 2.9, 2.9, TY + 2.9, 22.6, 28.4)
for (ax, ay), (bx, by), (nx, ny) in FACES:
    ax, ay, bx, by = ax * 2.9 / 3.6, TY + (ay - TY) * 2.9 / 3.6, bx * 2.9 / 3.6, TY + (by - TY) * 2.9 / 3.6
    K.pilasters(ax, ay, bx, by, 1, 22.6, 28.0, w=0.7, out=0.25, role='trim')
    K.window((ax + bx) / 2, (ay + by) / 2, 23.3, 2.1, 3.9, nx, ny, shape='round', frame='trim', glass='dark', sill=False, bars=False)
K.cornice('trim', B1, 29.0, out=0.5, h=0.7)
K.parapet(B1, 29.0, closed=True, h=0.9, spacing=0.5, role='trim')
for x, y in B1:
    lathe(f'belfryUrn{x:+.0f}{y:+.0f}', M['ctTrim'], [(0.0, 0.0), (0.3 * S, 0.0), (0.42 * S, 0.5 * S), (0.22 * S, 0.9 * S), (0.0, 1.3 * S)], PL.p(x, y, 29.9), segs=12, smooth=True)
K.dome(0.0, TY, 29.0, 1.9, 2.6, M['ctYellow'], ribs=8, rib_mat=M['ctTrim'], drum=1.6, drum_mat=M['ctYellow'], cornice_mat=M['ctTrim'], drum_windows=4,
       frame='trim', glass='dark', lantern_mat=M['ctTrim'], finial='ball', finial_mat=M['ctIron'], name='cupola')

# ------------------------------------------------------------------ the Plaza de los Coches: its statue and the colonial houses round it
K.box('trim', -1.6, 9.4, 1.6, 12.6, -0.1, 0.6)
K.box('coralDark', -1.0, 10.0, 1.0, 12.0, 0.6, 3.2)
K.cornice('trim', [(-1.0, 10.0), (1.0, 10.0), (1.0, 12.0), (-1.0, 12.0)], 3.5, out=0.25, h=0.4)
lathe('statue', M['ctBronze'], [(0.0, 0.0), (0.55 * S, 0.0), (0.45 * S, 1.0 * S), (0.6 * S, 1.5 * S), (0.35 * S, 2.0 * S), (0.22 * S, 2.2 * S), (0.3 * S, 2.5 * S),
                                (0.0, 2.75 * S)], PL.p(0.0, 11.0, 3.5), segs=16, smooth=True)


def casa(ax, ay, bx, by, nx, ny, depth, h, colour, arcade=False, boug=True):
    """A colonial house whose front runs from a to b facing (nx, ny): tall shuttered doors below (or an
    arcade), a wooden balcony along each upper floor under a little tiled roof, bougainvillea over them."""
    LEVELS = (5.2, 9.4)
    xs, ys = (ax, bx, ax - nx * depth, bx - nx * depth), (ay, by, ay - ny * depth, by - ny * depth)
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    outline = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box(colour, x0, y0, x1, y1, -0.2, h)
    K.band('trim', outline, -0.2, 0.6, 0.1)
    K.string_course('trim', outline, 4.6, out=0.2, h=0.3)
    K.cornice('trim', outline, h, out=0.45, h=0.6)
    K.hip('roof', x0, y0, x1, y1, h - 0.05, min(x1 - x0, y1 - y0) * 0.28)
    length = math.hypot(bx - ax, by - ay)
    tx, ty = (bx - ax) / length, (by - ay) / length
    n = max(2, int(length / 3.0))
    for k in range(n):
        t = (k + 0.5) / n
        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
        if arcade:
            K.opening('shade', px, py, 0.0, 2.3, 3.9, nx, ny, 'round', 0.5)
        else:
            K.window(px, py, 0.4, 1.3, 3.0, nx, ny, shape='rect', frame='trim', glass='door', sill=False, bars=False)
        for zf in LEVELS:
            K.window(px, py, zf + 0.1, 1.2, 2.5, nx, ny, shape='rect', frame='trim', glass='door', sill=False, bars=False)
    d = 1.1
    cx, cy = (ax + bx) / 2, (ay + by) / 2
    K.string_course('trim', outline, 8.8, out=0.2, h=0.3)
    for z in LEVELS:                                                     # a balcony on each upper floor
        K.side_prism('wood', cx, cy, nx, ny, length - 0.8, [(-0.1, z - 0.25), (d, z - 0.25), (d, z), (-0.1, z)])
        ends = [(ax + tx * 0.4 + nx * d, ay + ty * 0.4 + ny * d), (bx - tx * 0.4 + nx * d, by - ty * 0.4 + ny * d)]
        K.parapet(ends, z, h=1.0, spacing=0.28, role='wood')
        for k in range(n + 1):
            u = 0.4 + (length - 0.8) * k / n
            px, py = ax + tx * u + nx * d, ay + ty * u + ny * d
            K.box('wood', px - 0.08, py - 0.08, px + 0.08, py + 0.08, z, z + 2.7)
            K.side_prism('wood', ax + tx * u, ay + ty * u, nx, ny, 0.16, [(-0.1, z - 0.9), (0.1, z - 0.9), (d * 0.8, z - 0.25), (-0.1, z - 0.25)])
        K.side_prism('roof', cx, cy, nx, ny, length - 0.6, [(-0.1, z + 3.1), (d + 0.3, z + 2.6), (d + 0.3, z + 2.45), (-0.1, z + 2.95)])
        if boug:
            for _ in range(int(length * 1.6)):
                u = rng.uniform(0.4, length - 0.4)
                o = rng.uniform(d - 0.1, d + 0.5)
                K.blob('boug' if rng.random() < 0.7 else 'bougLeaf', ax + tx * u + nx * o, ay + ty * u + ny * o, z + rng.uniform(0.6, 3.0), rng.uniform(0.4, 0.75), 0.8)


x = -36.5
for k, w in enumerate((8.0, 9.0, 7.0, 9.0, 8.0, 8.0, 7.0, 9.0, 8.5)):                  # the row across the back of the plaza
    casa(x, 17.0, x + w, 17.0, 0.0, -1.0, 8.0, rng.choice((13.4, 14.2, 15.0)), f'h{k % 7}', arcade=k < 2, boug=k % 3 != 1)
    x += w
for sx in (-1.0, 1.0):                                                    # the rows down its sides, inside the walls
    for k, (ya, yb) in enumerate(((6.0, 11.5), (11.5, 17.0))):
        a, b = (ya, yb) if sx < 0 else (yb, ya)
        casa(sx * 26.0, a, sx * 26.0, b, -sx, 0.0, 8.0, rng.choice((13.4, 14.2)), f'h{(k + 3 + int(sx)) % 7}', arcade=sx < 0, boug=k == 1)

# ------------------------------------------------------------------ the Plaza de la Paz: royal palms, lamps, benches, people
FROND = bmesh.new()


def frond(bm, x, y, z, a, length, lift, droop):
    """A palm's frond: a strip folded down its middle, rising from the crown and arching over and down."""
    rows = []
    ca, sa = math.cos(a), math.sin(a)
    for i in range(9):
        t = i / 8
        r = length * t
        zc = z + lift * math.sin(math.pi * t * 0.8) - droop * t * t
        w = 0.75 * math.sin(math.pi * min(1.0, t * 1.1)) ** 0.7 + 0.05
        rows.append([bm.verts.new(PL.p(x + ca * r - sa * s * w, y + sa * r + ca * s * w, zc + (0.15 if s == 0 else -0.05))) for s in (-1, 0, 1)])
    for r0, r1 in zip(rows, rows[1:]):
        for j in range(2):
            bm.faces.new((r0[j], r0[j + 1], r1[j + 1], r1[j]))


for j, (x, y) in enumerate(PALMS):
    h = rng.uniform(13.5, 15.5)
    lathe(f'palm{j}', M['ctTrunk'], [(0.62 * S, 0.0), (0.5 * S, 1.5 * S), (0.46 * S, h * 0.5 * S), (0.42 * S, (h - 2.4) * S), (0.0, (h - 2.4) * S)], PL.p(x, y, 0.0),
          segs=12, smooth=True)
    lathe(f'crown{j}', M['ctCrown'], [(0.44 * S, 0.0), (0.5 * S, 1.2 * S), (0.36 * S, 2.3 * S), (0.0, 2.6 * S)], PL.p(x, y, h - 2.4), segs=12, smooth=True)
    for f in range(12):
        frond(FROND, x, y, h, 2 * math.pi * f / 12 + j, rng.uniform(4.2, 5.0), 1.0, 3.2)
    for f in range(5):
        frond(FROND, x, y, h + 0.1, 2 * math.pi * (f + 0.5) / 5 + j, 3.2, 1.8, 1.0)
finish('fronds', FROND, M['ctFrond'], smooth_all=True)
for x in (-33.0, -9.0, 9.0, 33.0):
    K.lamp(x, -20.0, 4.2, 'iron')
for x, y in ((-21.0, -20.5), (21.0, -20.5), (-9.0, -29.0), (9.0, -29.0)):
    K.box('wood', x - 1.0, y - 0.25, x + 1.0, y + 0.25, 0.4, 0.5)
    K.box('wood', x - 1.0, y + 0.15, x + 1.0, y + 0.25, 0.5, 1.0)
    for u in (-0.8, 0.8):
        K.box('iron', x + u - 0.05, y - 0.2, x + u + 0.05, y + 0.2, 0.0, 0.4)
spots = [(rng.uniform(-30.0, 30.0), rng.uniform(-31.0, -12.0)) for _ in range(16)] + [(rng.uniform(-18.0, 18.0), rng.uniform(7.0, 15.0)) for _ in range(6)]
K.people([s for s in spots if all(math.hypot(s[0] - px, s[1] - py) > 2.8 for px, py in PALMS) and math.hypot(s[0], s[1] - 11.0) > 2.5],
         PL.people_scale(), seed=1533)
K.build({'yellow': M['ctYellow'], 'trim': M['ctTrim'], 'coral': M['ctCoral'], 'coralDark': M['ctCoralDark'], 'shade': M['ctShade'], 'dark': M['ctDark'],
         'glass': M['ctGlass'], 'door': M['ctDoor'], 'wood': M['ctWood'], 'roof': M['ctRoof'], 'iron': M['ctIron'], 'lampGlass': M['ctLampGlass'],
         'boug': M['ctBoug'], 'bougLeaf': M['ctBougLeaf'], **{f'h{k}': M[f'ctHouse{k}'] for k in range(7)}})

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('cartagena')
