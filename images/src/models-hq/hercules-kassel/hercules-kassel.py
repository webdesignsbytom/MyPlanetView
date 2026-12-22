# The Hercules monument in Kassel's Bergpark Wilhelmshöhe in the high-quality look (hq.py, parts.py), laid
# out in metres on its hilltop: the Octagon, the "giants' castle", its ring of three storeys round the
# courtyard in brown-grey tuff: the rough grotto storey with its great round arches, the middle storey's
# arcades and the top storey's arches between pilasters, the four projecting bays, the cornices and the
# balustraded viewing platform, the courtyard's reservoir; on the platform's east side the square plinth
# and the steep coursed pyramid, the pedestal and the copper Hercules on top, facing down the hill; below
# it the horseshoe of the trick-water grotto with its niches round the artichoke basin and its fountain,
# the rock face over the giant's-head basin, and the great cascades running down the slope, the main
# cascade between its two side cascades and the stairs either side, the basin half-way down, foam at
# every step; the Bergpark's woods either side, the gravel terrace and lawns, and people.
# Sourced stand-in (the real statue has no open scan): Hercules is the scanned St Cyril (_sources/st-cyril/,
# matousekfoto, CC BY 4.0) in copper.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P hercules-kassel.py -- hercules-kassel-1024.png 1024 hercules-kassel.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1717)
PL = Plan(0.024, origin=(0.0, 0.0))
S = PL.S

M['hkTuff'] = cavity(rubble('hkTuff', '#8f8673', '#6b6455', 1.5, 0.85, S, vary='#857c69'), 0.03, 0.45)
M['hkAshlar'] = cavity(ashlar('hkAshlar', '#a0988a', '#7b7466', '#958d7d', 1.3, 0.65, S), 0.02, 0.5)
M['hkTrim'] = cavity(material('hkTrim', '#b8af9c', 0.7, vary='#aca390', vary_scale=14, bump=0.1, bump_scale=200), 0.02, 0.5)
M['hkPyramid'] = cavity(ashlar('hkPyramid', '#958d7b', '#6f6859', '#8a8271', 1.2, 0.6, S), 0.02, 0.5)
M['hkShade'] = material('hkShade', '#2e2a25', 0.9)
M['hkCopper'] = material('hkCopper', '#4f7768', 0.45, vary='#5f8878', vary_scale=40, metallic=0.5)
M['hkWater'] = material('hkWater', '#9cc6d6', 0.08, vary='#b5d8e3', vary_scale=6, coat=0.8, bump=0.05, bump_scale=60)
M['hkFoam'] = material('hkFoam', '#f1f5f6', 0.4, vary='#e2ebee', vary_scale=40)
M['hkRock'] = cavity(material('hkRock', '#7c7464', 0.9, vary='#6b6456', vary_scale=10, bump=0.6, bump_scale=60), 0.03, 0.45)
M['hkGrass'] = material('hkGrass', '#6d9b46', 0.9, vary='#5f8e3c', vary_scale=12, bump=0.3, bump_scale=200)
M['hkWood'] = material('hkWood', '#557a36', 0.95, vary='#4b6d2f', vary_scale=10, bump=0.4, bump_scale=160)
M['hkGravel'] = material('hkGravel', '#cbbfa5', 0.95, vary='#bdb196', vary_scale=30, bump=0.4, bump_scale=300)
M['hkPool'] = material('hkPool', '#7fa9b8', 0.08, vary='#90b8c6', vary_scale=6, coat=0.8)

H0 = 9.0                       # the hilltop's level
OCY = 20.0                     # the Octagon's middle
AP = 35.0                      # its outer apothem (70 m across)
AI = 22.0                      # the courtyard's
FY = OCY - AP                  # its front (east) face
Y1 = -61.4                     # where the cascades run off the base
SLOPE = (H0 + 2.3) / (FY - 3.0 - Y1)
GX, GY, GR = 0.0, FY - 9.0, 8.0   # the grotto's horseshoe
Y0 = GY - 6.5                  # the great cascades' top
Z0 = H0 + (Y0 - FY + 3.0) * SLOPE
PLATEAU, COURT = Z0 + 0.3, Z0 + 1.7


def octagon(ap, cy=OCY):
    rc = ap / math.cos(math.pi / 8)
    return [(rc * math.cos(math.radians(45 * k - 22.5)), cy + rc * math.sin(math.radians(45 * k - 22.5))) for k in range(8)]


