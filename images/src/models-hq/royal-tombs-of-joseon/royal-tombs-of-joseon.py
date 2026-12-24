# The Royal Tombs of Joseon, built to the HQ standard (hq.py, parts.py, scenery.py), drawn as Seonjeongneung
# (King Seongjong's, Seoul) laid out up its axis: the red spiked hongsalmun gate, the stone bowing platform
# beside it, the raised stone spirit path to the T-shaped shrine (jeongjagak) on its stone platform, red
# pillars, latticed doors, painted beams and brackets under a hip-and-gable roof of grey tiles, the stele
# pavilion and the guard house; up the hill behind, the terraces of the tomb: stone soldiers and officials with
# their horses, the lantern, the pillars and the offering table, and the round grass mound on its carved stone
# screen inside a stone balustrade, ringed by stone sheep and tigers, the horseshoe bank behind it; the lawn,
# the pines round about, visitors.
# Run: blender -b --factory-startup -P royal-tombs-of-joseon.py -- out.png 1024 out.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts
from mathutils import Vector, noise as mnoise

setup(base=False)
rng = random.Random(1495)
R = 31.0
ORIGIN = (0.0, 11.4)                                                  # the plan point (metres) on the tile's middle

AV = math.atan2(0.73, 0.68)
VX, VY = math.cos(AV), math.sin(AV)                                   # away from the camera
UX, UY = VY, -VX                                                      # to the right on screen
PHI = math.radians(-14.0)                                             # the axis turned a little, for a three-quarter view
AX, AY = math.cos(PHI) * UX + math.sin(PHI) * VX, math.cos(PHI) * UY + math.sin(PHI) * VY
BX, BY = -AY, AX


class RPlan(Plan):
    """The plan laid out in metres across the axis (x) and up it to the tomb (y), turned onto the tile."""

    def p(self, x, y, z=0.0):
        x, y = x - ORIGIN[0], y - ORIGIN[1]
        return Vector(((x * AX + y * BX) * self.S, (x * AY + y * BY) * self.S, G + z * self.S))

    def xy(self, x, y):
        x, y = x - ORIGIN[0], y - ORIGIN[1]
        return ((x * AX + y * BX) * self.S, (x * AY + y * BY) * self.S)

    def opening(self, lst, x, y, z, w, h, nx, ny, shape='rect'):
        super().opening(lst, x, y, z, w, h, nx * AX + ny * BX, nx * AY + ny * BY, shape)


PL = RPlan(1.494 / R)
S = PL.S
K = Kit(PL)


def loc(x, y):
    return ((x * AX + y * AY) / S + ORIGIN[0], (x * BX + y * BY) / S + ORIGIN[1])


def nz(x, y, f, s):
    return mnoise.noise(Vector((x * f, y * f, s)))


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ------------------------------------------------------------------ the ground: the lawn, the hill rising behind the shrine, the tomb's three terraces, the horseshoe bank
MC = (0.0, 27.0)                                                      # the mound's centre
T_LOW, T_MID, T_UP = 5.0, 5.6, 6.2                                    # the terraces' levels
Y_LOW, Y_MID, Y_UP = 10.0, 13.5, 17.0                                 # where each begins


def h_m(x, y):
    hill = T_UP * sst(4.0, 18.0, y) * (1.0 - sst(18.0, 30.0, abs(x)))
    if y > Y_LOW:
        terr = T_LOW + (T_MID - T_LOW) * sst(Y_MID - 0.15, Y_MID + 0.15, y) + (T_UP - T_MID) * sst(Y_UP - 0.15, Y_UP + 0.15, y)
    else:
        terr = T_LOW * sst(4.0, Y_LOW, y)
    wx = 1.0 - sst(11.0, 15.0, abs(x))
    z = wx * terr + (1.0 - wx) * hill
    d = math.hypot(x - MC[0], y - MC[1])                              # the horseshoe bank round the mound's back and sides
    z += 1.9 * math.exp(-((d - 13.5) / 2.3) ** 2) * sst(MC[1] - 4.0, MC[1] + 1.0, y) * wx
    return z


def h_land(x, y):
    u, v = loc(x, y)
    return h_m(u, v) * S * (1.0 - sst(1.26, 1.44, math.hypot(x, y)))


HG = -17.0                                                           # the hongsalmun gate
GH = (-12.0, -4.0)                                                    # the guard house, beside the shrine
SHRINE_FRONT = -10.6                                                  # the shrine platform's front


