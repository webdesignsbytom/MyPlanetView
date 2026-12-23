# The Völklingen Ironworks in the high-quality look (hq.py, parts.py), laid out in metres, drawn smaller
# and closer together than it is. The row of six blast furnaces: each its plated rusty shell swelling at
# the bosh and narrowing up the stack, on its ring of columns, with the hot-blast ring and its tuyeres
# round the hearth, inside its steel frame of columns, beams and cross bracing; on top the charging
# platform running the length of the row with its railings and the trusses under it, each furnace's bell
# housing, its four gas uptakes joining in pairs under the bleeder pipes and the downcomer falling to
# its dust catcher on legs. In front the big gas mains on their trestles; behind the row of hot-blast
# stoves with their domes and the hot-blast main; the inclined skip hoist climbing to the platform; two
# tall chimneys; the railway along the front; birches growing in the gravel, and visitors up on the
# platform and below. Dark rust and grey steel.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P volklingen.py -- volklingen-1024.png 1024 volklingen.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.05, origin=(1.0, 2.0))
S = PL.S
M['vkRust'] = cavity(banded(material('vkRust', '#7c4b2f', 0.75, vary='#683e27', vary_scale=6, bump=0.35, bump_scale=200), 'Z', 0.314 / (1.2 * S),
                            strength=0.25), 0.03, 0.55)
M['vkRustPipe'] = cavity(material('vkRustPipe', '#7f5034', 0.7, vary='#6a422b', vary_scale=6, bump=0.3, bump_scale=200), 0.03, 0.5)
M['vkSteel'] = cavity(material('vkSteel', '#5c6166', 0.55, vary='#535860', vary_scale=10, bump=0.15, bump_scale=200), 0.02, 0.45)
M['vkDark'] = cavity(material('vkDark', '#3d4146', 0.6, vary='#363a3f', vary_scale=10, bump=0.15, bump_scale=200), 0.02, 0.45)
M['vkStack'] = cavity(banded(material('vkStack', '#76563f', 0.85, vary='#6a4c37', vary_scale=8, bump=0.3, bump_scale=300), 'Z', 0.314 / (0.5 * S),
                             strength=0.2), 0.03, 0.5)
M['vkGround'] = material('vkGround', '#8d887d', 0.95, vary='#7c776c', vary_scale=30, bump=0.5, bump_scale=400)
M['vkMoss'] = material('vkMoss', '#7d9550', 0.9, vary='#6c8645', vary_scale=20, bump=0.4, bump_scale=300)
M['vkConcrete'] = cavity(material('vkConcrete', '#a9a59b', 0.85, vary='#9d998f', vary_scale=14, bump=0.2, bump_scale=200), 0.03, 0.45)
M['vkBirch'] = material('vkBirch', '#9cc46a', 0.85, vary='#a9cf78', vary_scale=14, bump=0.3, bump_scale=120)
M['vkBark'] = material('vkBark', '#ece8df', 0.7)
M['vkSleeper'] = material('vkSleeper', '#4f4943', 0.85)
Z0 = 0.05
FX = [-19.0 + 7.6 * k for k in range(6)]          # the furnaces along the row
FY = 2.0
FR = 3.6                                           # their frames' half width
PZ = 24.0                                          # the charging platform
DY = -10.5                                         # the dust catchers
SY = 12.0                                          # the hot-blast stoves


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def height(x, y):
    """The works yard, flat; the edges of the base rising a little where the grass has come back."""
    mx, my = x / S + PL.ox, y / S + PL.oy
    return (Z0 + 0.4 * smooth((PL.r(mx, my) - 24.0) / 4.0) * (1.0 + 0.5 * math.sin(mx * 0.4 + my * 0.3))) * S


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if PL.r(mx, my) > 24.5 + 1.5 * math.sin(mx * 0.5 + my * 0.7):
        return 1
    if -25.0 < mx < 25.0 and -14.0 < my < 16.0:
        return 2
    return 0


