# The Aqueduct of Padre Tembleque in the high-quality look (hq.py, parts.py), laid out in metres, drawn
# shorter than it is. Its great arcade striding across the dip in the high plain: tall, slender round
# arches, highest in the middle where the stream runs, each pier stepping in at two string courses as it
# rises, its impost mouldings, the dressed stone rings of the arches, the spandrels of rough lime-bound
# rubble, the moulded course and the walled water channel along the top, and the solid abutments where
# it meets the rising ground at each end. Round it the dry scrub land: yellow grass, maguey rosettes,
# nopal clumps, mesquite bushes, the stream with green along its banks, a track and a few walkers.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P padre-tembleque.py -- padre-tembleque-1024.png 1024 padre-tembleque.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.05, origin=(0.0, -1.0))
S = PL.S
M['ptRubble'] = cavity(rubble('ptRubble', '#c9a77a', '#9c8a6c', 0.6, 0.4, S, vary='#b8956a'), 0.03, 0.5)
M['ptDress'] = cavity(ashlar('ptDress', '#dcc49c', '#efe9dd', '#d3ba90', 0.9, 0.6, S), 0.03, 0.45)
M['ptBlock'] = cavity(ashlar('ptBlock', '#dcc49c', '#f5f0e6', '#d2b98f', 2.3, 0.75, S), 0.03, 0.45)
M['ptDry'] = material('ptDry', '#c2b07a', 0.95, vary='#b09d68', vary_scale=30, bump=0.5, bump_scale=400)
M['ptScrub'] = material('ptScrub', '#9a9a5e', 0.95, vary='#8a8b52', vary_scale=30, bump=0.5, bump_scale=400)
M['ptBank'] = material('ptBank', '#7f9a4e', 0.9, vary='#6f8b44', vary_scale=20, bump=0.4, bump_scale=300)
M['ptWater'] = material('ptWater', '#5d9bb0', 0.1, vary='#68a5b8', vary_scale=6, bump=0.15, bump_scale=40)
M['ptTrack'] = material('ptTrack', '#cdb994', 0.95, vary='#c0ab84', vary_scale=30, bump=0.4, bump_scale=400)
M['ptAgave'] = material('ptAgave', '#6f9478', 0.7, vary='#7da186', vary_scale=10)
M['ptNopal'] = material('ptNopal', '#5f8a45', 0.75, vary='#6b9650', vary_scale=10, bump=0.3, bump_scale=200)
M['ptMesquite'] = material('ptMesquite', '#7d8f4a', 0.85, vary='#8a9a55', vary_scale=14, bump=0.3, bump_scale=120)
P, NB = 4.6, 10                                    # the bays' spacing and number
X0 = -P * NB / 2
ZTOP = 30.0                                        # the channel's floor
SPRING = ZTOP - 4.0                                # the arches' springing
A = 1.45                                           # their radius
D = 1.3                                            # the arcade's half thickness
HILL = 7.0


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def stream_x(my):
    return 0.6 + 0.18 * my + 1.2 * math.sin(my * 0.15)


def ground(mx, my):
    """The plain rising at both ends of the arcade and falling back to the base's edge, the stream's bed
    in the dip between."""
    rise = HILL * smooth((abs(mx) - 4.0) / 16.0) * smooth((PL.reach - 1.5 - PL.r(mx, my)) / 5.0)
    return 0.05 + rise - 1.1 * smooth((2.4 - abs(mx - stream_x(my))) / 1.6)


