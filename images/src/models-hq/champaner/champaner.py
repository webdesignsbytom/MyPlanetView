# The Jama Masjid of Champaner (Champaner-Pavagadh), in the high-quality look (hq.py, parts.py), laid
# out in metres: Sultan Mahmud Begada's mosque of 1513 in yellow sandstone on its plinth. The prayer
# hall's front of five pointed arches: the great central arch in its tall frame between the two slender
# minarets, their bases carved in bands and niches as a temple's are and their shafts with three carved
# balconies, two smaller arches on each side, the carved eave on its brackets and the parapet over it,
# pillars in the shade behind the arches. On the roof the raised central bay with its pierced windows
# and great dome, two domes on drums over the side bays and eight small ones, eleven in all; on the
# side walls the carved oriel windows on their brackets. Before it the paved court with its tank, the
# pillared cloisters round it behind blank walls with pierced windows, and the domed east porch with
# its steps. Dry grass round about, a path to the steps, trees behind, visitors.
# Run: blender -b --factory-startup -P champaner.py -- champaner-1024.png 1024 champaner.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1513)
PL = Plan(0.048, origin=(0.0, -4.0))
S = PL.S
Z0 = 1.2                                          # the plinth's top

M['chStone'] = ashlar('chStone', '#d9b57d', '#e9e1d3', '#d0ab73', 2.4, 1.0, S)
M['chTrim'] = cavity(material('chTrim', '#e3c792', 0.75, vary='#d7b780', vary_scale=10, bump=0.25, bump_scale=90), 0.03, 0.55)
M['chDome'] = cavity(material('chDome', '#d6b077', 0.8, vary='#c8a268', vary_scale=8, bump=0.2, bump_scale=60), 0.03, 0.6)
M['chShade'] = material('chShade', '#3d2f22', 0.9)
M['chInner'] = material('chInner', '#80664b', 0.9)
M['chPave'] = ashlar('chPave', '#dcc69e', '#ebe3d6', '#d3bd94', 1.6, 1.6, S)
for nd in M['chStone'].node_tree.nodes:               # the joints only just pressed in
    if nd.bl_idname == 'ShaderNodeBump':
        nd.inputs['Strength'].default_value = 0.3
M['chWater'] = material('chWater', '#5b8a8c', 0.08)
M['chGrass'] = material('chGrass', '#98a25a', 0.9, vary='#a9b067', vary_scale=12, bump=0.35, bump_scale=200)
M['chPath'] = material('chPath', '#cfb68d', 0.95, vary='#c2a87e', vary_scale=40, bump=0.3, bump_scale=300)
M['chLeafA'] = material('chLeafA', '#4a7a35', 0.8, vary='#5a8a42', vary_scale=16, bump=0.5, bump_scale=200)
M['chLeafB'] = material('chLeafB', '#5e8c3c', 0.8, vary='#6d9a47', vary_scale=16, bump=0.5, bump_scale=200)


# ------------------------------------------------------------------ the ground: dry grass, the path to the steps
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def ground_h(X, Y):
    return 0.06 * math.sin(X / 3.1 + 0.4) * math.sin(Y / 3.7 + 1.1)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    return 1 if abs(X) < 2.6 and Y < -28.5 else 0


