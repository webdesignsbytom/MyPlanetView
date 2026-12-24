# Sardis (Turkey) in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres (drawn nearer
# together): the Bath-Gymnasium's Marble Court as it was rebuilt in 1964-73, seen from the palaestra. Its
# reddish brick block with the tall corner towers; between them the two-storey marble screen: eight
# fluted Corinthian columns of grey and rose marble on their pedestals, paired under the entablature
# that breaks forward over each pair, niches and doors in marble frames between, the arched gate in the
# middle open through to the court; above, eight spiral-fluted columns in pairs, framed windows, the
# tall arched opening in the middle and the wide pediment over it. Inside the court the screens of its
# side and back walls and the gate on to the baths; behind it the bath halls' ruined brick walls with
# their great arches. In front, the palaestra's screen colonnade with its entablature over the middle
# columns, the lawn of the palaestra, the stumps of its side colonnades and fallen drums; to the left
# the synagogue's low walls, its piers, apse and benches, the Eagle Table and the mosaic floor; olive
# trees and cypresses, dry grass, visitors.
# Run: blender -b --factory-startup -P sardis.py -- sardis-1024.png 1024 sardis.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import grass_drifts

setup(base=False)
PL = Plan(0.042)
S = PL.S
REACH = PL.reach
rng = random.Random(1731)

M['sdBrick'] = cavity(masonry('sardisBrick', '#a8654b', '#c8a88d', scale=1 / (0.34 * S), rough=0.9, vary='#b5755a'), 0.02, 0.55)
M['sdRuin'] = cavity(masonry('sardisRuin', '#9d6a52', '#bba08a', scale=1 / (0.42 * S), rough=0.92, vary='#a88a70'), 0.02, 0.5)
M['sdMarble'] = cavity(material('sardisMarble', '#e4ded3', 0.5, vary='#d8d1c5', vary_scale=40, bump=0.04, bump_scale=300), 0.015, 0.6)
M['sdColGrey'] = material('sardisColGrey', '#c3beb5', 0.45, vary='#b4afa6', vary_scale=60, bump=0.05, bump_scale=300)
M['sdColRose'] = material('sardisColRose', '#c9a294', 0.45, vary='#bd9384', vary_scale=60, bump=0.05, bump_scale=300)
M['sdColWhite'] = material('sardisColWhite', '#e2ddd3', 0.45, vary='#d5cfc4', vary_scale=60, bump=0.05, bump_scale=300)
M['sdShade'] = material('sardisShade', '#3a302a', 0.9)
M['sdGrass'] = material('sardisGrass', '#89a44e', 0.9, vary='#7c9946', vary_scale=6, bump=0.2, bump_scale=300)
M['sdDry'] = material('sardisDryGrass', '#b5a96a', 0.92, vary='#a69b5e', vary_scale=5, bump=0.25, bump_scale=300)
M['sdGravel'] = material('sardisGravel', '#c6b89d', 0.95, vary='#b8aa8e', vary_scale=30, bump=0.3, bump_scale=400)
M['sdPaving'] = masonry('sardisPaving', '#d8d1c3', '#b8ae9e', scale=1 / (1.2 * S), rough=0.7, vary='#cdc5b6')
M['sdEarth'] = material('sardisEarth', '#ad9172', 0.95, vary='#9f8466', vary_scale=20, bump=0.3, bump_scale=300)
M['sdMosaicR'] = material('sardisMosaicRed', '#b5604a', 0.8, vary='#a85743', vary_scale=200, bump=0.1, bump_scale=600)
M['sdMosaicO'] = material('sardisMosaicOchre', '#d6bc84', 0.8, vary='#c9ae76', vary_scale=200, bump=0.1, bump_scale=600)
M['sdMosaicB'] = material('sardisMosaicBlue', '#6b8590', 0.8, vary='#5f7883', vary_scale=200, bump=0.1, bump_scale=600)
M['sdOlive'] = material('sardisOlive', '#7f9159', 0.85, vary='#6f824e', vary_scale=14, bump=0.3, bump_scale=90)

K = Kit(PL)
LEAVES = {}                     # role -> acanthus blobs on the capitals


def P(x, y, z=0.0):
    return PL.p(x, y, z)


# ------------------------------------------------------------------ column parts
def loop(bm, x, y, z, r, n, phase=0.0, star=0.0):
    """A ring of n verts; star > 0 alternates them in and out (flutes)."""
    return [bm.verts.new(P(x + r * (1.0 - (star if k % 2 else 0.0)) * math.cos(phase + 2 * math.pi * k / n),
                           y + r * (1.0 - (star if k % 2 else 0.0)) * math.sin(phase + 2 * math.pi * k / n), z)) for k in range(n)]


