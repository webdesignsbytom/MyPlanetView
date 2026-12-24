# Cristo Rei of Dili in the high-quality look (hq.py, scenery.py): the statue of Christ on the knoll at the
# tip of Cape Fatucama, east of Dili, drawn big: the bronze Christ in his long robe, belted at the waist,
# the mantle over his shoulders falling behind him and hanging from both arms, his right arm raised high
# and his left held out, both hands open, his bearded head lifted; standing on the globe, blue with its
# bronze continents (Timor and Australia towards the camera) and its lines of latitude and longitude,
# cradled by eight cream posts on the two marble drums, the lower one with its dark band; the round
# paved summit with its white parapet and lamps; the long stair winding up the knoll from the beach with
# the white stations of the cross beside it; the dry golden grass of the cape, its red laterite rock at
# the shore, clumps of dry-season woodland; Cristo Rei beach curving round the bay, the hills of the cape
# running back behind it; the blue sea of the Ombai Strait, pale over the sand, with two outrigger boats.
# Turned so Christ faces the camera.
# The ground is one piece with the base (ground_tile): the sea runs out over the edge, the cape's hills
# come down inside it.
# Run: blender -b --factory-startup -P cristo-rei-of-dili.py -- cristo-rei-of-dili-1024.png 1024 cristo-rei-of-dili.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
import hq
from scenery import *
from scenery import RIM_IN
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(1996)


def nz(x, y, f, seed):
    return mnoise.noise(Vector((x * f, y * f, seed)))


