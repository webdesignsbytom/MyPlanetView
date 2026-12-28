# Port Royal, Jamaica, in the high-quality look (hq.py, parts.py), laid out in metres and drawn big: Fort Charles,
# the English brick fort of the 1650s at the end of the Palisadoes, standing for the old town the 1692 earthquake
# drowned, with the harbour lapping round its sea walls. Its ramparts in coursed red brick, battered and laid in
# courses in relief, on a limestone plinth, the limestone cordon along their tops; the sharp ship's-bow point to
# the sea and the angled bastion on the land front; the thick brick parapet cut right through by splayed embrasures
# with stone soles; behind it the flagged gun platform with a cannon at every embrasure, each a turned iron barrel
# with its reinforces, muzzle swell, bore and cascabel, its trunnions on a stepped wooden truck carriage on four
# wheels, on a plank platform. The stone gateway on the front, its arch, pilasters, cornice and pediment, the gate
# leaves set back in it. Inside: the parade lawn and its paths; the old museum building in brick with stone quoins,
# arched windows recessed in stone surrounds with glazing bars and open louvred shutters, a pedimented doorway and
# a hipped roof of tiles laid in courses with ridge tiles; the two-storey old quarters, brick below and rendered
# above, sash windows with shutters, string course, cornice, a hipped shingle roof with chimneys; casemate doors in
# the ramparts' inner faces, the stair up, and Nelson's Quarterdeck, the timber walk on the north rampart. Outside:
# the Giddy House, the brick artillery store the 1907 earthquake left tilted half into the sand, its arched windows
# and door recessed in their dressings, its hipped slate roof; beside it the Victoria Battery's round gun pit with
# its big gun on a traversing slide, tipped too. Sand, wet sand and rocks at the water's edge, the shallows and
# the harbour, palms with ringed trunks and crowns of fronds, visitors.
# The ground is one piece with the base (ground_tile): the sea level with the turf top, matte over the edge.
# Run: blender -b --factory-startup -P port-royal.py -- port-royal-1024.png 1024 port-royal.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mnoise

setup(base=False)
S = 0.0285                                            # metres to the tile's units
PL = Plan(S)
K = Kit(PL)
MAIN = K
REACH = PL.reach                                      # the base's radius in metres
rng = random.Random(5307)


def use(kit):
    global K
    K = kit


# ------------------------------------------------------------------ materials
def stone(name, base, vary, rough=0.8, bump=0.16, cav=0.55, scale=2.5):
    return cavity(material(name, base, rough, vary=vary, vary_scale=1.0 / (scale * S), bump=bump, bump_scale=1.0 / (0.3 * S)), 0.008, cav)


def bricks(name, base, mortar, vary, w=0.85, h=0.3):
    return cavity(ashlar(name, base, mortar, vary, w, h, S, rough=0.86), 0.008, 0.5)


def roofing(name, base, gap, vary, w, h, rough=0.72):
    """Tiles, shingles or slates: their columns and joints laid on the slopes (the courses are in the geometry)."""
    return cavity(ashlar(name, base, gap, vary, w, h, S, rough=rough), 0.006, 0.6)


MATS = {
    'brick': bricks('prBrick', '#b3603f', '#dac7a7', '#a05236'),
    'brickM': bricks('prBrickM', '#a9573b', '#dccbb0', '#984c33'),
    'brickG': bricks('prBrickG', '#a85c3f', '#d5c3a4', '#954d34'),
    'brickR': stone('prBrickR', '#8f4631', '#823f2c', rough=0.78),
    'stone': stone('prStone', '#ece3cd', '#dfd5bc', rough=0.75),
    'stone2': cavity(ashlar('prAshlar', '#e6dbc1', '#c4b79b', '#d9cdb2', 1.0, 0.5, S), 0.01, 0.5),
    'flags': cavity(ashlar('prFlags', '#cfc1a1', '#ab9e80', '#c3b594', 1.2, 0.9, S), 0.01, 0.55),
    'iron': material('prIron', '#3e4146', 0.42, vary='#484c52', vary_scale=1.0 / (1.0 * S), metallic=0.55),
    'carriage': material('prCarriage', '#74502f', 0.7, vary='#634428', vary_scale=1.0 / (0.8 * S), bump=0.1, bump_scale=1.0 / (0.15 * S)),
    'plank': material('prPlank', '#a2825b', 0.8, vary='#8d6f4e', vary_scale=1.0 / (0.7 * S), bump=0.15, bump_scale=1.0 / (0.12 * S)),
    'tile': roofing('prTile', '#c26c47', '#8f4a31', '#b25e3e', 0.42, 0.55),
    'shingle': roofing('prShingle', '#978c7c', '#6c6357', '#867b6d', 0.36, 0.5),
    'slate': roofing('prSlate', '#646d7a', '#454c55', '#5a636f', 0.4, 0.5, rough=0.55),
    'ridge': stone('prRidge', '#a04e33', '#91462e', rough=0.72),
    'ridgeG': stone('prRidgeG', '#555d66', '#4d545c', rough=0.6),
    'glass': material('prGlass', '#43596d', 0.32, vary='#50677b', vary_scale=1.0 / (2.0 * S)),
    'sash': material('prSash', '#f1ece1', 0.6),
    'shutter': cavity(banded(material('prShutter', '#4f8160', 0.62, vary='#46755a', vary_scale=1.0 / (3.0 * S)), 'Z', 0.314 / (0.13 * S), strength=0.35), 0.004, 0.6),
    'door': cavity(material('prDoor', '#6c472b', 0.62, vary='#5c3c24', vary_scale=1.0 / (0.6 * S), bump=0.1, bump_scale=1.0 / (0.1 * S)), 0.004, 0.6),
    'render': stone('prRender', '#f1e8d3', '#e7dcc4', rough=0.85),
    'conc': stone('prConc', '#d6cdb9', '#c9bfa9', rough=0.85),
    'rock': cavity(material('prRock', '#958d80', 0.9, vary='#7d7667', vary_scale=1.0 / (1.2 * S), bump=0.6, bump_scale=1.0 / (0.3 * S)), 0.02, 0.6),
    'trunk': cavity(material('prTrunk', '#978368', 0.9, vary='#83705a', vary_scale=1.0 / (0.8 * S), bump=0.4, bump_scale=1.0 / (0.15 * S)), 0.01, 0.6),
    'frondA': material('prFrondA', '#4d8b3b', 0.75, vary='#447d34', vary_scale=1.0 / (1.5 * S)),
    'frondB': material('prFrondB', '#60a046', 0.75, vary='#56903e', vary_scale=1.0 / (1.5 * S)),
    'nut': material('prNut', '#7d5c31', 0.7),
    'grapeA': material('prGrapeA', '#5d8a3f', 0.8, vary='#527c37', vary_scale=1.0 / (1.0 * S), bump=0.35, bump_scale=1.0 / (0.2 * S)),
    'grapeB': material('prGrapeB', '#6f9c49', 0.8, vary='#638e41', vary_scale=1.0 / (1.0 * S), bump=0.35, bump_scale=1.0 / (0.2 * S)),
    'drift': cavity(material('prDrift', '#a89c8a', 0.85, vary='#968a78', vary_scale=1.0 / (0.6 * S), bump=0.3, bump_scale=1.0 / (0.1 * S)), 0.006, 0.6),
}
GM = [material('prSand', '#e5d4aa', 0.92, vary='#d8c598', vary_scale=1.0 / (4.0 * S), bump=0.3, bump_scale=1.0 / (0.4 * S)),
      material('prGrass', '#95ae5d', 0.9, vary='#879f52', vary_scale=1.0 / (3.0 * S), bump=0.3, bump_scale=1.0 / (0.4 * S)),
      material('prLawn', '#87ab56', 0.9, vary='#7b9e4c', vary_scale=1.0 / (3.0 * S), bump=0.3, bump_scale=1.0 / (0.4 * S)),
      material('prPath', '#dacdb2', 0.88, vary='#ccbfa2', vary_scale=1.0 / (1.5 * S), bump=0.25, bump_scale=1.0 / (0.25 * S)),
      material('prWet', '#cfba90', 0.7, vary='#c3ad83', vary_scale=1.0 / (3.0 * S), bump=0.15, bump_scale=1.0 / (0.4 * S)),
      material('prFoam', '#eef3ee', 0.55, vary='#e2ece8', vary_scale=1.0 / (1.0 * S)),
      material('prShallow', '#5ec4be', 0.14, vary='#6acbc3', vary_scale=1.0 / (5.0 * S), bump=0.03, bump_scale=1.0 / (1.2 * S), coat=0.4),
      material('prMid', '#3fa4b5', 0.14, vary='#49adbc', vary_scale=1.0 / (6.0 * S), bump=0.03, bump_scale=1.0 / (1.5 * S), coat=0.4),
      material('prSea', '#2d86a4', 0.14, vary='#3791ad', vary_scale=1.0 / (8.0 * S), bump=0.03, bump_scale=1.0 / (1.8 * S), coat=0.4)]
SAND, GRASS, LAWN, PATH, WET, FOAM, SHAL, MID, SEA = range(9)


# ------------------------------------------------------------------ plan helpers
def seg_d(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - dx * t, py - ay - dy * t)


