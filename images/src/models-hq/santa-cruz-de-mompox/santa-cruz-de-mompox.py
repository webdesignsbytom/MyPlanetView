# Historic Centre of Santa Cruz de Mompox: the church of Santa Barbara on its square by the Magdalena,
# built to the HQ standard (hq.py, parts.py, scenery.py), laid out in metres in a frame turned square
# to the camera (a across, +b away). The church's yellow front with its white reliefs and curved
# gable, its tile roof, and beside it the octagonal tower with its round balcony, belfry and cupola;
# the square with almond trees in front; white colonial houses under tile roofs on either side; the
# Albarrada, the riverside walk behind its low wall, and the broad brown river across the front with
# two long chalupas. People about.
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
import hq
from parts import *
from scenery import Land, meander_river, wood, RIM_IN

setup(base=False)
rng = random.Random(2301)
PL = Plan(1.494 / 40.0)
S = PL.S
K = Kit(PL)

TH = math.radians(-32.0)
CT, SN = math.cos(TH), math.sin(TH)


def P2(a, b):
    return (a * CT - b * SN, a * SN + b * CT)


def N2(na, nb):
    return (na * CT - nb * SN, na * SN + nb * CT)


def plan(x, y):
    return x * CT + y * SN, -x * SN + y * CT


def rect(a0, a1, b0, b1):
    return [P2(a0, b0), P2(a1, b0), P2(a1, b1), P2(a0, b1)]


