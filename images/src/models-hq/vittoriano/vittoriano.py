# The Vittoriano in the high-quality look (hq.py), laid out in metres, from the Piazza Venezia: Rome's
# white marble monument to Victor Emmanuel II climbing in terraces from the square, the grand stairs to
# the Altar of the Fatherland (the goddess Roma before her gold mosaic, the Unknown Soldier's tomb with
# its two eternal flames and the flags), the stairs on either side up to the king on horseback in bronze
# on his tall pedestal, the broad stairs behind him to the long curved colonnade of sixteen Corinthian
# columns, the two propylaea at its ends crowned by bronze quadrigas, the fountains at the corners of
# the base, umbrella pines, the square's flowerbed, and people. Sculpture comes from scans (_sources/),
# as stand-ins: the king is the Napoleon rider (as at Sacré-Cœur), Roma the Madonnina in marble, and
# each quadriga is the Brandenburg Gate model's, cut from its gate (all CC BY 4.0, credited there).
# The groups of statues along the stairs and the colonnade's sixteen regions are left out.
# Run: blender -b --factory-startup -P vittoriano.py -- vittoriano-1024.png 1024 vittoriano.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(1620)
M['vMarble'] = material('vMarble', '#f1ede5', 0.42, vary='#e7e2d8', vary_scale=16, bump=0.05, bump_scale=140, sss=0.03)
M['vShade'] = material('vShade', '#ddd7cb', 0.48, vary='#d2ccbf', vary_scale=16, bump=0.05, bump_scale=140)
M['vRelief'] = banded(material('vRelief', '#e8e3d9', 0.5, vary='#d9d3c6', vary_scale=40, bump=0.25, bump_scale=60), 'Z', 60.0, strength=0.2)
M['vBronze'] = material('vBronze', '#45503f', 0.38, vary='#3a4536', vary_scale=14, metallic=0.85)
M['vMosaic'] = material('vMosaic', '#c99a3a', 0.35, vary='#b8862c', vary_scale=90, metallic=0.6, bump=0.15, bump_scale=300)
M['vDoor'] = material('vDoor', '#3b3a33', 0.5, metallic=0.5)
M['asphalt'] = material('vAsphalt', '#5b5d60', 0.8, vary='#535558', vary_scale=40)
M['flame'] = material('vFlame', '#ffb347', 0.5, emission=('#ff9a2e', 6.0))
M['pine'] = material('vPine', '#3f6b35', 0.85, vary='#4c7a3e', vary_scale=14, bump=0.35, bump_scale=90)
M['flagG'] = material('flagGreen', '#1f8a4c', 0.7)
M['flagR'] = material('flagRed', '#c8323a', 0.7)
# the square's dark sampietrini, so the white marble stands out from its ground
M['cobble'] = masonry('sampietrini', '#8a847b', '#67625b', scale=170, rough=0.85, vary='#7d776f')
bpy.data.objects['turf'].data.materials[0] = M['cobble']

S = 0.019               # metres to the tile's units
Z0 = G + 0.004
YO = 6.0                # the monument's middle, set back from the tile's middle (metres)


def P(x, y, z):
    return Vector((x * S, (y + YO) * S, Z0 + z * S))


def stairs(name, mat, x0, x1, y0, y1, z0, z1, n):
    """A flight of n steps climbing from (y0, z0) to (y1, z1) across x0..x1, as one solid."""
    dy, dz = (y1 - y0) / n, (z1 - z0) / n
    pts = [(y0, z0 - 0.02)]
    for k in range(n):
        pts += [(y0 + k * dy, z0 + (k + 1) * dz), (y0 + (k + 1) * dy, z0 + (k + 1) * dz)]
    pts += [(y1, z0 - 0.02)]
    bm = bmesh.new()
    add_prism(bm, [bm.verts.new(P(x0, y, z)) for y, z in pts], [bm.verts.new(P(x1, y, z)) for y, z in pts])
    return finish(name, bm, mat, smooth_sides=False)


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0004):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


