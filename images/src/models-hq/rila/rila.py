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
BA = TA + math.radians(14.0)                              # turned so the camera stands a little to the left
CB, SB = math.cos(BA), math.sin(BA)
YC = 2.0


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
        return in_court(fx, fy, -0.5) or (abs(fx) < 3.2 + 0.4 * nz(fx, fy, 0.5) and OY0 + 0.5 > fy and not BR0 > fy > BR1)

    def pick(self, z, nzv, x, y):
        return self.i if self.paved(*F(x, y)) else None

    def clear(self, x, y, r):
        fx, fy = F(x, y)
        return not (self.paved(fx, fy) or (abs(fx) < OX + 2.0 and OY0 - 2.0 < fy < OY1 + 2.0))

    def dress(self):
        pass


BR0, BR1 = -39.6, -46.0                                    # the bridge over the Rilska, its ends
land = Land(base=lambda x, y: ground(*F(x, y)) * S, grass=('#6f9442', '#79a04a'), earth='#6f9442', cut='#6f9442')
COURT = land.add(Court(land))
riv = meander_river(land, [T(-80.0, -40.5), T(-40.0, -42.5), T(0.0, -42.8), T(40.0, -42.0), T(80.0, -39.5)], width=0.1, depth=0.03, level=-0.012,
                    wiggle=0.25, seed=61, bar='pebble', reeds=30, riffles=2, colour='#4f8a90')
land.mats[riv.i_bank] = land.mats[0]                       # grass down to the water's edge
land.build()
PL.set(YC * SB, -YC * CB, BA, 0.0)

