# Historic Centre of Camaguey (Cuba): the Plaza del Carmen, built to the HQ standard (hq.py, parts.py,
# scenery.py), laid out in metres in a frame turned so the square is seen corner-on (a, b its sides; the
# camera looks in from the open corner at -a, -b), so every front faces the camera. The cobbled square
# with its great earthenware tinajones in groups, lamps and benches; across its far side the twin-towered
# church of Nuestra Senora del Carmen with the old convent beside it; down its right-hand side the
# one-storey colonial houses in strong colours, tall barred windows and doors, tile roofs; the streets
# off the open corner, a few trees, people in the square.
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood

setup()
rng = random.Random(2911)
PL = Plan(1.494 / 37.0)
S = PL.S
K = Kit(PL)

TH = math.radians(13.0)                                               # the square corner-on to the camera
CT, SN = math.cos(TH), math.sin(TH)
OA, OB = -7.5, -7.5                                                   # the square's centre, brought towards the camera


def P2(a, b):
    a, b = a + OA, b + OB
    return (a * CT - b * SN, a * SN + b * CT)


def N2(na, nb):
    return (na * CT - nb * SN, na * SN + nb * CT)


def plan(x, y):
    return x * CT + y * SN - OA, -x * SN + y * CT - OB


def rect(a0, a1, b0, b1):
    return [P2(a0, b0), P2(a1, b0), P2(a1, b1), P2(a0, b1)]