BAL = bmesh.new()


def balustrade(x0, y0, x1, y1, z, gap=None):
    """A white balustrade along a terrace's edge: rails and turned balusters (none where `gap` (x0, x1) is)."""
    L = math.hypot(x1 - x0, y1 - y0)
    n = int(L / 0.7)
    for j in range(n):
        t = (j + 0.5) / n
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        if gap and gap[0] < x < gap[1]:
            continue
        bmesh.ops.create_cone(BAL, cap_ends=True, segments=6, radius1=0.16 * S, radius2=0.11 * S, depth=0.9 * S, matrix=Matrix.Translation(P(x, y, z + 0.6)))
    segs = [(x0, x1)] if not gap else [(x0, max(x0, gap[0])), (min(x1, gap[1]), x1)]
    for a, b in segs:
        if b - a < 0.5 and abs(y1 - y0) < 0.5:
            continue
        for zz, th in ((z + 0.12, 0.32), (z + 1.15, 0.36)):
            ya = y0 + (y1 - y0) * ((a - x0) / (x1 - x0) if x1 != x0 else 0)
            yb = y0 + (y1 - y0) * ((b - x0) / (x1 - x0) if x1 != x0 else 1)
            pa, pb = P(a, ya, zz), P(b, yb, zz)
            d = pb - pa
            rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
            bmesh.ops.create_cube(BAL, size=1.0, matrix=Matrix.Translation((pa + pb) / 2) @ rot @ Matrix.Diagonal((th * S, th * S, d.length, 1)))


BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the Piazza Venezia: its road and the flowerbed before the monument
slab('road', M['asphalt'], rect(0.0, (-66.0 + YO) * S, 4.0, 14.0 * S), Z0 - 0.003, Z0 + 0.05 * S, margin=0.03)
for k, x in enumerate(range(-64, 65, 9)):
    slab(f'laneMark{k}', M['white'], rect(x * S, (-66.0 + YO) * S, 4.5 * S, 0.35 * S), Z0 + 0.05 * S, Z0 + 0.1 * S, margin=0.05)
slab('bedKerb', M['vShade'], rect(0.0, (-76.0 + YO) * S, 30.0 * S, 6.0 * S), Z0 - 0.003, Z0 + 0.5 * S, margin=0.04)
slab('bed', M['lawn'], rect(0.0, (-76.0 + YO) * S, 29.0 * S, 5.0 * S), Z0 - 0.003, Z0 + 0.6 * S, margin=0.05)
for k in range(26):
    x, y = rng.uniform(-13.0, 13.0), rng.uniform(-78.0, -74.0)
    c = P(x, y, 0.7)
    if c.length < PLINTH_R - 0.08:
        lathe(f'bloom{k}', (M['red'], M['white'], M['yellow'])[k % 3], [(0.0, 0.0), (0.45 * S, 0.3 * S), (0.0, 0.6 * S)], c, segs=8, smooth=True)

# ------------------------------------------------------------------ the base: the grand stairs, its walls, the fountains at its corners
L1, L2, L3 = 9.0, 21.0, 30.0          # the terraces' heights
block('base', M['vMarble'], -60.0, -21.0, -42.0, 44.0, 0.0, L1)
block('baseR', M['vMarble'], 21.0, 60.0, -42.0, 44.0, 0.0, L1)
block('baseMiddle', M['vMarble'], -21.1, 21.1, -40.0, 44.0, 0.0, L1 - 0.02, bevel=0)
stairs('grandStairs', M['vMarble'], -20.0, 20.0, -58.0, -40.0, 0.0, L1, 18)
for sx in (-1, 1):
    block(f'stairCheek{sx}', M['vShade'], *sorted((sx * 20.0, sx * 23.0)), -58.0, -40.0, 0.0, 2.5)
    block(f'stairPier{sx}', M['vMarble'], *sorted((sx * 20.0, sx * 24.0)), -60.0, -54.0, 0.0, 6.0)
    block(f'stairPierCap{sx}', M['vShade'], *sorted((sx * 19.6, sx * 24.4)), -60.4, -53.6, 6.0, 6.8)
    # the fountain at the base's corner: a basin of water before a marble screen
    fx = sx * 44.0
    block(f'fountainScreen{sx}', M['vRelief'], fx - 12.0, fx + 12.0, -44.5, -42.0, 0.0, 8.0)
    block(f'fountainBasin{sx}', M['vShade'], fx - 14.0, fx + 14.0, -54.0, -44.0, 0.0, 1.4)
    block(f'fountainWater{sx}', M['water'], fx - 13.2, fx + 13.2, -53.2, -44.2, 0.0, 1.2, bevel=0)
    lathe(f'fountainBowl{sx}', M['vMarble'], [(r * S, z * S) for r, z in ((0.8, 0), (0.8, 2.6), (3.2, 3.0), (3.4, 3.6), (0.0, 3.4))], P(fx, -48.0, 1.0), segs=24, smooth=True)