MATS = {'plaster': cavity(material('rlPlaster', '#f1ece0', 0.75, vary='#e7e1d3', vary_scale=24.0, bump=0.1, bump_scale=300.0), 0.02, 0.5),
        'red': cavity(material('rlRed', '#a8432f', 0.7, vary='#9a3b29', vary_scale=40.0), 0.015, 0.6),
        'white': cavity(material('rlWhite', '#f4f0e6', 0.7), 0.015, 0.6),
        'black': cavity(material('rlBlack', '#2c2a28', 0.7), 0.015, 0.6),
        'church': cavity(material('rlChurch', '#e9d2bb', 0.75, vary='#dfc6ad', vary_scale=24.0, bump=0.1, bump_scale=300.0), 0.02, 0.5),
        'stone': cavity(rubble('rlStone', '#a1998a', '#6f685d', 0.9, 0.45, S, vary='#8d8476'), 0.02, 0.55),
        'course': cavity(ashlar('rlCourse', '#a49b8b', '#787063', '#958c7c', 1.1, 0.55, S), 0.02, 0.55),
        'wood': cavity(material('rlWood', '#6d4a30', 0.75, vary='#5f402a', vary_scale=40.0, bump=0.2, bump_scale=300.0), 0.02, 0.55),
        'roof': cavity(material('rlRoof', '#76614e', 0.85, vary='#695645', vary_scale=40.0, bump=0.3, bump_scale=260.0), 0.02, 0.55),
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
    """An arch's ring of voussoirs, each its own block, red, white and black in turn, joints between;
    its soffit a little inside the opening, so it never shares a face with the wall."""
    ri = r - 0.06
    for k in range(n):
        a0, a1 = math.pi * (k + 0.05) / n, math.pi * (k + 0.95) / n
        outer = arc(uc, ri + ring, zs, a0, a1, 3)
        inner = list(reversed(arc(uc, ri, zs, a0, a1, 3)))
        face.rel(STRIPES[k % 4], d0, d1, outer + inner, back=back)


def plain_arch(face, uc, zs, r, ring, d0, d1, role='white'):
    """An arch's ring in one piece, standing proud of the wall."""
    ri = r - 0.06
    face.rel(role, d0, d1, arc(uc, ri + ring, zs, 0.0, math.pi, 12) + list(reversed(arc(uc, ri, zs, 0.0, math.pi, 12))))


def coursed_roof(role, xa, ya, xb, yb, z0, z1, ins, courses, lip):
    """A roof over the frame rectangle xa..xb, ya..yb: its eaves at z0, each side drawn in by ins (left,
    front, right, back, in metres at the top) as it rises to z1, in courses, each course's lower edge
    standing lip proud of the one above it. Insets of half the width make a hip (a pyramid on a square);
    insets on three sides only a lean-to round a wall."""
    il, if_, ir, ib = ins
    rows = [(0.0, z0)]
    for i in range(courses):
        t0, t1 = i / courses, (i + 1) / courses
        rows += [(t0, z0 + (z1 - z0) * t0 + lip), (t1, z0 + (z1 - z0) * t1)]
    bm = K.bm(role)
    rings = []
    for t, z in rows:
        x0, y0, x1, y1 = xa + il * t, ya + if_ * t, xb - ir * t, yb - ib * t
        rings.append([bm.verts.new(PL.p(x, y, z)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
    for a, b in zip(rings, rings[1:]):
        for k in range(4):
            bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def lathe_into(role, profile, x, y, z, segs=24, a0=0.0):
    bm = K.bm(role)
    rings = [[bm.verts.new(PL.p(x + r * math.cos(a0 + 2 * math.pi * k / segs), y + r * math.sin(a0 + 2 * math.pi * k / segs), z + h)) for k in range(segs)] for r, h in profile]
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(segs):
            bm.faces.new((a_[k], a_[(k + 1) % segs], b_[(k + 1) % segs], b_[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def cross(x, y, z, h=1.8):
    K.box('gold', x - 0.07, y - 0.07, x + 0.07, y + 0.07, z, z + h)
    K.box('gold', x - 0.45, y - 0.07, x + 0.45, y + 0.07, z + h * 0.62, z + h * 0.72)


def small_window(face, u, z, w=0.6, h=1.0, frame='course'):
    """A small arched window: its dark opening, a stone frame round it standing out, a sill."""
    zs = z + h - w / 2
    face.rel('shade', -0.1, 0.05, [(u - w / 2, z), (u + w / 2, z)] + arc(u, w / 2, zs, 0.0, math.pi, 6))
    face.rel(frame, -0.1, 0.2, [(u - w / 2 - 0.2, z - 0.12), (u - w / 2, z - 0.12)] + arc(u, w / 2, zs, math.pi, 0.0, 6) +
             [(u + w / 2, z - 0.12), (u + w / 2 + 0.2, z - 0.12)] + arc(u, w / 2 + 0.2, zs, 0.0, math.pi, 6))
    face.rel(frame, -0.1, 0.26, rect(u - w / 2 - 0.28, z - 0.24, u + w / 2 + 0.28, z - 0.08))


def door(face, u, z, w, h, back=0.0, frame='white'):
    """An arched door: the dark leaf, its frame standing out round it, the threshold."""
    zs = z + h - w / 2
    face.rel('shade', -0.1, 0.06, [(u - w / 2, z), (u + w / 2, z)] + arc(u, w / 2, zs, 0.0, math.pi, 8), back=back)
    face.rel(frame, -0.1, 0.18, [(u - w / 2 - 0.25, z), (u - w / 2, z)] + arc(u, w / 2, zs, math.pi, 0.0, 8) +
             [(u + w / 2, z), (u + w / 2 + 0.25, z)] + arc(u, w / 2 + 0.25, zs, 0.0, math.pi, 8), back=back)


# ------------------------------------------------------------------ the wings' courtyard fronts
def arcade_storey(face, u0, u1, z0, h, bay=3.4, railing=False):
    """A storey of arcade along a face: the white wall with its arches cut through, each arch ringed,
    the imposts; the gallery behind set back GD, its floor, a door and a window in its back wall; a
    wooden railing across each arch above the ground floor."""
    n = max(1, int(round((u1 - u0) / bay)))
    b = (u1 - u0) / n
    w = b - 0.9
    r = w / 2
    zs = z0 + h - 0.55 - r
    for i in range(n):
        uc = u0 + (i + 0.5) * b
        face.rel('plaster', -0.35, 0.3, [(uc - b / 2, z0), (uc - w / 2, z0)] + arc(uc, r, zs, math.pi, 0.0, 12) +
                 [(uc + w / 2, z0), (uc + b / 2, z0), (uc + b / 2, z0 + h), (uc - b / 2, z0 + h)])
        plain_arch(face, uc, zs, r, 0.34, -0.1, 0.42)
        face.rel('white', -0.1, 0.4, rect(uc - b / 2, zs - 0.2, uc - w / 2 + 0.06, zs))       # the imposts
        face.rel('white', -0.1, 0.4, rect(uc + w / 2 - 0.06, zs - 0.2, uc + b / 2, zs))
        zd = z0 + (0.15 if z0 < 0.5 else 0.0)
        door(face, uc - 0.55, zd, 0.9, 2.2, back=GD, frame='wood')
        face.rel('shade', -0.1, 0.06, rect(uc + 0.5, zd + 1.0, uc + 1.05, zd + 1.9), back=GD)
        face.rel('wood', -0.1, 0.14, rect(uc + 0.42, zd + 0.9, uc + 1.13, zd + 1.0), back=GD)
        if railing:
            m = int(w / 0.28)
            for k in range(m + 1):
                u = uc - w / 2 + 0.12 + k * (w - 0.24) / m
                face.box('wood', u - 0.045, u + 0.045, 0.0, 0.09, z0, z0 + 1.0)
            face.box('wood', uc - w / 2, uc + w / 2, -0.04, 0.14, z0 + 0.95, z0 + 1.1)
    if z0 < 0.5:
        face.box('stone', u0, u1, -GD - 0.05, -0.3, -0.25, 0.15)
    else:
        face.box('wood', u0, u1, -GD - 0.05, -0.3, z0 - 0.35, z0)


def wooden_gallery(face, u0, u1, z0, h, bay=3.4):
    """The open top gallery: wooden posts and their brackets carrying the eave, the railing between, the
    white back wall set back with its windows."""
    n = max(1, int(round((u1 - u0) / bay)))
    b = (u1 - u0) / n
    face.box('wood', u0, u1, -GD - 0.05, 0.45, z0 - 0.3, z0 + 0.06)                       # the floor
    for i in range(n + 1):
        u = u0 + i * b
        face.box('wood', u - 0.14, u + 0.14, 0.05, 0.33, z0, z0 + h - 0.15)
        face.box('wood', u - 0.55, u + 0.55, 0.0, 0.38, z0 + h - 0.45, z0 + h - 0.15)     # the bracket
    for i in range(n):
        uc = u0 + (i + 0.5) * b
        m = int(b / 0.28)
        for k in range(1, m):
            u = uc - b / 2 + k * b / m
            face.box('wood', u - 0.045, u + 0.045, 0.14, 0.23, z0, z0 + 0.98)
        face.rel('shade', -0.1, 0.06, rect(uc - 0.5, z0 + 0.95, uc + 0.5, z0 + 2.35), back=GD)
        face.rel('wood', -0.1, 0.14, rect(uc - 0.62, z0 + 0.85, uc + 0.62, z0 + 0.95), back=GD)
        face.rel('wood', -0.1, 0.12, rect(uc - 0.62, z0 + 2.35, uc + 0.62, z0 + 2.48), back=GD)
    face.box('wood', u0, u1, 0.08, 0.3, z0 + 0.95, z0 + 1.08)                               # the rail
    face.box('wood', u0, u1, -0.02, 0.42, z0 + h - 0.15, z0 + h + 0.04)                     # the beam on the posts


def eave(face, u0, u1, z, out=1.8, step=0.75):
    """The rafters' ends showing under a deep eave, and the fascia board behind the roof's edge."""
    m = int((u1 - u0) / step)
    for k in range(m + 1):
        u = u0 + k * (u1 - u0) / m
        face.box('wood', u - 0.08, u + 0.08, -0.2, out - 0.08, z - 0.24, z)
    face.box('wood', u0, u1, out - 0.24, out - 0.08, z - 0.36, z - 0.02)


STB, STS = 4, 3                                            # storeys: the back wing, the side wings
ZB, ZS_, ZF = SH * STB, SH * STS, 5.4
ZST = 7.3                                                  # the stone outside walls' top

# the back wing
K.box('plaster', -OX, CY1 + GD, OX, OY1, -0.3, ZB)
fb = Face(-CX, CY1, CX, CY1)
for st in range(STB):
    if st < STB - 1:
        arcade_storey(fb, 0.0, fb.L, st * SH, SH, railing=st > 0)
    else:
        wooden_gallery(fb, 0.0, fb.L, st * SH, SH)
eave(fb, -0.5, fb.L + 0.5, ZB)
w_ = (OY1 + 0.8 - (CY1 - 1.8)) / 2 - 0.05
coursed_roof('roof', -OX - 0.8, CY1 - 1.8, OX + 0.8, OY1 + 0.8, ZB, ZB + 4.6, (w_, w_, w_, w_), 8, 0.18)
FOOT.append((-OX - 1.0, CY1 - 2.0, OX + 1.0, OY1 + 1.0))

# the side wings, their corners, their outer faces
for sx in (-1.0, 1.0):
    xa, xb = sorted((sx * (CX + GD), sx * OX))
    K.box('plaster', xa, OY0, xb, CY1 + GD, -0.3, ZS_)
    f = Face(CX, CY1, CX, CY0) if sx > 0 else Face(-CX, CY0, -CX, CY1)
    for st in range(STS):
        if st < STS - 1:
            arcade_storey(f, 0.0, f.L, st * SH, SH, railing=st > 0)
        else:
            wooden_gallery(f, 0.0, f.L, st * SH, SH)
    eave(f, -0.5, f.L + 0.5, ZS_)
    ra, rb = sorted((sx * (CX - 1.8), sx * (OX + 0.8)))
    w_ = (rb - ra) / 2 - 0.05
    coursed_roof('roof', ra, OY0 - 0.8, rb, CY1 + GD + 1.0, ZS_, ZS_ + 3.8, (w_, w_, w_, w_), 7, 0.18)
    ca, cb = sorted((sx * (CX - 0.5), sx * (CX + GD + 0.5)))
    K.box('plaster', ca, CY1 - 0.5, cb, CY1 + GD + 0.5, -0.3, ZB)                      # where the galleries meet
    K.box('plaster', ca, CY0 - GD - 0.5, cb, CY0 + 0.5, -0.3, ZS_)
    sa, sb = sorted((sx * OX, sx * (OX + 0.3)))
    K.box('stone', sa, OY0, sb, OY1 + 0.3, -0.3, ZST)                                    # the fortress's stone outside
    fo = Face(OX + 0.3, OY0, OX + 0.3, OY1) if sx > 0 else Face(-OX - 0.3, OY1, -OX - 0.3, OY0)
    for z in (2.4, 5.4):
        for k in range(14):
            small_window(fo, 2.5 + (k + 0.5) * (fo.L - 5.0) / 14, z)
    fo2 = Face(OX, OY0, OX, OY1) if sx > 0 else Face(-OX, OY1, -OX, OY0)
    for k in range(14):
        small_window(fo2, 2.5 + (k + 0.5) * (fo2.L - 5.0) / 14, 8.2, w=0.8, h=1.2, frame='white')
    FOOT.append((xa - 1.0, OY0 - 1.5, xb + 1.0, OY1 + 1.0))

# the front wing, kept low, its gate
K.box('plaster', -CX - GD, OY0, CX + GD, CY0, -0.3, ZF)
coursed_roof('roof', -CX - GD - 0.5, OY0 - 0.8, CX + GD + 0.5, CY0 + 0.6, ZF, ZF + 2.6, (4.65, 4.65, 4.65, 4.65), 5, 0.16)
for sx in (-1.0, 1.0):
    sa, sb = sorted((sx * (CX + GD), sx * (OX + 0.3)))
    K.box('stone', sa, OY0 - 0.3, sb, OY0, -0.3, ZST)
K.box('stone', -CX - GD, OY0 - 0.3, CX + GD, OY0, -0.3, ZF - 0.9)
ff = Face(-OX - 0.3, OY0 - 0.3, OX + 0.3, OY0 - 0.3)
UG = ff.L / 2
for k in range(5):
    small_window(ff, UG - 6.0 - k * 4.4, 1.7)
    small_window(ff, UG + 6.0 + k * 4.4, 1.7)
ffu = Face(-OX, OY0, OX, OY0)
for u in (3.25, ff.L - 3.25):
    for z in (2.4, 5.4):
        small_window(ff, u, z)
    small_window(ffu, u - 0.3, 8.2, w=0.8, h=1.2, frame='white')
ff.rel('shade', -0.1, 0.05, [(UG - 1.7, 0.0), (UG + 1.7, 0.0)] + arc(UG, 1.7, 2.3, 0.0, math.pi, 12))
striped_arch(ff, UG, 2.3, 1.7, 0.55, -0.1, 0.32, n=9)
ff.rel('course', -0.1, 0.24, rect(UG - 2.75, 0.0, UG - 1.64, 2.3))
ff.rel('course', -0.1, 0.24, rect(UG + 1.64, 0.0, UG + 2.75, 2.3))
ff.rel('course', -0.1, 0.3, rect(UG - 2.95, 2.1, UG - 1.58, 2.3))
ff.rel('course', -0.1, 0.3, rect(UG + 1.58, 2.1, UG + 2.95, 2.3))
FOOT.append((-CX - GD - 1.0, OY0 - 1.5, CX + GD + 1.0, CY0))


# ------------------------------------------------------------------ the Church of the Nativity
EX, EY0, EY1 = 12.5, -8.0, 6.0                              # the church's walls
PX, PY = 16.1, -11.6                                        # the porch's outer line, its ends and its front
ZP, ZE = 0.4, 11.5                                          # the porch floor, the church's eaves
ZS, ZT = 3.6, 5.6                                           # the porch arches' springing, the top of their wall
K.box('stone', -PX - 0.4, PY - 0.4, PX + 0.4, EY1 + 0.4, -0.3, ZP)
K.box('stone', -3.2, PY - 1.15, 3.2, PY - 0.35, -0.3, ZP * 0.5)
K.box('church', -EX, EY0, EX, EY1, ZP - 0.1, ZE)
FOOT.append((-PX - 0.6, PY - 1.4, PX + 0.6, EY1 + 0.6))
CORE = [(-EX, EY0), (EX, EY0), (EX, EY1), (-EX, EY1)]
K.cornice('white', CORE, ZE, out=0.5, h=0.6)
coursed_roof('lead', -EX - 0.6, EY0 - 0.6, EX + 0.6, EY1 + 0.6, ZE, ZE + 2.2, (7.55, 7.55, 7.55, 7.55), 4, 0.08)


def column(x, y):
    lathe_into('white', [(0.34, 0.0), (0.34, 0.18), (0.25, 0.28), (0.2, 0.42), (0.17, ZS - ZP - 0.62), (0.21, ZS - ZP - 0.5),
                         (0.3, ZS - ZP - 0.28), (0.3, ZS - ZP - 0.22)], x, y, ZP, segs=16)
    K.box('white', x - 0.38, y - 0.38, x + 0.38, y + 0.38, ZS - 0.22, ZS)


def porch_side(face, n, ends, cop):
    b = face.L / n
    for i in range(n + 1):
        x, y = face.at(i * b)
        kind = ends.get(i, 'column')
        if kind == 'pier':
            face.box('white', i * b - 0.45, i * b + 0.45, -0.45, 0.45, ZP, ZT)
        elif kind == 'column':
            column(x, y)
    for i in range(n):
        uL, uR = i * b, (i + 1) * b
        uc, r = (uL + uR) / 2, b / 2 - 0.34
        face.rel('plaster', -0.3, 0.3, [(uL, ZS)] + arc(uc, r, ZS, math.pi, 0.0, 12) + [(uR, ZS), (uR, ZT), (uL, ZT)])
        striped_arch(face, uc, ZS, r, 0.32, -0.08, 0.4)
        face.rel('white', -0.1, 0.36, rect(uc - 0.25, ZT - 0.42, uc + 0.25, ZT - 0.12))      # a small boss over each arch
    face.box('white', -0.45, face.L + 0.45, -0.38, 0.5, ZT, ZT + cop)                          # the coping


porch_side(Face(-PX, PY, PX, PY), 11, {0: 'pier', 11: 'pier'}, 0.25)
porch_side(Face(-PX, EY1, -PX, PY), 6, {0: 'pier', 6: 'skip'}, 0.22)
porch_side(Face(PX, PY, PX, EY1), 6, {0: 'skip', 6: 'pier'}, 0.22)
coursed_roof('lead', -PX - 0.9, PY - 0.9, PX + 0.9, EY1 + 0.4, ZT + 0.25, 7.6, (4.6, 4.6, 4.6, 0.0), 5, 0.1)

# the walls under the porch: the doors; above it: the blind arcades, their striped arches, slit windows
fc = Face(-EX, EY0, EX, EY0)
door(fc, EX, ZP, 1.8, 3.2)
for u in (EX - 7.0, EX + 7.0):
    door(fc, u, ZP, 1.2, 2.5)
for fe, uc in ((Face(-EX, EY1, -EX, EY0), 7.0), (Face(EX, EY0, EX, EY1), 7.0)):
    door(fe, uc, ZP, 1.3, 2.7)


def blind_arcade(face, n, z0, zs, skip=()):
    b = face.L / n
    for i in range(n + 1):
        if i not in skip:
            face.box('white', i * b - 0.25, i * b + 0.25, -0.05, 0.25, z0, zs)
    for i in range(n):
        uc = (i + 0.5) * b
        r = b / 2 - 0.25
        striped_arch(face, uc, zs, r + 0.06, 0.22, -0.05, 0.3, n=5)
        small_window(face, uc, zs - 1.35, w=0.45, h=1.4, frame='white')


blind_arcade(Face(-EX, EY0, EX, EY0), 9, 6.0, 9.4)
blind_arcade(Face(-EX, EY1, -EX, EY0), 5, 6.0, 9.4, skip=(5,))
blind_arcade(Face(EX, EY0, EX, EY1), 5, 6.0, 9.4, skip=(0,))


def dome(cx, cy, R, zb, dh, rise, lantern=1.4):
    """A dome on its drum: the square base rising from the roof, the eight-sided drum with an arched
    window under a striped arch in each face between pilasters, the cornice, the lead dome, the lantern
    and its cross."""
    h_ = R + 0.35
    K.box('church', cx - h_, cy - h_, cx + h_, cy + h_, ZE - 0.2, zb)
    K.cornice('white', [(cx - h_, cy - h_), (cx + h_, cy - h_), (cx + h_, cy + h_), (cx - h_, cy + h_)], zb, out=0.3, h=0.4)
    pts = [(cx + R * math.cos(math.pi / 8 + k * math.pi / 4), cy + R * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    K.solid('church', pts, zb - 0.1, zb + dh)
    w = min(0.9, 0.3 * 2 * R * math.sin(math.pi / 8))
    for k in range(8):
        (x0, y0), (x1, y1) = pts[k], pts[(k + 1) % 8]
        f = Face(x0, y0, x1, y1)
        f.box('white', 0.0, 0.3, -0.05, 0.2, zb, zb + dh)
        f.box('white', f.L - 0.3, f.L, -0.05, 0.2, zb, zb + dh)
        zs = zb + dh - 0.55 - w / 2 - 0.22
        f.rel('shade', -0.1, 0.05, [(f.L / 2 - w / 2, zb + 0.5), (f.L / 2 + w / 2, zb + 0.5)] + arc(f.L / 2, w / 2, zs, 0.0, math.pi, 8))
        striped_arch(f, f.L / 2, zs, w / 2, 0.22, -0.05, 0.2, n=5)
        f.rel('white', -0.1, 0.24, rect(f.L / 2 - w / 2 - 0.2, zb + 0.32, f.L / 2 + w / 2 + 0.2, zb + 0.46))
    big = [(cx + (R + 0.28) * math.cos(a), cy + (R + 0.28) * math.sin(a)) for a in (math.pi / 8 + k * math.pi / 4 for k in range(8))]
    K.solid('white', big, zb + dh - 0.05, zb + dh + 0.28)
    zc = zb + dh + 0.28
    prof = [(R + 0.45, 0.0), (R + 0.45, 0.22), (R + 0.05, 0.3)]
    ph = math.acos(min(0.95, 0.75 / (R + 0.05)))
    for j in range(1, 9):
        a = ph * j / 8
        prof.append(((R + 0.05) * math.cos(a), 0.3 + rise * math.sin(a) / math.sin(ph)))
    lathe_into('lead', prof, cx, cy, zc, segs=32)
    zl = zc + 0.3 + rise
    lathe_into('white', [(0.6, -0.1), (0.6, lantern), (0.75, lantern), (0.75, lantern + 0.18)], cx, cy, zl, segs=8, a0=math.pi / 8)
    lathe_into('lead', [(0.85, lantern + 0.18), (0.6, lantern + 0.55), (0.3, lantern + 0.8), (0.12, lantern + 0.95)], cx, cy, zl, segs=16)
    cross(cx, cy, zl + lantern + 0.9, 1.4 + 0.15 * R)


dome(0.0, -1.0, 3.7, 14.2, 4.8, 3.8)
for sx in (-1.0, 1.0):
    dome(sx * 7.6, -1.0, 2.5, 13.4, 3.4, 2.5, 1.1)
    dome(sx * 10.6, -5.4, 1.5, 12.7, 2.2, 1.6, 0.8)


# ------------------------------------------------------------------ Hrelyo's Tower
TX, TY, TW = 19.5, 11.5, 4.25
ZTW, ZBF = 23.0, 27.0
K.box('stone', TX - TW, TY - TW, TX + TW, TY + TW, -0.3, ZTW)
SQ = [(TX - TW, TY - TW), (TX + TW, TY - TW), (TX + TW, TY + TW), (TX - TW, TY + TW)]
for k in range(1, 10):
    K.band('course', SQ, k * 2.3 - 0.32, k * 2.3, 0.1)
K.band('course', SQ, -0.3, 0.9, 0.25)
for f in (Face(TX - TW, TY - TW, TX + TW, TY - TW), Face(TX - TW, TY + TW, TX - TW, TY - TW), Face(TX + TW, TY - TW, TX + TW, TY + TW)):
    for k, z in enumerate((2.7, 7.3, 11.9, 16.5, 18.8)):
        if k == 4:
            for u in (TW - 1.3, TW + 1.3):
                small_window(f, u, z + 0.35, w=0.5, h=1.0)
        else:
            small_window(f, TW + (1.1 if k % 2 else -1.1), z + 0.35, w=0.45, h=1.0)
K.cornice('course', SQ, ZTW + 0.35, out=0.45, h=0.6)
BW = TW - 0.25
SQB = [(TX - BW, TY - BW), (TX + BW, TY - BW), (TX + BW, TY + BW), (TX - BW, TY + BW)]
K.box('plaster', TX - BW, TY - BW, TX + BW, TY + BW, ZTW, ZBF)
for f in (Face(*SQB[0], *SQB[1]), Face(*SQB[3], *SQB[0]), Face(*SQB[1], *SQB[2]), Face(*SQB[2], *SQB[3])):
    for u in (f.L / 2 - 1.6, f.L / 2, f.L / 2 + 1.6):
        f.rel('shade', -0.1, 0.05, [(u - 0.5, ZTW + 0.6), (u + 0.5, ZTW + 0.6)] + arc(u, 0.5, ZBF - 1.2, 0.0, math.pi, 8))
        plain_arch(f, u, ZBF - 1.2, 0.5, 0.2, -0.05, 0.18, role='course')
        f.rel('wood', -0.1, 0.12, rect(u - 0.5, ZTW + 0.6, u + 0.5, ZTW + 1.4))
K.cornice('white', SQB, ZBF, out=0.35, h=0.4)
coursed_roof('roof', TX - BW - 0.9, TY - BW - 0.9, TX + BW + 0.9, TY + BW + 0.9, ZBF, ZBF + 4.4, (BW + 0.85,) * 4, 6, 0.14)
cross(TX, TY, ZBF + 4.3, 1.8)
FOOT.append((TX - TW - 1.0, TY - TW - 1.0, TX + TW + 1.0, TY + TW + 1.0))


# ------------------------------------------------------------------ the fountain
FX, FY = -20.5, -9.0
lathe_into('course', [(1.55, -0.2), (1.55, 0.55), (1.7, 0.62), (1.7, 0.72), (1.32, 0.72), (1.3, 0.35)], FX, FY, 0.0, segs=8, a0=math.pi / 8)
lathe_into('water', [(1.31, 0.3), (1.31, 0.56)], FX, FY, 0.0, segs=32)
lathe_into('course', [(0.3, 0.3), (0.3, 1.3), (0.66, 1.45), (0.68, 1.62), (0.58, 1.62), (0.55, 1.5), (0.17, 1.5), (0.15, 2.0), (0.28, 2.1), (0.12, 2.35)],
           FX, FY, 0.0, segs=16)
lathe_into('water', [(0.57, 1.45), (0.57, 1.57)], FX, FY, 0.0, segs=24)
FOOT.append((FX - 2.0, FY - 2.0, FX + 2.0, FY + 2.0))


# ------------------------------------------------------------------ the bridge over the Rilska: one stone arch, its parapets
fbr = Face(0.0, BR0, 0.0, BR1)
LB = fbr.L
fbr.rel('course', -2.0, 2.0, [(-0.4, -1.4), (-0.4, 0.05), (1.4, 1.2), (LB - 1.4, 1.2), (LB + 0.4, 0.05), (LB + 0.4, -1.4), (LB / 2 + 2.0, -1.4)] +
        arc(LB / 2, 2.0, -0.9, 0.0, math.pi, 14) + [(LB / 2 - 2.0, -1.4)])
for d0, d1 in ((-2.35, -1.95), (1.95, 2.35)):
    fbr.rel('course', d0, d1, [(-0.4, 0.05), (1.4, 1.2), (LB - 1.4, 1.2), (LB + 0.4, 0.05), (LB + 0.4, 0.65), (LB - 1.4, 1.8), (1.4, 1.8), (-0.4, 0.65)])
    fbr.rel('stone', d0 - 0.05, d1 + 0.05, arc(LB / 2, 2.55, -0.9, 0.0, math.pi, 14) + list(reversed(arc(LB / 2, 2.0, -0.9, 0.0, math.pi, 14))))
FOOT.append((-2.6, BR1 - 0.6, 2.6, BR0 + 0.6))


# ------------------------------------------------------------------ the cobbles, each stone standing up from its joints
def stone(bm, x, y, a, t, z0, z1, rot):
    c, s_ = math.cos(rot), math.sin(rot)
    ring = lambda h, z: [bm.verts.new((x + c * u - s_ * v, y + s_ * u + c * v, z)) for u, v in ((-h, -h), (h, -h), (h, h), (-h, h))]
    lo, hi = ring(a / 2, z0), ring(t / 2, z1)
    for k in range(4):
        bm.faces.new((lo[k], lo[(k + 1) % 4], hi[(k + 1) % 4], hi[k]))
    bm.faces.new(hi)


def setts_here(fx, fy):
    if not (in_court(fx, fy, 0.35) or (abs(fx) < 3.0 and OY0 - 0.4 > fy and not BR0 + 0.3 > fy > BR1 - 0.3)):
        return False
    if abs(fx) < PX + 0.6 and PY - 1.3 < fy < EY1 + 0.6:
        return False
    if abs(fx - TX) < TW + 0.45 and abs(fy - TY) < TW + 0.45:
        return False
    return math.hypot(fx - FX, fy - FY) > 1.85


sr = random.Random(11)
bm = bmesh.new()
P_S = 0.018
for j in range(int(3.0 / P_S) + 1):
    y = -1.5 + j * P_S
    for i in range(int(3.0 / P_S) + 1):
        x = -1.5 + i * P_S + (j % 2) * P_S / 2
        if math.hypot(x, y) > PLINTH_R - 0.02 or not setts_here(*F(x, y)):
            continue
        a = P_S * sr.uniform(0.74, 0.84)
        z0 = G + land.z(x, y)
        stone(bm, x + sr.uniform(-0.0012, 0.0012), y + sr.uniform(-0.0012, 0.0012), a, a * 0.7, z0 - 0.0005, z0 + sr.uniform(0.0016, 0.0026), sr.uniform(-0.08, 0.08))
finish('setts', bm, material('rlSett', '#9a9184', 0.85, vary='#857c70', vary_scale=90.0, bump=0.2, bump_scale=600.0), smooth_sides=False)


# ------------------------------------------------------------------ the pine forest on the slopes behind, the meadow in front, people
PL.set()


def forest(x, y):
    fx, fy = F(x, y)
    back = (fy - OY1 - 4.0) / 3.0
    sides = min((abs(fx) - OX - 5.0) / 3.0, (fy + 18.0) / 6.0)
    return min(1.0, max(back, sides)) + 0.45 * nz(x, y, 3.0, 4.1)


def keep_off(x, y, r):
    fx, fy = F(x, y)
    return in_foot(fx, fy, r / S + 0.8) or COURT.paved(fx, fy)


wood(land, forest, kind='mixed', size=0.05, density=1.6, cap=240, seed=29, gaps=0.25, avoid=keep_off)


def meadow(x, y):
    fx, fy = F(x, y)
    return 1.0 if fy < OY0 - 2.5 and abs(fx) > 4.5 and riv.local(x, y)[1] > 0.07 else -1.0


grass_drifts(land, meadow, size=0.026, density=0.9, cap=200, seed=33, avoid=keep_off)

SC = PL.people_scale(exaggerate=1.5)
spots = [(-3.0, -14.0, None), (2.5, -15.5, None), (-8.0, -17.0, None), (9.0, -16.0, None), (-18.5, -12.5, None), (-22.0, -4.0, None),
         (17.5, -14.5, None), (21.5, 2.0, None), (-21.0, 10.0, None), (5.0, 12.0, None), (-6.0, 15.0, None), (-0.8, -36.5, None),
         (1.0, -42.8, 1.2), (-1.2, -48.0, None), (-6.0, -10.4, ZP), (4.5, -10.2, ZP), (14.6, -3.0, ZP)]
pts = []
for x, y, z in spots:
    X, Y = T(x, y)
    if math.hypot(X, Y) < 1.38:
        pts.append((X / S, Y / S, z if z is not None else land.z(X, Y) / S + 0.08))
K.people(pts, SC, seed=23)
K.build(MATS)
render('rila')