def octa_faces(ap, cy=OCY):
    """Each side: its middle, outward normal and corners (counter-clockwise)."""
    pts = octagon(ap, cy)
    out = []
    for k in range(8):
        a = math.radians(45 * k)
        out.append(((pts[k][0] + pts[(k + 1) % 8][0]) / 2, (pts[k][1] + pts[(k + 1) % 8][1]) / 2, math.cos(a), math.sin(a), pts[k], pts[(k + 1) % 8]))
    return out


def in_octagon(x, y, ap, cy=OCY):
    return all(x * math.cos(math.radians(45 * k)) + (y - cy) * math.sin(math.radians(45 * k)) <= ap for k in range(8))


# ------------------------------------------------------------------ the ground: the hilltop, the slope, the grotto's court, the woods, the terrace
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def gh(X, Y):
    h = H0 if Y >= FY - 3.0 else H0 + (Y - FY + 3.0) * SLOPE
    if math.hypot(X - GX, Y - GY) < GR + 0.6 and Y > GY - 1.0:
        h = COURT
    elif abs(X) < 9.5 and Y0 < Y <= GY - 1.0:
        h = PLATEAU
    return h


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if in_octagon(X, Y, 10.0):
        return 4
    if in_octagon(X, Y, AP + 7.0) or (abs(X) < 11.0 and Y > Y0 - 1.0):
        return 2
    if abs(X) > 17.0 and Y < FY + 4.0 or abs(X) > 42.0:
        return 1
    return 0


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M['hkGrass'], M['hkWood'], M['hkGravel'], M['hkRock'], M['hkPool']], pick, rings=320, segs=960,
                   side=lambda z, x, y: 3 if z > 0.02 else 0, side_rows=4)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the Octagon: three storeys round its courtyard
for z0, z1, ap, role in ((-0.5, 11.0, AP, 'tuff'), (10.95, 21.0, AP - 0.4, 'ashlar'), (20.95, 31.0, AP - 0.8, 'ashlar')):
    K.band(role, octagon(AI), H0 + z0, H0 + z1, ap - AI)
K.band('tuff', octagon(AP - 0.01), H0 - 0.5, H0 + 1.4, 0.6)                    # the rough plinth
for z, ap in ((11.0, AP), (21.0, AP - 0.4)):
    K.cornice('trim', octagon(ap), H0 + z + 0.5, out=0.6, h=0.9)
K.cornice('trim', octagon(AP - 0.8), H0 + 31.0, out=1.0, h=1.3)
for z1 in (11.0, 21.0, 31.0):                                                   # the courtyard's side
    K.band('trim', octagon(AI + 0.01), H0 + z1 - 0.6, H0 + z1, -0.4)
for cx, cy, nx, ny, a, b in octa_faces(AP):
    tx, ty = -ny, nx
    cardinal = abs(nx) < 0.01 or abs(ny) < 0.01
    if cardinal:                                                                 # the grotto storey's great arches
        K.portal(cx, cy, H0, 8.5, 9.0, nx, ny, orders=1, shape='round', frame='tuff', inner='tuff', door='shade', step=0.9)
    else:
        for u in (-7.0, 7.0):
            K.portal(cx + tx * u, cy + ty * u, H0, 3.6, 6.0, nx, ny, orders=1, shape='round', frame='tuff', inner='tuff', door='shade', step=0.6)
    d = 0.4
    for u in (-9.6, 0.0, 9.6):                                                   # the middle storey's arcade
        K.window(cx + tx * u - nx * d, cy + ty * u - ny * d, H0 + 12.6, 4.4, 7.0, nx, ny, shape='round', frame='trim', glass='shade', sill=False, bars=False)
    d = 0.8
    (ax, ay), (bx, by) = a, b
    K.pilasters(ax - nx * d, ay - ny * d, bx - nx * d, by - ny * d, 3, H0 + 21.6, H0 + 29.6, w=1.2, out=0.4, role='trim')
    for u in (-9.6, 0.0, 9.6):                                                   # the top storey's arches between pilasters
        K.window(cx + tx * u - nx * d, cy + ty * u - ny * d, H0 + 22.6, 4.0, 6.4, nx, ny, shape='round', frame='trim', glass='shade', sill=False, bars=False)
