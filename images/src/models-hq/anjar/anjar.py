# Anjar, Lebanon, in the high-quality look (hq.py, parts.py), laid out in metres: the Umayyad town of the
# 700s. At the crossing of its two main streets the tetrapylon, four plinths each carrying four columns
# under their architraves; behind, the standing wall of the Great Palace with its two tiers of open
# arches, the courses of dressed limestone banded with thin courses of flat stone; the paved streets,
# the low footings of the shops along them, the grass, cypresses and poplars, people. The rest of the
# town's walls and the mountains behind are left out.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P anjar.py -- anjar-1024.png 1024 anjar.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5404)
PL = Plan(0.06, origin=(0.0, -1.0))
S = PL.S
M['ajStone'] = banded(masonry('ajStone', '#d9cbae', '#b3a483', scale=34, rough=0.85, vary='#cdbe9f'), 'Z', 1.0 / (0.9 * S), strength=0.28)
M['ajCol'] = material('ajCol', '#e2d6bd', 0.75, vary='#d8cbb0', vary_scale=14, bump=0.2, bump_scale=200)
M['ajPave'] = masonry('ajPave', '#cbbd9e', '#a5977a', scale=26, rough=0.88, vary='#bfb091')
M['ajGrass'] = material('ajGrass', '#8aa955', 0.9, vary='#7c9b4a', vary_scale=7, bump=0.3, bump_scale=200)
Z0 = 0.1
CX, CY = 0.0, -7.0                          # the crossing of the streets


def on_street(mx, my):
    return abs(mx - CX) < 4.2 or (abs(my - CY) < 4.2 and abs(mx) < 30.0)


