# Thaba-Bosiu in the high-quality look (hq.py, parts.py), laid out in metres. The cultural village at
# the foot of the mountain where Moshoeshoe I founded the Basotho nation: the great building in the
# shape of the mokorotlo, the Basotho hat, its thatched cone curving up from a round wall of sandstone
# to the woven knot on top, darker woven bands round it, its glass doors and windows; the round
# rondavels of sandstone under their thick thatch, each with its door and windows; the dry-stone walls
# between them and a round kraal; the earth paths, the highveld grass, two poplars and aloes, and
# visitors; at the back only the low sandstone edge of the plateau, no mountain.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P thaba-bosiu.py -- thaba-bosiu-1024.png 1024 thaba-bosiu.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.08, origin=(0.0, 0.0))
S = PL.S
M['tbGrass'] = material('tbGrass', '#a3a65e', 0.92, vary='#8e9a50', vary_scale=14, bump=0.6, bump_scale=420)
M['tbPath'] = material('tbPath', '#a8875c', 0.95, vary='#987850', vary_scale=30, bump=0.5, bump_scale=500)
M['tbCliff'] = cavity(banded(material('tbCliff', '#bf9566', 0.9, vary='#a97f55', vary_scale=8, bump=1.0, bump_scale=60), 'Z', 0.314 / (0.5 * S), strength=0.8),
                      0.05, 0.5)
M['tbTop'] = material('tbTop', '#94a058', 0.92, vary='#86924e', vary_scale=14, bump=0.6, bump_scale=420)
M['tbStone'] = cavity(rubble('tbStone', '#c4a479', '#dacbaa', 2.2, 1.4, S, vary='#b08e66'), 0.04, 0.5)
M['tbThatch'] = cavity(thatch('tbThatch', '#c9a865', '#8c6c3c', scale=200.0, streak=12.0), 0.05, 0.55)
M['tbBand'] = cavity(thatch('tbBand', '#9a7843', '#6d5230', scale=200.0, streak=3.0), 0.03, 0.6)
M['tbDoor'] = material('tbDoor', '#5a4130', 0.7, vary='#4c3727', vary_scale=40)
M['tbAloe'] = material('tbAloe', '#6f8f6a', 0.7, vary='#7f9c74', vary_scale=30)
M['tbPoplar'] = material('tbPoplar', '#6f9a3c', 0.85, vary='#82a948', vary_scale=14, bump=0.6, bump_scale=150)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


HX, HY, HR = 2.5, 0.5, 8.6                         # the hat building: its middle and the radius of its wall
HUTS = [(-11.6, -4.2, -70.0), (-12.4, 3.6, -40.0), (-7.4, 9.6, -80.0), (5.6, 12.4, -100.0), (12.6, 7.6, -135.0)]   # rondavels and their doors
KRAAL = (-3.6, -11.0, 3.4)
PATHS = [((1.0, -20.0), (2.0, -9.4)), ((1.6, -13.0), (-9.6, -6.0)), ((-9.6, -6.0), (-11.0, 0.4)), ((-11.0, 0.4), (-9.6, 6.6)),
         ((-6.0, -5.0), (-6.0, 6.4)), ((-6.0, 6.4), (2.6, 9.6)), ((2.6, 9.6), (9.8, 6.0)), ((2.0, -9.4), (11.0, -6.0)), ((11.0, -6.0), (12.4, 4.2))]
EDGE = 14.6                                         # where the plateau's low edge starts


def ground(mx, my):
    """The gentle highveld at the foot, and at the back the low sandstone edge of the plateau."""
    g = 0.12 * math.sin(0.25 * mx + 0.5) * math.sin(0.22 * my) + 0.03 * my
    edge = EDGE + 1.2 * math.sin(0.35 * mx)
    return g + 2.6 * smooth((my - edge) / 1.6)


