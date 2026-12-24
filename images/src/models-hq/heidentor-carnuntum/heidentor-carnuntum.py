# The Heidentor at Carnuntum (the Danube Limes) in the high-quality look (hq.py, parts.py), laid out in metres
# about the monument's middle, turned so its standing arch faces the camera. The four-way triumphal arch of
# the 350s as it stands: the two piers that still rise their full height, joined by the round arch over the
# passage, of rubble and mortar with their impost cornices, putlog holes and the stubs of the vaults that
# once ran forward, the masonry over the arch broken off in a ragged top; the two front piers worn down to
# stumps; the statue's pedestal in the middle on its plinth. Round it the mown lawn and its gravel path
# from the edge, tussock grass in drifts on the meadow beyond, trees grouped behind, and visitors.
# Run: blender -b --factory-startup -P heidentor-carnuntum.py -- heidentor-carnuntum-1024.png 1024 heidentor-carnuntum.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood, grass_drifts
from mathutils import noise as mnoise

setup()
rng = random.Random(354)
PL = Plan(1.494 / 20.5)
S = PL.S
K = Kit(PL)

TH = math.radians(-32.0)                                              # the arch's face square to the camera
CT, SN = math.cos(TH), math.sin(TH)


def P2(a, b):
    return (a * CT - b * SN, a * SN + b * CT)


def N2(na, nb):
    return (na * CT - nb * SN, na * SN + nb * CT)


def rect(a0, a1, b0, b1):
    return [P2(a0, b0), P2(a1, b0), P2(a1, b1), P2(a0, b1)]


# ------------------------------------------------------------------ materials
M['htStone'] = cavity(rubble('htStone', '#b3a68e', '#8a7f6e', 0.5, 0.28, S, vary='#a09379'), 0.04, 0.45)
M['htStone2'] = cavity(rubble('htStone2', '#a69a83', '#857a69', 0.45, 0.25, S, vary='#958972'), 0.04, 0.45)
M['htDress'] = cavity(material('htDress', '#c9bda4', 0.85, vary='#b8ab91', vary_scale=1.0 / (1.0 * S), bump=0.3, bump_scale=1.0 / (0.08 * S)), 0.03, 0.5)
M['htDark'] = material('htDark', '#3b342c', 0.9)
M['htGravel'] = material('htGravel', '#cbbfa5', 0.95, vary='#bdb094', vary_scale=1.0 / (1.5 * S), bump=0.3, bump_scale=1.0 / (0.04 * S))
M['htLawn'] = material('htLawn', '#78a84a', 0.9, vary='#6d9c43', vary_scale=1.0 / (3.0 * S), bump=0.3, bump_scale=1.0 / (0.05 * S))
M['htSign'] = material('htSign', '#5b4532', 0.8)

# ------------------------------------------------------------------ the ground: the lawn round it, the path in
LAWN_R = 12.5
slab('lawn', M['htLawn'], [PL.xy(*P2(LAWN_R * math.cos(2 * math.pi * k / 64), LAWN_R * math.sin(2 * math.pi * k / 64))) for k in range(64)],
     G - 0.004, G + 0.02 * S, margin=0.02)
ring = [P2((LAWN_R + 0.05) * math.cos(2 * math.pi * k / 64), (LAWN_R + 0.05) * math.sin(2 * math.pi * k / 64)) for k in range(64)]
inner = [P2((LAWN_R - 1.4) * math.cos(2 * math.pi * k / 64), (LAWN_R - 1.4) * math.sin(2 * math.pi * k / 64)) for k in range(64)]
for k in range(64):
    j = (k + 1) % 64
    slab(f'pathRing{k}', M['htGravel'], [PL.xy(*p) for p in (inner[k], inner[j], ring[j], ring[k])], G + 0.01 * S, G + 0.05 * S, margin=0.02)
slab('pathIn', M['htGravel'], [PL.xy(*p) for p in rect(-0.9, 0.9, -30.0, -LAWN_R + 0.6)], G - 0.004, G + 0.043 * S, margin=0.006)
slab('pathCross', M['htGravel'], [PL.xy(*p) for p in rect(-0.9, 0.9, -LAWN_R + 1.0, -8.4)], G + 0.01 * S, G + 0.043 * S, margin=0.02)


