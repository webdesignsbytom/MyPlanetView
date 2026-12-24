# The Portas da Cidade, Ponta Delgada (São Miguel, the Azores), in the high-quality look (hq.py, parts.py,
# scenery.py), laid out in metres with north up and seen from the south-west: the city's gates of 1783, three round
# arches through a whitewashed wall, the tall one in the middle between the two lower ones, every arch ringed in
# black basalt with its keystone and imposts; basalt pilasters with their bases and capitals, the plinth, the
# frieze and cornices; the attic over the middle arch carrying the royal arms in basalt, the shield with its five
# little shields and the crown over it, scrolls either side; basalt pinnacles, a ball and a spike on a pedestal,
# over the pilasters, the low parapets between them. Behind, the Igreja Matriz de São Sebastião: its white front
# framed in basalt pilasters, the Manueline portal of basalt in its orders under a canopy with pinnacles, the rope
# twisted columns either side, the round window over it, the curved gable with its coping and cross, the aisles'
# fronts with their doors and windows, the red tiled roofs; the tower on the east, basalt at its corners, its clock
# faces, the arched belfry, the parapet with pinnacles and the white dome on its drum with the lantern and cross.
# The square in front paved in black and white calçada, every sett laid as a real block in the wave pattern with
# a black border, a basalt kerb round it; lamps and benches; the garden round the edge with blue hydrangeas and
# trees; people.
# Run: blender -b --factory-startup -P azores.py -- azores-1024.png 1024 azores.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import window_outline
from parts import *
from scenery import *
import scenery

