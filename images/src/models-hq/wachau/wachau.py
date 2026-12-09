# Melk Abbey in the high-quality look (hq.py), laid out in metres (its length shortened), from the Danube:
# the Baroque Benedictine abbey on its rock above the river, in ochre yellow and white under green copper:
# the church's west front between its two towers and their Baroque helmets, the great dome and lantern
# over the crossing, the curved terrace wing with its open arch joining the library and the Marble Hall
# before the church, the long imperial wing along the cliff with its middle pavilion and the courtyard
# wings behind; the rock's cliffs, trees on its slopes, the town of Melk's houses at its foot, the river.
# Run: blender -b --factory-startup -P wachau.py -- wachau-1024.png 1024 wachau.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='grass')
rng = random.Random(1736)
M['ochre'] = material('mkOchre', '#eac46a', 0.7, vary='#dfb85e', vary_scale=18, bump=0.05, bump_scale=200)
M['trim'] = material('mkTrim', '#f4efe3', 0.6, vary='#ebe4d4', vary_scale=18, bump=0.04, bump_scale=200)
M['cu'] = material('mkCopper', '#7fae97', 0.5, vary='#8dbba4', vary_scale=10, bump=0.05, metallic=0.25)
M['cuX'] = banded(material('mkCopperX', '#7fae97', 0.5, vary='#8dbba4', vary_scale=10, metallic=0.25), 'X', 220.0, strength=0.25)
M['cuY'] = banded(material('mkCopperY', '#7fae97', 0.5, vary='#8dbba4', vary_scale=10, metallic=0.25), 'Y', 220.0, strength=0.25)
M['mkShadow'] = material('mkShadow', '#433d33', 0.9)
M['mkGlass'] = material('mkGlass', '#4b5f70', 0.4, vary='#58707f', vary_scale=4)
M['cliff'] = material('mkCliff', '#a29683', 0.85, vary='#857b6b', vary_scale=3, bump=0.55, bump_scale=26)
M['court'] = material('mkCourt', '#d9cdb2', 0.85, vary='#cbbd9f', vary_scale=40, bump=0.2, bump_scale=300)
M['tile'] = banded(material('mkTile', '#a5553a', 0.7, vary='#924a33', vary_scale=12, bump=0.12, bump_scale=200), 'Z', 380.0, strength=0.25)
TOWN = [material(f'mkTown{k}', c, 0.8, vary=c, vary_scale=30, bump=0.06, bump_scale=200) for k, c in enumerate(('#f1e6cf', '#ecd7a8', '#f4eee2', '#e6cfa6', '#efdcbc'))]
bpy.data.objects['turf'].data.materials[0] = M['water']

S = 0.0180             # metres to the tile's units
Z0 = G + 0.004
XO, YO = 16.0, 4.0      # the scene's middle
H = 24.0               # the rock's height over the river


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0003):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cubes(bm, centre, size, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(centre) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((size[0], size[1], size[2], 1)))


BEFORE = set(bpy.data.objects)
WIN, DARK, TRIM = [], [], bmesh.new()
R_MAX = (PLINTH_R - 0.05) / S


def win(x, y, z, w, h, nrm, shape='rect', dark=False):
    c = P(x, y, 0)
    (DARK if dark else WIN).append((c.x, c.y, Z0 + z * S, w * S, h * S, nrm, shape))


