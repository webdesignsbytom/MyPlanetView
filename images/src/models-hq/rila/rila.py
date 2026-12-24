# Rila Monastery in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres (the courtyard
# drawn smaller than it is and the front wing low, to show it). The wings round the cobbled courtyard,
# their courtyard fronts in tiers: arcades of white piers and arches, every arch ringed in its own red,
# white and black voussoirs, the galleries set back behind them with their doors and windows, wooden
# railings across the upper arches; on top the open wooden galleries on their posts under the deep
# eaves, the rafters' ends showing; the roofs in coursed slabs; outside, the stone of the fortress walls
# with small windows and the gate. The Church of the Nativity in the middle: its arcaded porch on three
# sides, slender columns under striped arches; the walls above with their striped bands; five domes on
# their drums, each drum with arched windows between pilasters, lead domes, lanterns and crosses.
# Hrelyo's Tower beside it in its stone courses, its small arched windows, the belfry on top and its
# roof. The fountain in the courtyard; the cobbled way to the gate; the pine forest grouped on the
# mountain slopes behind; people.
# Run: blender -b --factory-startup -P rila.py -- rila-1024.png 1024 rila.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
rng = random.Random(927)


class HPlan(Plan):
    """A Plan in metres; set() puts a frame (origin in tile metres, turn, floor) in place."""

    def __init__(self, scale):
        super().__init__(scale)
        self.set()

    def set(self, cx=0.0, cy=0.0, a=0.0, z=0.0):
        self.cx, self.cy, self.c, self.s, self.zoff = cx, cy, math.cos(a), math.sin(a), z

    def xy(self, x, y):
        return ((self.cx + x * self.c - y * self.s) * self.S, (self.cy + x * self.s + y * self.c) * self.S)

    def p(self, x, y, z=0.0):
        X, Y = self.xy(x, y)
        return Vector((X, Y, G + (z + self.zoff) * self.S))

    def opening(self, lst, x, y, z, w, h, nx, ny, shape='rect'):
        q = self.p(x, y, z)
        lst.append((q.x, q.y, q.z, w * self.S, h * self.S, (nx * self.c - ny * self.s, nx * self.s + ny * self.c), shape))


PL = HPlan(0.028)
S = PL.S
K = Kit(PL)


def nz(x, y, f=1.0, s=0.29):
    return mnoise.noise(Vector((x * f, y * f, s)))


TA = -math.radians(32.0)                                  # the frame whose x runs straight across the picture
BA = TA + math.radians(10.0)                              # turned so the camera stands a little to the left
CB, SB = math.cos(BA), math.sin(BA)
YC = 0.0


def T(x, y):
    return (x * CB - (y - YC) * SB) * S, (x * SB + (y - YC) * CB) * S


def F(x, y):
    X, Y = x / S, y / S
    return X * CB + Y * SB, -X * SB + Y * CB + YC


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the plan (frame metres, -y toward the camera)
CX, CY0, CY1 = 26.0, -24.0, 22.0                           # the courtyard: half-width, front and back (the arcades' lines)
GD = 1.8                                                   # the galleries' depth behind the arcades
OX, OY0, OY1 = 34.0, -32.0, 31.0                           # the wings' outer faces
SH = 3.6                                                   # a storey
FOOT = []


def in_court(fx, fy, m=0.0):
    return -CX + m < fx < CX - m and CY0 + m < fy < CY1 - m


def in_foot(fx, fy, m):
    return any(x0 - m < fx < x1 + m and y0 - m < fy < y1 + m for x0, y0, x1, y1 in FOOT)


def ground(fx, fy):
    """The valley floor, the mountain rising behind the monastery and a little at its sides."""
    if abs(fx) < OX + 3.0 and OY0 - 3.0 < fy < OY1 + 3.0:
        return 0.0
    return 11.0 * smooth((fy - OY1 - 2.0) / 20.0) + 4.0 * smooth((abs(fx) - OX - 2.0) / 14.0) * smooth((fy + 10.0) / 30.0) + 0.5 * nz(fx, fy, 0.08)


class Court:
    """The courtyard's joints (its cobbles stand on them) and the cobbled way out of the gate."""
    order = 5

    def __init__(self, land):
        self.i = land.mat(material('rlJoint', '#7a7268', 0.95, vary='#706860', vary_scale=30.0))

    def shape(self, x, y, z):
        return z

    def paved(self, fx, fy):
        return in_court(fx, fy, -0.5) or (abs(fx) < 3.2 + 0.4 * nz(fx, fy, 0.5) and fy < OY0 + 0.5)

    def pick(self, z, nzv, x, y):
        return self.i if self.paved(*F(x, y)) else None

    def clear(self, x, y, r):
        fx, fy = F(x, y)
        return not (self.paved(fx, fy) or (abs(fx) < OX + 2.0 and OY0 - 2.0 < fy < OY1 + 2.0))

    def dress(self):
        pass