def frustum(role, x, y, z0, z1, r0, r1, n=24):
    bm = K.bm(role)
    add_prism(bm, loop(bm, x, y, z0, r0, n), loop(bm, x, y, z1, r1, n))


def shaft(role, x, y, z0, h, r, flutes=12, twist=0.0, rows=8):
    """A shaft narrowing as it rises, its flutes straight or (twist, in turns) running round it."""
    bm = K.bm(role)
    n = 2 * flutes
    loops = [loop(bm, x, y, z0 + h * i / rows, r * (1.0 - 0.13 * i / rows), n, 2 * math.pi * twist * i / rows, 0.07) for i in range(rows + 1)]
    bm.faces.new(list(reversed(loops[0])))
    bm.faces.new(loops[-1])
    for a, b in zip(loops, loops[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))


def attic_base(x, y, z, r):
    K.box('sdMarble', x - 1.3 * r, y - 1.3 * r, x + 1.3 * r, y + 1.3 * r, z, z + 0.3 * r)
    frustum('sdMarble', x, y, z + 0.29 * r, z + 0.58 * r, 1.28 * r, 1.22 * r)
    frustum('sdMarble', x, y, z + 0.57 * r, z + 0.72 * r, 1.06 * r, 1.04 * r)
    frustum('sdMarble', x, y, z + 0.71 * r, z + 0.92 * r, 1.16 * r, 1.08 * r)


def corinthian(x, y, z, r, h):
    """The capital: its necking, the bell with two rows of acanthus, the volutes and the abacus."""
    frustum('sdMarble', x, y, z, z + 0.1 * h, 0.96 * r, 0.96 * r)
    frustum('sdMarble', x, y, z + 0.09 * h, z + 0.84 * h, 0.88 * r, 1.18 * r)
    lv = LEAVES.setdefault('sdMarble', [])
    for row, (zz, rr, ph) in enumerate(((0.28, 0.98, 0.0), (0.56, 1.1, math.pi / 8))):
        for k in range(8):
            a = ph + 2 * math.pi * k / 8
            lv.append((P(x + rr * r * math.cos(a), y + rr * r * math.sin(a), z + zz * h), 0.3 * r * S, 1.7))
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k
        lv.append((P(x + 1.32 * r * math.cos(a), y + 1.32 * r * math.sin(a), z + 0.78 * h), 0.24 * r * S, 1.0))
    c = 1.45 * r
    K.solid('sdMarble', [(x - c, y - 0.7 * c), (x - 0.7 * c, y - c), (x + 0.7 * c, y - c), (x + c, y - 0.7 * c),
                         (x + c, y + 0.7 * c), (x + 0.7 * c, y + c), (x - 0.7 * c, y + c), (x - c, y + 0.7 * c)], z + 0.83 * h, z + h)


def column(x, y, z0, h, r, shaft_role, twist=0.0, capital=True):
    """A column with its Attic base, fluted shaft and Corinthian capital, standing from z0 to z0 + h."""
    hb, hc = 0.92 * r, (1.9 * r if capital else 0.0)
    attic_base(x, y, z0, r)
    shaft(shaft_role, x, y, z0 + hb - 0.01, h - hb - hc + 0.02, r, twist=twist, rows=14 if twist else 6)
    if capital:
        corinthian(x, y, z0 + h - hc, r * 0.87, hc)


def pedestal(x, y, z0, z1, w):
    K.box('sdMarble', x - w / 2 - 0.15, y - w / 2 - 0.15, x + w / 2 + 0.15, y + w / 2 + 0.15, z0, z0 + 0.3)
    K.box('sdMarble', x - w / 2, y - w / 2, x + w / 2, y + w / 2, z0 + 0.29, z1 - 0.24)
    K.box('sdMarble', x - w / 2 - 0.12, y - w / 2 - 0.12, x + w / 2 + 0.12, y + w / 2 + 0.12, z1 - 0.25, z1)