def on_path(u, v):
    """The spirit path's stones: from the gate to the shrine."""
    return abs(u) < 1.9 and HG - 0.5 < v < SHRINE_FRONT


def on_walk(x, y, u, v):
    """The gravel walk: up from the park's edge to the gate, round the shrine to the guard house."""
    fade = math.hypot(x, y) < 1.28 + 0.05 * nz(x, y, 8.0, 1.1)
    if v < HG and abs(u - 0.5 * (HG - v) * 0.18) < 2.2 + 0.3 * nz(x, y, 30.0, 0.3) and fade:
        return True
    return abs(v - GH[1]) < 1.6 and -16.0 < u < -7.0


# ------------------------------------------------------------------ materials
M['jsRed'] = cavity(material('jsRed', '#a3382c', 0.6, vary='#983228', vary_scale=1.0 / (0.6 * S), bump=0.05), 0.02, 0.5)
M['jsGreen'] = cavity(material('jsGreen', '#3f8268', 0.6, vary='#397a61', vary_scale=1.0 / (0.6 * S)), 0.02, 0.5)
M['jsBlue'] = material('jsBlue', '#3b6688', 0.6)
M['jsOchre'] = material('jsOchre', '#d2a24c', 0.6)
M['jsPlaster'] = cavity(material('jsPlaster', '#eee8da', 0.85, vary='#e5dfd0', vary_scale=1.0 / (1.0 * S), bump=0.05, bump_scale=1.0 / (0.05 * S)), 0.02, 0.4)
M['jsTile'] = cavity(banded(material('jsTile', '#5c5f62', 0.6, vary='#505356', vary_scale=1.0 / (1.0 * S), bump=0.15, bump_scale=1.0 / (0.05 * S)), 'Z',
                            0.314 / (0.25 * S), strength=0.35), 0.03, 0.5)
M['jsRidge'] = material('jsRidge', '#e7e3d9', 0.8)
M['jsGranite'] = cavity(masonry('jsGranite', '#c3beb2', '#a29d91', scale=1.0 / (0.7 * S), rough=0.8, vary='#bab5a9'), 0.02, 0.5)
M['jsStone'] = cavity(material('jsStone', '#bcb7ab', 0.8, vary='#b1aca0', vary_scale=1.0 / (0.4 * S), bump=0.3, bump_scale=1.0 / (0.05 * S)), 0.02, 0.6)
M['jsWood'] = cavity(material('jsWood', '#8a5a3c', 0.7, vary='#7d5136', vary_scale=1.0 / (0.5 * S)), 0.02, 0.5)
M['jsDark'] = material('jsDark', '#3a3430', 0.8)
M['jsMound'] = material('jsMound', '#6a9445', 0.9, vary='#729c4b', vary_scale=1.0 / (2.0 * S), bump=0.4, bump_scale=1.0 / (0.05 * S))
M['jsBark'] = material('jsBark', '#7a4b33', 0.9)


class Grounds:
    order = 5

    def __init__(self):
        self.i_path = land.mat(cavity(masonry('jsPath', '#c9c4b8', '#9f9a8e', scale=1.0 / (0.9 * S), rough=0.8, vary='#bfbaae'), 0.02, 0.5))
        self.i_walk = land.mat(material('jsWalk', '#cdbf9f', 0.95, vary='#c0b292', vary_scale=1.0 / (2.0 * S), bump=0.4, bump_scale=1.0 / (0.06 * S)))
        self.i_terr = land.mat(material('jsTerr', '#6b9446', 0.92, vary='#76a04e', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.05 * S)))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        u, v = loc(x, y)
        if on_path(u, v):
            return self.i_path
        if on_walk(x, y, u, v):
            return self.i_walk
        if abs(u) < 11.0 and Y_LOW <= v < 41.0:
            return self.i_terr
        return 0                                                      # grass, never the earth shade, on the steep fall at the rim

    def clear(self, x, y, r):
        u, v = loc(x, y)
        rr = r / S
        if abs(u) < 12.5 + rr and HG - 4.0 - rr < v < 41.0 + rr:
            return False
        if 6.0 - rr < u < 16.0 + rr and -12.0 - rr < v < 2.0 + rr:
            return False
        if -18.0 - rr < u < -6.0 + rr and GH[1] - 4.0 - rr < v < GH[1] + 4.0 + rr:
            return False
        return not on_walk(x, y, u, v)

    def dress(self):
        return None


land = Land(base=h_land, grass=('#5f8c3f', '#6a9646'), earth='#6c5d44', cut='#5f523e')
land.add(Grounds())
land.build(rings=380, segs=1140)