def mix_in(mat, fac, colour):
    """Mixes `colour` into the material's colour by the socket `fac`."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base_ = n['Principled BSDF'].inputs['Base Color']
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    l.new(fac, m.inputs['Factor'])
    l.new(base_.links[0].from_socket, m.inputs[6])
    m.inputs[7].default_value = lin(colour)
    l.new(m.outputs[2], base_)


def patches(mat, size, lo, hi, amount):
    """Noise over the model, its patches about `size` across, mapped from lo..hi onto 0..amount."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / size, 1.0 / size, 1.0 / size)
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], mp.inputs['Vector'])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Detail'].default_value = 4.0
    l.new(mp.outputs['Vector'], tex.inputs['Vector'])
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(tex.outputs['Fac'], r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = lo, hi
    r.inputs['To Max'].default_value = amount
    return r.outputs['Result']


def sea(name):
    """The sea, its colour following the mesh's 'depth' attribute (0 at the shore, 1 far out): pale
    over the sand, turquoise, then the deep blue of the strait."""
    mat = material(name, '#2f86b4', 0.3, bump=0.05, bump_scale=70, coat=0.1)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    att = n.new('ShaderNodeAttribute')
    att.attribute_name = 'depth'
    sep = n.new('ShaderNodeSeparateColor')
    l.new(att.outputs['Color'], sep.inputs['Color'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    stops = ((0.0, '#b4e4d8'), (0.05, '#86d2c9'), (0.16, '#4fb6c6'), (0.34, '#2f8fbe'), (0.6, '#23709f'), (1.0, '#1c5687'))
    els[0].position, els[0].color = stops[0][0], lin(stops[0][1])
    els[1].position, els[1].color = stops[-1][0], lin(stops[-1][1])
    for pos, col in stops[1:-1]:
        els.new(pos).color = lin(col)
    l.new(sep.outputs['Red'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['crSea'] = sea('crSea')
M['crSand'] = material('crSand', '#eadcb8', 0.9, vary='#dfd0aa', vary_scale=6, bump=0.3, bump_scale=500)
M['crSandWet'] = material('crSandWet', '#cfbd96', 0.6, vary='#c6b48c', vary_scale=10, bump=0.2, bump_scale=500)
M['crDry'] = material('crDry', '#b6a65e', 0.95, vary='#a69e5a', vary_scale=7, bump=0.4, bump_scale=350)
M['crGreen'] = material('crGreen', '#929c50', 0.95, vary='#858f48', vary_scale=7, bump=0.4, bump_scale=350)
M['crRock'] = cavity(material('crRock', '#8d5d42', 0.9, vary='#77503a', vary_scale=14, bump=0.7, bump_scale=200), 0.02, 0.5)
M['crPave'] = masonry('crPave', '#c2bcb0', '#9f998d', scale=60.0, rough=0.8, vary='#b8b2a6')
M['crStep'] = material('crStep', '#c8c2b6', 0.85, vary='#bab4a8', vary_scale=30)
M['crMarble'] = material('crMarble', '#dedad1', 0.4, vary='#cbc6bb', vary_scale=18, bump=0.08, bump_scale=200)
M['crBand'] = material('crBand', '#4b4c50', 0.4, vary='#3f4044', vary_scale=20)
M['crPost'] = material('crPost', '#e7dcc2', 0.6, vary='#ddd1b5', vary_scale=20)
M['crGlobe'] = material('crGlobe', '#2e62a6', 0.35, vary='#3a6cae', vary_scale=8, metallic=0.2, coat=0.3)
M['crLand'] = material('crLand', '#6e4a30', 0.45, vary='#7c5636', vary_scale=10, metallic=0.5)
M['crGrid'] = material('crGrid', '#94533a', 0.5, metallic=0.3)
BRONZE = material('crBronze', '#4e3b2d', 0.42, vary='#5d4532', vary_scale=40, bump=0.25, bump_scale=400, metallic=0.55)
mix_in(BRONZE, patches(BRONZE, 0.05, 0.55, 0.7, 0.55), '#86513a')
mix_in(BRONZE, patches(BRONZE, 0.02, 0.6, 0.72, 0.5), '#35291f')
M['crBronze'] = BRONZE
M['crShrine'] = material('crShrine', '#eeebe3', 0.8, vary='#e4e0d6', vary_scale=30)
M['crHull'] = material('crHull', '#ebe7dc', 0.6, vary='#e0dbcf', vary_scale=20)
M['crHullBand'] = material('crHullBand', '#2f6db0', 0.5)
M['crPole'] = material('crPole', '#3c3f44', 0.5, metallic=0.4)
M['crLamp'] = material('crLamp', '#f6f2e4', 0.3)

# ------------------------------------------------------------------ the plan (x across, y away from the camera, before the turn)
K = (0.0, 0.0)            # the knoll and the statue
TOP = 0.28                # the summit plaza's height above G
PLAZA = 0.405             # its radius
SHORE = [(-0.95, 1.7), (-0.62, 0.92), (-0.36, 0.5), (-0.02, 0.3), (0.45, 0.16), (0.9, 0.0), (1.3, -0.22), (1.7, -0.45)]   # the mainland's front edge


def shore_y(x):
    for (ax, ay), (bx, by) in zip(SHORE, SHORE[1:]):
        if x <= bx:
            t = (x - ax) / (bx - ax)
            return ay + (by - ay) * t
    return SHORE[-1][1]


def smax(a, b, k):
    h = max(k - abs(a - b), 0.0) / k
    return max(a, b) + h * h * k * 0.25


def dk(x, y):
    return math.hypot(x - K[0], y - K[1])


def knoll_s(x, y):
    a = math.atan2(y - K[1], x - K[0])
    return 0.76 + 0.03 * math.sin(3 * a + 0.5) + 0.02 * math.sin(7 * a + 1.0) - dk(x, y)


def main_s(x, y):
    e = 0.02
    slope = (shore_y(x + e) - shore_y(x - e)) / (2 * e)
    return (y - shore_y(x)) / math.sqrt(1.0 + slope * slope)


def land_s(x, y):
    """How far inside the land a point is (negative out at sea)."""
    return smax(knoll_s(x, y), main_s(x, y), 0.18) + 0.025 * nz(x, y, 3.0, 1.0) + 0.01 * nz(x, y, 9.0, 2.0)


def beachy(x, y):
    """The bay with Cristo Rei beach: the shore right of the knoll, round its foot and along the mainland."""
    return x > 0.28 and not (x < 0.75 and y > 0.35)


def H(x, y):
    """The ground's height above G: the sea level, the knoll, its top flat under the plaza, the cape's hills
    behind, the beach, all come down inside the rim."""
    s = land_s(x, y)
    if s <= 0.0:
        return 0.0
    d = dk(x, y)
    if d < PLAZA:
        return TOP - 0.006
    ribs = 0.012 * nz(x, y, 6.0, 3.0) * sst(PLAZA + 0.03, 0.6, d)
    hk = TOP * (1.0 - sst(PLAZA, 0.72, d)) + ribs
    inland = main_s(x, y)
    hm = (0.05 * sst(0.08, 0.45, inland) + 0.17 * math.exp(-((x - 0.62) ** 2 + (y - 0.92) ** 2) / 0.13)
          + 0.12 * math.exp(-((x + 0.3) ** 2 + (y - 1.05) ** 2) / 0.07) + 0.08 * math.exp(-((x - 1.05) ** 2 + (y - 0.3) ** 2) / 0.06)
          + 0.02 * nz(x, y, 2.5, 4.0)) * sst(0.05, 0.3, inland)
    h = max(hk, hm)
    if beachy(x, y):
        h = 0.010 * sst(0.0, 0.07, s) + max(0.0, h - 0.010) * sst(0.07, 0.24, s)
    else:
        h = max(h * sst(0.0, 0.05, s), 0.035 * sst(0.0, 0.03, s) * (1.0 - sst(1.1, 1.3, math.hypot(x, y))))
    return h * (1.0 - sst(1.22, 1.45, math.hypot(x, y)))


SEA, SAND, WET, DRY, GREEN, ROCK = range(6)


def pick(z, nzv, x, y):
    s = land_s(x, y)
    if s <= 0.0:
        return SEA
    if beachy(x, y) and s < 0.085 + 0.015 * nz(x, y, 8.0, 5.0):
        return WET if s < 0.012 else SAND
    if math.hypot(x, y) > RIM_IN:
        return DRY
    if not beachy(x, y) and s < 0.03 + 0.012 * nz(x, y, 7.0, 6.0):
        return ROCK
    if nzv < 0.38 and z > 0.03:
        return ROCK
    return GREEN if nz(x, y, 2.2, 7.0) > 0.18 or z < 0.025 else DRY


land = Land(base=H)
land.mats = [M['crSea'], M['crSand'], M['crSandWet'], M['crDry'], M['crGreen'], M['crRock']]
land.pick = pick
land.build(rings=360, segs=1200)
depth = land.ob.data.color_attributes.new('depth', 'FLOAT_COLOR', 'POINT')
for vert, c in zip(land.ob.data.vertices, depth.data):
    s = land_s(vert.co.x, vert.co.y)
    c.color = (sst(0.0, 0.5, -s) if s < 0.0 else 0.0, 0.0, 0.0, 1.0)

# ------------------------------------------------------------------ the stair from the beach to the summit, the stations beside it
def polar(a, d):
    return (K[0] + d * math.cos(math.radians(a)), K[1] + d * math.sin(math.radians(a)))


STAIR = [polar(-36, 0.7), polar(-72, 0.62), polar(-44, 0.54), polar(-80, 0.47), polar(-62, PLAZA - 0.005)]


def along(pts, ds):
    out = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / ds))
        out += [(ax + (bx - ax) * k / n, ay + (by - ay) * k / n, math.atan2(by - ay, bx - ax)) for k in range(n)]
    return out


def near_stair(x, y, r):
    for (ax, ay), (bx, by) in zip(STAIR, STAIR[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        if math.hypot(x - ax - t * dx, y - ay - t * dy) < r:
            return True
    return False


bm = bmesh.new()
for x, y, a in along(STAIR, 0.011):
    z = G + land.z(x, y)
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x, y, z - 0.012)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((0.013, 0.03, 0.03, 1)))
finish('crStair', bm, M['crStep'], smooth_sides=False)
bm = bmesh.new()
roofs = bmesh.new()
pts = along(STAIR, 0.004)
for k in range(14):
    x, y, a = pts[int((k + 0.5) / 14 * (len(pts) - 1))]
    side = 1 if k % 2 else -1
    sx, sy = x - side * 0.028 * math.sin(a), y + side * 0.028 * math.cos(a)
    z = G + land.ground(sx, sy, 0.01)
    rot = Matrix.Translation((sx, sy, z)) @ Matrix.Rotation(a, 4, 'Z')
    bmesh.ops.create_cube(bm, size=1.0, matrix=rot @ Matrix.Translation((0, 0, 0.008)) @ Matrix.Diagonal((0.016, 0.011, 0.03, 1)))
    bmesh.ops.create_cube(roofs, size=1.0, matrix=rot @ Matrix.Translation((0, 0, 0.025)) @ Matrix.Diagonal((0.02, 0.015, 0.005, 1)))
    land.occupy(sx, sy, 0.012)
finish('crStations', bm, M['crShrine'], bevel=0.0015, smooth_sides=False)
finish('crStationRoofs', roofs, M['crBand'], bevel=0.001, smooth_sides=False)

# ------------------------------------------------------------------ the summit plaza, its parapet and lamps
ZP = G + TOP + 0.004
slab('crPlaza', M['crPave'], [polar(360 * k / 96, PLAZA) for k in range(96)], ZP - 0.03, ZP, bevel=0.002)
GAP = (-62, 9)            # the stair's opening in the parapet
rail = []
for k in range(361):
    a = -62 + GAP[1] + (360 - 2 * GAP[1]) * k / 360
    rail.append((*polar(a, PLAZA - 0.008), ZP + 0.014))
tube('crParapet', M['white'], rail, 0.006)
bm = bmesh.new()
for k in range(70):
    a = -62 + GAP[1] + (360 - 2 * GAP[1]) * k / 69
    x, y = polar(a, PLAZA - 0.008)
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x, y, ZP + 0.007)) @ Matrix.Diagonal((0.006, 0.006, 0.014, 1)))
finish('crBalusters', bm, M['white'], smooth_sides=False)
for k, a in enumerate((-110, -10, 40, 100, 160, 220)):
    x, y = polar(a, PLAZA - 0.04)
    cylinder(f'crLampPost{k}', M['crPole'], 0.0028, 0.06, (x, y, ZP), segs=8)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.008, matrix=Matrix.Translation((x, y, ZP + 0.066)))
    finish(f'crLampGlobe{k}', bm, M['crLamp'], smooth_all=True)