land = ground_tile(height, [M['vkGround'], M['vkMoss'], M['vkConcrete']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def beam(role, a, b, t):
    """A square steel member from a to b (points in metres), t thick."""
    bm = K.bm(role)
    pa, pb = PL.p(*a), PL.p(*b)
    d = (pb - pa).normalized()
    up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    u = d.cross(up).normalized() * (t * S / 2)
    v = d.cross(u).normalized() * (t * S / 2)
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    add_prism(bm, [bm.verts.new(pa + su * u + sv * v) for su, sv in corners], [bm.verts.new(pb + su * u + sv * v) for su, sv in corners])


def pipe(name, mat, pts, r):
    tube(name, mat, [PL.p(*q).to_tuple() for q in pts], r * S)


def ring(cx, cy, z, r, n=24):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n), z) for k in range(n + 1)]


# ------------------------------------------------------------------ the blast furnaces
for i, x in enumerate(FX):
    lathe(f'furnace{i}', M['vkRust'], [(a * S, b * S) for a, b in ((0.0, 0.0), (2.6, 0.0), (2.6, 4.5), (3.2, 8.0), (3.15, 9.5), (2.2, 22.0), (1.9, PZ),
                                                                     (1.9, PZ + 0.2), (0.0, PZ + 0.2))], PL.p(x, FY, 1.5), segs=32)
    for z in (11.0, 15.0, 19.0):
        rr = 3.15 - (3.15 - 2.2) * (z - 8.0) / 14.0
        annulus(f'hoop{i}_{int(z)}', M['vkDark'], (rr + 0.12) * S, (rr - 0.3) * S, PL.p(0, 0, z).z, PL.p(0, 0, z + 0.4).z, segs=32, center=PL.xy(x, FY))
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        K.box('dark', x + 2.3 * math.cos(a) - 0.25, FY + 2.3 * math.sin(a) - 0.25, x + 2.3 * math.cos(a) + 0.25, FY + 2.3 * math.sin(a) + 0.25, 0.0, 1.6)
    pipe(f'bustle{i}', M['vkRustPipe'], ring(x, FY, 7.0, 4.3), 0.55)
    for k in range(10):
        a = 2 * math.pi * k / 10
        pipe(f'tuyere{i}_{k}', M['vkSteel'], [(x + 4.3 * math.cos(a), FY + 4.3 * math.sin(a), 6.6), (x + 2.9 * math.cos(a), FY + 2.9 * math.sin(a), 5.6)], 0.16)
    # its frame: corner columns, beams and cross bracing
    corners = [(x - FR, FY - FR), (x + FR, FY - FR), (x + FR, FY + FR), (x - FR, FY + FR)]
    for cx, cy in corners:
        K.box('steel', cx - 0.3, cy - 0.3, cx + 0.3, cy + 0.3, -0.3, PZ)
    for z0, z1 in ((0.5, 8.5), (8.5, 16.0), (16.0, PZ - 0.8)):
        for k in range(4):
            (ax, ay), (bx, by) = corners[k], corners[(k + 1) % 4]
            beam('steel', (ax, ay, z1), (bx, by, z1), 0.45)
            if k == 3 or i in (0, 5) or z0 < 1.0:
                beam('steel', (ax, ay, z0), (bx, by, z1), 0.22)
                beam('steel', (bx, by, z0), (ax, ay, z1), 0.22)
    # the bell housing, the gas uptakes, bleeders and the downcomer
    cylinder(f'bell{i}', M['vkSteel'], 1.9 * S, 3.0 * S, PL.p(x, FY, PZ + 0.8), segs=24)
    lathe(f'bellTop{i}', M['vkDark'], [(0.0, 0.0), (2.0 * S, 0.0), (1.2 * S, 0.9 * S), (0.5 * S, 1.4 * S), (0.0, 1.4 * S)], PL.p(x, FY, PZ + 3.8), segs=24)
    for sy in (-1, 1):
        jy = FY + sy * 1.5
        for sx in (-1, 1):
            pipe(f'uptake{i}{sx}{sy}', M['vkRustPipe'], [(x + sx * 1.3, FY + sy * 1.3, PZ + 2.0), (x + sx * 1.3, FY + sy * 1.3, PZ + 7.0),
                                                        (x + sx * 0.5, jy, PZ + 8.8), (x, jy, PZ + 9.2)], 0.45)
        pipe(f'bleeder{i}{sy}', M['vkSteel'], [(x, jy, PZ + 9.0), (x, jy, PZ + 12.0)], 0.35)
        cylinder(f'bleederCap{i}{sy}', M['vkDark'], 0.55 * S, 0.5 * S, PL.p(x, jy, PZ + 12.0), segs=12)
    pipe(f'downcomer{i}', M['vkRustPipe'], [(x, FY - 1.5, PZ + 9.0), (x, FY - 4.0, PZ + 7.5), (x, DY + 1.0, 18.5), (x, DY, 16.4)], 0.7)
    lathe(f'dustCatcher{i}', M['vkRust'], [(a * S, b * S) for a, b in ((0.0, 0.0), (0.5, 0.0), (1.9, 3.0), (1.9, 8.0), (1.3, 9.2), (0.0, 9.6))],
          PL.p(x, DY, 7.0), segs=24)
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k
        K.box('steel', x + 1.5 * math.cos(a) - 0.2, DY + 1.5 * math.sin(a) - 0.2, x + 1.5 * math.cos(a) + 0.2, DY + 1.5 * math.sin(a) + 0.2, -0.3, 10.5)
    pipe(f'dustDrop{i}', M['vkSteel'], [(x, DY, 7.1), (x, DY, 3.2)], 0.3)