# ------------------------------------------------------------------ helpers: pillars on their stone bases, painted beams, bracket clusters, latticed doors
def pillars(pts, z0, h, r, name):
    for k, (x, y) in enumerate(pts):
        cylinder(f'{name}{k}', M['jsRed'], r * S, h * S, PL.p(x, y, z0), segs=14)
        lathe(f'{name}Base{k}', M['jsGranite'], [(r * 1.8 * S, 0.0), (r * 1.8 * S, 0.22 * S), (r * 1.3 * S, 0.32 * S), (0.0, 0.32 * S)], PL.p(x, y, z0 - 0.05),
              segs=14)


def beams(ring, z):
    K.band('green', offset_outline(ring, -0.18), z, z + 0.38, 0.34)
    K.band('ochre', offset_outline(ring, -0.18), z + 0.38, z + 0.44, 0.38)
    K.band('green', offset_outline(ring, -0.18), z + 0.44, z + 0.8, 0.41)


def brackets(ring, z, step=1.5):
    """The bracket clusters over the pillar heads and between them (ikgong): stacked arms, painted."""
    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
        L = math.hypot(bx - ax, by - ay)
        n = max(1, int(L / step))
        a = math.atan2(by - ay, bx - ax)
        for k in range(n + 1):
            x, y = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
            for role, w, d, z0, z1 in (('green', 0.36, 0.8, 0.0, 0.22), ('blue', 0.46, 1.1, 0.22, 0.4), ('green', 0.58, 1.45, 0.4, 0.6)):
                K.turned_box(role, x, y, w, d, z + z0, z + z1, a)


def lattice_door(x, y, z, w, h, nx, ny):
    """A pair of doors in their frame: real bars crossing over the door's paper, standing proud."""
    K.opening('plaster', x, y, z, w, h, nx, ny, 'rect', 0.06)
    K.relief('red', x, y, nx, ny, -0.05, 0.12, [(-w / 2 - 0.12, z), (-w / 2, z), (-w / 2, z + h), (-w / 2 - 0.12, z + h)])
    K.relief('red', x, y, nx, ny, -0.05, 0.12, [(w / 2, z), (w / 2 + 0.12, z), (w / 2 + 0.12, z + h), (w / 2, z + h)])
    K.relief('red', x, y, nx, ny, -0.05, 0.12, [(-w / 2 - 0.12, z + h), (w / 2 + 0.12, z + h), (w / 2 + 0.12, z + h + 0.12), (-w / 2 - 0.12, z + h + 0.12)])
    K.relief('red', x, y, nx, ny, -0.05, 0.12, [(-0.05, z), (0.05, z), (0.05, z + h), (-0.05, z + h)])
    ax, ay = -ny, nx
    for k in range(1, 6):
        o = -w / 2 + w * k / 6
        if abs(o) > 0.08:
            K.opening('wood', x + ax * o, y + ay * o, z + h * 0.28, 0.05, h * 0.68, nx, ny, 'rect', 0.1)
    for k in range(1, 8):
        K.opening('wood', x, y, z + h * 0.28 + h * 0.68 * k / 8 - 0.025, w, 0.05, nx, ny, 'rect', 0.1)
    K.opening('wood', x, y, z + 0.08, w, h * 0.2, nx, ny, 'rect', 0.09)


# ------------------------------------------------------------------ the jeongjagak: a T of a hall and its bay towards the tomb, on a stone platform
FY0, FY1, FX = -9.0, -3.0, 6.0                                        # the front hall's pillar lines
SX, SY1 = 2.4, 2.6                                                    # the bay behind it
PZ = 1.1                                                              # the platform's height
FL = PZ + 0.1
CH = 3.8                                                              # the pillars' height
T_OUT = [(-FX - 1.5, FY0 - 1.6), (FX + 1.5, FY0 - 1.6), (FX + 1.5, FY1 + 1.5), (SX + 1.4, FY1 + 1.5), (SX + 1.4, SY1 + 1.4), (-SX - 1.4, SY1 + 1.4),
         (-SX - 1.4, FY1 + 1.5), (-FX - 1.5, FY1 + 1.5)]
