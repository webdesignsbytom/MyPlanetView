# The Wörlitz Garden Realm in the high-quality look (hq.py, parts.py), laid out in metres, drawn smaller and
# closer together than it is. The English park on its lake: Schloss Wörlitz on the far shore, the pale
# Palladian house with its rows of framed windows, its portico of four columns on its steps under the
# pediment, the hipped roof and the belvedere on top; across the water the Gothic House, white with
# its pointed windows, crow-stepped gable and pinnacles, its octagonal turret with battlements. The
# white arched bridge over the canal with its lattice railings; two rowing boats on the lake, white hulls
# with a rower sat low in each and two oars; the shore, the winding gravel paths, clumps of old trees and
# poplars on the lawns, and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P worlitz.py -- worlitz-1024.png 1024 worlitz.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.056, origin=(-1.0, 1.0))
S = PL.S
M['wzWall'] = cavity(material('wzWall', '#eee2c3', 0.8, vary='#e6d9b8', vary_scale=14, bump=0.05, bump_scale=200), 0.03, 0.4)
M['wzWhite'] = cavity(material('wzWhite', '#f6f2e8', 0.7, vary='#eeeadf', vary_scale=14, bump=0.05, bump_scale=200), 0.03, 0.4)
M['wzTrim'] = cavity(material('wzTrim', '#bdb6a6', 0.75, vary='#b3ac9c', vary_scale=14, bump=0.1, bump_scale=200), 0.03, 0.45)
M['wzRoof'] = cavity(banded(material('wzRoof', '#646b72', 0.5, vary='#5c636a', vary_scale=20, bump=0.15, bump_scale=250), 'Z', 0.314 / (0.45 * S), strength=0.3), 0.02, 0.5)
M['wzLake'] = material('wzLake', '#4f8fa0', 0.08, vary='#5a9aa8', vary_scale=6, bump=0.2, bump_scale=40)
M['wzShore'] = material('wzShore', '#b3a68b', 0.9, vary='#a3967c', vary_scale=40, bump=0.5, bump_scale=400)
M['wzLawn'] = material('wzLawn', '#74a24a', 0.9, vary='#83ae56', vary_scale=8, bump=0.4, bump_scale=300)
M['wzLeafLight'] = material('wzLeafLight', '#7fae4f', 0.85, vary='#8cba5a', vary_scale=14, bump=0.3, bump_scale=120)
M['wzPoplar'] = material('wzPoplar', '#4f7f3c', 0.85, vary='#5a8a45', vary_scale=14, bump=0.3, bump_scale=120)
M['wzBoat'] = cavity(material('wzBoat', '#f2efe6', 0.6), 0.02, 0.4)
Z0 = 0.05
LK = (1.0, -4.0, 17.5, 7.0)                         # the lake: its centre and half axes
CANAL = (5.5, 10.5)                                  # the canal running to the front
SCH = (-21.0, 6.0, -3.0, 17.0)                       # Schloss Wörlitz
GH = (8.0, 9.0, 18.0, 16.0)                          # the Gothic House


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def oval(mx, my):
    return ((mx - LK[0]) / LK[2]) ** 2 + ((my - LK[1]) / LK[3]) ** 2


def wet(mx, my):
    f = smooth((1.0 - oval(mx, my)) / 0.15)
    if my < LK[1]:
        d = abs(mx - (CANAL[0] + CANAL[1]) / 2) / ((CANAL[1] - CANAL[0]) / 2)
        f = max(f, smooth((1.0 - d) / 0.35))
    return f


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    w = wet(mx, my)
    if w > 0.04:
        return 2
    e = oval(mx, my)
    if 1.25 < e < 1.42 and not (CANAL[0] - 1.5 < mx < CANAL[1] + 1.5 and my < LK[1]):
        return 1
    if abs(mx + 12.0) < 1.2 and 1.0 < my < SCH[1]:
        return 1
    if abs(mx - 13.0) < 1.1 and 2.0 < my < GH[1]:
        return 1
    return 0