PATCHES = {}
patch_rnd = random.Random(77)
for k in range(170):
    px, py = patch_rnd.uniform(-29.0, 29.0), patch_rnd.uniform(-29.0, 29.0)
    PATCHES.setdefault((int(px // 4), int(py // 4)), []).append((px, py, ground(px, py), patch_rnd.uniform(0.8, 2.0), 2.4 * k))


def in_patch(mx, my, mz):
    """Whether a point of the ground lies in one of the scrub patches: ragged blobs measured over the
    ground's surface (its height counted too), so they keep their shape on the slopes."""
    cx, cy = int(mx // 4), int(my // 4)
    for i in (cx - 1, cx, cx + 1):
        for j in (cy - 1, cy, cy + 1):
            for px, py, pz, r, ph in PATCHES.get((i, j), ()):
                dx, dy = mx - px, my - py
                if dx * dx + dy * dy + (mz - pz) ** 2 < (r * (1.0 + 0.28 * math.sin(3.0 * math.atan2(dy, dx) + ph))) ** 2:
                    return True
    return False


def pick(z, nz, x, y):
    if nz < 0.35:
        return 0
    mx, my = x / S + PL.ox, y / S + PL.oy
    d = abs(mx - stream_x(my))
    if d < 1.1:
        return 3
    if d < 3.2:
        return 2
    if abs(my + 0.12 * mx - 9.0 + 0.0008 * mx ** 3) < 1.1:
        return 4
    return 1 if in_patch(mx, my, z / S) else 0


land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M['ptDry'], M['ptScrub'], M['ptBank'], M['ptWater'], M['ptTrack']], pick,
                   rings=300, segs=900, side=0)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def ring(a_in, a_out, z, n=14):
    """An arch's ring of dressed stones in the face, as (u, z) points round its opening."""
    return ([(a_out * math.cos(math.pi * k / n), z + a_out * math.sin(math.pi * k / n)) for k in range(n + 1)] +
            [(a_in * math.cos(math.pi * k / n), z + a_in * math.sin(math.pi * k / n)) for k in range(n, -1, -1)])


# ------------------------------------------------------------------ the arcade
for k in range(NB + 1):
    x = X0 + P * k
    g = min(ground(x - 1.0, 0.0), ground(x + 1.0, 0.0))
    if k in (0, NB):
        s = -1 if k == 0 else 1
        K.box('block', x, -D - 0.5, x + s * 3.2, D + 0.5, g - 1.0, ZTOP + 1.6)
        K.box('rubble', x + s * 3.2, -D - 0.3, x + s * 3.5, D + 0.3, g - 1.0, ZTOP + 1.3)
        continue
    hw = P / 2 - A
    tiers = [(g - 1.0, 12.0, hw + 0.35, D + 0.45), (12.0, 21.0, hw + 0.18, D + 0.22), (21.0, SPRING, hw, D)]
    for z0, z1, w, d in tiers:
        if z1 > max(g, z0) + 0.5:
            K.box('rubble', x - w, -d, x + w, d, max(g - 1.0, z0 - 0.3), z1)
            if z1 < SPRING:
                K.box('dress', x - w - 0.1, -d - 0.1, x + w + 0.1, d + 0.1, z1 - 0.35, z1 + 0.05)
    K.box('dress', x - hw - 0.22, -D - 0.22, x + hw + 0.22, D + 0.22, SPRING - 0.5, SPRING)
for k in range(NB):
    cx = X0 + P * (k + 0.5)
    K.prism_y('rubble', -D, D, [(cx + u, z) for u, z in arch_outline(P / 2 + 0.02, A, SPRING, ZTOP - SPRING, steps=14)])
    for y, ny in ((-D, -1.0), (D, 1.0)):
        K.relief('dress', cx, y, 0.0, ny, -0.1, 0.12, ring(A, A + 0.55, SPRING))
    K.box('dress', cx - 0.25, -D - 0.12, cx + 0.25, D + 0.12, SPRING + A - 0.1, SPRING + A + 0.65)
K.box('dress', X0, -D - 0.25, -X0, D + 0.25, ZTOP - 0.6, ZTOP)
for y in (-D, D - 0.45):
    K.box('rubble', X0, y, -X0, y + 0.45, ZTOP, ZTOP + 1.0)
    K.box('dress', X0, y - 0.05, -X0, y + 0.5, ZTOP + 1.0, ZTOP + 1.2)
K.box('water', X0, -D + 0.45, -X0, D - 0.45, ZTOP - 0.1, ZTOP + 0.55)

# ------------------------------------------------------------------ the scrub: maguey, nopal, mesquite
rnd = random.Random(1572)


def maguey(x, y, size):
    z = ground(x, y)
    for k in range(9):
        a = 2 * math.pi * k / 9 + rnd.uniform(-0.2, 0.2)
        tilt = rnd.uniform(0.45, 0.9)
        bar(f'agave{x:.1f}{y:.1f}{k}', M['ptAgave'], PL.p(x, y, z + 0.1),
            PL.p(x + size * math.cos(a) * (1 - tilt * 0.5), y + size * math.sin(a) * (1 - tilt * 0.5), z + size * tilt * 1.2), 0.22 * S)


def nopal(x, y):
    z = ground(x, y)
    for k in range(6):
        K.blob('nopal', x + rnd.uniform(-0.6, 0.6), y + rnd.uniform(-0.6, 0.6), z + 0.4 + 0.45 * k ** 0.8, rnd.uniform(0.35, 0.5), 1.25)


placed = 0
while placed < 34:
    x, y = rnd.uniform(-26.0, 26.0), rnd.uniform(-28.0, 26.0)
    if PL.r(x, y) > PL.reach - 3.5 or abs(x - stream_x(y)) < 4.0 or abs(y) < D + 2.0:
        continue
    if placed % 3 == 2:
        nopal(x, y)
    else:
        maguey(x, y, rnd.uniform(1.0, 1.5))
    placed += 1
for k, (x, y) in enumerate(((-14.0, -12.0), (9.0, -16.0), (16.0, 9.0), (-9.0, 13.0), (3.5, -6.0), (-3.0, 7.0), (21.0, -8.0))):
    tree(f'mesquite{k}', *PL.xy(x, y), h=rnd.uniform(3.2, 4.2) * S, r=rnd.uniform(1.4, 1.8) * S, mat='ptMesquite', z=PL.p(0, 0, ground(x, y)).z)
SPOTS = [(-4.6, -7.5, ground(-4.6, -7.5)), (2.8, -11.0, ground(2.8, -11.0)), (-6.0, -4.2, ground(-6.0, -4.2))]
K.people(SPOTS, PL.people_scale(), seed=1572)
K.build({'rubble': M['ptRubble'], 'dress': M['ptDress'], 'block': M['ptBlock'], 'water': M['ptWater'], 'nopal': M['ptNopal']})

# turned so the arcade's face looks towards the camera
R = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('padre-tembleque')