# ------------------------------------------------------------------ entablatures, pediments, arches (on walls facing -y unless turned)
def entab(x0, x1, yf, yb, z, h, dentils=True, role='sdMarble'):
    """An entablature from x0 to x1, its architrave's face at yf, back at yb: two fasciae, the frieze,
    the bed moulding with its dentils, the corona and the cymatium."""
    K.box(role, x0, yf + 0.08, x1, yb, z, z + 0.24 * h)
    K.box(role, x0, yf, x1, yb, z + 0.24 * h - 0.01, z + 0.44 * h)
    K.box(role, x0, yf + 0.06, x1, yb, z + 0.44 * h - 0.01, z + 0.7 * h)
    K.box(role, x0 - 0.12, yf - 0.14, x1 + 0.12, yb, z + 0.7 * h - 0.01, z + 0.8 * h)
    if dentils:
        n = max(1, int((x1 - x0) / 0.38))
        for k in range(n):
            xc = x0 + (k + 0.5) * (x1 - x0) / n
            K.box(role, xc - 0.1, yf - 0.3, xc + 0.1, yf - 0.13, z + 0.74 * h, z + 0.8 * h)
    K.box(role, x0 - 0.35, yf - 0.45, x1 + 0.35, yb, z + 0.8 * h - 0.01, z + 0.94 * h)
    K.box(role, x0 - 0.28, yf - 0.38, x1 + 0.28, yb, z + 0.94 * h - 0.01, z + h)


def pediment(x0, x1, yf, yb, z, rise):
    """A triangular pediment on the cornice from x0 to x1: the raking cornices in front of the recessed tympanum."""
    cx, hw = (x0 + x1) / 2, (x1 - x0) / 2
    K.relief('sdMarble', cx, yf, 0.0, -1.0, -(yb - yf), -0.35, [(-hw, z), (hw, z), (0.0, z + rise)])
    for s in (-1, 1):
        K.relief('sdMarble', cx, yf, 0.0, -1.0, -(yb - yf), 0.12,
                 [(s * (hw + 0.35), z - 0.02), (s * (hw + 0.35), z + 0.5), (0.0, z + rise + 0.62), (0.0, z + rise + 0.1)][::s])
    K.box('sdMarble', cx - 0.5, yf - 0.1, cx + 0.5, yf + 0.3, z + rise + 0.55, z + rise + 1.05)      # the acroterion's block


def arch_ring(cx, yf, depth, spring, r_in, r_out, role='sdMarble', n=14, ny=-1.0):
    """A moulded arch (archivolt) on a wall, from its springing, in front of the wall face yf."""
    pts = [(r_out * math.cos(math.pi * k / n), spring + r_out * math.sin(math.pi * k / n)) for k in range(n + 1)]
    pts += [(r_in * math.cos(math.pi * k / n), spring + r_in * math.sin(math.pi * k / n)) for k in range(n, -1, -1)]
    K.relief(role, cx, yf, 0.0, ny, 0.0, depth, pts)


def wall_with_arch(role, x0, x1, y0, y1, z0, z1, ax, half, spring):
    """A wall slab along x from y0 to y1 with a round-headed opening through it at ax."""
    K.box(role, x0, y0, ax - half, y1, z0, z1)
    K.box(role, ax + half, y0, x1, y1, z0, z1)
    prof = [(u + ax, zz) for u, zz in arch_outline(half, half, spring, z1 - spring)]
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(P(u, y0, zz)) for u, zz in prof], [bm.verts.new(P(u, y1, zz)) for u, zz in prof])


def niche(x, yf, z, w, h):
    """A round-headed niche in a marble frame, with its sill."""
    K.opening('sdShade', x, yf, z, w, h, 0.0, -1.0, 'round', 0.3)
    arch_ring(x, yf, 0.22, z + h - w / 2, w / 2, w / 2 + 0.28)
    K.relief('sdMarble', x, yf, 0.0, -1.0, -0.2, 0.22, [(-w / 2 - 0.28, z), (-w / 2, z), (-w / 2, z + h - w / 2), (-w / 2 - 0.28, z + h - w / 2)])
    K.relief('sdMarble', x, yf, 0.0, -1.0, -0.2, 0.22, [(w / 2, z), (w / 2 + 0.28, z), (w / 2 + 0.28, z + h - w / 2), (w / 2, z + h - w / 2)])
    K.relief('sdMarble', x, yf, 0.0, -1.0, -0.2, 0.4, [(-w / 2 - 0.4, z - 0.25), (w / 2 + 0.4, z - 0.25), (w / 2 + 0.4, z), (-w / 2 - 0.4, z)])


def door(x, yf, z, w, h):
    """A doorway in its moulded marble frame under a little cornice."""
    K.opening('sdShade', x, yf, z, w, h, 0.0, -1.0, 'rect', 0.3)
    for u0, u1 in ((-w / 2 - 0.35, -w / 2), (w / 2, w / 2 + 0.35)):
        K.relief('sdMarble', x, yf, 0.0, -1.0, -0.2, 0.2, [(u0, z), (u1, z), (u1, z + h), (u0, z + h)])
    K.relief('sdMarble', x, yf, 0.0, -1.0, -0.2, 0.2, [(-w / 2 - 0.35, z + h), (w / 2 + 0.35, z + h), (w / 2 + 0.35, z + h + 0.35), (-w / 2 - 0.35, z + h + 0.35)])
    K.relief('sdMarble', x, yf, 0.0, -1.0, -0.2, 0.42, [(-w / 2 - 0.6, z + h + 0.34), (w / 2 + 0.6, z + h + 0.34), (w / 2 + 0.6, z + h + 0.62), (-w / 2 - 0.6, z + h + 0.62)])


