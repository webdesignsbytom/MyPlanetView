# Ani in the high-quality look (hq.py, parts.py), laid out in metres: the ruined Armenian capital on its
# steppe. Its Cathedral of 989 to 1001 by Trdat, in pink and buff tuff: the tall blind arcade on paired
# colonnettes round all four walls, the deep triangular niches either side of the east window and in the
# long walls, the narrow windows under carved hoods, the three portals, the cross of gabled roofs over
# lower corners, and the crossing open to the sky since its dome and drum fell in 1319; the Church of the
# Holy Redeemer of 1035, its round many-sided body with its arcade, drum and cone standing only in its
# eastern half since 1955, its cut face showing the dark inside; a stretch of the Smbatashen walls with a
# round tower and merlons, crosses of dark stone set in them; the dry grass, tracks, fallen blocks, people.
# Run: blender -b --factory-startup -P ani.py -- ani-1024.png 1024 ani.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='grass')
rng = random.Random(1001)
PL = Plan(0.044, origin=(1.0, 3.0))
S = PL.S
M['anTuff'] = cavity(ashlar('anTuff', '#b98a70', '#c09a82', '#a97c64', 1.3, 0.6, S), 0.02, 0.45)
M['anTuff2'] = cavity(ashlar('anTuff2', '#c8a582', '#ccac8c', '#b8936f', 1.3, 0.6, S), 0.02, 0.45)
M['anTrim'] = cavity(material('anTrim', '#c79a7e', 0.8, vary='#bb8e72', vary_scale=14, bump=0.08, bump_scale=200), 0.02, 0.4)
M['anRecess'] = material('anRecess', '#8f6552', 0.9)
M['anDark'] = material('anDark', '#4a3a33', 0.85)
M['anRoof'] = banded(material('anRoof', '#8e786a', 0.8, vary='#83695c', vary_scale=12), 'Z', 1.0 / (0.4 * S), strength=0.35)
M['anSteppe'] = material('anSteppe', '#b7ac6c', 0.9, vary='#a3a45e', vary_scale=7, bump=0.3, bump_scale=300)
M['anTrack'] = material('anTrack', '#c9b593', 0.95, vary='#bba684', vary_scale=40, bump=0.2, bump_scale=400)
M['anWall'] = cavity(ashlar('anWall', '#a8826b', '#b8987f', '#94705b', 0.8, 0.4, S), 0.02, 0.45)
bpy.data.objects['turf'].data.materials[0] = M['anSteppe']
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def window(x, y, z, nx, ny, w=0.7, h=2.6):
    """A narrow arched window under a carved hood."""
    K.opening('dark', x, y, z, w, h, nx, ny, 'round', 0.4)
    K.relief('trim', x, y, nx, ny, -0.1, 0.25, [(u, z - 0.2 + zz) for u, zz in Kit.arch_band(w + 1.0, h + 0.55, w + 0.3, h + 0.25, 'round')])


def niche(x, y, z0, z1, w, nx, ny):
    """A deep triangular-headed niche, as Armenian churches have in their walls."""
    K.relief('dark', x, y, nx, ny, -0.1, 0.06, [(-w / 2, z0), (w / 2, z0), (w / 2, z1 - w * 0.8), (0.0, z1), (-w / 2, z1 - w * 0.8)])
    K.relief('trim', x, y, nx, ny, -0.1, 0.32, [(-w / 2 - 0.35, z1 - w * 0.8), (0.0, z1 + 0.35), (w / 2 + 0.35, z1 - w * 0.8), (w / 2, z1 - w * 0.8), (0.0, z1), (-w / 2, z1 - w * 0.8)])