def inside(poly, x, y):
    c = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            c = not c
    return c


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def rect(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def tidy(pts):
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) > 1e-5 or abs(p[1] - out[-1][1]) > 1e-5:
            out.append(p)
    if len(out) > 1 and abs(out[0][0] - out[-1][0]) < 1e-5 and abs(out[0][1] - out[-1][1]) < 1e-5:
        out.pop()
    return out


def area(pts):
    return 0.5 * sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))


def circle(cx, cy, r, n=40, a0=0.0, a1=2 * math.pi, closed=True):
    m = n if closed else n + 1
    return [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(m)]


# ------------------------------------------------------------------ the fort's plan
# Fort Charles: the ship's-bow point to the sea on the west (A), the land front with its gate (B-C), the angled
# bastion on the south-east (D), the east curtain, the north rampart with Nelson's Quarterdeck (counter-clockwise).
OUTER = [(-42.0, -3.0), (-29.0, -28.0), (3.0, -33.0), (15.0, -40.0), (25.0, -25.0), (27.0, 9.0), (21.0, 26.0), (-20.0, 29.0), (-34.0, 16.0)]
NV = len(OUTER)
Z0 = 0.9                                              # the spit's level over the sea
ZR = Z0 + 5.2                                         # the gun platform
HP = 1.7                                              # the parapet over it
T = 2.6                                               # the parapet's thickness
BAT = 0.45                                            # the scarp's batter, foot to top
WALL = 9.0                                            # the rampart's width
TS = 0.6                                              # the inner faces' skin
WO, WI = 2.7, 1.0                                     # an embrasure's mouth and throat
PAR_O = offset_outline(OUTER, -BAT)
PAR_I = offset_outline(OUTER, -BAT - T)
INNER = offset_outline(OUTER, -WALL)
LAWN_POLY = offset_outline(OUTER, -WALL + 0.05)
EDGES = list(zip(OUTER, OUTER[1:] + OUTER[:1]))
GATE_EDGE, GATE_T = 1, 0.62


def edge(k, pts=OUTER):
    (ax, ay), (bx, by) = pts[k], pts[(k + 1) % NV]
    L = math.hypot(bx - ax, by - ay)
    ex, ey = (bx - ax) / L, (by - ay) / L
    return ax, ay, ex, ey, ey, -ex, L                    # start, along, outward normal, length


def d_fort(x, y):
    d = min(seg_d(x, y, ax, ay, bx, by) for (ax, ay), (bx, by) in EDGES)
    return -d if inside(OUTER, x, y) else d


XS = [(-80.0, -2.0), (-48.0, -8.0), (-38.0, -17.0), (26.0, -17.0), (36.0, 8.0), (80.0, 22.0)]


def xs(y):
    for (y0, x0), (y1, x1) in zip(XS, XS[1:]):
        if y <= y1:
            return x0 + (x1 - x0) * (y - y0) / (y1 - y0)
    return XS[-1][1]


def water(x, y):
    """Metres into the sea (>0), or onto the land (<0): the harbour round the bow and the north wall, the land to the east."""
    wb = 4.5 + 1.0 * math.sin(0.21 * x + 0.13 * y)
    return min(d_fort(x, y) - wb, xs(y) - x)


BS = 4.0                                              # the beach's slope down to the water


def ground_m(x, y):
    w = water(x, y)
    if w >= 0.0:
        return 0.0
    return Z0 * smooth(-w / BS)


PATHS = [([(-9.2, -31.5), (-6.5, -38.0), (3.0, -44.0), (15.5, -46.0), (26.0, -41.0), (29.5, -31.0), (33.0, -29.6), (36.6, -28.2)], 1.25),
         ([(-9.6, -21.0), (-10.0, -5.0)], 1.1), ([(-24.0, -4.5), (15.0, -4.5)], 1.1), ([(-16.0, -4.5), (-16.0, -1.0)], 1.0),
         ([(9.5, -4.5), (9.5, 0.0)], 1.0), ([(5.0, -4.5), (6.0, 14.5)], 1.0)]


def on_path(x, y):
    for pts, hw in PATHS:
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            if seg_d(x, y, ax, ay, bx, by) < hw:
                return True
    return False


def pick(z, nzl, x, y):
    mx, my = x / S, y / S
    w = water(mx, my)
    if w > 0.0:
        if w < 0.6:
            return FOAM
        w = max(w, 1.6 * (math.hypot(mx, my) - REACH + 7.0))   # deepening offshore: one sea colour round the rim
        return SHAL if w < 3.5 else MID if w < 7.5 else SEA
    if w > -0.9:
        return WET
    if on_path(mx, my):
        return PATH
    if inside(LAWN_POLY, mx, my):
        return LAWN
    if w < -5.0 and d_fort(mx, my) > 2.5 and mnoise.noise(Vector((mx * 0.08, my * 0.08, 3.1))) > 0.12:
        return GRASS
    return SAND


land = ground_tile(lambda x, y: ground_m(x / S, y / S) * S, GM, pick, rings=300, segs=900)


# ------------------------------------------------------------------ building helpers
def at(x, y, nx, ny, u, d=0.0):
    return x - ny * u + nx * d, y + nx * u + ny * d


def sweep(role, outline, prof):
    """A closed profile of (offset out from the outline, z) swept round the outline: one solid ring."""
    bm = K.bm(role)
    rings = [[bm.verts.new(PL.p(x, y, z)) for x, y in offset_outline(outline, d)] for d, z in prof]
    n = len(outline)
    for a, b in zip(rings, rings[1:] + rings[:1]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))


def head(uc, w, h1, shape, n=12):
    hw = w / 2
    if shape == 'rect':
        return [(uc - hw, h1), (uc + hw, h1)]
    if shape == 'round':
        return [(uc - hw * math.cos(math.pi * k / n), h1 + hw * math.sin(math.pi * k / n)) for k in range(n + 1)]
    rise = 0.22 * w                                   # segmental
    rr = (hw * hw + rise * rise) / (2 * rise)
    a0 = math.asin(hw / rr)
    return [(uc + rr * math.sin(-a0 + 2 * a0 * k / n), h1 + rise - rr + rr * math.cos(-a0 + 2 * a0 * k / n)) for k in range(n + 1)]


def lines(o):
    uc, w, h0, h1, shape = o[:5]
    return [(uc - w / 2, h0), (uc + w / 2, h0)], head(uc, w, h1, shape)


def top_of(o):
    return max(z for _, z in lines(o)[1])


def outline(o, grow=0.0):
    uc, w, h0, h1, shape = o[:5]
    lo, up = lines((uc, w + 2 * grow, h0 - grow, h1 + (grow if shape == 'rect' else 0.0), shape))
    return tidy(lo + up[::-1])


def band(uc, wo, wi, z0, h1, shape, up_o=0.0):
    """The U-shaped band between two openings of one shape (a frame, an arch's ring), open at its foot."""
    outer = head(uc, wo, h1 + up_o, shape)
    inner = head(uc, wi, h1, shape)
    return tidy([(uc - wo / 2, z0)] + outer + [(uc + wo / 2, z0), (uc + wi / 2, z0)] + inner[::-1] + [(uc - wi / 2, z0)])


def keystone(R, role, uc, top, bw, pr):
    R(role, -0.05, pr + 0.08, [(uc - 0.18, top - 0.08), (uc + 0.18, top - 0.08), (uc + 0.26, top + bw + 0.18), (uc - 0.26, top + bw + 0.18)])