# ------------------------------------------------------------------ the Marble Court's front: the screen between the towers
Z0 = 0.3                              # the court's floor and the walk in front
LZ0, LZ1, LZ2 = 2.0, 9.2, 10.8        # the lower storey: pedestals' tops, the capitals' tops, the entablature's top
UZ0, UZ1, UZ2 = 11.8, 17.2, 18.4      # the upper storey
WY0, WY1 = 0.0, 1.6                   # the screen wall's faces
XS = (3.7, 6.5, 9.4, 12.2)            # the columns' axes, each side
PAIRS = ((2.95, 7.25), (8.65, 12.95))
LR, UR = 0.42, 0.32
LY, UY = -1.25, -1.15

K.box('sdMarble', -13.0, -2.4, 13.0, WY1, -0.3, Z0)                                         # the step the screen stands on
wall_with_arch('sdBrick', -13.0, 13.0, WY0, WY1, Z0 - 0.05, LZ2 - 0.02, 0.0, 2.6, 5.6)      # the lower wall and its gate
wall_with_arch('sdBrick', -13.0, 13.0, WY0, WY1, LZ2 - 0.02, UZ2, 0.0, 2.2, 13.4)           # the upper wall and its arch
K.box('sdMarble', -2.2, WY0 - 0.25, 2.2, WY1 + 0.05, LZ2 - 0.02, 11.25)                     # the upper arch's sill
for s in (-1, 1):
    K.relief('sdMarble', s * 2.9, WY0, 0.0, -1.0, 0.0, 0.25, [(-0.3, Z0), (0.3, Z0), (0.3, 5.6), (-0.3, 5.6)])       # the gate's jambs
    K.relief('sdMarble', s * 2.5, WY0, 0.0, -1.0, 0.0, 0.2, [(-0.3, LZ2), (0.3, LZ2), (0.3, 13.4), (-0.3, 13.4)])    # the upper arch's
arch_ring(0.0, WY0, 0.3, 5.6, 2.6, 3.2)
arch_ring(0.0, WY0, 0.28, 13.4, 2.2, 2.8)
K.box('sdMarble', -0.35, WY0 - 0.42, 0.35, WY0 + 0.2, 7.95, 8.95)                           # the keystones
K.box('sdMarble', -0.3, WY0 - 0.4, 0.3, WY0 + 0.2, 15.4, 16.3)
for s in (-1, 1):
    for i, x in enumerate(XS):
        role = 'sdColRose' if i in (1, 2) else 'sdColGrey'
        pedestal(s * x, LY, Z0, LZ0, 1.3)
        column(s * x, LY, LZ0, LZ1 - LZ0, LR, role)
        pedestal(s * x, UY, LZ2 - 0.01, UZ0, 1.0)
        column(s * x, UY, UZ0, UZ1 - UZ0, UR, 'sdColWhite', twist=0.9 * s)
    for a, b in PAIRS:                                                                        # the entablature breaking forward over each pair
        entab(min(s * a, s * b), max(s * a, s * b), -1.95, WY0 + 0.3, LZ1, LZ2 - LZ1)
    entab(min(s * 7.25, s * 8.65), max(s * 7.25, s * 8.65), -0.45, WY0 + 0.3, LZ1, LZ2 - LZ1 - 0.04)    # recessed: its top below the pairs' (no shared planes)
    niche(s * 7.95, WY0, 2.6, 1.6, 4.6)                                                       # between the pairs: a niche below, a window above
    K.window(s * 7.95, WY0, 12.6, 1.3, 2.6, 0.0, -1.0, frame='sdMarble', glass='sdShade', bars=False, hood='cornice', depth=0.3)
    door(s * 4.95, WY0, Z0, 1.3, 3.0)                                                         # doors inside the pairs
    door(s * 10.8, WY0, Z0, 1.3, 3.0)
    niche(s * 4.95, WY0, 4.9, 1.1, 2.9)
    niche(s * 10.8, WY0, 4.9, 1.1, 2.9)