for cx, cy, nx, ny, a, b in octa_faces(AI):                                     # the courtyard's arcades, facing in
    for z, w, h in ((1.0, 4.4, 7.0), (12.4, 4.0, 6.6), (22.4, 3.8, 6.4)):
        for u in (-4.6, 4.6):
            K.window(cx - ny * u, cy + nx * u, H0 + z, w, h, -nx, -ny, shape='round', frame='trim', glass='shade', sill=False, bars=False)
for k in range(4):                                                               # the four projecting bays on the top storey
    a = math.radians(90 * k)
    nx, ny = math.cos(a), math.sin(a)
    tx, ty = -ny, nx
    cx, cy = nx * (AP - 0.8), OCY + ny * (AP - 0.8)
    out = [(cx + tx * u + nx * d, cy + ty * u + ny * d) for u, d in ((-7.5, -1.0), (7.5, -1.0), (7.5, 2.6), (-7.5, 2.6))]
    K.solid('ashlar', out, H0 + 20.0, H0 + 33.4)
    K.cornice('trim', out, H0 + 33.4, out=0.7, h=1.0)
    K.band('trim', out, H0 + 20.0, H0 + 21.4, 0.25)
    K.pilasters(cx + tx * 7.5 + nx * 2.6, cy + ty * 7.5 + ny * 2.6, cx - tx * 7.5 + nx * 2.6, cy - ty * 7.5 + ny * 2.6, 2, H0 + 21.4, H0 + 31.8, w=1.3, out=0.4,
                role='trim')
    K.portal(cx + nx * 2.6, cy + ny * 2.6, H0 + 22.0, 4.6, 8.0, nx, ny, orders=2, shape='round', frame='trim', inner='ashlar', door='shade', step=0.5)
    K.parapet([(cx + tx * u + nx * 2.4, cy + ty * u + ny * 2.4) for u in (-7.0, 7.0)], H0 + 33.4, h=1.1, spacing=0.6, role='trim')
K.parapet(octagon(AP - 1.0), H0 + 31.0, closed=True, h=1.1, spacing=0.65, role='trim')                       # the viewing platform's balustrades
K.parapet(octagon(AI + 0.3), H0 + 31.0, closed=True, h=1.1, spacing=0.65, role='trim')
for x, y in octagon(AP - 0.8):                                                   # stone urns on the platform's corners
    lathe(f'urn{x:+.0f}{y:+.0f}', M['hkTrim'], [(0.0, 0.0), (0.45 * S, 0.0), (0.45 * S, 0.3 * S), (0.75 * S, 0.9 * S), (0.4 * S, 1.5 * S), (0.55 * S, 1.65 * S), (0.0, 1.9 * S)],
          PL.p(x * 0.985, OCY + (y - OCY) * 0.985, H0 + 32.1), segs=12, smooth=True)

# ------------------------------------------------------------------ the plinth, the pyramid in its courses, the pedestal and Hercules
PY = OCY - (AP + AI) / 2
K.box('tuff', -6.6, PY - 6.6, 6.6, PY + 6.6, H0 + 30.9, H0 + 36.0)
K.cornice('trim', [(-6.6, PY - 6.6), (6.6, PY - 6.6), (6.6, PY + 6.6), (-6.6, PY + 6.6)], H0 + 36.0, out=0.5, h=0.8)
for side in range(4):
    a = math.radians(90 * side)
    nx, ny = math.cos(a), math.sin(a)
    K.portal(nx * 6.6, PY + ny * 6.6, H0 + 31.0, 2.2, 3.4, nx, ny, orders=1, shape='round', frame='trim', inner='tuff', door='shade')
COURSES = 22
for k in range(COURSES):
    t0, t1 = k / COURSES, (k + 1) / COURSES
    w = 5.4 - 3.8 * t0
    K.box('pyramid', -w, PY - w, w, PY + w, H0 + 36.0 + 26.0 * t0 - 0.03, H0 + 36.0 + 26.0 * t1)
ZP = H0 + 62.0
K.box('trim', -1.9, PY - 1.9, 1.9, PY + 1.9, ZP - 0.05, ZP + 0.6)
K.box('tuff', -1.5, PY - 1.5, 1.5, PY + 1.5, ZP + 0.55, ZP + 2.6)
K.box('trim', -1.85, PY - 1.85, 1.85, PY + 1.85, ZP + 2.55, ZP + 3.0)
src = import_model('st-cyril', 'herculesScan')
stand_sourced(src, cut=0.2, turn=180.0, height=9.5 * S, z=0.0, mat=M['hkCopper'], report=False)
src.matrix_world = Matrix.Translation(PL.p(0.0, PY, ZP + 3.0)) @ Matrix.Rotation(-0.3, 4, 'Z')      # facing down the hill, turned a little