land.occupy(K[0], K[1], PLAZA + 0.02)

# ------------------------------------------------------------------ the drums, the posts and the globe
R = 0.17
cylinder('crDrumLow', M['crMarble'], 0.3, 0.045, (K[0], K[1], ZP), segs=96, bevel=0.003)
cylinder('crDrumBand', M['crBand'], 0.297, 0.014, (K[0], K[1], ZP + 0.045), segs=96)
cylinder('crDrumLowCap', M['crMarble'], 0.302, 0.008, (K[0], K[1], ZP + 0.059), segs=96, bevel=0.002)
ZL = ZP + 0.067
cylinder('crDrumHigh', M['crMarble'], 0.2, 0.07, (K[0], K[1], ZL), segs=96, bevel=0.003)
ZU = ZL + 0.07
ZG0 = ZU + 0.03
ZC = ZG0 + R
ZG1 = ZC + R
cylinder('crGlobeStem', M['crBand'], 0.07, ZG0 - ZU + 0.03, (K[0], K[1], ZU), segs=32)
bm = bmesh.new()
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    m = Matrix.Translation((K[0], K[1], ZU)) @ Matrix.Rotation(a, 4, 'Z')
    rings = []
    for j, (rr, zz, w, d) in enumerate(((0.172, 0.0, 0.034, 0.026), (0.168, 0.05, 0.032, 0.024), (0.158, 0.095, 0.034, 0.022), (0.151, 0.118, 0.036, 0.018))):
        rings.append([m @ Vector((rr + d * 0.5 * sx, w * 0.5 * sy, zz)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    vs = [[bm.verts.new(p) for p in ring] for ring in rings]
    for ra, rb in zip(vs, vs[1:]):
        for q in range(4):
            bm.faces.new((ra[q], ra[(q + 1) % 4], rb[(q + 1) % 4], rb[q]))
    bm.faces.new(list(reversed(vs[0])))
    bm.faces.new(vs[-1])
finish('crPosts', bm, M['crPost'], bevel=0.004, segments=3, smooth_sides=False)

bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=R, matrix=Matrix.Translation((K[0], K[1], ZC)))
finish('crGlobe', bm, M['crGlobe'], smooth_all=True)

FACING = 125.0            # the longitude turned to the camera: Timor's
LANDS = (                 # (lat, lon, half its height, half its width in degrees)
    (-25.0, 134.0, 12.0, 17.0), (-5.0, 141.0, 3.5, 9.0), (-42.0, 146.5, 2.0, 2.0),
    (48.0, 95.0, 17.0, 48.0), (63.0, 120.0, 8.0, 36.0), (15.0, 103.0, 9.0, 6.0), (21.0, 78.0, 11.0, 8.0), (30.0, 110.0, 10.0, 15.0),
    (23.0, 47.0, 8.0, 9.0), (5.0, 21.0, 30.0, 19.0), (22.0, 10.0, 10.0, 25.0), (50.0, 15.0, 9.0, 18.0), (64.0, 18.0, 6.0, 10.0),
    (0.0, 101.5, 5.0, 3.0), (0.5, 114.0, 4.0, 4.5), (-2.0, 121.0, 3.0, 2.0), (-7.3, 110.0, 1.3, 6.0), (-8.8, 125.2, 1.0, 3.2),
    (-8.6, 118.0, 0.8, 3.0), (36.0, 138.0, 5.0, 3.5), (12.0, 123.0, 6.0, 2.5), (24.0, 121.0, 1.8, 1.0), (7.5, 81.0, 1.7, 1.0),
    (45.0, -100.0, 20.0, 30.0), (-15.0, -60.0, 22.0, 14.0), (72.0, -40.0, 8.0, 15.0), (15.0, -90.0, 8.0, 8.0),
    (-38.0, 175.0, 5.0, 3.0), (-20.0, 47.0, 6.0, 3.0))


def direction(lat, lon):
    la, lo = math.radians(lat), math.radians(lon - FACING)
    return Vector((math.cos(la) * math.sin(lo), -math.cos(la) * math.cos(lo), math.sin(la)))


def is_land(v):
    lat = math.degrees(math.asin(max(-1.0, min(1.0, v.z))))
    lon = FACING + math.degrees(math.atan2(v.x, -v.y))
    if lat < -72.0:
        return True
    wob = 0.25 * mnoise.noise(v * 5.0) + 0.1 * mnoise.noise(v * 13.0 + Vector((3, 1, 2)))
    for clat, clon, hh, hw in LANDS:
        dl = ((lon - clon + 180.0) % 360.0) - 180.0
        if 1.0 - ((lat - clat) / hh) ** 2 - (dl / hw) ** 2 + wob > 0.0:
            return True
    return False


ON_GLOBE = set(bpy.data.objects)
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1.0)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if not is_land(f.calc_center_median().normalized())], context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
for v in bm.verts:
    v.co = Vector((K[0], K[1], ZC)) + v.co.normalized() * (R + 0.0015)