entab(-2.95, 2.95, -0.45, WY0 + 0.3, LZ1, LZ2 - LZ1 - 0.04)                                   # over the gate
for s in (-1, 1):
    a, b = PAIRS[1]
    entab(min(s * a, s * b), max(s * a, s * b), -1.7, WY0 + 0.3, UZ1, UZ2 - UZ1)              # the outer pairs' upper entablature
    entab(min(s * 7.25, s * 8.65), max(s * 7.25, s * 8.65), -0.4, WY0 + 0.3, UZ1, UZ2 - UZ1 - 0.04)
entab(-7.25, 7.25, -1.7, WY0 + 0.3, UZ1, UZ2 - UZ1)                                          # the middle, under the pediment
pediment(-7.25, 7.25, -1.95, WY0 + 0.6, UZ2, 2.9)

# ------------------------------------------------------------------ the corner towers and the court's walls
for s in (-1, 1):
    x0, x1 = sorted((s * 13.0, s * 19.0))
    K.box('sdBrick', x0, -0.7, x1, 7.0, -0.3, 19.6)
    K.box('sdMarble', x0 - 0.25, -0.95, x1 + 0.25, 7.25, -0.3, 0.9)                           # their plinth
    for ya, yb in ((-1.0, -0.4), (6.7, 7.3)):                                                 # and the marble band round their brick tops
        K.box('sdMarble', x0 - 0.3, ya, x1 + 0.3, yb, 19.3, 19.75)
    for xa, xb in ((x0 - 0.3, x0 + 0.3), (x1 - 0.3, x1 + 0.3)):
        K.box('sdMarble', xa, -0.4, xb, 6.7, 19.3, 19.75)
    K.box('sdMarble', x0 - 0.15, -0.85, x1 + 0.15, 7.15, LZ2 - 0.35, LZ2 - 0.05)                     # a string course at the screen's cornice
    xm = (x0 + x1) / 2
    for zz in (4.0, 13.0):
        K.opening('sdShade', xm, -0.7, zz, 1.1, 2.6, 0.0, -1.0, 'round', 0.3)
        K.opening('sdShade', s * 19.0, 3.2, zz, 1.1, 2.6, s, 0.0, 'round', 0.3)
    # the court's side wall, on to its back wall, two storeys of columns on its inner face
    xi, xo = sorted((s * 13.0, s * 14.6))
    K.box('sdBrick', xi, 7.0, xo, 19.0, -0.3, UZ2)
    xa = s * 11.85
    for k, y in enumerate((8.6, 11.6, 14.6, 17.4)):
        pedestal(xa, y, Z0, LZ0, 1.1)
        column(xa, y, LZ0, LZ1 - LZ0, 0.36, 'sdColRose' if k % 2 else 'sdColGrey')
        pedestal(xa, y, LZ2 - 0.01, UZ0, 0.9)
        column(xa, y, UZ0, UZ1 - UZ0, 0.28, 'sdColWhite', twist=0.9 * s)
    for z0, z1 in ((LZ1 + 0.03, LZ2 - 0.03), (UZ1 + 0.03, UZ2 - 0.03)):
        a, b = sorted((s * 11.3, s * 13.05))
        K.box('sdMarble', a, 7.4, b, 18.4, z0, z0 + 0.7 * (z1 - z0))
        a, b = sorted((s * 11.05, s * 13.05))
        K.box('sdMarble', a, 7.2, b, 18.6, z0 + 0.7 * (z1 - z0) - 0.01, z1)
    # the flanking halls behind the towers, ruined lower
    x0, x1 = sorted((s * 14.6, s * 19.0))
    K.box('sdRuin', x0, 7.0, x1, 19.0, -0.3, 9.5)
    for k, (ya, yb, zz) in enumerate(((7.0, 10.5, 12.5), (10.5, 13.0, 10.8), (15.5, 19.0, 11.6))):
        K.box('sdRuin', x0, ya, x1, yb, 9.49, zz)

# the court's back wall with its own screen and the gate on to the baths
wall_with_arch('sdBrick', -14.6, 14.6, 19.0, 20.6, -0.3, LZ2, 0.0, 2.4, 5.4)
wall_with_arch('sdBrick', -14.6, 14.6, 19.0, 20.6, LZ2 - 0.01, UZ2, 0.0, 2.0, 13.2)
arch_ring(0.0, 19.0, 0.3, 5.4, 2.4, 3.0)
arch_ring(0.0, 19.0, 0.28, 13.2, 2.0, 2.6)
for s in (-1, 1):
    for i, x in enumerate((3.4, 6.3, 9.2)):
        pedestal(s * x, 18.0, Z0, LZ0, 1.1)
        column(s * x, 18.0, LZ0, LZ1 - LZ0, 0.36, 'sdColGrey' if i != 1 else 'sdColRose')
        pedestal(s * x, 18.05, LZ2 - 0.01, UZ0, 0.9)
        column(s * x, 18.05, UZ0, UZ1 - UZ0, 0.28, 'sdColWhite', twist=0.9 * s)
    niche(s * 7.75, 19.0, 2.6, 1.4, 4.2)
    K.window(s * 7.75, 19.0, 12.6, 1.2, 2.4, 0.0, -1.0, frame='sdMarble', glass='sdShade', bars=False, hood='cornice', depth=0.3)