def fill(x, y, nx, ny, t, o):
    """What stands in an opening, set back in it, and its surround on the wall."""
    uc, w, h0, h1, shape, kind = o[:6]
    opt = o[6] if len(o) > 6 else {}
    R = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    a, b = uc - w / 2, uc + w / 2
    bk = -t
    fr = opt.get('frame', 'stone')
    top = top_of(o)
    if kind in ('sash', 'arched', 'closed'):
        bw, pr = opt.get('b', 0.2), opt.get('proud', 0.09)
        R(fr, -0.05, pr, band(uc, w + 2 * bw, w + 0.02, h0, h1, shape, bw if shape == 'rect' else 0.0))
        R(opt.get('sill', fr), -0.05, pr + 0.13, rect(a - bw - 0.1, h0 - 0.2, b + bw + 0.1, h0 + 0.03))
        if shape == 'round':
            keystone(R, opt.get('key', fr), uc, top, bw, pr)
        if kind == 'closed':                          # boarded shutters shut in the opening
            R('door', bk - 0.03, bk + 0.07, outline(o, 0.02))
            R('door', bk - 0.02, bk + 0.13, rect(uc - 0.04, h0 - 0.02, uc + 0.04, top + 0.02))
            for zz in (h0 + 0.3, h1 - 0.2):
                R('iron', bk - 0.02, bk + 0.12, rect(a - 0.02, zz - 0.04, b + 0.02, zz + 0.04))
        else:
            R('glass', bk - 0.03, bk + 0.03, outline(o, 0.02))
            if shape == 'rect':                       # six over six
                for u in (a + w / 3, a + 2 * w / 3):
                    R('sash', bk - 0.01, bk + 0.08, rect(u - 0.035, h0 - 0.02, u + 0.035, h1 + 0.02))
                for f, th in ((0.25, 0.035), (0.5, 0.06), (0.75, 0.035)):
                    zz = h0 + (h1 - h0) * f
                    R('sash', bk - 0.01, bk + 0.09, rect(a - 0.02, zz - th, b + 0.02, zz + th))
            else:
                R('sash', bk - 0.01, bk + 0.08, rect(uc - 0.04, h0 - 0.02, uc + 0.04, top - 0.01))
                for zz in (h0 + (h1 - h0) * 0.5, h1):
                    R('sash', bk - 0.01, bk + 0.09, rect(a - 0.02, zz - 0.04, b + 0.02, zz + 0.04))
                hw = w / 2
                for ang in (math.radians(45.0), math.radians(135.0)):
                    ca, sa = math.cos(ang), math.sin(ang)
                    R('sash', bk - 0.01, bk + 0.08, [(uc - 0.03 * sa, h1 + 0.03 * ca), (uc + hw * ca - 0.03 * sa, h1 + hw * 0.97 * sa + 0.03 * ca),
                                                     (uc + hw * ca + 0.03 * sa, h1 + hw * 0.97 * sa - 0.03 * ca), (uc + 0.03 * sa, h1 - 0.03 * ca)])
        if opt.get('shutters'):
            zt_ = h1 if shape == 'rect' else h1 + 0.25 * w
            for s in (-1, 1):
                u0 = uc + s * (w / 2 + bw + 0.05)
                u1 = u0 + s * (0.45 * w)
                R('shutter', 0.02, 0.09, rect(min(u0, u1), h0 + 0.02, max(u0, u1), zt_))
                R('shutter', 0.02, 0.12, rect(min(u0, u1), h0 + 0.02, max(u0, u1), h0 + 0.1))
                R('shutter', 0.02, 0.12, rect(min(u0, u1), zt_ - 0.08, max(u0, u1), zt_))
        hood = opt.get('hood')
        hw = w / 2 + bw + 0.25
        tz = top + (bw if shape == 'rect' else 0.0)
        if hood == 'cornice':
            R(fr, -0.05, pr + 0.24, rect(uc - hw, tz + 0.06, uc + hw, tz + 0.3))
            R(fr, -0.05, pr + 0.12, rect(uc - hw + 0.12, tz - 0.02, uc + hw - 0.12, tz + 0.08))
    elif kind == 'door':
        bw, pr = opt.get('b', 0.25), opt.get('proud', 0.12)
        R(fr, -0.05, pr, band(uc, w + 2 * bw, w + 0.02, h0 - 0.12, h1, shape, bw if shape == 'rect' else 0.0))
        R('door', bk - 0.03, bk + 0.06, rect(a - 0.02, h0 - 0.02, b + 0.02, h1 + 0.02))
        hh = h1 - h0
        for s in (-1, 1):
            u0, u1 = sorted((uc + s * 0.1, uc + s * (w / 2 - 0.13)))
            R('door', bk - 0.02, bk + 0.12, rect(u0, h0 + 0.22, u1, h0 + 0.44 * hh))
            R('door', bk - 0.02, bk + 0.12, rect(u0, h0 + 0.54 * hh, u1, h1 - 0.16))
        if shape == 'round':                          # the fanlight over the transom
            R('glass', bk - 0.03, bk + 0.03, [(a - 0.02, h1)] + head(uc, w + 0.04, h1, 'round')[1:-1] + [(b + 0.02, h1)])
            R(fr, bk - 0.03, bk + 0.16, rect(a - 0.02, h1 - 0.05, b + 0.02, h1 + 0.1))
            hw = w / 2
            for ang in (math.radians(40.0), math.radians(90.0), math.radians(140.0)):
                ca, sa = math.cos(ang), math.sin(ang)
                R('sash', bk - 0.01, bk + 0.08, [(uc - 0.03 * sa, h1 + 0.03 * ca), (uc + hw * ca - 0.03 * sa, h1 + hw * 0.97 * sa + 0.03 * ca),
                                                 (uc + hw * ca + 0.03 * sa, h1 + hw * 0.97 * sa - 0.03 * ca), (uc + 0.03 * sa, h1 - 0.03 * ca)])
            keystone(R, fr, uc, top, bw, pr)
        R(fr, bk - 0.05, 0.42, rect(a - 0.3, h0 - 0.22, b + 0.3, h0 + 0.02))
        if opt.get('hood') == 'pediment':
            hw = w / 2 + bw + 0.45
            tz = top + bw + 0.1
            R(fr, -0.05, pr + 0.3, rect(uc - hw, tz, uc + hw, tz + 0.28))
            R(fr, -0.05, pr + 0.22, [(uc - hw, tz + 0.27), (uc + hw, tz + 0.27), (uc, tz + 0.27 + hw * 0.42)])
            R(fr, -0.05, pr + 0.32, [(uc - hw - 0.1, tz + 0.25), (uc, tz + 0.37 + hw * 0.42 + 0.05), (uc + hw + 0.1, tz + 0.25),
                                     (uc + hw - 0.15, tz + 0.25), (uc, tz + 0.2 + hw * 0.42), (uc - hw + 0.15, tz + 0.25)])
            for s in (-1, 1):                          # the pilasters of the doorcase
                u = uc + s * (w / 2 + bw + 0.22)
                R(fr, -0.05, pr + 0.08, rect(u - 0.2, h0 - 0.1, u + 0.2, tz))
        if opt.get('plaque'):
            R(fr, -0.05, pr + 0.06, rect(uc - 1.15, top + bw + 0.2, uc + 1.15, top + bw + 0.75))
            R(fr, -0.05, pr + 0.1, rect(uc - 1.0, top + bw + 0.3, uc + 1.0, top + bw + 0.65))
    elif kind == 'casemate':
        R(opt.get('ring', 'stone'), -0.05, 0.12, band(uc, w + 0.75, w + 0.02, h1, h1, 'round'))
        for s in (-1, 1):
            u = uc + s * (w / 2 + 0.2)
            R('stone', -0.05, 0.16, rect(u - 0.26, h1 - 0.3, u + 0.26, h1 + 0.02))
        keystone(R, 'stone', uc, top, 0.35, 0.1)
        R('door', bk - 0.03, bk + 0.06, outline(o, 0.02))
        for k in range(1, 5):                         # its boards
            u = a + w * k / 5
            R('door', bk - 0.02, bk + 0.1, rect(u - 0.03, h0, u + 0.03, top - 0.02 if abs(u - uc) < 0.4 else h1 + 0.25))
        for zz in (h0 + 0.5, h0 + 1.6):
            R('iron', bk - 0.02, bk + 0.13, rect(a + 0.08, zz - 0.05, b - 0.08, zz + 0.05))
        R('stone', bk - 0.05, 0.25, rect(a - 0.15, h0 - 0.2, b + 0.15, h0 + 0.03))
    elif kind == 'gate':
        R('stone2', -0.05, 0.22, band(uc, w + 1.1, w + 0.02, h0 - 0.1, h1, 'round'))
        R('stone2', -0.05, 0.12, band(uc, w + 1.6, w + 1.0, h1, h1, 'round'))
        for s in (-1, 1):
            u = uc + s * (w / 2 + 0.3)
            R('stone2', -0.05, 0.32, rect(u - 0.38, h1 - 0.38, u + 0.38, h1 + 0.02))
        keystone(R, 'stone2', uc, top, 0.55, 0.22)
        R('door', bk - 0.03, bk + 0.06, outline(o, 0.02))
        R('door', bk - 0.02, bk + 0.15, rect(uc - 0.06, h0, uc + 0.06, top - 0.03))
        for s in (-1, 1):
            u0, u1 = sorted((uc + s * 0.15, uc + s * (w / 2 - 0.15)))
            for zz in (h0 + 0.6, h0 + 1.7, h0 + 2.8):
                R('iron', bk - 0.02, bk + 0.13, rect(u0, zz - 0.06, u1, zz + 0.06))
        R('door', bk - 0.02, bk + 0.11, rect(uc + 0.3, h0 + 0.05, uc + 1.2, h0 + 2.05))
        R('stone2', bk - 0.05, 0.3, rect(a - 0.2, h0 - 0.25, b + 0.2, h0 + 0.03))


def wall(role, x, y, nx, ny, lo, hi, zb, zt, t, cols):
    """A wall's face from u = lo to hi and zb to zt, a skin t thick in front of the wall's core, pierced right
    through by its openings in columns [(A, B, openings)]: the core shows at the back of each, the reveals between."""
    d0 = -t - 0.05

    def piece(poly):
        poly = tidy(poly)
        if len(poly) >= 3 and abs(area(poly)) > 1e-4:
            K.relief(role, x, y, nx, ny, d0, 0.0, poly)
    cur = lo
    for A, B, ops in sorted(cols, key=lambda c: c[0]):
        A, B = max(A, lo), min(B, hi)
        if A > cur + 1e-4:
            piece(rect(cur, zb, A, zt))
        prev = [(A, zb), (B, zb)]
        for o in sorted(ops, key=lambda o: o[2]):
            lower, upper = lines(o)
            piece([(A, prev[0][1])] + prev + [(B, prev[-1][1]), (B, lower[-1][1])] + lower[::-1] + [(A, lower[0][1])])
            if lower[0][0] > A + 1e-4:
                piece(rect(A, lower[0][1], lower[0][0], upper[0][1]))
            if lower[-1][0] < B - 1e-4:
                piece(rect(lower[-1][0], lower[-1][1], B, upper[-1][1]))
            prev = upper
        piece([(A, prev[0][1])] + prev + [(B, prev[-1][1]), (B, zt), (A, zt)])
        cur = B
    if hi > cur + 1e-4:
        piece(rect(cur, zb, hi, zt))
    for A, B, ops in cols:
        for o in ops:
            fill(x, y, nx, ny, t, o)