me = bpy.data.meshes.new('crContinents')
bm.to_mesh(me)
bm.free()
ob = bpy.data.objects.new('crContinents', me)
hq.COL.objects.link(ob)
me.materials.append(M['crLand'])
for p in me.polygons:
    p.use_smooth = True
sol = ob.modifiers.new('relief', 'SOLIDIFY')
sol.thickness = 0.004
sol.offset = 1.0
for lat in (-60, -30, 0, 30, 60):
    rr = (R + 0.003) * math.cos(math.radians(lat))
    tube(f'crLat{lat}', M['crGrid'], [(K[0] + rr * math.cos(2 * math.pi * k / 96), K[1] + rr * math.sin(2 * math.pi * k / 96), ZC + (R + 0.003) * math.sin(math.radians(lat))) for k in range(97)], 0.0022)
for k in range(12):
    lon = FACING + 15.0 + 30.0 * k
    tube(f'crLon{k}', M['crGrid'], [tuple(Vector((K[0], K[1], ZC)) + direction(lat, lon) * (R + 0.003)) for lat in range(-88, 89, 4)], 0.0022)

TILT = Matrix.Translation((K[0], K[1], ZC)) @ Matrix.Rotation(math.radians(-23.4), 4, 'X') @ Matrix.Translation((-K[0], -K[1], -ZC))
for ob in bpy.data.objects:
    if ob not in ON_GLOBE:
        ob.matrix_world = TILT @ ob.matrix_world        # the globe's axis tilted, its north pole leaning away