def wing(name, x0, x1, y0, y1, z0, h, faces, roof='x', bays=3.6, rise=6.0):
    """An abbey wing: ochre walls, a white cornice and pilasters, rows of windows on the faces asked for,
    and its copper roof (hipped)."""
    block(name, M['ochre'], x0, x1, y0, y1, z0, z0 + h)
    block(name + 'Cornice', M['trim'], x0 - 0.4, x1 + 0.4, y0 - 0.4, y1 + 0.4, z0 + h - 0.6, z0 + h + 0.4, bevel=0)
    block(name + 'Plinth', M['trim'], x0 - 0.25, x1 + 0.25, y0 - 0.25, y1 + 0.25, z0 - 0.1, z0 + 2.4, bevel=0)
    c = P((x0 + x1) / 2, (y0 + y1) / 2, 0)
    hip_roof(name + 'Roof', M['cu'], c.x, c.y, Z0 + (z0 + h + 0.35) * S, (x1 - x0 + 0.6) * S, (y1 - y0 + 0.6) * S, rise * S, over=0.0)
    for nx, ny in faces:
        span = (x1 - x0) if ny else (y1 - y0)
        n = max(1, int(span / bays))
        for k in range(n + 1):
            u = k / n
            x, y = (x0 + (x1 - x0) * u, y0 if ny < 0 else y1) if ny else (x0 if nx < 0 else x1, y0 + (y1 - y0) * u)
            cubes(TRIM, P(x + nx * 0.15, y + ny * 0.15, z0 + h / 2), ((0.5 if ny else 0.5) * S if ny else 0.5 * S, 0.5 * S if ny else 0.5 * S, (h - 1.0) * S))
        for row in range(int((h - 3.0) / 4.0)):
            for k in range(n):
                u = (k + 0.5) / n
                x, y = (x0 + (x1 - x0) * u, y0 if ny < 0 else y1) if ny else (x0 if nx < 0 else x1, y0 + (y1 - y0) * u)
                win(x + nx * 0.05, y + ny * 0.05, z0 + 3.0 + 4.0 * row, 1.4, 2.4, (nx, ny))


def helmet(name, x, y, z, r):
    """A Baroque tower helmet: a bell-shaped cap, a lantern, a bulb, a spike and a cross."""
    lathe(name, M['cu'], [(p * r * S, q * r * S) for p, q in ((1.08, 0.0), (1.08, 0.12), (0.95, 0.2), (1.02, 0.55), (0.8, 0.95), (0.42, 1.25),
                                                              (0.42, 1.95), (0.55, 2.05), (0.58, 2.35), (0.35, 2.7), (0.15, 3.0), (0.12, 3.35), (0.0, 3.6))],
          P(x, y, z), segs=16, smooth=True)
    lathe(name + 'Ball', M['gold'], [(0.0, 0.0), (0.18 * r * S, 0.1 * r * S), (0.0, 0.35 * r * S)], P(x, y, z + 3.55 * r), segs=12, smooth=True)
    cylinder(name + 'Cross', M['gold'], 0.05 * r * S, 1.0 * r * S, P(x, y, z + 3.85 * r), segs=6)
    box(name + 'CrossBar', M['gold'], P(x, y, z + 4.55 * r), (0.5 * r * S, 0.1 * r * S, 0.1 * r * S), bevel=0)


# ------------------------------------------------------------------ the rock, the river bank, the town at its foot
def edge(y, wiggle, x0=-140.0, x1=140.0, n=40):
    """The cliff's foot or top along the river: a wavering line, then back round the tile."""
    pts = [(x0 + (x1 - x0) * k / n, y + wiggle * math.sin(k * 1.7) + wiggle * 0.5 * math.sin(k * 4.1)) for k in range(n + 1)]
    return [((x + XO) * S, (yy + YO) * S) for x, yy in pts + [(x1, 140.0), (x0, 140.0)]]


slab('bank', M['grass'], edge(-56.0, 1.2), G - 0.002, Z0 - 0.0002)
for k, (y, z, wig) in enumerate(((-44.0, 5.0, 1.6), (-41.0, 12.0, 1.4), (-38.0, H, 1.0))):
    slab(f'rock{k}', M['cliff'], edge(y, wig), Z0 - 0.003, Z0 + z * S)
