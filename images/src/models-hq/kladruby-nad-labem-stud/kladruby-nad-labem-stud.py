# Kladruby nad Labem Stud, Czech Republic, in the high-quality look (hq.py, parts.py, scenery.py): the
# imperial stud on the Elbe where the grey and the black Kladruber carriage horses have been bred since
# 1579. The white baroque château with its middle risalit and pediment and the clock turret on its roof,
# its two long white stable wings reaching forward round the courtyard, their gables to the front; the
# church's tower beside it; in the courtyard a coach and four greys; before it the fenced paddocks, the
# greys in one and the blacks in the other, a solitary oak in each; trees round about.
# Run: blender -b --factory-startup -P kladruby-nad-labem-stud.py -- kladruby-nad-labem-stud-1024.png 1024 kladruby-nad-labem-stud.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
rng = random.Random(1579)


class HPlan(Plan):
    """A Plan in metres from the tile's centre; set() puts a frame (centre, turn, floor) in place."""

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


PL = HPlan(0.027)
S = PL.S
K = Kit(PL)


def nz(x, y, f=1.0, s=0.43):
    return mnoise.noise(Vector((x * f, y * f, s)))


TA = -math.pi / 4                                         # the frame whose x runs across the picture, -y toward the camera
BA = TA + math.radians(12.0)                              # the stud's: the courtyard open toward the camera, turned a little
CB, SB = math.cos(BA), math.sin(BA)


def T(x, y):
    """The stud's frame (metres) to tile units."""
    return (x * CB - y * SB) * S, (x * SB + y * CB) * S


def F(x, y):
    X, Y = x / S, y / S
    return X * CB + Y * SB, -X * SB + Y * CB


def inside(pts, lim=1.38):
    return all(math.hypot(*T(x, y)) < lim for x, y in pts)


CY0 = 20.0                                                # the château's centre
CW, CD, CH = 23.0, 7.0, 11.0                              # its half length, half depth, eaves
WX0, WX1, WY0, WY1, WH = 22.0, 33.0, -24.0, 13.0, 6.8     # the stable wings (x mirrored), their eaves
PY0, PY1, PX0, PX1 = -45.0, -29.0, 4.5, 24.0              # the paddocks (x mirrored)
FOOT = []


def in_foot(x, y, m):
    for x0, y0, x1, y1 in FOOT:
        if x0 - m < x < x1 + m and y0 - m < y < y1 + m:
            return True
    return False


class Ground:
    """The courtyard's gravel and the drive out between the paddocks, fading before the rim."""
    order = 0

    def __init__(self, land):
        self.i_gravel = land.mat(material('klGravel', '#d6cdb4', 0.95, vary='#ccc3a9', vary_scale=60.0, bump=0.3, bump_scale=600.0))

    def shape(self, x, y, z):
        return z

    def gravel(self, x, y):
        if math.hypot(x, y) > 1.32 + 0.05 * nz(x, y, 9.0):
            return False
        fx, fy = F(x, y)
        if abs(fx) < WX0 and WY0 - 2.0 < fy < CY0 - CD:
            return True
        return abs(fx) < 2.6 and fy < WY0

    def pick(self, z, nzv, x, y):
        return self.i_gravel if self.gravel(x, y) else None

    def clear(self, x, y, r):
        fx, fy = F(x, y)
        return not (self.gravel(x, y) or in_foot(fx, fy, r / S))

    def dress(self):
        pass


MATS = {'white': cavity(material('klWhite', '#eee9dd', 0.85, vary='#e6e0d2', vary_scale=40.0, bump=0.2, bump_scale=600.0), 0.02, 0.6),
        'trim': material('klTrim', '#dcd4c2', 0.8),
        'ochre': material('klOchre', '#e2cf9c', 0.85),
        'roof': material('klRoof', '#8c5644', 0.7, vary='#7f4d3d', vary_scale=60.0, bump=0.5, bump_scale=700.0),
        'glass': material('klGlass', '#3d4850', 0.25),
        'dark': material('klDark', '#2b2825', 0.9),
        'copper': material('klCopper', '#6f9a86', 0.5, metallic=0.3),
        'gold': material('klGold', '#c9a64a', 0.35, metallic=0.8),
        'grey': material('klGrey', '#e9e7e1', 0.7),
        'greyDark': material('klGreyDark', '#b9b6ae', 0.75),
        'black': material('klBlack', '#2a2827', 0.5),
        'hoof': material('klHoof', '#3a3633', 0.8),
        'coach': material('klCoach', '#263028', 0.4, coat=0.4),
        'wheel': material('klWheel', '#5b2f22', 0.6),
        'rail': material('klRail', '#f2efe7', 0.7),
        'oak': material('klOak', '#4d7a32', 0.9, vary='#456f2d', vary_scale=30.0),
        'oak2': material('klOak2', '#5a8738', 0.9, vary='#517d33', vary_scale=30.0),
        'trunk': material('klTrunk', '#5a4634', 0.9)}

land = Land(base=lambda x, y: 0.0010 * nz(x, y, 1.3) + 0.0005 * nz(x, y, 6.0), grass=('#82a64c', '#8cae54'), earth='#82a64c', cut='#82a64c')
GROUND = Ground(land)
land.add(GROUND)
ZC = land.z(0.0, 0.0) / S
PL.set(0.0, 0.0, BA, ZC)


def windows_on(x0, y0, x1, y1, nx, ny, floors, fh, z0, n, w, h, shape='rect', skip=None):
    L = math.hypot(x1 - x0, y1 - y0)
    for f in range(floors):
        for k in range(n):
            t = (k + 0.5) / n
            if skip is not None and abs(L * t - skip[0]) < skip[1]:
                continue
            K.window(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + f * fh, w, h, nx, ny, shape=shape, frame='trim', glass='glass', sill=True, bars=True, depth=0.25)


# ------------------------------------------------------------------ the château
yF, yB = CY0 - CD, CY0 + CD
K.box('white', -CW, yF, CW, yB, -0.3, CH)
ol = [(-CW, yF), (CW, yF), (CW, yB), (-CW, yB)]
K.plinth('ochre', ol, h=0.9, out=0.2)
K.cornice('trim', ol, CH, out=0.6, h=0.8)
K.string_course('trim', ol, 5.4, out=0.15, h=0.3) if False else None