entab(-11.3, 11.3, 17.35, 19.3, LZ1, LZ2 - LZ1, dentils=False)
entab(-11.3, 11.3, 17.45, 19.3, UZ1, UZ2 - UZ1, dentils=False)
K.box('sdMarble', -13.0, 1.6, 13.0, 19.0, -0.3, Z0 - 0.02)                                   # the court's marble floor

# ------------------------------------------------------------------ the bath halls behind: ruined brick walls and their great arches
def ruin_top(x0, x1, y0, y1, z0, tops):
    """A wall from x0 to x1 whose top breaks off in steps."""
    n = len(tops)
    for k, zt in enumerate(tops):
        a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        K.box('sdRuin', min(a, b), y0, max(a, b), y1, z0, zt)


wall_with_arch('sdRuin', -11.5, 11.5, 28.4, 30.6, -0.3, 19.5, 0.0, 4.5, 12.5)                  # the great hall's far wall and its arch
arch_ring(0.0, 28.4, 0.3, 12.5, 4.5, 5.3, role='sdBrick')
ruin_top(-11.5, 11.5, 28.4, 30.6, 19.49, (21.0, 23.4, 24.6, 22.0, 24.0, 22.6, 20.4))
for s in (-1, 1):
    xa, xb = sorted((s * 9.5, s * 11.5))
    K.box('sdRuin', xa, 20.6, xb, 28.4, -0.3, 13.0)
    for k, (ya, yb, zt) in enumerate(((20.6, 22.6, 20.8), (22.6, 24.2, 17.6), (24.2, 26.4, 19.4), (26.4, 28.4, 21.4))):
        K.box('sdRuin', xa, ya, xb, yb, 12.99, zt)
    xa, xb = sorted((s * 15.0, s * 16.8))                                                     # the side halls' walls, lower
    K.box('sdRuin', xa, 20.6, xb, 28.0, -0.3, 6.0)
    ruin_top(xa, xb, 20.6, 28.0, 5.99, (8.8,))
    K.box('sdRuin', min(s * 11.5, s * 15.0), 27.0, max(s * 11.5, s * 15.0), 28.4, -0.3, 7.5)

# ------------------------------------------------------------------ the palaestra: the walk, the screen colonnade, the lawn, the colonnades' stumps
K.box('sdPaving', -19.4, -3.2, 19.4, -0.62, -0.3, 0.12)                                       # the marble walk along the front
for k in range(12):
    x = -16.5 + 3.0 * k
    h = 3.6 if k == 0 else (4.8 if k == 11 else 6.4)
    K.box('sdMarble', x - 0.55, -9.55, x + 0.55, -8.45, -0.3, 0.4)
    column(x, -9.0, 0.4, h, 0.34, 'sdColGrey' if k % 3 else 'sdColRose', capital=k not in (0, 11))
entab(-10.75, 10.75, -9.6, -8.4, 6.8, 1.3, dentils=False)
for side in (-1, 1):
    for k in range(7):
        y = -27.0 + 3.2 * k
        x = side * 21.0
        if PL.r(x, y) > REACH - 2.0:
            continue
        K.box('sdMarble', x - 0.5, y - 0.5, x + 0.5, y + 0.5, -0.3, 0.35)
        tall = (1.6, 0.5, 2.6, 0.9, 0.4, 3.4, 1.2)[k]
        shaft('sdColGrey', x, y, 0.34, tall, 0.32, rows=2)
FALLEN = [(-8.0, -15.0, 0.4), (6.5, -18.5, 1.9), (13.0, -13.0, 2.6), (-14.0, -22.0, 0.9), (2.0, -24.5, 1.3)]
for x, y, a in FALLEN:                                                                        # fallen drums on the lawn, lying on their sides
    bm = K.bm('sdColGrey')
    c, s_ = math.cos(a), math.sin(a)
    ends = []
    for e in (-0.8, 0.8):
        ends.append([bm.verts.new(P(x + c * e - s_ * 0.34 * math.cos(t), y + s_ * e + c * 0.34 * math.cos(t), 0.32 + 0.34 * math.sin(t)))
                     for t in (2 * math.pi * i / 16 for i in range(16))])
    add_prism(bm, ends[0], ends[1])