# ------------------------------------------------------------------ the statue: S its height, feet to the top of the head
S = 0.66
ZF = ZG1 - 0.006


def SP(x, y, z):
    return Vector((K[0] + x * S, K[1] + y * S, ZF + z * S))


def on_globe(x, y):
    """Where the robe's hem meets the globe, in the statue's units."""
    d = math.hypot(x * S, y * S)
    return (ZC + math.sqrt(max(0.0, R * R - d * d)) - 0.004 - ZF) / S


def body_ring(z, a, b, n=120, folds=0.0, hem=False):
    pts = []
    for k in range(n):
        t = 2 * math.pi * k / n
        f = folds * (abs(math.sin(8 * t + 0.4 * math.sin(3 * t))) ** 0.5 - 0.62)
        x, y = (a + f) * math.cos(t), (b + f) * math.sin(t)
        pts.append(SP(x, y, on_globe(x, y) if hem else z))
    return pts


# the robe to the waist, falling in folds and spreading a little on the globe
ROBE = [(0.0, 0.118, 0.084, 0.016), (0.04, 0.108, 0.078, 0.015), (0.16, 0.093, 0.068, 0.011), (0.3, 0.085, 0.062, 0.009), (0.44, 0.08, 0.058, 0.006), (0.5, 0.079, 0.057, 0.004)]
loft('crRobe', BRONZE, [body_ring(z, a, b, folds=f, hem=(j == 0)) for j, (z, a, b, f) in enumerate(ROBE)])
tube('crSash', BRONZE, [tuple(SP(0.084 * math.cos(2 * math.pi * k / 48), 0.061 * math.sin(2 * math.pi * k / 48), 0.495)) for k in range(49)], 0.008 * S)
tube('crSashEnd', BRONZE, [tuple(SP(0.03, -0.062, 0.49)), tuple(SP(0.034, -0.066, 0.4)), tuple(SP(0.03, -0.063, 0.32))], 0.007 * S)
TORSO = [(0.5, 0.079, 0.057), (0.6, 0.085, 0.059), (0.7, 0.1, 0.06), (0.76, 0.112, 0.058), (0.8, 0.108, 0.052), (0.825, 0.07, 0.044), (0.845, 0.034, 0.032), (0.87, 0.03, 0.03)]
loft('crTorso', BRONZE, [body_ring(z, a, b, n=64) for z, a, b in TORSO])