land = ground_tile(lambda x, y: ground_h(*plan_of(x, y)) * S, [M['chGrass'], M['chPath']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ arches
def pointed(w, h, n=7):
    """A pointed arch's curve from its right springing over the apex to its left: two arcs of radius 0.8 w."""
    R = 0.8 * w
    amax = math.acos((R - w / 2) / R)
    hs = h - R * math.sin(amax)
    right = [(w / 2 - R + R * math.cos(amax * k / n), hs + R * math.sin(amax * k / n)) for k in range(n)]
    return right + [(0.0, h)] + [(-u, z) for u, z in reversed(right)]


def spandrel(w, h, top):
    """The wall over an arch, from its springing up to top, as (u, z) points."""
    arc = pointed(w, h)
    hs = arc[0][1]
    return [(w / 2, hs), (w / 2, top), (-w / 2, top), (-w / 2, hs)] + list(reversed(arc))[1:-1]


def arch_ring(w, h, b):
    """The moulding round an arch, b wide, down to its feet."""
    return [(w / 2 + b, 0.0)] + pointed(w + 2 * b, h + b) + [(-w / 2 - b, 0.0), (-w / 2, 0.0)] + list(reversed(pointed(w, h))) + [(w / 2, 0.0)]


def arch_wall(x, y0, y1, w, h, top, z0=Z0):
    """The wall over an arch in a wall facing -y from y0 (its front) to y1, and the moulding round it."""
    K.relief('stone', x, (y0 + y1) / 2, 0.0, -1.0, (y0 - y1) / 2, (y1 - y0) / 2, [(u, z0 + z) for u, z in spandrel(w, h, top)])
    K.relief('trim', x, y0, 0.0, -1.0, -0.05, 0.14, [(u, z0 + z) for u, z in arch_ring(w, h, 0.32)])


def arch_wall_x(x0, x1, y, w, h, top, nx, z0=Z0):
    """The same in a wall facing nx along x, from x0 (its face) to x1."""
    K.relief('stone', (x0 + x1) / 2, y, nx, 0.0, -abs(x1 - x0) / 2, abs(x1 - x0) / 2, [(u, z0 + z) for u, z in spandrel(w, h, top)])
    K.relief('trim', x0, y, nx, 0.0, -0.05, 0.14, [(u, z0 + z) for u, z in arch_ring(w, h, 0.28)])


def frame(x, y, w, h, out, top):
    """The square frame of thin carved strips round an arch on a wall facing -y."""
    for s in (-1, 1):
        K.relief('trim', x, y, 0.0, -1.0, -0.05, 0.1, [(s * (w / 2 + out), Z0), (s * (w / 2 + out + 0.26), Z0), (s * (w / 2 + out + 0.26), top), (s * (w / 2 + out), top)])
    K.relief('trim', x, y, 0.0, -1.0, -0.05, 0.1, [(-(w / 2 + out + 0.26), top - 0.26), (w / 2 + out + 0.26, top - 0.26), (w / 2 + out + 0.26, top),
                                                   (-(w / 2 + out + 0.26), top)])


def finial(x, y, z, k, name):
    """The stone finial, a water pot on a stem, on a dome; k its size."""
    lathe(name, M['chTrim'], [(r * k * S, h * k * S) for r, h in [(0.35, 0.0), (0.35, 0.25), (0.62, 0.55), (0.6, 0.8), (0.3, 1.0), (0.16, 1.1), (0.16, 1.5),
                                                                   (0.32, 1.65), (0.1, 1.95), (0.0, 2.15)]], PL.p(x, y, z), segs=16, smooth=True)


def dome(x, y, z, r, rise, drum, name, segs=32, windows=0):
    """A dome on its drum with a moulded rim, a little pointed, with its finial; `windows` small arches round an eight-sided drum."""
    lathe(f'{name}Drum', M['chTrim'], [((r + 0.1) * S, 0.0), ((r + 0.1) * S, drum * S), ((r + 0.35) * S, (drum + 0.08) * S), ((r + 0.35) * S, (drum + 0.32) * S),
                                       (0.0, (drum + 0.32) * S)], PL.p(x, y, z), segs=segs)
    for k in range(windows):
        a = 2 * math.pi * (k + 0.5) / 8
        ap = (r + 0.1) * math.cos(math.pi / 8)
        K.opening('shade', x + ap * math.cos(a), y + ap * math.sin(a), z + 0.25, min(0.9, r * 0.45), drum - 0.5, math.cos(a), math.sin(a), 'pointed', 0.14)
    prof = [(r * math.cos(math.pi / 2 * k / 12), rise * (math.sin(math.pi / 2 * k / 12) + 0.12 * (k / 12) ** 6)) for k in range(12)] + [(0.0, rise * 1.12)]
    top = z + drum + 0.32
    lathe(name, M['chDome'], [(rr * S, zz * S) for rr, zz in prof], PL.p(x, y, top), segs=48, smooth=True)
    finial(x, y, top + rise * 1.1, max(0.5, r * 0.28), f'{name}Finial')


# ------------------------------------------------------------------ the plinth, the court and its tank
FACE, BACK, HALL, HB = -0.5, 0.7, 3.5, 16.0      # the facade's front and back, the hall's dark depths, its back wall
ZR = Z0 + 10.5                                    # the hall's roof
K.box('stone', -22.5, -22.5, 22.5, 16.5, -0.3, Z0 - 0.05)
K.box('pave', -22.3, -22.3, 22.3, 16.3, Z0 - 0.1, Z0)
K.box('trim', -22.7, -22.7, 22.7, 16.7, Z0 - 0.35, Z0 - 0.12)
K.box('trim', -22.7, -22.7, 22.7, 16.7, -0.3, 0.12)
K.box('stone', -4.8, -26.6, 4.8, -22.4, -0.3, Z0 - 0.05)
K.box('pave', -4.6, -26.4, 4.6, -22.4, Z0 - 0.1, Z0)
K.box('trim', -5.0, -26.8, 5.0, -22.6, Z0 - 0.35, Z0 - 0.12)
for k, z in enumerate((0.9, 0.6, 0.3)):
    K.box('stone', -3.2, -27.4 - 0.8 * k, 3.2, -26.6 - 0.8 * k, -0.3, z)
TX, TY, TH = 0.0, -10.0, 3.0                      # the tank
for s in (-1, 1):
    K.box('trim', TX - TH - 0.5, TY + s * TH - 0.5, TX + TH + 0.5, TY + s * TH + 0.5, Z0 - 0.05, Z0 + 0.55)
    K.box('trim', TX + s * TH - 0.5, TY - TH, TX + s * TH + 0.5, TY + TH, Z0 - 0.05, Z0 + 0.55)
K.box('water', TX - TH + 0.5, TY - TH + 0.5, TX + TH - 0.5, TY + TH - 0.5, Z0 - 0.05, Z0 + 0.3)

# ------------------------------------------------------------------ the prayer hall: its arcade front, the dark hall behind, the roof
SIDE = [(-16.5, 3.6, 6.8), (-10.0, 3.6, 6.8), (10.0, 3.6, 6.8), (16.5, 3.6, 6.8)]
IW, IH, IZ, FR = 5.0, 9.6, Z0 + 15.0, 4.4         # the central arch, the top of its frame and the frame's half width
for a, b in ((-22.0, -18.3), (-14.7, -11.8), (-8.2, -FR), (FR, 8.2), (11.8, 14.7), (18.3, 22.0)):
    K.box('stone', a, FACE, b, BACK, Z0, ZR - 0.6)
for x, w, h in SIDE:
    arch_wall(x, FACE, BACK, w, h, ZR - 0.6 - Z0)
    frame(x, FACE, w, h, 0.55, Z0 + h + 0.95)
    K.box('stone', x - 0.3, 1.8, x + 0.3, 2.4, Z0, ZR - 0.6)
    K.box('trim', x - 0.75, 1.9, x + 0.75, 2.3, ZR - 1.6, ZR - 1.25)
K.box('inner', -21.4, HALL - 0.05, 21.4, HALL, Z0, ZR - 0.6)
K.box('stone', -22.0, HALL, 22.0, HB, Z0, ZR - 0.6)
for s in (-1, 1):
    K.box('stone', s * 21.4, BACK, s * 22.0, HALL, Z0, ZR - 0.6)
K.box('stone', -22.2, FACE - 0.1, 22.2, HB + 0.2, ZR - 0.6, ZR)
K.box('trim', -22.3, FACE - 0.3, 22.3, FACE, ZR - 0.9, ZR - 0.35)
K.box('trim', -22.3, FACE - 0.25, 22.3, FACE, Z0, Z0 + 0.45)
for a, b in ((-22.4, -FR), (FR, 22.4)):            # the carved eave on its brackets
    K.prism_x('trim', a, b, [(FACE, ZR - 1.2), (FACE, ZR - 0.98), (FACE - 1.5, ZR - 1.38), (FACE - 1.5, ZR - 1.52)])
    n = round((b - a) / 1.45)
    for k in range(n + 1):
        x = a + (b - a) * k / n
        K.box('trim', x - 0.12, FACE - 0.95, x + 0.12, FACE, ZR - 1.95, ZR - 1.2)
for y0, y1, x0, x1, ey in ((FACE - 0.1, FACE + 0.4, -22.2, 22.2, 0.08), (HB - 0.2, HB + 0.2, -22.2, 22.2, 0.08), (FACE + 0.4, HB - 0.2, -22.2, -21.8, -0.08),
                           (FACE + 0.4, HB - 0.2, 21.8, 22.2, -0.08)):
    K.box('stone', x0, y0, x1, y1, ZR, ZR + 1.0)
    K.box('trim', x0 - 0.08, y0 - ey, x1 + 0.08, y1 + ey, ZR + 1.0, ZR + 1.15)
for a, b in ((-22.0, -FR - 0.2), (FR + 0.2, 22.0)):
    K.merlons([(a, FACE + 0.15), (b, FACE + 0.15)], ZR + 1.15, False, 0.5, 0.55, 1.0, 0.4, 'trim')

# the central arch in its tall frame, the iwan
K.box('stone', -FR, -1.4, -IW / 2, BACK, Z0, IZ)
K.box('stone', IW / 2, -1.4, FR, BACK, Z0, IZ)
arch_wall(0.0, -1.4, BACK, IW, IH, IZ - Z0)
frame(0.0, -1.4, IW, IH, 0.75, Z0 + IH + 1.4)
for k in range(5):
    K.opening('shade', -2.6 + 1.3 * k, -1.4, Z0 + IH + 2.0, 0.75, 1.6, 0.0, -1.0, 'pointed', 0.14)
K.box('trim', -FR - 0.2, -1.65, FR + 0.2, BACK, IZ - 0.4, IZ)
K.box('trim', -FR, -1.55, FR, BACK, IZ - 1.0, IZ - 0.8)
K.merlons([(-FR, -1.2), (FR, -1.2)], IZ, False, 0.55, 0.6, 1.1, 0.4, 'trim')
for s in (-1, 1):
    K.box('stone', s * 1.4 - 0.3, 2.2, s * 1.4 + 0.3, 2.8, Z0, ZR - 0.6)


# ------------------------------------------------------------------ the minarets
def minaret(x, y, name):
    """A minaret: its base carved in bands with niches up to the frame's top, then the octagonal shaft with three carved balconies."""
    base = [(1.95, 0.0), (1.95, 0.55), (1.75, 0.7), (1.75, 1.1), (1.9, 1.25), (1.9, 1.6), (1.65, 1.8), (1.65, 3.6), (1.8, 3.75), (1.8, 4.1), (1.6, 4.3),
            (1.6, 6.8), (1.75, 6.95), (1.75, 7.3), (1.55, 7.5), (1.55, 10.2), (1.7, 10.35), (1.7, 10.7), (1.5, 10.9), (1.5, 13.4), (1.68, 13.55),
            (1.68, 14.0), (0.0, 14.0)]
    lathe(f'{name}Base', M['chTrim'], [(r * S, z * S) for r, z in base], PL.p(x, y, Z0), segs=16)
    for z, h, r in ((2.0, 1.3, 1.65), (4.75, 1.7, 1.6), (8.0, 1.9, 1.55), (11.3, 1.8, 1.5)):
        for k in range(8):
            a = 2 * math.pi * (2 * k + 0.5) / 16
            ap = r * math.cos(math.pi / 16)
            K.opening('shade', x + ap * math.cos(a), y + ap * math.sin(a), Z0 + z, 0.5, h, math.cos(a), math.sin(a), 'pointed', 0.12)
    shaft = [(1.42, 0.0), (1.38, 0.4), (1.38, 0.6), (2.15, 1.3), (2.25, 1.3), (2.25, 2.0), (2.15, 2.05), (1.25, 2.05),
             (1.15, 5.3), (1.95, 6.0), (2.05, 6.0), (2.05, 6.7), (1.95, 6.75), (1.08, 6.75),
             (1.0, 9.9), (1.8, 10.6), (1.9, 10.6), (1.9, 11.3), (1.8, 11.35), (0.95, 11.35),
             (0.9, 12.9), (1.05, 13.0), (1.05, 13.3), (0.7, 13.5), (0.0, 13.65)]
    lathe(f'{name}Shaft', M['chTrim'], [(r * S, z * S) for r, z in shaft], PL.p(x, y, Z0 + 14.0), segs=8)
    for z, r, h in ((15.45, 2.33, 0.22), (20.4, 2.13, 0.22), (24.95, 1.98, 0.22), (17.6, 1.32, 0.18), (22.2, 1.16, 0.18), (26.1, 1.04, 0.18)):
        lathe(f'{name}Band{int(z)}', M['chStone'], [(r * S, 0.0), (r * S, h * S), (0.0, h * S)], PL.p(x, y, Z0 + z), segs=8)   # carved bands


for s in (-1, 1):
    minaret(s * 5.6, -1.0, f'minaret{s + 1}')

# ------------------------------------------------------------------ the roof: the raised central bay and its dome, the side domes, the small domes
K.box('stone', -6.6, 3.0, 6.6, 14.0, ZR - 0.1, ZR + 3.4)
K.box('trim', -6.8, 2.8, 6.8, 14.2, ZR + 3.1, ZR + 3.5)
for k in range(4):
    K.opening('shade', -4.5 + 3.0 * k, 3.0, ZR + 0.6, 1.4, 2.0, 0.0, -1.0, 'rect', 0.14)
for s in (-1, 1):
    for k in range(3):
        K.opening('shade', s * 6.6, 5.0 + 3.0 * k, ZR + 0.6, 1.4, 2.0, s, 0.0, 'rect', 0.14)
dome(0.0, 8.5, ZR + 3.5, 4.4, 4.6, 1.1, 'centralDome', segs=16, windows=8)
for s in (-1, 1):
    dome(s * 17.4, 8.5, ZR, 2.9, 3.0, 1.5, f'sideDome{s + 1}', segs=8, windows=8)
    for x in (8.6, 12.2):
        for y in (5.0, 12.0):
            dome(s * x, y, ZR, 1.6, 1.8, 0.45, f'smallDome{s + 1}x{int(x)}y{int(y)}', segs=16)


# ------------------------------------------------------------------ the side walls: oriel windows on their brackets, pierced windows
def oriel(x, y, z, nx, name):
    """A carved oriel window standing out from a side wall facing nx: its stepped brackets, a carved parapet,
    slender pillars, the eave and a little dome."""
    for k, (w, out) in enumerate(((1.4, 0.5), (2.2, 0.9), (3.0, 1.25))):
        K.box('trim', x, y - w / 2, x + nx * out, y + w / 2, z - 1.2 + 0.4 * k, z - 0.8 + 0.4 * k)
    K.box('trim', x, y - 1.65, x + nx * 1.4, y + 1.65, z - 0.15, z)
    K.opening('shade', x, y, z, 2.3, 2.4, nx, 0.0, 'rect', 0.12)
    K.box('trim', x + nx * 1.22, y - 1.55, x + nx * 1.37, y + 1.55, z, z + 0.85)
    for s in (-1, 1):
        K.box('trim', x, y + s * 1.55 - 0.07, x + nx * 1.37, y + s * 1.55 + 0.07, z, z + 0.85)
    for u in (-1.45, -0.48, 0.48, 1.45):
        K.box('trim', x + nx * 1.18, y + u - 0.1, x + nx * 1.38, y + u + 0.1, z + 0.85, z + 2.5)
    K.prism_y('trim', y - 1.9, y + 1.9, [(x, z + 2.75), (x, z + 2.5), (x + nx * 1.8, z + 2.3), (x + nx * 1.8, z + 2.45)])
    K.box('trim', x, y - 1.5, x + nx * 1.3, y + 1.5, z + 2.5, z + 2.9)
    dome(x + nx * 0.75, y, z + 2.9, 0.85, 0.95, 0.25, name, segs=16)


for s in (-1, 1):
    oriel(s * 22.0, 8.5, Z0 + 4.2, s, f'orielDome{s + 1}')
    for y in (2.2, 4.2, 12.8, 14.8):
        K.opening('shade', s * 22.0, y, Z0 + 6.6, 0.9, 1.7, s, 0.0, 'pointed', 0.14)
    for y in (0.5, 15.8):
        K.box('trim', s * 22.0, y - 0.4, s * 22.35, y + 0.4, Z0, ZR - 0.6)


# ------------------------------------------------------------------ the cloisters round the court, behind blank walls with pierced windows
def pillar(x, y):
    K.box('stone', x - 0.25, y - 0.25, x + 0.25, y + 0.25, Z0, Z0 + 3.5)
    K.box('trim', x - 0.32, y - 0.32, x + 0.32, y + 0.32, Z0, Z0 + 0.4)
    K.box('trim', x - 0.5, y - 0.2, x + 0.5, y + 0.2, Z0 + 3.5, Z0 + 3.85)
    K.box('trim', x - 0.2, y - 0.5, x + 0.2, y + 0.5, Z0 + 3.5, Z0 + 3.85)


ZC = Z0 + 4.8                                     # the cloisters' roof
for s in (-1, 1):                                 # the side cloisters
    K.box('stone', s * 22.0, -21.4, s * 21.4, FACE, Z0, ZC)
    K.box('stone', s * 22.1, -22.1, s * 18.0, FACE, ZC - 0.5, ZC)
    K.prism_y('trim', -18.0, FACE, [(s * 18.0, ZC - 0.35), (s * 18.0, ZC - 0.15), (s * 17.0, ZC - 0.55), (s * 17.0, ZC - 0.68)])
    K.box('trim', s * 18.8, -18.6, s * 18.3, FACE, Z0 + 3.85, ZC - 0.5)
    for k in range(9):
        y = -16.8 + 1.95 * k
        pillar(s * 18.55, y)
        pillar(s * 20.0, y)
    K.box('stone', s * 22.1, -21.6, s * 21.6, FACE, ZC, ZC + 0.8)
    K.box('trim', s * 22.18, -21.55, s * 21.55, FACE, ZC + 0.8, ZC + 0.92)
    for k in range(9):
        K.opening('shade', s * 22.0, -19.6 + 2.3 * k, Z0 + 1.5, 0.9, 1.7, s, 0.0, 'pointed', 0.14)
    K.box('trim', s * 22.0, -22.0, s * 22.2, FACE, ZC - 0.75, ZC - 0.5)
    K.merlons([(s * 21.85, -21.5), (s * 21.85, FACE - 0.3)], ZC + 0.92, False, 0.4, 0.45, 0.95, 0.35, 'trim')
for s in (-1, 1):                                 # the front cloister, each side of the porch
    a, b = s * 22.0, s * 2.0
    K.box('stone', a, -22.0, b, -21.4, Z0, ZC)
    K.box('stone', s * 18.0, -22.1, s * 4.2, -18.0, ZC - 0.5, ZC)
    K.prism_x('trim', s * 18.0, s * 4.2, [(-18.0, ZC - 0.35), (-18.0, ZC - 0.15), (-17.0, ZC - 0.55), (-17.0, ZC - 0.68)])
    for k in range(7):
        x = s * (5.4 + 1.95 * k)
        pillar(x, -18.55)
        pillar(x, -20.0)
    K.box('stone', s * 22.1, -22.1, s * 4.2, -21.6, ZC, ZC + 0.8)
    K.box('trim', s * 22.18, -22.18, s * 4.2, -21.55, ZC + 0.8, ZC + 0.92)
    for k in range(7):
        K.opening('shade', s * (6.4 + 2.2 * k), -22.0, Z0 + 1.5, 0.9, 1.7, 0.0, -1.0, 'pointed', 0.14)
    K.box('trim', s * 22.2, -22.2, s * 4.2, -22.0, ZC - 0.75, ZC - 0.5)
    K.merlons([(s * 21.85, -21.85), (s * 4.5, -21.85)], ZC + 0.92, False, 0.4, 0.45, 0.95, 0.35, 'trim')
K.box('stone', -2.0, -22.0, 2.0, -21.4, Z0 + 4.0, ZC)

# ------------------------------------------------------------------ the domed east porch and its steps
PY0, PY1, PZ = -26.0, -21.8, Z0 + 5.4
for s in (-1, 1):
    K.box('stone', s * 4.2, PY0, s * 2.0, PY0 + 0.7, Z0, PZ)
    K.box('stone', s * 4.2, PY1 - 0.8, s * 3.5, PY1, Z0, PZ)
    arch_wall_x(s * 4.2, s * 3.5, (PY0 + 0.7 + PY1 - 0.8) / 2, PY1 - 0.8 - PY0 - 0.7, 4.0, PZ - Z0, s)
arch_wall(0.0, PY0, PY0 + 0.7, 4.0, 4.5, PZ - Z0)
frame(0.0, PY0, 4.0, 4.5, 0.4, PZ - 0.2)
K.box('stone', -4.5, PY0 - 0.3, 4.5, PY1 + 0.2, PZ, PZ + 0.5)
K.band('trim', [(-4.5, PY0 - 0.3), (4.5, PY0 - 0.3), (4.5, PY1 + 0.2), (-4.5, PY1 + 0.2)], PZ - 0.25, PZ - 0.05, 0.85)
K.merlons([(-4.4, PY0 - 0.2), (4.4, PY0 - 0.2), (4.4, PY1 + 0.1), (-4.4, PY1 + 0.1)], PZ + 0.5, True, 0.45, 0.5, 1.0, 0.35, 'trim')
dome(0.0, (PY0 + PY1) / 2, PZ + 0.5, 2.3, 2.5, 0.9, 'porchDome', segs=8, windows=8)


# ------------------------------------------------------------------ trees behind, visitors
def tree(x, y, h, seed):
    lr = random.Random(seed)
    z = ground_h(x, y)
    role = ('leafA', 'leafB')[seed % 2]
    tube(f'treeTrunk{seed}', M['trunk'], [PL.p(x, y, z - 0.3), PL.p(x + lr.uniform(-0.4, 0.4), y + lr.uniform(-0.4, 0.4), z + h * 0.62)], 0.3 * S)
    for j in range(7):
        a = 2 * math.pi * j / 7 + lr.uniform(-0.3, 0.3)
        K.blob(role, x + 1.4 * math.cos(a), y + 1.4 * math.sin(a), z + h * lr.uniform(0.62, 0.78), lr.uniform(1.3, 1.8), 0.85)
    K.blob(role, x, y, z + h * 0.88, 1.8, 0.85)


for seed, a in enumerate((-24.0, -10.0, 5.0, 64.0, 74.0, 84.0, 94.0, 104.0, 114.0)):    # beside and behind, never before the mosque
    b = math.radians(a + rng.uniform(-2.0, 2.0))
    rr = PL.reach - 3.4 - rng.uniform(0.0, 0.8)
    tree(PL.ox + rr * math.cos(b), PL.oy + rr * math.sin(b), rng.uniform(8.0, 11.0), seed)
for k, (x, y) in enumerate(((-25.0, -12.0), (-24.5, -2.0), (-25.5, 6.0), (-14.0, -26.5), (-7.0, -28.0), (9.0, -27.5), (16.0, -25.0), (24.0, -20.0))):
    for j in range(3):                            # low shrubs
        c = 2.1 * j + k
        K.blob(('leafA', 'leafB')[(j + k) % 2], x + 0.7 * math.cos(c), y + 0.7 * math.sin(c), ground_h(x, y) + 0.45, 0.85 - 0.12 * j, 0.7)

spots = [(-8.0, -8.0), (6.5, -13.0), (3.0, -4.0), (-12.0, -15.0), (-1.0, -24.0), (1.5, -29.8), (-0.8, -31.5), (13.0, -6.0), (-5.0, -2.5)]
K.people([(x, y, Z0 if y > -26.6 else ground_h(x, y)) for x, y in spots], PL.people_scale(1.3), seed=1513)

K.build({'stone': M['chStone'], 'trim': M['chTrim'], 'pave': M['chPave'], 'shade': M['chShade'], 'inner': M['chInner'], 'water': M['chWater'],
         'leafA': M['chLeafA'], 'leafB': M['chLeafB']})
render('champaner')