balustrade(-60.0, -42.0, -24.0, -42.0, L1)
balustrade(24.0, -42.0, 60.0, -42.0, L1)
for sx in (-1, 1):
    balustrade(sx * 60.0, -42.0, sx * 60.0, 44.0, L1)

# ------------------------------------------------------------------ the second terrace: the Altar of the Fatherland, the side stairs, the flags
block('level2', M['vMarble'], -58.0, 58.0, -24.0, 44.0, L1 - 0.02, L2)
block('level2Cornice', M['vShade'], -58.6, 58.6, -24.6, -23.0, L2 - 0.9, L2 + 0.2)
for sx in (-1, 1):
    stairs(f'sideStairs{sx}', M['vMarble'], *sorted((sx * 19.0, sx * 31.0)), -40.0, -24.0, L1, L2, 22)
    block(f'sideStairCheek{sx}', M['vShade'], *sorted((sx * 31.0, sx * 33.0)), -40.0, -24.0, L1, L1 + 2.0)
    balustrade(sx * 33.0, -24.0, sx * 58.0, -24.0, L2)
    balustrade(sx * 58.0, -24.0, sx * 58.0, 44.0, L2)
# the altar: its relief wall, the aedicula with Roma before the gold, the tomb and its flames
block('altar', M['vRelief'], -17.0, 17.0, -31.0, -24.0, L1 - 0.02, L2 + 1.0)
block('altarCornice', M['vShade'], -17.6, 17.6, -31.6, -23.8, L2 + 1.0, L2 + 2.0)
block('aedicula', M['vMarble'], -6.0, 6.0, -32.4, -26.0, L1 + 2.0, L2 + 6.0)
block('aediculaGold', M['vMosaic'], -4.2, 4.2, -32.6, -30.0, L1 + 3.6, L2 + 3.4, bevel=0)
gable_roof('aediculaPediment', M['vMarble'], -6.6 * S, 6.6 * S, (-33.0 + YO) * S, (-26.0 + YO) * S, Z0 + (L2 + 6.0) * S, 2.6 * S, over=0.0, along='y')
for x in (-5.3, 5.3):
    column(f'aediculaColumn{x:.0f}', M['vMarble'], x * S, (-32.8 + YO) * S, Z0 + (L1 + 2.0) * S, (L2 + 4.0 - L1 - 2.0) * S, 0.55 * S)