# ------------------------------------------------------------------ the trick-water grotto: its horseshoe of niches, the artichoke basin and fountain
ring_out, ring_in = [], []
for k in range(25):
    a = math.pi * k / 24
    ring_out.append((GX + (GR + 1.4) * math.cos(a), GY + (GR + 1.4) * math.sin(a)))
    ring_in.append((GX + GR * math.cos(a), GY + GR * math.sin(a)))
for k in range(24):
    K.solid('tuff', [ring_in[k], ring_in[k + 1], ring_out[k + 1], ring_out[k]], COURT - 0.4, H0 + 0.9)
K.solid('trim', [(x, y) for x, y in ring_out] + list(reversed(ring_in)), H0 + 0.85, H0 + 1.3)
for k in range(7):                                                               # the niches round the horseshoe
    a = math.pi * (k + 0.5) / 7
    nx, ny = -math.cos(a), -math.sin(a)
    K.window(GX + GR * math.cos(a), GY + GR * math.sin(a), COURT + 0.4, 1.8, 2.0, nx, ny, shape='round', frame='trim', glass='shade', sill=False, bars=False)
K.parapet([(GX + (GR + 0.7) * math.cos(math.pi * k / 12), GY + (GR + 0.7) * math.sin(math.pi * k / 12)) for k in range(13)], H0 + 1.3, h=1.0, spacing=0.6, role='trim')
annulus('artichokeKerb', M['hkTrim'], 3.4 * S, 2.9 * S, PL.p(0, 0, COURT - 0.1).z, PL.p(0, 0, COURT + 0.6).z, segs=40, center=PL.xy(GX, GY + 2.5))
cylinder('artichokeWater', M['hkWater'], 2.95 * S, 0.55 * S, PL.p(GX, GY + 2.5, COURT - 0.05), segs=40)
cylinder('artichokeFountain', M['hkFoam'], 0.35 * S, 7.0 * S, PL.p(GX, GY + 2.5, COURT + 0.4), segs=12, r2=0.05 * S)
for sx in (-1, 1):
    cylinder(f'sideFountain{sx:+d}', M['hkFoam'], 0.25 * S, 4.5 * S, PL.p(GX + sx * 1.9, GY + 2.5, COURT + 0.4), segs=10, r2=0.04 * S)

# ------------------------------------------------------------------ the giant's-head plateau: its rock face and basin
for k in range(26):
    x = rng.uniform(-9.0, 9.0)
    K.blob('rock', x, GY - 1.0 + rng.uniform(-0.5, 0.4), rng.uniform(PLATEAU + 0.2, COURT), rng.uniform(0.7, 1.3), 0.8)
K.band('trim', [(-4.6, GY - 6.2), (4.6, GY - 6.2), (4.6, GY - 2.2), (-4.6, GY - 2.2)], PLATEAU - 0.3, PLATEAU + 0.35, 0.45)
K.box('pool', -4.6, GY - 6.2, 4.6, GY - 2.2, PLATEAU - 0.6, PLATEAU + 0.15)
K.box('foam', -0.8, GY - 2.3, 0.8, GY - 1.9, PLATEAU + 0.1, COURT - 0.1)
for sx in (-1, 1):                                                               # the plateau's retaining walls
    xa, xb = sorted((sx * 9.5, sx * 10.2))
    K.box('tuff', xa, Y0, xb, GY - 0.6, PLATEAU - 0.8, COURT + 0.4)
    K.box('trim', xa - 0.1, Y0 - 0.1, xb + 0.1, GY - 0.5, COURT + 0.35, COURT + 0.7)

# ------------------------------------------------------------------ the great cascades: the main and side cascades, the walls, the stairs either side, the basin
N = 20
STEP = (Y0 - Y1) / N
BASIN = (9, 11)                      # the steps the basin half-way down takes


def level(i):
    """The water's top on step i (stepping down the hill; the basin's steps level)."""
    j = i - max(0, min(i, BASIN[1]) - BASIN[0])
    return Z0 - j * (Z0 + 2.4) / (N - (BASIN[1] - BASIN[0]))