slab('plateau', M['lawn'], edge(-37.4, 1.0), Z0 + (H - 0.05) * S, Z0 + (H + 0.12) * S)
k = 0
for x0 in range(4, 76, 9):
    for row, (y0, d) in enumerate(((-55.0, 8.0),)):
        x1 = x0 + rng.uniform(7.0, 8.4)
        if max(math.hypot(x + XO, y + YO) for x in (x0, x1) for y in (y0 - 4.0, y0 + d)) > R_MAX - 1.0:
            continue
        h = rng.uniform(8.0, 12.0)
        block(f'town{k}', TOWN[k % len(TOWN)], x0, x1, y0, y0 + d, 0.0, h)
        gable_roof(f'townRoof{k}', M['tile'], (x0 - 0.3 + XO) * S, (x1 + 0.3 + XO) * S, (y0 - 0.3 + YO) * S, (y0 + d + 0.3 + YO) * S, Z0 + (h - 0.05) * S, 4.0 * S, over=0.0, along='x')
        for q in range(int((x1 - x0) / 2.8)):
            for zz in range(int((h - 1.0) / 3.2)):
                win(x0 + 1.4 + 2.8 * q, y0 - 0.05, 1.0 + 3.2 * zz, 1.0, 1.6, (0, -1))
        k += 1
for j, (x, y, h, z) in enumerate(((-70.0, -50.0, 9.0, 0.0), (-50.0, -51.0, 10.0, 0.0), (-30.0, -50.0, 9.0, 0.0), (-12.0, -51.0, 10.0, 0.0),
                                   (-60.0, 44.0, 10.0, H), (-30.0, 46.0, 11.0, H), (0.0, 46.0, 10.0, H), (30.0, 44.0, 11.0, H), (55.0, 36.0, 10.0, H),
                                   (-90.0, 24.0, 9.0, H))):
    c = P(x, y, z)
    if math.hypot(c.x, c.y) + 4.0 * S > PLINTH_R - 0.05:
        continue
    tree(f'tree{j}', c.x, c.y, h=h * S, r=4.0 * S, mat='leafDark' if j % 2 else 'leaf', z=c.z)

# ------------------------------------------------------------------ the west: the Marble Hall and library wings, and the curved terrace wing between them
Z = H
wing('marbleHall', -76.0, -54.0, -30.0, -16.0, Z, 18.0, ((0, -1), (-1, 0)))
wing('library', -76.0, -54.0, 16.0, 30.0, Z, 18.0, ((-1, 0),))
slab('westCourt', M['court'], [((x + XO) * S, (y + YO) * S) for x, y in ((-76.0, -16.0), (-50.0, -16.0), (-50.0, 16.0), (-76.0, 16.0))], Z0 + (H + 0.08) * S, Z0 + (H + 0.2) * S)
TERR = bmesh.new()
for k in range(17):                          # the terrace wing: an arc of low walls with its balustrade
    a0, a1 = math.radians(100 + 160 * k / 17), math.radians(100 + 160 * (k + 1) / 17)
    am = (a0 + a1) / 2
    cx, cy, rr = -66.0, 0.0, 17.5
    if k in (8,):
        continue
    x, y = cx + rr * math.cos(am), cy + rr * math.sin(am)
    cubes(TERR, P(x, y, Z + 4.5), (rr * (a1 - a0) * S + 0.3 * S, 3.0 * S, 9.0 * S), am + math.pi / 2)
    cubes(TRIM, P(x, y, Z + 9.4), (rr * (a1 - a0) * S + 0.3 * S, 3.4 * S, 1.0 * S), am + math.pi / 2)
    win(x + 1.55 * math.cos(am), y + 1.55 * math.sin(am), Z + 2.4, 1.4, 4.6, (math.cos(am), math.sin(am)), shape='round', dark=True)
finish('terraceWing', TERR, M['ochre'], smooth_sides=False)
block('terraceArch', M['ochre'], -85.2, -81.8, -4.6, 4.6, Z, Z + 12.0)
block('terraceArchCornice', M['trim'], -85.6, -81.6, -5.0, 5.0, Z + 11.6, Z + 12.5, bevel=0)
win(-85.25, 0.0, Z, 5.0, 9.0, (-1, 0), shape='round', dark=True)
bm = bmesh.new()
tri = [(-5.0, Z + 12.4), (5.0, Z + 12.4), (0.0, Z + 15.0)]
add_prism(bm, [bm.verts.new(P(-85.6, y, z)) for y, z in tri], [bm.verts.new(P(-82.0, y, z)) for y, z in tri])
finish('terracePediment', bm, M['trim'], smooth_sides=False)