for x, y, w in ((-4.0, -12.5, 1.6), (9.0, -22.0, 1.3), (-17.0, -12.0, 1.4)):                  # blocks of entablature set out on the grass
    K.box('sdMarble', x - w, y - 0.6, x + w, y + 0.6, -0.2, 0.55)
    K.box('sdMarble', x - w - 0.2, y - 0.75, x + w + 0.2, y + 0.75, 0.54, 0.85)

# ------------------------------------------------------------------ the synagogue on the left: its low walls, piers, apse and benches, the Eagle Table, the mosaic floor
SX0, SX1, SY0, SY1 = -30.0, -23.0, -16.0, 8.0
SAX, SAR = (SX0 + SX1) / 2, (SX1 - SX0) / 2
for x0, x1, y0, y1, zt in ((SX0, SX0 + 0.8, SY0, SY1, 2.4), (SX1 - 0.8, SX1, SY0, SY1, 2.0), (SX0, SX1, SY0, SY0 + 0.8, 2.8)):
    K.box('sdRuin', x0, y0, x1, y1, -0.3, zt)
    K.box('sdMarble', x0 - 0.05, y0 - 0.05, x1 + 0.05, y1 + 0.05, zt - 0.01, zt + 0.16)
for k in range(3):                                                                            # the doors in its east wall
    K.opening('sdShade', SAX - 2.2 + 2.2 * k, SY0, 0.0, 1.0, 2.0, 0.0, -1.0, 'rect', 0.9)
for k in range(4):                                                                            # the piers down the hall
    y = SY0 + 4.0 + 4.2 * k
    for x in (SX0 + 1.9, SX1 - 1.9):
        K.box('sdRuin', x - 0.55, y - 0.55, x + 0.55, y + 0.55, -0.3, 2.9)
        K.box('sdMarble', x - 0.65, y - 0.65, x + 0.65, y + 0.65, 2.89, 3.1)
n = 16                                                                                        # the apse and its three benches
for ring, (rr, zt) in enumerate(((SAR, 2.3), (SAR - 0.8, 0.9), (SAR - 1.4, 0.6), (SAR - 2.0, 0.3))):
    ri = rr - (0.8 if ring == 0 else 0.6)
    outer = [(SAX + rr * math.cos(math.pi * k / n), SY1 + rr * math.sin(math.pi * k / n)) for k in range(n + 1)]
    inner = [(SAX + ri * math.cos(math.pi * k / n), SY1 + ri * math.sin(math.pi * k / n)) for k in range(n, -1, -1)]
    K.solid('sdRuin' if ring == 0 else 'sdMarble', outer + inner, -0.3, zt)
K.box('sdMarble', SAX - 1.2, SY1 - 3.2, SAX + 1.2, SY1 - 2.2, 0.75, 0.95)                      # the Eagle Table, on its legs
for dx in (-0.9, 0.9):
    for dy in (-0.35, 0.35):
        K.box('sdMarble', SAX + dx - 0.12, SY1 - 2.7 + dy - 0.12, SAX + dx + 0.12, SY1 - 2.7 + dy + 0.12, 0.0, 0.76)
for dx in (-1.6, 1.6):                                                                        # the eagles' plinths beside it
    K.box('sdMarble', SAX + dx - 0.3, SY1 - 3.0, SAX + dx + 0.3, SY1 - 2.4, 0.0, 1.1)
    K.blob('sdMarble', SAX + dx, SY1 - 2.7, 1.45, 0.38, 1.3)
for dx in (-2.0, 2.0):                                                                        # the two shrines by the doors
    K.box('sdMarble', SAX + dx - 0.8, SY0 + 0.8, SAX + dx + 0.8, SY0 + 2.0, -0.3, 0.6)
    for ex in (-0.55, 0.55):
        frustum('sdColWhite', SAX + dx + ex, SY0 + 1.6, 0.59, 2.4, 0.16, 0.14, n=12)
    K.box('sdMarble', SAX + dx - 0.8, SY0 + 0.9, SAX + dx + 0.8, SY0 + 2.0, 2.39, 2.75)
for i in range(3):                                                                            # the mosaic floor's panels
    for j in range(5):
        x0, y0 = SX0 + 0.8 + i * (SX1 - SX0 - 1.6) / 3, SY0 + 0.8 + j * (SY1 - SY0 - 0.8) / 5
        x1, y1 = x0 + (SX1 - SX0 - 1.6) / 3, y0 + (SY1 - SY0 - 0.8) / 5
        K.box('sdMosaicO', x0 + 0.08, y0 + 0.08, x1 - 0.08, y1 - 0.08, -0.1, 0.05)
        K.box('sdMosaicB' if (i + j) % 2 else 'sdMosaicR', x0 + 0.4, y0 + 0.4, x1 - 0.4, y1 - 0.4, 0.0, 0.08)
        K.box('sdMosaicR' if (i + j) % 2 else 'sdMosaicO', (x0 + x1) / 2 - 0.45, (y0 + y1) / 2 - 0.45, (x0 + x1) / 2 + 0.45, (y0 + y1) / 2 + 0.45, 0.02, 0.1)

