# As-Salt, Jordan, in the high-quality look (hq.py, parts.py), laid out in metres: the old merchant town's
# houses of honey-yellow limestone on the terraces of its hillside, a few of them standing for the town. In
# the middle the Abu Jaber mansion on its terrace above the street: three storeys of coursed ashlar with
# quoined corners, string courses and a cornice, its parapet round the flat roof; its tall round-arched
# windows framed in paler stone with green shutters folded back; the projecting middle bay with the arched
# door up its steps, the balcony on brackets with its balustrade and three arched windows, and the loggia
# of three arches under the raised parapet. Round it, flat-roofed houses on the terraces above, one with a
# dome, the mosque's minaret with its balcony and cap, a shop on the street; the stone retaining walls of
# the terraces, the stairs climbing them, lamps on the street, olive trees, cypresses and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P as-salt.py -- as-salt-1024.png 1024 as-salt.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.052, origin=(0.0, 4.0))
S = PL.S
M['asStone'] = cavity(ashlar('asStone', '#d8b679', '#f2e8d4', '#cfae72', 1.5, 0.55, S), 0.03, 0.45)
M['asTrim'] = cavity(material('asTrim', '#eddcb2', 0.8, vary='#e3cfa2', vary_scale=14, bump=0.2, bump_scale=200), 0.02, 0.4)
M['asShutter'] = material('asShutter', '#5d8582', 0.7, vary='#55797a', vary_scale=40)
M['asDome'] = cavity(material('asDome', '#e6d3a6', 0.85, vary='#dcc898', vary_scale=10, bump=0.2, bump_scale=150), 0.02, 0.4)
M['asCap'] = material('asCap', '#98a39a', 0.5, vary='#8d988f', vary_scale=20)
M['asPave'] = material('asPave', '#d9cdb3', 0.9, vary='#cdc0a5', vary_scale=14, bump=0.4, bump_scale=400)
M['asGrass'] = material('asGrass', '#b7af72', 0.95, vary='#a49c60', vary_scale=8, bump=0.4, bump_scale=300)
M['asBank'] = material('asBank', '#c2a978', 0.95, vary='#b39a6a', vary_scale=12, bump=0.6, bump_scale=400)
M['asOlive'] = material('asOlive', '#8b9a6c', 0.85, vary='#7d8c60', vary_scale=12, bump=0.3, bump_scale=110)
M['asOliveDark'] = material('asOliveDark', '#74855a', 0.85, vary='#6a7a51', vary_scale=12, bump=0.3, bump_scale=110)
Z0 = 0.05
LV = [0.0, 1.2, 4.8, 8.2]                    # the street and the three terraces above it


def y1(x):
    return -9.0


def y2(x):
    return 10.0 + 0.12 * x


def y3(x):
    return 19.0 - 0.1 * x


STEPS = [(y1, LV[1] - LV[0]), (y2, LV[2] - LV[1]), (y3, LV[3] - LV[2])]


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def gh(px, py):
    """The ground's height in metres: the street, then each terrace a step up behind its retaining wall's
    line; brought down at the rim."""
    g = sum(d * ease((py - f(px) + 0.55) / 0.45) for f, d in STEPS)
    return g * ease((PL.reach - 0.6 - PL.r(px, py)) / 3.5)


def height(x, y):
    return (Z0 + gh(x / S + PL.ox, y / S + PL.oy)) * S


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if nz < 0.7:
        return 2
    if my < y1(mx) - 0.5 or (my < y2(mx) - 0.6 and abs(mx) < 12.5):
        return 1
    return 0


