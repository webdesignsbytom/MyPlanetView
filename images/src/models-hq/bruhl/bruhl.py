# Augustusburg Palace, Brühl, in the high-quality look (hq.py, parts.py), laid out in metres, drawn
# smaller than it is. The yellow-and-white rococo palace in its U: the long garden front with its
# pavilions at the ends and its centre stepping forward under a pediment with the arms' cartouche, the
# white pilasters, plinth, string course and cornice; tall round-headed windows below, framed windows
# with their little cornices above; the grey slate mansard roofs hipped at every end, taller over the
# pavilions and the centre, their rows of dormers and the chimneys. The wings round the court of honour,
# its centre stepping forward too, the court gravelled with its lawns and closed by an iron railing
# between piers. In front the terrace, the steps down, and the parterre: four beds of box scrolls on
# warm gravel with their lawn borders and clipped yews, the basin in the middle, the gravel walks, the
# avenue trees at the sides, the cross walk lined with clipped yews, trees at its ends; park trees behind;
# people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P bruhl.py -- bruhl-1024.png 1024 bruhl.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.041, origin=(0.0, 4.0))
S = PL.S
M['brYellow'] = cavity(material('brYellow', '#e5bd5a', 0.75, vary='#dbb252', vary_scale=12, bump=0.08, bump_scale=200), 0.02, 0.35)
M['brWhite'] = cavity(material('brWhite', '#f3efe6', 0.6, vary='#e9e4d8', vary_scale=14, bump=0.05, bump_scale=200), 0.02, 0.4)
M['brStone'] = cavity(material('brStone', '#d2ccc0', 0.75, vary='#c6c0b3', vary_scale=14, bump=0.15, bump_scale=200), 0.02, 0.4)
M['brSlate'] = cavity(material('brSlate', '#525b67', 0.5, vary='#48515c', vary_scale=18, bump=0.15, bump_scale=300), 0.02, 0.45)
M['brGravel'] = material('brGravel', '#ddd3bf', 0.95, vary='#d1c6b0', vary_scale=40, bump=0.5, bump_scale=500)
M['brBroderie'] = material('brBroderie', '#d9bb86', 0.95, vary='#cfb07a', vary_scale=40, bump=0.5, bump_scale=500)
M['brBox'] = material('brBox', '#2f5b2e', 0.85, vary='#386735', vary_scale=20, bump=0.4, bump_scale=200)
M['brLawn'] = material('brLawn', '#6fa04a', 0.9, vary='#62923f', vary_scale=8, bump=0.4, bump_scale=300)
Z0 = 0.05
ZC = 11.0                                                           # the cornice's top, the roofs' eaves
# the palace's outline, anticlockwise: the garden front with its pavilions and centre, the east wing, the
# north wing, then round the court of honour, which opens to the west
OUT = [(-20.6, -0.6), (-13.6, -0.6), (-13.6, 0.0), (-5.0, 0.0), (-5.0, -1.2), (5.0, -1.2), (5.0, 0.0), (13.6, 0.0), (13.6, -0.6),
       (20.6, -0.6), (20.6, 8.6), (20.0, 8.6), (20.0, 23.4), (20.6, 23.4), (20.6, 32.6), (13.6, 32.6), (13.6, 32.0), (-13.6, 32.0),
       (-13.6, 32.6), (-20.6, 32.6), (-20.6, 23.4), (-13.6, 23.4), (-13.6, 24.0), (12.0, 24.0), (12.0, 19.0), (11.2, 19.0),
       (11.2, 13.0), (12.0, 13.0), (12.0, 8.0), (-13.6, 8.0), (-13.6, 8.6), (-20.6, 8.6)]
