# The Monastery of Batalha in the high-quality look (hq.py), laid out in metres: the church of Santa Maria da
# Vitória in golden limestone, its tall narrow nave over the aisles, flying buttresses, pinnacles everywhere and
# openwork parapets round its flat stone terraces; the west front with its deep portal and great window; the
# Founder's Chapel at the south-west corner with its octagonal lantern; the transept, the chancel's polygonal end
# and its chapels; the roofless octagon of the Unfinished Chapels with its great stopped pillars and seven
# chapels round it; the Royal Cloister's arcades round its garden behind; the square paved in calçada with the
# equestrian statue of Nuno Álvares Pereira on its pedestal; the town's white houses, trees and people.
# Sourced stand-in: the rider is a CC BY 4.0 scan of an equestrian statue of Napoleon by Loïc Norgeot from Artec
# 3D's scan (_sources/equestrian-napoleon/), in bronze; no open scan of Nuno Álvares's own was found.
# Run: blender -b --factory-startup -P batalha.py -- batalha-1024.png 1024 batalha.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='lawn')
rng = random.Random(1385)
S = 0.0155              # metres to the tile's units
TURN = 24.0             # seen from the west-south-west: the west front, the Founder's Chapel to its right
OX = -14.0              # the plan's shift west on the base, so the Unfinished Chapels fit
RIDER_TURN = -56.0      # turns the scan (facing -y unturned) to face out of the square, west-south-west
RC = PLINTH_R * 0.995 / S
PS = 1.7 * S / 0.077    # a person's scale

M['stoneB'] = material('batalhaStone', '#d8b37c', 0.7, vary='#bf9862', vary_scale=14, bump=0.15, bump_scale=220)
M['stoneBDark'] = material('batalhaStoneDark', '#bd9762', 0.75, vary='#a8844f', vary_scale=14, bump=0.15, bump_scale=220)
M['portalShade'] = material('batalhaPortalShade', '#9a7746', 0.8, vary='#86663b', vary_scale=14, bump=0.15, bump_scale=220)
M['terraceB'] = material('batalhaTerrace', '#c9a874', 0.8, vary='#b39360', vary_scale=20, bump=0.1, bump_scale=200)
M['calcada'] = masonry('batalhaCalcada', '#e6e0d2', '#a9a292', scale=1 / (0.35 * S), rough=0.8, vary='#d8d1c0')
M['asphalt'] = material('batalhaRoad', '#5d5b58', 0.8, vary='#55534f', vary_scale=40)
M['bronzeB'] = material('batalhaBronze', '#4b4a3c', 0.45, vary='#5d6a52', vary_scale=30, metallic=0.7)
M['hedgeB'] = material('batalhaHedge', '#2f6a32', 0.85, vary='#3a7a3a', vary_scale=60, bump=0.3, bump_scale=300)
M['whiteHouse'] = material('batalhaHouse', '#f3efe6', 0.75, vary='#e6e0d3', vary_scale=30)
M['houseTrim'] = material('batalhaTrim', '#d9b067', 0.7)


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def cube(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def block(name, mat, x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    cube(bm, x0, x1, y0, y1, z0, z1)
    return finish(name, bm, mat, smooth_sides=False)


def spec(x, y, z, w, h, normal, shape='rect'):
    return (x * S, y * S, G + z * S, w * S, h * S, normal, shape)


def prism(name, mat, pts, z0, z1):
    bm = bmesh.new()
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])
    return finish(name, bm, mat, smooth_sides=False)


# ------------------------------------------------------------------ the ground: lawns, the calçada square, the road (west is -x)
ROAD_Y = -60.0


def in_rect(x, y, r, m=0.0):
    return r[0] - m < x < r[1] + m and r[2] - m < y < r[3] + m


def laid(X, Y):
    """A plan point as it lies on the base: shifted west and turned with the model."""
    x, y, t = (X + OX) * S, Y * S, math.radians(TURN)
    return (x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t))


