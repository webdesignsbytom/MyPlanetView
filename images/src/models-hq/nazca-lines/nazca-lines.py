# The Nazca Lines in the high-quality look (hq.py, parts.py), laid out in metres: the hummingbird
# geoglyph, 93 m from its beak to its tail, drawn large across the pampa in one unbroken pale line
# where the dark weathered stones were swept aside, the swept stones lying in low darker banks along
# both its edges; its long straight beak, round head, its wings spread with four feathers each and its
# fanned tail. Beside it a long straight line and a trapezoid swept the same way. The pampa's dark
# brown pebbly ground, strewn with stones. In front the Pan-American Highway, its shoulders, lines and
# dashes, and beside it the steel viewing tower: four posts braced crosswise, stairs zigzagging up to
# the railed platform at 13 m; a ticket hut, a car and a minibus in the lay-by. Visitors at real size.
# The lines are drawn about twice their width so they read; the tower stands some way from the
# hummingbird, brought beside it here.
# Run: blender -b --factory-startup -P nazca-lines.py -- nazca-lines-1024.png 1024 nazca-lines.blend [samples]
import os, sys, random
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(2620036)
PL = Plan(0.029, origin=(0.0, 0.0))
S = PL.S

# ------------------------------------------------------------------ the plan
BC, BA = (-3.0, 6.0), math.radians(13.0)          # the hummingbird's middle and the way its beak points
LW = 1.5                                          # the lines' width
CAM = (-0.208, -0.978)                            # towards the viewer
ROAD_P, ROAD_D = (38.0 * CAM[0], 38.0 * CAM[1]), (0.978, -0.208)
TOWER = (-21.9, -26.05)


def bird():
    """The hummingbird's line, as (u across, v along the beak) points, one closed loop."""
    half = [(1.6, 15.0), (2.9, 13.8), (3.7, 11.0), (3.2, 8.0), (4.6, 4.0),
            (12.0, 7.0), (22.0, 8.2), (33.0, 7.0), (27.5, 3.6), (32.5, 1.2), (26.5, -1.8), (30.5, -4.4), (24.5, -6.6), (27.0, -9.6),
            (18.0, -7.4), (10.0, -5.4), (4.4, -5.0), (3.8, -12.0), (2.6, -20.0),
            (7.6, -38.5), (5.8, -30.5), (4.0, -41.5), (2.0, -31.0)]
    loop = [(0.0, 48.0)] + half + [(0.0, -43.5)] + [(-u, v) for u, v in reversed(half)]
    c, s = math.cos(BA), math.sin(BA)
    return [(BC[0] + v * c - u * s, BC[1] + v * s + u * c) for u, v in loop]


BIRD = bird()
LONG_LINE = [(-48.0, 18.0), (-10.0, 48.0)]
TRAPEZOID = [(16.0, -8.5), (45.5, -17.0), (42.5, -27.0), (15.2, -11.4)]


def road_dist(X, Y):
    return abs((X - ROAD_P[0]) * -ROAD_D[1] + (Y - ROAD_P[1]) * ROAD_D[0])


def H(X, Y):
    fade = min(1.0, max(0.0, (road_dist(X, Y) - 8.0) / 10.0)) * min(1.0, max(0.0, (PL.reach - 1.0 - math.hypot(X, Y)) / 6.0))
    return 0.35 * math.sin(X / 17.0 + 0.6) * math.cos(Y / 13.0) * fade


# ------------------------------------------------------------------ the swept lines, drawn into the ground's colour
W = 2048
CELL = 3.0 / W
AXIS = ((np.arange(W) + 0.5) * CELL - 1.5) / S    # each pixel's middle, in metres
SWEPT = np.zeros((W, W), np.float32)              # where the stones were swept away
BANK = np.zeros((W, W), np.float32)               # where they were heaped


def span(lo, hi):
    return max(0, int((lo * S + 1.5) / CELL)), min(W, int((hi * S + 1.5) / CELL) + 2)