BLOCKS = [(-20.0, 0.0, 20.0, 8.0), (12.0, 8.0, 20.0, 24.0), (-20.0, 24.0, 20.0, 32.0), (-20.6, -0.6, -13.6, 8.6), (13.6, -0.6, 20.6, 8.6),
          (13.6, 23.4, 20.6, 32.6), (-20.6, 23.4, -13.6, 32.6), (-5.0, -1.2, 5.0, 8.0), (11.2, 13.0, 12.0, 19.0)]
BEDS = [(sx * 2.4, y0, sx * 16.0, y1) for sx in (-1, 1) for y0, y1 in ((-13.3, -4.6), (-25.6, -16.7))]
BASIN = (0.0, -15.0, 3.2)


def in_box(mx, my, b, m=0.0):
    return min(b[0], b[2]) + m < mx < max(b[0], b[2]) - m and b[1] + m < my < b[3] - m


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    for b in BEDS:
        if in_box(mx, my, b):
            return 1 if in_box(mx, my, b, 1.0) else 2
    if -27.4 < my < 0.0 and abs(mx) < 17.6:
        return 0
    if (-3.4 < my < -1.0 and 17.6 < abs(mx) < 33.0) or (-23.4 < mx < -21.6 and -3.4 < my < 8.0):    # the cross walk, and up to the court
        return 0
    if -21.5 < mx < 12.0 and 8.6 < my < 23.4:
        return 2 if (-16.0 < mx < 8.0 and (10.5 < my < 14.5 or 17.5 < my < 21.5)) else 0
    if mx < -20.0 and 6.0 < my < 26.0:
        return 0
    return 2