def arcade(x0, y0, x1, y1, n, z0, z1, skip=()):
    """The tall blind arcade on a wall from (x0, y0) to (x1, y1), its normal to the right of that line:
    shallow arched panels between paired colonnettes, each with its little capital."""
    length = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    nx, ny = uy, -ux
    w = length / n
    for k in range(n + 1):
        px, py = x0 + ux * w * k, y0 + uy * w * k
        for s in (-0.16, 0.16):
            K.relief('trim', px + ux * s, py + uy * s, nx, ny, -0.1, 0.32, [(-0.11, z0), (0.11, z0), (0.11, z1 - w * 0.5), (-0.11, z1 - w * 0.5)])
        K.relief('trim', px, py, nx, ny, -0.1, 0.4, [(-0.42, z1 - w * 0.5 - 0.45), (0.42, z1 - w * 0.5 - 0.45), (0.42, z1 - w * 0.5), (-0.42, z1 - w * 0.5)])
    for k in range(n):
        if k in skip:
            continue
        px, py = x0 + ux * w * (k + 0.5), y0 + uy * w * (k + 0.5)
        K.opening('recess', px, py, z0, w - 0.5, z1 - z0, nx, ny, 'round', 0.06)
        K.relief('trim', px, py, nx, ny, -0.1, 0.3, [(u, z0 + zz) for u, zz in Kit.arch_band(w - 0.1, z1 - z0 + 0.25, w - 0.5, z1 - z0, 'round')])


def gable_x(x0, x1, y0, y1, h, ridge, over=0.4):
    cy, hw = (y0 + y1) / 2, (y1 - y0) / 2
    K.prism_x('stone', x0, x1, [(y0, h - 0.05), (y1, h - 0.05), (cy, ridge - 0.25)])
    K.prism_x('roof', x0 - over, x1 + over, [(cy - hw - 0.5, h - 0.2), (cy, ridge), (cy + hw + 0.5, h - 0.2), (cy + hw + 0.5, h - 0.45), (cy, ridge - 0.25), (cy - hw - 0.5, h - 0.45)])


def gable_y(y0, y1, x0, x1, h, ridge, over=0.4):
    cx, hw = (x0 + x1) / 2, (x1 - x0) / 2
    K.prism_y('stone', y0, y1, [(x0, h - 0.05), (x1, h - 0.05), (cx, ridge - 0.25)])
    K.prism_y('roof', y0 - over, y1 + over, [(cx - hw - 0.5, h - 0.2), (cx, ridge), (cx + hw + 0.5, h - 0.2), (cx + hw + 0.5, h - 0.45), (cx, ridge - 0.25), (cx - hw - 0.5, h - 0.45)])


# ------------------------------------------------------------------ the Cathedral
X0, X1, HW, ARM, LOW, HIGH = -17.0, 17.0, 11.0, 6.0, 14.0, 17.5
K.box('stone', X0, -HW, X1, HW, -0.2, LOW)
K.plinth('trim', rect(X0, -HW, X1, HW), h=0.9, out=0.35)
K.cornice('trim', rect(X0, -HW, X1, HW), LOW, out=0.4, h=0.55)
K.box('stone', X0, -ARM, X1, ARM, LOW - 0.5, HIGH)
K.box('stone', -ARM, -HW, ARM, HW, LOW - 0.5, HIGH)
K.cornice('trim', rect(X0, -ARM, X1, ARM), HIGH, out=0.35, h=0.45)
K.cornice('trim', rect(-ARM, -HW, ARM, HW), HIGH, out=0.35, h=0.45)
gable_x(X0, X1, -ARM, ARM, HIGH, HIGH + 4.2)
gable_y(-HW, HW, -ARM, ARM, HIGH, HIGH + 4.2)
for xa, xb in ((X0, -ARM), (ARM, X1)):                                                            # the corners' lean-to roofs
    for sy in (-1.0, 1.0):
        K.prism_x('roof', xa - 0.35, xb + 0.35, [(sy * (HW + 0.5), LOW - 0.2), (sy * ARM, LOW + 2.4), (sy * ARM, LOW + 2.65), (sy * (HW + 0.5), LOW + 0.05)])