K.solid('granite', T_OUT, -0.6, PZ)
K.band('stone', T_OUT, PZ - 0.16, PZ, 0.1)
for sx in (-1, 1):                                                    # the stairs up its front at either side
    x0 = sx * 3.9
    for k in range(5):
        y0 = FY0 - 1.6 - 1.4 + k * 0.28
        K.box('granite', x0 - 0.9, y0, x0 + 0.9, FY0 - 1.6 + 0.02, -0.3, PZ * (k + 1) / 5)
    for e in (-1.05, 1.05):
        K.prism_x('stone', x0 + e - 0.12, x0 + e + 0.12, [(FY0 - 3.0, -0.2), (FY0 - 1.5, -0.2), (FY0 - 1.5, PZ + 0.25), (FY0 - 3.0, 0.3)])
K.box('stone', -FX - 0.8, FY0 - 0.8, FX + 0.8, FY1 + 0.8, PZ - 0.05, FL)
K.box('stone', -SX - 0.7, FY1, SX + 0.7, SY1 + 0.7, PZ - 0.05, FL + 0.01)
HALL = [(x, y) for x in (-FX, -FX / 3, FX / 3, FX) for y in (FY0, FY1)] + [(-FX, (FY0 + FY1) / 2), (FX, (FY0 + FY1) / 2)]
STEM = [(x, y) for x in (-SX, SX) for y in (FY1 + (SY1 - FY1) / 2, SY1)]
pillars(HALL + STEM, FL, CH, 0.27, 'jsPillar')
for xa, xb in zip((-FX, -FX / 3, FX / 3), (-FX / 3, FX / 3, FX)):      # the front's three pairs of latticed doors
    lattice_door((xa + xb) / 2, FY0 + 0.05, FL, xb - xa - 0.75, CH - 1.0, 0.0, -1.0)
    K.box('green', xa + 0.27, FY0 - 0.06, xb - 0.27, FY0 + 0.14, FL + CH - 0.98, FL + CH - 0.6)
for sx in (-1, 1):                                                    # the side and back walls: plaster between red posts and rails
    K.box('plaster', sx * FX - 0.1, FY0 + 0.27, sx * FX + 0.1, FY1 - 0.27, FL, FL + CH - 0.6)
    K.box('red', sx * FX - 0.14, FY0 + 0.27, sx * FX + 0.14, FY1 - 0.27, FL + 1.0, FL + 1.18)
    K.box('plaster', sx * (FX / 3 + 0.27), FY1 - 0.1, sx * (FX - 0.27), FY1 + 0.1, FL, FL + CH - 0.6)
    K.box('plaster', sx * (SX + 0.27), FY1 - 0.1, sx * (FX / 3 - 0.27), FY1 + 0.1, FL, FL + CH - 0.6)
RING = rect(-FX, FY0, FX, FY1)
beams(RING, FL + CH - 0.8)
brackets(RING, FL + CH, step=2.0)
SRING = [(-SX, FY1), (SX, FY1), (SX, SY1), (-SX, SY1)]
K.band('green', offset_outline(SRING, -0.18), FL + CH - 0.8, FL + CH - 0.4, 0.34)
K.band('ochre', offset_outline(SRING, -0.18), FL + CH - 0.4, FL + CH - 0.34, 0.37)
K.box('green', -FX - 0.9, FY0 - 0.9, FX + 0.9, FY1 + 0.9, FL + CH + 0.6, FL + CH + 0.75)
RZ = FL + CH + 0.75
K.east_roof('jsHallRoof', M['jsTile'], 0.0, (FY0 + FY1) / 2, RZ, 16.4, 9.6, 9.0, 3.6, 0.75, ridge_h=0.7, roll_r=0.1, roll_step=0.55, gable=0.5,
            gable_mat=M['jsGreen'], ends='chiwen', ends_mat=M['jsRidge'])
SR = RZ + 0.2                                                         # the bay's own gabled roof, running back into the hall's
for k, (w_, z_, role) in enumerate(((4.3, 0.0, 'tile'), (4.0, 0.22, 'tile'))):
    K.prism_y(role, FY1 + 1.0, SY1 + 1.3, [(-w_, SR - 0.3 + z_), (w_, SR - 0.3 + z_), (0.0, SR + 2.5 + z_)])
K.box('ridge', -0.3, FY1 + 1.0, 0.3, SY1 + 1.3, SR + 2.55, SR + 2.95)
K.prism_y('green', SY1 + 1.18, SY1 + 1.32, [(-3.0, SR + 0.05), (3.0, SR + 0.05), (0.0, SR + 2.1)])
for sx in (-1, 1):                                                    # the bay's rafter ends, standing out under its eaves
    for k in range(6):
        y = FY1 + 1.3 + k * (SY1 - FY1 - 0.2) / 5
        K.box('green', sx * (SX + 0.2) - 0.12, y - 0.12, sx * (SX + 1.2) + 0.12, y + 0.12, SR - 0.62, SR - 0.4)