def stroke(pts, w, closed=False):
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + (pts[:1] if closed else [])):
        pad = w / 2 + 0.8
        i0, i1 = span(min(ax, bx) - pad, max(ax, bx) + pad)
        j0, j1 = span(min(ay, by) - pad, max(ay, by) + pad)
        if i0 >= i1 or j0 >= j1:
            continue
        gx, gy = AXIS[None, i0:i1], AXIS[j0:j1, None]
        dx, dy = bx - ax, by - ay
        f = np.clip(((gx - ax) * dx + (gy - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        d = np.hypot(gx - ax - f * dx, gy - ay - f * dy)
        SWEPT[j0:j1, i0:i1] = np.maximum(SWEPT[j0:j1, i0:i1], np.clip((w / 2 + 0.05 - d) / 0.1, 0.0, 1.0))
        BANK[j0:j1, i0:i1] = np.maximum(BANK[j0:j1, i0:i1], np.clip((d - w / 2 + 0.05) / 0.1, 0.0, 1.0) * np.clip((w / 2 + 0.6 - d) / 0.2, 0.0, 1.0))


def fill(poly):
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    i0, i1 = span(min(xs), max(xs))
    j0, j1 = span(min(ys), max(ys))
    gx, gy = AXIS[None, i0:i1], AXIS[j0:j1, None]
    inside = np.zeros((j1 - j0, i1 - i0), bool)
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        cross = (ay > gy) != (by > gy)
        inside ^= cross & (gx < ax + (gy - ay) * (bx - ax) / (by - ay + 1e-12))
    SWEPT[j0:j1, i0:i1] = np.maximum(SWEPT[j0:j1, i0:i1], inside)


stroke(BIRD, LW, closed=True)
stroke(LONG_LINE, LW * 1.4)
fill(TRAPEZOID)
stroke(TRAPEZOID, 0.4, closed=True)
BANK *= 1.0 - SWEPT


def swept_at(X, Y):
    i, j = int((X * S + 1.5) / CELL), int((Y * S + 1.5) / CELL)
    return SWEPT[j, i] + BANK[j, i]


def pampa():
    """The pampa's ground: dark brown pebbles over paler sand, the swept lines pale, the banks darker."""
    img = bpy.data.images.new('nzLines', W, W, alpha=False, float_buffer=False)
    img.colorspace_settings.name = 'Non-Color'
    img.pixels.foreach_set(np.dstack([SWEPT, BANK, np.zeros_like(SWEPT), np.ones_like(SWEPT)]).ravel())
    img.pack()
    mat = material('nzPampa', '#7b6751', 0.95)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    obj = n.new('ShaderNodeTexCoord').outputs['Object']
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1 / 3, 1 / 3, 1.0)
    mp.inputs['Location'].default_value = (0.5, 0.5, 0.0)
    l.new(obj, mp.inputs['Vector'])
    tex = n.new('ShaderNodeTexImage')
    tex.image, tex.extension, tex.interpolation = img, 'EXTEND', 'Linear'
    l.new(mp.outputs['Vector'], tex.inputs['Vector'])
    sep = n.new('ShaderNodeSeparateColor')
    l.new(tex.outputs['Color'], sep.inputs['Color'])
    pebbles = n.new('ShaderNodeTexVoronoi')
    pebbles.inputs['Scale'].default_value = 1.0 / (0.3 * S)
    l.new(obj, pebbles.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.25, lin('#625140')
    els[1].position, els[1].color = 0.8, lin('#927c61')
    els.new(0.5).color = lin('#7b6751')
    pick = n.new('ShaderNodeSeparateColor')
    l.new(pebbles.outputs['Color'], pick.inputs['Color'])
    l.new(pick.outputs[0], ramp.inputs['Fac'])
    patches = n.new('ShaderNodeTexNoise')
    patches.inputs['Scale'].default_value = 1.0 / (14.0 * S)
    patches.inputs['Detail'].default_value = 4.0
    l.new(obj, patches.inputs['Vector'])
    zone = n.new('ShaderNodeMapRange')
    zone.inputs['From Min'].default_value, zone.inputs['From Max'].default_value, zone.inputs['To Max'].default_value = 0.4, 0.7, 0.45
    l.new(patches.outputs['Fac'], zone.inputs['Value'])

    def mix(fac, a, b):
        mx = n.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        l.new(fac, mx.inputs['Factor'])
        l.new(a, mx.inputs[6])
        mx.inputs[7].default_value = lin(b)
        return mx.outputs[2]

    col = mix(zone.outputs['Result'], ramp.outputs['Color'], '#988268')
    col = mix(sep.outputs[1], col, '#54463a')
    col = mix(sep.outputs[0], col, '#d6c3a0')
    l.new(col, bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.5
    bump.inputs['Distance'].default_value = 0.002
    l.new(pebbles.outputs['Distance'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


land = ground_tile(lambda x, y: H(x / S, y / S) * S, [pampa()], lambda z, nz, x, y: 0, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
MATS = {
    'stone': material('nzStone', '#5f4f41', 0.9, vary='#6e5c4b', vary_scale=60, bump=0.6, bump_scale=300),
    'asphalt': material('nzAsphalt', '#4f4d4b', 0.9, vary='#57534f', vary_scale=60, bump=0.3, bump_scale=600),
    'shoulder': material('nzShoulder', '#9a8a74', 0.95, vary='#8d7e69', vary_scale=80, bump=0.5, bump_scale=600),
    'yellow': material('nzYellow', '#d9b640', 0.7),
    'white': material('nzWhite', '#e6e4dc', 0.7),
    'steel': material('nzSteel', '#8e9297', 0.45, metallic=0.5),
    'concrete': material('nzConcrete', '#b4aea2', 0.9),
    'adobe': material('nzAdobe', '#c9b48f', 0.9, vary='#bea984', vary_scale=40, bump=0.4, bump_scale=300),
    'roof': material('nzRoof', '#7b6a58', 0.8),
    'dark': material('nzDark', '#3c3834', 0.9),
    'car': material('nzCar', '#e6e5e0', 0.35, coat=0.6),
    'bus': material('nzBus', '#dfe3e7', 0.35, coat=0.6),
    'stripe': material('nzStripe', '#3f6f9a', 0.4),
    'glass': material('nzGlass', '#39434b', 0.15),
    'tyre': material('nzTyre', '#2f2d2c', 0.9),
}


def frame(x, y, z, *turns):
    m = Matrix.Translation(Vector((*PL.xy(x, y), G + z * S)))
    for t in turns:
        m = m @ t
    return m @ Matrix.Translation(Vector((0.0, 0.0, -G)))


def build_at(m, make):
    """Builds make(kit) about the origin, then moves it all by m."""
    before = set(bpy.data.objects)
    kit = Kit(PL)
    make(kit)
    kit.build(MATS)
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = m @ ob.matrix_world


ALONG = Matrix.Rotation(math.atan2(ROAD_D[1], ROAD_D[0]), 4, 'Z')   # turned to run with the road

# ------------------------------------------------------------------ the Pan-American Highway


def band(role, off0, off1, z0, z1, a=-80.0, b=80.0):
    (px, py), (ux, uy), (nx, ny) = ROAD_P, ROAD_D, (-ROAD_D[1], ROAD_D[0])
    K.clipped(role, [(px + ux * a + nx * off0, py + uy * a + ny * off0), (px + ux * b + nx * off0, py + uy * b + ny * off0),
                     (px + ux * b + nx * off1, py + uy * b + ny * off1), (px + ux * a + nx * off1, py + uy * a + ny * off1)], z0, z1)


band('shoulder', -5.4, 5.4, -0.25, 0.08)
band('asphalt', -3.75, 3.75, -0.2, 0.16)
for off in (-3.45, 3.45):
    band('white', off - 0.08, off + 0.08, 0.15, 0.18)
for k in range(-10, 11):
    band('yellow', -0.08, 0.08, 0.15, 0.18, k * 8.0, k * 8.0 + 4.0)
band('shoulder', 5.0, 13.0, -0.25, 0.1, -24.0, -5.0)   # the lay-by

# ------------------------------------------------------------------ the viewing tower, its hut, a car and a minibus
LEVELS = [3.25 * k for k in range(5)]


def tower(kit):
    for sx in (-1, 1):
        for sy in (-1, 1):
            kit.box('concrete', sx * 1.6 - 0.35, sy * 1.6 - 0.35, sx * 1.6 + 0.35, sy * 1.6 + 0.35, -0.3, 0.2)
            kit.box('steel', sx * 1.6 - 0.1, sy * 1.6 - 0.1, sx * 1.6 + 0.1, sy * 1.6 + 0.1, 0.15, 13.1)
    for z in LEVELS[1:4]:
        for s in (-1, 1):
            kit.box('steel', -1.6, s * 1.6 - 0.07, 1.6, s * 1.6 + 0.07, z - 0.14, z)
            kit.box('steel', s * 1.6 - 0.07, -1.6, s * 1.6 + 0.07, 1.6, z - 0.14, z)
    for k, (z0, z1) in enumerate(zip(LEVELS, LEVELS[1:])):
        for s in (-1, 1):
            for a, b in ((-1, 1), (1, -1)):
                bar(f'nzBraceX{k}{s}{a}', MATS['steel'], PL.p(a * 1.6, s * 1.62, z0 + 0.1), PL.p(b * 1.6, s * 1.62, z1 - 0.1), 0.06 * S)
                bar(f'nzBraceY{k}{s}{a}', MATS['steel'], PL.p(s * 1.62, a * 1.6, z0 + 0.1), PL.p(s * 1.62, b * 1.6, z1 - 0.1), 0.06 * S)
        side, way = (-1, 1) if k % 2 == 0 else (1, -1)
        xa, xb = sorted((side * 0.3, side * 1.45))
        for st in range(13):                      # the treads, then the landing they climb to
            y = -way * 1.3 + way * (st + 0.5) * 0.2
            z = z0 + (st + 1) * 0.25
            kit.box('steel', xa, y - 0.11, xb, y + 0.11, z - 0.04, z)
        for x in (xa, xb):
            bar(f'nzStringer{k}{x:.1f}', MATS['steel'], PL.p(x, -way * 1.3, z0 - 0.1), PL.p(x, way * 1.3, z1 - 0.1), 0.05 * S)
        bar(f'nzHandrail{k}', MATS['steel'], PL.p(side * 0.3, -way * 1.3, z0 + 0.95), PL.p(side * 0.3, way * 1.3, z1 + 0.9), 0.04 * S)
        if k < 3:
            kit.box('steel', -1.45, min(way * 1.3, way * 1.56), 1.45, max(way * 1.3, way * 1.56), z1 - 0.07, z1 - 0.01)
    kit.box('steel', -1.95, -1.95, 1.95, 1.95, 13.0, 13.15)   # the platform and its railing
    for k in range(5):
        u = -1.9 + 0.95 * k
        for x, y in ((u, -1.9), (u, 1.9), (-1.9, u), (1.9, u)):
            kit.box('steel', x - 0.04, y - 0.04, x + 0.04, y + 0.04, 13.15, 14.2)
    for z0, z1 in ((13.65, 13.7), (14.16, 14.24)):
        for s in (-1, 1):
            kit.box('steel', -1.94, s * 1.9 - 0.03, 1.94, s * 1.9 + 0.03, z0, z1)
            kit.box('steel', s * 1.9 - 0.03, -1.87, s * 1.9 + 0.03, 1.87, z0, z1)


def hut(kit):
    kit.box('adobe', -1.6, -1.2, 1.6, 1.2, -0.2, 2.62)
    kit.box('roof', -1.9, -1.5, 1.9, 1.5, 2.6, 2.8)
    kit.relief('dark', 0.0, -1.2, 0.0, -1.0, -0.1, 0.03, [(-0.45, 0.0), (0.45, 0.0), (0.45, 2.0), (-0.45, 2.0)])
    kit.relief('glass', 1.0, -1.2, 0.0, -1.0, -0.1, 0.03, [(-0.4, 1.0), (0.4, 1.0), (0.4, 1.8), (-0.4, 1.8)])


def car(kit):
    kit.box('car', -2.1, -0.85, 2.1, 0.85, 0.35, 1.0)
    kit.box('car', -1.0, -0.76, 1.1, 0.76, 0.98, 1.45)
    kit.box('glass', -0.92, -0.79, 1.02, 0.79, 1.04, 1.38)
    for x in (-1.35, 1.35):
        for y in (-0.8, 0.8):
            kit.box('tyre', x - 0.32, y - 0.12, x + 0.32, y + 0.12, 0.0, 0.62)


def minibus(kit):
    kit.box('bus', -3.0, -1.1, 3.0, 1.1, 0.4, 2.7)
    kit.box('glass', -2.7, -1.12, 2.92, 1.12, 1.55, 2.3)
    kit.box('stripe', -3.02, -1.13, 3.02, 1.13, 1.0, 1.25)
    for x in (-2.0, 2.0):
        for y in (-1.0, 1.0):
            kit.box('tyre', x - 0.42, y - 0.15, x + 0.42, y + 0.15, 0.0, 0.84)


def on_road(a, off):
    (px, py), (ux, uy), (nx, ny) = ROAD_P, ROAD_D, (-ROAD_D[1], ROAD_D[0])
    return px + ux * a + nx * off, py + uy * a + ny * off


build_at(frame(*TOWER, 0.0, ALONG), tower)
hx, hy = on_road(-8.5, 12.0)
build_at(frame(hx, hy, 0.0, ALONG), hut)
cx, cy = on_road(-10.5, 7.2)
build_at(frame(cx, cy, 0.1, ALONG), car)
mx, my = on_road(-20.0, 7.4)
build_at(frame(mx, my, 0.1, ALONG), minibus)

# ------------------------------------------------------------------ stones strewn on the pampa, none on the swept lines
for _ in range(900):
    x, y = rng.uniform(-50.0, 50.0), rng.uniform(-50.0, 50.0)
    if math.hypot(x, y) < PL.reach - 1.0 and road_dist(x, y) > 6.5 and swept_at(x, y) < 0.01 and math.hypot(x - TOWER[0], y - TOWER[1]) > 4.0:
        K.blob('stone', x, y, H(x, y), rng.uniform(0.15, 0.45), 0.55)

# ------------------------------------------------------------------ visitors
tx, ty = TOWER
spots = [(tx - 1.0, ty + 0.6, 13.15), (tx + 0.9, ty + 1.1, 13.15), (tx + 0.3, ty - 1.0, 13.15), (tx + 2.8, ty - 1.6, 0.0), (tx - 2.6, ty - 2.4, 0.0),
         on_road(-13.0, 6.4) + (0.1,), on_road(-17.0, 6.8) + (0.1,)]
K.people(spots, PL.people_scale(1.0), seed=2620036)

K.build(MATS)
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the pampa turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('nazca-lines')