arcade(X1, -HW, X0, -HW, 12, 1.2, 12.4, skip=(5, 6))                                              # the south wall, its portal in the middle
arcade(X0, HW, X1, HW, 12, 1.2, 12.4, skip=(5, 6))
arcade(X0, -HW, X0, HW, 8, 1.2, 12.4, skip=(1, 2, 3, 4, 5, 6))                                    # the east wall: its niches take the middle
arcade(X1, HW, X1, -HW, 8, 1.2, 12.4, skip=(3, 4))
for y in (-4.2, 4.2):                                                                             # the east wall's niches and window
    niche(X0, y, 1.2, 11.4, 1.8, -1.0, 0.0)
window(X0, 0.0, 6.0, -1.0, 0.0, 0.8, 3.4)
window(X0, 0.0, HIGH + 0.6, -1.0, 0.0, 0.5, 2.0)
for x in (-7.5, 7.5):                                                                             # the long walls' niches beside the crossing arm
    niche(x, -HW, 1.2, 11.0, 1.5, 0.0, -1.0)
    niche(x, HW, 1.2, 11.0, 1.5, 0.0, 1.0)
for x in (-12.5, 12.5, -3.0, 3.0):
    window(x, -HW, 7.2, 0.0, -1.0, 0.6, 2.6)
window(0.0, -HW, HIGH - 4.2, 0.0, -1.0, 0.7, 2.8)
window(X1, 0.0, HIGH - 4.0, 1.0, 0.0, 0.7, 2.8)
K.portal(0.0, -HW, 0.0, 2.2, 4.0, 0.0, -1.0, orders=3, shape='round', frame='trim', inner='recess', step=0.4)
K.portal(X1, 0.0, 0.0, 2.2, 4.0, 1.0, 0.0, orders=3, shape='round', frame='trim', inner='recess', step=0.4)
# the crossing, open since its drum fell: four walls round the void, their tops broken
CR = 5.2
def broken_wall(x0, y0, x1, y1, along_x):
    """One of the crossing's walls, its top left as uneven broken courses along its length."""
    K.box('stone', x0, y0, x1, y1, HIGH, HIGH + 4.6)
    n = 6
    for k in range(n):
        top = HIGH + 4.6 + max(0.0, 1.6 * math.sin(math.pi * (k + 0.5) / n) - 0.4 + 0.6 * rng.random())
        if along_x:
            K.box('stone', x0 + (x1 - x0) * k / n, y0, x0 + (x1 - x0) * (k + 1) / n, y1, HIGH + 4.5, top)
        else:
            K.box('stone', x0, y0 + (y1 - y0) * k / n, x1, y0 + (y1 - y0) * (k + 1) / n, HIGH + 4.5, top)


broken_wall(-CR, -CR, CR, -CR + 0.9, True)
broken_wall(-CR, CR - 0.9, CR, CR, True)
broken_wall(-CR, -CR + 0.9, -CR + 0.9, CR - 0.9, False)
broken_wall(CR - 0.9, -CR + 0.9, CR, CR - 0.9, False)
K.box('dark', -CR + 0.9, -CR + 0.9, CR - 0.9, CR - 0.9, HIGH + 1.8, HIGH + 1.9)
K.band('trim', rect(-CR, -CR, CR, CR), HIGH + 4.2, HIGH + 4.55, 0.25)

# ------------------------------------------------------------------ the Church of the Holy Redeemer, its eastern half
RX, RY, RR, RH, N = 23.0, -10.0, 7.0, 12.5, 19


def ring_pt(r, k):
    """The k-th corner of the church's many-sided plan at radius r."""
    return RX + r * math.cos(2 * math.pi * k / N), RY + r * math.sin(2 * math.pi * k / N)