# the lawn is the base's own turf; the square and the road are slabs on it, so the rim rises to them at the edge
SQUARE = slab('square', M['calcada'], [laid(X, Y) for X, Y in ((-78.0, -48.0), (36.0, -48.0), (36.0, -12.0), (-50.0, -12.0), (-50.0, 64.0), (-78.0, 64.0))], G - 0.0005, G + 0.0012)
ROAD = slab('road', M['asphalt'], [laid(X, Y) for X, Y in ((-200.0, ROAD_Y - 4.0), (200.0, ROAD_Y - 4.0), (200.0, ROAD_Y + 4.0), (-200.0, ROAD_Y + 4.0))], G - 0.0005, G + 0.0008)
for ob in (SQUARE, ROAD):      # their long clipped tops cut in a grid of small triangles: long thin slivers left pinholes showing the lawn
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for axis in (Vector((1, 0, 0)), Vector((0, 1, 0))):
        lo, hi = min(v.co.dot(axis) for v in bm.verts), max(v.co.dot(axis) for v in bm.verts)
        c = lo + 0.04
        while c < hi:
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=axis * c, plane_no=axis)
            c += 0.04
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY', ngon_method='BEAUTY')
    bm.to_mesh(ob.data)
    bm.free()
BEFORE = set(bpy.data.objects)

PIN = bmesh.new()
WIN, DARK, MULL = [], [], []


def pinnacle(x, y, z, h, w=1.0):
    """A Gothic pinnacle: a square shaft and its spire."""
    cube(PIN, x - w / 2, x + w / 2, y - w / 2, y + w / 2, z, z + h * 0.5)
    bmesh.ops.create_cone(PIN, cap_ends=True, segments=4, radius1=w * 0.78 * S, radius2=0.0, depth=h * 0.5 * S,
                          matrix=Matrix.Translation(P(x, y, z + h * 0.75)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))


def parapet(name, x0, y0, x1, y1, z, h=1.6):
    """An openwork parapet along a roof's edge: small pointed arches in a row."""
    n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 1.3))
    pts = [((x0 + (x1 - x0) * k / n) * S, (y0 + (y1 - y0) * k / n) * S) for k in range(n + 1)]
    arcade_path(name, M['stoneB'], pts, 0.4 * S, G + z * S, h * S, 0.42 * S, pointed=0.8)


def window(x, y, z, w, h, normal, mullions=2):
    """A tall pointed window with its stone mullions."""
    WIN.append(spec(x, y, z, w, h, normal, 'pointed'))
    nx, ny = normal
    for k in range(mullions):
        u = w * ((k + 1) / (mullions + 1) - 0.5)
        MULL.append(spec(x - ny * u, y + nx * u, z, 0.22, h - w * 0.45, normal))


# ------------------------------------------------------------------ the church: nave over its aisles, buttresses, flying buttresses
NW, NE = -50.0, 20.0    # the west front, and the crossing
block('nave', M['stoneB'], NW, NE, -4.0, 4.0, 0.0, 32.0)
block('naveTerrace', M['terraceB'], NW, NE, -4.0, 4.0, 31.9, 32.2)
for s in (-1, 1):
    block(f'aisle{s}', M['stoneB'], NW, NE, min(4.0 * s, 11.0 * s), max(4.0 * s, 11.0 * s), 0.0, 20.0)
    block(f'aisleTerrace{s}', M['terraceB'], NW, NE, min(4.0 * s, 11.0 * s), max(4.0 * s, 11.0 * s), 19.9, 20.2)
    parapet(f'aisleParapet{s}', NW, 11.0 * s, NE, 11.0 * s, 20.0)
    parapet(f'naveParapet{s}', NW, 4.0 * s, NE, 4.0 * s, 32.0)
    for k in range(11):
        x = NW + 3.2 + 6.4 * k
        if s == -1 and x < -29.0:
            continue        # the Founder's Chapel stands against the south aisle's west end
        block(f'buttress{s}{k}', M['stoneBDark'], x - 1.0, x + 1.0, min(11.0 * s, 13.6 * s), max(11.0 * s, 13.6 * s), 0.0, 22.0)
        pinnacle(x, 12.3 * s, 22.0, 6.5, 1.4)
        bar(f'flyer{s}{k}', M['stoneB'], P(x, 12.3 * s, 20.5), P(x, 4.6 * s, 28.0), 1.0 * S)
        pinnacle(x, 4.6 * s, 32.0, 5.5, 1.1)
        if k < 10:
            window(x + 3.2, 11.0 * s, 6.0, 3.0, 11.5, (0, s))
            window(x + 3.2, 4.0 * s, 21.5, 2.6, 8.5, (0, s), mullions=1)

# the west front: buttresses, the deep portal with its nested arches, the great window, the crowning parapet
for y in (-11.0, -5.2, 5.2, 11.0):
    top = 36.0 if abs(y) < 6 else 24.0
    block(f'westButtress{y}', M['stoneBDark'], NW - 2.4, NW, y - 1.1, y + 1.1, 0.0, top)
    pinnacle(NW - 1.2, y, top, 7.0, 1.5)