land = ground_tile(lambda x, y: Z0 * S, [M['brGravel'], M['brBroderie'], M['brLawn']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def mansard(x0, y0, x1, y1, lower=3.4, upper=1.6, inset=1.3, o=0.45):
    """A slate mansard over a rectangle, hipped at every end: the steep lower slope, then the low upper one."""
    bm = K.bm('slate')
    m = min(x1 - x0, y1 - y0) / 2 + o - 0.12

    def ring(i, zz):
        return [bm.verts.new(PL.p(x, y, zz)) for x, y in ((x0 - o + i, y0 - o + i), (x1 + o - i, y0 - o + i), (x1 + o - i, y1 + o - i), (x0 - o + i, y1 + o - i))]
    rings = [ring(0.0, ZC), ring(inset, ZC + lower), ring(m, ZC + lower + upper)]
    for a, b in zip(rings, rings[1:]):
        for k in range(4):
            j = (k + 1) % 4
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def strip(x, y, nx, ny, w, z0, z1, out=0.25):
    """A white pilaster strip standing out from a wall, with its capital."""
    K.relief('white', x, y, nx, ny, -0.2, out, [(-w / 2, z0), (w / 2, z0), (w / 2, z1), (-w / 2, z1)])
    K.relief('white', x, y, nx, ny, -0.2, out + 0.15, [(-w / 2 - 0.12, z1 - 0.45), (w / 2 + 0.12, z1 - 0.45), (w / 2 + 0.12, z1), (-w / 2 - 0.12, z1)])


# ------------------------------------------------------------------ the walls, plinth, string course, cornice
for b in BLOCKS:
    K.box('yellow', b[0], b[1], b[2], b[3], -0.5, ZC)
K.plinth('stone', OUT, h=0.6, out=0.2)
K.string_course('white', OUT, 5.5, out=0.18, h=0.3)
K.cornice('white', OUT, ZC, out=0.6, h=0.9)

# ------------------------------------------------------------------ windows round the whole outline (the garden front's centre has its own)
for (ax, ay), (bx, by) in zip(OUT, OUT[1:] + OUT[:1]):
    L = math.hypot(bx - ax, by - ay)
    if L < 3.0 or (ay == by == -1.2):
        continue
    n = max(1, round((L - 2.2) / 2.9))
    nx, ny = (by - ay) / L, -(bx - ax) / L
    for k in range(n):
        t = (1.1 + (L - 2.2) * (k + 0.5) / n) / L
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        K.window(x, y, 1.2, 1.4, 3.0, nx, ny, 'round', frame='white', glass='glass', bars=False)
        K.window(x, y, 6.3, 1.4, 3.0, nx, ny, 'rect', frame='white', glass='glass', hood='cornice')
    for s in (0.0, 1.0):                                              # the corners' pilaster strips
        if L > 5.0:
            u = 0.5 if s == 0.0 else L - 0.5
            strip(ax + (bx - ax) * u / L, ay + (by - ay) * u / L, nx, ny, 0.8, 0.6, ZC - 0.9)

# ------------------------------------------------------------------ the garden front's centre: doors, pilasters, the pediment and its cartouche
for x in (-3.0, 0.0, 3.0):
    K.window(x, -1.2, 0.6, 1.5, 3.8, 0.0, -1.0, 'round', frame='white', glass='glass', sill=False, bars=False)
    K.window(x, -1.2, 6.2, 1.4, 3.2, 0.0, -1.0, 'round', frame='white', glass='glass', sill=False, bars=False)
for x in (-4.55, -1.5, 1.5, 4.55):
    strip(x, -1.2, 0.0, -1.0, 0.75, 0.6, ZC - 0.9, out=0.3)
K.pediment(-5.0, -1.2, 5.0, -1.2, ZC, 2.6, out=0.65, role='white', fill='yellow')
K.relief('gold', 0.0, -1.2, 0.0, -1.0, -0.3, 0.8, [(0.9 * math.cos(a) * 1.3, ZC + 1.45 + 0.75 * math.sin(a)) for a in (2 * math.pi * k / 16 for k in range(16))])
K.box('white', -4.4, -3.0, 4.4, -1.2, -0.3, 0.25)                    # the steps down to the terrace
K.box('white', -4.0, -2.4, 4.0, -1.2, -0.3, 0.5)

# ------------------------------------------------------------------ the court of honour's centre on the east wing
K.pediment(11.2, 19.0, 11.2, 13.0, ZC, 2.0, out=0.55, role='white', fill='yellow')
for y in (13.4, 18.6):
    strip(11.2, y, -1.0, 0.0, 0.7, 0.6, ZC - 0.9, out=0.3)
K.box('white', 9.8, 14.4, 11.2, 17.6, -0.3, 0.3)

# ------------------------------------------------------------------ the mansard roofs, dormers, chimneys
mansard(-20.0, 0.0, 20.0, 8.0)
mansard(12.0, 8.0, 20.0, 24.0)
mansard(-20.0, 24.0, 20.0, 32.0)
for b in BLOCKS[3:7]:
    mansard(*b, lower=3.9, upper=2.0)
mansard(-5.0, -1.2, 5.0, 8.0, lower=4.0, upper=2.4)
mansard(11.2, 13.0, 20.0, 19.0, lower=3.8, upper=2.0)
for x in (-10.9, -7.7, 7.7, 10.9):                           # the garden front's dormers
    K.dormer(x, 0.5, ZC + 0.4, 1.0, 1.4, 0.0, -1.0, wall='white', roof='slate', glass='glass', out=0.8)
for x in (-17.1, 17.1):
    K.dormer(x, -0.1, ZC + 0.4, 1.0, 1.4, 0.0, -1.0, wall='white', roof='slate', glass='glass', out=0.8)
K.dormer(0.0, -0.7, ZC + 0.5, 1.1, 1.5, 0.0, -1.0, wall='white', roof='slate', glass='glass', out=0.8)
for y in (2.0, 6.0, 25.0, 29.0):                                       # the west ends'
    K.dormer(-20.1, y, ZC + 0.4, 1.0, 1.4, -1.0, 0.0, wall='white', roof='slate', glass='glass', out=0.8)
for x in (-10.5, -6.0, -1.5, 3.0, 7.5):                                 # the north wing's court side
    K.dormer(x, 24.5, ZC + 0.4, 1.0, 1.4, 0.0, -1.0, wall='white', roof='slate', glass='glass', out=0.8)
for y in (10.0, 21.5):                                                 # the east wing's court side
    K.dormer(12.5, y, ZC + 0.4, 1.0, 1.4, -1.0, 0.0, wall='white', roof='slate', glass='glass', out=0.8)
for x, y in ((-10.0, 4.0), (8.5, 4.0), (16.0, 10.5), (-8.0, 28.0), (6.0, 28.0)):
    K.chimney(x, y, ZC + 3.0, 3.4, w=0.9, role='yellow', cap='white')

# ------------------------------------------------------------------ the court's railing between its piers
for y in (8.9, 13.6, 18.4, 23.1):
    K.box('yellow', -21.2, y - 0.4, -20.4, y + 0.4, -0.2, 3.0)
    K.box('white', -21.35, y - 0.55, -20.25, y + 0.55, 3.0, 3.3)
for y0, y1 in ((9.3, 13.2), (13.9, 18.1), (18.8, 22.7)):
    K.box('stone', -21.0, y0, -20.6, y1, -0.2, 0.5)
    K.box('iron', -20.86, y0, -20.74, y1, 2.0, 2.1)
    K.box('iron', -20.86, y0, -20.74, y1, 1.0, 1.06)
    n = int((y1 - y0) / 0.3)
    for k in range(n + 1):
        y = y0 + (y1 - y0) * k / n
        K.box('iron', -20.84, y - 0.03, -20.76, y + 0.03, 0.5, 2.25 if (k % 3) else 2.5)

# ------------------------------------------------------------------ the parterre: box scrolls, lawn borders, clipped yews, the basin
def loop(name, pts, z):
    tube(name, M['brBox'], [PL.p(x, y, z).to_tuple() for x, y in pts + pts[:1]], 0.24 * S)


def spiral(cx, cy, r0, r1, a0, turns, hx, hy, n=22):
    return [(cx + (r0 + (r1 - r0) * i / n) * math.cos(a0 - 2 * math.pi * turns * i / n) * hx,
             cy + (r0 + (r1 - r0) * i / n) * math.sin(a0 - 2 * math.pi * turns * i / n) * hy) for i in range(n + 1)]


for bi, (xa, ya, xb, yb) in enumerate(BEDS):
    x0, x1 = min(xa, xb), max(xa, xb)
    cx, cy, hx, hy = (x0 + x1) / 2, (ya + yb) / 2, (x1 - x0) / 2 - 1.3, (yb - ya) / 2 - 1.3
    loop(f'bedBorder{bi}', [(cx - hx, cy - hy), (cx + hx, cy - hy), (cx + hx, cy + hy), (cx - hx, cy + hy)], Z0 + 0.12)
    loop(f'bedHeart{bi}', [(cx + 0.16 * hx * math.cos(a), cy + 0.3 * hy * math.sin(a)) for a in (2 * math.pi * k / 18 for k in range(18))], Z0 + 0.12)
    for su in (-1, 1):
        for sv in (-1, 1):
            arm = [(0.2, 0.0), (0.3, 0.3), (0.45, 0.55)] + spiral(0.66, 0.3, 0.3, 0.06, math.pi * 0.6, 1.25, 1.0, 1.0)
            tube(f'bedArm{bi}{su}{sv}', M['brBox'], [PL.p(cx + su * u * hx, cy + sv * v * hy, Z0 + 0.12).to_tuple() for u, v in arm], 0.24 * S)
            tube(f'bedCurl{bi}{su}{sv}', M['brBox'], [PL.p(cx + su * u * hx, cy + sv * v * hy, Z0 + 0.12).to_tuple()
                                                      for u, v in spiral(0.86, 0.74, 0.1, 0.03, math.pi * 1.5, 1.0, 1.0, 1.0, n=14)], 0.18 * S)
    for k, (x, y) in enumerate(((x0 + 0.5, ya + 0.5), (x1 - 0.5, ya + 0.5), (x0 + 0.5, yb - 0.5), (x1 - 0.5, yb - 0.5), (cx, ya + 0.5), (cx, yb - 0.5))):
        lathe(f'yew{bi}{k}', M['brBox'], [(r * S, h * S) for r, h in ((0.0, 0.0), (0.55, 0.0), (0.6, 0.3), (0.45, 1.0), (0.25, 1.7), (0.0, 2.3))],
              PL.p(x, y, Z0 - 0.05), segs=12, smooth=True)
annulus('basin', M['brStone'], BASIN[2] * S, (BASIN[2] - 0.35) * S, PL.p(0, 0, Z0 - 0.1).z, PL.p(0, 0, Z0 + 0.45).z, segs=48, center=PL.xy(BASIN[0], BASIN[1]))
cylinder('basinWater', M['water'], (BASIN[2] - 0.33) * S, 0.42 * S, PL.p(BASIN[0], BASIN[1], Z0 - 0.1), segs=48)
lathe('basinBowl', M['brStone'], [(r * S, h * S) for r, h in ((0.0, 0.0), (0.4, 0.0), (0.25, 0.8), (0.25, 1.1), (0.9, 1.3), (0.95, 1.5), (0.0, 1.5))],
      PL.p(BASIN[0], BASIN[1], Z0 + 0.2), segs=24, smooth=True)

# ------------------------------------------------------------------ trees, people
for k, (x, y, h, r) in enumerate(((-18.5, -13.0, 6.5, 2.0), (-18.5, -18.0, 6.5, 2.0), (-18.5, -23.0, 6.5, 2.0), (18.5, -13.0, 6.5, 2.0),
                                  (18.5, -18.0, 6.5, 2.0), (18.5, -23.0, 6.5, 2.0), (25.0, 12.0, 9.0, 2.6), (25.5, 20.0, 9.0, 2.6),
                                  (-8.0, 35.5, 9.0, 2.4), (6.0, 35.5, 9.5, 2.4), (-24.0, -12.5, 6.5, 2.0), (-24.0, -19.0, 6.0, 1.9),
                                  (-28.5, -8.0, 6.5, 2.0), (24.5, -7.5, 7.0, 2.1), (29.0, 2.0, 7.5, 2.2), (27.5, -12.5, 6.5, 2.0))):
    tree(f'tree{k}', *PL.xy(x, y), h=h * S, r=r * S, mat='leaf' if k % 2 else 'leafDark', z=PL.p(0, 0, Z0).z)
for k, x in enumerate((-31.0, -28.0, -25.0, 25.0, 28.0, 31.0)):        # clipped yews along the cross walk
    for y in (-4.0, -0.4):
        lathe(f'walkYew{k}{y:+.0f}', M['brBox'], [(r * S, h * S) for r, h in ((0.0, 0.0), (0.55, 0.0), (0.6, 0.3), (0.45, 1.0), (0.25, 1.7), (0.0, 2.3))],
              PL.p(x, y, Z0 - 0.05), segs=12, smooth=True)
SPOTS = [(0.8, -8.0, Z0), (-1.0, -20.0, Z0), (6.0, -15.5, Z0), (-8.0, -15.0, Z0), (-6.5, -2.8, Z0), (9.0, -3.0, Z0), (-24.0, 15.0, Z0),
         (-10.0, 16.0, Z0), (4.0, 16.5, Z0), (1.0, -27.0, Z0)]
K.people(SPOTS, PL.people_scale(), seed=1725)
K.build({'yellow': M['brYellow'], 'white': M['brWhite'], 'stone': M['brStone'], 'slate': M['brSlate'], 'glass': M['glass'], 'gold': M['gold'],
         'iron': M['iron']})

# turned so the garden front faces the camera, the court of honour open to it
R = Matrix.Rotation(math.radians(-22.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('bruhl')