# ------------------------------------------------------------------ the stele pavilion and the guard house
BP = (11.0, -5.0)
K.box('granite', BP[0] - 3.2, BP[1] - 3.2, BP[0] + 3.2, BP[1] + 3.2, -0.5, 0.7)
pillars([(BP[0] + sx * 2.0, BP[1] + sy * 2.0) for sx in (-1, 1) for sy in (-1, 1)], 0.7, 3.0, 0.22, 'jsBiPillar')
for sx in (-1, 1):
    K.box('plaster', BP[0] + sx * 2.0 - 0.08, BP[1] - 1.78, BP[0] + sx * 2.0 + 0.08, BP[1] + 1.78, 0.7, 3.1)
K.box('plaster', BP[0] - 1.78, BP[1] + 1.92, BP[0] + 1.78, BP[1] + 2.08, 0.7, 3.1)
lattice_door(BP[0], BP[1] - 2.0, 0.7, 2.6, 2.4, 0.0, -1.0)
beams(rect(BP[0] - 2.0, BP[1] - 2.0, BP[0] + 2.0, BP[1] + 2.0), 3.7 - 0.8)
brackets(rect(BP[0] - 2.0, BP[1] - 2.0, BP[0] + 2.0, BP[1] + 2.0), 3.7, step=2.0)
K.box('green', BP[0] - 2.8, BP[1] - 2.8, BP[0] + 2.8, BP[1] + 2.8, 4.3, 4.42)
K.east_roof('jsBiRoof', M['jsTile'], BP[0], BP[1], 4.42, 6.6, 6.2, 2.4, 2.6, 0.55, ridge_h=0.5, roll_r=0.09, roll_step=0.5, gable=0.55,
            gable_mat=M['jsGreen'])
K.box('granite', GH[0] - 3.6, GH[1] - 2.2, GH[0] + 3.6, GH[1] + 2.2, -0.4, 0.45)
K.box('plaster', GH[0] - 3.0, GH[1] - 1.6, GH[0] + 3.0, GH[1] + 1.6, 0.45, 2.9)
for gx in (-3.0, -1.0, 1.0, 3.0):
    K.box('wood', GH[0] + gx - 0.14, GH[1] - 1.72, GH[0] + gx + 0.14, GH[1] - 1.56, 0.45, 2.9)
K.box('wood', GH[0] - 3.0, GH[1] - 1.72, GH[0] + 3.0, GH[1] - 1.56, 2.6, 2.9)
for gx in (-2.0, 2.0):
    lattice_door(GH[0] + gx, GH[1] - 1.6, 0.45, 1.4, 1.9, 0.0, -1.0)
K.east_roof('jsGuardRoof', M['jsTile'], GH[0], GH[1], 2.9, 8.2, 4.8, 5.4, 1.9, 0.4, ridge_h=0.45, roll_r=0.08, roll_step=0.5, gable=0.6,
            gable_mat=M['jsPlaster'])

# ------------------------------------------------------------------ the hongsalmun: red posts, two beams, the spikes over them, the taegeuk and trident; the bowing platform
HW = 4.6
for sx in (-1, 1):
    cylinder(f'jsGatePost{sx}', M['jsRed'], 0.24 * S, 7.6 * S, PL.p(sx * HW, HG, -0.4), segs=14)
    K.box('granite', sx * HW - 0.55, HG - 0.55, sx * HW + 0.55, HG + 0.55, -0.3, 0.45)
    K.blob('red', sx * HW, HG, 7.35, 0.26, 1.0)
for z0 in (5.2, 6.3):
    K.box('red', -HW - 0.3, HG - 0.16, HW + 0.3, HG + 0.16, z0, z0 + 0.32)
for k in range(17):                                                   # the arrow spikes
    x = -HW + 0.45 + k * (2 * HW - 0.9) / 16
    if abs(x) < 0.7:
        continue
    K.box('red', x - 0.07, HG - 0.07, x + 0.07, HG + 0.07, 5.2, 7.5)
    K.relief('red', x, HG, 0.0, -1.0, -0.07, 0.07, [(-0.11, 7.5), (0.11, 7.5), (0.0, 7.95)])