# ------------------------------------------------------------------ the ground: the palaestra's lawn, the paths, dry grass round about
def ground_pick(z, nz, x, y):
    X, Y = x / S, y / S
    if abs(X) < 13.0 and 1.6 < Y < 19.0:
        return 2
    if SX0 + 0.5 < X < SX1 - 0.5 and SY0 < Y < SY1 + SAR - 0.5:
        return 3
    if (abs(X - 1.2 - 0.04 * (Y + 30.0)) < 1.3 and Y < -9.6) or (abs(Y + 11.5) < 1.1 and -26.0 < X < -16.0):
        return 4
    if abs(X) < 20.5 and -28.0 < Y < -0.6:
        return 0
    return 1


land = ground_tile(lambda x, y: 0.0, [M['sdGrass'], M['sdDry'], M['sdPaving'], M['sdEarth'], M['sdGravel']], ground_pick, rings=300, segs=900)


def built(x, y, r):
    """Whether a tile point (x, y) with a reach r falls on anything built (for the tussocks and trees)."""
    X, Y, R = x / S, y / S, r / S + 0.6
    return ((-19.6 - R < X < 19.6 + R and -3.4 - R < Y < 31.0 + R) or (SX0 - R < X < SX1 + R and SY0 - R < Y < SY1 + SAR + R)
            or (abs(Y + 9.0) < 1.2 + R and abs(X) < 17.5 + R) or (abs(X) < 20.6 and -28.0 < Y < -0.6))


# ------------------------------------------------------------------ olive trees and cypresses, dry grass tussocks, visitors
OLIVES = [(25.0, -6.0), (28.0, 2.0), (24.5, 10.0), (27.5, -16.0), (-24.0, 16.0), (-30.0, 13.0), (-31.0, -2.0), (22.5, 20.0), (-20.5, 24.0)]
for k, (x, y) in enumerate(OLIVES):
    if PL.r(x, y) < REACH - 3.5:
        tree(f'olive{k}', *PL.xy(x, y), h=rng.uniform(4.6, 5.8) * S, r=rng.uniform(2.4, 3.0) * S, mat='sdOlive')
for k, (x, y) in enumerate(((21.5, 26.0), (18.8, 29.0), (-26.0, 21.0), (-15.5, 31.5), (31.0, -9.0))):
    if PL.r(x, y) < REACH - 2.0:
        cypress(f'cypress{k}', *PL.xy(x, y), h=rng.uniform(9.0, 11.5) * S, r=1.2 * S)
grass_drifts(None, area=lambda x, y: -1.0 if built(x, y, 0.0) else 0.4,
             size=0.024, density=0.9, cap=300, seed=17, colours=('#a99c5c', '#b9ac6c', '#97894f'), avoid=built)
SPOTS = [(-1.5, -6.0, Z0), (2.4, -4.8, 0.12), (4.0, -14.0), (-6.5, -19.0), (0.8, -22.5), (-9.5, -6.5), (11.0, -5.5), (-26.0, -10.0), (-25.0, -3.0),
         (16.5, -20.0), (-12.0, -25.5), (0.5, 3.5, Z0)]
K.people(SPOTS, 1.7 * S / 0.077, seed=5)

# ------------------------------------------------------------------ everything gathered by material
K.build({'sdBrick': M['sdBrick'], 'sdRuin': M['sdRuin'], 'sdMarble': M['sdMarble'], 'sdColGrey': M['sdColGrey'], 'sdColRose': M['sdColRose'],
         'sdColWhite': M['sdColWhite'], 'sdShade': M['sdShade'], 'sdPaving': M['sdPaving'], 'sdMosaicR': M['sdMosaicR'], 'sdMosaicO': M['sdMosaicO'],
         'sdMosaicB': M['sdMosaicB']}, name='sardis')
for role, blobs in LEAVES.items():
    blob_cloud(f'{role}Acanthus', M[role], blobs, subdivisions=1)
R = Matrix.Rotation(math.radians(-24.0), 4, 'Z')                                             # the court's front turned to the camera
for ob in bpy.data.objects:
    if ob.type == 'MESH':
        ob.matrix_world = R @ ob.matrix_world
render('sardis')