# ------------------------------------------------------------------ materials
M['mxYellow'] = cavity(material('mxYellow', '#e9b84c', 0.85, vary='#dfad42', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['mxTrim'] = material('mxTrim', '#f6f1e3', 0.8)
M['mxWhite'] = cavity(material('mxWhite', '#f1ede2', 0.88, vary='#e7e2d4', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['mxTile'] = material('mxTile', '#b45a3a', 0.85, vary='#a04e31', vary_scale=1.0 / (1.2 * S), bump=0.4, bump_scale=1.0 / (0.12 * S))
M['mxWood'] = material('mxWood', '#6b4429', 0.8, vary='#5c3a23', vary_scale=1.0 / (0.4 * S))
M['mxDoor'] = boarded(material('mxDoor', '#5d3a22', 0.75), 0.3 * S, strength=0.3, gap=0.3)
M['mxDark'] = material('mxDark', '#2e2822', 0.95)
M['mxGlass'] = material('mxGlass', '#39434a', 0.35)
M['mxPave'] = material('mxPave', '#cdbfa6', 0.92, vary='#c2b398', vary_scale=1.0 / (2.0 * S), bump=0.2, bump_scale=1.0 / (0.08 * S))
M['mxStone'] = material('mxStone', '#d9d2c2', 0.85, vary='#cec6b4', vary_scale=1.0 / (1.0 * S))
M['mxHull'] = material('mxHull', '#3f6e8c', 0.7)
M['mxHullIn'] = material('mxHullIn', '#7a5a3a', 0.85)
M['mxGreen'] = material('mxGreen', '#4f7d3a', 0.9)
M['mxPalm'] = material('mxPalm', '#4d7f34', 0.8)

# ------------------------------------------------------------------ the ground and the river across the front
# The town stands LIFT over the turf's top and the river's surface meets the rim there, so the river runs
# off the front over one matte cut the wood's height; the rest of the ground is brought down to the rim
# by the base. Everything placed is laid out as before and raised by LIFT at the end.
LIFT = 0.0275
WALL_B = -25.5
WALK = (-36.0, 36.0, WALL_B + 0.3, -19.0)                            # the Albarrada's walk (a0, a1, b0, b1)


RIM_W = 1.48                                                          # from here out the river's bed comes up under its surface
SLOPE = 1.44                                                          # where the walk's slab ends and the ground starts down to the rim


class Ground(Land):
    """The ground: the river's bed brought up under its surface at the rim, so the edge and side there are
    the river's own matte colour down to the wood (a shoreline test, not the height, says which); grass
    elsewhere at the rim, and the walk's paving where it runs off."""

    def z(self, x, y):
        z = Land.z(self, x, y)
        return max(z, RIVER.level - 0.0006) if math.hypot(x, y) > RIM_W else z

    def pick(self, z, nzv, x, y):
        on_walk = on_walk_xy(x, y)
        r = math.hypot(x, y)
        if r > SLOPE:
            k, d, _v = RIVER.local(x, y)
            wet = d < max(RIVER.hwIn[k], RIVER.hwOut[k]) * 1.08 + 0.012
            if r > RIM_IN:
                return self.i_rim_water if wet else (self.i_walk if on_walk else 0)
            if not wet:                                               # the slope down to the rim: paving or grass, no bare bank
                return self.i_walk if on_walk else 0
        if on_walk and all(f.pick(z, nzv, x, y) is None for f in self.feats):
            return self.i_walk
        return Land.pick(self, z, nzv, x, y)


def on_walk_xy(x, y):
    a, b = plan(x / S, y / S)
    return WALK[0] < a < WALK[1] and WALK[2] < b < WALK[3]


# under the walk the ground stands a hair under the slab's top, so where the slab ends the ground's paving runs on with no step
land = Ground(base=lambda x, y: LIFT + (0.03 * S - 0.0004 if on_walk_xy(x, y) else 0.0), grass=('#6f9a43', '#79a34a'))
land.i_walk = land.mat(M['mxPave'])
M['mxRiverRim'] = material('mxRiverRim', '#585e42', 0.8)               # the river's section, matte, as it wraps the edge (dark enough to keep its own colour)
land.i_rim_water = land.mat(M['mxRiverRim'])
RIVER_B = -35.0
P2t = lambda a, b: (P2(a, b)[0] * S, P2(a, b)[1] * S)
meander_river(land, [P2t(-25.0, RIVER_B + 1.0), P2t(0.0, RIVER_B - 0.2), P2t(25.0, RIVER_B + 0.6)], width=0.6, depth=0.035,
              level=LIFT - 0.026, wiggle=0.05, seed=2302, bar='pebble', reeds=0, riffles=0, colour='#62694a')
RIVER = land.feats[-1]
land.build(rings=360, segs=1800)                                     # fine enough for the walk's paving where it runs off
# the river's surface matte where it reaches the edge, as a glossy top is over the base's edge
me = bpy.data.objects['scRiver1'].data
me.materials.append(hq.matte_twin(me.materials[0]))
for poly in me.polygons:
    if poly.material_index == 0 and math.hypot(poly.center.x, poly.center.y) > PLINTH_R - 0.012:
        poly.material_index = 2
ON_GROUND = set(bpy.data.objects)                                     # the ground and the river, already at LIFT

# ------------------------------------------------------------------ the Albarrada: its low white wall, the walk, the square
K.solid('white', rect(-28.8, 28.8, WALL_B - 0.5, WALL_B + 0.3), -0.8, 0.85)
K.solid('stone', rect(-29.0, 29.0, WALL_B - 0.6, WALL_B + 0.4), 0.85, 1.0)
for a in (-12.0, 12.0):                                               # steps down to the water through the wall
    K.solid('stone', rect(a - 1.6, a + 1.6, WALL_B - 3.6, WALL_B + 0.4), -1.2, 0.02)
walk = slab('walk', M['mxPave'], [PL.xy(*p) for p in rect(*WALK)], G - 0.003, G + 0.03 * S, margin=PLINTH_R - SLOPE, ground=False)
walk.data.transform(Matrix.Translation((0.0, 0.0, LIFT)))            # raised in its mesh, so its paving's pattern runs on into the ground's
slab('square', M['mxPave'], [PL.xy(*p) for p in rect(-12.0, 16.5, -19.0, -6.6)], G - 0.002, G + 0.034 * S, margin=0.02, ground=False)
for a0, a1 in ((-10.5, -3.0), (3.0, 6.0)):
    K.solid('green', rect(a0, a1, -16.5, -10.5), -0.05, 0.14)
    K.band('stone', rect(a0, a1, -16.5, -10.5), 0.0, 0.35, 0.25)

# ------------------------------------------------------------------ the church: nave under its tile roof, the yellow front
HW, B0, B1 = 7.0, -6.0, 28.0                                          # half-width, front wall, back wall
EAVE, RIDGE = 10.0, 15.6
K.solid('yellow', rect(-HW, HW, B0, B1), -0.2, EAVE)
K.plinth('trim', rect(-HW, HW, B0, B1), h=0.8, out=0.2)
K.cornice('trim', rect(-HW, HW, B0, B1), EAVE - 0.5, out=0.45, h=0.6)
bm = K.bm('tile')
for sa in (-1.0, 1.0):                                                # the two slopes
    add_prism(bm, [bm.verts.new(PL.p(*P2(sa * (HW + 0.9), b), EAVE - 0.25)) for b in (B0 + 0.2, B1 + 0.5)] +
              [bm.verts.new(PL.p(*P2(0.0, b), RIDGE)) for b in (B1 + 0.5, B0 + 0.2)],
              [bm.verts.new(PL.p(*P2(sa * (HW + 0.9), b), EAVE + 0.1)) for b in (B0 + 0.2, B1 + 0.5)] +
              [bm.verts.new(PL.p(*P2(0.0, b), RIDGE + 0.35)) for b in (B1 + 0.5, B0 + 0.2)])
K.relief('yellow', *P2(0.0, B1), *N2(0.0, 1.0), -0.3, 0.0, [(-HW, EAVE - 0.1), (HW, EAVE - 0.1), (0.0, RIDGE - 0.2)])
# the side walls: buttresses between tall windows
for sa in (-1.0, 1.0):
    b_a, b_b = (B1, B0) if sa < 0 else (B0, B1)
    xa, ya = P2(sa * HW, b_a)
    xb, yb = P2(sa * HW, b_b)
    K.row('glass', xa, ya, xb, yb, 5, 4.6, 1.5, 3.2, shape='round', depth=0.3)
    for k in range(6):
        b = B0 + 3.4 + (B1 - B0 - 6.8) * k / 5
        K.solid('yellow', rect(sa * HW - 0.8 if sa < 0 else HW - 0.1, sa * HW + 0.1 if sa < 0 else HW + 0.8, b - 0.6, b + 0.6), -0.2, EAVE - 1.2)

# the front: its curved Baroque gable, white pilasters and reliefs, the portal
FB = B0 - 0.6
GABLE = [(-HW - 0.4, 0.0), (HW + 0.4, 0.0), (HW + 0.4, 12.0), (5.2, 12.4), (4.6, 13.8), (3.4, 14.6), (2.4, 16.4), (1.2, 17.6), (0.0, 18.0),
         (-1.2, 17.6), (-2.4, 16.4), (-3.4, 14.6), (-4.6, 13.8), (-5.2, 12.4), (-HW - 0.4, 12.0)]
fx, fy = P2(0.0, FB)
nfx, nfy = N2(0.0, -1.0)
K.relief('yellow', fx, fy, nfx, nfy, -0.1, 0.6, GABLE)
K.relief('trim', fx, fy, nfx, nfy, 0.5, 0.75, GABLE[2:] + [(u * 0.93, z - 0.6) for u, z in reversed(GABLE[2:])])
K.relief('trim', fx, fy, nfx, nfy, 0.5, 0.8, [(-HW - 0.5, 11.3), (HW + 0.5, 11.3), (HW + 0.5, 12.1), (-HW - 0.5, 12.1)])
K.relief('trim', fx, fy, nfx, nfy, 0.5, 0.8, [(-HW - 0.5, 5.9), (HW + 0.5, 5.9), (HW + 0.5, 6.5), (-HW - 0.5, 6.5)])
for u in (-HW, -2.6, 2.6, HW):
    K.relief('trim', *P2(u, FB), nfx, nfy, 0.5, 0.85, [(-0.45, 0.0), (0.45, 0.0), (0.45, 11.3), (-0.45, 11.3)])
K.portal(*P2(0.0, FB - 0.6), 0.0, 3.0, 5.0, nfx, nfy, orders=2, shape='round', frame='trim', inner='dark', door='door', step=0.35)
for u in (-4.6, 4.6):
    K.window(*P2(u, FB - 0.6), 7.2, 1.3, 2.4, nfx, nfy, shape='round', frame='trim', glass='glass', sill=True, bars=False)
    K.relief('trim', *P2(u, FB - 0.6), nfx, nfy, 0.0, 0.3, [(-0.9, 1.4), (0.9, 1.4), (0.9, 4.2), (0.0, 4.8), (-0.9, 4.2)])
K.window(*P2(0.0, FB - 0.6), 7.4, 1.8, 1.8, nfx, nfy, shape='round', frame='trim', glass='glass', sill=False, bars=False)
K.window(*P2(0.0, FB - 0.6), 13.0, 1.2, 1.6, nfx, nfy, shape='round', frame='trim', glass='dark', sill=False, bars=False)
x, y = P2(0.0, FB)
K.turned_box('trim', x, y, 0.3, 0.3, 18.0, 19.8, TH)
K.turned_box('trim', x, y, 1.3, 0.3, 19.0, 19.3, TH)

# ------------------------------------------------------------------ the tower: square base, octagonal shaft with its round balcony, belfry, cupola
TA, TB = 10.6, -3.0                                                    # its centre
TX, TY = P2(TA, TB)
K.solid('yellow', rect(TA - 3.4, TA + 3.4, TB - 3.6, TB + 3.4), -0.2, 13.0)
K.plinth('trim', rect(TA - 3.4, TA + 3.4, TB - 3.6, TB + 3.4), h=0.8, out=0.2)
K.cornice('trim', rect(TA - 3.4, TA + 3.4, TB - 3.6, TB + 3.4), 12.4, out=0.5, h=0.7)
for (ua, ub), (nu, nv) in (((0.0, -3.6), (0.0, -1.0)), ((-3.4, 0.0), (-1.0, 0.0)), ((3.4, 0.0), (1.0, 0.0))):
    K.window(*P2(TA + ua, TB + ub), 8.0, 1.2, 2.2, *N2(nu, nv), shape='round', frame='trim', glass='glass', sill=True, bars=False)


def octagon(r, z_rot=22.5):
    return [P2(TA + r * math.cos(math.radians(z_rot + 45.0 * k)), TB + r * math.sin(math.radians(z_rot + 45.0 * k))) for k in range(8)]


# the balcony round the shaft's foot: its floor on brackets, a white balustrade
lathe('balconyFloor', M['mxTrim'], [(4.3 * S, 0.0), (4.3 * S, 0.45 * S), (2.6 * S, 0.45 * S), (2.6 * S, -0.6 * S), (3.6 * S, 0.0)], PL.p(TX, TY, 13.0), segs=48)
K.parapet([P2(TA + 4.0 * math.cos(2 * math.pi * k / 24), TB + 4.0 * math.sin(2 * math.pi * k / 24)) for k in range(24)], 13.45, closed=True, h=1.0, spacing=0.6,
          role='trim')
OCT1 = octagon(3.0)
K.solid('yellow', OCT1, 12.6, 19.6)
K.cornice('trim', OCT1, 19.1, out=0.45, h=0.6)
for k in range(8):
    t = math.radians(45.0 * k)
    nx, ny = N2(math.cos(t), math.sin(t))
    ap = 3.0 * math.cos(math.radians(22.5))
    K.window(*P2(TA + ap * math.cos(t), TB + ap * math.sin(t)), 14.6 if k % 2 == 0 else 15.6, 1.1, 2.6 if k % 2 == 0 else 1.4, nx, ny, shape='round',
             frame='trim', glass='dark' if k % 2 == 0 else 'glass', sill=False, bars=False)
OCT2 = octagon(2.4)
K.solid('yellow', OCT2, 19.6, 23.6)
K.cornice('trim', OCT2, 23.2, out=0.4, h=0.5)
for k in range(8):
    t = math.radians(45.0 * k)
    nx, ny = N2(math.cos(t), math.sin(t))
    ap = 2.4 * math.cos(math.radians(22.5))
    K.window(*P2(TA + ap * math.cos(t), TB + ap * math.sin(t)), 20.2, 1.0, 2.4, nx, ny, shape='round', frame='trim', glass='dark', sill=False, bars=False)
K.dome(TX, TY, 23.8, 2.3, 2.6, M['mxYellow'], ribs=8, rib_mat=M['mxTrim'], lantern_mat=M['mxYellow'], finial='cross', finial_mat=M['mxWood'], name='towerCupola')
for k in range(8):                                                    # little pinnacles round the belfry's foot
    t = math.radians(22.5 + 45.0 * k)
    x, y = P2(TA + 3.1 * math.cos(t), TB + 3.1 * math.sin(t))
    K.blob('trim', x, y, 20.05, 0.3)


# ------------------------------------------------------------------ the colonial houses: white, tile roofs, wooden window grilles
def house(a0, a1, b0, b1, h, ridge_along_a=True, door_side=-1.0):
    K.solid('white', rect(a0, a1, b0, b1), -0.2, h)
    K.plinth('trim', rect(a0, a1, b0, b1), h=0.5, out=0.12)
    cx, cy = P2((a0 + a1) / 2, (b0 + b1) / 2)
    if ridge_along_a:
        dep = (b1 - b0) / 2 + 0.7
        K.side_prism('tile', cx, cy, *N2(0.0, -1.0), a1 - a0 + 0.8, [(-dep, h - 0.1), (dep, h - 0.1), (0.0, h + dep * 0.55)])
    else:
        dep = (a1 - a0) / 2 + 0.7
        K.side_prism('tile', cx, cy, *N2(1.0, 0.0), b1 - b0 + 0.8, [(-dep, h - 0.1), (dep, h - 0.1), (0.0, h + dep * 0.55)])
    # the front towards the camera: its doors and grilled windows
    n = max(1, int((a1 - a0) / 3.2))
    for k in range(n):
        u = a0 + (a1 - a0) * (k + 0.5) / n
        if k % 2 == 0:
            K.window(*P2(u, b0), 0.0, 1.3, 2.6, *N2(0.0, -1.0), shape='rect', frame='wood', glass='door', sill=False, bars=False)
        else:
            K.window(*P2(u, b0), 1.0, 1.2, 1.7, *N2(0.0, -1.0), shape='rect', frame='wood', glass='dark', sill=True, bars=True)


for a0, a1, b0, b1, h in ((-33.0, -24.0, -14.0, -6.0, 4.6), (-23.4, -15.4, -14.6, -5.4, 5.0), (-30.0, -16.0, -3.0, 8.0, 4.8), (-26.0, -12.0, 11.0, 22.0, 5.2)):
    house(a0, a1, b0, b1, h)
for a0, a1, b0, b1, h in ((17.6, 26.0, -14.6, -6.0, 4.8), (26.6, 33.0, -13.6, -5.6, 4.4), (16.5, 28.0, 3.0, 13.0, 5.0), (12.0, 22.0, 15.5, 25.0, 4.6)):
    house(a0, a1, b0, b1, h)

# ------------------------------------------------------------------ trees: almond trees on the square and the walk, groves behind, two palms
GROVES = [(-6.0, 32.0, 6.0), (20.0, 30.0, 5.0), (-34.0, 14.0, 4.0), (33.0, 10.0, 4.0)]


def built(a, b, g):
    if -HW - 1.5 - g < a < HW + 1.5 + g and B0 - 1.5 - g < b < B1 + 1.5 + g:
        return True
    if TA - 5.0 - g < a < TA + 5.0 + g and TB - 5.0 - g < b < TB + 5.0 + g:
        return True
    for a0, a1, b0, b1, _h in ((-33.0, -24.0, -14.0, -6.0, 0), (-23.4, -15.4, -14.6, -5.4, 0), (-30.0, -16.0, -3.0, 8.0, 0), (-26.0, -12.0, 11.0, 22.0, 0),
                               (17.6, 26.0, -14.6, -6.0, 0), (26.6, 33.0, -13.6, -5.6, 0), (16.5, 28.0, 3.0, 13.0, 0), (12.0, 22.0, 15.5, 25.0, 0)):
        if a0 - 1.2 - g < a < a1 + 1.2 + g and b0 - 1.2 - g < b < b1 + 1.2 + g:
            return True
    return False


def grove_mask(x, y):
    a, b = plan(x / S, y / S)
    return max(1.0 - math.hypot(a - ga, b - gb) / gr for ga, gb, gr in GROVES)


BEFORE_TREES = set(bpy.data.objects)
wood(land, grove_mask, kind='broadleaf', size=0.1, density=1.0, cap=40, seed=2303, gaps=0.15, avoid=lambda x, y, r: built(*plan(x / S, y / S), r / S))
TREES = set(bpy.data.objects) - BEFORE_TREES                          # set on the ground's height already
ALMONDS = [(-30.0, -22.0), (-22.0, -22.4), (-14.0, -21.8), (20.0, -22.2), (28.0, -21.6), (-8.0, -18.2), (10.0, -18.0)]
for k, (a, b) in enumerate(ALMONDS):
    x, y = P2(a, b)
    h = rng.uniform(4.0, 5.2)
    cylinder(f'almondTrunk{k}', M['mxWood'], 0.22 * S, h * S, PL.p(x, y, 0.0), segs=10)
    blob_cloud(f'almond{k}', M['mxGreen'], [(PL.p(x + rng.uniform(-0.8, 0.8), y + rng.uniform(-0.8, 0.8), h + rng.uniform(-0.3, 0.5)), rng.uniform(1.4, 2.0) * S, 0.8)
                                          for _ in range(4)])
for k, (a, b) in enumerate(((14.6, -16.5), (-13.0, -12.0))):
    K.palm(*P2(a, b), rng.uniform(9.0, 10.5), name=f'palm{k}')

# ------------------------------------------------------------------ two chalupas on the river: long wooden hulls, painted, with their floors
def chalupa(a, b, length, ang, name):
    ca, sa = math.cos(ang), math.sin(ang)
    lv = -0.026 / S

    def hull(half_w, half_l, z0, z1, role):
        pts = []
        for k in range(14):
            t = -1.0 + 2.0 * k / 13
            pts.append((t * half_l, half_w * (1.0 - abs(t) ** 2.2)))
        pts += [(t, -w) for t, w in reversed(pts)]
        K.solid(role, [P2(a + u * ca - v * sa, b + u * sa + v * ca) for u, v in pts], z0, z1)
    hull(0.75, length / 2 - 0.4, lv - 0.35, lv + 0.15, 'hull')
    hull(1.05, length / 2, lv + 0.15, lv + 0.55, 'hull')
    hull(0.8, length / 2 - 0.9, lv + 0.5, lv + 0.6, 'hullIn')


chalupa(-14.0, -32.0, 11.0, 0.05, 'chalupa0')
chalupa(9.0, -34.5, 9.0, -0.08, 'chalupa1')

# ------------------------------------------------------------------ people
SPOTS = []
for _ in range(5000):
    if len(SPOTS) >= 14:
        break
    a, b = rng.uniform(-30.0, 30.0), rng.uniform(-24.5, -7.0)
    x, y = P2(a, b)
    if math.hypot(x, y) > 37.0 or built(a, b, 0.5) or any(math.hypot(x - p, y - q) < 2.4 for p, q, _z in SPOTS):
        continue
    SPOTS.append((x, y, 0.03))
K.people(SPOTS, PL.people_scale(1.5), seed=2304)

K.build({'yellow': M['mxYellow'], 'trim': M['mxTrim'], 'white': M['mxWhite'], 'tile': M['mxTile'], 'wood': M['mxWood'], 'door': M['mxDoor'],
         'dark': M['mxDark'], 'glass': M['mxGlass'], 'stone': M['mxStone'], 'green': M['mxGreen'], 'hull': M['mxHull'], 'hullIn': M['mxHullIn'],
         'palm': M['mxPalm']})
for ob in set(bpy.data.objects) - ON_GROUND - TREES - {walk}:
    if ob.parent is None:
        ob.location.z += LIFT
render('santa-cruz-de-mompox')