land = ground_tile(lambda x, y: Z0 * S, [M['ajGrass'], M['ajPave']],
                   lambda z, nz, x, y: 1 if on_street(x / S + PL.ox, y / S + PL.oy) else 0, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the tetrapylon: four plinths, four columns on each, their architraves
for sx in (-1, 1):
    for sy in (-1, 1):
        px, py = CX + sx * 6.2, CY + sy * 6.2
        K.box('stone', px - 1.9, py - 1.9, px + 1.9, py + 1.9, Z0 - 0.3, Z0 + 1.6)
        K.box('col', px - 2.05, py - 2.05, px + 2.05, py + 2.05, Z0 + 1.6, Z0 + 1.85)
        for qx in (-1, 1):
            for qy in (-1, 1):
                x, y = px + qx * 1.35, py + qy * 1.35
                cylinder(f'tetraCol{sx}{sy}{qx}{qy}', M['ajCol'], 0.3 * S, 4.6 * S, PL.p(x, y, Z0 + 1.85), segs=16)
                K.box('col', x - 0.42, y - 0.42, x + 0.42, y + 0.42, Z0 + 6.45, Z0 + 6.8)
        K.band('col', [(px - 1.35, py - 1.35), (px + 1.35, py - 1.35), (px + 1.35, py + 1.35), (px - 1.35, py + 1.35)], Z0 + 6.8, Z0 + 7.5, 0.4)
        K.box('stone', px - 1.0, py - 1.0, px + 1.0, py + 1.0, Z0 + 6.8, Z0 + 7.3)

# ------------------------------------------------------------------ the Great Palace's standing wall: two tiers of open arches


def arcade(x0, x1, y, bays, z0, spring, top, thick=1.1, pier=1.0, slices=18, name='arcade'):
    """A wall of `bays` open round arches from x0 to x1: the piers, the arches' heads built in slices
    up to the tier's top, and a ring of voussoirs proud on each face."""
    span = (x1 - x0 - pier) / bays - pier
    r = span / 2
    for k in range(bays + 1):
        xp = x0 + k * (span + pier)
        K.box('stone', xp, y - thick / 2, xp + pier, y + thick / 2, z0, top)
    for k in range(bays):
        ax = x0 + pier + k * (span + pier)
        cx = ax + r
        for j in range(slices):
            u0, u1 = ax + span * j / slices, ax + span * (j + 1) / slices
            um = (u0 + u1) / 2
            zc = spring + math.sqrt(max(0.0, r * r - (um - cx) ** 2))
            K.box('stone', u0, y - thick / 2, u1, y + thick / 2, zc, top)
        for face in (-1, 1):
            pts = [PL.p(cx - r * math.cos(math.pi * j / 10), y + face * (thick / 2 + 0.05), spring + r * math.sin(math.pi * j / 10)) for j in range(11)]
            for j, (p0, p1) in enumerate(zip(pts, pts[1:])):
                bar(f'{name}V{k}_{face}_{j}', M['ajCol'], p0, p1, 0.34 * S)


WY = 9.0
arcade(-15.0, 15.0, WY, 5, Z0, Z0 + 3.4, Z0 + 6.4, name='lower')
K.box('col', -15.3, WY - 0.75, 15.3, WY + 0.75, Z0 + 6.4, Z0 + 6.8)
arcade(-15.0, 15.0, WY, 10, Z0 + 6.8, Z0 + 8.6, Z0 + 10.6, thick=1.0, pier=0.8, name='upper')
K.box('col', -15.3, WY - 0.7, 15.3, WY + 0.7, Z0 + 10.6, Z0 + 11.0)
K.box('stone', -15.0, WY - 0.6, 15.0, WY + 0.6, Z0 - 0.4, Z0 + 0.3)

# ------------------------------------------------------------------ the shops' footings along the streets, the stumps of their colonnades
for side in (-1, 1):
    for k in range(5):
        y0 = CY + 10.0 + k * 3.4
        if y0 + 3.0 > WY - 1.5:
            break
        x0 = CX + side * 5.2
        x1 = CX + side * 10.2
        xa, xb = sorted((x0, x1))
        for (ax, ay, bx, by) in ((xa, y0, xb, y0), (xb if side > 0 else xa, y0, xb if side > 0 else xa, y0 + 3.0)):
            n = max(1, int(math.hypot(bx - ax, by - ay) / 1.2))
            for j in range(n):
                t0, t1 = j / n, (j + 1) / n
                K.box('stone', min(ax + (bx - ax) * t0, ax + (bx - ax) * t1) - 0.3, min(ay + (by - ay) * t0, ay + (by - ay) * t1) - 0.3,
                      max(ax + (bx - ax) * t0, ax + (bx - ax) * t1) + 0.3, max(ay + (by - ay) * t0, ay + (by - ay) * t1) + 0.3,
                      Z0 - 0.2, Z0 + 0.5 + 0.9 * rng.random())
    for k in range(4):
        xs = CX + side * (11.0 + k * 3.0)
        for sy in (-1, 1):
            h = 0.6 + 2.2 * rng.random()
            cylinder(f'stump{side}{k}{sy}', M['ajCol'], 0.28 * S, h * S, PL.p(xs, CY + sy * 4.6, Z0), segs=12)

# ------------------------------------------------------------------ cypresses and poplars, people
for k, (x, y) in enumerate(((-18.0, 12.0), (-16.0, 14.0), (18.0, 12.5), (20.5, 7.0), (-21.5, -2.0), (22.0, -4.0))):
    p = PL.p(x, y, Z0)
    fir(f'cypress{k}', p.x, p.y, h=0.62, r=0.06, z=p.z)
K.people([(rng.uniform(-3.0, 3.0), rng.uniform(-16.0, -1.0), Z0) for _ in range(5)] + [(rng.uniform(-10.0, 10.0), WY - 2.5, Z0) for _ in range(2)],
         PL.people_scale() * 0.8, seed=5404)
K.build({'stone': M['ajStone'], 'col': M['ajCol'], 'shade': M['shadow'], 'trim': M['ajCol'], 'glass': M['shadow']})

# turned so the tetrapylon leads and the palace wall stands behind
R = Matrix.Rotation(math.radians(-26.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('anjar')