block('tomb', M['vShade'], -4.0, 4.0, -36.0, -32.4, L1 - 0.02, L1 + 1.6)
block('romaBase', M['vShade'], -1.6, 1.6, -35.2, -32.5, L1 + 1.6, L1 + 3.72)
for sx in (-1, 1):
    lathe(f'brazier{sx}', M['vBronze'], [(r * S, z * S) for r, z in ((0.6, 0), (0.3, 0.4), (0.3, 1.6), (1.1, 2.2), (1.2, 2.6), (0.0, 2.5))], P(sx * 7.5, -35.5, L1), segs=16, smooth=True)
    lathe(f'flame{sx}', M['flame'], [(0.9 * S, 0.0), (0.6 * S, 0.8 * S), (0.0, 2.2 * S)], P(sx * 7.5, -35.5, L1 + 2.5), segs=12, smooth=True)
    cylinder(f'flagpole{sx}', M['steel'], 0.16 * S, 16.0 * S, P(sx * 13.0, -36.0, L1), segs=8)
    for k, mat in enumerate(('flagG', 'white', 'flagR')):
        box(f'flag{sx}{k}', M[mat], P(sx * (13.0 + 0.9 + 1.5 * k), -36.0, L1 + 14.4), (1.5 * S, 0.12 * S, 3.0 * S), bevel=0)
roma = import_model('madonnina', 'romaSource')
if roma is not None:
    stand_sourced(roma, cut=0.03, turn=0.0, height=6.8 * S, z=Z0 + (L1 + 3.7) * S, mat=M['vMarble'], report=False)
    roma.data.transform(Matrix.Translation(P(0.0, -33.9, 0) - Vector((0, 0, Z0))))

# ------------------------------------------------------------------ the king on horseback in bronze, on his tall pedestal
block('pedestal', M['vRelief'], -6.0, 6.0, -21.5, -11.5, L2 - 0.02, L2 + 11.0)
block('pedestalCap', M['vShade'], -6.6, 6.6, -22.1, -10.9, L2 + 11.0, L2 + 12.0)
block('pedestalFoot', M['vShade'], -7.0, 7.0, -22.5, -10.5, L2 - 0.02, L2 + 1.4)
king = import_model('equestrian-napoleon', 'kingSource')
if king is not None:
    stand_sourced(king, cut=0.02, turn=0.0, height=12.0 * S, z=Z0 + (L2 + 12.0) * S, mat=M['vBronze'], report=False)
    king.data.transform(Matrix.Translation(P(0.0, -16.5, 0) - Vector((0, 0, Z0))))

# ------------------------------------------------------------------ the portico's terrace and the broad stairs up to it
block('level3', M['vMarble'], -58.0, 58.0, -4.0, 44.0, L2 - 0.02, L3)
stairs('porticoStairs', M['vMarble'], -36.0, 36.0, -13.0, -4.0, L2, L3, 14)
for sx in (-1, 1):
    block(f'porticoStairCheek{sx}', M['vShade'], *sorted((sx * 36.0, sx * 38.5)), -13.0, -4.0, L2, L2 + 2.4)
    balustrade(sx * 38.5, -4.0, sx * 58.0, -4.0, L3)

# ------------------------------------------------------------------ the curved colonnade (concave to the square), the building behind it
CR, CC = 150.0, -138.0                 # its arc: radius and centre (y), so its ends come forward
TH = math.asin(42.0 / CR)


def arc_pt(r, t):
    return r * math.sin(t), CC + r * math.cos(t)


