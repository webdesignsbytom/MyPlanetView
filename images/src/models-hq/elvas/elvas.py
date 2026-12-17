# The Garrison Border Town of Elvas and its Fortifications in the high-quality look (hq.py, parts.py),
# laid out in metres: the Forte da Graça (1763-1792) on its hill north of the town, the star fort of four
# bastions and their curtains, battered stone ramparts with grass on top, parapets and sentry boxes at the
# bastions' points; the ravelins beyond the ditch; the gate in the south curtain with its pediment and
# arms; in the middle of the parade the round Governor's House, whitewashed with yellow bands, its drum,
# dome and lantern (the chapel of Our Lady of Grace); the road to the gate, a few olive trees and people.
# Run: blender -b --factory-startup -P elvas.py -- elvas-1024.png 1024 elvas.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(449)
PL = Plan(0.028, origin=(0.0, -3.0))
S = PL.S
M['fStone'] = cavity(masonry('fStone', '#b3a385', '#90815f', scale=90.0, vary='#a89878'), 0.02, 0.45)
M['fCap'] = cavity(material('fCap', '#c9bc9f', 0.85, vary='#beb092', vary_scale=14, bump=0.06, bump_scale=200), 0.02, 0.45)
M['fTop'] = material('fTop', '#7c9a46', 0.9, vary='#86a34d', vary_scale=30, bump=0.15, bump_scale=200)
M['fDitch'] = material('fDitch', '#5f8a37', 0.9, vary='#68933e', vary_scale=30)
M['fWhite'] = cavity(material('fWhite', '#f3f0e8', 0.8, vary='#ebe7dd', vary_scale=12, bump=0.04, bump_scale=220), 0.02, 0.45)
M['fOchre'] = cavity(material('fOchre', '#d6a23e', 0.75, vary='#cc9937', vary_scale=12), 0.02, 0.45)
M['fGravel'] = material('fGravel', '#d4c6a6', 0.95, vary='#c8b996', vary_scale=60, bump=0.15, bump_scale=400)
M['fOlive'] = material('fOlive', '#7d8a55', 0.85, vary='#87935e', vary_scale=14, bump=0.3, bump_scale=90)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

A, GORGE, FLANK, POINT, HR = 21.0, 10.0, 6.0, 10.0, 9.0       # half the inner square, the bastions' gorge, flank, point; the ramparts' height
GY = -A - 2.6                                                  # the gate's front, proud of the battered wall


def turn(points, k):
    """Points turned by k quarter turns about the middle."""
    c, s_ = round(math.cos(k * math.pi / 2)), round(math.sin(k * math.pi / 2))
    return [(c * x - s_ * y, s_ * x + c * y) for x, y in points]


def battered(role, outline, z1, out):
    """A rampart standing on an outline, its foot `out` metres proud of its top's outline."""
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(x, y, -0.2)) for x, y in offset_outline(outline, out)], [bm.verts.new(PL.p(x, y, z1)) for x, y in outline])


def parapet(a, b, top=HR):
    """A parapet on a rampart `top` metres high, along its outer edge from a to b (its outside to the right)."""
    (xa, ya), (xb, yb) = a, b
    length = math.hypot(xb - xa, yb - ya)
    nx, ny = (yb - ya) / length, -(xb - xa) / length
    K.turned_box('cap', (xa + xb) / 2 - nx * 0.75, (ya + yb) / 2 - ny * 0.75, length, 1.5, top - 0.05, top + 1.2, math.atan2(yb - ya, xb - xa))


# ------------------------------------------------------------------ the bastions and curtains
NE = [(A, A - GORGE), (A + FLANK, A - GORGE), (A + POINT, A + POINT), (A - GORGE, A + FLANK), (A - GORGE, A)]
STAR = []
for k in range(4):
    pts = turn(NE, k)
    STAR += pts
    bastion = [turn([(A - GORGE, A - GORGE)], k)[0]] + pts[1:4]
    battered('stone', bastion, HR, 1.6)
    K.solid('top', offset_outline(bastion, -1.5), HR - 0.05, HR + 0.05)
    for a, b in zip(pts[:4], pts[1:5]):
        parapet(a, b)
    sx, sy = turn([(A + POINT, A + POINT)], k)[0]                                                 # the sentry box at its point
    d = math.hypot(sx, sy)
    gx, gy = sx - sx / d * 1.6, sy - sy / d * 1.6
    lathe(f'sentry{k}', M['fCap'], [(0.0, 0.0), (0.6 * S, 0.0), (1.1 * S, 0.9 * S), (1.1 * S, 3.1 * S), (1.35 * S, 3.3 * S), (0.0, 4.6 * S)], PL.p(gx, gy, HR - 1.0), segs=16)
    for j in range(4):
        t = math.pi / 4 + j * math.pi / 2
        K.opening('dark', gx + 1.1 * math.cos(t), gy + 1.1 * math.sin(t), HR + 0.9, 0.35, 0.9, math.cos(t), math.sin(t), 'rect', 0.2)
    curtain = turn([(A - 8.0, -(A - GORGE)), (A, -(A - GORGE)), (A, A - GORGE), (A - 8.0, A - GORGE)], k)
    battered('stone', curtain, HR, 1.6)
    K.solid('top', offset_outline(curtain, -1.0), HR - 0.05, HR + 0.05)
    parapet(curtain[1], curtain[2])
K.string_course('cap', STAR, HR - 0.4, out=0.45, h=0.5)