disc_r = 0.6                                                          # the taegeuk: its two halves, red over blue, standing proud of a red ring
for half, role in ((0, 'red'), (1, 'blue')):
    pts = [(0.0, 6.9)] + [(disc_r * math.cos(math.pi * (half + k / 16)), 6.9 + disc_r * math.sin(math.pi * (half + k / 16))) for k in range(17)]
    K.relief(role, 0.0, HG, 0.0, -1.0, -0.12, 0.14, pts[::-1] if half == 0 else pts)
K.relief('ochre', 0.0, HG, 0.0, -1.0, -0.1, 0.1, [(-0.06, 7.5), (0.06, 7.5), (0.06, 8.6), (-0.06, 8.6)])
for e in (-0.3, 0.0, 0.3):
    K.relief('ochre', 0.0, HG, 0.0, -1.0, -0.1, 0.1, [(e - 0.05, 8.2), (e + 0.05, 8.2), (e + 0.05, 8.75), (e, 8.95), (e - 0.05, 8.75)])
K.relief('ochre', 0.0, HG, 0.0, -1.0, -0.1, 0.1, [(-0.35, 8.15), (0.35, 8.15), (0.35, 8.25), (-0.35, 8.25)])
K.box('granite', 6.2, HG + 1.0, 8.8, HG + 3.6, -0.3, 0.38)           # the baewi, where the king bowed
K.band('stone', rect(6.2, HG + 1.0, 8.8, HG + 3.6), 0.24, 0.38, 0.06)

# the spirit path: the higher way for the spirit, the lower for the king, kerbed in stone
K.box('granite', -1.8, HG - 0.4, 0.0, SHRINE_FRONT - 0.2, -0.3, 0.26)
K.box('granite', 0.06, HG - 0.4, 1.8, SHRINE_FRONT - 0.2, -0.3, 0.14)
for x0, x1, zt in ((-1.95, -1.8, 0.3), (1.8, 1.95, 0.18)):
    K.box('stone', x0, HG - 0.4, x1, SHRINE_FRONT - 0.2, -0.3, zt)


# ------------------------------------------------------------------ the tomb: kerbs to the terraces, the soldiers, officials and horses, lantern, pillars, table
def kerb(y, z, half=10.6):
    K.box('stone', -half, y - 0.2, half, y + 0.2, z - 0.5, z + 0.12)


kerb(Y_MID, T_MID)
kerb(Y_UP, T_UP)


FIGS = []


def figure(x, y, z, h, role='stone', warrior=False):
    """A stone official or soldier: a plinth, the robed body standing in a block, the hands joined over a
    tablet (or a sword), the head under its hat."""
    K.box(role, x - 0.6, y - 0.55, x + 0.6, y + 0.55, z - 0.3, z + 0.3)
    FIGS.append(1)
    lathe(f'jsFig{len(FIGS)}', M['jsStone'], [(0.52 * S, 0.0), (0.56 * S, 0.5 * S), (0.5 * S, (h - 1.1) * S), (0.42 * S, (h - 0.9) * S),
                                                          (0.0, (h - 0.88) * S)], PL.p(x, y, z + 0.3), segs=12, sy=0.8)
    K.blob(role, x, y - 0.05, z + 0.3 + h - 0.62, 0.34, 1.05)
    K.box(role, x - 0.4, y - 0.4, x + 0.4, y + 0.35, z + 0.3 + h - 0.38, z + 0.3 + h - 0.26)
    K.box(role, x - 0.26, y - 0.3, x + 0.26, y + 0.22, z + 0.3 + h - 0.26, z + 0.3 + h)
    K.box(role, x - 0.16, y - 0.62, x + 0.16, y - 0.5, z + 0.3 + h * 0.4, z + 0.3 + h * 0.72)       # the tablet or the sword before it
    if warrior:
        K.box(role, x - 0.06, y - 0.66, x + 0.06, y - 0.58, z + 0.3, z + 0.3 + h * 0.45)


def horse(x, y, z):
    K.box('stone', x - 0.5, y - 1.1, x + 0.5, y + 1.1, z - 0.3, z + 0.25)
    K.box('stone', x - 0.42, y - 0.95, x + 0.42, y + 0.95, z + 0.25, z + 1.35)
    K.blob('stone', x, y - 1.05, z + 1.7, 0.36, 1.25)
    K.box('stone', x - 0.2, y - 1.25, x + 0.2, y - 0.85, z + 1.2, z + 1.95)