land = ground_tile(lambda x, y: (Z0 - 1.3 * wet(x / S + PL.ox, y / S + PL.oy)) * S, [M['wzLawn'], M['gravel'], M['wzShore']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def cone(role, cx, cy, z0, z1, r, n, phase=0.0):
    bm = K.bm(role)
    base = [bm.verts.new(PL.p(cx + r * math.cos(phase + 2 * math.pi * k / n), cy + r * math.sin(phase + 2 * math.pi * k / n), z0)) for k in range(n)]
    apex = bm.verts.new(PL.p(cx, cy, z1))
    bm.faces.new(list(reversed(base)))
    for k in range(n):
        bm.faces.new((base[k], base[(k + 1) % n], apex))


# ------------------------------------------------------------------ the lake and canal
reach = PL.reach - 0.3
water = [(LK[0] + LK[2] * 1.02 * math.cos(a), LK[1] + LK[3] * 1.02 * math.sin(a)) for a in (2 * math.pi * k / 72 for k in range(72))]
K.solid('water', water, -1.5, -0.45)
cy0 = PL.oy - math.sqrt(reach ** 2 - (CANAL[1] - PL.ox) ** 2)
cy1 = LK[1] - LK[3] * 0.9
K.solid('water', [(CANAL[0] - 0.2, PL.oy - math.sqrt(reach ** 2 - (CANAL[0] - PL.ox) ** 2)), (CANAL[1] + 0.2, cy0), (CANAL[1] + 0.2, cy1), (CANAL[0] - 0.2, cy1)],
        -1.5, -0.47)

# ------------------------------------------------------------------ Schloss Wörlitz
x0, y0, x1, y1 = SCH
K.box('wall', x0, y0, x1, y1, -0.3, 11.0)
K.band('trim', rect(*SCH), -0.3, 0.9, 0.15)
K.string_course('white', rect(*SCH), 5.2, out=0.15, h=0.3)
K.cornice('white', rect(*SCH), 11.0, out=0.55, h=0.7)
K.hip('roof', x0, y0, x1, y1, 11.6, 3.4, over=0.5)
for x in [x0 + 1.5 + 2.5 * k for k in range(8)]:
    if abs(x + 12.0) < 4.5:
        continue
    K.window(x, y0, 1.6, 1.2, 2.4, 0.0, -1.0, frame='white', glass='glass', hood='cornice', depth=0.25)
    K.window(x, y0, 6.4, 1.2, 2.4, 0.0, -1.0, frame='white', glass='glass', depth=0.25)
for y in (8.5, 11.5, 14.5):
    K.window(x0, y, 1.6, 1.2, 2.4, -1.0, 0.0, frame='white', glass='glass', hood='cornice', depth=0.25)
    K.window(x0, y, 6.4, 1.2, 2.4, -1.0, 0.0, frame='white', glass='glass', depth=0.25)
PX0, PX1, PY = -16.4, -7.6, 3.6                     # the portico
for k in range(4):
    K.box('trim', PX0 - 0.8 + 0.25 * k, PY - 1.8 + 0.45 * k, PX1 + 0.8 - 0.25 * k, y0, -0.3, 0.25 * (k + 1))
K.colonnade(PX0 + 0.7, PY + 0.5, PX1 - 0.7, PY + 0.5, 4, 1.0, 8.4, 0.5, M['wzWhite'], M['wzWhite'], name='col')
K.box('white', PX0, PY, PX1, y0, 9.4, 10.6)
K.pediment(PX0, PY, PX1, PY, 10.6, 2.6, out=0.3, role='white', fill='wall')
K.prism_y('roof', PY - 0.2, y0 + 1.0, [(PX0 - 0.3, 10.9), (PX1 + 0.3, 10.9), ((PX0 + PX1) / 2, 13.3)])
K.opening('white', -12.0, y0, 1.0, 1.9, 3.6, 0.0, -1.0, 'round', 0.3)
K.opening('door', -12.0, y0, 1.0, 1.5, 3.3, 0.0, -1.0, 'round', 0.36)
for x in (-14.4, -9.6):
    K.window(x, y0, 6.4, 1.1, 2.2, 0.0, -1.0, frame='white', glass='glass', depth=0.25)
K.box('wall', -13.3, 10.3, -10.7, 12.9, 13.0, 16.0)                               # the belvedere
K.cornice('white', rect(-13.3, 10.3, -10.7, 12.9), 16.0, out=0.25, h=0.35)
for x, y, nx, ny in ((-12.0, 10.3, 0.0, -1.0), (-13.3, 11.6, -1.0, 0.0)):
    K.window(x, y, 13.8, 0.8, 1.5, nx, ny, 'round', frame='white', glass='glass', sill=False, bars=False, depth=0.2)
K.hip('roof', -13.3, 10.3, -10.7, 12.9, 16.3, 1.0, over=0.3)
for x in (-18.0, -6.0):
    K.chimney(x, 11.5, 12.5, 3.0, w=0.8, role='wall', cap='white')

# ------------------------------------------------------------------ the Gothic House
x0, y0, x1, y1 = GH
K.box('white', x0, y0, x1, y1, -0.3, 10.0)
K.band('trim', rect(*GH), -0.3, 0.8, 0.15)
K.string_course('trim', rect(*GH), 5.0, out=0.15, h=0.3)
K.stepped_gable('white', x0, y0, x1, y0, 10.0, 5.5, steps=4, coping='trim')
K.prism_y('roof', y0 + 0.2, y1 + 0.4, [(x0 - 0.3, 9.8), (x0 - 0.3, 10.05), ((x0 + x1) / 2, 15.3), (x1 + 0.3, 10.05), (x1 + 0.3, 9.8), ((x0 + x1) / 2, 15.05)])
K.prism_y('white', y0 + 0.2, y1, [(x0, 9.9), (x1, 9.9), ((x0 + x1) / 2, 15.0)])
for x in (x0 + 2.0, x0 + 4.0, x1 - 4.0, x1 - 2.0):
    K.window(x, y0, 1.4, 1.0, 2.6, 0.0, -1.0, 'pointed', frame='trim', glass='glass', sill=False, depth=0.3)
    K.window(x, y0, 6.0, 1.0, 2.6, 0.0, -1.0, 'pointed', frame='trim', glass='glass', sill=False, depth=0.3)
K.portal((x0 + x1) / 2, y0, 0.0, 1.6, 3.2, 0.0, -1.0, orders=2, shape='pointed', frame='trim', inner='white', door='door')
K.window((x0 + x1) / 2, y0, 6.2, 1.3, 3.0, 0.0, -1.0, 'pointed', frame='trim', glass='glass', sill=False, depth=0.3)
K.window((x0 + x1) / 2, y0, 11.0, 1.0, 2.0, 0.0, -1.0, 'pointed', frame='trim', glass='glass', sill=False, depth=0.5)
for y in (11.0, 14.0):
    for z in (1.4, 6.0):
        K.window(x0, y, z, 1.0, 2.6, -1.0, 0.0, 'pointed', frame='trim', glass='glass', sill=False, depth=0.3)
TT = (x0, y0)
cylinder('turret', M['wzWhite'], 1.7 * S, 13.5 * S, PL.p(*TT, -0.3), segs=8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    K.box('trim', TT[0] + 1.75 * math.cos(a) - 0.3, TT[1] + 1.75 * math.sin(a) - 0.3, TT[0] + 1.75 * math.cos(a) + 0.3, TT[1] + 1.75 * math.sin(a) + 0.3,
          13.2, 14.0)
    if math.sin(a) < 0.2:
        K.window(TT[0] + 1.6 * math.cos(a), TT[1] + 1.6 * math.sin(a), 8.0, 0.5, 1.4, math.cos(a), math.sin(a), 'pointed', frame='trim', glass='shade',
                 sill=False, bars=False, depth=0.3)
cone('roof', TT[0], TT[1], 13.2, 17.5, 1.5, 8, math.pi / 8)
K.blob('trim', TT[0], TT[1], 17.6, 0.25)

# ------------------------------------------------------------------ the white bridge over the canal
BY0, BY1, BX0, BX1, RISE = -17.8, -15.8, 3.6, 12.4, 1.8
n = 12


def deck_z(x):
    return 0.15 + RISE * math.sin(math.pi * (x - BX0) / (BX1 - BX0))


bm = K.bm('white')
for k in range(n):
    xa, xb = BX0 + (BX1 - BX0) * k / n, BX0 + (BX1 - BX0) * (k + 1) / n
    add_prism(bm, [bm.verts.new(PL.p(xa, y, z)) for y, z in ((BY0, deck_z(xa) - 0.35), (BY1, deck_z(xa) - 0.35), (BY1, deck_z(xa)), (BY0, deck_z(xa)))],
              [bm.verts.new(PL.p(xb, y, z)) for y, z in ((BY0, deck_z(xb) - 0.35), (BY1, deck_z(xb) - 0.35), (BY1, deck_z(xb)), (BY0, deck_z(xb)))])
for k, y in enumerate((BY0 + 0.08, BY1 - 0.08)):
    tube(f'bridgeRail{k}', M['wzWhite'], [PL.p(BX0 + (BX1 - BX0) * j / 24, y, deck_z(BX0 + (BX1 - BX0) * j / 24) + 1.0).to_tuple() for j in range(25)], 0.07 * S)
    for j in range(13):
        x = BX0 + (BX1 - BX0) * j / 12
        K.box('white', x - 0.07, y - 0.07, x + 0.07, y + 0.07, deck_z(x) - 0.1, deck_z(x) + 1.0)
        if j < 12:
            xn = BX0 + (BX1 - BX0) * (j + 1) / 12
            bar(f'lattice{k}{j}a', M['wzWhite'], PL.p(x, y, deck_z(x) + 0.05), PL.p(xn, y, deck_z(xn) + 0.95), 0.05 * S)
            bar(f'lattice{k}{j}b', M['wzWhite'], PL.p(x, y, deck_z(x) + 0.95), PL.p(xn, y, deck_z(xn) + 0.05), 0.05 * S)
for x in (BX0 - 0.6, BX1 + 0.6):
    K.box('trim', x - 0.9, BY0 - 0.4, x + 0.9, BY1 + 0.4, -1.0, 0.25)


# ------------------------------------------------------------------ boats, tree clumps, poplars, people
def boat(x, y, ang, length=5.0, width=1.7):
    """A rowing boat: a white hull shell open at the top, its bow pointed and its stern a transom, the
    gunwale rising to the bow, a wood floor, thwarts and gunwale cap, and two oars dipping in the water."""
    ca, sa = math.cos(ang), math.sin(ang)

    def at(u, v):
        return x + u * ca - v * sa, y + u * sa + v * ca

    def half(s):
        return width / 2 * ((1.0 - s ** 1.8) if s > 0 else (1.0 - 0.45 * s ** 4))

    def gunwale(s):
        return 0.2 + 0.25 * max(0.0, s) ** 2 + 0.06 * min(0.0, s) ** 2

    n_s = 12
    ring = [(-1.0 + 2.0 * i / n_s, 1) for i in range(n_s + 1)] + [(-1.0 + 2.0 * i / n_s, -1) for i in range(n_s - 1, 0, -1)]

    def verts(bm, su, sv, z_of):
        return [bm.verts.new(PL.p(*at(s * length / 2 * su, side * half(s) * sv), z_of(s))) for s, side in ring]
    bm = K.bm('boat')
    rim_o = verts(bm, 1.0, 1.0, gunwale)
    rim_i = verts(bm, 0.93, 0.86, gunwale)
    floor = verts(bm, 0.86, 0.7, lambda s: -0.25 + 0.08 * s * s)       # the floor and keel rock up to the ends
    keel = verts(bm, 0.8, 0.5, lambda s: -0.7 + 0.2 * s * s)
    n = len(ring)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((rim_o[i], rim_o[j], rim_i[j], rim_i[i]))
        bm.faces.new((keel[i], keel[j], rim_o[j], rim_o[i]))
        bm.faces.new((rim_i[i], rim_i[j], floor[j], floor[i]))
    bm.faces.new(floor[::-1])
    bm.faces.new(keel)
    wood = K.bm('wood')
    low_o, low_i = verts(wood, 1.01, 1.01, gunwale), verts(wood, 0.93, 0.86, gunwale)
    cap_o = verts(wood, 1.01, 1.01, lambda s: gunwale(s) + 0.07)
    cap_i = verts(wood, 0.93, 0.86, lambda s: gunwale(s) + 0.07)
    for i in range(n):
        j = (i + 1) % n
        wood.faces.new((cap_o[i], cap_o[j], cap_i[j], cap_i[i]))
        wood.faces.new((low_o[i], low_o[j], cap_o[j], cap_o[i]))
        wood.faces.new((cap_i[i], cap_i[j], low_i[j], low_i[i]))
        wood.faces.new((low_i[i], low_i[j], low_o[j], low_o[i]))
    K.solid('wood', [at(s * length / 2 * 0.84, side * half(s) * 0.68) for s, side in ring], -0.27, -0.2)
    for s0, s1 in ((0.3, 0.42), (-0.78, -0.6)):
        K.solid('wood', [at(s0 * length / 2, -half(s0) * 0.9), at(s1 * length / 2, -half(s1) * 0.9), at(s1 * length / 2, half(s1) * 0.9),
                         at(s0 * length / 2, half(s0) * 0.9)], -0.02, 0.06)
    for side in (-1, 1):
        lock = half(0.08) * side
        bar(f'oar{x:.0f}{side}', M['wood'], PL.p(*at(0.05 * length / 2 + 0.25, lock - side * 0.6), gunwale(0.08) + 0.4),
            PL.p(*at(-1.3, lock + side * 2.6), -0.38), 0.11 * S)
        K.solid('wood', [at(-1.1, lock + side * 2.1), at(-1.5, lock + side * 2.15), at(-1.55, lock + side * 3.0), at(-1.15, lock + side * 2.95)],
                -0.48, -0.4)


BOATS = ((-3.0, -5.5, -1.1), (6.0, -2.0, 0.45))
for x, y, a in BOATS:
    boat(x, y, a)
rnd = random.Random(1769)
CLUMPS = ((-15.0, -15.0, 4, 3.2), (15.0, -12.5, 3, 2.6), (20.0, 2.5, 3, 2.6), (0.0, 16.5, 4, 3.4), (-6.0, 20.0, 2, 2.8))
for c, (cx, cy, n_t, spread) in enumerate(CLUMPS):
    for k in range(n_t):
        a = 2 * math.pi * k / n_t + rnd.uniform(-0.4, 0.4)
        x, y = cx + spread * 0.6 * math.cos(a), cy + spread * 0.6 * math.sin(a)
        tree(f'tree{c}_{k}', *PL.xy(x, y), h=rnd.uniform(7.5, 10.0) * S, r=rnd.uniform(2.3, 3.0) * S, mat=('leaf', 'leafDark', 'wzLeafLight')[(c + k) % 3],
             z=PL.p(0, 0, Z0).z)
for k, (x, y) in enumerate(((-2.0, 9.5), (4.0, 12.0), (-22.5, 12.0))):
    cylinder(f'poplarTrunk{k}', M['trunk'], 0.2 * S, 2.0 * S, PL.p(x, y, Z0), segs=8)
    K.blob('poplar', x, y, Z0 + 7.0, 1.3, 4.2)
SPOTS = [(-12.0, 1.8, Z0), (-10.5, 0.8, Z0), (13.0, 4.0, Z0), (-2.0, -12.5, Z0), (2.0, -14.5, Z0), (8.0, -16.8, deck_z(8.0)), (15.0, 2.5, Z0)]
SPOTS += [(b[0] - 0.4 * math.cos(b[2]), b[1] - 0.4 * math.sin(b[2]), -1.5) for b in BOATS]   # the rowers, sat low in the hulls
K.people(SPOTS, PL.people_scale(), seed=1769)
K.build({'wall': M['wzWall'], 'white': M['wzWhite'], 'trim': M['wzTrim'], 'roof': M['wzRoof'], 'water': M['wzLake'], 'shade': M['shadow'],
         'door': M['door'], 'glass': M['glass'], 'boat': M['wzBoat'], 'wood': M['wood'], 'poplar': M['wzPoplar']})

# turned so the Schloss's portico and the Gothic House's gable face the camera across the lake
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('worlitz')