# the mantle over the shoulders, falling behind to the calves, its front edges tucked under at the chest
def mantle_ring(z, a, b, n=120):
    pts = []
    for k in range(n):
        t = 2 * math.pi * k / n
        e = math.sin(t)
        out = -0.02 + 0.046 * sst(-0.85, -0.35, e) + 0.005 * math.sin(9 * t) * sst(-0.3, 0.3, e)
        pts.append(SP((a + out) * math.cos(t), (b + out) * math.sin(t), z))
    return pts


MANTLE = [(0.81, 0.104, 0.05), (0.78, 0.114, 0.058), (0.7, 0.104, 0.062), (0.58, 0.09, 0.062), (0.45, 0.086, 0.064), (0.32, 0.092, 0.07), (0.2, 0.1, 0.076)]
loft('crMantle', BRONZE, [mantle_ring(z, a, b) for z, a, b in MANTLE], cap=False)


def sheet(name, top, bottom, nu=12, nv=16, th=0.007, folds=0.02, bow=(0.0, 0.0, 0.0)):
    """A hanging drape between its top edge top(u) and its hem bottom(u) (u 0..1 across), a little
    thick, falling in folds that deepen towards the hem."""
    bm = bmesh.new()
    grid = []
    for side in (-1, 1):
        rows = []
        for j in range(nv + 1):
            v = j / nv
            row = []
            for i in range(nu + 1):
                u = i / nu
                p = top(u).lerp(bottom(u), v)
                p += Vector((0.0, (side * th + folds * v * math.sin(u * math.pi * 3.0 + 0.7)) * S, 0.0)) + Vector(bow) * (S * u * math.sin(math.pi * v))
                row.append(bm.verts.new(p))
            rows.append(row)
        grid.append(rows)
    front, back = grid
    for j in range(nv):
        for i in range(nu):
            bm.faces.new((front[j][i], front[j][i + 1], front[j + 1][i + 1], front[j + 1][i]))
            bm.faces.new((back[j][i], back[j + 1][i], back[j + 1][i + 1], back[j][i + 1]))
    for j in range(nv):
        for i in (0, nu):
            bm.faces.new((front[j][i], front[j + 1][i], back[j + 1][i], back[j][i]))
    for i in range(nu):
        for j in (0, nv):
            bm.faces.new((front[j][i], back[j][i], back[j][i + 1], front[j][i + 1]))
    return finish(name, bm, BRONZE, smooth_all=True)


def limb(bm, p0, p1, r0, r1, segs=16):
    d = p1 - p0
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    m = Matrix.Translation((p0 + p1) / 2) @ q.to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r0, radius2=r1, depth=d.length, matrix=m)
    return q


def hand(bm, wrist, q, spread, thumb_side):
    """An open hand from the wrist along the frame q (its z the fingers' way, its y the palm's normal):
    the palm, four fingers spread and the thumb out to one side."""
    f = q.to_matrix().to_4x4()
    base_ = Matrix.Translation(wrist) @ f
    bmesh.ops.create_cube(bm, size=1.0, matrix=base_ @ Matrix.Translation((0, 0, 0.022 * S)) @ Matrix.Diagonal((0.05 * S, 0.016 * S, 0.05 * S, 1)))
    for k in range(4):
        a = math.radians(spread * (k - 1.5))
        x0 = (k - 1.5) * 0.012 * S
        tip = Vector((x0 + math.sin(a) * 0.045 * S, 0.0, 0.046 * S + math.cos(a) * 0.045 * S))
        limb(bm, base_ @ Vector((x0, 0.0, 0.044 * S)), base_ @ tip, 0.0065 * S, 0.005 * S, segs=8)
    limb(bm, base_ @ Vector((thumb_side * 0.022 * S, 0.0, 0.014 * S)), base_ @ Vector((thumb_side * 0.06 * S, -0.008 * S, 0.042 * S)), 0.0075 * S, 0.0055 * S, segs=8)