# ------------------------------------------------------------------ helpers
def ragged(role, a0, a1, b0, b1, z, amp, seed, lean=(0.0, 0.0)):
    """A broken-off top over a pier or a wall: one rough surface of crumbled masonry, higher where `lean`
    points (the masonry still standing to the arch), worn down at its edges, its sides dropping into
    the pier below."""
    a0, a1, b0, b1 = a0 + 0.04, a1 - 0.04, b0 + 0.04, b1 - 0.04        # a hair inside the faces below, so no face lies on another
    na, nb = max(5, int((a1 - a0) / 0.4)), max(5, int((b1 - b0) / 0.4))
    bm = K.bm(role)
    grid = []
    for i in range(na + 1):
        row = []
        for j in range(nb + 1):
            ta, tb = i / na - 0.5, j / nb - 0.5
            a, b = a0 + (a1 - a0) * (ta + 0.5), b0 + (b1 - b0) * (tb + 0.5)
            edge = 1.0 - 2.0 * max(abs(ta), abs(tb))
            n1 = mnoise.noise(Vector((a * 0.55, b * 0.55, seed * 1.7)))
            n2 = mnoise.noise(Vector((a * 1.9, b * 1.9, seed * 3.1)))
            h = amp * (0.55 + 0.5 * n1 + 0.18 * n2) * (0.45 + 0.55 * edge ** 0.5) + lean[0] * ta + lean[1] * tb
            row.append(bm.verts.new(PL.p(*P2(a, b), z + max(0.05, h))))
        grid.append(row)
    for i in range(na):
        for j in range(nb):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    loop = [grid[i][0] for i in range(na + 1)] + [grid[na][j] for j in range(1, nb + 1)] + [grid[i][nb] for i in range(na - 1, -1, -1)] + [grid[0][j] for j in range(nb - 1, 0, -1)]
    foot = [bm.verts.new((v.co.x, v.co.y, PL.p(0.0, 0.0, z - 0.4).z)) for v in loop]
    for k in range(len(loop)):
        k2 = (k + 1) % len(loop)
        bm.faces.new((loop[k], foot[k], foot[k2], loop[k2]))
    bm.faces.new(list(reversed(foot)))


def putlogs(a0, a1, b, nb, z0, z1, seed):
    """The square holes the builders' scaffolding left, in rows up a face."""
    lr = random.Random(seed)
    x, y = N2(0.0, nb)
    for z in [z0 + k * 1.6 for k in range(int((z1 - z0) / 1.6) + 1)]:
        for a in (a0 + 0.9, 0.5 * (a0 + a1), a1 - 0.9):
            if lr.random() < 0.75:
                px, py = P2(a + lr.uniform(-0.2, 0.2), b)
                K.opening('dark', px, py, z, 0.3, 0.3, x, y, 'rect', 0.12)


# ------------------------------------------------------------------ the standing piers and their arch
HALF, PIER = 7.3, 4.4                                                 # the square's half-side, a pier's side
IN = HALF - PIER                                                      # the passage's half-width
SPRING, TOP = 8.2, 13.4
for sa in (-1.0, 1.0):
    a0, a1 = sorted((sa * IN, sa * HALF))
    b0, b1 = IN, HALF
    K.solid('stone', rect(a0, a1, b0, b1), -0.2, TOP)
    K.band('dress', rect(a0, a1, b0, b1), -0.2, 0.9, 0.35)           # the footing
    K.band('dress', rect(a0, a1, b0, b1), SPRING - 0.55, SPRING, 0.3)  # the impost cornice where the arches spring
    K.band('dress', rect(a0, a1, b0, b1), SPRING - 0.85, SPRING - 0.55, 0.15)
    ragged('stone2', a0, a1, b0, b1, TOP, 1.6, 11 + int(sa), lean=(-sa * 0.8, 0.6))
    # the stub of the vault that ran forward, broken off the pier's front face
    K.side_prism('stone2', *P2(0.5 * (a0 + a1), b0), *N2(0.0, -1.0), PIER - 0.4,
                 [(-0.2, SPRING), (0.6, SPRING), (0.95, SPRING + 1.1), (0.7, SPRING + 2.0), (0.3, SPRING + 2.6), (-0.2, SPRING + 2.8)])
    # and the side arch's stub on the outer face
    K.side_prism('stone2', *P2(a0 if sa < 0 else a1, 0.5 * (b0 + b1)), *N2(sa, 0.0), PIER - 0.6,
                 [(-0.2, SPRING), (0.5, SPRING), (0.8, SPRING + 1.2), (0.4, SPRING + 2.1), (-0.2, SPRING + 2.4)])
    putlogs(a0, a1, b0, -1.0, 2.2, 11.5, 20 + int(sa))
    for z in (3.0, 6.0, 11.0):                                        # courses of dressed stone binding the rubble
        K.band('dress', rect(a0, a1, b0, b1), z, z + 0.22, 0.03)
# the arch over the passage and the masonry over it, broken off
bm = K.bm('stone')
R_IN, R_OUT = IN, IN + 1.5
steps = 18
front, back = [], []
for b, lst in ((IN + 0.03, front), (HALF - 0.03, back)):
    pts = [(R_OUT * math.cos(math.pi * k / steps), SPRING + R_OUT * math.sin(math.pi * k / steps)) for k in range(steps + 1)]
    pts += [(R_IN * math.cos(math.pi * k / steps), SPRING + R_IN * math.sin(math.pi * k / steps)) for k in range(steps, -1, -1)]
    lst.extend(bm.verts.new(PL.p(*P2(a, b), z)) for a, z in pts)