def path_distance(mx, my):
    best = 99.0
    for (ax, ay), (bx, by) in PATHS:
        dx, dy = bx - ax, by - ay
        t = min(1.0, max(0.0, ((mx - ax) * dx + (my - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(mx - ax - dx * t, my - ay - dy * t))
    return best


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if nz < 0.75:
        return 2
    if my > EDGE + 1.2 * math.sin(0.35 * mx) + 1.0:
        return 3
    if path_distance(mx, my) < 0.9 + 0.15 * math.sin(1.2 * mx + my) or math.hypot(mx - HX, my - HY) < HR + 1.4:
        return 1
    return 0


NAMES = ['tbGrass', 'tbPath', 'tbCliff', 'tbTop']
land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M[n] for n in NAMES], pick, rings=300, segs=900, side=2)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def door(x, y, r, ang, w, h, z, role='door'):
    """A door or window on a round wall of radius r, at angle ang (degrees), facing out."""
    a = math.radians(ang)
    nx, ny = math.cos(a), math.sin(a)
    K.relief(role, x + nx * r, y + ny * r, nx, ny, -0.15, 0.04, [(-w / 2, z), (w / 2, z), (w / 2, z + h), (-w / 2, z + h)])


# ------------------------------------------------------------------ the mokorotlo building
zh = ground(HX, HY)
cylinder('hatWall', M['tbStone'], HR * S, 3.3 * S, PL.p(HX, HY, zh - 0.4).to_tuple(), segs=72)
zr = zh + 0.9                                       # the roof's foot, above the wall's doors
PROFILE = [(HR - 0.2, 1.9), (HR + 1.3, 1.6), (HR + 1.35, 2.15)]       # the thatch cone, its eaves thick, curving in as it rises
for k in range(1, 15):
    t = k / 15
    PROFILE.append(((HR + 1.35) * (1 - t) ** 1.35 + 0.7 * t, 2.15 + 11.0 * t))
lathe('hatRoof', M['tbThatch'], [(r * S, z * S) for r, z in PROFILE], PL.p(HX, HY, zr).to_tuple(), segs=96, smooth=True)
for t in (0.22, 0.46, 0.68):                        # the woven bands round the cone
    r0, r1 = (HR + 1.35) * (1 - t) ** 1.35 + 0.7 * t, (HR + 1.35) * (1 - t - 0.035) ** 1.35 + 0.7 * (t + 0.035)
    lathe(f'hatBand{t}', M['tbBand'], [(r0 * S, (2.15 + 11.0 * t - 0.05) * S), ((r0 + 0.16) * S, (2.15 + 11.0 * t) * S),
                                        ((r1 + 0.16) * S, (2.15 + 11.0 * (t + 0.035)) * S), (r1 * S, (2.15 + 11.0 * (t + 0.035) + 0.05) * S)],
          PL.p(HX, HY, zr).to_tuple(), segs=96, smooth=True)
KNOT = [(0.0, 12.9), (0.85, 12.95), (1.05, 13.3), (0.8, 13.6), (0.95, 13.9), (0.65, 14.2), (0.78, 14.45), (0.45, 14.75), (0.2, 15.2), (0.0, 15.35)]
lathe('hatKnot', M['tbBand'], [(r * S, z * S) for r, z in KNOT], PL.p(HX, HY, zr).to_tuple(), segs=48, smooth=True)
door(HX, HY, HR, -100.0, 3.2, 2.4, zh - 0.1, 'glass')
for ang in (-150.0, -128.0, -72.0, -50.0, -28.0, -172.0):
    door(HX, HY, HR, ang, 1.4, 1.1, zh + 1.0, 'glass')

# ------------------------------------------------------------------ the rondavels
for hx, hy, da in HUTS:
    z = ground(hx, hy)
    cylinder(f'hut{hx}', M['tbStone'], 2.6 * S, 2.7 * S, PL.p(hx, hy, z - 0.4).to_tuple(), segs=40)
    lathe(f'hutRoof{hx}', M['tbThatch'], [(r * S, h * S) for r, h in ((2.5, 2.3), (3.25, 2.05), (3.3, 2.5), (2.2, 3.4), (1.1, 4.3), (0.35, 4.95), (0.0, 5.1))],
          PL.p(hx, hy, z).to_tuple(), segs=48, smooth=True)
    door(hx, hy, 2.6, da, 0.95, 1.85, z - 0.05)
    for wa in (da - 70.0, da + 70.0):
        door(hx, hy, 2.6, wa, 0.6, 0.6, z + 1.0, 'glass')


# ------------------------------------------------------------------ the dry-stone walls and the kraal
def wall(pts, h, w=0.5):
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        ln = math.hypot(dx, dy)
        ox, oy = -dy / ln * w / 2, dx / ln * w / 2
        za = min(ground(ax, ay), ground(bx, by))
        K.solid('stone', [(ax + ox - dx / ln * 0.2, ay + oy - dy / ln * 0.2), (bx + ox + dx / ln * 0.2, by + oy + dy / ln * 0.2),
                          (bx - ox + dx / ln * 0.2, by - oy + dy / ln * 0.2), (ax - ox - dx / ln * 0.2, ay - oy - dy / ln * 0.2)], za - 0.3, za + h)


wall([(-14.6, -8.6), (-12.0, -9.6), (-8.0, -9.4)], 1.1)
wall([(-15.2, 0.0), (-15.6, 4.0), (-14.0, 7.6), (-10.4, 10.6)], 1.1)
wall([(-4.0, 11.8), (0.2, 13.2), (3.0, 14.4)], 1.0)
wall([(9.0, 11.6), (13.6, 10.4), (15.6, 6.8)], 1.1)
wall([(13.8, -1.0), (14.6, -5.2), (12.6, -9.8)], 1.0)
zk = ground(KRAAL[0], KRAAL[1])
annulus('kraal', M['tbStone'], (KRAAL[2] + 0.3) * S, (KRAAL[2] - 0.3) * S, PL.p(0, 0, zk - 0.4).z, PL.p(0, 0, zk + 1.2).z, segs=56,
        center=PL.xy(KRAAL[0], KRAAL[1]))

# ------------------------------------------------------------------ poplars, aloes, people
for px, py, ph in ((-13.6, 9.6, 8.5), (15.0, 2.2, 7.5)):
    zp = ground(px, py)
    cylinder(f'poplarTrunk{px}', M['trunk'], 0.2 * S, 2.0 * S, PL.p(px, py, zp - 0.2).to_tuple(), segs=10)
    blob_cloud(f'poplar{px}', M['tbPoplar'], [(PL.p(px, py, zp + 0.56 * ph), 1.3 * S, 2.6), (PL.p(px + 0.3, py - 0.2, zp + 0.32 * ph), 1.1 * S, 1.8),
                                              (PL.p(px - 0.2, py + 0.2, zp + 0.8 * ph), 0.75 * S, 2.0)], subdivisions=3)
ALOES = []
for ax, ay in ((-1.6, -10.2), (5.4, -9.6), (-8.4, -2.4), (9.4, -3.0), (-3.4, 6.0), (8.4, 4.4)):
    za = ground(ax, ay)
    for k in range(8):                              # a rosette of thick leaves
        b = 2 * math.pi * k / 8
        ALOES.append((PL.p(ax + 0.35 * math.cos(b), ay + 0.35 * math.sin(b), za + 0.3), 0.32 * S, 1.5))
    ALOES.append((PL.p(ax, ay, za + 0.5), 0.3 * S, 1.8))
blob_cloud('aloes', M['tbAloe'], ALOES, subdivisions=1)

SPOTS = []
for x, y in ((1.0, -12.0), (2.4, -13.6), (-6.4, -7.4), (6.8, -8.6), (-6.0, 2.6), (8.0, 9.0)):
    SPOTS.append((x, y, ground(x, y)))
K.people(SPOTS, PL.people_scale(1.0), seed=1824)
K.build({'stone': M['tbStone'], 'door': M['tbDoor'], 'glass': M['window']})

# turned a little, so the doors face the camera
R_TURN = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R_TURN @ ob.matrix_world

render('thaba-bosiu')