# the arms: the right raised high, the left held out a little above level; the sleeves wide to the elbow
ARMS = {
    -1: (SP(-0.098, 0.0, 0.78), SP(-0.19, -0.02, 0.94), SP(-0.215, -0.05, 1.095)),
    1: (SP(0.098, 0.0, 0.78), SP(0.27, -0.035, 0.832), SP(0.42, -0.07, 0.9)),
}
bm = bmesh.new()
for s_, (sh, el, wr) in ARMS.items():
    limb(bm, sh, el, 0.05 * S, 0.042 * S)
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.042 * S, matrix=Matrix.Translation(el))
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.05 * S, matrix=Matrix.Translation(sh))
    q = limb(bm, el, wr, 0.036 * S, 0.026 * S)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.04 * S, radius2=0.044 * S, depth=0.03 * S,
                          matrix=Matrix.Translation(el.lerp(wr, 0.25)) @ q.to_matrix().to_4x4())
    hand(bm, wr, q, 13.0 if s_ < 0 else 9.0, 1 if s_ < 0 else -1)
finish('crArms', bm, BRONZE, smooth_all=True)

# the mantle hanging from each arm beside the body, to the knee on the raised side, the thigh on the other
sh, el, wr = ARMS[-1]
sheet('crDrapeRight', lambda u: SP(-0.09, 0.02, 0.76).lerp(el + Vector((0.0, 0.02 * S, -0.03 * S)), u),
      lambda u: SP(-0.085 - 0.07 * u, 0.03, 0.3 - 0.03 * u), bow=(-0.03, 0.0, 0.0))
sh, el, wr = ARMS[1]
sheet('crDrapeLeft', lambda u: SP(0.09, 0.02, 0.76).lerp(el + Vector((0.0, 0.02 * S, -0.03 * S)), u),
      lambda u: SP(0.085 + 0.06 * u, 0.03, 0.4 + 0.08 * u), bow=(0.02, 0.0, -0.04))

# the head lifted to the sky, the long hair falling behind to the shoulders, the beard
hm = Matrix.Translation(SP(0, -0.005, 0.915)) @ Matrix.Rotation(-0.3, 4, 'X')
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0, matrix=hm @ Matrix.Diagonal((0.041 * S, 0.047 * S, 0.058 * S, 1)))
finish('crHead', bm, BRONZE, smooth_all=True)
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0, matrix=hm @ Matrix.Translation((0, 0.012 * S, 0.012 * S)) @ Matrix.Diagonal((0.048 * S, 0.047 * S, 0.059 * S, 1)))
bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=hm @ Matrix.Translation((0, 0.03 * S, -0.05 * S)) @ Matrix.Diagonal((0.05 * S, 0.026 * S, 0.062 * S, 1)))
for s_ in (-1, 1):
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=hm @ Matrix.Translation((s_ * 0.037 * S, 0.004 * S, -0.035 * S)) @ Matrix.Diagonal((0.014 * S, 0.026 * S, 0.055 * S, 1)))
finish('crHair', bm, BRONZE, smooth_all=True)
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=hm @ Matrix.Translation((0, -0.03 * S, -0.045 * S)) @ Matrix.Diagonal((0.028 * S, 0.021 * S, 0.03 * S, 1)))
finish('crBeard', bm, BRONZE, smooth_all=True)
box_m('crNose', BRONZE, hm @ Matrix.Translation((0, -0.047 * S, -0.004 * S)), (0.011 * S, 0.012 * S, 0.024 * S), bevel=0.002)
for s_ in (-1, 1):
    box_m(f'crBrow{s_}', BRONZE, hm @ Matrix.Translation((s_ * 0.015 * S, -0.043 * S, 0.013 * S)), (0.017 * S, 0.007 * S, 0.005 * S), bevel=0.0015)


# ------------------------------------------------------------------ the shore's laterite boulders
blobs = []
for _ in range(4000):
    if len(blobs) >= 90:
        break
    x, y = rng.uniform(-1.3, 1.3), rng.uniform(-1.3, 1.3)
    s = land_s(x, y)
    if not (-0.012 < s < 0.03) or beachy(x, y) or math.hypot(x, y) > 1.25:
        continue
    r = rng.uniform(0.008, 0.02)
    blobs.append(((x, y, G + max(0.0, land.z(x, y)) + 0.2 * r), r, rng.uniform(0.5, 0.75)))
    land.occupy(x, y, r)
for k, (ox, oy) in enumerate(((-0.55, -0.12), (-0.38, -0.42), (0.05, -0.6), (-0.6, 0.25), (0.5, -0.12))):   # outcrops on the knoll's slopes
    for _ in range(rng.randint(5, 9)):
        x, y = ox + rng.gauss(0.0, 0.03), oy + rng.gauss(0.0, 0.03)
        if near_stair(x, y, 0.05) or land_s(x, y) < 0.05:
            continue
        r = rng.uniform(0.014, 0.03)
        blobs.append(((x, y, G + land.ground(x, y, r) + 0.15 * r), r, rng.uniform(0.55, 0.8)))
        land.occupy(x, y, r)