land = ground_tile(height, [M['asGrass'], M['asPave'], M['asBank']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect_floor(x0, y0, x1, y1):
    return min(gh(x0 + (x1 - x0) * i / 4, y0 + (y1 - y0) * j / 4) for i in range(5) for j in range(5)) - 0.6


def wall_line(f, x0, x1, lo, hi, gaps=()):
    """A terrace's retaining wall along y = f(x), its face on the lower side, its coping, broken at gaps."""
    xs = [x0] + [v for g in gaps for v in g] + [x1]
    for a, b in zip(xs[::2], xs[1::2]):
        ya, yb = f(a), f(b)
        cx, cy = (a + b) / 2, (ya + yb) / 2 - 0.33
        L, ang = math.hypot(b - a, yb - ya), math.atan2(yb - ya, b - a)
        K.turned_box('wall', cx, cy, L, 0.66, lo, hi, ang)
        K.turned_box('trim', cx, cy, L + 0.04, 0.8, hi, hi + 0.15, ang)


def win(x, y, nx, ny, z, w, h, shutters=True, depth=0.3):
    """A tall round-arched window: its dark opening, its frame and sill of paler stone, its shutters folded
    back against the wall."""
    K.opening('shade', x, y, z, w, h, nx, ny, 'round', depth)
    K.relief('trim', x, y, nx, ny, -0.05, 0.12, [(u, z + v) for u, v in Kit.arch_band(w + 0.36, h + 0.2, w, h, 'round')])
    K.relief('trim', x, y, nx, ny, -0.05, 0.16, [(-w / 2 - 0.25, z - 0.2), (w / 2 + 0.25, z - 0.2), (w / 2 + 0.25, z), (-w / 2 - 0.25, z)])
    if shutters:
        for s in (-1.0, 1.0):
            K.relief('shutter', x - ny * s * (w / 2 + 0.5), y + nx * s * (w / 2 + 0.5), nx, ny, 0.0, 0.08,
                     [(-0.26, z), (0.26, z), (0.26, z + h * 0.72), (-0.26, z + h * 0.72)])


def quoins(x, y, sx, sy, z0, z1):
    """Quoin blocks up a corner, long and short in turn on its two faces (sx, sy: the way each face runs
    back from the corner)."""
    n = int((z1 - z0) / 0.7)
    for k in range(n):
        a, b = (0.75, 0.4) if k % 2 == 0 else (0.4, 0.75)
        za, zb = z0 + (z1 - z0) * k / n + 0.03, z0 + (z1 - z0) * (k + 1) / n - 0.03
        K.box('trim', x - 0.07 * sx, y - 0.07 * sy, x + a * sx, y + 0.3 * sy, za, zb)
        K.box('trim', x - 0.07 * sx, y - 0.07 * sy, x + 0.3 * sx, y + b * sy, za, zb)


def parapet(outline, top, h=0.85):
    K.band('wall', outline, top, top + h, -0.3)
    K.band('trim', offset_outline(outline, -0.35), top + h, top + h + 0.14, 0.42)


def house(x0, y0, x1, y1, floors, door_x, seed, dome=None):
    """A flat-roofed house of the town: ashlar, string courses, cornice and parapet, round-arched windows on
    its two faces to the camera, an arched door; perhaps a dome on its roof."""
    r_ = random.Random(seed)
    z = gh((x0 + x1) / 2, (y0 + y1) / 2)
    top = z + 3.8 * floors
    outline = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('wall', x0, y0, x1, y1, rect_floor(x0, y0, x1, y1), top)
    K.band('trim', outline, z - 0.3, z + 0.35, 0.08)
    for f in range(1, floors):
        K.band('trim', outline, z + 3.8 * f - 0.1, z + 3.8 * f + 0.1, 0.1)
    K.band('trim', outline, top - 0.35, top, 0.25)
    parapet(outline, top)
    quoins(x0, y0, 1.0, 1.0, z + 0.35, top - 0.35)
    nf = max(1, int((x1 - x0) / 2.8))
    ns = max(1, int((y1 - y0) / 2.8))
    for f in range(floors):
        zf = z + 3.8 * f + 0.75
        for i in range(nf):
            x = x0 + (x1 - x0) * (i + 0.5) / nf
            if f == 0 and abs(x - door_x) < 1.4:
                continue
            win(x, y0, 0.0, -1.0, zf, 1.0, 2.3, shutters=r_.random() < 0.7)
        for i in range(ns):
            win(x0, y0 + (y1 - y0) * (i + 0.5) / ns, -1.0, 0.0, zf, 1.0, 2.3, shutters=r_.random() < 0.7)
    K.opening('shade', door_x, y0, z + 0.02, 1.4, 2.6, 0.0, -1.0, 'round', 0.3)
    K.opening('door', door_x, y0, z + 0.02, 1.3, 1.9, 0.0, -1.0, 'rect', 0.34)
    K.relief('trim', door_x, y0, 0.0, -1.0, -0.05, 0.12, [(u, z + 0.02 + v) for u, v in Kit.arch_band(1.8, 2.8, 1.4, 2.6, 'round')])
    if dome:
        cx, cy, r = dome
        cylinder(f'drum{seed}', M['asDome'], r * S, 0.9 * S, PL.p(cx, cy, top - 0.1), segs=40)
        lathe(f'dome{seed}', M['asDome'], [(0.0, 0.0)] + [(r * S * math.cos(0.5 * math.pi * k / 12), r * S * math.sin(0.5 * math.pi * k / 12)) for k in range(13)],
              PL.p(cx, cy, top + 0.8), segs=40, smooth=True)
        cylinder(f'finial{seed}', M['asTrim'], 0.12 * S, 0.7 * S, PL.p(cx, cy, top + 0.75 + r), segs=12)


# ------------------------------------------------------------------ the terraces' retaining walls, the stairs up them
wall_line(y1, -17.0, 17.0, -0.6, LV[1] + 0.65, gaps=[(-2.1, 2.1)])
wall_line(y2, -20.0, 20.0, LV[1] - 0.6, LV[2] + 0.6, gaps=[(-14.7, -12.3)])
wall_line(y3, -15.0, 15.0, LV[2] - 0.6, LV[3] + 0.6)
for k in range(4):                                                      # up from the street to the mansion's court
    y = -12.6 + 0.9 * k
    K.box('trim', -2.0, y, 2.0, -8.9, -0.3, 0.3 * (k + 1))
for x0 in (-2.45, 2.0):
    K.prism_x('wall', x0, x0 + 0.45, [(-12.7, -0.3), (-9.0, -0.3), (-9.0, LV[1] + 0.8), (-12.7, 0.55)])
SY0, SY1 = 0.4, y2(-13.5) - 0.1                                        # up from the mansion's court to the next terrace
for k in range(12):
    y = SY0 + (SY1 - SY0) * k / 12
    K.box('trim', -14.3, y, -12.7, SY1 + 0.3, LV[1] - 0.3, LV[1] + 0.3 * (k + 1))
for x0 in (-14.7, -12.7):
    K.prism_x('wall', x0, x0 + 0.4, [(SY0 - 0.2, LV[1] - 0.3), (SY1 + 0.3, LV[1] - 0.3), (SY1 + 0.3, LV[2] + 0.9), (SY0 - 0.2, LV[1] + 0.9)])

# ------------------------------------------------------------------ the Abu Jaber mansion
MX0, MY0, MX1, MY1 = -11.0, -6.0, 11.0, 8.0
Z = LV[1]
F = [Z, Z + 4.4, Z + 8.6, Z + 12.6]
BODY = [(MX0, MY0), (MX1, MY0), (MX1, MY1), (MX0, MY1)]
BY = MY0 - 0.6                                                          # the middle bay's face
BAY = [(-4.0, BY), (4.0, BY), (4.0, MY0 + 0.1), (-4.0, MY0 + 0.1)]
K.box('wall', MX0, MY0, MX1, MY1, Z - 0.6, F[3])
K.box('wall', -4.0, BY, 4.0, MY0 + 0.1, Z - 0.6, F[3] + 0.5)
for outline in (BODY, BAY):
    K.band('trim', outline, Z - 0.3, Z + 0.45, 0.1)
    for f in F[1:3]:
        K.band('trim', outline, f - 0.12, f + 0.12, 0.12)
K.band('trim', BODY, F[3] - 0.45, F[3], 0.3)
K.band('trim', BAY, F[3] + 0.05, F[3] + 0.5, 0.3)
parapet(BODY, F[3])
K.box('wall', -4.0, BY, 4.0, BY + 0.35, F[3] + 0.5, F[3] + 1.4)       # the bay's raised parapet, its middle panel higher
K.box('wall', -1.6, BY, 1.6, BY + 0.35, F[3] + 1.4, F[3] + 2.2)
K.box('trim', -4.1, BY - 0.08, 4.1, BY + 0.43, F[3] + 1.4, F[3] + 1.55)
K.box('trim', -1.7, BY - 0.08, 1.7, BY + 0.43, F[3] + 2.2, F[3] + 2.35)
K.relief('trim', 0.0, BY, 0.0, -1.0, 0.0, 0.08, [(-1.1, F[3] + 1.5), (1.1, F[3] + 1.5), (1.1, F[3] + 2.05), (-1.1, F[3] + 2.05)])
for x, sx in ((MX0, 1.0), (MX1, -1.0)):
    quoins(x, MY0, sx, 1.0, Z + 0.45, F[3] - 0.45)
for x, sx in ((-4.0, 1.0), (4.0, -1.0)):
    quoins(x, BY, sx, 1.0, Z + 0.45, F[3] + 0.05)
for x in (-9.0, -6.3, 6.3, 9.0):                                        # the side bays' windows, three floors
    win(x, MY0, 0.0, -1.0, Z + 0.75, 1.1, 2.4)
    win(x, MY0, 0.0, -1.0, F[1] + 0.6, 1.1, 2.7)
    win(x, MY0, 0.0, -1.0, F[2] + 0.6, 1.1, 2.7)
for y in (-2.8, 1.0, 4.8):                                              # and the west face's
    for z in (Z + 0.75, F[1] + 0.6, F[2] + 0.6):
        win(MX0, y, -1.0, 0.0, z, 1.0, 2.5)
K.opening('shade', 0.0, BY, Z + 0.05, 2.0, 3.3, 0.0, -1.0, 'round', 0.3)  # the door, its steps
K.opening('door', 0.0, BY, Z + 0.05, 1.8, 2.45, 0.0, -1.0, 'rect', 0.34)
K.relief('trim', 0.0, BY, 0.0, -1.0, -0.05, 0.15, [(u, Z + 0.05 + v) for u, v in Kit.arch_band(2.6, 3.6, 2.0, 3.3, 'round')])
K.box('trim', -1.7, BY - 1.0, 1.7, BY, Z - 0.3, Z + 0.15)
for x in (-2.6, 2.6):
    win(x, BY, 0.0, -1.0, Z + 0.75, 0.9, 2.2, shutters=False)
for x in (-2.4, 0.0, 2.4):                                              # the balcony's three windows
    win(x, BY, 0.0, -1.0, F[1] + 0.55, 1.2, 2.9, shutters=False)
K.box('trim', -3.9, BY - 1.1, 3.9, BY, F[1] + 0.3, F[1] + 0.52)
for x in (-3.4, -1.2, 1.2, 3.4):
    K.side_prism('trim', x, BY, 0.0, -1.0, 0.3, [(0.0, F[1] - 0.5), (0.0, F[1] + 0.3), (1.0, F[1] + 0.3)])
BAL = [(-3.8, BY - 0.05), (-3.8, BY - 1.0), (3.8, BY - 1.0), (3.8, BY - 0.05)]
for (ax, ay), (bx, by) in zip(BAL, BAL[1:]):
    n = int(math.hypot(bx - ax, by - ay) / 0.32)
    for i in range(n + 1):
        x, y = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
        K.box('trim', x - 0.06, y - 0.06, x + 0.06, y + 0.06, F[1] + 0.52, F[1] + 1.4)
    K.box('trim', min(ax, bx) - 0.1, min(ay, by) - 0.1, max(ax, bx) + 0.1, max(ay, by) + 0.1, F[1] + 1.4, F[1] + 1.52)
for x in (-2.5, 0.0, 2.5):                                              # the loggia's three arches, their balustrades
    K.opening('shade', x, BY, F[2] + 0.4, 1.7, 3.1, 0.0, -1.0, 'round', 0.6)
    K.relief('trim', x, BY, 0.0, -1.0, -0.05, 0.14, [(u, F[2] + 0.4 + v) for u, v in Kit.arch_band(2.1, 3.3, 1.7, 3.1, 'round')])
    for i in range(6):
        u = x - 0.75 + 1.5 * i / 5
        K.box('trim', u - 0.05, BY - 0.36, u + 0.05, BY - 0.26, F[2] + 0.4, F[2] + 1.25)
    K.box('trim', x - 0.9, BY - 0.4, x + 0.9, BY - 0.22, F[2] + 1.25, F[2] + 1.36)
K.box('wall', 5.0, 4.5, 8.5, 7.5, F[3] - 0.2, F[3] + 2.4)               # the stair's hut on the roof
K.band('trim', [(5.0, 4.5), (8.5, 4.5), (8.5, 7.5), (5.0, 7.5)], F[3] + 2.3, F[3] + 2.5, 0.12)
K.opening('door', 6.75, 4.5, F[3], 0.9, 1.9, 0.0, -1.0, 'rect', 0.2)
LAN = [(-3.5, -2.0), (3.5, -2.0), (3.5, 4.0), (-3.5, 4.0)]               # the raised lantern over the middle hall
K.box('wall', -3.5, -2.0, 3.5, 4.0, F[3] - 0.2, F[3] + 2.6)
K.band('trim', LAN, F[3] + 2.4, F[3] + 2.7, 0.18)
parapet(LAN, F[3] + 2.6, 0.5)
for x in (-2.2, 0.0, 2.2):
    win(x, -2.0, 0.0, -1.0, F[3] + 0.5, 0.75, 1.5, shutters=False)
for y in (-0.5, 2.5):
    win(-3.5, y, -1.0, 0.0, F[3] + 0.5, 0.75, 1.5, shutters=False)
for x, y in ((-8.0, 5.5), (-6.2, 5.5)):
    cylinder(f'tank{x:.0f}', M['asTrim'], 0.6 * S, 1.2 * S, PL.p(x, y, F[3]), segs=20)

# ------------------------------------------------------------------ the houses round it, the shop on the street, the minaret
house(-20.0, 11.0, -11.0, 17.0, 2, -15.5, 3)
house(12.0, 13.0, 20.0, 17.5, 2, 16.0, 4)
house(-7.0, 20.5, 3.0, 26.0, 2, -2.0, 5, dome=(-2.0, 23.2, 2.2))
house(5.0, 19.5, 11.0, 24.0, 1, 8.0, 6)
house(-22.0, -11.5, -16.5, -6.5, 2, -19.0, 7)
mx, my = 14.5, 21.0
mg = gh(mx, my)
K.box('wall', mx - 1.5, my - 1.5, mx + 1.5, my + 1.5, mg - 0.6, mg + 4.0)
K.band('trim', [(mx - 1.5, my - 1.5), (mx + 1.5, my - 1.5), (mx + 1.5, my + 1.5), (mx - 1.5, my + 1.5)], mg + 3.8, mg + 4.1, 0.15)
cylinder('minaretShaft', M['asStone'], 1.2 * S, 8.6 * S, PL.p(mx, my, mg + 4.0), segs=8)
cylinder('minaretBalcony', M['asTrim'], 1.75 * S, 0.35 * S, PL.p(mx, my, mg + 12.5), segs=8)
annulus('minaretRail', M['asTrim'], 1.75 * S, 1.55 * S, PL.p(0, 0, mg + 12.85).z, PL.p(0, 0, mg + 13.65).z, segs=8, center=PL.xy(mx, my))
cylinder('minaretTop', M['asStone'], 0.85 * S, 2.3 * S, PL.p(mx, my, mg + 12.85), segs=8)
cylinder('minaretCap', M['asCap'], 1.0 * S, 2.2 * S, PL.p(mx, my, mg + 15.15), segs=8, r2=0.03 * S)
cylinder('minaretFinial', M['gold'], 0.06 * S, 1.0 * S, PL.p(mx, my, mg + 17.2), segs=8)
for k in range(4):
    a = -0.5 * math.pi + 2 * math.pi * k / 8
    K.opening('shade', mx + 1.13 * math.cos(a), my + 1.13 * math.sin(a), mg + 8.0, 0.35, 1.3, math.cos(a), math.sin(a), 'round', 0.25)


# ------------------------------------------------------------------ lamps, olive trees, cypresses, people
def olive(name, x, y, h, spread, seed):
    r = random.Random(seed)
    g = gh(x, y)
    bend = PL.p(x + r.uniform(-0.4, 0.4), y + r.uniform(-0.4, 0.4), Z0 + g + h * 0.25)
    fork = PL.p(x + r.uniform(-0.3, 0.3), y + r.uniform(-0.3, 0.3), Z0 + g + h * 0.42)
    tube(name + 'Trunk', M['trunk'], [PL.p(x, y, Z0 + g - 0.3).to_tuple(), bend.to_tuple(), fork.to_tuple()], 0.26 * S)
    crowns = [bmesh.new(), bmesh.new()]
    for j in range(5):
        a = 2 * math.pi * j / 5 + r.uniform(-0.3, 0.3)
        ex, ey, ez = x + math.cos(a) * spread * 0.45, y + math.sin(a) * spread * 0.45, Z0 + g + h * r.uniform(0.6, 0.72)
        tube(f'{name}Branch{j}', M['trunk'], [fork.to_tuple(), PL.p(ex, ey, ez - 0.3).to_tuple()], 0.1 * S)
        for i in range(2):
            q = PL.p(ex + r.uniform(-0.5, 0.5), ey + r.uniform(-0.5, 0.5), ez + r.uniform(-0.2, 0.6))
            bmesh.ops.create_icosphere(crowns[(i + j) % 2], subdivisions=2, radius=spread * r.uniform(0.28, 0.36) * S, matrix=Matrix.Translation(q))
    q = PL.p(x, y, Z0 + g + h * 0.88)
    bmesh.ops.create_icosphere(crowns[0], subdivisions=2, radius=spread * 0.4 * S, matrix=Matrix.Translation(q))
    finish(name + 'Leaf', crowns[0], M['asOlive'], smooth_all=True)
    finish(name + 'LeafDark', crowns[1], M['asOliveDark'], smooth_all=True)


for x, y in ((-6.0, -14.0), (6.0, -14.0)):
    K.box('iron', x - 0.07, y - 0.07, x + 0.07, y + 0.07, -0.1, 3.4)
    K.box('iron', x - 0.22, y - 0.22, x + 0.22, y + 0.22, 3.4, 3.5)
    K.box('lamp', x - 0.17, y - 0.17, x + 0.17, y + 0.17, 3.5, 3.95)
    K.box('iron', x - 0.25, y - 0.25, x + 0.25, y + 0.25, 3.95, 4.05)
for k, (x, y, h, sp) in enumerate(((14.5, -4.0, 4.5, 3.0), (16.0, 4.5, 4.2, 2.8), (10.0, -16.0, 4.5, 3.0), (-16.0, 2.0, 4.0, 2.6), (19.0, 9.5, 4.0, 2.6))):
    olive(f'olive{k}', x, y, h, sp, 1890 + k)
for k, (x, y, h) in enumerate(((-12.0, -15.5, 8.5), (-9.5, 18.5, 8.0), (21.5, 2.0, 8.5), (-22.0, 7.0, 8.0))):
    p = PL.p(x, y, Z0 + gh(x, y) - 0.2)
    cypress(f'cypress{k}', p.x, p.y, h * S, 0.7 * S, z=p.z)
SPOTS = [(-3.0, -16.0), (3.5, -18.5), (1.0, -11.5), (-1.2, -10.0), (-4.0, -8.0), (7.0, -7.5), (-13.5, 4.0), (-14.0, 10.0), (14.0, 11.0), (-9.0, -12.0)]


def stand(x, y):
    """The height a person stands at: on a step of the front stair, else on the ground."""
    if abs(x) < 2.0 and -12.6 < y < -9.0:
        return 0.3 * (int((y + 12.6) / 0.9) + 1)
    return gh(x, y)


K.people([(x, y, Z0 + stand(x, y)) for x, y in SPOTS], PL.people_scale() * 0.95, seed=1890)
K.build({'wall': M['asStone'], 'trim': M['asTrim'], 'shade': M['shadow'], 'shutter': M['asShutter'], 'door': M['door'], 'iron': M['iron'],
         'lamp': M['gold']})

# turned so the mansion's front faces the camera
R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('as-salt')