setup(base=False)
PL = Plan(0.054, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(1783)
UID = [0]


def nm(prefix):
    UID[0] += 1
    return f'{prefix}{UID[0]}'


# ------------------------------------------------------------------ the plan, in metres (x east, y north, the sea to the south)
# The gates and the church are drawn in their own frames, then set in place: the gates (drawn about x = 0, facing
# south) moved to GATE_AT, in front in the middle; the church (drawn with its front facing south at y = CY) a
# little smaller, behind them to the west, so from the south-west the gates lead and hide none of its front.
GY0, GY1 = -13.3, -10.5                              # the gates' front and back faces, in their frame
GW = 9.0                                             # half the gates' width
ZS, ZM, ZA = 7.0, 10.2, 12.6                         # the side sections' cornice, the middle's, the attic's top
GK = 1.15                                            # the gates drawn a little larger than the life, to lead
GATE_AT = (0.0, -8.0 + 11.9 * GK)                    # the gates' move into place: their middle to (0, -8)
CY = 3.5                                             # the church's front, in its frame
CH = (-10.0, CY, 10.0, 17.5)                         # the church and its aisles, in its frame
TOWER = (10.0, CY, 15.0, CY + 5.0)
CK = 0.85                                            # the church drawn a little smaller, so the gates lead
CHURCH_AT = (-9.0, 3.0 - CY * CK)                    # the church's move: its front's middle to (-9, 3)
G_RECT = (-GW * GK, -8.0 - 1.4 * GK, GW * GK, -8.0 + 1.4 * GK)
C_RECT = (CHURCH_AT[0] - 10.0 * CK, 3.0, CHURCH_AT[0] + 10.0 * CK, CHURCH_AT[1] + (CH[3] + 0.5) * CK)
T_RECT = (CHURCH_AT[0] + 10.0 * CK, 3.0, CHURCH_AT[0] + 15.0 * CK, 3.0 + 5.0 * CK)
R_SQ = 21.5                                          # the square's radius about the tile's centre
SETT = 0.42


def in_rect(x, y, r, m=0.0):
    return r[0] - m < x < r[2] + m and r[1] - m < y < r[3] + m


def on_square(x, y):
    return PL.r(x, y) < R_SQ and not in_rect(x, y, C_RECT, 0.4) and not in_rect(x, y, T_RECT, 0.4)


def place(objs, angle, dx, dy, k=1.0):
    """Scales objects by k about the tile's centre (at the ground), turns them by `angle`, moves them dx, dy metres."""
    m = (Matrix.Translation((dx * S, dy * S, G * (1.0 - k))) @ Matrix.Rotation(angle, 4, 'Z') @ Matrix.Scale(k, 4))
    for ob in objs:
        ob.matrix_world = m @ ob.matrix_world


class Site:
    """The square's bedding, dark between the setts; the lawn round it."""
    order = 0

    def __init__(self, land_):
        self.grout = land_.mat(material('azGrout', '#4b4945', 0.95, vary='#43413d', vary_scale=1.0 / (1.0 * S)))
        self.gravel = land_.mat(material('azGravel', '#bfb6a4', 0.95, vary='#b3aa97', vary_scale=1.0 / (1.0 * S), bump=0.4, bump_scale=1.0 / (0.05 * S)))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > scenery.RIM_IN:
            return None
        xm, ym = x / S + PL.ox, y / S + PL.oy
        if PL.r(xm, ym) < R_SQ + 0.6 and not in_rect(xm, ym, C_RECT, -0.2) and not in_rect(xm, ym, T_RECT, -0.2):
            return self.grout
        if (in_rect(xm, ym, C_RECT, 1.2) or in_rect(xm, ym, T_RECT, 1.2)) and PL.r(xm, ym) < PL.reach - 3.0:
            return self.gravel
        return None

    def clear(self, x, y, r):
        return True

    def dress(self):
        """Nothing to lay: the bedding and the gravel are their colours."""


land = Land(base=lambda x, y: 0.0, grass=('#6d9a45', '#78a34c'))
land.add(Site(land))
land.build(rings=320, segs=1000)
K = Kit(PL)

# ------------------------------------------------------------------ materials
MATS = {
    'plaster': cavity(material('azPlaster', '#f3f1eb', 0.7, vary='#ebe8e0', vary_scale=1.0 / (1.2 * S), bump=0.08, bump_scale=1.0 / (0.06 * S)), 0.025, 0.55),
    'basalt': cavity(material('azBasalt', '#3b3a3a', 0.62, vary='#403f3e', vary_scale=1.0 / (2.5 * S), bump=0.04, bump_scale=1.0 / (0.1 * S)), 0.02, 0.6),
    'tile': cavity(banded(material('azTile', '#ad5a3b', 0.7, vary='#9e5033', vary_scale=1.0 / (0.8 * S), bump=0.3, bump_scale=1.0 / (0.12 * S)),
                          'Y', 1.0 / (0.28 * S), strength=0.45), 0.02, 0.5),
    'glass': material('azGlass', '#2c3640', 0.22),
    'door': material('azDoor', '#5b3522', 0.55, vary='#4f2e1d', vary_scale=1.0 / (0.3 * S)),
    'shade': material('azShade', '#25221f', 0.95),
    'iron': material('azIron', '#232527', 0.45, metallic=0.6),
    'dial': material('azDial', '#f4f0e4', 0.4),
    'gilt': material('azGilt', '#c9a446', 0.3, metallic=0.85),
    'settW': material('azSettW', '#ecebe6', 0.6, vary='#dedcd5', vary_scale=1.0 / (0.6 * S)),
    'settB': material('azSettB', '#2d2e30', 0.6, vary='#36373a', vary_scale=1.0 / (0.6 * S)),
    'lampGlass': material('azLampGlass', '#f5edcf', 0.3),
    'bench': material('azBench', '#7e5a3a', 0.7),
    'hydrangea': material('azHydrangea', '#6f8fd6', 0.75, vary='#8a7fd0', vary_scale=1.0 / (0.5 * S), bump=0.5, bump_scale=1.0 / (0.08 * S)),
    'hydrangea2': material('azHydrangea2', '#9fb6ea', 0.75, vary='#b5a8e0', vary_scale=1.0 / (0.5 * S), bump=0.5, bump_scale=1.0 / (0.08 * S)),
    'leaves': material('azLeaves', '#3f6a2e', 0.85, vary='#365c28', vary_scale=1.0 / (0.6 * S), bump=0.4, bump_scale=1.0 / (0.1 * S)),
    'statue': material('azStatue', '#e8e4da', 0.6),
}


def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def lathe_bm(role, x, y, z, prof, segs=10, rot=0.0):
    """A turned solid into a role's mesh: (radius, height) pairs from the foot up."""
    bm = K.bm(role)
    rings = []
    for r, h in prof:
        if r < 1e-4:
            rings.append([bm.verts.new(PL.p(x, y, z + h))])
        else:
            rings.append([bm.verts.new(PL.p(x + r * math.cos(rot + 2 * math.pi * k / segs), y + r * math.sin(rot + 2 * math.pi * k / segs), z + h)) for k in range(segs)])
    for a, b in zip(rings, rings[1:]):
        for k in range(segs):
            j = (k + 1) % segs
            if len(a) == 1:
                bm.faces.new((a[0], b[k], b[j]))
            elif len(b) == 1:
                bm.faces.new((a[k], a[j], b[0]))
            else:
                bm.faces.new((a[k], a[j], b[j], b[k]))
    if len(rings[0]) > 1:
        bm.faces.new(list(reversed(rings[0])))
    if len(rings[-1]) > 1:
        bm.faces.new(rings[-1])


def pinnacle(x, y, z, s=1.0):
    """A basalt pinnacle: its moulded pedestal, a ball, the four-sided spike over it."""
    K.box('basalt', x - 0.42 * s, y - 0.42 * s, x + 0.42 * s, y + 0.42 * s, z, z + 0.75 * s)
    K.box('basalt', x - 0.52 * s, y - 0.52 * s, x + 0.52 * s, y + 0.52 * s, z + 0.75 * s, z + 0.9 * s)
    K.blob('basalt', x, y, z + 1.25 * s, 0.38 * s)
    lathe_bm('basalt', x, y, z + 1.5 * s, [(0.26 * s, 0.0), (0.2 * s, 0.25 * s), (0.0, 1.5 * s)], segs=4, rot=math.pi / 4)


def arch_wall(x0, x1, ztop, h):
    """The (x, z) profile of a wall over a round arch spanning x0 to x1, its crown at h."""
    r, cx = (x1 - x0) / 2, (x0 + x1) / 2
    return [(cx + r * math.cos(math.pi * k / 16), h - r + r * math.sin(math.pi * k / 16)) for k in range(17)] + [(x0, ztop), (x1, ztop)]


def archivolt(x, y, nx, ny, w, h, z=0.0):
    """A basalt archivolt round an arch on a face: the band, the keystone, the imposts at the springing."""
    K.relief('basalt', x, y, nx, ny, -0.1, 0.32, [(a, z + b) for a, b in K.arch_band(w + 0.8, h + 0.4, w, h, 'round')])
    K.relief('basalt', x, y, nx, ny, -0.1, 0.48, [(-0.32, z + h - 0.12), (0.32, z + h - 0.12), (0.42, z + h + 0.75), (-0.42, z + h + 0.75)])
    for uc in (-w / 2, w / 2):
        K.relief('basalt', x, y, nx, ny, -0.1, 0.44, quad(uc - 0.62, z + h - w / 2 - 0.35, uc + 0.62, z + h - w / 2))


def pilaster(x, y, nx, ny, z0, z1, w=0.7, out=0.3):
    """A basalt pilaster: its base, shaft and capital, standing proud of the white wall."""
    K.relief('basalt', x, y, nx, ny, -0.1, out, quad(-w / 2, z0, w / 2, z1))
    K.relief('basalt', x, y, nx, ny, -0.1, out + 0.14, quad(-w / 2 - 0.14, z0, w / 2 + 0.14, z0 + 0.55))
    K.relief('basalt', x, y, nx, ny, -0.1, out + 0.18, quad(-w / 2 - 0.16, z1 - 0.5, w / 2 + 0.16, z1))


# ------------------------------------------------------------------ the gates
BEFORE = set(bpy.data.objects)
gm = (GY0 + GY1) / 2
PIECES = [(-GW, -7.55, ZS, None), (-7.55, -4.95, ZS, 4.8), (-4.95, -3.6, ZS, None), (-3.6, -2.2, ZM, None), (-2.2, 2.2, ZM, 7.0)]
PIECES += [(-x1, -x0, zt, h) for x0, x1, zt, h in PIECES[:4]]
for x0, x1, zt, h in PIECES:
    prof = quad(x0, -0.3, x1, zt) if h is None else arch_wall(x0, x1, zt, h)
    K.prism_y('plaster', GY0, GY1, prof)
OL_S = [(-GW, GY0), (GW, GY0), (GW, GY1), (-GW, GY1)]
OL_M = [(-3.6, GY0), (3.6, GY0), (3.6, GY1), (-3.6, GY1)]
for ol, zt in ((OL_S, ZS), (OL_M, ZM)):
    K.band('basalt', ol, -0.3, 0.6, 0.3)                                                   # the plinth
    K.band('plaster', ol, zt - 0.95, zt - 0.65, 0.22)                                        # the frieze's lower moulding
    K.cornice('basalt', ol, zt + 0.02, out=0.75, h=0.62)
for y, ny in ((GY0, -1.0), (GY1, 1.0)):                                                   # both faces: the arches' archivolts and the pilasters
    for xc, w, h in ((0.0, 4.4, 7.0), (-6.25, 2.6, 4.8), (6.25, 2.6, 4.8)):
        archivolt(xc, y, 0.0, ny, w, h)
    for xp in (-8.55, -4.25, 4.25, 8.55):
        pilaster(xp, y, 0.0, ny, 0.6, ZS - 0.95)
    for xp in (-3.05, 3.05):
        pilaster(xp, y, 0.0, ny, ZS - 0.6, ZM - 0.95, w=0.8)
for x, nx in ((-GW, -1.0), (GW, 1.0)):                                                    # the ends: a pilaster and a blind niche
    K.relief('basalt', x, gm, nx, 0.0, -0.1, 0.3, [(a, 1.6 + b) for a, b in K.arch_band(1.7, 3.0, 1.0, 2.6, 'round')])
    K.relief('shade', x, gm, nx, 0.0, -0.1, 0.12, [(a, 1.6 + b) for a, b in window_outline(1.0, 2.6, 'round')])
# the parapets between the pinnacles on the side sections, their copings
for xa, xb in ((-8.55, -4.25), (4.25, 8.55)):
    K.box('plaster', xa, GY0 + 0.25, xb, GY1 - 0.25, ZS, ZS + 0.85)
    K.box('basalt', xa - 0.05, GY0 + 0.15, xb + 0.05, GY1 - 0.15, ZS + 0.85, ZS + 1.05)
    for y in (GY0 + 0.25, GY1 - 0.25):
        K.relief('plaster', (xa + xb) / 2, y, 0.0, -1.0 if y < gm else 1.0, -0.1, 0.12, quad(-(xb - xa) / 2 + 0.6, ZS + 0.18, (xb - xa) / 2 - 0.6, ZS + 0.62))
for xp in (-8.55, -4.25, 4.25, 8.55):
    pinnacle(xp, gm, ZS + 0.02, 1.0)
for xp in (-3.05, 3.05):
    pinnacle(xp, gm, ZM + 0.02, 1.1)
# the attic over the middle arch: its frame, the royal arms, the scrolls, the crown
K.box('plaster', -2.4, GY0 + 0.2, 2.4, GY1 - 0.2, ZM, ZA)
K.box('basalt', -2.55, GY0 + 0.1, 2.55, GY1 - 0.1, ZA, ZA + 0.25)
for y, ny in ((GY0 + 0.2, -1.0), (GY1 - 0.2, 1.0)):
    K.relief('basalt', 0.0, y, 0.0, ny, -0.1, 0.22, [(a, ZM + 0.25 + b) for a, b in K.arch_band(4.4, 2.1, 3.9, 1.85, 'rect')])
    shield = [(-1.0, ZM + 2.1), (1.0, ZM + 2.1)] + [(1.0 * math.cos(-k * math.pi / 12), ZM + 0.95 + 0.75 * math.sin(-k * math.pi / 12)) for k in range(13)]
    K.relief('basalt', 0.0, y, 0.0, ny, -0.1, 0.42, shield[::-1])
    for qx, qz in ((0.0, ZM + 1.75), (-0.45, ZM + 1.3), (0.0, ZM + 1.3), (0.45, ZM + 1.3), (0.0, ZM + 0.85)):
        K.relief('plaster', qx, y, 0.0, ny, -0.1, 0.52, [(-0.14, qz - 0.18), (0.14, qz - 0.18), (0.14, qz + 0.14), (-0.14, qz + 0.14)])
    for s in (-1, 1):                                                                      # the scrolls either side
        K.relief('basalt', s * 2.4, y, 0.0, ny, -0.1, 0.3,
                 [(s * (0.0 + 1.1 * (1 - math.cos(math.pi * k / 10)) / 2), ZM + 0.1 + 1.9 * k / 10 + 0.3 * math.sin(math.pi * k / 10)) for k in range(11)]
                 + [(0.0, ZM + 2.0), (0.0, ZM + 0.1)])
lathe_bm('basalt', 0.0, gm, ZA + 0.25, [(0.85, 0.0), (0.85, 0.35), (0.7, 0.42), (0.95, 0.9), (0.6, 1.3), (0.25, 1.45), (0.18, 1.6), (0.28, 1.75), (0.0, 1.95)], segs=12)
lathe_bm('basalt', 0.0, gm, ZA + 2.2, [(0.05, 0.0), (0.05, 0.6), (0.0, 0.7)], segs=4)
K.box('basalt', -0.28, gm - 0.05, 0.28, gm + 0.05, ZA + 2.55, ZA + 2.67)


K.build(MATS, 'azGate')
place(set(bpy.data.objects) - BEFORE, 0.0, *GATE_AT, k=GK)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ the Igreja Matriz de São Sebastião
def frame(x, y, nx, ny, z, w, h, out=0.3, t=0.3, role='basalt'):
    """A rectangular basalt frame round a door or window, the glass or the door set in it."""
    for a, b, c, d in ((-w / 2 - t, z - t, w / 2 + t, z), (-w / 2 - t, z + h, w / 2 + t, z + h + t), (-w / 2 - t, z, -w / 2, z + h), (w / 2, z, w / 2 + t, z + h)):
        K.relief(role, x, y, nx, ny, -0.1, out, quad(a, b, c, d))


def cwin(x, y, nx, ny, z, w, h, shape='round'):
    """A church window: its basalt surround standing proud, the glass set back, a sill."""
    K.relief('basalt', x, y, nx, ny, -0.1, 0.3, [(a, z + b) for a, b in K.arch_band(w + 0.44, h + 0.22, w, h, shape)])
    K.opening('glass', x, y, z, w, h, nx, ny, shape, 0.1)
    K.relief('basalt', x, y, nx, ny, -0.1, 0.42, quad(-w / 2 - 0.42, z - 0.2, w / 2 + 0.42, z + 0.02))


# the nave, the aisles, their tiled roofs
K.box('plaster', -6.0, CY, 6.0, CH[3], -0.3, 13.0)
for s in (-1, 1):
    K.box('plaster', min(s * 6.0, s * 10.0), CY, max(s * 6.0, s * 10.0), CH[3] - 1.0, -0.3, 8.0)
    K.prism_y('tile', CY + 0.1, CH[3] - 0.6, [(s * 10.6, 7.75), (s * 10.6, 7.95), (s * 5.9, 11.2), (s * 5.9, 11.0)])
K.prism_y('tile', CY + 0.1, CH[3] + 0.5, [(-6.7, 12.95), (0.0, 18.82), (6.7, 12.95), (6.7, 12.75), (0.0, 18.6), (-6.7, 12.75)])
K.prism_y('tile', CY + 0.1, CH[3] + 0.5, [(-0.3, 18.55), (0.3, 18.55), (0.0, 18.95)])
K.band('basalt', [(-6.0, CY), (6.0, CY), (6.0, CH[3]), (-6.0, CH[3])], 12.5, 12.8, 0.3)
for s in (-1, 1):
    K.band('basalt', [(min(s * 6.0, s * 10.0), CY), (max(s * 6.0, s * 10.0), CY), (max(s * 6.0, s * 10.0), CH[3] - 1.0), (min(s * 6.0, s * 10.0), CH[3] - 1.0)], 7.5, 7.8, 0.28)
K.band('basalt', [(-10.0, CY), (10.0, CY), (10.0, CH[3] - 1.0), (-10.0, CH[3] - 1.0)], -0.3, 0.55, 0.22)
# the front: pilasters, the curved gable with its coping, the aisles' scrolled tops
for xp, z1 in ((-9.6, 7.5), (-6.0, 12.5), (6.0, 12.5), (9.6, 7.5)):
    pilaster(xp, CY, 0.0, -1.0, 0.55, z1, w=0.7)
GABLE = [(-6.4, 12.8), (6.4, 12.8), (6.4, 13.5), (5.3, 14.2), (4.95, 15.2), (4.35, 16.1), (3.45, 16.9), (2.4, 17.4), (2.4, 18.0), (0.0, 19.9),
         (-2.4, 18.0), (-2.4, 17.4), (-3.45, 16.9), (-4.35, 16.1), (-4.95, 15.2), (-5.3, 14.2), (-6.4, 13.5)]
K.relief('plaster', 0.0, CY, 0.0, -1.0, -0.8, 0.0, GABLE)
cop_out = [(u + (0.0 if abs(u) < 0.01 else 0.18 * (1 if u > 0 else -1)), z + 0.2) for u, z in GABLE[2:]]
cop_in = [(u, z - 0.12) for u, z in GABLE[2:]]
K.relief('basalt', 0.0, CY, 0.0, -1.0, -0.7, 0.28, cop_out + cop_in[::-1])
K.relief('basalt', 0.0, CY, 0.0, -1.0, -0.1, 0.3, quad(-6.5, 12.55, 6.5, 12.85))
K.relief('basalt', 0.0, CY, 0.0, -1.0, -0.1, 0.3, [(0.95 * math.cos(k * math.pi / 12), 15.3 + 0.95 * math.sin(k * math.pi / 12)) for k in range(24)])
K.relief('plaster', 0.0, CY, 0.0, -1.0, -0.1, 0.36, [(0.6 * math.cos(k * math.pi / 12), 15.3 + 0.6 * math.sin(k * math.pi / 12)) for k in range(24)])
K.box('basalt', -0.09, CY - 0.4, 0.09, CY - 0.1, 19.9, 21.6)
K.box('basalt', -0.5, CY - 0.4, 0.5, CY - 0.1, 20.9, 21.1)
for s in (-1, 1):
    pinnacle(s * 6.2, CY - 0.1, 12.85, 0.85)
    K.relief('plaster', s * 8.0, CY, 0.0, -1.0, -0.8, 0.0, [(-2.2 * s, 7.8), (2.2 * s, 7.8), (2.2 * s, 8.3), (0.4 * s, 9.6), (-1.2 * s, 10.5), (-2.2 * s, 11.3)])
    K.relief('basalt', s * 8.0, CY, 0.0, -1.0, -0.7, 0.24, [(2.3 * s, 8.4), (0.45 * s, 9.75), (-1.15 * s, 10.65), (-2.15 * s, 11.45), (-2.15 * s, 11.2), (-1.25 * s, 10.4), (0.35 * s, 9.5), (2.3 * s, 8.15)])
    pinnacle(s * 9.7, CY - 0.1, 7.8, 0.7)
    # the aisle's door in its basalt frame under a little pediment, and its window
    frame(s * 8.0, CY, 0.0, -1.0, 0.55, 1.6, 3.0)
    K.relief('door', s * 8.0, CY, 0.0, -1.0, -0.1, 0.06, quad(-0.8, 0.55, 0.8, 3.55))
    K.relief('basalt', s * 8.0, CY, 0.0, -1.0, -0.1, 0.42, [(-1.4, 3.85), (1.4, 3.85), (1.4, 4.05), (0.0, 4.75), (-1.4, 4.05)])
    cwin(s * 8.0, CY, 0.0, -1.0, 5.3, 1.0, 1.7)
# the Manueline portal: its orders, the rope columns, the canopy with its pinnacles and niche
K.portal(0.0, CY, 0.55, 3.0, 5.4, 0.0, -1.0, orders=4, shape='round', frame='basalt', inner='shade', door='door', gable=0.0, step=0.4)
for s in (-1, 1):
    cx = s * 3.4
    for j in range(3):
        a0 = j * 2 * math.pi / 3
        pts = [PL.p(cx + 0.2 * math.cos(a0 + 2.2 * t), CY - 1.25 + 0.2 * math.sin(a0 + 2.2 * t), 0.75 + t * 0.4) for t in range(18)]
        tube(nm('azRope'), MATS['basalt'], pts, 0.13 * S)
    lathe('azRopeBase' + str(s), MATS['basalt'], [(r * S, z * S) for r, z in ((0.5, 0.0), (0.5, 0.45), (0.36, 0.75))], PL.p(cx, CY - 1.25, 0.0), segs=10)
    lathe('azRopeCap' + str(s), MATS['basalt'], [(r * S, z * S) for r, z in ((0.3, 0.0), (0.5, 0.4), (0.5, 0.6), (0.0, 0.62))], PL.p(cx, CY - 1.25, 7.55), segs=10)
    pinnacle(cx, CY - 1.25, 8.17, 0.75)
K.side_prism('basalt', 0.0, CY, 0.0, -1.0, 7.6, [(-0.1, 7.6), (1.55, 7.6), (1.55, 8.17), (-0.1, 8.17)])
K.relief('basalt', 0.0, CY, 0.0, -1.0, -0.1, 0.55, [(a, 8.3 + b) for a, b in K.arch_band(1.9, 2.6, 1.1, 2.1, 'round')])
K.relief('shade', 0.0, CY, 0.0, -1.0, -0.1, 0.1, [(a, 8.3 + b) for a, b in window_outline(1.1, 2.1, 'round')])
lathe_bm('statue', 0.0, CY - 0.55, 8.35, [(0.32, 0.0), (0.3, 0.9), (0.2, 1.25), (0.13, 1.4), (0.16, 1.55), (0.0, 1.75)], segs=10)
lathe_bm('gilt', 0.0, CY - 0.6, 10.75, [(0.0, 0.0), (0.22, 0.1), (0.3, 0.32), (0.22, 0.54), (0.0, 0.64)], segs=12)
# the west side of the aisle: its windows and pilaster strips; the nave's clerestory over it
for yy in (6.5, 10.6, 14.6):
    cwin(-10.0, yy, -1.0, 0.0, 3.2, 1.1, 2.4)
for yy in (4.3, 8.55, 12.6, 16.2):
    K.relief('basalt', -10.0, yy, -1.0, 0.0, -0.1, 0.24, quad(-0.35, 0.55, 0.35, 7.5))
for yy in (7.0, 11.0, 15.0):
    cwin(-6.0, yy, -1.0, 0.0, 11.4, 0.8, 0.95)
# the tower
tx0, ty0, tx1, ty1 = TOWER
tcx, tcy = (tx0 + tx1) / 2, (ty0 + ty1) / 2
TOL = [(tx0, ty0), (tx1, ty0), (tx1, ty1), (tx0, ty1)]
K.box('plaster', tx0, ty0, tx1, ty1, -0.3, 22.0)
K.band('basalt', TOL, -0.3, 0.6, 0.24)
for z in (7.5, 12.5, 17.0):
    K.string_course('basalt', TOL, z, out=0.28, h=0.3)
K.cornice('basalt', TOL, 22.0, out=0.7, h=0.75)
for cx, cy in TOL:                                                                          # long-and-short quoins, all but flush
    sx, sy = (1 if cx > tcx else -1), (1 if cy > tcy else -1)
    k, z = 0, 0.6
    while z < 21.0:
        a, b = (0.75, 0.42) if k % 2 else (0.42, 0.75)
        K.box('basalt', cx - sx * a, cy - sy * b, cx + sx * 0.025, cy + sy * 0.025, z + 0.02, z + 0.53)
        z += 0.55
        k += 1
for nx, ny, px, py in ((0.0, -1.0, tcx, ty0), (1.0, 0.0, tx1, tcy), (-1.0, 0.0, tx0, tcy), (0.0, 1.0, tcx, ty1)):
    if (nx, ny) != (-1.0, 0.0):
        cwin(px, py, nx, ny, 10.0, 0.75, 1.6, 'rect')
    if (nx, ny) == (1.0, 0.0):
        cwin(px, py, nx, ny, 3.5, 0.75, 1.5, 'rect')
    m = Matrix.Translation(PL.p(px + nx * 0.2, py + ny * 0.2, 14.6)) @ Matrix.Rotation(math.atan2(ny, nx), 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    cylinder(nm('azDial'), MATS['dial'], 1.05 * S, 0.2 * S, (0.0, 0.0, 0.0), segs=32, matrix=m)
    annulus(nm('azDialRim'), MATS['basalt'], 1.35 * S, 1.02 * S, 0.0, 0.34 * S, segs=32, matrix=m)
    for k in range(12):
        a = k * math.pi / 6
        K.blob('basalt', px + nx * 0.42 - ny * 0.82 * math.sin(a), py + ny * 0.42 + nx * 0.82 * math.sin(a), 14.6 + 0.82 * math.cos(a), 0.07)
    hcx, hcy = px + nx * 0.44, py + ny * 0.44
    bar(nm('azHand'), MATS['iron'], PL.p(hcx, hcy, 14.6), PL.p(hcx - ny * 0.25, hcy + nx * 0.25, 15.2), 0.1 * S)
    bar(nm('azHand'), MATS['iron'], PL.p(hcx, hcy, 14.6), PL.p(hcx + ny * 0.75, hcy - nx * 0.75, 14.8), 0.07 * S)
    K.relief('basalt', px, py, nx, ny, -0.1, 0.34, [(a, 17.6 + b) for a, b in K.arch_band(2.1, 3.25, 1.6, 3.0, 'round')])
    K.opening('shade', px, py, 17.6, 1.6, 3.0, nx, ny, 'round', 0.1)
    K.relief('iron', px, py, nx, ny, -0.1, 0.12, quad(-0.8, 17.6, 0.8, 18.4))
for cx, cy in TOL:                                                                          # the parapet's pinnacles
    pinnacle(cx - (0.4 if cx > tcx else -0.4), cy - (0.4 if cy > tcy else -0.4), 22.0, 0.8)
for (ax, ay), (bx, by) in zip(TOL, TOL[1:] + TOL[:1]):
    mx_, my_ = (ax + bx) / 2, (ay + by) / 2
    K.turned_box('plaster', mx_ + (tcx - mx_) * 0.08, my_ + (tcy - my_) * 0.08, math.hypot(bx - ax, by - ay) - 1.6, 0.35, 22.0, 22.75, math.atan2(by - ay, bx - ax))
    K.turned_box('basalt', mx_ + (tcx - mx_) * 0.08, my_ + (tcy - my_) * 0.08, math.hypot(bx - ax, by - ay) - 1.5, 0.45, 22.75, 22.95, math.atan2(by - ay, bx - ax))
OCT = [(tcx + 1.75 * math.cos(math.pi / 8 + k * math.pi / 4), tcy + 1.75 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
K.solid('plaster', OCT, 22.0, 24.0)
K.band('basalt', OCT, 23.7, 24.0, 0.22)
for k in range(8):
    a = k * math.pi / 4
    ap = 1.75 * math.cos(math.pi / 8)
    K.relief('shade', tcx + ap * math.cos(a), tcy + ap * math.sin(a), math.cos(a), math.sin(a), -0.05, 0.06, [(u, 22.3 + v) for u, v in window_outline(0.45, 1.1, 'round')])
DOME = ((1.95, 0.0), (1.9, 0.5), (1.6, 1.4), (1.1, 2.1), (0.5, 2.55), (0.0, 2.7))
lathe('azTowerDome', MATS['plaster'], [(r * S, z * S) for r, z in DOME], PL.p(tcx, tcy, 24.0), segs=32, smooth=True)
for k in range(8):
    a = math.pi / 8 + k * math.pi / 4
    pts = [PL.p(tcx + (r + 0.05) * math.cos(a), tcy + (r + 0.05) * math.sin(a), 24.0 + z) for r, z in DOME[:-1]]
    tube(nm('azDomeRib'), MATS['basalt'], pts, 0.1 * S)
lathe_bm('plaster', tcx, tcy, 26.5, [(0.4, 0.0), (0.4, 0.9), (0.0, 0.9)], segs=8)
lathe_bm('basalt', tcx, tcy, 27.4, [(0.55, 0.0), (0.45, 0.15), (0.0, 0.6)], segs=8)
K.box('iron', tcx - 0.06, tcy - 0.06, tcx + 0.06, tcy + 0.06, 27.9, 29.6)
K.box('iron', tcx - 0.45, tcy - 0.06, tcx + 0.45, tcy + 0.06, 28.8, 28.95)


K.build(MATS, 'azChurch')
place(set(bpy.data.objects) - BEFORE, 0.0, *CHURCH_AT, k=CK)
K = Kit(PL)


# ------------------------------------------------------------------ the calçada: every sett a block, black and white in waves
GX = GATE_AT[0]
ARCHES = ((GX, 4.4 * GK), (GX - 6.25 * GK, 2.6 * GK), (GX + 6.25 * GK, 2.6 * GK))


def black(x, y):
    """The pattern: a black border round the square, round the gates and along the church, black waves across the white."""
    if PL.r(x, y) > R_SQ - 1.2 or in_rect(x, y, C_RECT, 1.6) or in_rect(x, y, T_RECT, 1.6):
        return True
    if in_rect(x, y, G_RECT, 1.6) and not in_rect(x, y, G_RECT, 0.8):
        return True
    v = (y + 1.1 * math.sin(x / 2.1)) / 2.8
    return v - math.floor(v) < 0.38


n = int(R_SQ / SETT) + 2
for i in range(-n, n):
    for j in range(-n, n):
        x, y = (i + 0.5) * SETT, (j + 0.5) * SETT
        if not on_square(x, y) or PL.r(x, y) > R_SQ - 0.3:
            continue
        if in_rect(x, y, G_RECT, 0.3) and not any(abs(x - xc) < w / 2 - 0.1 for xc, w in ARCHES):
            continue
        jx, jy = rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03)
        hs = SETT / 2 - 0.045
        K.box('settB' if black(x, y) else 'settW', x + jx - hs, y + jy - hs, x + jx + hs, y + jy + hs, -0.05, 0.1 + rng.uniform(0.0, 0.04))
# the basalt kerb round the square's edge
for k in range(200):
    a0, a1 = 2 * math.pi * k / 200, 2 * math.pi * (k + 1) / 200
    pts = [(R_SQ * math.cos(a), R_SQ * math.sin(a)) for a in (a0, a1)]
    if not all(on_square(px_ * 0.97, py_ * 0.97) for px_, py_ in pts):
        continue
    outer = [((R_SQ + 0.55) * math.cos(a), (R_SQ + 0.55) * math.sin(a)) for a in (a1, a0)]
    K.solid('basalt', pts + outer, -0.2, 0.2)


# ------------------------------------------------------------------ lamps, benches, the garden round the edge
def lamp(x, y, h=3.6):
    """A street lamp: its iron post on a fluted base, the lantern with its cap."""
    lathe_bm('iron', x, y, 0.0, [(0.2, 0.0), (0.2, 0.25), (0.12, 0.45), (0.09, 0.9), (0.07, 0.95), (0.07, h), (0.0, h)], segs=8)
    K.box('lampGlass', x - 0.2, y - 0.2, x + 0.2, y + 0.2, h, h + 0.6)
    lathe_bm('iron', x, y, h + 0.6, [(0.34, 0.0), (0.24, 0.16), (0.0, 0.42)], segs=4, rot=math.pi / 4)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box('iron', x + sx * 0.2 - 0.025, y + sy * 0.2 - 0.025, x + sx * 0.2 + 0.025, y + sy * 0.2 + 0.025, h - 0.05, h + 0.62)


def bench(x, y, a):
    c, s_ = math.cos(a), math.sin(a)
    K.turned_box('bench', x, y, 2.0, 0.5, 0.42, 0.5, a)
    K.turned_box('bench', x - s_ * 0.27, y + c * 0.27, 2.0, 0.08, 0.55, 0.95, a)
    for u in (-0.8, 0.8):
        K.turned_box('iron', x + c * u, y + s_ * u, 0.08, 0.55, 0.0, 0.45, a)


for x, y in ((-12.0, -10.6), (12.0, -10.6), (5.0, 2.5), (-15.0, -2.0), (14.5, 1.5)):
    lamp(x, y)
for x, y, a in ((12.5, -4.5, math.pi / 2), (6.0, 8.5, math.pi), (-6.0, -16.5, 0.0)):
    bench(x, y, a)
K.build(MATS, 'az')
K = Kit(PL)


def bush(x, y, r, seed):
    """A hydrangea: a mound of leaves studded with the round blue flower heads."""
    br = random.Random(seed)
    for k in range(5):
        a, d = br.uniform(0, 2 * math.pi), br.uniform(0.0, r * 0.5)
        K.blob('leaves', x + d * math.cos(a), y + d * math.sin(a), r * 0.55, r * br.uniform(0.55, 0.75), 0.8)
    for k in range(9):
        a, e = br.uniform(0, 2 * math.pi), br.uniform(0.5, 1.0)
        K.blob('hydrangea' if k % 3 else 'hydrangea2', x + r * 0.75 * e * math.cos(a), y + r * 0.75 * e * math.sin(a), r * (0.65 + 0.45 * (1.0 - e)), r * 0.24)


BEDS = []
for k in range(44):
    for rr, da in ((R_SQ + 1.6, 0.0), (R_SQ + 3.1, 0.07)):
        a = 2 * math.pi * (k + 0.5) / 44 + da
        x, y = rr * math.cos(a), rr * math.sin(a)
        if y < 6.0 and not in_rect(x, y, C_RECT, 1.6) and not in_rect(x, y, T_RECT, 1.6) and PL.r(x, y) < PL.reach - 1.4 and scenery._nz(x * 0.22, y * 0.22, 4.1) > -0.2:
            BEDS.append((x, y))
for k, (x, y) in enumerate(BEDS):
    bush(x, y, 0.95, 300 + k)
K.build(MATS, 'azBeds')
STRUCT = [C_RECT, T_RECT]


def avoid(x, y, r):
    xm, ym, rr = x / S + PL.ox, y / S + PL.oy, r / S + 0.6
    return PL.r(xm, ym) < R_SQ + 1.0 + rr or any(a - rr < xm < c + rr and b - rr < ym < d + rr for a, b, c, d in STRUCT)


def behind(x, y):
    """Trees in groups round the north of the square and behind the church."""
    xm, ym = x / S + PL.ox, y / S + PL.oy
    return min(1.0, (ym - 6.0) / 4.0)


wood(land, behind, kind='mixed', size=0.06, density=1.0, cap=34, seed=19, edge=0.3, gaps=0.3, avoid=avoid)
grass_drifts(land, None, size=0.02, density=1.0, cap=260, seed=29, colours=('#62833d', '#71904a', '#5a7a38'), avoid=avoid)

SPOTS = [(0.5, -10.4), (-1.0, -9.8), (-2.5, -13.8), (2.5, -15.0), (-8.3, -11.6), (8.3, -12.0), (-9.0, 0.8), (-7.8, 0.2), (4.0, -2.0),
         (9.0, 3.0), (-14.0, -4.0), (-4.0, -18.0), (12.0, 7.5), (15.0, -6.0), (-1.5, -4.5), (6.0, -18.5)]
K.people(SPOTS, PL.people_scale(1.5), seed=1783)

render('azores')