# ------------------------------------------------------------------ the church: the west front, its towers and helmets, the nave, the dome
FX = -50.0                  # the west front's face
block('westFront', M['ochre'], FX, FX + 6.0, -13.0, 13.0, Z, Z + 32.0)
for u in (-6.5, 6.5):
    block(f'frontPilaster{u:.0f}', M['trim'], FX - 0.6, FX + 0.2, u - 0.8, u + 0.8, Z, Z + 31.0, bevel=0)
win(FX - 0.05, 0.0, Z + 1.0, 3.6, 7.0, (-1, 0), shape='round', dark=True)
win(FX - 0.05, 0.0, Z + 12.0, 4.0, 7.0, (-1, 0), shape='round')
win(FX - 0.05, 0.0, Z + 22.0, 3.2, 5.0, (-1, 0), shape='round')
block('frontCornice', M['trim'], FX - 0.8, FX + 6.0, -13.4, 13.4, Z + 31.6, Z + 32.6, bevel=0)
bm = bmesh.new()
sec = [(-6.0, Z + 32.5), (6.0, Z + 32.5), (3.0, Z + 37.5), (0.0, Z + 39.5), (-3.0, Z + 37.5)]
add_prism(bm, [bm.verts.new(P(FX, y, z)) for y, z in sec], [bm.verts.new(P(FX + 5.0, y, z)) for y, z in sec])
finish('frontGable', bm, M['ochre'], smooth_sides=False)
for sy in (-1, 1):
    ty = sy * 10.0
    block(f'tower{sy}', M['ochre'], FX, FX + 6.5, ty - 3.4, ty + 3.4, Z, Z + 45.0)
    block(f'towerCornice{sy}', M['trim'], FX - 0.5, FX + 7.0, ty - 3.9, ty + 3.9, Z + 44.6, Z + 45.6, bevel=0)
    for cy in (ty - 3.4, ty + 3.4):
        block(f'towerPilaster{sy}{cy:.0f}', M['trim'], FX - 0.4, FX + 0.2, cy - 0.6, cy + 0.6, Z, Z + 44.6, bevel=0)
    win(FX - 0.05, ty, Z + 34.0, 2.2, 6.4, (-1, 0), shape='round', dark=True)
    win(FX + 3.25, ty + sy * 3.45, Z + 34.0, 2.2, 6.4, (0, sy), shape='round', dark=True)
    win(FX - 0.05, ty, Z + 18.0, 1.6, 4.0, (-1, 0), shape='round')
    for nx, ny in ((-1, 0), (0, sy)):
        n = Vector((nx, ny, 0))
        c = P(FX - 0.3 if nx else FX + 3.25, ty if nx else ty + sy * 3.7, Z + 28.0)
        cylinder(f'clock{sy}{nx}', M['white'], 1.4 * S, 0.3 * S, (0, 0, 0), segs=24, matrix=Matrix.Translation(c) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4())
    helmet(f'helmet{sy}', FX + 3.25, ty, Z + 45.5, 4.2)
NX0, NX1 = FX + 6.0, 6.0
block('nave', M['ochre'], NX0 - 0.5, NX1, -11.0, 11.0, Z, Z + 28.0)
gable_roof('naveRoof', M['cuX'], (NX0 + XO) * S, (NX1 + XO) * S, (-11.6 + YO) * S, (11.6 + YO) * S, Z0 + (Z + 27.9) * S, 7.0 * S, over=0.0, along='x')
for x in [NX0 + 4.0 + 6.0 * k for k in range(7)]:
    for sy in (-1, 1):
        win(x, sy * 11.05, Z + 14.0, 2.4, 7.0, (0, sy), shape='round')
        block(f'navePilaster{sy}{x:.0f}', M['trim'], x - 3.4, x - 2.6, *sorted((sy * 11.0, sy * 11.4)), Z, Z + 27.5, bevel=0)