def face_of(x0, y0, x1, y1, side):
    return {'S': ((x0 + x1) / 2, y0, 0.0, -1.0, x1 - x0), 'N': ((x0 + x1) / 2, y1, 0.0, 1.0, x1 - x0),
            'W': (x0, (y0 + y1) / 2, -1.0, 0.0, y1 - y0), 'E': (x1, (y0 + y1) / 2, 1.0, 0.0, y1 - y0)}[side]


def skin_range(side, L, skinned, t):
    lo, hi = -L / 2, L / 2
    if side == 'W':
        if 'S' in skinned:
            hi -= t + 0.05
        if 'N' in skinned:
            lo += t + 0.05
    elif side == 'E':
        if 'S' in skinned:
            lo += t + 0.05
        if 'N' in skinned:
            hi -= t + 0.05
    return lo, hi


def block(role, x0, y0, x1, y1, zb, zt, t, sides, core_z0=None):
    """A block of masonry whose skinned sides ({side: columns}) are real walls t thick, pierced by their openings."""
    ins = {s: (t if s in sides else 0.003) for s in 'SWNE'}
    K.box(role, x0 + ins['W'], y0 + ins['S'], x1 - ins['E'], y1 - ins['N'], zb if core_z0 is None else core_z0, zt - 0.03)
    for s, cols in sides.items():
        fx, fy, nx, ny, L = face_of(x0, y0, x1, y1, s)
        lo, hi = skin_range(s, L, sides, t)
        wall(role, fx, fy, nx, ny, lo, hi, zb, zt, t, cols)


def quoins(x0, y0, x1, y1, corners, z0, z1, role='stone', h=0.55, gap=0.06, out=0.07):
    """Long-and-short stones up a building's corners: one L-shaped stone a course, wrapping round."""
    k = 0
    z = z0
    while z + h <= z1 + 0.01:
        lng, sht = (0.75, 0.42) if k % 2 == 0 else (0.42, 0.75)
        for c in corners:
            sx, sy = (1 if c in ('SW', 'NW') else -1), (1 if c in ('SW', 'SE') else -1)
            cx, cy = (x0 if sx > 0 else x1), (y0 if sy > 0 else y1)
            ox, oy = cx - sx * out, cy - sy * out
            poly = [(ox, oy), (cx + sx * lng, oy), (cx + sx * lng, cy + sy * 0.3), (cx + sx * 0.3, cy + sy * 0.3), (cx + sx * 0.3, cy + sy * sht), (ox, cy + sy * sht)]
            K.solid(role, poly, z, z + h - gap)
        z += h
        k += 1


def loft(role, rings):
    bm = K.bm(role)
    vs = [[bm.verts.new(PL.p(x, y, z)) for x, y, z in r] for r in rings]
    n = len(rings[0])
    bm.faces.new(vs[0][::-1])
    bm.faces.new(vs[-1])
    for a, b in zip(vs, vs[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))


def beam(role, a, b, w, h):
    """A bar of w x h from a to b (plan metres with z), its h kept upright."""
    A, B = PL.p(*a), PL.p(*b)
    v = B - A
    side = v.cross(Vector((0, 0, 1)))
    if side.length < 1e-9:
        side = Vector((1, 0, 0))
    side.normalize()
    up = side.cross(v).normalized()
    sw, sh = side * (w * S / 2), up * (h * S / 2)
    bm = K.bm(role)
    front = [bm.verts.new(A + p) for p in (-sw - sh, sw - sh, sw + sh, -sw + sh)]
    back = [bm.verts.new(B + p) for p in (-sw - sh, sw - sh, sw + sh, -sw + sh)]
    add_prism(bm, front, back)


def coursed_hip(role, x0, y0, x1, y1, ze, pitch=26.0, ov=0.45, course=0.8, lip=0.09, ridge='ridge'):
    """A hipped roof laid in courses (tiles, shingles, slates), each course a ring standing proud of the one above,
    with ridge tiles up its hips and along its ridge. Returns the ridge's height."""
    tp = math.tan(math.radians(pitch))
    X0, Y0, X1, Y1 = x0 - ov, y0 - ov, x1 + ov, y1 + ov
    hmin = min(X1 - X0, Y1 - Y0) / 2
    z_e = ze - 0.05 - ov * tp
    n = max(2, round(hmin / course))

    def rr(i, z):
        return [(X0 + i, Y0 + i, z), (X1 - i, Y0 + i, z), (X1 - i, Y1 - i, z), (X0 + i, Y1 - i, z)]
    for k in range(n):
        i0, i1 = hmin * k / n, min(hmin * (k + 1) / n, hmin - 0.03)
        z0, z1 = z_e + i0 * tp, z_e + i1 * tp
        loft(role, [rr(i0, z0 - 0.04), rr(i0, z0 + lip), rr(i1, z1)])
    zr = z_e + (hmin - 0.03) * tp
    cx0, cy0, cx1, cy1 = X0 + hmin, Y0 + hmin, X1 - hmin, Y1 - hmin
    for (ex, ey), (rx, ry) in (((X0, Y0), (cx0, cy0)), ((X1, Y0), (cx1, cy0)), ((X1, Y1), (cx1, cy1)), ((X0, Y1), (cx0, cy1))):
        beam(ridge, (ex, ey, z_e + lip + 0.06), (rx, ry, zr + 0.08), 0.32, 0.22)
    if abs(cx1 - cx0) + abs(cy1 - cy0) > 0.1:
        beam(ridge, (cx0, cy0, zr + 0.08), (cx1, cy1, zr + 0.08), 0.36, 0.24)
    return zr


def lathe_axis(role, prof, o, ax, p1, p2, segs=14):
    """A solid turned about the axis ax through o (metres): prof [(radius, along)] from one end to the other."""
    bm = K.bm(role)
    rings = []
    for r, t in prof:
        c = o + ax * t
        if r < 1e-4:
            rings.append([bm.verts.new(PL.p(c.x, c.y, c.z))])
        else:
            ring = []
            for k in range(segs):
                q = c + (p1 * math.cos(2 * math.pi * k / segs) + p2 * math.sin(2 * math.pi * k / segs)) * r
                ring.append(bm.verts.new(PL.p(q.x, q.y, q.z)))
            rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1:
            for k in range(segs):
                bm.faces.new((a[0], b[(k + 1) % segs], b[k]))
        elif len(b) == 1:
            for k in range(segs):
                bm.faces.new((a[k], a[(k + 1) % segs], b[0]))
        else:
            for k in range(segs):
                bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))
    if len(rings[0]) > 1:
        bm.faces.new(rings[0][::-1])
    if len(rings[-1]) > 1:
        bm.faces.new(rings[-1])


UP = Vector((0.0, 0.0, 1.0))


def vbox(role, o, f, s, f0, f1, s0, s1, z0, z1):
    bm = K.bm(role)
    q = lambda ff, ss, zz: bm.verts.new(PL.p(*(o + f * ff + s * ss + UP * zz)))
    add_prism(bm, [q(f0, s0, z0), q(f1, s0, z0), q(f1, s1, z0), q(f0, s1, z0)], [q(f0, s0, z1), q(f1, s0, z1), q(f1, s1, z1), q(f0, s1, z1)])


def vprism(role, o, f, s, prof, s0, s1):
    """A profile of (forward, z) points run across from s0 to s1."""
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(*(o + f * ff + s * s0 + UP * zz))) for ff, zz in prof],
              [bm.verts.new(PL.p(*(o + f * ff + s * s1 + UP * zz))) for ff, zz in prof])


# ------------------------------------------------------------------ the cannon
BARREL = [(0.0, -0.80), (0.075, -0.79), (0.095, -0.74), (0.07, -0.68), (0.06, -0.64), (0.17, -0.61), (0.27, -0.54), (0.31, -0.49),
          (0.31, -0.40), (0.29, -0.38), (0.29, 0.16), (0.305, 0.18), (0.305, 0.23), (0.27, 0.25), (0.265, 0.58), (0.285, 0.60),
          (0.285, 0.64), (0.235, 0.66), (0.215, 1.52), (0.235, 1.60), (0.262, 1.70), (0.262, 1.80), (0.235, 1.86), (0.12, 1.86),
          (0.12, 1.45), (0.0, 1.45)]
CHEEK = [(-1.0, 0.18), (0.72, 0.18), (0.72, 0.86), (0.28, 0.86), (0.28, 0.72), (-0.12, 0.72), (-0.12, 0.58), (-0.52, 0.58), (-0.52, 0.44),
         (-1.0, 0.44)]