for k in range(-5, 5):                                                                            # the ten faces still standing, turned east (+x)
    a = 2 * math.pi * (k + 0.5) / N
    c, s_ = math.cos(a), math.sin(a)
    (ax, ay), (bx, by) = ring_pt(RR, k), ring_pt(RR, k + 1)
    K.solid('stone2', [(ax, ay), (bx, by), ring_pt(RR - 1.4, k + 1), ring_pt(RR - 1.4, k)], -0.2, RH)
    K.solid('recess', [ring_pt(RR - 1.4, k), ring_pt(RR - 1.4, k + 1), ring_pt(RR - 1.5, k + 1), ring_pt(RR - 1.5, k)], -0.2, RH - 0.6)
    mx, my = (ax + bx) / 2, (ay + by) / 2
    side = math.hypot(bx - ax, by - ay)
    K.opening('recess', mx, my, 1.0, side - 0.55, RH - 2.4, c, s_, 'round', 0.08)
    K.relief('trim', mx, my, c, s_, -0.1, 0.25, [(u, 1.0 + zz) for u, zz in Kit.arch_band(side - 0.1, RH - 2.1, side - 0.55, RH - 2.4, 'round')])
    if k % 3 == 0:
        K.opening('dark', mx, my, 5.0, 0.5, 2.0, c, s_, 'round', 0.4)
    K.solid('trim', [(ax, ay), (bx, by), ring_pt(RR + 0.4, k + 1), ring_pt(RR + 0.4, k)], RH - 0.5, RH)
    pa, pb = ring_pt(4.6, k), ring_pt(4.6, k + 1)                                                 # the drum's half and its arcade
    K.solid('stone2', [pa, pb, ring_pt(3.6, k + 1), ring_pt(3.6, k)], RH - 0.3, RH + 5.5)
    K.opening('recess', (pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2, RH + 0.6, math.hypot(pb[0] - pa[0], pb[1] - pa[1]) - 0.3, 4.0, c, s_, 'round', 0.06)
    bm = K.bm('roof')
    bm.faces.new([bm.verts.new(PL.p(*ring_pt(5.1, k), RH + 5.4)), bm.verts.new(PL.p(*ring_pt(5.1, k + 1), RH + 5.4)), bm.verts.new(PL.p(RX, RY, RH + 9.6))])
    bm.faces.new([bm.verts.new(PL.p(*ring_pt(RR + 0.5, k), RH - 0.1)), bm.verts.new(PL.p(*ring_pt(RR + 0.5, k + 1), RH - 0.1)),
                  bm.verts.new(PL.p(*pb, RH + 0.9)), bm.verts.new(PL.p(*pa, RH + 0.9))])
for k in range(12):                                                                               # the fallen half's blocks
    x, y = RX - rng.uniform(2.0, 9.0), RY + rng.uniform(-6.0, 6.0)
    K.turned_box('stone2', x, y, rng.uniform(0.8, 1.4), rng.uniform(0.6, 1.0), -0.2, rng.uniform(0.4, 0.9), rng.uniform(0, math.pi))

# ------------------------------------------------------------------ the city walls, their round tower and crosses
WALL = [(-24.0, 17.0), (-10.0, 27.0), (6.0, 31.0), (20.0, 23.0)]
for (ax, ay), (bx, by) in zip(WALL, WALL[1:]):
    length, a = math.hypot(bx - ax, by - ay), math.atan2(by - ay, bx - ax)
    K.turned_box('wall', (ax + bx) / 2, (ay + by) / 2, length + 0.5, 2.4, -0.2, 9.0, a)
    K.turned_box('trim', (ax + bx) / 2, (ay + by) / 2, length + 0.7, 2.8, 8.6, 9.0, a)
    nx, ny = math.sin(a), -math.cos(a)
    for t in (0.3, 0.7):                                                                          # the dark-stone crosses
        cx, cy = ax + (bx - ax) * t + nx * 1.2, ay + (by - ay) * t + ny * 1.2
        K.relief('dark', cx, cy, nx, ny, -0.05, 0.06, [(-0.25, 3.5), (0.25, 3.5), (0.25, 4.6), (0.75, 4.6), (0.75, 5.1), (0.25, 5.1), (0.25, 5.8),
                                                         (-0.25, 5.8), (-0.25, 5.1), (-0.75, 5.1), (-0.75, 4.6), (-0.25, 4.6)])
K.merlons(WALL, 9.0, closed=False, w=1.0, h=1.3, step=2.0, depth=1.0, role='wall')
for k, (top, ax, ay, bx, by) in enumerate(((5.5, -24.0, 17.0, -26.5, 13.5), (3.0, -26.5, 13.5, -28.5, 10.5))):   # the wall's broken end, stepping down
    K.turned_box('wall', (ax + bx) / 2, (ay + by) / 2, math.hypot(bx - ax, by - ay) + 0.4, 2.4, -0.2, top + rng.uniform(-0.4, 0.4),
                 math.atan2(by - ay, bx - ax))
for k in range(5):
    x, y = -28.0 + rng.uniform(-2.5, 2.5), 9.0 + rng.uniform(-2.5, 2.0)
    K.turned_box('wall', x, y, rng.uniform(0.7, 1.2), rng.uniform(0.5, 0.9), -0.2, rng.uniform(0.4, 0.8), rng.uniform(0, math.pi))
for tx, ty in ((-10.0, 27.0), (20.0, 23.0)):                                                     # the round towers
    lathe(f'tower{tx:.0f}', M['anWall'], [(4.0 * S, 0.0), (3.6 * S, 11.0 * S), (0.0, 11.0 * S)], PL.p(tx, ty, -0.2), segs=24)
    lathe(f'towerBand{tx:.0f}', M['anTrim'], [(3.9 * S, 0.0), (3.9 * S, 0.45 * S), (0.0, 0.45 * S)], PL.p(tx, ty, 10.7), segs=24)
    K.merlons([(tx + 3.4 * math.cos(k * math.pi / 6), ty + 3.4 * math.sin(k * math.pi / 6)) for k in range(12)], 11.0, closed=True, w=0.9, h=1.2,
              step=1.6, depth=0.8, role='wall')
    for k in (8, 9, 10):
        a = k * math.pi / 6
        K.opening('dark', tx + 3.85 * math.cos(a), ty + 3.85 * math.sin(a), 6.5, 0.35, 1.4, math.cos(a), math.sin(a), 'rect', 0.3)

# ------------------------------------------------------------------ the tracks, fallen blocks and people
slab('track', M['anTrack'], [PL.xy(x, y) for x, y in ((-1.8, -40.0), (1.8, -40.0), (1.8, -HW - 0.3), (-1.8, -HW - 0.3))], G - 0.003, G, margin=0.006)
slab('track2', M['anTrack'], [PL.xy(x, y) for x, y in ((1.8, -17.0), (16.5, -12.5), (16.5, -10.5), (1.8, -14.5))], G - 0.003, G, margin=0.006)
for k in range(22):
    x, y = rng.uniform(-30.0, 30.0), rng.uniform(-28.0, 30.0)
    if PL.r(x, y) > PL.reach - 3.0 or (abs(x) < X1 + 3.0 and abs(y) < HW + 3.0) or math.hypot(x - RX, y - RY) < RR + 2.0 or abs(x) < 3.0:
        continue
    K.turned_box('stone2', x, y, rng.uniform(0.6, 1.3), rng.uniform(0.5, 0.9), -0.2, rng.uniform(0.3, 0.7), rng.uniform(0, math.pi))
K.people([(rng.uniform(-1.5, 1.5), rng.uniform(-30.0, -14.0)) for _ in range(5)] + [(rng.uniform(4.0, 12.0), rng.uniform(-16.0, -12.0)) for _ in range(3)]
         + [(rng.uniform(13.0, 16.0), rng.uniform(-16.0, -12.0)) for _ in range(2)], PL.people_scale(), seed=1001)

K.build({'stone': M['anTuff'], 'stone2': M['anTuff2'], 'trim': M['anTrim'], 'recess': M['anRecess'], 'roof': M['anRoof'], 'dark': M['anDark'],
         'door': M['door'], 'shade': M['shadow'], 'wall': M['anWall']})

R = Matrix.Rotation(math.radians(10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('ani')
