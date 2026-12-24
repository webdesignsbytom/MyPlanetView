# The Madriu-Perafita-Claror Valley in the high-quality look (hq.py, parts.py), laid out in metres. A
# piece of the low valley floor in Andorra's high pastures, no mountains: the stream running down it
# under the old hump-backed stone bridge of the camí ral, its single arch ringed with dressed stones,
# its parapets and cobbled deck; the paved mule track crossing it; the shepherds' huts (orris): a stone
# cortal with its slate roof, door and window by its dry-stone pen, a small orri by the track and a
# round corbelled one with turf on its crown; the dry-stone terraces stepping up one side, their walls
# following the slope; boulders, mountain pines and hikers.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P madriu-valley.py -- madriu-valley-1024.png 1024 madriu-valley.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.09, origin=(0.0, 0.0))
S = PL.S
M['mvGrass'] = material('mvGrass', '#79a345', 0.9, vary='#6a9640', vary_scale=14, bump=0.6, bump_scale=420)
M['mvTerrace'] = material('mvTerrace', '#8aac4e', 0.9, vary='#7c9f46', vary_scale=14, bump=0.6, bump_scale=420)
M['mvTrack'] = cavity(material('mvTrack', '#a0978a', 0.9, vary='#8c8377', vary_scale=90, bump=1.2, bump_scale=260), 0.02, 0.6)
M['mvBank'] = material('mvBank', '#7d725f', 0.95, vary='#6d6353', vary_scale=20, bump=1.0, bump_scale=160)
M['mvBed'] = cavity(material('mvBed', '#8d8577', 0.9, vary='#a29a8b', vary_scale=60, bump=1.4, bump_scale=200), 0.02, 0.6)
M['mvStone'] = cavity(rubble('mvStone', '#9a9184', '#bdb5a6', 2.0, 1.3, S, vary='#878073'), 0.04, 0.45)
M['mvDressed'] = cavity(material('mvDressed', '#aaa192', 0.85, vary='#9b9284', vary_scale=12, bump=0.8, bump_scale=60), 0.04, 0.5)
M['mvSlate'] = cavity(banded(material('mvSlate', '#5c5d61', 0.75, vary='#6a6b6f', vary_scale=30, bump=0.6, bump_scale=200), 'Z', 0.314 / (0.2 * S),
                             strength=0.9), 0.03, 0.55)
M['mvWater'] = material('mvWater', '#3e7d86', 0.06, vary='#4a8b93', vary_scale=4, bump=0.08, bump_scale=60, coat=0.6)
M['mvDoor'] = material('mvDoor', '#4f3a2a', 0.75, vary='#43301f', vary_scale=40)
M['mvPine'] = material('mvPine', '#2f5530', 0.85, vary='#3a6238', vary_scale=14, bump=0.6, bump_scale=150)
M['mvBoulder'] = cavity(material('mvBoulder', '#8f8a82', 0.85, vary='#7d7870', vary_scale=20, bump=1.0, bump_scale=80), 0.05, 0.5)
M['mvTurf'] = material('mvTurf', '#6f9440', 0.95, vary='#7c9f48', vary_scale=20, bump=0.8, bump_scale=300)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


STREAM = [(3.0, 19.0), (1.5, 10.0), (0.0, 4.0), (-0.5, -1.0), (-2.5, -6.0), (-7.0, -11.0), (-12.0, -18.0)]
ZW, BED = -0.5, -0.9                              # the water's level and the stream bed
TERR, RINGS, STEP = (22.0, 22.0), (18.5, 15.5, 12.5), 0.9   # the terraces: their middle, the walls' radii, each one's rise
BX, BY, R = -0.5, -1.0, 3.0                        # the bridge: its middle, its arch's radius
TRACK = [((-18.0, 1.6), (-9.5, -0.6)), ((-9.5, -0.6), (-8.0, 4.8)), ((8.6, -1.4), (12.0, 0.8)), ((12.0, 0.8), (13.6, 5.2)),
         ((-9.5, -0.6), (-9.2, -1.0))]