def cannon(cx, cy, a, z):
    """A gun on its truck carriage on a plank platform, pointing along a."""
    f = Vector((math.cos(a), math.sin(a), 0.0))
    s = Vector((-math.sin(a), math.cos(a), 0.0))
    o = Vector((cx, cy, z))
    for k in range(6):                                # the platform's planks, along the gun
        s0 = -1.2 + k * 0.4
        vbox('plank', o + f * -0.3, f, s, -1.85, 1.75, s0 + 0.02, s0 + 0.37, -0.12, 0.0)
    for ff in (0.5, -0.72):
        vbox('carriage', o, f, s, ff - 0.11, ff + 0.11, -0.6, 0.6, 0.17, 0.34)
        for ss in (-0.5, 0.5):
            c = o + f * ff + s * ss + UP * 0.26
            lathe_axis('carriage', [(0.0, -0.055), (0.26, -0.055), (0.26, 0.055), (0.0, 0.055)], c, s, f, UP, segs=14)
            lathe_axis('iron', [(0.0, -0.1), (0.075, -0.1), (0.075, 0.1), (0.0, 0.1)], c, s, f, UP, segs=8)
    for ss in (-0.34, 0.34):
        vprism('carriage', o, f, s, CHEEK, ss - 0.06, ss + 0.06)
        vbox('iron', o, f, s, 0.36, 0.64, ss - 0.07, ss + 0.07, 0.855, 0.9)
    vbox('carriage', o, f, s, 0.45, 0.68, -0.29, 0.29, 0.3, 0.6)
    vbox('carriage', o, f, s, -0.95, -0.3, -0.29, 0.29, 0.34, 0.6)
    bo = o + UP * 0.95 + f * 0.35
    lathe_axis('iron', BARREL, bo, f, s, UP, segs=16)
    lathe_axis('iron', [(0.0, -0.47), (0.095, -0.47), (0.095, 0.47), (0.0, 0.47)], bo + f * 0.15, s, f, UP, segs=10)


# ------------------------------------------------------------------ the ramparts: the brick scarp in courses, the plinth and the cordon
ZC0, ZC1 = Z0 + 0.85, ZR - 0.42
NC = round((ZC1 - ZC0) / 0.5)
HC = (ZC1 - ZC0) / NC
LIP, JD, JG = 0.1, 0.15, 0.1                          # a course's lip, its joint's depth and height


def batter(z):
    return -BAT * max(0.0, min(1.0, (z - Z0) / (ZR - Z0)))


prof = [(-0.12, Z0 - 0.8), (-0.12, ZC0)]
for i in range(NC):
    za, zb = ZC0 + i * HC, ZC0 + (i + 1) * HC
    prof += [(batter(za) + LIP, za + JG), (batter(zb), zb)]
    if i < NC - 1:
        prof += [(batter(zb) - JD, zb), (batter(zb) - JD, zb + JG)]
prof += [(batter(ZR - 0.12), ZR - 0.12), (-WALL + TS, ZR - 0.12), (-WALL + TS, Z0 - 0.8)]
sweep('brick', OUTER, prof)
sweep('stone', OUTER, [(-0.2, Z0 - 0.8), (0.42, Z0 - 0.8), (0.42, Z0 + 0.5), (0.3, Z0 + 0.62), (0.22, Z0 + 0.88), (-0.2, Z0 + 0.92)])
CORD = [(-0.6, ZR - 0.44), (-0.33, ZR - 0.42), (-0.2, ZR - 0.35), (-0.13, ZR - 0.22), (-0.13, ZR - 0.1), (-0.2, ZR + 0.0), (-0.33, ZR + 0.06),
        (-0.6, ZR + 0.08)]
sweep('stone', OUTER, CORD)
# the gun platform: flags from behind the parapet to the inner edge, standing a hair proud of it as a coping
sweep('flags', OUTER, [(-BAT - T + 0.1, ZR - 0.16), (-BAT - T + 0.1, ZR), (-WALL - 0.15, ZR), (-WALL - 0.15, ZR - 0.16)])

# the quoins up the salient corners, long and short, standing proud of the courses
for k in range(NV):
    (px, py), (cx, cy), (qx, qy) = OUTER[k - 1], OUTER[k], OUTER[(k + 1) % NV]
    if (cx - px) * (qy - cy) - (cy - py) * (qx - cx) <= 0:
        continue                                      # a re-entrant corner
    _, _, e1x, e1y, n1x, n1y, _ = edge((k - 1) % NV)
    _, _, e2x, e2y, n2x, n2y, _ = edge(k)
    for i in range(NC):
        za, zb = ZC0 + i * HC, ZC0 + (i + 1) * HC
        dq = batter(za) + LIP + 0.08
        Pc = offset_outline(OUTER, dq)[k]
        Pi = offset_outline(OUTER, dq - 0.55)[k]
        la, lb = (1.15, 0.6) if i % 2 == 0 else (0.6, 1.15)
        A_ = (Pc[0] - e1x * la, Pc[1] - e1y * la)
        B_ = (Pc[0] + e2x * lb, Pc[1] + e2y * lb)
        K.solid('stone', [A_, Pc, B_, (B_[0] - n2x * 0.55, B_[1] - n2y * 0.55), Pi, (A_[0] - n1x * 0.55, A_[1] - n1y * 0.55)], za + 0.03, zb - 0.03)

# ------------------------------------------------------------------ the parapet: merlons between splayed embrasures, their soles, the guns
EMB = []
for k in range(NV):
    P0, P1 = PAR_O[k], PAR_O[(k + 1) % NV]
    L = math.hypot(P1[0] - P0[0], P1[1] - P0[1])
    ex, ey = (P1[0] - P0[0]) / L, (P1[1] - P0[1]) / L
    m = max(1, int((L - 4.0) / 6.2))
    us = [L * (j + 0.5) / m for j in range(m)]
    if k == GATE_EDGE:
        ug = GATE_T * L
        us = [u for u in us if abs(u - ug) > 5.0]
    EMB.append((P0, ex, ey, ey, -ex, us))


def outer_pt(k, u, d=0.0):
    P0, ex, ey, nx, ny, _ = EMB[k]
    return (P0[0] + ex * u + nx * d, P0[1] + ey * u + ny * d)


def inner_pt(k, u, d=0.0):
    return outer_pt(k, u, -T + d)


def merlon(poly):
    K.solid('brick', poly, ZR - 0.2, ZR + HP)
    K.solid('brick', offset_outline(poly, 0.07), ZR + HP - 0.05, ZR + HP + 0.1)


for k in range(NV):
    us = EMB[k][5]
    for u0, u1 in zip(us, us[1:]):
        merlon([outer_pt(k, u0 + WO / 2), outer_pt(k, u1 - WO / 2), inner_pt(k, u1 - WI / 2), inner_pt(k, u0 + WI / 2)])
    j = (k + 1) % NV                                   # the corner merlon round the next corner
    ul, uf = us[-1], EMB[j][5][0]
    merlon([outer_pt(k, ul + WO / 2), PAR_O[j], outer_pt(j, uf - WO / 2), inner_pt(j, uf - WI / 2), PAR_I[j], inner_pt(k, ul + WI / 2)])
    nx, ny = EMB[k][3], EMB[k][4]
    for u in us:
        bm = K.bm('stone')
        quad = [outer_pt(k, u - WO / 2 - 0.05, 0.03), outer_pt(k, u + WO / 2 + 0.05, 0.03), inner_pt(k, u + WI / 2 + 0.05, -0.03),
                inner_pt(k, u - WI / 2 - 0.05, -0.03)]
        add_prism(bm, [bm.verts.new(PL.p(x, y, ZR - 0.2)) for x, y in quad],
                  [bm.verts.new(PL.p(x, y, zz)) for (x, y), zz in zip(quad, (ZR + 0.36, ZR + 0.36, ZR + 0.56, ZR + 0.56))])
        tx, ty = inner_pt(k, u)
        cannon(tx - nx * 1.66, ty - ny * 1.66, math.atan2(ny, nx), ZR + 0.08)

# ------------------------------------------------------------------ the ramparts' inner faces: brick skins with casemate doors
CASEMATES = {4: [0.3, 0.5, 0.68], 7: [0.55, 0.8], 6: [0.577]}
CW, CH = 2.0, Z0 + 2.1
for k in range(NV):
    ax, ay, ex, ey, nx, ny, L = edge(k, INNER)
    mx, my = ax + ex * L / 2, ay + ey * L / 2
    cols = []
    for t_ in CASEMATES.get(k, []):
        u = L / 2 - t_ * L                            # u runs against the edge on the inner face
        cols.append((u - CW / 2 - 0.05, u + CW / 2 + 0.05, [(u, CW, Z0 + 0.02, CH, 'round', 'casemate')]))
    wall('brick', mx, my, -nx, -ny, -L / 2, L / 2, Z0 - 0.6, ZR - 0.12, TS, cols)

# the stair up the north rampart's inner face, rising west, and its iron rail
ax, ay, ex, ey, nx, ny, L = edge(6, INNER)
mx, my = ax + ex * L / 2, ay + ey * L / 2
wnx, wny = -nx, -ny
u_of = lambda x_: (x_ - mx) / (-ex)                    # along the inner face (u runs against the edge)
ub, ut = u_of(9.5), u_of(0.5)
NS = 15
rise, run = (ZR - 0.02 - Z0) / NS, (ub - ut) / NS
sp = [(ut, Z0 - 0.3), (ub, Z0 - 0.3)]
for i in range(NS):
    sp += [(ub - run * i, Z0 + rise * (i + 1)), (ub - run * (i + 1), Z0 + rise * (i + 1))]
K.relief('stone', mx, my, wnx, wny, -0.3, 2.2, tidy(sp))
for i in range(0, NS + 1, 3):
    u = ub - run * i
    px, py = at(mx, my, wnx, wny, u, 2.05)
    K.box('iron', px - 0.04, py - 0.04, px + 0.04, py + 0.04, Z0 + rise * i, Z0 + rise * i + 1.0)