# ------------------------------------------------------------------ materials
M['cgCream'] = cavity(material('cgCream', '#efe0b8', 0.86, vary='#e6d5aa', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['cgTrim'] = material('cgTrim', '#faf6ec', 0.8)
M['cgTile'] = material('cgTile', '#b55a3a', 0.85, vary='#a34f33', vary_scale=1.0 / (1.2 * S), bump=0.4, bump_scale=1.0 / (0.12 * S))
M['cgCupola'] = material('cgCupola', '#c26a45', 0.6, vary='#b3603e', vary_scale=1.0 / (0.8 * S))
M['cgCobble'] = material('cgCobble', '#a89e8c', 0.92, vary='#9b917f', vary_scale=1.0 / (1.0 * S), bump=0.4, bump_scale=1.0 / (0.12 * S))
M['cgStreet'] = material('cgStreet', '#b3ab9b', 0.9, vary='#a9a190', vary_scale=1.0 / (2.0 * S))
M['cgClay'] = material('cgClay', '#b0643c', 0.8, vary='#a05a35', vary_scale=1.0 / (0.6 * S))
M['cgWood'] = material('cgWood', '#5b3d27', 0.8)
M['cgDoor'] = boarded(material('cgDoor', '#6a3f24', 0.75), 0.3 * S, strength=0.3, gap=0.3)
M['cgDark'] = material('cgDark', '#2d2925', 0.95)
M['cgGlass'] = material('cgGlass', '#3a454c', 0.35)
M['cgIron'] = material('cgIron', '#2f3133', 0.5, metallic=0.6)
M['cgLamp'] = material('cgLamp', '#f3ecd2', 0.4)
COLOURS = ['#5f93c9', '#e6cf57', '#78b37f', '#e9a23b', '#d7837f', '#b48ac4', '#4fb0a6', '#f2eee4']
for k, c in enumerate(COLOURS):
    M[f'cgWall{k}'] = cavity(material(f'cgWall{k}', c, 0.88, vary=c, vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)

# ------------------------------------------------------------------ the ground: the cobbled square and the streets round it
Q = 15.0                                                              # the square's half-side
slab('streets', M['cgStreet'], [PL.xy(*p) for p in rect(-40.0, Q + 6.0, -40.0, Q + 6.0)], G - 0.004, G + 0.025 * S, margin=0.03, ground=False)
slab('square', M['cgCobble'], [PL.xy(*p) for p in rect(-Q, Q, -Q, Q)], G - 0.003, G + 0.12 * S, margin=0.03, ground=False)
K.band('trim', rect(-Q, Q, -Q, Q), 0.0, 0.25, 0.25)

# ------------------------------------------------------------------ the church of El Carmen across the far side (+b), facing -b
CB = Q + 6.0                                                          # its front
CA = -2.0
nf = N2(0.0, -1.0)
K.solid('cream', rect(CA - 7.0, CA + 7.0, CB, CB + 16.0), -0.2, 11.0)
bm = K.bm('tile')
for sa in (-1.0, 1.0):
    add_prism(bm, [bm.verts.new(PL.p(*P2(CA + sa * 7.7, b), 10.8)) for b in (CB + 0.4, CB + 16.4)] + [bm.verts.new(PL.p(*P2(CA, b), 14.6)) for b in (CB + 16.4, CB + 0.4)],
              [bm.verts.new(PL.p(*P2(CA + sa * 7.7, b), 11.15)) for b in (CB + 0.4, CB + 16.4)] + [bm.verts.new(PL.p(*P2(CA, b), 14.95)) for b in (CB + 16.4, CB + 0.4)])
K.relief('cream', *P2(CA, CB + 16.0), *N2(0.0, 1.0), -0.3, 0.0, [(-7.0, 10.9), (7.0, 10.9), (0.0, 14.4)])
fx, fy = P2(CA, CB)
K.relief('cream', fx, fy, *nf, -0.1, 0.5, [(-4.0, 0.0), (4.0, 0.0), (4.0, 12.0), (2.8, 12.6), (2.0, 14.0), (0.0, 14.8), (-2.0, 14.0), (-2.8, 12.6), (-4.0, 12.0)])
K.relief('trim', fx, fy, *nf, 0.4, 0.7, [(4.2, 11.8), (4.2, 12.4), (2.9, 13.0), (2.1, 14.4), (0.0, 15.2), (-2.1, 14.4), (-2.9, 13.0), (-4.2, 12.4), (-4.2, 11.8),
                                         (-2.6, 12.2), (-1.8, 13.6), (0.0, 14.4), (1.8, 13.6), (2.6, 12.2)])
K.relief('trim', fx, fy, *nf, 0.4, 0.7, [(-4.1, 6.0), (4.1, 6.0), (4.1, 6.5), (-4.1, 6.5)])
for u in (-3.6, 3.6):
    K.relief('trim', *P2(CA + u, CB), *nf, 0.4, 0.75, [(-0.35, 0.0), (0.35, 0.0), (0.35, 11.8), (-0.35, 11.8)])
K.portal(*P2(CA, CB - 0.5), 0.0, 2.8, 4.8, *nf, orders=2, shape='round', frame='trim', inner='dark', door='door', step=0.35)
K.window(*P2(CA, CB - 0.5), 7.4, 1.6, 2.8, *nf, shape='round', frame='trim', glass='glass', sill=True, bars=False)
x, y = P2(CA, CB)
K.turned_box('trim', x, y, 0.28, 0.28, 15.0, 16.6, TH)
K.turned_box('trim', x, y, 1.2, 0.28, 15.8, 16.1, TH)
for sa in (-1.0, 1.0):                                                # the two towers
    ta = CA + sa * 5.8
    K.solid('cream', rect(ta - 1.8, ta + 1.8, CB - 0.5, CB + 3.1), -0.2, 15.0)
    for z in (6.0, 11.8):
        K.band('trim', rect(ta - 1.8, ta + 1.8, CB - 0.5, CB + 3.1), z, z + 0.5, 0.25)
    K.window(*P2(ta, CB - 0.5), 1.6, 1.0, 2.6, *nf, shape='round', frame='trim', glass='door', sill=False, bars=False)
    K.window(*P2(ta, CB - 0.5), 7.4, 0.9, 2.2, *nf, shape='round', frame='trim', glass='glass', sill=True, bars=False)
    oct_ = [P2(ta + 1.55 * math.cos(math.radians(22.5 + 45 * k)), CB + 1.3 + 1.55 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    K.solid('cream', oct_, 14.8, 18.6)
    K.cornice('trim', oct_, 18.2, out=0.3, h=0.4)
    for k in range(8):
        t = math.radians(45 * k)
        ap = 1.55 * math.cos(math.radians(22.5))
        K.window(*P2(ta + ap * math.cos(t), CB + 1.3 + ap * math.sin(t)), 15.4, 0.7, 2.2, *N2(math.cos(t), math.sin(t)), shape='round', frame='trim',
                 glass='dark', sill=False, bars=False)
    K.dome(*P2(ta, CB + 1.3), 18.6, 1.5, 1.9, M['cgCupola'], ribs=8, rib_mat=M['cgTrim'], lantern_mat=M['cgCream'], finial='cross', finial_mat=M['cgIron'],
           name=f'towerCupola{int(sa)}')

# the old convent beside it: two storeys, a gallery of arches below, windows above
VA0, VA1 = CA + 8.0, Q + 6.0
K.solid('cream', rect(VA0, VA1, CB, CB + 11.0), -0.2, 8.4)
K.cornice('trim', rect(VA0, VA1, CB, CB + 11.0), 7.9, out=0.4, h=0.5)
K.string_course('trim', rect(VA0, VA1, CB, CB + 11.0), 4.0, out=0.15, h=0.3)
K.row('dark', *P2(VA0 + 0.6, CB), *P2(VA1 - 0.6, CB), 5, 0.2, 1.8, 3.2, shape='round', depth=0.4)
for k in range(5):
    u = VA0 + 0.6 + (VA1 - VA0 - 1.2) * (k + 0.5) / 5
    K.window(*P2(u, CB), 4.8, 1.0, 2.0, *nf, shape='rect', frame='trim', glass='glass', sill=True, bars=True)
x, y = P2((VA0 + VA1) / 2, CB + 5.5)
K.side_prism('tile', x, y, *N2(0.0, -1.0), VA1 - VA0 + 0.6, [(-6.1, 8.3), (6.1, 8.3), (0.0, 10.6)])


# ------------------------------------------------------------------ the colonial houses: down the right side (+a, facing -a) and left of the church
def house(a0, a1, b0, b1, face, h, k):
    """A one-storey house; face 'a' fronts -a (its front at a0), 'b' fronts -b (its front at b0)."""
    role = f'wall{k % len(COLOURS)}'
    K.solid(role, rect(a0, a1, b0, b1), -0.2, h)
    K.cornice('trim', rect(a0, a1, b0, b1), h - 0.35, out=0.25, h=0.4)
    cx, cy = P2((a0 + a1) / 2, (b0 + b1) / 2)
    if face == 'a':
        n = N2(-1.0, 0.0)
        W, D = b1 - b0, a1 - a0
        K.side_prism('tile', cx, cy, *n, W + 0.02, [(-D / 2 - 0.7, h - 0.1), (D / 2 + 0.3, h - 0.1), (0.0, h + 1.9)])
        pts = [(a0, b0 + W * (j + 0.5) / 3) for j in range(3)]
    else:
        n = N2(0.0, -1.0)
        W, D = a1 - a0, b1 - b0
        K.side_prism('tile', cx, cy, *n, W + 0.02, [(-D / 2 - 0.7, h - 0.1), (D / 2 + 0.3, h - 0.1), (0.0, h + 1.9)])
        pts = [(a0 + W * (j + 0.5) / 3, b0) for j in range(3)]
    for j, (pa, pb) in enumerate(pts):
        if j == 1:
            K.window(*P2(pa, pb), 0.0, 1.4, 3.0, *n, shape='rect', frame='trim', glass='door', sill=False, bars=False)
        else:
            K.window(*P2(pa, pb), 0.6, 1.2, 2.5, *n, shape='rect', frame='trim', glass='glass', sill=True, bars=True)


k = 0
b = -Q - 6.0
while b < CB - 1.0:                                                   # the right side, fronts to -a
    W = rng.uniform(5.6, 7.4)
    if all(math.hypot(*P2(Q + 6.0 + da, bb)) < 35.5 for da in (0.0, 9.0) for bb in (b, b + W)):
        house(Q + 6.0, Q + 15.0, b, b + W, 'a', rng.choice((4.6, 5.0, 5.6)), k)
        k += 1
    b += W
a = -Q - 14.0
while a < CA - 8.4:                                                   # left of the church, fronts to -b
    W = rng.uniform(5.6, 7.4)
    if a + W > CA - 8.0:
        break
    if all(math.hypot(*P2(aa, bb)) < 35.5 for aa in (a, a + W) for bb in (CB, CB + 9.0)):
        house(a, a + W, CB, CB + 9.0, 'b', rng.choice((4.6, 5.0, 5.6)), k)
        k += 1
    a += W


# ------------------------------------------------------------------ the tinajones: great earthenware jars, in groups about the square
def tinajon(a, b, h, name):
    x, y = P2(a, b)
    r = h * 0.42
    prof = [(0.35 * r, 0.0), (0.75 * r, 0.12 * h), (1.0 * r, 0.42 * h), (0.95 * r, 0.66 * h), (0.62 * r, 0.86 * h), (0.5 * r, 0.93 * h), (0.6 * r, 0.97 * h),
            (0.6 * r, 1.0 * h), (0.45 * r, 1.0 * h), (0.4 * r, 0.9 * h)]
    lathe(name, M['cgClay'], [(rr * S, zz * S) for rr, zz in prof], PL.p(x, y, 0.1), segs=24, smooth=True)


GROUPS = [(-11.0, -11.0), (11.0, -11.0), (-11.0, 9.0), (11.5, 9.0), (0.0, -2.0), (-1.0, 10.0), (6.0, -9.5)]
n = 0
for ga, gb in GROUPS:
    for j in range(3 if (ga, gb) != (0.0, -2.0) else 5):
        t = 2 * math.pi * j / (3 if (ga, gb) != (0.0, -2.0) else 5) + rng.uniform(-0.2, 0.2)
        rr = 2.0 if (ga, gb) != (0.0, -2.0) else 3.1
        tinajon(ga + rr * math.cos(t), gb + rr * math.sin(t), rng.uniform(2.4, 3.1), f'tinajon{n}')
        n += 1
for j, (a, b) in enumerate(((Q + 4.2, -12.0), (Q + 4.2, 4.0), (-8.0, CB - 1.4), (VA0 + 2.0, CB - 1.4))):
    tinajon(a, b, 2.5, f'doorJar{j}')
for a, b in ((-Q + 1.0, -Q + 1.0), (Q - 1.0, -Q + 1.0), (-Q + 1.0, Q - 1.0), (Q - 1.0, Q - 1.0)):
    K.lamp(*P2(a, b), h=4.2, role='iron')
for a, b, ang in ((-6.0, -Q + 1.6, 0.0), (6.0, -Q + 1.6, 0.0), (-Q + 1.6, 3.0, math.pi / 2), (Q - 1.6, -4.0, math.pi / 2)):
    x, y = P2(a, b)
    K.turned_box('wood', x, y, 2.0, 0.5, 0.42, 0.55, TH + ang)
    K.turned_box('iron', x, y, 1.9, 0.4, 0.1, 0.42, TH + ang)

# ------------------------------------------------------------------ trees off the open corner, people in the square
BEDS = [(-Q - 8.5, -Q - 2.0, -7.0, 7.0), (-7.0, 7.0, -Q - 8.5, -Q - 2.0)]           # planted beds off the open front sides
for a0, a1, b0, b1 in BEDS:
    K.solid('bed', rect(a0, a1, b0, b1), -0.05, 0.35)
    K.band('trim', rect(a0, a1, b0, b1), 0.0, 0.5, 0.25)


def bed_trees(x, y):
    a, b = plan(x / S, y / S)
    return max(min(a - a0, a1 - a, b - b0, b1 - b) / 3.0 for a0, a1, b0, b1 in BEDS)


wood(None, bed_trees, kind='broadleaf', size=0.08, density=0.9, cap=12, seed=2912, gaps=0.2, colours=('#3f7a35', '#4b8a3c', '#376d30'))
SPOTS = []
for _ in range(4000):
    if len(SPOTS) >= 14:
        break
    a, b = rng.uniform(-Q + 1.0, Q - 1.0), rng.uniform(-Q + 1.0, Q - 1.0)
    if any(math.hypot(a - ga, b - gb) < 4.2 for ga, gb in GROUPS):
        continue
    x, y = P2(a, b)
    if any(math.hypot(x - p, y - q) < 2.4 for p, q, _z in SPOTS):
        continue
    SPOTS.append((x, y, 0.12))
K.people(SPOTS, PL.people_scale(1.5), seed=2913)

roles = {'bed': material('cgBed', '#5f8f3a', 0.9, vary='#56853a', vary_scale=1.0 / (1.0 * S)), 'cream': M['cgCream'], 'trim': M['cgTrim'], 'tile': M['cgTile'], 'wood': M['cgWood'], 'door': M['cgDoor'], 'dark': M['cgDark'],
         'glass': M['cgGlass'], 'iron': M['cgIron'], 'lampGlass': M['cgLamp']}
roles.update({f'wall{k}': M[f'cgWall{k}'] for k in range(len(COLOURS))})
K.build(roles)
render('historic-centre-of-camaguey')