for sx in (-1, 1):
    figure(sx * 3.4, Y_LOW + 1.7, T_LOW, 3.1, warrior=True)
    horse(sx * 5.6, Y_LOW + 1.7, T_LOW)
    figure(sx * 3.4, Y_MID + 1.7, T_MID, 3.0)
    horse(sx * 5.6, Y_MID + 1.7, T_MID)
LZ = T_MID                                                            # the stone lantern
K.box('stone', -0.6, Y_MID + 1.1, 0.6, Y_MID + 2.3, LZ - 0.3, LZ + 0.4)
cylinder('jsLanternShaft', M['jsStone'], 0.26 * S, 1.2 * S, PL.p(0.0, Y_MID + 1.7, LZ + 0.4), segs=8)
K.box('stone', -0.62, Y_MID + 1.08, 0.62, Y_MID + 2.32, LZ + 1.6, LZ + 1.85)
K.box('stone', -0.45, Y_MID + 1.25, 0.45, Y_MID + 2.15, LZ + 1.85, LZ + 2.7)
K.relief('dark', 0.0, Y_MID + 1.25, 0.0, -1.0, -0.05, 0.04, [(-0.22, LZ + 2.0), (0.22, LZ + 2.0), (0.22, LZ + 2.55), (-0.22, LZ + 2.55)])
K.hip('stone', -0.8, Y_MID + 0.9, 0.8, Y_MID + 2.5, LZ + 2.7, 0.6, over=0.05)
K.blob('stone', 0.0, Y_MID + 1.7, LZ + 3.45, 0.18, 1.0)
for sx in (-1, 1):                                                    # the mangjuseok pillars
    K.box('stone', sx * 6.6 - 0.45, Y_UP + 1.55, sx * 6.6 + 0.45, Y_UP + 2.45, T_UP - 0.3, T_UP + 0.3)
    cylinder(f'jsMang{sx}', M['jsStone'], 0.3 * S, 2.6 * S, PL.p(sx * 6.6, Y_UP + 2.0, T_UP + 0.3), segs=8)
    K.blob('stone', sx * 6.6, Y_UP + 2.0, T_UP + 3.05, 0.34, 1.2)
K.box('stone', -1.3, Y_UP + 1.7, 1.3, Y_UP + 2.9, T_UP + 0.42, T_UP + 0.7)                 # the honyuseok, the offering table, on its drum feet
for sx in (-1, 1):
    for sy in (-1, 1):
        K.box('stone', sx * 0.9 - 0.18, Y_UP + 2.3 + sy * 0.38 - 0.18, sx * 0.9 + 0.18, Y_UP + 2.3 + sy * 0.38 + 0.18, T_UP - 0.2, T_UP + 0.42)

# the mound: its carved stone screen (byeongpungseok), the grass dome, the balustrade, the sheep and tigers
MR = 6.8
lathe('jsScreen', M['jsStone'], [(MR * S, 0.0), (MR * S, 1.05 * S), ((MR + 0.12) * S, 1.05 * S), ((MR + 0.12) * S, 1.2 * S), ((MR - 0.1) * S, 1.2 * S)],
      PL.p(MC[0], MC[1], T_UP - 0.4), segs=96)
for k in range(12):                                                   # the screen's posts and its carved panels
    a = 2 * math.pi * k / 12
    ca, sa = math.cos(a), math.sin(a)
    K.turned_box('stone', MC[0] + (MR + 0.05) * ca, MC[1] + (MR + 0.05) * sa, 0.3, 0.32, T_UP - 0.4, T_UP + 0.65, a)
    a2 = a + math.pi / 12
    cx_, cy_ = MC[0] + MR * math.cos(a2), MC[1] + MR * math.sin(a2)
    K.relief('stone', cx_, cy_, math.cos(a2), math.sin(a2), -0.05, 0.1, [(-0.7, T_UP - 0.1), (0.7, T_UP - 0.1), (0.7, T_UP + 0.5), (-0.7, T_UP + 0.5)])
    K.relief('stone', cx_, cy_, math.cos(a2), math.sin(a2), 0.05, 0.17, [(-0.2, T_UP), (0.2, T_UP), (0.25, T_UP + 0.25), (0.0, T_UP + 0.42),
                                                                         (-0.25, T_UP + 0.25)])
lathe('jsMound', M['jsMound'], [((MR - 0.08) * S, 0.0)] + [((MR - 0.08) * math.cos(t_ * math.pi / 24) * S, 3.6 * math.sin(t_ * math.pi / 24) ** 0.85 * S)
                                                       for t_ in range(1, 13)], PL.p(MC[0], MC[1], T_UP + 0.75), segs=96, smooth=True)