# ------------------------------------------------------------------ the charging platform, its trusses and railings
x0, x1 = FX[0] - FR - 0.6, FX[-1] + FR + 0.6
K.box('dark', x0, FY - FR - 0.6, x1, FY + FR + 0.6, PZ, PZ + 0.7)
for y in (FY - FR - 0.6, FY + FR + 0.6):
    beam('steel', (x0, y, PZ - 2.6), (x1, y, PZ - 2.6), 0.35)
    n = int((x1 - x0) / 2.4)
    for k in range(n):
        xa, xb = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        za, zb = (PZ - 2.6, PZ) if k % 2 else (PZ, PZ - 2.6)
        beam('steel', (xa, y, za), (xb, y, zb), 0.22)
    sy = -1 if y < FY else 1
    m = int((x1 - x0) / 1.6)
    for k in range(m + 1):
        xp = x0 + (x1 - x0) * k / m
        K.box('rail', xp - 0.05, y - 0.05 * sy - 0.05, xp + 0.05, y - 0.05 * sy + 0.05, PZ + 0.7, PZ + 1.8)
    pipe(f'handrail{sy}', M['vkSteel'], [(x0, y - 0.05 * sy, PZ + 1.8), (x1, y - 0.05 * sy, PZ + 1.8)], 0.06)
    pipe(f'midrail{sy}', M['vkSteel'], [(x0, y - 0.05 * sy, PZ + 1.25), (x1, y - 0.05 * sy, PZ + 1.25)], 0.04)

# ------------------------------------------------------------------ the gas mains in front, on trestles
for name, mat, y, z, r in (('rawMain', M['vkRustPipe'], DY, 15.0, 0.95), ('cleanMain', M['vkSteel'], FY - FR - 1.0, 19.5, 0.75)):
    pipe(name, mat, [(x0 - 1.5, y, z), (x1 + 1.0, y, z)], r)
for x in [FX[0] - 4.0] + [(a + b) / 2 for a, b in zip(FX, FX[1:])] + [FX[-1] + 4.0]:
    beam('steel', (x - 1.2, DY, -0.3), (x, DY, 14.1), 0.3)
    beam('steel', (x + 1.2, DY, -0.3), (x, DY, 14.1), 0.3)
    beam('steel', (x - 1.0, DY, 14.1), (x + 1.0, DY, 14.1), 0.3)
for x in FX:
    for cx in (x - FR, x + FR):
        beam('steel', (cx, FY - FR, 19.5), (cx, FY - FR - 1.0, 18.6), 0.25)
    pipe(f'gasLink{x:.0f}', M['vkSteel'], [(x + 2.6, DY + 1.0, 15.0), (x + 2.6, FY - FR - 1.0, 19.5)], 0.4)

# ------------------------------------------------------------------ the hot-blast stoves and main behind
for k in range(7):
    x = -20.0 + 40.0 * k / 6
    lathe(f'stove{k}', M['vkRust'], [(a * S, b * S) for a, b in ((0.0, 0.0), (2.9, 0.0), (2.9, 24.0), (2.6, 25.6), (1.8, 26.8), (0.0, 27.4))],
          PL.p(x, SY, -0.3), segs=28)
    for z in (6.0, 12.0, 18.0):
        annulus(f'stoveHoop{k}_{int(z)}', M['vkDark'], 3.0 * S, 2.6 * S, PL.p(0, 0, z).z, PL.p(0, 0, z + 0.35).z, segs=28, center=PL.xy(x, SY))