PX = NW - 1.6          # the porch's face, between the two middle buttresses
block('porch', M['stoneB'], PX, NW, -4.0, 4.0, 0.0, 14.5)
GABLE = bmesh.new()
add_prism(GABLE, [GABLE.verts.new(P(PX, y, z)) for y, z in ((-4.0, 14.5), (4.0, 14.5), (0.0, 18.8))],
          [GABLE.verts.new(P(NW, y, z)) for y, z in ((-4.0, 14.5), (4.0, 14.5), (0.0, 18.8))])
finish('porchGable', GABLE, M['stoneBDark'], smooth_sides=False)
pinnacle(PX + 0.4, 0.0, 18.4, 4.0, 0.9)
for k in range(6):
    w, h = 7.4 - k * 0.95, 13.4 - k * 1.05
    windows(f'portalArch{k}', (M['stoneBDark'], M['portalShade'])[k % 2], [spec(PX, 0.0, 0.0, w, h, (-1, 0), 'pointed')], depth=(0.3 + 0.12 * k) * S)
windows('portalDoor', M['door'], [spec(PX, 0.0, 0.0, 2.4, 5.4, (-1, 0), 'pointed')], depth=1.4 * S)
window(NW, 0.0, 18.5, 6.0, 11.0, (-1, 0), mullions=3)
for s in (-1, 1):
    window(NW, 8.1 * s, 7.0, 3.0, 10.0, (-1, 0))
parapet('westParapet', NW, -4.0, NW, 4.0, 32.0, h=2.2)
pinnacle(NW, 0.0, 34.2, 6.0, 1.3)

# the transept, the chancel's polygonal end and its chapels
block('transept', M['stoneB'], NE, 30.0, -16.0, 16.0, 0.0, 30.0)
block('transeptTerrace', M['terraceB'], NE, 30.0, -16.0, 16.0, 29.9, 30.2)
for s in (-1, 1):
    parapet(f'transeptParapet{s}', NE, 16.0 * s, 30.0, 16.0 * s, 30.0)
    window(25.0, 16.0 * s, 8.0, 4.0, 16.0, (0, s), mullions=3)
    pinnacle(30.0, 16.0 * s, 30.0, 6.0, 1.3)
    pinnacle(NE, 16.0 * s, 30.0, 6.0, 1.3)
APSE = [(30.0, -5.0), (40.0, -5.0), (44.0, -2.2), (44.0, 2.2), (40.0, 5.0), (30.0, 5.0)]
prism('chancel', M['stoneB'], APSE, 0.0, 28.0)
for (x0, y0), (x1, y1) in zip(APSE[1:-2], APSE[2:-1]):
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    n = Vector((y1 - y0, -(x1 - x0), 0)).normalized()
    if n.x * (mx - 36.0) + n.y * my < 0:
        n = -n          # outward, away from the chancel's middle
    window(mx, my, 6.0, 2.4, 17.0, (n.x, n.y), mullions=1)
    pinnacle(x0, y0, 28.0, 5.0, 1.0)
for s in (-1, 1):
    prism(f'chapels{s}', M['stoneB'], [(30.0, 5.0 * s), (30.0, 16.0 * s), (38.0, 16.0 * s), (41.0, 12.0 * s), (41.0, 5.0 * s)], 0.0, 19.0)
    window(35.0, 16.0 * s, 6.0, 2.2, 9.0, (0, s), mullions=1)

# ------------------------------------------------------------------ the Founder's Chapel and its octagonal lantern
FX0, FX1, FY0, FY1 = -50.0, -30.0, -31.0, -11.0
block('founder', M['stoneB'], FX0, FX1, FY0, FY1, 0.0, 21.0)
block('founderTerrace', M['terraceB'], FX0, FX1, FY0, FY1, 20.9, 21.2)
parapet('founderParapetS', FX0, FY0, FX1, FY0, 21.0)
parapet('founderParapetW', FX0, FY0, FX0, FY1, 21.0)
parapet('founderParapetE', FX1, FY0, FX1, FY1, 21.0)
for x, y in ((FX0, FY0), (FX1, FY0), (FX0, FY1), (-40.0, FY0), (FX0, -21.0)):
    block(f'founderButtress{x}{y}', M['stoneBDark'], x - 1.2, x + 1.2, y - 1.2, y + 1.2, 0.0, 23.0)
    pinnacle(x, y, 23.0, 6.5, 1.5)