def arc_band(name, mat, r0, r1, z0, z1, n=40, t0=-TH, t1=TH):
    """A curved block between radii r0 and r1 of the colonnade's arc, from angle t0 to t1."""
    bm = bmesh.new()
    rings = []
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        ring = []
        for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1)):
            x, y = arc_pt(r, t)
            ring.append(bm.verts.new(P(x, y, z)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(4):
            bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return finish(name, bm, mat, smooth_sides=False)


arc_band('porticoFloor', M['vShade'], CR - 3.0, CR + 7.0, L3 - 0.02, L3 + 1.0)
arc_band('hallBehind', M['vMarble'], CR + 6.0, CR + 28.0, L3, L3 + 15.0)
arc_band('entablature', M['vMarble'], CR - 1.8, CR + 28.0, L3 + 15.9, L3 + 20.0)
arc_band('frieze', M['vRelief'], CR - 2.0, CR - 1.6, L3 + 16.4, L3 + 19.0, t0=-TH + 0.003, t1=TH - 0.003)
arc_band('cornice', M['vShade'], CR - 2.6, CR + 28.6, L3 + 20.0, L3 + 20.8)
arc_band('attic', M['vMarble'], CR - 1.6, CR + 2.0, L3 + 20.8, L3 + 23.6)
for k in range(16):
    t = -TH + 2 * TH * k / 15
    x, y = arc_pt(CR, t)
    column(f'portColumn{k}', M['vMarble'], x * S, (y + YO) * S, Z0 + (L3 + 1.0) * S, 14.9 * S, 0.8 * S, segs=16)
    # the attic's statue bases over each column
    xb, yb = arc_pt(CR - 0.4, t)
    block(f'regionBase{k}', M['vShade'], xb - 0.9, xb + 0.9, yb - 0.9, yb + 0.9, L3 + 23.6, L3 + 24.6, bevel=0.0002)
DOORS = []
for k in range(15):
    t = -TH + 2 * TH * (k + 0.5) / 15
    x, y = arc_pt(CR + 5.98, t)
    DOORS.append((x * S, (y + YO) * S, Z0 + (L3 + 1.0) * S, 3.2 * S, 8.5 * S, (-math.sin(t), -math.cos(t)), 'round'))
windows('portDoors', M['vDoor'], DOORS, depth=0.3 * S)

# ------------------------------------------------------------------ the propylaea at the colonnade's ends, each crowned by its quadriga
quadriga = import_model('brandenburg-gate', 'quadrigaSource')
qmesh = None
if quadriga is not None:
    stand_sourced(quadriga, cut=0.772, turn=0.0, height=10.5 * S, z=0.0, mat=M['vBronze'], report=False)
    qmesh = quadriga.data
    bpy.data.objects.remove(quadriga, do_unlink=True)
for sx in (-1, 1):
    x0, x1 = sorted((sx * 42.0, sx * 58.0))
    xm = (x0 + x1) / 2
    block(f'propPlinth{sx}', M['vShade'], x0 - 0.5, x1 + 0.5, -2.5, 34.0, L3 - 0.02, L3 + 1.4)
    block(f'propHall{sx}', M['vMarble'], x0 + 1.0, x1 - 1.0, 3.5, 34.0, L3 + 1.4, L3 + 16.0, bevel=0)
    for xx in (x0, x1 - 1.4):
        block(f'propSide{sx}{xx:.0f}', M['vMarble'], xx, xx + 1.4, -0.5, 34.0, L3 + 1.4, L3 + 16.0)
    windows(f'propDoor{sx}', M['vDoor'], [(xm * S, (3.48 + YO) * S, Z0 + (L3 + 1.4) * S, 5.0 * S, 10.0 * S, (0, -1), 'round')], depth=0.3 * S)
    for j in range(4):
        cx = x0 + 1.8 + (x1 - x0 - 3.6) * j / 3
        column(f'propColumn{sx}{j}', M['vMarble'], cx * S, (-1.0 + YO) * S, Z0 + (L3 + 1.4) * S, 14.6 * S, 0.75 * S, segs=16)
    block(f'propEntablature{sx}', M['vMarble'], x0 - 0.3, x1 + 0.3, -2.3, 34.3, L3 + 16.0, L3 + 20.0)
    block(f'propFrieze{sx}', M['vRelief'], x0 - 0.1, x1 + 0.1, -2.45, -2.1, L3 + 16.5, L3 + 19.2, bevel=0)
    block(f'propCornice{sx}', M['vShade'], x0 - 0.8, x1 + 0.8, -2.8, 34.8, L3 + 20.0, L3 + 20.95)
    block(f'propAttic{sx}', M['vMarble'], x0 + 0.4, x1 - 0.4, -1.6, 33.2, L3 + 20.8, L3 + 26.5)
    block(f'propInscription{sx}', M['vShade'], x0 + 1.6, x1 - 1.6, -1.75, -1.5, L3 + 22.6, L3 + 24.4, bevel=0)
    block(f'propAtticCap{sx}', M['vShade'], x0 + 0.1, x1 - 0.1, -1.9, 33.5, L3 + 26.5, L3 + 27.2)
    block(f'quadrigaBase{sx}', M['vMarble'], xm - 5.0, xm + 5.0, 3.0, 15.0, L3 + 27.2, L3 + 28.6)
    if qmesh is not None:
        q = bpy.data.objects.new(f'quadriga{sx}', qmesh.copy())
        bpy.context.scene.collection.objects.link(q)
        q.data.transform(Matrix.Translation(P(xm, 9.0, L3 + 28.55)))
    balustrade(x0 - 0.5, -2.5, x0 - 0.5, 34.0, L3 + 1.4) if sx < 0 else balustrade(x1 + 0.5, -2.5, x1 + 0.5, 34.0, L3 + 1.4)

# ------------------------------------------------------------------ cornice bands and blind niches on the terraces' plain walls
NICHES = []
for sx in (-1, 1):
    block(f'baseBand{sx}', M['vShade'], *sorted((sx * 24.0, sx * 60.6)), -42.6, -41.9, L1 - 1.0, L1 + 0.05)
    block(f'baseSideBand{sx}', M['vShade'], *sorted((sx * 59.9, sx * 60.6)), -42.6, 40.0, L1 - 1.0, L1 + 0.05)
    block(f'level2SideBand{sx}', M['vShade'], *sorted((sx * 57.9, sx * 58.6)), -24.6, 44.6, L2 - 0.9, L2 + 0.2)
    for j in range(3):
        NICHES.append((sx * (39.0 + 7.0 * j) * S, (-24.02 + YO) * S, Z0 + (L1 + 1.6) * S, 3.4 * S, 6.6 * S, (0, -1), 'round'))
    for y in range(-34, 42, 9):
        NICHES.append((sx * 60.02 * S, (y + YO) * S, Z0 + 1.8 * S, 2.6 * S, 4.6 * S, (sx, 0), 'round'))
        NICHES.append((sx * 58.02 * S, (y + 4.5 + YO) * S, Z0 + (L1 + 2.0) * S, 2.6 * S, 6.0 * S, (sx, 0), 'round'))
windows('niches', M['vShade'], NICHES, depth=0.4 * S)

# ------------------------------------------------------------------ the balustrades, umbrella pines beside the monument, people
finish('balustrades', BAL, M['vMarble'], smooth_sides=False)
for k, (x, y, h) in enumerate(((-66.0, 6.0, 20.0), (66.0, 12.0, 22.0), (-62.0, 30.0, 19.0), (63.0, 32.0, 18.0))):
    if math.hypot(x * S, (y + YO) * S) + 8.0 * S > PLINTH_R - 0.03:
        continue
    cylinder(f'pineTrunk{k}', M['trunk'], 0.9 * S, h * S, P(x, y, 0.0), segs=8, r2=0.6 * S)
    for a in (-0.5, 0.5):
        bar(f'pineBough{k}{a}', M['trunk'], P(x, y, h - 3.0), P(x + 4.0 * a, y + 2.0 * a, h + 0.2), 0.5 * S)
    blob_cloud(f'pineCrown{k}', M['pine'], [(P(x + 6.0 * math.cos(j * 2.4) * math.sqrt(j / 16), y + 6.0 * math.sin(j * 2.4) * math.sqrt(j / 16), h + rng.uniform(-0.3, 0.9)).to_tuple(), rng.uniform(2.6, 3.4) * S, 0.42) for j in range(16)])
for k in range(22):
    if k < 10:
        x, y, z = rng.uniform(-30.0, 30.0), rng.uniform(-62.0, -59.0), 0.0
    elif k < 16:
        x, y, z = rng.uniform(-14.0, 14.0), rng.uniform(-40.0, -37.0), L1
    else:
        x, y, z = rng.uniform(-30.0, 30.0), rng.uniform(-3.0, 2.0), L3
    c = P(x, y, z)
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white')[k % 5], z=c.z, scale=1.3)

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('vittoriano')