BR = MR + 2.4                                                         # the balustrade: posts and two stone rails round it
for k in range(16):
    a = 2 * math.pi * k / 16
    K.turned_box('stone', MC[0] + BR * math.cos(a), MC[1] + BR * math.sin(a), 0.28, 0.28, T_UP - 0.3, T_UP + 1.0, a)
for zz in (T_UP + 0.45, T_UP + 0.88):
    tube(f'jsRail{zz:.1f}', M['jsStone'], [PL.p(MC[0] + BR * math.cos(2 * math.pi * k / 64), MC[1] + BR * math.sin(2 * math.pi * k / 64), zz)
                                           for k in range(65)], 0.09 * S)


def beast(a, kind):
    """A stone sheep or tiger, facing out from the mound."""
    x, y = MC[0] + (BR + 1.3) * math.cos(a), MC[1] + (BR + 1.3) * math.sin(a)
    K.turned_box('stone', x, y, 1.0, 0.6, T_UP - 0.3, T_UP + 0.2, a)
    K.turned_box('stone', x, y, 0.85 if kind == 'sheep' else 1.1, 0.5, T_UP + 0.2, T_UP + 0.85, a)
    hx, hy = x + 0.55 * math.cos(a), y + 0.55 * math.sin(a)
    K.blob('stone', hx, hy, T_UP + (1.05 if kind == 'sheep' else 0.95), 0.28 if kind == 'sheep' else 0.33, 1.0)


for k, a_deg in enumerate((10, 40, 70, 110, 140, 170)):
    beast(math.radians(a_deg), 'sheep' if k % 2 == 0 else 'tiger')

# ------------------------------------------------------------------ visitors
SPOTS = [(rng.uniform(1.0, 2.5), HG + 1.5, 0.0), (rng.uniform(-2.5, -1.0), HG + 4.0, 0.0)]
SPOTS += [(2.6, HG + 6.0, 0.0), (-2.8, HG + 2.5, 0.0), (3.0, -14.0, 0.0), (-4.5, SHRINE_FRONT - 2.2, 0.0), (5.2, SHRINE_FRONT - 2.8, 0.0),
          (8.0, -10.0, 0.0), (-9.0, -8.5, 0.0), (13.0, -9.5, 0.0)]
K.people(SPOTS, PL.people_scale(1.5), seed=1496)

K.build({'red': M['jsRed'], 'green': M['jsGreen'], 'blue': M['jsBlue'], 'ochre': M['jsOchre'], 'plaster': M['jsPlaster'], 'tile': M['jsTile'],
         'ridge': M['jsRidge'], 'granite': M['jsGranite'], 'stone': M['jsStone'], 'wood': M['jsWood'], 'dark': M['jsDark']})

# ------------------------------------------------------------------ the pines round about, in groups; the wood over the hill behind the tomb; grass in drifts
PINES = ('#3d6a34', '#4a783c', '#557f3f')
for k, (cu, cv, rr) in enumerate(((-15.0, -10.0, 3.5), (19.0, -6.0, 4.0), (-17.0, 9.8, 5.0), (17.0, 11.0, 5.0), (-15.5, 26.0, 4.0), (15.5, 27.0, 4.0),
                                  (-21.0, 18.0, 3.5), (21.0, 19.0, 3.5))):
    x, y = PL.xy(cu, cv)
    wood(land, (x, y, rr * S), kind='broadleaf', size=0.06, density=1.0, cap=24, seed=1500 + k, colours=PINES, edge=0.4, gaps=0.2, trunks=True)


def lawn(x, y):
    u, v = loc(x, y)
    if abs(u) < 12.5 and HG - 4.0 < v < 41.0:
        return -1.0
    return 0.3 if nz(x, y, 7.0, 2.6) > -0.15 else -1.0


grass_drifts(land, lawn, size=0.022, density=1.2, cap=350, seed=1501, colours=('#6f9a46', '#7ea551', '#5e8a3c'))
for nm in ('jsHallRoof', 'jsBiRoof', 'jsGuardRoof'):         # east_roof lays its main ridge along the tile's x: turn it onto the roof's own
    ob = bpy.data.objects[nm + 'Ridge']
    c = sum((ob.matrix_world @ Vector(v) for v in ob.bound_box), Vector()) / 8
    ob.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(math.atan2(AY, AX), 4, 'Z') @ Matrix.Translation(-c) @ ob.matrix_world
render('royal-tombs-of-joseon')