# ------------------------------------------------------------------ the ditch, the ravelins and the road
bm = bmesh.new()
near = offset_outline(STAR, 2.0)
far = [(x * min(1.0, 47.0 / math.hypot(x, y)), y * min(1.0, 47.0 / math.hypot(x, y))) for x, y in offset_outline(STAR, 7.5)]   # rounded off at the points
inner = [bm.verts.new(PL.p(x, y, 0.0) + Vector((0.0, 0.0, 0.0012))) for x, y in near]
outer = [bm.verts.new(PL.p(x, y, 0.0) + Vector((0.0, 0.0, 0.0012))) for x, y in far]
for j in range(len(near)):
    bm.faces.new((inner[j], inner[(j + 1) % len(near)], outer[(j + 1) % len(near)], outer[j]))
finish('ditch', bm, M['fDitch'], smooth_sides=False)
for k in (0, 1, 2):                                                                             # east, north and west: the south one would stand on the road
    rav = turn([(A + 9.0, -11.0), (A + 21.0, 0.0), (A + 9.0, 11.0)], k)
    battered('stone', rav, 6.0, 1.2)
    K.solid('top', offset_outline(rav, -1.2), 5.95, 6.05)
    parapet(rav[0], rav[1], 6.0)
    parapet(rav[1], rav[2], 6.0)
slab('road', M['fGravel'], [PL.xy(x, y) for x, y in ((-3.0, -70.0), (3.0, -70.0), (3.0, GY + 0.3), (-3.0, GY + 0.3))], G - 0.003, G + 0.002, margin=0.02)
slab('parade', M['fGravel'], [PL.xy(x, y) for x, y in ((-14.0, -14.0), (14.0, -14.0), (14.0, 14.0), (-14.0, 14.0))], G - 0.003, G + 0.0015, margin=0.02)

# ------------------------------------------------------------------ the gate in the south curtain
K.box('cap', -4.2, GY, 4.2, -A, -0.2, 7.8)
K.portal(0.0, GY, 0.0, 3.6, 5.0, 0.0, -1.0, orders=2, shape='round', frame='cap', inner='dark', door='dark')
K.pediment(-4.2, GY, 4.2, GY, 7.8, 1.8, out=0.4, role='cap', fill='stone')
K.opening('ochre', 0.0, GY, 6.0, 1.4, 1.4, 0.0, -1.0, 'round', 0.3)
for x in (-3.4, 3.4):
    K.box('cap', x - 0.45, GY - 0.5, x + 0.45, GY, -0.2, 7.8)

# ------------------------------------------------------------------ the Governor's House and its chapel in the middle
def ring(r, n=32):
    return [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)]


K.solid('white', ring(7.0), -0.2, 8.0)
K.band('ochre', ring(7.0), -0.2, 1.0, 0.2)
K.band('ochre', ring(7.0), 4.0, 4.4, 0.15)
K.band('ochre', ring(7.0), 7.4, 8.0, 0.35)
K.band('white', ring(6.6), 8.0, 9.0, 0.4)
K.solid('white', ring(4.2), 8.0, 13.5)
K.band('ochre', ring(4.2), 12.9, 13.5, 0.3)
for k in range(8):
    t = math.radians(22.5 + 45.0 * k)
    c, s_ = math.cos(t), math.sin(t)
    K.window(7.0 * c, 7.0 * s_, 1.6, 1.1, 2.0, c, s_, shape='rect', frame='ochre')
    K.window(7.0 * c, 7.0 * s_, 5.0, 1.1, 1.8, c, s_, shape='rect', frame='ochre')
    K.window(4.2 * c, 4.2 * s_, 9.6, 0.9, 2.2, c, s_, shape='round', frame='ochre')
K.portal(0.0, -7.0, 0.0, 1.8, 3.0, 0.0, -1.0, orders=1, shape='round', frame='ochre')
lathe('chapelDome', M['fWhite'], [(4.4 * S, 0.0)] + [(4.4 * math.cos(t) * S, 3.6 * math.sin(t) * S) for t in [j * math.pi / 20 for j in range(1, 11)]],
      PL.p(0.0, 0.0, 13.5), segs=40, smooth=True)
K.solid('white', ring(1.1, 8), 16.8, 18.8)
K.band('ochre', ring(1.1, 8), 18.5, 18.8, 0.2)
lathe('lanternDome', M['fOchre'], [(1.3 * S, 0.0)] + [(1.3 * math.cos(t) * S, 1.0 * math.sin(t) * S) for t in [j * math.pi / 12 for j in range(1, 7)]], PL.p(0.0, 0.0, 18.8), segs=24, smooth=True)
K.spire(0.0, 0.0, 19.7, 0.05, 1.3, M['iron'], sides=4, finial='cross', finial_mat=M['iron'], name='chapelCross')

# ------------------------------------------------------------------ olive trees and people
for x, y in ((-40.0, -26.0), (36.0, -30.0), (-44.0, 8.0), (44.0, 14.0), (-20.0, -42.0), (22.0, -42.0)):
    if PL.r(x, y) + 2.8 < PL.reach - 0.3:
        tree(f'olive{x:.0f}{y:.0f}', *PL.xy(x, y), h=rng.uniform(4.5, 5.5) * S, r=2.6 * S, mat='fOlive')
K.people([(rng.uniform(-2.5, 2.5), rng.uniform(-48.0, -26.0)) for _ in range(5)] + [(rng.uniform(-11.0, 11.0), rng.uniform(-12.0, -8.0)) for _ in range(4)]
         + [(rng.uniform(-6.0, 6.0), -A + 3.5, HR) for _ in range(2)], PL.people_scale(), seed=449)

K.build({'stone': M['fStone'], 'cap': M['fCap'], 'top': M['fTop'], 'white': M['fWhite'], 'ochre': M['fOchre'], 'trim': M['fOchre'], 'glass': M['window'],
         'dark': M['shadow'], 'shade': M['shadow'], 'door': M['door']})

R = Matrix.Rotation(math.radians(10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('elvas')