add_prism(bm, front, back)
K.solid('stone', rect(-IN - 0.1, IN + 0.1, IN + 0.05, HALF - 0.05), SPRING + R_IN + 0.3, TOP - 0.4)
DL = 0.42 * math.pi / steps
for k in range(steps + 1):                                            # the arch's voussoirs, dressed, round its face
    if k % 2:
        continue
    a = math.pi * k / steps
    wedge = [(R_IN * math.cos(a - DL), SPRING + R_IN * math.sin(a - DL)), (R_IN * math.cos(a + DL), SPRING + R_IN * math.sin(a + DL)),
             ((R_IN + 1.0) * math.cos(a + DL), SPRING + (R_IN + 1.0) * math.sin(a + DL)), ((R_IN + 1.0) * math.cos(a - DL), SPRING + (R_IN + 1.0) * math.sin(a - DL))]
    K.relief('dress', *P2(0.0, IN), *N2(0.0, -1.0), -0.1, 0.12, [(max(-R_IN - 1.0, min(R_IN + 1.0, u)), max(SPRING, z)) for u, z in wedge])
ragged('stone2', -IN - 0.1, IN + 0.1, IN + 0.1, HALF - 0.1, TOP - 0.4, 1.3, 31, lean=(0.0, 0.4))

# ------------------------------------------------------------------ the front piers, worn down to stumps
for sa, h, seed in ((-1.0, 2.3, 41), (1.0, 1.4, 42)):
    a0, a1 = sorted((sa * IN, sa * HALF))
    b0, b1 = -HALF, -IN
    K.solid('stone', rect(a0, a1, b0, b1), -0.2, h)
    K.band('dress', rect(a0, a1, b0, b1), -0.2, 0.7, 0.3)
    ragged('stone2', a0, a1, b0, b1, h, 1.1, seed, lean=(0.0, 0.7))
    for k in range(4):                                                # fallen blocks beside them
        x, y = sa * (HALF + rng.uniform(0.8, 2.4)), -HALF + rng.uniform(0.5, 4.0)
        K.turned_box('stone2', *P2(x, y), rng.uniform(0.6, 1.1), rng.uniform(0.4, 0.8), -0.1, rng.uniform(0.3, 0.6), TH + rng.uniform(0, 1.5))

# ------------------------------------------------------------------ the statue's pedestal in the middle
K.solid('dress', rect(-1.6, 1.6, -1.6, 1.6), -0.2, 0.5)
K.solid('stone', rect(-1.2, 1.2, -1.2, 1.2), 0.4, 2.3)
K.band('dress', rect(-1.2, 1.2, -1.2, 1.2), 2.1, 2.5, 0.25)
K.band('dress', rect(-1.2, 1.2, -1.2, 1.2), 0.4, 0.75, 0.18)
# an information board by the path
K.turned_box('sign', *P2(1.8, -10.6), 0.12, 0.12, -0.1, 1.0, TH)
K.turned_box('sign', *P2(2.8, -10.6), 0.12, 0.12, -0.1, 1.0, TH)
K.solid('sign', rect(1.6, 3.0, -10.75, -10.45), 0.9, 1.9)

# ------------------------------------------------------------------ the meadow: tussock drifts beyond the lawn, trees grouped behind
BACK = (math.sin(math.radians(32.0)), math.cos(math.radians(32.0)))


def meadow(x, y):
    r = math.hypot(x, y)
    return min(r - (LAWN_R + 0.8) * S, 1.47 - r) * 8.0 if abs(plan_a(x, y)) > 1.6 * S or plan_b(x, y) > 0 else -1.0


def plan_a(x, y):
    return x * CT + y * SN


def plan_b(x, y):
    return -x * SN + y * CT


def grove(x, y):
    r = math.hypot(x, y)
    g = max(1.0 - math.hypot(x - gx, y - gy) / gr for gx, gy, gr in GROVES)
    return min(g, (1.47 - r) * 8.0, (r - (LAWN_R + 1.2) * S) * 8.0)


GROVES = [(P2(-9.0, 16.0)[0] * S, P2(-9.0, 16.0)[1] * S, 4.2 * S), (P2(8.5, 16.5)[0] * S, P2(8.5, 16.5)[1] * S, 3.6 * S),
          (P2(17.0, 6.0)[0] * S, P2(17.0, 6.0)[1] * S, 2.6 * S)]
wood(None, grove, kind='broadleaf', size=0.2, density=1.0, cap=16, seed=354, gaps=0.1)
grass_drifts(None, meadow, size=0.05, density=1.0, cap=260, seed=355)

# ------------------------------------------------------------------ visitors
SPOTS = [(-0.3, -11.8), (-10.6, -3.6), (10.9, 2.4), (-1.2, 5.6), (1.6, -4.4)]
K.people([P2(a, b) for a, b in SPOTS], PL.people_scale(1.5), seed=354)

K.build({'stone': M['htStone'], 'stone2': M['htStone2'], 'dress': M['htDress'], 'dark': M['htDark'], 'sign': M['htSign']})
render('heidentor-carnuntum')