p0, p1 = at(mx, my, wnx, wny, ub, 2.05), at(mx, my, wnx, wny, ut, 2.05)
beam('iron', (p0[0], p0[1], Z0 + 1.0), (p1[0], p1[1], ZR + 0.98), 0.07, 0.07)

# ------------------------------------------------------------------ the gateway on the land front
gx, gy, gex, gey, gnx, gny, gL = edge(GATE_EDGE)
G0 = (gx + gex * GATE_T * gL, gy + gey * GATE_T * gL)
GF = (G0[0] + gnx * 1.2, G0[1] + gny * 1.2)
GZT = ZR + HP + 0.25
K.relief('stone2', G0[0], G0[1], gnx, gny, -0.9, 0.12, rect(-4.2, Z0 - 0.5, 4.2, GZT))
wall('stone2', GF[0], GF[1], gnx, gny, -4.2, 4.2, Z0 - 0.5, GZT, 1.1, [(-1.8, 1.8, [(0.0, 3.4, Z0 + 0.02, Z0 + 3.2, 'round', 'gate')])])
GR = lambda role, d0, d1, prof_: K.relief(role, GF[0], GF[1], gnx, gny, d0, d1, prof_)
GR('stone2', -0.05, 0.28, rect(-4.35, Z0 - 0.5, 4.35, Z0 + 0.7))
GR('stone2', -0.05, 0.36, rect(-4.4, Z0 + 0.62, 4.4, Z0 + 0.82))
for s in (-1, 1):
    for uu in (2.75, 3.75):
        GR('stone2', -0.05, 0.24, rect(s * uu - 0.32, Z0 + 0.7, s * uu + 0.32, GZT - 0.9))
        GR('stone2', -0.05, 0.34, rect(s * uu - 0.42, GZT - 1.1, s * uu + 0.42, GZT - 0.88))
GR('stone2', -0.05, 0.2, rect(-4.3, GZT - 0.88, 4.3, GZT - 0.5))
GR('stone2', -0.05, 0.36, rect(-4.45, GZT - 0.52, 4.45, GZT - 0.28))
GR('stone2', -0.05, 0.52, rect(-4.6, GZT - 0.3, 4.6, GZT))
GR('stone2', -0.05, 0.14, rect(-1.25, Z0 + 5.15, 1.25, Z0 + 6.05))
GR('stone', -0.05, 0.22, rect(-1.05, Z0 + 5.3, 1.05, Z0 + 5.9))
GR('stone2', -1.15, 0.3, [(-4.4, GZT - 0.02), (4.4, GZT - 0.02), (0.0, GZT + 1.7)])
GR('stone2', -1.15, 0.5, [(-4.75, GZT - 0.05), (0.0, GZT + 1.98), (4.75, GZT - 0.05), (4.3, GZT - 0.05), (0.0, GZT + 1.66), (-4.3, GZT - 0.05)])
for s in (-1, 1):
    px, py = at(GF[0], GF[1], gnx, gny, s * 4.45, -0.3)
    K.blob('stone', px, py, GZT + 0.35, 0.32, 1.1)
px, py = at(GF[0], GF[1], gnx, gny, 0.0, -0.3)
K.blob('stone', px, py, GZT + 2.25, 0.36, 1.2)

# ------------------------------------------------------------------ Nelson's Quarterdeck: the timber walk on the north rampart
QX0, QX1 = -16.0, -6.0
yq = lambda x_: 26.0 + 3.0 * (21.0 - x_) / 41.0 - 9.0   # the north rampart's inner edge
QD0, QD1 = 0.35, 2.55                                  # its depth back from that edge
QZ = ZR + 1.3


def qp(x_, d):
    return x_, yq(x_) + d


bm_pts = lambda x0_, x1_, d0, d1: [qp(x0_, d0), qp(x1_, d0), qp(x1_, d1), qp(x0_, d1)]
K.solid('plank', bm_pts(QX0, QX1, QD0, QD1), QZ - 0.14, QZ)
K.solid('carriage', bm_pts(QX0, QX1, QD0 + 0.05, QD0 + 0.25), QZ - 0.4, QZ - 0.14)
K.solid('carriage', bm_pts(QX0, QX1, QD1 - 0.25, QD1 - 0.05), QZ - 0.4, QZ - 0.14)
x_ = QX0 + 0.15
while x_ < QX1:
    for d in (QD0 + 0.15, QD1 - 0.15):
        px, py = qp(x_, d)
        K.box('carriage', px - 0.11, py - 0.11, px + 0.11, py + 0.11, ZR - 0.05, QZ - 0.14)
    x_ += 2.3
x_ = QX0 + 0.1
while x_ <= QX1 + 0.01:
    for d in (QD0 + 0.06, QD1 - 0.06):
        px, py = qp(x_, d)
        K.box('carriage', px - 0.05, py - 0.05, px + 0.05, py + 0.05, QZ, QZ + 1.05)
    x_ += 1.4
for d in (QD0 + 0.06, QD1 - 0.06):
    for zz, th in ((QZ + 1.0, 0.1), (QZ + 0.5, 0.06)):
        K.solid('carriage', [qp(QX0 + 0.05, d - th), qp(QX1 - 0.05, d - th), qp(QX1 - 0.05, d + th), qp(QX0 + 0.05, d + th)], zz - th / 2, zz + th / 2)
for x_ in (QX0 + 0.1,):
    for zz, th in ((QZ + 1.0, 0.1), (QZ + 0.5, 0.06)):
        K.solid('carriage', [qp(x_ - th, QD0), qp(x_ + th, QD0), qp(x_ + th, QD1), qp(x_ - th, QD1)], zz - th / 2, zz + th / 2)
for i in range(5):                                    # its steps down at the east end
    z1 = QZ - (i + 1) * (QZ - ZR) / 5
    K.solid('plank', [qp(QX1 + i * 0.45, QD0 + 0.4), qp(QX1 + (i + 1) * 0.45, QD0 + 0.4), qp(QX1 + (i + 1) * 0.45, QD1 - 0.4), qp(QX1 + i * 0.45, QD1 - 0.4)],
            ZR - 0.05, z1 + 0.02)


# ------------------------------------------------------------------ the museum: brick, arched windows with shutters, a pedimented door, a tiled hip roof
def arched(uc, w, h0, h1, **opt):
    return (uc - w / 2 - 0.25, uc + w / 2 + 0.25, [(uc, w, h0, h1, 'round', 'arched', dict({'shutters': True}, **opt))])


MX0, MX1, MY0, MY1 = -25.0, -7.0, -1.0, 7.0
MT = Z0 + 4.6
mcols_s = [arched(u, 1.3, Z0 + 1.0, Z0 + 2.75) for u in (-6.5, -3.2, 3.2, 6.5)]
mcols_s.append((-1.0, 1.0, [(0.0, 1.6, Z0 + 0.2, Z0 + 2.7, 'round', 'door', {'hood': 'pediment'})]))
mcols_w = [arched(u, 1.3, Z0 + 1.0, Z0 + 2.75) for u in (-1.6, 1.6)]
block('brickM', MX0, MY0, MX1, MY1, Z0 - 0.4, MT, 0.45, {'S': mcols_s, 'W': mcols_w})
mol = [(MX0 + 0.05, MY0 + 0.05), (MX1 - 0.05, MY0 + 0.05), (MX1 - 0.05, MY1 - 0.05), (MX0 + 0.05, MY1 - 0.05)]
K.band('stone', mol, Z0 - 0.4, Z0 + 0.55, 0.17)
K.band('stone', mol, Z0 + 0.53, Z0 + 0.66, 0.1)
quoins(MX0, MY0, MX1, MY1, ('SW', 'SE', 'NW'), Z0 + 0.66, MT - 0.62)
K.band('stone', mol, MT - 0.6, MT - 0.38, 0.14)
K.band('stone', mol, MT - 0.4, MT - 0.18, 0.3)
K.band('stone', mol, MT - 0.2, MT + 0.02, 0.46)
coursed_hip('tile', MX0, MY0, MX1, MY1, MT, pitch=28.0, ov=0.55, course=0.62, lip=0.08, ridge='ridge')

# ------------------------------------------------------------------ the old quarters: brick below, rendered above, sash windows with shutters, a shingle hip roof
QQX0, QQX1, QQY0, QQY1 = 3.0, 16.0, 0.0, 9.0
Q1, QT = Z0 + 3.7, Z0 + 7.3
qs_lo = [arched(u, 1.2, Z0 + 0.9, Z0 + 2.55, shutters=False) for u in (-4.8, -1.9, 1.9, 4.8)]
qs_lo.append((-0.95, 0.95, [(0.0, 1.5, Z0 + 0.2, Z0 + 2.6, 'round', 'door', {'b': 0.22})]))
qw_lo = [arched(u, 1.2, Z0 + 0.9, Z0 + 2.55, shutters=False) for u in (-2.0, 2.0)]
sash = lambda u: (u - 1.3, u + 1.3, [(u, 1.15, Q1 + 0.75, Q1 + 2.65, 'rect', 'sash', {'shutters': True, 'hood': 'cornice', 'b': 0.16})])
block('brickM', QQX0, QQY0, QQX1, QQY1, Z0 - 0.4, Q1, 0.45, {'S': qs_lo, 'W': qw_lo})
block('render', QQX0, QQY0, QQX1, QQY1, Q1, QT, 0.45, {'S': [sash(u) for u in (-4.8, -1.9, 1.9, 4.8)], 'W': [sash(u) for u in (-2.0, 2.0)]},
      core_z0=Q1 - 0.1)