land = Land(base=lambda x, y: ground(*F(x, y)) * S, grass=('#6f9442', '#79a04a'), earth='#6f9442', cut='#6f9442')
COURT = land.add(Court(land))
land.build()
PL.set(YC * SB, -YC * CB, BA, 0.0)

MATS = {'plaster': cavity(material('rlPlaster', '#f1ece0', 0.75, vary='#e7e1d3', vary_scale=24.0, bump=0.1, bump_scale=300.0), 0.02, 0.5),
        'red': cavity(material('rlRed', '#a8432f', 0.7, vary='#9a3b29', vary_scale=40.0), 0.015, 0.6),
        'white': cavity(material('rlWhite', '#f4f0e6', 0.7), 0.015, 0.6),
        'black': cavity(material('rlBlack', '#2c2a28', 0.7), 0.015, 0.6),
        'stone': cavity(rubble('rlStone', '#a1998a', '#6f685d', 0.9, 0.45, S, vary='#8d8476'), 0.02, 0.55),
        'course': cavity(ashlar('rlCourse', '#a49b8b', '#787063', '#958c7c', 1.1, 0.55, S), 0.02, 0.55),
        'wood': cavity(material('rlWood', '#6d4a30', 0.75, vary='#5f402a', vary_scale=40.0, bump=0.2, bump_scale=300.0), 0.02, 0.55),
        'roof': cavity(material('rlRoof', '#6e655b', 0.85, vary='#625a51', vary_scale=40.0, bump=0.3, bump_scale=260.0), 0.02, 0.55),
        'lead': cavity(material('rlLead', '#7d868b', 0.5, vary='#737c81', vary_scale=14.0, metallic=0.4), 0.02, 0.6),
        'shade': material('rlShade', '#2f2620', 0.9),
        'glass': material('rlGlass', '#33404a', 0.3),
        'gold': material('rlGold', '#d6aa45', 0.3, metallic=0.85),
        'water': material('rlWater', '#5d8a98', 0.15)}
STRIPES = ('red', 'white', 'black', 'white')


# ------------------------------------------------------------------ the details, all standing proud or set back
def rect(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def arc(uc, r, zs, a0=0.0, a1=math.pi, n=10):
    return [(uc + r * math.cos(a0 + (a1 - a0) * j / n), zs + r * math.sin(a0 + (a1 - a0) * j / n)) for j in range(n + 1)]


class Face:
    """A façade line from (x0, y0) to (x1, y1), its outside to the right; reliefs placed along it."""

    def __init__(self, x0, y0, x1, y1):
        self.x0, self.y0 = x0, y0
        self.L = math.hypot(x1 - x0, y1 - y0)
        self.tx, self.ty = (x1 - x0) / self.L, (y1 - y0) / self.L
        self.nx, self.ny = self.ty, -self.tx

    def at(self, u, d=0.0):
        return self.x0 + self.tx * u + self.nx * d, self.y0 + self.ty * u + self.ny * d

    def rel(self, role, d0, d1, pts, back=0.0):
        """pts as (u along the face, z); back moves the whole relief behind the face line."""
        x, y = self.at(0.0, -back)
        K.relief(role, x, y, self.nx, self.ny, d0, d1, pts)

    def box(self, role, u0, u1, d0, d1, z0, z1):
        """A block between u0..u1 along the face and d0..d1 out from it."""
        pts = [self.at(u0, d0), self.at(u1, d0), self.at(u1, d1), self.at(u0, d1)]
        K.solid(role, pts, z0, z1)


def striped_arch(face, uc, zs, r, ring, d0, d1, n=9, back=0.0):
    """An arch's ring of voussoirs, each its own block, red, white and black in turn, with joints between."""
    for k in range(n):
        a0, a1 = math.pi * (k + 0.04) / n, math.pi * (k + 0.96) / n
        face.rel(STRIPES[k % 4], d0, d1, arc(0.0, r + ring, zs, a0, a1, 3) and [(uc + x, z) for x, z in arc(0.0, r + ring, zs, a0, a1, 3)] +
                 [(uc + x, z) for x, z in reversed(arc(0.0, r, zs, a0, a1, 3))], back=back)