for u in (-5.0, 5.0):
    window(-40.0 + u, FY0, 5.0, 3.6, 12.5, (0, -1), mullions=2)
    window(FX0, -21.0 + u, 5.0, 3.6, 12.5, (-1, 0), mullions=2)
LX, LY, LR = -40.0, -21.0, 6.2
OCT = [(LX + LR * math.cos(math.pi / 8 + k * math.pi / 4), LY + LR * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
prism('lantern', M['stoneB'], OCT, 20.0, 33.0)
prism('lanternCornice', M['stoneBDark'], [(LX + (LR + 0.5) * math.cos(math.pi / 8 + k * math.pi / 4), LY + (LR + 0.5) * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)], 32.2, 33.2)
cylinder('lanternRoof', M['terraceB'], (LR + 0.5) * S, 2.5 * S, (0, 0, 0), segs=8, r2=0.6 * S, matrix=Matrix.Translation(P(LX, LY, 33.2)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))
for k, (x, y) in enumerate(OCT):
    pinnacle(x, y, 33.0, 5.5, 1.0)
    a = math.pi / 4 + k * math.pi / 4
    window(LX + LR * math.cos(math.pi / 8) * math.cos(a), LY + LR * math.cos(math.pi / 8) * math.sin(a), 23.0, 2.2, 8.0, (math.cos(a), math.sin(a)), mullions=1)
for (x0, y0), (x1, y1) in zip(OCT, OCT[1:] + OCT[:1]):
    parapet(f'lanternParapet{x0:.0f}{y0:.0f}', x0, y0, x1, y1, 33.2, h=1.3)

# ------------------------------------------------------------------ the Unfinished Chapels: a roofless octagon of stopped pillars and seven chapels
block('vestibule', M['stoneB'], 44.0, 54.0, -5.0, 5.0, 0.0, 16.0)
UX, UY, UR = 68.0, 0.0, 11.0
for k in range(8):
    a = math.pi / 8 + k * math.pi / 4
    x, y = UX + UR * math.cos(a), UY + UR * math.sin(a)
    m = Matrix.Translation(P(x, y, 0.0)) @ Matrix.Rotation(a, 4, 'Z')
    box_m(f'pillar{k}', M['stoneBDark'], m @ Matrix.Translation((0, 0, 13.0 * S)), (3.6 * S, 3.2 * S, 26.0 * S))
    for j, h in enumerate((27.5, 29.0, 27.0)):
        cylinder(f'pillarShaft{k}{j}', M['stoneB'], 0.55 * S, h * S, (0, 0, 0), segs=10, matrix=m @ Matrix.Translation(((0.9 * j - 0.3) * S, -1.6 * S, 0)))
for k in range(8):
    if k == 3:
        continue        # the west side opens to the vestibule through the great portal
    a0, a1 = math.pi / 8 + k * math.pi / 4, math.pi / 8 + (k + 1) * math.pi / 4
    am = (a0 + a1) / 2
    poly = [(UX + (UR + 1.6) * math.cos(a0), UY + (UR + 1.6) * math.sin(a0)), (UX + 19.0 * math.cos(a0 + 0.12), UY + 19.0 * math.sin(a0 + 0.12)),
            (UX + 20.5 * math.cos(am), UY + 20.5 * math.sin(am)), (UX + 19.0 * math.cos(a1 - 0.12), UY + 19.0 * math.sin(a1 - 0.12)),
            (UX + (UR + 1.6) * math.cos(a1), UY + (UR + 1.6) * math.sin(a1))]
    prism(f'unfinishedChapel{k}', M['stoneB'], poly, 0.0, 13.0)
    parapet(f'unfinishedParapet{k}', poly[1][0], poly[1][1], poly[3][0], poly[3][1], 13.0, h=1.3)
    (ax, ay), (bx, by) = poly[1], poly[2]
    n = Vector((by - ay, -(bx - ax), 0)).normalized()
    if n.x * ((ax + bx) / 2 - UX) + n.y * ((ay + by) / 2 - UY) < 0:
        n = -n          # outward, away from the octagon
    window((ax + bx) / 2, (ay + by) / 2, 3.5, 2.0, 7.0, (n.x, n.y), mullions=1)
cylinder('octagonFloor', M['terraceB'], (UR + 2.0) * S / math.cos(math.pi / 8), 0.3 * S, (0, 0, 0), segs=8, matrix=Matrix.Translation(P(UX, UY, 0.0)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))

# ------------------------------------------------------------------ the Royal Cloister north of the nave: arcades round a garden, the chapter house
CX0, CX1, CY0, CY1 = -38.0, 12.0, 11.0, 58.0
D = 5.0
for name, x0, x1, y0, y1 in (('cloisterS', CX0, CX1, CY0, CY0 + D), ('cloisterN', CX0, CX1, CY1 - D, CY1), ('cloisterW', CX0, CX0 + D, CY0, CY1), ('cloisterE', CX1 - D, CX1, CY0, CY1)):
    block(name + 'Roof', M['terraceB'], x0, x1, y0, y1, 8.6, 9.0)
    block(name + 'Floor', M['stoneB'], x0, x1, y0, y1, 0.0, 0.3)
block('cloisterWallN', M['stoneB'], CX0, CX1, CY1 - 0.8, CY1, 0.0, 9.6)
block('cloisterWallW', M['stoneB'], CX0, CX0 + 0.8, CY0, CY1, 0.0, 9.6)
inner = [(CX0 + D, CY0 + D), (CX1 - D, CY0 + D), (CX1 - D, CY1 - D), (CX0 + D, CY1 - D)]
for k, ((x0, y0), (x1, y1)) in enumerate(zip(inner, inner[1:] + inner[:1])):
    n = max(3, int(math.hypot(x1 - x0, y1 - y0) / 4.8))
    pts = [((x0 + (x1 - x0) * j / n) * S, (y0 + (y1 - y0) * j / n) * S) for j in range(n + 1)]
    arcade_path(f'cloisterArcade{k}', M['stoneB'], pts, 0.9 * S, G, 8.6 * S, 1.9 * S, pointed=0.6, inward=True, closed_center=((CX0 + CX1) / 2 * S, (CY0 + CY1) / 2 * S))
    parapet(f'cloisterParapet{k}', x0, y0, x1, y1, 9.0, h=1.2)
HEDGE = bmesh.new()
gcx, gcy = (CX0 + CX1) / 2, (CY0 + CY1) / 2
for sx in (-1, 1):
    for sy in (-1, 1):
        xa, xb = sorted((gcx + sx * 1.6, gcx + sx * 16.0))
        ya, yb = sorted((gcy + sy * 1.6, gcy + sy * 15.0))
        cube(HEDGE, xa, xb, ya, yb, 0.0, 0.8)
finish('cloisterHedges', HEDGE, M['hedgeB'], smooth_sides=False)
for k, (x, y) in enumerate(((gcx - 8.5, gcy - 8.0), (gcx + 8.5, gcy - 8.0), (gcx - 8.5, gcy + 8.0), (gcx + 8.5, gcy + 8.0))):
    cypress(f'cloisterCypress{k}', x * S, y * S, 9.0 * S, 1.3 * S)
prism('lavabo', M['stoneB'], [(CX0 + D + 0.5 + 3.6 * math.cos(k * math.pi / 4), CY1 - D - 0.5 + 3.6 * math.sin(k * math.pi / 4)) for k in range(8)], 0.0, 7.5)
block('chapterHouse', M['stoneB'], CX1, 24.0, CY0, 31.0, 0.0, 17.0)
block('chapterHouseTerrace', M['terraceB'], CX1, 24.0, CY0, 31.0, 16.9, 17.2)
window(24.0, 21.0, 4.0, 5.0, 10.0, (1, 0), mullions=3)
parapet('chapterParapet', 24.0, CY0, 24.0, 31.0, 17.0)

# ------------------------------------------------------------------ Nuno Álvares Pereira on his tall pedestal in the square
NX, NY = -66.0, -26.0
pm = Matrix.Translation(P(NX, NY, 0.0)) @ Matrix.Rotation(math.radians(RIDER_TURN), 4, 'Z')
box_m('pedestalFoot', M['stoneBDark'], pm @ Matrix.Translation((0, 0, 0.6 * S)), (10.0 * S, 14.0 * S, 1.2 * S))
box_m('pedestal', M['stoneB'], pm @ Matrix.Translation((0, 0, 4.6 * S)), (7.0 * S, 11.0 * S, 6.8 * S))
box_m('pedestalCap', M['stoneBDark'], pm @ Matrix.Translation((0, 0, 8.3 * S)), (7.8 * S, 11.8 * S, 0.6 * S))
rider = import_model('equestrian-napoleon', 'riderSource')
stand_sourced(rider, cut=0.02, turn=RIDER_TURN, height=7.5 * S, z=0.0, mat=M['bronzeB'], report=False)
rider.matrix_world = Matrix.Translation(P(NX, NY, 8.6))

# ------------------------------------------------------------------ the town: white houses with tiled roofs, trees, people
HOUSES, ROOFS = bmesh.new(), bmesh.new()
HWIN, SPOTS = [], []
KEEP_OUT = [(-56.0, 92.0, -36.0, 66.0), (-78.0, 36.0, -48.0, -12.0), (-78.0, -50.0, -48.0, 66.0)]
for gx in range(-96, 116, 11):
    for gy in range(-100, 101, 10):
        x, y = gx + rng.uniform(-2.0, 2.0), gy + rng.uniform(-2.0, 2.0)
        w, d = rng.uniform(7.0, 10.5), rng.uniform(6.5, 8.5)
        if math.hypot(x + OX, y) + max(w, d) / 2 > RC - 2.0:
            continue
        if any(in_rect(x, y, r, max(w, d) / 2 + 2.0) for r in KEEP_OUT) or abs(y - ROAD_Y) < 8.0:
            continue
        if any(math.hypot(x - a, y - b) < (r + max(w, d) / 2) * 0.95 for a, b, r in SPOTS):
            continue
        if rng.random() < 0.25:
            continue
        SPOTS.append((x, y, max(w, d) / 2))
        storeys = rng.choice((1, 2, 2, 3))
        zt = 3.1 * storeys + 0.4
        cube(HOUSES, x - w / 2, x + w / 2, y - d / 2, y + d / 2, -0.2, zt)
        base = [ROOFS.verts.new(P(px, py, zt - 0.1)) for px, py in ((x - w / 2 - 0.4, y - d / 2 - 0.4), (x + w / 2 + 0.4, y - d / 2 - 0.4), (x + w / 2 + 0.4, y + d / 2 + 0.4), (x - w / 2 - 0.4, y + d / 2 + 0.4))]
        r_ = max(0.1, (w - d) / 2)
        top = [ROOFS.verts.new(P(px, py, zt + d * 0.24)) for px, py in ((x - r_, y - 0.05), (x + r_, y - 0.05), (x + r_, y + 0.05), (x - r_, y + 0.05))]
        add_prism(ROOFS, base, top)
        for f in range(storeys):
            for c in range(max(1, int(w / 3.0))):
                u = -w / 2 + w * (c + 0.5) / max(1, int(w / 3.0))
                HWIN.append(spec(x + u, y - d / 2, 1.0 + 3.1 * f, 1.0, 1.5, (0, -1)))
            for c in range(max(1, int(d / 3.0))):
                v = -d / 2 + d * (c + 0.5) / max(1, int(d / 3.0))
                HWIN.append(spec(x - w / 2, y + v, 1.0 + 3.1 * f, 1.0, 1.5, (-1, 0)))
finish('houses', HOUSES, M['whiteHouse'], smooth_sides=False)
finish('houseRoofs', ROOFS, M['terracotta'], smooth_sides=False)

finish('pinnacles', PIN, M['stoneB'], smooth_sides=False)
glazed('windows', WIN, M['stoneB'], depth=0.4 * S)
windows('mullions', M['stoneB'], MULL, depth=0.6 * S)
glazed('houseWindows', HWIN, M['houseTrim'], depth=0.25 * S)

for k, (x, y) in enumerate(((52.0, -30.0), (64.0, -40.0), (42.0, -44.0), (84.0, 26.0), (70.0, 40.0), (50.0, 46.0), (-60.0, 74.0), (80.0, -24.0), (12.0, -54.0), (-20.0, -54.0))):
    if math.hypot(x + OX, y) < RC - 6.0:
        tree(f'tree{k}', x * S, y * S, 10.0 * S, 4.2 * S, mat=('leaf', 'leafDark')[k % 2])
for k, (x, y) in enumerate(((-60.0, -16.0), (-58.0, -40.0), (-70.0, -4.0), (-66.0, -38.0), (-56.0, 30.0), (-20.0, -30.0), (0.0, -24.0), (-40.0, -40.0), (-66.0, 14.0), (-62.0, 46.0), (-54.0, 2.0), (-30.0, -20.0))):
    person(f'p{k}', x * S, y * S, rng.random() * 6.28, ('red', 'blue', 'yellow', 'white', 'green')[k % 5], scale=PS)

R = Matrix.Rotation(math.radians(TURN), 4, 'Z')
shift = Matrix.Translation((OX * S, 0.0, 0.0))
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ shift @ ob.matrix_world
render('batalha')