pipe('hotBlastMain', M['vkRustPipe'], [(-23.0, 7.6, 7.0), (23.0, 7.6, 7.0)], 0.8)
for x in FX:
    pipe(f'hotBlastLink{x:.0f}', M['vkRustPipe'], [(x, 7.6, 7.0), (x, FY + 4.3, 7.0)], 0.55)

# ------------------------------------------------------------------ the inclined skip hoist
top, foot = (FX[-1] + FR + 0.6, FY - 0.5, PZ + 0.5), (22.5, -13.0, 0.0)
for s in (-1.1, 1.1):
    for dz in (0.0, 2.2):
        beam('steel', (top[0] + s, top[1], top[2] + dz), (foot[0] + s, foot[1], foot[2] + dz), 0.35)
n = 9
for k in range(n + 1):
    t = k / n
    px, py, pz = top[0] + (foot[0] - top[0]) * t, top[1] + (foot[1] - top[1]) * t, top[2] + (foot[2] - top[2]) * t
    beam('steel', (px - 1.1, py, pz), (px + 1.1, py, pz), 0.25)
    beam('steel', (px - 1.1, py, pz + 2.2), (px + 1.1, py, pz + 2.2), 0.25)
    beam('steel', (px - 1.1, py, pz), (px - 1.1, py, pz + 2.2), 0.25)
    beam('steel', (px + 1.1, py, pz), (px + 1.1, py, pz + 2.2), 0.25)
    if k < n:
        q = (top[0] + (foot[0] - top[0]) * (k + 1) / n, top[1] + (foot[1] - top[1]) * (k + 1) / n, top[2] + (foot[2] - top[2]) * (k + 1) / n)
        for s in (-1.1, 1.1):
            beam('steel', (px + s, py, pz), (q[0] + s, q[1], q[2] + 2.2), 0.18)
for k in range(3):
    t = 0.25 + 0.25 * k
    px, py, pz = top[0] + (foot[0] - top[0]) * t, top[1] + (foot[1] - top[1]) * t, top[2] + (foot[2] - top[2]) * t
    beam('steel', (px, py, pz), (px, py, -0.3), 0.4)
K.box('dark', foot[0] - 1.6, foot[1] - 1.6, foot[0] + 1.6, foot[1] + 0.8, -0.3, 1.2)

# ------------------------------------------------------------------ chimneys, railway, birches, people
for k, (x, y) in enumerate(((-24.0, 10.0), (25.0, 8.0))):
    lathe(f'chimney{k}', M['vkStack'], [(a * S, b * S) for a, b in ((0.0, 0.0), (1.7, 0.0), (1.7, 1.5), (1.05, 34.0), (1.25, 34.6), (1.25, 35.2), (0.0, 35.2))],
          PL.p(x, y, -0.3), segs=24)
K.railway(-30.0, -20.5, 30.0, -20.5, M['vkConcrete'], gauge=1.5)
rnd = random.Random(1873)
for k, (x, y) in enumerate(((-24.5, -6.0), (-25.5, 0.0), (26.5, -4.0), (-8.0, 22.0), (12.0, 22.5), (-20.0, 16.0), (20.0, 17.0))):
    tree(f'birch{k}', *PL.xy(x, y), h=rnd.uniform(7.0, 9.0) * S, r=rnd.uniform(1.6, 2.1) * S, mat='vkBirch', z=PL.p(0, 0, Z0).z)
    bpy.data.objects[f'birch{k}Trunk'].data.materials[0] = M['vkBark']
SPOTS = [(-15.0, -1.3, PZ + 0.7), (-3.0, -1.2, PZ + 0.7), (8.0, -1.3, PZ + 0.7), (15.5, 6.2, PZ + 0.7), (-6.0, -14.0, Z0), (-4.5, -15.0, Z0),
         (3.0, -13.5, Z0), (18.0, -15.0, Z0)]
K.people(SPOTS, PL.people_scale(), seed=1873)
K.build({'steel': M['vkSteel'], 'dark': M['vkDark'], 'rail': M['vkSteel'], 'sleeper': M['vkSleeper']})

# turned so the row of furnaces and the downcomers face the camera
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('volklingen')