block('transept', M['ochre'], -6.0, 10.0, -17.0, 17.0, Z, Z + 28.0)
gable_roof('transeptRoof', M['cuY'], (-6.4 + XO) * S, (10.4 + XO) * S, (-17.4 + YO) * S, (17.4 + YO) * S, Z0 + (Z + 27.9) * S, 6.0 * S, over=0.0, along='y')
DX = 2.0
lathe('drum', M['ochre'], [(8.5 * S, 0.0), (8.5 * S, 12.0 * S), (9.1 * S, 12.0 * S), (9.1 * S, 13.0 * S), (0.0, 13.0 * S)], P(DX, 0.0, Z + 27.0), segs=32)
for j in range(8):
    a = 2 * math.pi * j / 8 + math.pi / 8
    win(DX + 8.55 * math.cos(a), 8.55 * math.sin(a), Z + 30.0, 2.0, 5.6, (math.cos(a), math.sin(a)), shape='round')
    cubes(TRIM, P(DX + 8.6 * math.cos(a - math.pi / 8), 8.6 * math.sin(a - math.pi / 8), Z + 33.0), (1.0 * S, 1.0 * S, 11.6 * S), a - math.pi / 8)
lathe('dome', M['cu'], [(9.0 * S, 0.0), (8.6 * S, 3.0 * S), (7.4 * S, 6.0 * S), (5.0 * S, 8.6 * S), (2.2 * S, 9.8 * S), (0.0, 10.0 * S)], P(DX, 0.0, Z + 39.9), segs=32, smooth=True)
helmet('lantern', DX, 0.0, Z + 49.0, 2.6)

# ------------------------------------------------------------------ the long imperial wing along the cliff, the courtyard wings behind
wing('kaiserWing', NX1 - 40.0, 50.0, -34.0, -20.0, Z, 20.0, ((0, -1), (1, 0)))
block('pavilion', M['ochre'], 18.0, 34.0, -35.2, -20.0, Z, Z + 24.0)
block('pavilionCornice', M['trim'], 17.6, 34.4, -35.6, -20.0, Z + 23.6, Z + 24.6, bevel=0)
bm = bmesh.new()
tri = [(18.0, Z + 24.5), (34.0, Z + 24.5), (26.0, Z + 28.5)]
add_prism(bm, [bm.verts.new(P(x, -35.4, z)) for x, z in tri], [bm.verts.new(P(x, -28.0, z)) for x, z in tri])
finish('pavilionPediment', bm, M['trim'], smooth_sides=False)
hip_roof('pavilionRoof', M['cu'], P(26.0, -25.0, 0).x, P(26.0, -25.0, 0).y, Z0 + (Z + 24.4) * S, 16.6 * S, 10.0 * S, 4.0 * S, over=0.0)
for u in (19.0, 33.0):
    cubes(TRIM, P(u, -35.35, Z + 12.0), (1.0 * S, 0.5 * S, 22.0 * S))
wing('southWing', NX1 - 40.0, 50.0, 20.0, 34.0, Z, 20.0, ((1, 0),))
wing('eastWing', 38.0, 50.0, -20.0, 20.0, Z, 20.0, ((1, 0),))
wing('crossWing', 10.0, 22.0, -20.0, 20.0, Z, 18.0, ())
slab('courtyard', M['court'], [((x + XO) * S, (y + YO) * S) for x, y in ((22.0, -20.0), (38.0, -20.0), (38.0, 20.0), (22.0, 20.0))], Z0 + (H + 0.08) * S, Z0 + (H + 0.2) * S)

finish('trim', TRIM, M['trim'], smooth_sides=False)
glazed('windows', WIN, M['trim'], glass=M['mkGlass'], depth=0.25 * S, bars=False)
windows('openings', M['mkShadow'], DARK, depth=0.3 * S)
for j in range(10):
    x, y = rng.uniform(-74.0, -54.0), rng.uniform(-12.0, 12.0)
    c = P(x, y, H + 0.2)
    person(f'p{j}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white')[j % 5], z=c.z, scale=1.3)

R = Matrix.Rotation(math.radians(25.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('wachau')