def seg_distance(mx, my, segs):
    best = 99.0
    for (ax, ay), (bx, by) in segs:
        dx, dy = bx - ax, by - ay
        t = min(1.0, max(0.0, ((mx - ax) * dx + (my - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(mx - ax - dx * t, my - ay - dy * t))
    return best


STREAM_SEGS = list(zip(STREAM, STREAM[1:]))


def terrace(mx, my):
    d = math.hypot(mx - TERR[0], my - TERR[1])
    return sum(STEP * smooth((r + 0.1 - d) / 0.5) for r in RINGS)


def ground(mx, my):
    """The valley floor rising gently to the back, the terraces stepping up behind on the right, the
    stream's channel cut down to its bed."""
    g = 0.25 + 0.12 * math.sin(0.3 * mx + 0.4) * math.sin(0.25 * my) + 0.035 * my + terrace(mx, my)
    d = seg_distance(mx, my, STREAM_SEGS)
    return g + (BED - g) * smooth((3.4 - d) / 1.6)


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if z < (ZW + 0.15) * S:
        return 4
    if nz < 0.8:
        return 3
    if seg_distance(mx, my, TRACK) < 1.05 + 0.1 * math.sin(1.3 * mx):
        return 2
    if terrace(mx, my) > 0.4:
        return 1
    return 0


NAMES = ['mvGrass', 'mvTerrace', 'mvTrack', 'mvBank', 'mvBed']
land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M[n] for n in NAMES], pick, rings=300, segs=900, side=3)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
K.clipped('water', [(-40.0, -40.0), (40.0, -40.0), (40.0, 40.0), (-40.0, 40.0)], ZW - 0.06, ZW)   # the stream, its banks where the ground meets it


# ------------------------------------------------------------------ the bridge
def deck(u):
    return 3.1 - 2.85 * smooth((abs(u) - 1.0) / 8.2)


def intrados(u):
    return ZW - 0.2 + math.sqrt(max(0.0, R * R - u * u))


CUTS = sorted(set([-9.6 + 0.6 * k for k in range(33)] + [-R, R]))
for ua, ub in zip(CUTS, CUTS[1:]):
    xa, xb = BX + ua, BX + ub
    arch = abs(ua + ub) / 2 < R
    za = intrados(ua) if arch else ground(xa, BY) - 0.4
    zb = intrados(ub) if arch else ground(xb, BY) - 0.4
    K.prism_y('stone', BY - 1.5, BY + 1.5, [(xa, za), (xb, zb), (xb, deck(ub) - 0.1), (xa, deck(ua) - 0.1)])
    K.prism_y('cobble', BY - 1.12, BY + 1.12, [(xa, deck(ua) - 0.12), (xb, deck(ub) - 0.12), (xb, deck(ub) + 0.04), (xa, deck(ua) + 0.04)])
    for y0, y1 in ((BY - 1.55, BY - 1.1), (BY + 1.1, BY + 1.55)):     # the parapets and their coping
        K.prism_y('stone', y0, y1, [(xa, deck(ua) - 0.2), (xb, deck(ub) - 0.2), (xb, deck(ub) + 0.62), (xa, deck(ua) + 0.62)])
        K.prism_y('dressed', y0 - 0.04, y1 + 0.04, [(xa, deck(ua) + 0.62), (xb, deck(ub) + 0.62), (xb, deck(ub) + 0.76), (xa, deck(ua) + 0.76)])
    if arch:                                        # the ring of dressed stones round the arch, on both faces
        for y0, y1 in ((BY - 1.56, BY - 1.3), (BY + 1.3, BY + 1.56)):
            K.prism_y('dressed', y0, y1, [(xa, za), (xb, zb), (xb, zb + 0.5), (xa, za + 0.5)])


# ------------------------------------------------------------------ the huts: the cortal, the small orri, the round orri
def gabled(cx, cy, w, d, h, rise, door_u):
    """A stone hut w (on x) by d with walls h high, a slate roof ridged along x, a door and a window on its front."""
    z = min(ground(cx + sx * w / 2, cy + sy * d / 2) for sx in (-1, 1) for sy in (-1, 1))
    K.box('stone', cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2, z - 0.4, z + h)
    for gx in (cx - w / 2, cx + w / 2 - 0.5):
        K.prism_x('stone', gx, gx + 0.5, [(cy - d / 2, z + h), (cy + d / 2, z + h), (cy, z + h + rise - 0.1)])
    half = d / 2 + 0.35
    for s in (-1.0, 1.0):
        K.prism_x('slate', cx - w / 2 - 0.3, cx + w / 2 + 0.3, [(cy + s * half, z + h - 0.35 * rise / half), (cy + s * half, z + h - 0.35 * rise / half + 0.18),
                                                                (cy, z + h + rise + 0.18), (cy, z + h + rise)])
    K.relief('door', cx + door_u, cy - d / 2, 0.0, -1.0, -0.1, 0.04, [(-0.5, z), (0.5, z), (0.5, z + 1.8), (-0.5, z + 1.8)])
    K.relief('door', cx - door_u * 0.9, cy - d / 2, 0.0, -1.0, -0.1, 0.03, [(-0.3, z + 1.2), (0.3, z + 1.2), (0.3, z + 1.75), (-0.3, z + 1.75)])
    K.relief('dressed', cx + door_u, cy - d / 2, 0.0, -1.0, 0.0, 0.08, [(-0.7, z + 1.8), (0.7, z + 1.8), (0.7, z + 2.05), (-0.7, z + 2.05)])


gabled(-8.0, 7.6, 7.0, 5.0, 3.0, 1.7, 1.2)
gabled(7.6, -7.4, 4.2, 3.2, 2.3, 1.2, -0.6)
OX, OY = -12.4, -4.2
zo = ground(OX, OY)
lathe('orri', M['mvStone'], [(r * S, h * S) for r, h in ((1.95, -0.4), (1.95, 1.3), (1.75, 1.9), (1.3, 2.45))], PL.p(OX, OY, zo).to_tuple(), segs=40)
lathe('orriTurf', M['mvTurf'], [(r * S, h * S) for r, h in ((1.45, 2.2), (1.4, 2.5), (1.05, 2.9), (0.5, 3.15), (0.0, 3.2))], PL.p(OX, OY, zo).to_tuple(),
      segs=40, smooth=True)
K.relief('door', OX + 0.5, OY - 1.9, 0.15, -1.0, -0.2, 0.03, [(-0.4, zo), (0.4, zo), (0.4, zo + 1.3), (-0.4, zo + 1.3)])


# ------------------------------------------------------------------ the dry-stone walls: the terraces' and the pens'
def wall(pts, h, w=0.55):
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        ln = math.hypot(dx, dy)
        ox, oy = -dy / ln * w / 2, dx / ln * w / 2
        za = min(ground(ax, ay), ground(bx, by))
        K.solid('stone', [(ax + ox, ay + oy), (bx + ox, by + oy), (bx - ox, by - oy), (ax - ox, ay - oy)], za - 0.3, za + h)


for r in RINGS:                                     # each terrace's wall, standing on the step below and topping the one above
    arc = []
    for k in range(40):
        a = math.radians(170.0 + 2.5 * k)
        x, y = TERR[0] + (r + 0.3) * math.cos(a), TERR[1] + (r + 0.3) * math.sin(a)
        if PL.r(x, y) < PL.reach - 0.5:
            arc.append((x, y))
    for (ax, ay), (bx, by) in zip(arc, arc[1:]):
        dx, dy = bx - ax, by - ay
        ln = math.hypot(dx, dy)
        ox, oy = -dy / ln * 0.3, dx / ln * 0.3
        za = min(ground(ax + ox * 2, ay + oy * 2), ground(bx + ox * 2, by + oy * 2))
        zt = max(ground(ax - ox * 3, ay - oy * 3), ground(bx - ox * 3, by - oy * 3)) + 0.2
        K.solid('stone', [(ax + ox, ay + oy), (bx + ox, by + oy), (bx - ox, by - oy), (ax - ox, ay - oy)], za - 0.3, zt)
wall([(-12.6, 4.4), (-13.0, 8.4), (-10.8, 11.4), (-6.4, 12.2), (-4.2, 10.6)], 1.1)
wall([(-15.2, 2.7), (-10.2, 1.2)], 1.0)
wall([(9.6, -3.0), (13.6, -0.8)], 1.0)

# ------------------------------------------------------------------ boulders, mountain pines, hikers
STONES = []
for x, y, r in ((-3.4, -5.0, 0.7), (1.4, 6.2, 0.6), (-5.6, -8.6, 0.8), (0.8, 13.0, 0.7), (-9.0, -12.0, 0.6), (4.4, -10.4, 0.9), (-14.0, -2.0, 0.7),
                (4.4, 2.6, 0.5), (-4.6, 3.4, 0.6), (11.2, -9.0, 0.8)):
    STONES.append((PL.p(x, y, ground(x, y) + 0.15 * r), r * S, 0.65))
    STONES.append((PL.p(x + 0.5 * r, y - 0.3 * r, ground(x, y)), 0.6 * r * S, 0.6))
blob_cloud('boulders', M['mvBoulder'], STONES, subdivisions=2)
for px, py, ph, pr in ((-3.6, 12.6, 8.0, 1.7), (6.0, 13.2, 7.0, 1.5), (-10.4, -9.4, 7.0, 1.6), (12.8, -4.6, 6.4, 1.4), (-14.0, 4.6, 6.0, 1.3)):
    zp = ground(px, py)
    lathe(f'pine{px}', M['mvPine'], [(r * S, h * S) for r, h in ((pr, 1.2), (pr * 0.55, 0.42 * ph), (pr * 0.8, 0.4 * ph), (pr * 0.35, 0.72 * ph),
                                                                 (pr * 0.55, 0.7 * ph), (0.0, ph))], PL.p(px, py, zp).to_tuple(), segs=14, smooth=True)
    cylinder(f'pineTrunk{px}', M['trunk'], 0.18 * S, 1.6 * S, PL.p(px, py, zp - 0.2).to_tuple(), segs=8)

SPOTS = [(BX + 0.6, BY - 0.2, deck(0.6)), (BX - 4.0, BY + 0.3, deck(-4.0))]
for x, y in ((-12.6, 0.6), (11.2, -0.4)):
    SPOTS.append((x, y, ground(x, y)))
K.people(SPOTS, PL.people_scale(1.0), seed=1489)
K.build({'stone': M['mvStone'], 'dressed': M['mvDressed'], 'cobble': M['mvTrack'], 'slate': M['mvSlate'], 'door': M['mvDoor'], 'water': M['mvWater']})

# turned a little, so the bridge's arch faces the camera
R_TURN = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R_TURN @ ob.matrix_world

render('madriu-valley')