qol = [(QQX0 + 0.05, QQY0 + 0.05), (QQX1 - 0.05, QQY0 + 0.05), (QQX1 - 0.05, QQY1 - 0.05), (QQX0 + 0.05, QQY1 - 0.05)]
K.band('stone', qol, Z0 - 0.4, Z0 + 0.5, 0.17)
K.band('stone', qol, Q1 - 0.17, Q1 + 0.17, 0.2)
quoins(QQX0, QQY0, QQX1, QQY1, ('SW', 'SE', 'NW'), Z0 + 0.5, Q1 - 0.2)
K.band('stone', qol, QT - 0.6, QT - 0.38, 0.14)
K.band('stone', qol, QT - 0.4, QT - 0.18, 0.3)
K.band('stone', qol, QT - 0.2, QT + 0.02, 0.46)
zr = coursed_hip('shingle', QQX0, QQY0, QQX1, QQY1, QT, pitch=30.0, ov=0.55, course=0.6, lip=0.08, ridge='ridgeG')
for cx_ in (QQX0 + 4.8, QQX1 - 4.8):
    K.chimney(cx_, (QQY0 + QQY1) / 2 + 0.6, zr - 1.2, 2.6, w=0.95, role='brickM', cap='stone')

# ------------------------------------------------------------------ palms: ringed trunks, crowns of arching fronds cut into leaflets, coconuts