def stairs(dz, steps_per=1):
    """The cascade's stepped profile, as (y, z) points for prism_x, dz above the water's top."""
    pts = [(Y0, -3.0)]
    for i in range(N):
        for s in range(steps_per):
            ya = Y0 - (i + s / steps_per) * STEP
            yb = Y0 - (i + (s + 1) / steps_per) * STEP
            z = level(i) + (level(i + 1) - level(i)) * s / steps_per + dz
            pts += [(ya, z), (yb, z)]
    pts.append((Y1, -3.0))
    return pts


K.prism_x('pool', -2.75, 2.75, stairs(0.0))
for sx in (-1, 1):
    xa, xb = sorted((sx * 3.15, sx * 4.9))
    K.prism_x('pool', xa, xb, stairs(0.05))
    for w0, w1 in ((2.75, 3.15), (4.9, 5.3)):
        xa, xb = sorted((sx * w0, sx * w1))
        K.prism_x('tuff', xa, xb, stairs(0.55))
    xa, xb = sorted((sx * 5.3, sx * 6.8))
    K.prism_x('trim', xa, xb, stairs(0.3, steps_per=3))
    xa, xb = sorted((sx * 6.8, sx * 7.4))
    K.prism_x('tuff', xa, xb, stairs(1.1))
for i in range(N):                                                               # foam where the water falls over each step
    if BASIN[0] <= i < BASIN[1]:
        continue
    y = Y0 - (i + 1) * STEP
    for x0, x1 in ((-2.75, 2.75), (-4.9, -3.15), (3.15, 4.9)):
        K.box('foam', x0, y - 0.2, x1, y + 0.25, level(i + 1) - 0.1, level(i) + 0.06)

# ------------------------------------------------------------------ the Bergpark's woods, people
TREES = [(-22.0, -16.0), (-27.0, -27.0), (-21.0, -38.0), (-33.0, -37.0), (-40.0, -18.0), (-48.0, -6.0), (-19.0, -50.0), (-31.0, -48.0), (-24.0, -58.0),
         (22.0, -14.0), (28.0, -25.0), (20.0, -36.0), (34.0, -34.0), (42.0, -16.0), (49.0, -4.0), (19.0, -49.0), (30.0, -46.0), (23.0, -57.0),
         (-46.0, 8.0), (-44.0, 22.0), (46.0, 10.0), (44.0, 24.0), (-38.0, 34.0), (38.0, 36.0), (-26.0, 46.0), (24.0, 47.0), (0.0, 54.0)]
for k, (x, y) in enumerate(TREES):
    if PL.r(x, y) > PL.reach - 4.0:
        continue
    p = PL.p(x, y, gh(x, y))
    h = rng.uniform(9.0, 12.5)
    if k % 3 == 2:
        fir(f'fir{k}', p.x, p.y, h=h * 1.2 * S, r=2.6 * S, z=p.z)
    else:
        tree(f'beech{k}', p.x, p.y, h=h * S, r=4.0 * S, z=p.z, mat='leafDark' if k % 2 else 'leaf')
def on_stairs(y):
    return level(int((Y0 - y) / STEP)) + 0.3


spots = [(-9.0, -40.0, gh(-9.0, -40.0)), (9.5, -46.0, gh(9.5, -46.0)), (-6.0, -44.0, on_stairs(-44.0)), (6.1, -52.0, on_stairs(-52.0)), (-3.0, GY + 3.5, COURT),
         (3.5, GY + 4.5, COURT), (-15.0, FY - 2.0, H0), (14.0, FY - 2.5, H0), (-30.0, FY + 8.0, H0), (31.0, FY + 12.0, H0), (-12.0, FY - 1.0, H0),
         (5.0, GY + 3.0, H0 + 1.3), (-8.0, -58.0, gh(-8.0, -58.0)), (-9.0, FY + 1.0, H0 + 31.0), (12.0, FY + 2.0, H0 + 31.0), (-24.0, FY + 11.0, H0 + 31.0)]
K.people(spots, PL.people_scale(), seed=1717)
K.build({'tuff': M['hkTuff'], 'ashlar': M['hkAshlar'], 'trim': M['hkTrim'], 'pyramid': M['hkPyramid'], 'shade': M['hkShade'], 'rock': M['hkRock'],
         'pool': M['hkWater'], 'foam': M['hkFoam']})

R = Matrix.Rotation(math.radians(-22.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('hercules-kassel')