blob_cloud('crBoulders', M['crRock'], blobs)


# ------------------------------------------------------------------ dry-season woodland in clumps on the cape, trees behind the beach
def wooded(x, y):
    s = land_s(x, y)
    if s < 0.06 or dk(x, y) < PLAZA + 0.05:
        return -1.0
    if beachy(x, y) and s < 0.13:
        return -1.0
    return min(0.4, s - 0.06) * 2.0


def keep_clear(x, y, r):
    return near_stair(x, y, 0.05 + r) or dk(x, y) < PLAZA + 0.03 + r


DRYWOOD = ('#556f39', '#66793f', '#768547')
CLUMPS = ((-0.42, 0.62, 0.22, 60), (0.15, 0.62, 0.2, 50), (0.62, 0.6, 0.26, 80), (0.98, 0.32, 0.2, 50), (-0.15, 1.05, 0.22, 60),
          (0.48, 1.08, 0.2, 50), (-0.52, -0.3, 0.16, 25), (0.36, -0.62, 0.12, 14), (-0.22, -0.56, 0.13, 18))
for k, (cx, cy, r, n) in enumerate(CLUMPS):
    wood(land, lambda x, y, cx=cx, cy=cy, r=r: min(1.0 - math.hypot(x - cx, y - cy) / r, wooded(x, y)), size=0.03, cap=n,
         seed=8 + k, gaps=0.15, edge=0.3, colours=DRYWOOD, avoid=keep_clear)
wood(land, wooded, size=0.026, cap=50, seed=40, gaps=0.7, colours=DRYWOOD, avoid=keep_clear)


# ------------------------------------------------------------------ two outrigger boats on the bay
def boat(name, x, y, rot):
    m = Matrix.Translation((x, y, G)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Scale(1.5, 4)
    rings = []
    for j in range(9):
        u = -1.0 + 2.0 * j / 8
        w = 0.011 * (1.0 - u ** 2) ** 0.6 + 0.0008
        rings.append([m @ Vector((u * 0.045, w * math.cos(t), 0.008 + 0.01 * math.sin(t) + 0.004 * u ** 2))
                      for t in [math.pi + math.pi * k / 10 for k in range(11)]])
    loft(name, M['crHull'], rings)
    for s_ in (-1, 1):
        tube(name + f'Band{s_}', M['crHullBand'], [tuple(m @ Vector((u * 0.045, s_ * (0.011 * (1.0 - u ** 2) ** 0.6 + 0.0008), 0.0075 + 0.004 * u ** 2)))
                                                  for u in (-0.92, -0.7, -0.4, 0.0, 0.4, 0.7, 0.92)], 0.0016)
    for s_ in (-1, 1):
        tube(name + f'Float{s_}', M['crPole'], [tuple(m @ Vector((u * 0.032, s_ * 0.034, 0.0015))) for u in (-1.0, 1.0)], 0.0022)
        for u in (-0.35, 0.35):
            tube(name + f'Boom{s_}{u}', M['crPole'], [tuple(m @ Vector((u * 0.045, 0.0, 0.009))), tuple(m @ Vector((u * 0.045, s_ * 0.034, 0.003)))], 0.0012)


boat('crBoat1', -0.72, -0.62, 0.5)
boat('crBoat2', -0.28, -1.05, -0.3)

# ------------------------------------------------------------------ people on the summit, the stair and the beach
SHIRTS = ('red', 'blue', 'yellow', 'green', 'white')
for k in range(9):
    a = rng.uniform(0, 2 * math.pi)
    d = rng.uniform(0.32, 0.37)
    x, y = polar(math.degrees(a), d)
    person(f'crSummit{k}', x, y, a + math.pi, SHIRTS[k % 5], z=ZP, scale=0.55)
for k, f in enumerate((0.2, 0.45, 0.7)):
    x, y, a = pts[int(f * (len(pts) - 1))]
    person(f'crClimber{k}', x, y, a + math.pi / 2, SHIRTS[(k + 2) % 5], z=G + land.z(x, y) + 0.004, scale=0.55)
for k, (x, y) in enumerate(((0.68, -0.33), (0.82, -0.25), (1.02, -0.17), (1.1, -0.2), (0.6, -0.4))):
    if land_s(x, y) > 0.0:
        person(f'crBeach{k}', x, y, rng.uniform(0, 6), SHIRTS[k % 5], z=G + land.z(x, y), scale=0.55)

TURN = Matrix.Rotation(math.radians(-32), 4, 'Z')
for ob in bpy.data.objects:
    if ob not in BEFORE:
        ob.matrix_world = TURN @ ob.matrix_world

render('cristo-rei-of-dili')