def palm(x, y, h, lean_a, lean, prng):
    z0 = ground_m(x, y) - 0.2
    lx, ly = math.cos(lean_a), math.sin(lean_a)
    bm = K.bm('trunk')
    rings, sides = 24, 8
    rows = []
    for i in range(rings + 1):
        s = i / rings
        cx_, cy_ = x + lx * lean * h * s ** 1.6, y + ly * lean * h * s ** 1.6
        r = 0.3 * (1.0 - 0.3 * s) * (1.12 if i % 2 else 0.96) * (1.0 + 0.45 * max(0.0, 1.0 - s * 6.0))
        rows.append([bm.verts.new(PL.p(cx_ + r * math.cos(2 * math.pi * k / sides), cy_ + r * math.sin(2 * math.pi * k / sides), z0 + h * s)) for k in range(sides)])
    bm.faces.new(rows[0][::-1])
    bm.faces.new(rows[-1])
    for a, b in zip(rows, rows[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new((a[k], a[j], b[j], b[k]))
    top = (x + lx * lean * h, y + ly * lean * h, z0 + h)
    nf = prng.randint(12, 15)
    for k in range(nf):
        a = 2 * math.pi * k / nf + prng.uniform(-0.2, 0.2)
        rise_ = prng.uniform(-0.1, 0.55)
        Lf = h * prng.uniform(0.36, 0.46)
        da, db = math.cos(a), math.sin(a)
        fb = K.bm('frondA' if k % 2 else 'frondB')
        segs = 14
        mids, lefts, rights = [], [], []
        for i in range(segs + 1):
            s = i / segs
            px, py = top[0] + da * Lf * s, top[1] + db * Lf * s
            pz = top[2] + Lf * (rise_ * s - (0.55 + 0.5 * (1 - rise_)) * s * s)
            w = 0.17 * Lf * math.sin(math.pi * min(1.0, s * 1.05 + 0.02)) ** 0.6 * (1.0 if i % 2 else 0.5)
            fold = 0.4 * w
            mids.append(fb.verts.new(PL.p(px, py, pz + 0.12 * math.sin(math.pi * s))))
            lefts.append(fb.verts.new(PL.p(px - db * w, py + da * w, pz - fold)))
            rights.append(fb.verts.new(PL.p(px + db * w, py - da * w, pz - fold)))
        for i in range(segs):
            fb.faces.new((lefts[i], mids[i], mids[i + 1], lefts[i + 1]))
            fb.faces.new((mids[i], rights[i], rights[i + 1], mids[i + 1]))
    for k in range(prng.randint(3, 5)):
        a = prng.uniform(0, 2 * math.pi)
        K.blob('nut', top[0] + 0.32 * math.cos(a), top[1] + 0.32 * math.sin(a), top[2] - 0.35, 0.2)


prng = random.Random(77)
PALMS = [(-26.0, 28.5, 9.5, 2.0), (-10.0, 33.0, 10.0, 1.6), (16.0, 37.5, 9.5, 1.3), (27.0, 33.0, 10.5, 0.8),
         (33.5, 24.0, 9.0, 0.3), (34.0, 14.0, 9.0, 2.6), (42.0, -6.0, 9.5, 2.0), (44.0, 12.5, 9.0, 3.0)]
for x, y, h, la in PALMS:
    if math.hypot(x, y) > 36.0:                        # near the rim: leaning in, never over the edge
        la = math.atan2(-y, -x) + max(-0.7, min(0.7, math.remainder(la - math.atan2(-y, -x), 2 * math.pi)))
    palm(x, y, h, la, prng.uniform(0.18, 0.3), prng)

# ------------------------------------------------------------------ rocks at the water's edge, riprap round the bow
rk = random.Random(19)


def rock(x, y, r, squat=0.8):
    bm = K.bm('rock')
    res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=Matrix.Translation(PL.p(x, y, ground_m(x, y) - 0.2 * r))
                                     @ Matrix.Rotation(rk.uniform(0, 6.28), 4, 'Z')
                                     @ Matrix.Diagonal((r * S * rk.uniform(0.85, 1.3), r * S * rk.uniform(0.75, 1.1), r * S * squat, 1)))
    for v in res['verts']:
        v.co += Vector((rk.uniform(-1, 1), rk.uniform(-1, 1), rk.uniform(-0.6, 0.6))) * r * S * 0.2


placed = []
tries = 0
while len(placed) < 120 and tries < 20000:
    tries += 1
    x, y = rk.uniform(-REACH, REACH), rk.uniform(-REACH, REACH)
    if math.hypot(x, y) > REACH - 2.8 or not (x < -12.0 or y > 30.0):
        continue
    w = water(x, y)
    if not -1.0 < w < 1.8:
        continue
    r = rk.uniform(0.5, 1.3)
    if any(math.hypot(x - px, y - py) < r + pr + 0.2 for px, py, pr in placed):
        continue
    placed.append((x, y, r))
    rock(x, y, r)
for k_ in (0, 8):                                      # the riprap at the foot of the bow's faces
    ax, ay, ex, ey, nx, ny, L = edge(k_)
    for i in range(22):
        t_ = rk.uniform(0.0, 11.0)
        u = t_ if k_ == 0 else L - t_
        d = rk.uniform(0.9, 2.6)
        x, y = ax + ex * u + nx * d, ay + ey * u + ny * d
        if math.hypot(x, y) < REACH - 2.8:
            rock(x, y, rk.uniform(0.7, 1.2), 0.75)

# ------------------------------------------------------------------ sea grapes, driftwood and rocks on the sand to the east and the front
sg = random.Random(31)
for x, y, r in ((30.5, -29.5, 2.2), (33.8, -30.5, 1.6), (41.5, -9.5, 2.0), (44.5, -3.0, 1.7), (31.0, -6.5, 1.8), (45.0, 18.0, 1.8),
                (36.0, 19.5, 2.2), (29.0, 23.0, 1.6), (8.5, -43.5, 2.0), (19.5, -43.0, 1.6), (45.5, -12.0, 1.5), (22.5, 40.5, 2.0)):
    if water(x, y) > -1.5 or math.hypot(x, y) > REACH - r - 1.0:
        continue
    for k in range(sg.randint(5, 8)):              # a low sea-grape bush: a group of round crowns
        a, e = sg.uniform(0, 2 * math.pi), sg.uniform(0.0, 0.75) * r
        rr = sg.uniform(0.55, 0.95) * r * 0.62
        K.blob('grapeA' if k % 3 else 'grapeB', x + e * math.cos(a), y + e * math.sin(a), Z0 + rr * 0.75 + sg.uniform(0.0, 0.35), rr, 0.78)
for x, y, a, L in ((43.0, -15.5, 0.6, 3.6), (27.0, -33.5, -0.4, 3.0), (13.0, -40.5, 1.9, 3.4), (-3.5, -40.0, 0.3, 2.8), (38.5, 16.5, 2.4, 3.2)):
    if water(x, y) > -0.5:
        continue
    zg = ground_m(x, y) + 0.12
    dx, dy = math.cos(a) * L / 2, math.sin(a) * L / 2
    beam('drift', (x - dx, y - dy, zg), (x + dx * 0.1, y + dy * 0.1, zg + 0.06), 0.34, 0.3)
    beam('drift', (x + dx * 0.05, y + dy * 0.05, zg + 0.05), (x + dx - dy * 0.25, y + dy + dx * 0.25, zg - 0.02), 0.28, 0.25)
    beam('drift', (x + dx * 0.3, y + dy * 0.3, zg + 0.05), (x + dx * 0.3 + dy * 0.35, y + dy * 0.3 - dx * 0.35, zg + 0.2), 0.12, 0.11)
for x, y, n in ((43.5, -7.5, 4), (39.0, 21.5, 3), (23.0, -43.0, 3), (31.5, 13.0, 3), (5.0, -46.0, 3)):
    for k in range(n):
        xx, yy = x + rk.uniform(-1.6, 1.6), y + rk.uniform(-1.6, 1.6)
        if math.hypot(xx, yy) < REACH - 2.8:
            rock(xx, yy, rk.uniform(0.45, 0.9), 0.75)

# ------------------------------------------------------------------ visitors
B = edge(1)
A_ = edge(0)
walk = lambda e_, t_, d: (e_[0] + e_[2] * t_ * e_[6] - e_[4] * d, e_[1] + e_[3] * t_ * e_[6] - e_[5] * d)
spots = [(*walk(B, 0.25, 7.4), ZR), (*walk(B, 0.42, 7.6), ZR), (*walk(A_, 0.5, 7.4), ZR), (*walk(edge(4), 0.3, 7.5), ZR),
         (*qp(-17.0, 1.5), QZ), (*qp(-12.5, 1.3), QZ),
         (-12.0, -8.0, Z0), (-6.5, -4.0, Z0), (3.0, -6.0, Z0), (8.0, -2.5, Z0), (-17.5, -3.0, Z0), (0.5, 4.0, Z0),
         (-7.0, -36.0, ground_m(-7.0, -36.0)), (1.0, -42.5, ground_m(1.0, -42.5)), (30.5, -9.0, Z0), (31.0, 0.0, Z0), (37.0, 13.0, Z0), (35.0, -29.6, Z0), (38.6, -30.6, Z0),
         (-15.0, -36.5, ground_m(-15.0, -36.5)), (30.5, -24.0, Z0)]
K.people(spots, PL.people_scale(exaggerate=1.5), seed=5307)

K.build(MATS)

# ------------------------------------------------------------------ the Giddy House: the brick artillery store, tilted half into the sand
KG = Kit(PL)
use(KG)
HX, HY = 37.0, -22.5                                   # built square to the plan, then turned to face the camera and tipped
GX0, GX1, GY0, GY1 = HX - 6.5, HX + 6.5, HY - 3.75, HY + 3.75
GT = Z0 + 5.0
gw = lambda u: (u - 1.0, u + 1.0, [(u, 1.2, Z0 + 1.2, Z0 + 2.8, 'round', 'closed', {'frame': 'brickR', 'sill': 'stone', 'key': 'stone', 'b': 0.24})])
block('brickG', GX0, GY0, GX1, GY1, Z0 - 4.5, GT, 0.45,
      {'S': [gw(u) for u in (-4.9, -1.9, 5.3)] + [(1.1, 3.3, [(2.2, 1.5, Z0 + 0.05, Z0 + 2.4, 'round', 'door', {'frame': 'stone', 'b': 0.26, 'plaque': True})])]})
gol = [(GX0 + 0.05, GY0 + 0.05), (GX1 - 0.05, GY0 + 0.05), (GX1 - 0.05, GY1 - 0.05), (GX0 + 0.05, GY1 - 0.05)]
K.band('stone', gol, Z0 - 0.5, Z0 + 0.45, 0.15)
K.band('brickR', gol, GT - 0.75, GT - 0.5, 0.12)
K.band('stone', gol, GT - 0.4, GT - 0.18, 0.18)
K.band('stone', gol, GT - 0.2, GT + 0.02, 0.36)
quoins(GX0, GY0, GX1, GY1, ('SW', 'SE'), Z0 + 0.45, GT - 0.8, role='brickR', h=0.5)
coursed_hip('slate', GX0, GY0, GX1, GY1, GT, pitch=26.0, ov=0.45, course=0.55, lip=0.07, ridge='ridgeG')
before = set(bpy.data.objects)
KG.build(MATS, name='giddy')
cen, piv = PL.p(HX, HY, Z0), PL.p(HX + 3.0, HY, Z0)    # tipped about a line near its door: the west end sunk to its eaves
TG = (Matrix.Translation(cen) @ Matrix.Rotation(math.radians(-32.0), 4, 'Z') @ Matrix.Translation(-cen)
      @ Matrix.Translation(piv) @ Matrix.Rotation(math.radians(-8.0), 4, 'X') @ Matrix.Rotation(math.radians(-20.0), 4, 'Y') @ Matrix.Translation(-piv))
for ob in set(bpy.data.objects) - before:
    ob.matrix_world = TG @ ob.matrix_world

# ------------------------------------------------------------------ the Victoria Battery's gun pit beside it, its big gun on a traversing slide
KB = Kit(PL)
use(KB)
BX, BY = 40.0, 4.0


def ring_solid(role, cx, cy, r0, r1, z0, z1, a0=0.0, a1=2 * math.pi, n=48):
    """A ring (or an arc of one) of r0 to r1, standing z0 to z1."""
    full = abs(a1 - a0 - 2 * math.pi) < 1e-6
    m = n if full else n + 1
    bm = K.bm(role)
    angs = [a0 + (a1 - a0) * k / n for k in range(m)]
    v = lambda r, a, z: bm.verts.new(PL.p(cx + r * math.cos(a), cy + r * math.sin(a), z))
    ob, ot, ib, it = ([v(r, a, z) for a in angs] for r, z in ((r1, z0), (r1, z1), (r0, z0), (r0, z1)))
    for k in range(n):
        j = (k + 1) % m
        bm.faces.new((ob[k], ob[j], ot[j], ot[k]))
        bm.faces.new((ib[j], ib[k], it[k], it[j]))
        bm.faces.new((ot[k], ot[j], it[j], it[k]))
        bm.faces.new((ib[k], ib[j], ob[j], ob[k]))
    if not full:
        bm.faces.new((ob[0], ot[0], it[0], ib[0]))
        bm.faces.new((ob[-1], ib[-1], it[-1], ot[-1]))


K.solid('conc', circle(BX, BY, 5.0, 56), Z0 - 0.7, Z0 + 0.3)
a0, a1 = math.radians(125.0), math.radians(415.0)
ring_solid('conc', BX, BY, 4.1, 5.0, Z0 + 0.2, Z0 + 1.6, a0, a1, 44)
ring_solid('stone', BX, BY, 4.0, 5.12, Z0 + 1.57, Z0 + 1.72, a0 - 0.02, a1 + 0.02, 44)
for a_ in (a0, a1):                                    # the piers at the entrance
    px, py = BX + 4.55 * math.cos(a_), BY + 4.55 * math.sin(a_)
    K.box('stone', px - 0.55, py - 0.55, px + 0.55, py + 0.55, Z0 + 0.2, Z0 + 1.95)
ring_solid('iron', BX, BY, 2.9, 3.1, Z0 + 0.25, Z0 + 0.37, n=56)
lathe_axis('iron', [(0.0, Z0 + 0.25), (0.42, Z0 + 0.25), (0.42, Z0 + 0.62), (0.0, Z0 + 0.62)], Vector((BX, BY, 0.0)), UP,
           Vector((1.0, 0.0, 0.0)), Vector((0.0, 1.0, 0.0)), segs=18)
ga = math.radians(-28.0)
f = Vector((math.cos(ga), math.sin(ga), 0.0))
s = Vector((-math.sin(ga), math.cos(ga), 0.0))
o = Vector((BX, BY, Z0))
for ss in (-0.6, 0.6):                                 # the slide's girders, its trucks on the racer
    vbox('iron', o, f, s, -3.1, 1.4, ss - 0.13, ss + 0.13, 0.55, 0.95)
    for ff in (-2.95, 1.2):
        c = o + f * ff + s * ss + UP * 0.6
        lathe_axis('iron', [(0.0, -0.08), (0.24, -0.08), (0.24, 0.08), (0.0, 0.08)], c, s, f, UP, segs=12)
for ff in (-2.95, -0.6, 1.25):
    vbox('iron', o, f, s, ff - 0.12, ff + 0.12, -0.75, 0.75, 0.6, 0.9)
for ss in (-0.62, 0.62):                               # the carriage's side plates
    vprism('iron', o, f, s, [(-1.1, 0.95), (0.9, 0.95), (0.9, 1.6), (0.35, 2.05), (-0.25, 2.05), (-1.1, 1.45)], ss - 0.06, ss + 0.06)
bo = o + UP * 2.05
lathe_axis('iron', [(0.0, -2.25), (0.18, -2.24), (0.22, -2.15), (0.14, -2.05), (0.42, -1.98), (0.6, -1.8), (0.62, -1.6), (0.62, -0.4), (0.57, -0.3),
                    (0.57, 0.3), (0.48, 0.45), (0.44, 1.2), (0.36, 2.55), (0.36, 2.75), (0.17, 2.75), (0.17, 2.3), (0.0, 2.3)], bo, f, s, UP, segs=20)
lathe_axis('iron', [(0.0, -0.75), (0.16, -0.75), (0.16, 0.75), (0.0, 0.75)], bo, s, f, UP, segs=12)
before = set(bpy.data.objects)
KB.build(MATS, name='battery')
pivb = PL.p(BX, BY, Z0)
TB = Matrix.Translation(pivb) @ Matrix.Rotation(math.radians(7.0), 4, Vector((0.7, -0.7, 0.0)).normalized()) @ Matrix.Translation(-pivb)
for ob in set(bpy.data.objects) - before:
    ob.matrix_world = TB @ ob.matrix_world
use(MAIN)

render('port-royal')
