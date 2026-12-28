# The Monastery of Batalha (Santa Maria da Vitória) in the high-quality look (hq.py, parts.py, scenery.py), laid out in
# metres and seen from the south-west, drawn big on its square: the church in golden Batalha limestone, its tall narrow
# nave over the aisles, buttress piers with crocketed pinnacles and flying buttresses in real thickness, the pierced
# openwork parapets with their crestings of fleurons round every stone terrace; the west front between its great
# buttresses, the deep portal in six stepped archivolts filled with little statues, the apostles on its jambs under
# canopies, the tympanum with Christ in his mandorla, the row of statue niches over it and the great Flamboyant window
# above; the square Founder's Chapel on the front's right, its tall traceried windows under ogee hoods, its octagonal
# lantern with pinnacles at every corner; the transept, the chancel's polygonal apse with its two tiers of windows and
# the stepped chapels beside it; the Royal Cloister on the left, its arcades filled with Manueline tracery screens, its
# buttresses and pinnacles, the lavabo pavilion in its north-west corner with the fountain inside, the chapter house
# east of it and the plainer two-storey cloister of Afonso V beyond under its tiled roofs; at the east end the
# vestibule and the roofless octagon of the Unfinished Chapels, seven chapels round it and its eight great piers carved
# all over and left standing unfinished, the huge carved portal from the vestibule. Every window and door is cut right
# through its wall: the glass or the door set back in the opening, the jambs stepping in, tracery standing in the
# recess, frames, hood moulds and sills standing out. The roofs are Batalha's stone terraces, laid in low stepped
# courses. The square in calçada with the equestrian statue of Nuno Álvares Pereira on his pedestal, people, lawns and
# groups of trees behind.
# Sourced stand-in: the rider is a CC BY 4.0 scan of an equestrian statue of Napoleon by Loïc Norgeot from Artec 3D's
# scan (_sources/equestrian-napoleon/), in bronze; no open scan of Nuno Álvares's own was found.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P batalha.py -- batalha-1024.png 1024 batalha.blend [samples]
import math, os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import scenery

setup(base=False)
S = 0.0198
OXP, OYP = 14.0, 4.5                               # the plan's point at the tile's middle
TURN = math.radians(20.0)                          # the plan turned so the west front and the south flank face the camera
CT, ST = math.cos(TURN), math.sin(TURN)
PL = Plan(S, origin=(OXP, OYP))
rng = random.Random(1385)


def to_tile(x, y):
    """A plan point (metres) on the tile, turned with the monastery."""
    u, v = (x - OXP) * S, (y - OYP) * S
    return (u * CT - v * ST, u * ST + v * CT)


def to_plan(tx, ty):
    u, v = tx * CT + ty * ST, -tx * ST + ty * CT
    return (u / S + OXP, v / S + OYP)


# ------------------------------------------------------------------ the plan, in metres (x east, y north)
XW = -46.0                                         # the west front
XC0, XC1 = 14.0, 26.0                              # the transept
NYH, AY = 5.0, 12.0                                # the nave's half width, the aisles' outer walls
EAVE, AISLE, TH, CH = 31.0, 20.0, 29.5, 28.0       # the nave's, aisles', transept's and chancel's wall heads
BAY = (XC0 - XW) / 8
FX0, FX1, FY0, FY1 = XW - 0.05, XW + 20.0, -32.0, -11.9      # the Founder's Chapel
FH, LH, LA = 19.5, 31.5, 6.6                       # its walls, its lantern's walls, the lantern's apothem
LXC, LYC = (FX0 + FX1) / 2, (FY0 + FY1) / 2
APX, APR = 40.0, 5.5                               # the chancel's apse
VX0, VX1, VW, VH = 44.6, 56.2, 5.0, 13.5           # the vestibule of the Unfinished Chapels
UX, UA = 67.5, 10.0                                # the octagon's middle and apothem
CX0, CX1, CY0, CY1 = -34.0, 12.0, 12.0, 58.0       # the Royal Cloister
GX0, GX1, GY0, GY1 = -28.0, 6.0, 18.0, 52.0        # its garth
HX0, HX1, HY0, HY1 = 12.0, 30.5, 16.0, 34.5        # the chapter house
AX0, AX1, AY0, AY1 = 12.0, 42.0, 34.5, 61.0        # the cloister of Afonso V
SX, SY = -30.0, -42.0                              # the statue
T = 0.9                                            # the walls' depth at their openings

# ------------------------------------------------------------------ the ground: the calçada square, stone aprons, lawns
FOOT = [(XW - 3.8, -AY - 3.4, XC0 + 0.5, AY + 0.5), (FX0 - 2.6, FY0 - 2.6, FX1 + 2.6, FY1), (XC0 - 0.5, -19.0, XC1 + 0.5, 19.0),
        (XC1 - 0.5, -18.5, 47.0, 18.5), (VX0 - 0.5, -9.0, VX1 + 1.5, 9.0), (CX0 - 2.2, CY0 - 0.5, CX1 + 0.5, CY1 + 1.2),
        (HX0, HY0 - 0.5, HX1 + 2.0, HY1 + 0.5), (AX0, AY0, AX1 + 1.8, AY1 + 1.8)]
PLAZA = [(-75.0, 62.0), (-35.8, 62.0), (-35.8, -9.0), (46.0, -9.0), (46.0, -28.0), (22.0, -40.0), (-6.0, -52.0), (-22.0, -66.0), (-75.0, -66.0)]
AGX0, AGX1, AGY0, AGY1 = AX0 + 6.0, AX1 - 6.0, AY0 + 6.0, AY1 - 6.0     # Afonso V's garth


def poly_sd(px, py, poly):
    """How far a point lies inside a polygon (below 0 outside)."""
    inside, best = False, 1e9
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > py) != (by > py) and px < ax + (py - ay) * (bx - ax) / (by - ay):
            inside = not inside
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(px - ax - t * dx, py - ay - t * dy))
    return best if inside else -best


def in_foot(px, py, m=0.0):
    return (any(x0 - m < px < x1 + m and y0 - m < py < y1 + m for x0, y0, x1, y1 in FOOT)
            or math.hypot(px - UX, py) < 20.5 + m)


def kind(px, py):
    """What the ground is at a plan point."""
    for x0, x1, y0, y1 in ((GX0, GX1, GY0, GY1), (AGX0, AGX1, AGY0, AGY1)):
        if x0 < px < x1 and y0 < py < y1:
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            if min(px - x0, x1 - px, py - y0, y1 - py) < 1.6 or abs(px - cx) < 1.1 or abs(py - cy) < 1.1:
                return 'gravel'
            return 'grass'
    if in_foot(px, py):
        return 'flag'
    d = math.hypot(px - SX, py - SY)
    if 8.6 < d < 9.4:
        return 'basalt'
    if 5.4 < d < 8.6 and abs(((math.degrees(math.atan2(py - SY, px - SX)) + 360.0) % 45.0) - 22.5) < 2.2 * 6.0 / d:
        return 'basalt'                                  # the compass rose's rays round the statue
    sd = poly_sd(px, py, PLAZA)
    if sd > 0.0:
        return 'basalt' if sd < 0.7 else 'calc'
    return 'grass'


class Site:
    """The monastery's ground: its square in calçada with a basalt kerb and a basalt compass rose round the statue, stone
    flags round the buildings, the cloister garths' lawns and gravel walks; lawn everywhere else."""
    order = 0

    def __init__(self, land_):
        self.ids = {'calc': land_.mat(masonry('btCalcada', '#dcd3c0', '#a39985', scale=1.0 / (0.42 * S), rough=0.8, vary='#d0c6b0')),
                    'flag': land_.mat(ashlar('btFlags', '#d9cdb3', '#a99c83', '#cfc2a7', 1.6, 1.1, S)),
                    'basalt': land_.mat(masonry('btBasalt', '#7a766d', '#57544e', scale=1.0 / (0.42 * S), rough=0.8, vary='#6f6b63')),
                    'gravel': land_.mat(material('btGravel', '#d9ccae', 0.9, vary='#cbbd9d', vary_scale=60, bump=0.3, bump_scale=600))}

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        k = kind(*to_plan(x, y))
        return None if k == 'grass' else self.ids[k]

    def clear(self, x, y, r):
        px, py = to_plan(x, y)
        rr = r / S
        if kind(px, py) != 'grass' or in_foot(px, py, rr + 3.0):
            return False
        return all(kind(px + rr * math.cos(a), py + rr * math.sin(a)) == 'grass' for a in (0.0, 1.57, 3.14, 4.71))

    def dress(self):
        """Nothing to lay: the paving is its colour."""


land = Land(base=lambda x, y: 0.0, grass=('#5a8a37', '#66963f'))
land.add(Site(land))
land.build()
CB = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ materials
def weather(mat, colour, scale, amount=0.5):
    """Mottles a stone with broad patches of greyer weathering, the limestone's own variation."""
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = scale
    tex.inputs['Detail'].default_value = 4.0
    l.new(coord.outputs['Object'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.45, (0.0, 0.0, 0.0, 1.0)
    els[1].position, els[1].color = 0.74, (amount, amount, amount, 1.0)
    l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MIX'
    l.new(ramp.outputs['Color'], mix.inputs[0])
    l.new(bsdf.inputs['Base Color'].links[0].from_socket, mix.inputs[6])
    mix.inputs[7].default_value = lin(colour)
    l.new(mix.outputs[2], bsdf.inputs['Base Color'])
    return mat


WALL = cavity(weather(ashlar('btAshlar', '#dfbd85', '#cfab73', '#d6b37b', 1.8, 0.75, S), '#b59c79', 7.0), 0.015, 0.45)
WALL2 = cavity(weather(ashlar('btAshlarOld', '#d9b67e', '#c9a56c', '#cfac75', 1.7, 0.72, S), '#ab9474', 9.0, 0.6), 0.015, 0.45)
PIER = cavity(weather(ashlar('btPier', '#d5b179', '#c5a068', '#cca971', 1.6, 0.7, S), '#a98f6f', 11.0), 0.015, 0.45)
TRIM = cavity(material('btTrim', '#ebd3a3', 0.7, vary='#dfc492', vary_scale=1.0 / (2.0 * S), bump=0.2, bump_scale=1.0 / (0.1 * S)), 0.015, 0.5)
CARVE = cavity(material('btCarve', '#e2c48f', 0.75, vary='#d1b07b', vary_scale=1.0 / (0.8 * S), bump=0.4, bump_scale=1.0 / (0.07 * S)), 0.015, 0.4)
STATUE = cavity(material('btStatue', '#eed9b2', 0.7, vary='#e0c79c', vary_scale=1.0 / (0.6 * S)), 0.01, 0.55)
TERRACE = cavity(weather(ashlar('btTerrace', '#c9ab7f', '#9c8159', '#bea174', 1.5, 1.0, S), '#9d8f7b', 8.0, 0.7), 0.015, 0.6)
GLASS = material('btGlass', '#30343a', 0.35, vary='#3b3a3f', vary_scale=1.0 / (1.2 * S))
DOOR = material('btDoor', '#5c3e27', 0.7, vary='#4b3220', vary_scale=1.0 / (0.3 * S), bump=0.2, bump_scale=1.0 / (0.15 * S))
SHADE = material('btShade', '#6a5640', 0.9)
TILE = cavity(material('btTile', '#bb6a4a', 0.7, vary='#a85a3d', vary_scale=1.0 / (2.0 * S), bump=0.25, bump_scale=1.0 / (0.25 * S)), 0.015, 0.6)
TIMBER = material('btTimber', '#6b4a30', 0.75, vary='#5a3d27', vary_scale=1.0 / (0.5 * S))
HEDGE = material('btHedge', '#3f6f31', 0.85, vary='#4a7d39', vary_scale=1.0 / (2.0 * S), bump=0.4, bump_scale=1.0 / (0.15 * S))
WATER = material('btWater', '#5b8fa8', 0.2, vary='#6b9db5', vary_scale=1.0 / (1.0 * S))
ROLES = {'wall': WALL, 'wall2': WALL2, 'pier': PIER, 'trim': TRIM, 'carve': CARVE, 'statue': STATUE, 'terrace': TERRACE,
         'glass': GLASS, 'door': DOOR, 'shade': SHADE, 'tile': TILE, 'timber': TIMBER, 'hedge': HEDGE, 'water': WATER}


# ------------------------------------------------------------------ shapes
def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def arch_at(span, zs, rise, t):
    """A point (u, z) on an arch from its left springing (t 0) over its crown (t 0.5) to its right (t 1): round when its
    rise is half its span, two-centred and pointed when more."""
    h = span / 2
    c = max(0.0, (rise * rise - h * h) / span)
    R_ = h + c
    th_a = math.acos(max(-1.0, min(1.0, -c / R_)))
    s_ = t if t <= 0.5 else 1.0 - t
    th = math.pi + (th_a - math.pi) * s_ / 0.5
    u, z = c + R_ * math.cos(th), zs + R_ * math.sin(th)
    return (u, z) if t <= 0.5 else (-u, z)


def rise_of(w, shape):
    return w * (0.87 if shape == 'pointed' else 0.5)


def arc_pts(w, zs, rise, n=10):
    return [arch_at(w, zs, rise, i / n) for i in range(n + 1)]


def outline(w, h, shape='pointed', n=10):
    """An opening's outline from its left foot up and over to its right foot."""
    if shape == 'rect':
        return [(-w / 2, 0.0), (-w / 2, h), (w / 2, h), (w / 2, 0.0)]
    rise = min(h, rise_of(w, shape))
    arc = arc_pts(w, h - rise, rise, n)
    if h - rise < 0.02:
        return arc
    return [(-w / 2, 0.0)] + arc + [(w / 2, 0.0)]


def band(wo, ho, wi, hi, shape='pointed', n=10):
    """An arched band between two outlines, open at the foot."""
    return outline(wo, ho, shape, n) + list(reversed(outline(wi, hi, shape, n)))


def ring(r_out, r_in, zc, n=18, gap=0.05):
    a = [-math.pi / 2 + gap + (2 * math.pi - 2 * gap) * k / n for k in range(n + 1)]
    return [(r_out * math.cos(t), zc + r_out * math.sin(t)) for t in a] + [(r_in * math.cos(t), zc + r_in * math.sin(t)) for t in reversed(a)]


def ogee_pts(w, zs, rise, n=6):
    """An ogee arch's line from its left springing to its point and down to its right springing."""
    pts = []
    for i in range(n + 1):
        t = i / n
        f = 0.5 * math.sin(math.pi * t) if t <= 0.5 else 1.0 - 0.5 * math.sin(math.pi * (1.0 - t))
        pts.append((-w / 2 + w / 2 * t, zs + rise * f))
    return pts + [(-u, z) for u, z in reversed(pts[:-1])]


def oct_pts(cx, cy, r, a0=math.pi / 8, n=8):
    return [(cx + r * math.cos(a0 + k * 2 * math.pi / n), cy + r * math.sin(a0 + k * 2 * math.pi / n)) for k in range(n)]


def along(ax, ay, bx, by):
    L = math.hypot(bx - ax, by - ay)
    return L, (by - ay) / L, -(bx - ax) / L


def at(x, y, nx, ny, u, d=0.0):
    """The point u metres along a wall from (x, y) and d out from it."""
    return (x - ny * u + nx * d, y + nx * u + ny * d)


def rel(role, x, y, nx, ny, d0, d1, pts, z=0.0, cu=0.0):
    K.relief(role, x - ny * cu, y + nx * cu, nx, ny, d0, d1, [(u, z + v) for u, v in pts])


# ------------------------------------------------------------------ walls with their openings cut through
def face(ax, ay, bx, by, z0, z1, ops=(), role='wall', depth=T):
    """A wall's face from (ax, ay) to (bx, by), outward to its right, from z0 to z1: a skin `depth` deep with each opening
    cut right through it, so its jambs and head show their depth. ops: (u along the face from a, foot, w, h, shape);
    openings in one column share their u."""
    L, nx, ny = along(ax, ay, bx, by)

    def piece(pts):
        K.relief(role, ax, ay, nx, ny, -depth, 0.0, pts)
    cols = {}
    for u, foot, w, h, shape in ops:
        cols.setdefault(round(u, 3), []).append((foot, w, h, shape))
    cur = 0.0
    for u in sorted(cols):
        stack = sorted(cols[u])
        cw = max(w for _, w, _, _ in stack)
        u0, u1 = u - cw / 2, u + cw / 2
        if u0 > cur + 1e-4:
            piece(quad(cur, z0, u0, z1))
        zb = z0
        for i, (foot, w, h, shape) in enumerate(stack):
            top = stack[i + 1][0] if i + 1 < len(stack) else z1
            if foot > zb + 1e-4:
                piece(quad(u0, zb, u1, foot))
            if w < cw - 1e-4:
                piece(quad(u0, foot, u - w / 2, top))
                piece(quad(u + w / 2, foot, u1, top))
            if shape == 'rect':
                piece(quad(u - w / 2, foot + h, u + w / 2, top))
            else:
                rise = min(h, rise_of(w, shape))
                piece([(u + a, foot + b) for a, b in arc_pts(w, h - rise, rise)] + [(u + w / 2, top), (u - w / 2, top)])
            zb = top
        cur = u1
    if cur < L - 1e-4:
        piece(quad(cur, z0, L, z1))


def head(x, y, z, w, h, nx, ny, lights, dd=0.0, role='trim'):
    """A Gothic window's tracery standing in its opening (w x h, pointed, its foot at z), dd metres out of the wall's face:
    the lights' arches, their legs the mullions, and the rings, daggers and spokes of the head over them."""
    sp = h - rise_of(w, 'pointed')
    d0 = dd - 0.08

    def arch(cu, ws, d1, leg=0.12, top=None):
        hs = (sp + rise_of(ws, 'pointed')) if top is None else top
        rel(role, x, y, nx, ny, d0, dd + d1, band(ws, hs, ws - 2 * leg, hs - leg), z, cu)

    def roundel(cu, zc, r, d1, cusps=4, t=0.1):
        rel(role, x, y, nx, ny, d0, dd + d1, ring(r, r - t, zc), z, cu)
        for k in range(cusps):
            a = math.pi / 2 + 2 * math.pi * k / cusps
            px, py = at(x, y, nx, ny, cu + (r - t) * 0.8 * math.cos(a), dd + d1 - 0.05)
            K.blob(role, px, py, z + zc + (r - t) * 0.8 * math.sin(a), max(0.06, r * 0.16))

    if lights < 2:
        return
    if lights == 2:
        for s_ in (-1, 1):
            arch(s_ * w / 4, w / 2, 0.3)
        roundel(0.0, sp + 0.64 * w, 0.16 * w, 0.27)
    elif lights == 3:
        for k in (-1, 0, 1):
            arch(k * w / 3, w / 3, 0.3)
        for s_ in (-1, 1):
            roundel(s_ * 0.17 * w, sp + 0.47 * w, 0.11 * w, 0.27, cusps=3)
        rel(role, x, y, nx, ny, d0, dd + 0.23, band(0.16 * w, 0.27 * w, 0.16 * w - 0.2, 0.27 * w - 0.1), z + sp + 0.52 * w)
    elif lights == 4:
        inner = w / 2 - 0.3
        for s_ in (-1, 1):
            arch(s_ * w / 4, w / 2, 0.34, leg=0.15)
            for q in (-1, 1):
                arch(s_ * w / 4 + q * inner / 4, inner / 2, 0.29, leg=0.1)
            roundel(s_ * w / 4, sp + 0.33 * w, 0.075 * w, 0.27, cusps=3, t=0.08)
        roundel(0.0, sp + 0.65 * w, 0.15 * w, 0.31, cusps=6)
    else:
        inner = 0.4 * w - 0.3
        for s_ in (-1, 1):
            arch(s_ * 0.3 * w, 0.4 * w, 0.34, leg=0.15)
            for q in (-1, 1):
                arch(s_ * 0.3 * w + q * inner / 4, inner / 2, 0.29, leg=0.1)
            roundel(s_ * 0.3 * w, sp + 0.25 * w, 0.065 * w, 0.27, cusps=3, t=0.08)
            roundel(s_ * 0.27 * w, sp + 0.47 * w, 0.07 * w, 0.27, cusps=3, t=0.08)
        arch(0.0, 0.2 * w, 0.31, leg=0.1, top=sp + 0.3 * w)
        zc, r = sp + 0.6 * w, 0.2 * w
        rel(role, x, y, nx, ny, d0, dd + 0.33, ring(r, r - 0.14, zc), z)
        rel(role, x, y, nx, ny, d0, dd + 0.3, ring(0.06 * w, 0.06 * w - 0.1, zc), z)
        for k in range(8):                                # the wheel's spokes
            a = math.pi / 8 + 2 * math.pi * k / 8
            c, s_ = math.cos(a), math.sin(a)
            r0, r1, hw = 0.06 * w, r - 0.12, 0.06
            rel(role, x, y, nx, ny, d0, dd + 0.28, [(r0 * c + hw * s_, zc + r0 * s_ - hw * c), (r1 * c + hw * s_, zc + r1 * s_ - hw * c),
                                                    (r1 * c - hw * s_, zc + r1 * s_ + hw * c), (r0 * c - hw * s_, zc + r0 * s_ + hw * c)], z)


def window_in(x, y, z, w, h, nx, ny, lights=2, hood='pointed', glass='glass', t=0.26, frame=0.3, ogee=0.45, depth=T, sill=True,
              finial=True):
    """A Gothic window in an opening cut through its wall (w x h, its foot at z): the glass set back at the opening's back,
    the jamb stepping in a second order part way back, the tracery standing in the recess, a moulded frame round the
    opening standing out of the wall, a sill, and a hood: pointed with label stops, or an ogee with crockets and a
    finial between two little pinnacles."""
    if glass:
        rel(glass, x, y, nx, ny, -depth - 0.05, -depth + 0.06, outline(w, h), z)
    rel('trim', x, y, nx, ny, -depth + 0.03, -0.42 * depth, band(w + 0.02, h + 0.01, w - 2 * t, h - t), z)
    head(x, y, z, w - 2 * t, h - t, nx, ny, lights, dd=-depth + 0.1)
    rel('trim', x, y, nx, ny, -0.1, frame, band(w + 0.5, h + 0.25, w, h), z)
    wo, ho = w + 0.5, h + 0.25
    zs = ho - rise_of(wo, 'pointed')
    if hood == 'pointed':
        rel('trim', x, y, nx, ny, -0.1, frame + 0.14, band(wo + 0.36, ho + 0.2, wo, ho), z)
        for s_ in (-1, 1):
            rel('trim', x, y, nx, ny, -0.1, frame + 0.14, quad(s_ * (wo / 2 + 0.02) - 0.16, zs - 0.55, s_ * (wo / 2 + 0.02) + 0.16, zs + 0.02), z)
    elif hood == 'ogee':
        rise = (ho - zs) + ogee * wo
        top = ogee_pts(wo + 0.36, zs, rise + 0.3)
        rel('trim', x, y, nx, ny, -0.1, frame + 0.16, top + list(reversed(ogee_pts(wo, zs, rise))), z)
        n = len(top)
        for i in range(1, n - 1):
            if i % 2 and i != n // 2:
                u, zz = top[i]
                px, py = at(x, y, nx, ny, u, frame)
                K.blob('trim', px, py, z + zz + 0.16, 0.2, 1.3)
        if finial:
            px, py = at(x, y, nx, ny, 0.0, frame - 0.05)
            K.blob('trim', px, py, z + zs + rise + 0.75, 0.24, 2.2)
            for s_ in (-1, 1):
                u = s_ * (wo / 2 + 0.5)
                rel('trim', x, y, nx, ny, -0.1, 0.32, quad(u - 0.16, zs - 1.2, u + 0.16, zs + rise * 0.7), z)
                px, py = at(x, y, nx, ny, u, 0.2)
                K.blob('trim', px, py, z + zs + rise * 0.7 + 0.35, 0.17, 2.4)
    if sill:
        rel('trim', x, y, nx, ny, -depth + 0.03, frame + 0.12, quad(-wo / 2 - 0.15, -0.34, wo / 2 + 0.15, 0.04), z)


def window(ax, ay, bx, by, u, foot, w, h, **kw):
    """window_in() at u along the face from (ax, ay) to (bx, by)."""
    L, nx, ny = along(ax, ay, bx, by)
    window_in(ax + (bx - ax) * u / L, ay + (by - ay) * u / L, foot, w, h, nx, ny, **kw)


def door_in(x, y, z, w, h, nx, ny, orders=2, shape='pointed', t=0.3, depth=T, gable=0.0):
    """A doorway cut through its wall: the door leaves set back at the opening's back, the jambs stepping in, moulded
    orders round the opening standing out of the wall, a crocketed gable over them when asked."""
    rel('door', x, y, nx, ny, -depth - 0.05, -depth + 0.06, outline(w, h, shape), z)
    rel('trim', x, y, nx, ny, -depth + 0.03, -0.45 * depth, band(w + 0.02, h + 0.01, w - 2 * t, h - t, shape), z)
    rel('trim', x, y, nx, ny, -depth + 0.03, -depth + 0.2, quad(-0.06, 0.0, 0.06, h - t - 0.2), z)
    wi, hi = w, h
    for k in range(orders):
        wo, ho = wi + 2 * t, hi + t
        rel('trim' if k % 2 == 0 else 'carve', x, y, nx, ny, -0.1, 0.22 + 0.2 * (orders - k), band(wo, ho, wi, hi, shape), z)
        wi, hi = wo, ho
    if gable:
        rel('trim', x, y, nx, ny, -0.1, 0.25, [(-wi / 2 - 0.3, hi - 0.4), (wi / 2 + 0.3, hi - 0.4), (0.0, hi + gable)], z)
        for f in (0.25, 0.5, 0.75):
            for s_ in (-1, 1):
                px, py = at(x, y, nx, ny, s_ * (wi / 2 + 0.3) * (1 - f), 0.3)
                K.blob('trim', px, py, z + hi - 0.4 + (gable + 0.4) * f + 0.22, 0.2, 1.3)
        px, py = at(x, y, nx, ny, 0.0, 0.25)
        K.blob('trim', px, py, z + hi + gable + 0.45, 0.24, 2.0)


def door(ax, ay, bx, by, u, foot, w, h, **kw):
    L, nx, ny = along(ax, ay, bx, by)
    door_in(ax + (bx - ax) * u / L, ay + (by - ay) * u / L, foot, w, h, nx, ny, **kw)


# ------------------------------------------------------------------ the skyline and the structure
def crest(ax, ay, bx, by, z, h=1.8, cell=1.2, d0=-0.35, d1=0.15, role='trim', fleurons=True):
    """Batalha's pierced parapet along a wall's head from (ax, ay) to (bx, by), its outside to the right: a base rail, a
    row of pointed arches open between slender posts, a top rail, and a cresting of fleurons over it."""
    L, nx, ny = along(ax, ay, bx, by)
    n = max(1, round(L / cell))
    cw = L / n
    rel(role, ax, ay, nx, ny, d0, d1, quad(0.0, z - 0.25, L, z + 0.32))
    rel(role, ax, ay, nx, ny, d0 - 0.04, d1 + 0.06, quad(-0.04, z + h - 0.26, L + 0.04, z + h))
    for k in range(n + 1):
        rel(role, ax, ay, nx, ny, d0 + 0.02, d1 - 0.03, quad(k * cw - 0.09, z + 0.32, k * cw + 0.09, z + h - 0.26))
    ah = h - 0.6
    for k in range(n):
        ow = cw - 0.18
        rel(role, ax, ay, nx, ny, d0 + 0.04, d1 - 0.06, band(ow, ah + 0.03, ow - 0.24, ah - 0.11, n=6), z + 0.32, (k + 0.5) * cw)
    if fleurons:
        for k in range(2 * n + 1):
            big = k % 2 == 0
            px, py = at(ax, ay, nx, ny, k * cw / 2, (d0 + d1) / 2)
            K.blob(role, px, py, z + h + (0.3 if big else 0.17), 0.2 if big else 0.13, 1.9 if big else 1.4)


def crest_loop(pts, z, skip=(), **kw):
    """A crest round an outline (anticlockwise, so its outside is to the right of each edge), but on the edges in skip."""
    for k in range(len(pts)):
        if k not in skip:
            (ax, ay), (bx, by) = pts[k], pts[(k + 1) % len(pts)]
            crest(ax, ay, bx, by, z, **kw)


def pinnacle(x, y, z0, h, w):
    K.pinnacle(x, y, z0, h, w, shaft='pier', top='trim', crockets='trim')


def buttress(x, y, nx, ny, w, dep, top, pin=7.0, pinw=None, role='pier', z0=-0.8, niche=False):
    """A buttress against a wall, stepping back twice under sloped weatherings, a moulded plinth round its foot, a cap,
    and a crocketed pinnacle on its head; with `niche` a statue in a canopied niche on its face."""
    z1, z2 = z0 + (top - z0) * 0.42, z0 + (top - z0) * 0.74
    d1, d2, d3 = dep, dep * 0.8, dep * 0.6
    K.side_prism(role, x, y, nx, ny, w, [(-0.4, z0), (d1, z0), (d1, z1), (d2, z1 + 0.7), (d2, z2), (d3, z2 + 0.6), (d3, top), (-0.4, top)])
    K.side_prism('trim', x, y, nx, ny, w + 0.3, [(-0.4, z0), (d1 + 0.18, z0), (d1 + 0.18, 1.0), (d1, 1.3), (-0.4, 1.3)])
    K.side_prism('trim', x, y, nx, ny, w + 0.24, [(-0.4, top - 0.05), (d3 + 0.15, top - 0.05), (d3 + 0.15, top + 0.32), (-0.4, top + 0.32)])
    if niche:
        fx, fy = x + nx * d1, y + ny * d1
        zn = z1 - 5.2
        rel('trim', fx, fy, nx, ny, -0.1, 0.42, band(w * 0.6 + 0.3, 3.6, w * 0.6, 3.4), zn)
        rel('trim', fx, fy, nx, ny, -0.1, 0.3, quad(-w * 0.3, zn - 0.35, w * 0.3, zn), 0.0)
        figure(fx, fy, zn, nx, ny, 2.2, d=-0.35)
        rel('trim', fx, fy, nx, ny, -0.1, 0.25, [(-w * 0.32, zn + 3.5), (w * 0.32, zn + 3.5), (0.0, zn + 4.9)])
        px, py = at(fx, fy, nx, ny, 0.0, 0.25)
        K.blob('trim', px, py, zn + 5.1, 0.2, 2.0)
    if pin:
        px, py = x + nx * (d3 - 0.4) / 2, y + ny * (d3 - 0.4) / 2
        pinnacle(px, py, top + 0.32, pin, pinw or min(w, d3 + 0.4) * 0.8)


def flyer(ax, ay, az, bx, by, bz, w=0.85, thick=1.0, drop=3.0):
    """A flying buttress in its full thickness, crockets along its back."""
    K.flying_buttress(ax, ay, az, bx, by, bz, w=w, thick=thick, drop=drop, role='pier')
    L = math.hypot(bx - ax, by - ay)
    n = max(2, int(L / 1.2))
    for i in range(1, n):
        t = i / n
        K.blob('trim', ax + (bx - ax) * t, ay + (by - ay) * t, az + (bz - az) * t + thick + 0.16, 0.2, 1.4)


def figure(x, y, z, nx, ny, h=1.8, d=0.0, role='statue'):
    """A standing statue h metres tall, its feet at z, d metres out from the wall at (x, y)."""
    px, py = x + nx * (d + 0.17 * h), y + ny * (d + 0.17 * h)
    K.blob(role, px, py, z + 0.42 * h, 0.16 * h, 2.6)
    K.blob(role, px, py, z + 0.9 * h, 0.075 * h)


def terrace(outline_, z, steps=3, inset=0.3, step_in=1.3, step_h=0.26):
    """A stone terrace roof over an outline (anticlockwise): flags laid in low courses stepping up to the middle."""
    K.solid('terrace', offset_outline(outline_, -inset), z - 0.5, z + 0.12)
    xs, ys = [p[0] for p in outline_], [p[1] for p in outline_]
    small = min(max(xs) - min(xs), max(ys) - min(ys))
    for i in range(1, steps + 1):
        if 2 * (inset + step_in * i) > small - 1.0:
            break
        K.solid('terrace', offset_outline(outline_, -inset - step_in * i), z + step_h * (i - 1), z + 0.12 + step_h * i)


def stair_cap(cx, cy, r, z, steps=4, sides=8):
    """A polygonal stone roof stepping up in courses."""
    for i in range(steps):
        K.solid('terrace', oct_pts(cx, cy, r * (1.0 - 0.22 * i), n=sides, a0=math.pi / sides), z - 0.3 + 0.38 * i, z + 0.38 * (i + 1))


def coursed_lean(a0, z0, a1, z1, courses, lip, t=0.4):
    """A lean-to's end profile as (across, z) points, from its eaves at (a0, z0) up to the wall at (a1, z1), stepped in
    courses, each standing `lip` proud of the one below."""
    pts = [(a0, z0 - t), (a0, z0)]
    for i in range(courses):
        f0, f1 = i / courses, (i + 1) / courses
        pts.append((a0 + (a1 - a0) * f0, z0 + (z1 - z0) * f0 + lip))
        pts.append((a0 + (a1 - a0) * f1, z0 + (z1 - z0) * f1))
    return pts + [(a1, z1 - t)]


# ------------------------------------------------------------------ the church: its aisles, the nave over them, piers and flyers
SA = (XW + T, -AY, XC0, -AY)                               # the south aisle's face, the west front running past its end
NA = (XC0, AY, XW + T, AY)                                 # the north aisle's, over the cloister's south walk
SN = (XW + T, -NYH, XC0, -NYH)                             # the nave's clerestory, south and north
NN = (XC0, NYH, XW + T, NYH)
ops = [(XW + BAY * (k + 0.5) - SA[0], 4.6, 3.2, 12.0, 'pointed') for k in range(3, 8)]
face(*SA, -0.8, AISLE, ops)
for u, foot, w, h, _ in ops:
    window(*SA, u, foot, w, h, lights=3)
ops = [(XC0 - XW - BAY * (k + 0.5), 10.6, 2.8, 7.0, 'pointed') for k in range(8)]
face(*NA, 8.6, AISLE, ops)
for u, foot, w, h, _ in ops:
    window(*NA, u, foot, w, h, lights=2)
K.box('wall', XW + T, AY - T, XC0, AY, -0.8, 8.6)
for F in (SN, NN):
    ops = [(abs(XW + BAY * (k + 0.5) - F[0]), 22.2, 3.0, 7.2, 'pointed') for k in range(8)]
    face(*F, AISLE - 0.5, EAVE, ops)
    for u, foot, w, h, _ in ops:
        window(*F, u, foot, w, h, lights=2, t=0.24)
K.box('wall', XC0 - T, -NYH + T + 0.01, XC0, NYH - T - 0.01, TH - 0.6, EAVE)          # the nave's east end over the crossing
K.prism_x('terrace', XW + 0.3, XC0 - 0.05, coursed_profile(-NYH + 0.3, NYH - 0.3, EAVE - 0.3, 0.0, EAVE + 2.3, 7, lip=0.1))
for sy in (-1, 1):
    K.prism_x('terrace', XW + 0.3, XC0 - 0.05, coursed_lean(sy * (AY - 0.3), AISLE - 0.25, sy * (NYH - 0.05), AISLE + 1.0, 4, 0.06, t=0.5))
K.plinth('trim', [(XW, -AY), (XC0, -AY), (XC0, AY), (XW, AY)], h=1.2, out=0.3)
K.string_course('trim', [(XW + T, -AY), (XC0, -AY), (XC0, -AY + 0.1), (XW + T, -AY + 0.1)], 4.0, out=0.24, h=0.34)
crest(XW + T, -AY, XC0, -AY, AISLE)
crest(XC0, AY, XW + T, AY, AISLE)
crest(XW + T, -NYH, XC0, -NYH, EAVE, h=2.0)
crest(XC0, NYH, XW + T, NYH, EAVE, h=2.0)
crest(XC0, -NYH, XC0, NYH, EAVE, h=2.0)
for k in range(1, 8):
    x = XW + BAY * k
    for sy in (-1, 1):
        if sy < 0 and x > FX1 + 1.0:
            buttress(x, -AY, 0.0, -1.0, 2.0, 2.9, 23.5, pin=8.5, pinw=1.3)
            fy = -AY - 1.4
        else:                                              # standing on the Founder's Chapel's terrace, or the cloister's roof
            y0, y1 = sorted((sy * (AY - 0.3), sy * (AY + 2.6)))
            K.box('pier', x - 1.0, y0, x + 1.0, y1, (FH - 0.6) if sy < 0 else 8.6, 23.5)
            K.side_prism('trim', x, sy * AY, 0.0, float(sy), 2.24, [(-0.4, 23.45), (2.75, 23.45), (2.75, 23.8), (-0.4, 23.8)])
            pinnacle(x, sy * (AY + 1.1), 23.8, 8.5, 1.3)
            fy = sy * (AY + 1.4)
        flyer(x, fy, 21.6, x, sy * (NYH - 0.1), 28.6, w=0.85, thick=1.0, drop=3.0)
        rel('pier', x, sy * NYH, 0.0, float(sy), -0.1, 0.42, quad(-0.6, AISLE + 0.6, 0.6, EAVE - 0.3))
        pinnacle(x, sy * (NYH - 0.05), EAVE + 0.2, 6.0, 0.95)

# ------------------------------------------------------------------ the west front
WN = (XW, AY, XW, NYH)                                     # the north aisle's bay, the nave's, the south aisle's
WC = (XW, NYH, XW, -NYH)
WS = (XW, -NYH, XW, -AY)
face(*WN, -0.8, AISLE, [(3.5, 6.0, 2.4, 10.0, 'pointed')])
window(*WN, 3.5, 6.0, 2.4, 10.0, lights=2, hood='ogee', ogee=0.4)
face(*WS, -0.8, AISLE, [(3.5, 6.0, 2.4, 10.0, 'pointed')])
window(*WS, 3.5, 6.0, 2.4, 10.0, lights=2, hood='ogee', ogee=0.4)
face(*WC, -0.8, EAVE, [(NYH, 18.4, 7.0, 11.3, 'pointed')])
window(*WC, NYH, 18.4, 7.0, 11.3, lights=5, t=0.3, frame=0.4)
crest(XW, AY, XW, NYH, AISLE)
crest(XW, -NYH, XW, -AY, AISLE)
crest(XW, NYH, XW, -NYH, EAVE, h=2.2)
for yb in (-5.6, 5.6):
    buttress(XW, yb, -1.0, 0.0, 2.2, 3.0, 33.0, pin=10.0, pinw=1.6, niche=True)
buttress(XW, AY - 1.0, -1.0, 0.0, 2.0, 2.4, AISLE + 1.8, pin=7.5, pinw=1.3)
# the porch: the deep portal, its archivolts stepping out in six orders, little statues in them, the apostles on the jambs,
# the door and the tympanum at the opening's back; the row of statue niches over it
PF, W0, H0 = XW - 0.6, 3.4, 8.6
face(PF, 4.5, PF, -4.5, -0.8, 11.9, [(4.5, 0.0, W0, H0, 'pointed')], depth=0.65)
NICHES = [(4.5 + o, 12.4, 1.0, 2.9, 'pointed') for o in (-3.2, -1.6, 0.0, 1.6, 3.2)]
face(PF, 4.5, PF, -4.5, 11.9, 16.4, NICHES, depth=0.65)
K.box('terrace', PF + 0.25, -4.45, XW + 0.2, 4.45, 15.9, 16.5)
rel('trim', PF, 0.0, -1.0, 0.0, -0.1, 0.55, quad(-4.55, 11.75, 4.55, 12.15))
for u, foot, w, h, _ in NICHES:
    px, py = PF, 4.5 - u
    rel('trim', px, py, -1.0, 0.0, -0.1, 0.25, band(w + 0.3, h + 0.15, w, h), foot)
    rel('trim', px, py, -1.0, 0.0, -0.65, 0.32, quad(-0.42, foot - 0.3, 0.42, foot + 0.05))
    figure(px, py, foot + 0.05, -1.0, 0.0, 2.3, d=-0.62)
    rel('trim', px, py, -1.0, 0.0, -0.1, 0.3, [(-0.65, foot + h + 0.1), (0.65, foot + h + 0.1), (0.0, foot + h + 0.85)])
crest(PF, 4.5, PF, -4.5, 16.4, h=1.6, cell=1.1)
rel('door', XW, 0.0, -1.0, 0.0, -0.1, 0.06, quad(-W0 / 2, 0.0, W0 / 2, 5.0))
rel('trim', XW, 0.0, -1.0, 0.0, -0.1, 0.12, quad(-0.07, 0.0, 0.07, 5.0))
rel('trim', XW, 0.0, -1.0, 0.0, -0.1, 0.24, quad(-W0 / 2, 5.0, W0 / 2, 5.5))
SP0 = H0 - rise_of(W0, 'pointed')
rel('trim', XW, 0.0, -1.0, 0.0, -0.1, 0.1, [(-W0 / 2, 5.5)] + arc_pts(W0, SP0, H0 - SP0) + [(W0 / 2, 5.5)])
MAND = [(0.55 * math.cos(t_), 6.95 + 0.95 * math.sin(t_)) for t_ in [-math.pi / 2 + 0.06 + (2 * math.pi - 0.12) * k / 20 for k in range(21)]]
rel('carve', XW, 0.0, -1.0, 0.0, -0.1, 0.22, MAND + [(u * 0.78, 6.95 + (z - 6.95) * 0.84) for u, z in reversed(MAND)])
px, py = at(XW, 0.0, -1.0, 0.0, 0.0, 0.24)
K.blob('statue', px, py, 6.75, 0.3, 1.6)
K.blob('statue', px, py, 7.5, 0.14)
for u, z in ((-1.05, 6.2), (1.05, 6.2), (-0.85, 7.45), (0.85, 7.45)):
    px, py = at(XW, 0.0, -1.0, 0.0, u, 0.2)
    K.blob('statue', px, py, z, 0.19, 1.3)


def resample(pts, step):
    """Points every `step` metres along a polyline."""
    out, carry = [], 0.0
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        seg = math.hypot(x1 - x0, z1 - z0)
        t = carry
        while t < seg:
            out.append((x0 + (x1 - x0) * t / seg, z0 + (z1 - z0) * t / seg))
            t += step
        carry = t - seg
    return out


for k in range(1, 7):                                      # the six archivolts
    wi, hi = W0 + 0.84 * (k - 1), H0 + 0.5 * (k - 1)
    wo, ho = W0 + 0.84 * k, H0 + 0.5 * k
    d1 = 0.2 + 0.3 * k
    rel('carve' if k % 2 else 'trim', PF, 0.0, -1.0, 0.0, -0.1, d1, band(wo, ho, wi, hi, n=14))
    wm, hm = (wi + wo) / 2, (hi + ho) / 2
    spm = hm - rise_of(wm, 'pointed')
    if k % 2:                                              # little statues up the archivolt, each under its canopy
        for u, z in resample([(-wm / 2, 4.7)] + arc_pts(wm, spm, hm - spm, 24) + [(wm / 2, 4.7)], 0.78):
            px, py = at(PF, 0.0, -1.0, 0.0, u, d1 + 0.1)
            K.blob('statue', px, py, z, 0.15, 1.7)
            K.blob('trim', px, py, z + 0.36, 0.12, 0.8)
    for s_ in (-1, 1):                                     # an apostle on the jamb, on his pedestal under a canopy
        px, py = at(PF, 0.0, -1.0, 0.0, s_ * wm / 2)
        rel('trim', px, py, -1.0, 0.0, d1 - 0.1, d1 + 0.34, quad(-0.3, 0.9, 0.3, 1.45))
        figure(px, py, 1.45, -1.0, 0.0, 2.1, d=d1 - 0.25)
        rel('trim', px, py, -1.0, 0.0, d1 - 0.1, d1 + 0.4, quad(-0.33, 3.8, 0.33, 4.15))
        qx, qy = at(px, py, -1.0, 0.0, 0.0, d1 + 0.18)
        K.blob('trim', qx, qy, 4.45, 0.17, 2.2)
WO6, HO6 = W0 + 0.84 * 6, H0 + 3.0
for u, z in resample(arc_pts(WO6, HO6 - rise_of(WO6, 'pointed'), rise_of(WO6, 'pointed'), 24), 0.75)[1:]:
    px, py = at(PF, 0.0, -1.0, 0.0, u * 1.03, 1.85)
    K.blob('trim', px, py, z + 0.15, 0.22, 1.3)
px, py = at(PF, 0.0, -1.0, 0.0, 0.0, 1.8)
K.blob('trim', px, py, HO6 + 0.6, 0.3, 2.0)

# ------------------------------------------------------------------ the Founder's Chapel and its octagonal lantern
FO = [(FX0, FY0), (FX1, FY0), (FX1, FY1), (FX0, FY1)]
for F in ((FX0, FY1, FX0, FY0), (FX0 + T, FY0, FX1 - T, FY0), (FX1, FY0, FX1, FY1)):
    L = math.hypot(F[2] - F[0], F[3] - F[1])
    ops = [(L / 2 + o, 4.8, 3.2, 10.2, 'pointed') for o in (-4.6, 4.6)]
    face(*F, -0.8, FH, ops, role='wall2')
    for u, foot, w, h, _ in ops:
        window(*F, u, foot, w, h, lights=3, hood='ogee', ogee=0.42)
    crest(F[0] if F[0] != FX0 + T else FX0, F[1], F[2] if F[2] != FX1 - T else FX1, F[3], FH)
K.plinth('trim', FO, h=1.2, out=0.3)
K.string_course('trim', FO, 4.1, out=0.22, h=0.32)
terrace(FO, FH, steps=2)
for x in (FX0 + 1.1, LXC, FX1 - 1.1):
    buttress(x, FY0, 0.0, -1.0, 1.8, 1.9, FH + 1.6, pin=7.5, pinw=1.2)
for y in (FY0 + 1.1, LYC, FY1 - 1.1):
    buttress(FX0, y, -1.0, 0.0, 1.8, 1.9, FH + 1.6, pin=7.5, pinw=1.2)
    buttress(FX1, y, 1.0, 0.0, 1.8, 1.9, FH + 1.6, pin=7.5, pinw=1.2)
LO = oct_pts(LXC, LYC, LA / math.cos(math.pi / 8))
for j in range(8):
    (ax, ay), (bx, by) = LO[j], LO[(j + 1) % 8]
    L = math.hypot(bx - ax, by - ay)
    face(ax, ay, bx, by, FH - 0.5, LH + 0.004 * (j % 2), [(L / 2, 22.4, 2.4, 6.6, 'pointed')], role='wall2', depth=0.8)
    window(ax, ay, bx, by, L / 2, 22.4, 2.4, 6.6, lights=2, t=0.22, depth=0.8)
    a = math.pi / 8 + j * math.pi / 4
    buttress(ax, ay, math.cos(a), math.sin(a), 0.9, 1.1, LH - 0.4, pin=6.5, pinw=0.95, z0=FH - 0.3)
K.band('trim', LO, FH + 0.6, FH + 0.95, 0.22)
K.band('trim', LO, LH - 0.75, LH - 0.3, 0.3)
crest_loop(LO, LH, h=1.7, cell=1.1)
stair_cap(LXC, LYC, LA / math.cos(math.pi / 8) - 0.35, LH, steps=4)

# ------------------------------------------------------------------ the transept
TS = (XC0, -16.0, XC1, -16.0)
face(*TS, -0.8, TH, [(6.0, 0.0, 2.4, 5.4, 'pointed'), (6.0, 10.0, 5.0, 13.4, 'pointed')])
door(*TS, 6.0, 0.0, 2.4, 5.4, orders=3, gable=1.6)
window(*TS, 6.0, 10.0, 5.0, 13.4, lights=4, t=0.3, frame=0.4)
face(XC1, 16.0, XC0, 16.0, -0.8, TH)
face(XC1, -16.0 + T, XC1, 16.0 - T, -0.8, TH)
face(XC0, -AY, XC0, -16.0 + T, -0.8, TH)
face(XC0, 16.0 - T, XC0, AY, -0.8, TH)
for F in ((XC0, -NYH, XC0, -AY), (XC0, AY, XC0, NYH)):
    face(*F, AISLE - 0.5, TH, [(3.5, 22.4, 2.2, 5.6, 'pointed')])
    window(*F, 3.5, 22.4, 2.2, 5.6, lights=2, t=0.22)
TO = [(XC0, -16.0), (XC1, -16.0), (XC1, 16.0), (XC0, 16.0)]
terrace(TO, TH, steps=3)
K.plinth('trim', TO, h=1.2, out=0.3)
crest(XC0, -16.0, XC1, -16.0, TH)
crest(XC1, -16.0, XC1, 16.0, TH)
crest(XC1, 16.0, XC0, 16.0, TH)
crest(XC0, -NYH, XC0, -16.0, TH)
crest(XC0, 16.0, XC0, NYH, TH)
for x in (XC0 + 1.1, XC1 - 1.1):
    buttress(x, -16.0, 0.0, -1.0, 1.8, 2.4, TH - 1.0, pin=8.5, pinw=1.3)
buttress(XC0, -16.0 + 1.1, -1.0, 0.0, 1.8, 2.0, AISLE + 1.8, pin=7.0, pinw=1.2)
buttress(XC1, -16.0 + 1.1, 1.0, 0.0, 1.8, 2.0, 18.5, pin=7.0, pinw=1.2)

# ------------------------------------------------------------------ the chancel, its apse and the chapels beside it
APC = [(APX + APR * math.cos(math.radians(a)), APR * math.sin(math.radians(a))) for a in (-90, -54, -18, 18, 54, 90)]
CHO = [(XC1, -APR)] + APC + [(XC1, APR)]
for F in ((XC1, -APR, APX, -APR), (APX, APR, XC1, APR)):
    ops = [(abs(x - F[0]), 19.0, 2.2, 6.6, 'pointed') for x in (29.6, 36.2)]
    face(*F, -0.8, CH, ops)
    for u, foot, w, h, _ in ops:
        window(*F, u, foot, w, h, lights=2, t=0.22)
for j in range(5):
    (ax, ay), (bx, by) = APC[j], APC[j + 1]
    L = math.hypot(bx - ax, by - ay)
    ops = [(L / 2, 15.2, 1.6, 9.6, 'pointed')] + ([] if j == 2 else [(L / 2, 3.2, 1.6, 9.0, 'pointed')])
    face(ax, ay, bx, by, -0.8, CH + 0.004 * (j % 2), ops)
    for u, foot, w, h, _ in ops:
        window(ax, ay, bx, by, u, foot, w, h, lights=2, t=0.2, frame=0.25)
for j in range(1, 5):
    a = math.radians(-90 + 36 * j)
    buttress(APC[j][0], APC[j][1], math.cos(a), math.sin(a), 1.0, 1.9, CH - 1.2, pin=7.0, pinw=0.95)
K.plinth('trim', CHO, h=1.2, out=0.3)
terrace(CHO, CH, steps=2)
crest_loop(CHO, CH, skip=(len(CHO) - 1,))


def chapel(x0, xe, ya, yb, h, window_side=0):
    """A chapel of the chevet: its side walls, a three-sided apse at its east end with a window in each face, a window in
    its outer side (window_side -1 south, 1 north), its terrace, crest and pinnacled buttresses."""
    r, yc = (yb - ya) / 2, (ya + yb) / 2
    cs = [(xe + r * math.cos(math.radians(a)), yc + r * math.sin(math.radians(a))) for a in (-90, -30, 30, 90)]
    outl = [(x0, ya)] + cs + [(x0, yb)]
    for j in range(3):
        (ax, ay), (bx, by) = cs[j], cs[j + 1]
        L = math.hypot(bx - ax, by - ay)
        face(ax, ay, bx, by, -0.8, h + 0.004 * (j % 2), [(L / 2, 4.2, 1.2, 6.4, 'pointed')])
        window(ax, ay, bx, by, L / 2, 4.2, 1.2, 6.4, lights=2, t=0.18, frame=0.22)
    for F, side in (((x0, ya, xe, ya), -1), ((xe, yb, x0, yb), 1)):
        ops = [(3.4, 4.6, 1.9, 7.4, 'pointed')] if side == window_side else []
        face(*F, -0.8, h, ops)
        for u, foot, w, hh, _ in ops:
            window(*F, u, foot, w, hh, lights=2, t=0.2)
    K.plinth('trim', outl, h=1.0, out=0.25)
    terrace(outl, h, steps=1, step_in=1.0)
    crest_loop(outl, h, skip=(len(outl) - 1,), h=1.5, cell=1.1)
    for j in (1, 2):
        a = math.radians((-30, 30)[j - 1])
        buttress(cs[j][0], cs[j][1], math.cos(a), math.sin(a), 0.8, 1.2, h - 0.6, pin=5.0, pinw=0.8)


for sy in (-1, 1):
    ya, yb = sorted((sy * APR, sy * 10.75))
    chapel(XC1, 35.5, ya, yb, 17.5)
    ya, yb = sorted((sy * 10.75, sy * 16.0))
    chapel(XC1, 33.0, ya, yb, 16.0, window_side=sy)

# ------------------------------------------------------------------ the vestibule of the Unfinished Chapels
VO = [(VX0, -VW), (VX1, -VW), (VX1, VW), (VX0, VW)]
for F in ((VX0, -VW, VX1, -VW), (VX1, VW, VX0, VW)):
    L = VX1 - VX0
    ops = [(3.4, 3.8, 2.0, 6.2, 'pointed'), (7.2, 0.0, 1.8, 3.8, 'pointed')]
    if F[0] != VX0:
        ops = [(L - u, *rest) for u, *rest in ops]
    face(*F, -0.8, VH, ops)
    window(*F, ops[0][0], 3.8, 2.0, 6.2, lights=2, t=0.2, hood='ogee', ogee=0.35)
    door(*F, ops[1][0], 0.0, 1.8, 3.8, orders=2)
    crest(*F, VH, h=1.5, cell=1.1)
K.plinth('trim', VO, h=1.0, out=0.25)
terrace(VO, VH, steps=2)
for sy in (-1, 1):                                         # the slots between the vestibule and the octagon's chapels filled
    K.solid('wall2', [(53.6, sy * (VW - 0.05)), (VX1 + 0.1, sy * (VW - 0.05)), (VX1 + 0.1, sy * 5.6), (53.6, sy * 7.55)][::sy], -0.8, 12.2)

# ------------------------------------------------------------------ the Unfinished Chapels: the open octagon, its chapels and piers
def loc(a, r, t):
    """A plan point r out from the octagon's middle along the angle a, t to the left of that line."""
    return UX + r * math.cos(a) - t * math.sin(a), r * math.sin(a) + t * math.cos(a)


def rbox(cx, cy, w, d, a):
    """A turned box's corners, anticlockwise: w along the angle a, d across it."""
    c, s_ = math.cos(a), math.sin(a)
    return [(cx + c * u - s_ * v, cy + s_ * u + c * v) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]


def arch_open(x, y, z, w, h, nx, ny, orders=2, t=0.3, depth=T, shape='pointed'):
    """An open arch cut through its wall: its jambs stepping in part way back, moulded orders standing round it."""
    rel('trim', x, y, nx, ny, -depth + 0.03, -0.4 * depth, band(w + 0.02, h + 0.01, w - 2 * t, h - t, shape), z)
    wi, hi = w, h
    for k in range(orders):
        wo, ho = wi + 2 * t, hi + t
        rel('carve' if k % 2 else 'trim', x, y, nx, ny, -0.1, 0.18 + 0.16 * (orders - k), band(wo, ho, wi, hi, shape), z)
        wi, hi = wo, ho


UH, HW = 13.0, 2.7                                         # the chapels' wall heads and half widths
R1 = UA + 4.2
for j in (0, 1, 2, 3, 5, 6, 7):
    a = j * math.pi / 4
    cs = [loc(a, R1 + HW * math.cos(math.radians(v)), HW * math.sin(math.radians(v))) for v in (-90, -30, 30, 90)]
    outl = [loc(a, UA, -HW)] + cs + [loc(a, UA, HW)]
    (ax, ay), (bx, by) = loc(a, UA, HW), loc(a, UA, -HW)
    face(ax, ay, bx, by, -0.8, UH, [(HW, 0.0, 3.8, 9.2, 'pointed')])     # its arch open to the octagon
    px, py = loc(a, UA, 0.0)
    arch_open(px, py, 0.0, 3.8, 9.2, -math.cos(a), -math.sin(a), orders=3)
    (ax, ay), (bx, by) = loc(a, UA + T, -HW), cs[0]
    face(ax, ay, bx, by, -0.8, UH + 0.004)
    (ax, ay), (bx, by) = cs[3], loc(a, UA + T, HW)
    face(ax, ay, bx, by, -0.8, UH + 0.004)
    for k in range(3):
        (ax, ay), (bx, by) = cs[k], cs[k + 1]
        L = math.hypot(bx - ax, by - ay)
        face(ax, ay, bx, by, -0.8, UH + 0.008 * (k % 2), [(L / 2, 3.4, 1.3, 6.8, 'pointed')])
        window(ax, ay, bx, by, L / 2, 3.4, 1.3, 6.8, lights=2, t=0.18, frame=0.22)
    K.plinth('trim', outl, h=1.0, out=0.25)
    terrace(outl, UH, steps=1, step_in=1.0)
    crest_loop(outl, UH, h=1.5, cell=1.1)
    for (cx_, cy_), v in zip(cs, (-75, -30, 30, 75)):      # a pinnacled buttress at each corner of its apse
        buttress(cx_, cy_, math.cos(a + math.radians(v)), math.sin(a + math.radians(v)), 0.8, 1.1, UH - 0.5, pin=4.5, pinw=0.7)

PIER_TOPS = (23.0, 20.5, 24.0, 21.5, 22.5, 20.0, 24.5, 22.0)
for k in range(8):                                         # the eight great piers, left unfinished
    b = math.pi / 8 + k * math.pi / 4
    cx_, cy_ = loc(b, 12.0, 0.0)
    top = PIER_TOPS[k]
    K.turned_box('pier', cx_, cy_, 5.2, 3.0, -0.8, top, b)
    bx_ = rbox(cx_, cy_, 5.2, 3.0, b)
    K.band('trim', bx_, -0.2, 1.4, 0.3)
    for zb in (6.2, 12.4, 18.6):
        if zb < top - 1.5:
            K.band('carve', bx_, zb, zb + 0.55, 0.2)
            for i in range(4):
                (x0, y0), (x1, y1) = bx_[i], bx_[(i + 1) % 4]
                L, nx, ny = along(x0, y0, x1, y1)
                nb = max(2, round(L / 0.75))
                for m in range(nb):
                    px, py = at(x0, y0, nx, ny, (m + 0.5) * L / nb, 0.28)
                    K.blob('carve', px, py, zb + 0.72, 0.17, 1.3)
    c_, s_ = math.cos(b), math.sin(b)
    for i in range(4):                                     # blind tracery panels up each face
        (x0, y0), (x1, y1) = bx_[i], bx_[(i + 1) % 4]
        L, nx, ny = along(x0, y0, x1, y1)
        cols = [L / 2] if L < 4.0 else [L / 4, 3 * L / 4]
        pw = min(1.8, L / len(cols) - 0.6)
        for u in cols:
            for zb in (1.8, 7.4, 13.6):
                if zb + 4.4 < top - 0.8:
                    rel('trim', x0, y0, nx, ny, -0.1, 0.16, band(pw, 4.2, pw - 0.3, 4.0), zb, u)
                    rel('trim', x0, y0, nx, ny, -0.1, 0.12, quad(-0.07, 0.0, 0.07, 4.0 - rise_of(pw - 0.3, 'pointed') * 0.6), zb, u)
    K.turned_box('pier', cx_ + c_ * 0.7, cy_ + s_ * 0.7, 3.6, 2.4, top, top + 1.4, b)       # the courses left stepping
    for off, hh in ((-0.3, 2.6), (1.5, 1.7)):
        K.solid('pier', oct_pts(cx_ + c_ * off, cy_ + s_ * off, 0.62), top + 1.4, top + 1.4 + hh)
        K.solid('trim', oct_pts(cx_ + c_ * off, cy_ + s_ * off, 0.72), top + 1.4 + hh * 0.45, top + 1.4 + hh * 0.45 + 0.3)

PW, PZ = 5.3, 17.0                                         # the great portal's wall, between the vestibule and the octagon
face(UX - UA, -PW, UX - UA, PW, -0.8, PZ, [(PW, 0.0, 4.4, 12.4, 'pointed')], role='wall2', depth=1.6)
arch_open(UX - UA, 0.0, 0.0, 4.4, 12.4, 1.0, 0.0, orders=1, t=0.35, depth=1.6)
for k in range(1, 8):                                      # its seven carved orders, facing the octagon
    wi, hi = 5.1 + 0.62 * (k - 1), 12.75 + 0.42 * (k - 1)
    wo, ho = 5.1 + 0.62 * k, 12.75 + 0.42 * k
    d1 = 0.15 + 0.18 * k
    rel('carve' if k % 2 else 'trim', UX - UA, 0.0, 1.0, 0.0, -0.1, d1, band(wo, ho, wi, hi, n=14))
    if k % 2:
        wm, hm = (wi + wo) / 2, (hi + ho) / 2
        spm = hm - rise_of(wm, 'pointed')
        for u, z in resample([(-wm / 2, 0.4)] + arc_pts(wm, spm, hm - spm, 24) + [(wm / 2, 0.4)], 0.6):
            px, py = at(UX - UA, 0.0, 1.0, 0.0, u, d1 + 0.06)
            K.blob('carve', px, py, z, 0.15, 1.2)
crest(UX - UA, -PW, UX - UA, PW, PZ, h=1.6)
crest(UX - UA - 1.6, PW, UX - UA - 1.6, -PW, PZ, h=1.6)
K.box('terrace', UX - UA - 1.35, -PW + 0.25, UX - UA - 0.25, PW - 0.25, PZ - 0.3, PZ + 0.2)

# ------------------------------------------------------------------ the Royal Cloister
GH = 8.0                                                   # its galleries' wall heads
GARTH = [(GX0, GY0), (GX1, GY0), (GX1, GY1), (GX0, GY1)]
NB = 7
BW = (GX1 - GX0) / NB
LV = 7.5                                                   # the lavabo's pavilion, in the garth's north-west corner
for F in ((GX1, GY0, GX0, GY0), (GX0, GY1, GX1, GY1), (GX0, GY0, GX0, GY1), (GX1, GY1, GX1, GY0)):
    L, nx, ny = along(*F)
    ops = [((k + 0.5) * BW, 0.7, 3.7, 5.9, 'pointed') for k in range(NB)]
    face(*F, -0.8, GH + 0.004 * (abs(nx) > 0.5), ops)
    for u, foot, w, h, _ in ops:
        window(*F, u, foot, w, h, lights=4, glass=None, sill=False, t=0.24, frame=0.26)
    for k in range(1, NB):
        px, py = at(F[0], F[1], nx, ny, k * BW)
        buttress(px, py, nx, ny, 0.7, 0.85, GH - 0.3, pin=3.4, pinw=0.55)
    crest(*F, GH, h=1.5, cell=1.15)
for (x, y), (dx, dy) in zip(GARTH, ((1, 1), (-1, 1), (-1, -1), (1, -1))):
    if (x, y) != (GX0, GY1):
        buttress(x, y, dx / math.sqrt(2), dy / math.sqrt(2), 1.1, 1.4, GH - 0.2, pin=4.2, pinw=0.75)
K.band('terrace', offset_outline(GARTH, 0.05), GH - 0.5, GH + 0.12, CX1 - GX1 - 0.1)
K.band('terrace', offset_outline(GARTH, 1.4), GH + 0.1, GH + 0.36, 3.2)
face(CX0, CY1, CX0, CY0, -0.8, GH, [(CY1 - (CY0 + 5.75 * (k + 0.5)), 2.6, 1.8, 4.4, 'pointed') for k in range(8)])
for k in range(8):
    window(CX0, CY1, CX0, CY0, CY1 - (CY0 + 5.75 * (k + 0.5)), 2.6, 1.8, 4.4, lights=2, t=0.2)
for k in range(1, 8):
    buttress(CX0, CY0 + 5.75 * k, -1.0, 0.0, 0.9, 1.1, GH - 0.3, pin=3.6, pinw=0.6)
face(CX1 - T, CY1, CX0 + T, CY1, -0.8, GH + 0.004)
K.box('wall', CX1 - 0.6, CY0, CX1 - 0.02, CY1, -0.8, GH - 0.1)
K.plinth('trim', [(CX0, CY0 + 0.35), (CX1, CY0 + 0.35), (CX1, CY1), (CX0, CY1)], h=1.0, out=0.25)
crest(CX0, CY1, CX0, CY0, GH, h=1.5, cell=1.15)
crest(CX1, CY1, CX0, CY1, GH, h=1.5, cell=1.15)

LVH = 10.2                                                 # the lavabo, its fountain under tracery arches
LX0, LY0 = GX0, GY1 - LV
face(LX0, LY0, LX0 + LV - T, LY0, -0.8, LVH, [(1.85, 0.7, 2.5, 6.4, 'pointed'), (4.9, 0.7, 2.5, 6.4, 'pointed')])
face(LX0 + LV, LY0, LX0 + LV, GY1, -0.8, LVH + 0.004, [(2.0, 0.7, 2.5, 6.4, 'pointed'), (5.5, 0.7, 2.5, 6.4, 'pointed')])
for u in (1.85, 4.9):
    window(LX0, LY0, LX0 + LV - T, LY0, u, 0.7, 2.5, 6.4, lights=3, glass=None, sill=False, t=0.22, hood='ogee', ogee=0.35)
for u in (2.0, 5.5):
    window(LX0 + LV, LY0, LX0 + LV, GY1, u, 0.7, 2.5, 6.4, lights=3, glass=None, sill=False, t=0.22, hood='ogee', ogee=0.35)
face(LX0 + LV - T, GY1, LX0, GY1, GH - 0.5, LVH)
face(LX0, GY1, LX0, LY0 + T, GH - 0.5, LVH + 0.004)
LVO = [(LX0, LY0), (LX0 + LV, LY0), (LX0 + LV, GY1), (LX0, GY1)]
terrace(LVO, LVH, steps=2, step_in=1.2)
crest_loop(LVO, LVH, h=1.5, cell=1.1)
for (x, y), v in zip(LVO, (225, 315, 45, 135)):
    buttress(x, y, math.cos(math.radians(v)), math.sin(math.radians(v)), 0.8, 1.0, LVH - 0.4, pin=4.6, pinw=0.7,
             z0=-0.8 if v in (225, 315) else GH - 0.2)
FCX, FCY = LX0 + LV / 2, LY0 + LV / 2
K.band('trim', oct_pts(FCX, FCY, 2.2, n=16), -0.1, 0.85, 0.28)
K.solid('water', oct_pts(FCX, FCY, 2.21, n=16), -0.1, 0.62)
K.solid('trim', oct_pts(FCX, FCY, 0.32), 0.55, 1.95)
K.band('trim', oct_pts(FCX, FCY, 1.05, n=16), 1.75, 2.15, 0.16)
K.solid('water', oct_pts(FCX, FCY, 1.06, n=16), 1.7, 2.02)
K.blob('trim', FCX, FCY, 2.55, 0.32, 1.4)
K.blob('trim', FCX, FCY, 3.0, 0.14, 1.6)

for cx_, cy_ in (((GX0 + GX1) / 2 - 8.5, (GY0 + GY1) / 2 - 8.5), ((GX0 + GX1) / 2 + 8.5, (GY0 + GY1) / 2 - 8.5),
                 ((GX0 + GX1) / 2 + 8.5, (GY0 + GY1) / 2 + 8.5)):    # clipped shrubs in the garth's lawns
    for dx, dy, r in ((-1.6, 0.4, 1.25), (1.2, -0.9, 1.05), (0.3, 1.5, 0.95)):
        K.blob('hedge', cx_ + dx, cy_ + dy, 0.75 * r, r, 0.85)

# ------------------------------------------------------------------ the chapter house
CHH = 15.0
face(HX0, HY1, HX0, HY0, GH - 0.5, CHH, [(HY1 - HY0 - 5.2, 9.2, 2.2, 4.6, 'pointed'), (5.2, 9.2, 2.2, 4.6, 'pointed')])
for u in (HY1 - HY0 - 5.2, 5.2):
    window(HX0, HY1, HX0, HY0, u, 9.2, 2.2, 4.6, lights=2, t=0.2)
K.box('wall', HX0 + T + 0.05, HY0, HX1, HY1, -0.8, CHH)
K.box('wall', HX0, HY0, HX0 + T + 0.05, HY1, -0.8, GH - 0.5)
HO = [(HX0, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1)]
terrace(HO, CHH, steps=3)
crest_loop(HO, CHH, skip=(0,), h=1.6)
for x, y, v in ((HX0, HY1, 135), (HX1, HY1, 45), (HX1, HY0 + 0.6, 0)):
    buttress(x, y, math.cos(math.radians(v)), math.sin(math.radians(v)), 1.0, 1.3, CHH - 0.4, pin=5.5, pinw=0.85,
             z0=GH - 0.2 if x == HX0 else -0.8)

# ------------------------------------------------------------------ the cloister of Afonso V, plainer, two storeys, tiled
AH1, AH2 = 10.4, 8.0
for F in ((AGX1, AGY0, AGX0, AGY0), (AGX0, AGY1, AGX1, AGY1), (AGX0, AGY0, AGX0, AGY1), (AGX1, AGY1, AGX1, AGY0)):
    L, nx, ny = along(*F)
    n = 5
    bw = L / n
    ops = []
    for k in range(n):
        ops += [((k + 0.5) * bw, 0.0, 2.4, 3.6, 'round'), ((k + 0.5) * bw, 5.0, 1.6, 1.7, 'rect')]
    face(*F, -0.8, AH2 + 0.004 * (abs(nx) > 0.5), ops, role='wall2')
    for k in range(n):
        px, py = at(F[0], F[1], nx, ny, (k + 0.5) * bw)
        arch_open(px, py, 0.0, 2.4, 3.6, nx, ny, orders=1, t=0.22, shape='round')
        rel('trim', px, py, nx, ny, -0.1, 0.2, band(2.0, 2.1, 1.6, 1.7, 'rect'), 5.0)
        rel('trim', px, py, nx, ny, -0.1, 0.32, quad(-1.15, 4.66, 1.15, 5.02))
    K.string_course('trim', [F[:2], F[2:], (F[2] - nx * 0.05, F[3] - ny * 0.05), (F[0] - nx * 0.05, F[1] - ny * 0.05)], 4.6, out=0.2, h=0.3)
for F in ((HX1, AY0, AX1 - T, AY0), (AX1, AY0, AX1, AY1), (AX1 - T, AY1, AX0, AY1)):
    L, nx, ny = along(*F)
    ops = [(u, 5.6, 1.4, 2.6, 'pointed') for u in [k * 4.0 + 2.6 for k in range(int((L - 1.5) / 4.0))]]
    face(*F, -0.8, AH1, ops, role='wall2')
    for u, foot, w, h, _ in ops:
        window(*F, u, foot, w, h, lights=2, t=0.16, frame=0.2, sill=True)
K.box('wall2', AX0, CY1 + 0.02, AX0 + T, AY1 - T, -0.8, AH1)
K.plinth('trim', [(AX0, AY0), (AX1, AY0), (AX1, AY1), (AX0, AY1)], h=1.0, out=0.25)
for sgn, (e, o) in ((1, (AGY0 + 0.5, AY0 - 0.3)), (-1, (AGY1 - 0.5, AY1 + 0.3))):
    K.prism_x('tile', AX0 + 0.02, AX1 + 0.3, coursed_lean(e, AH2 + 0.15, o, AH1 + 0.35, 9, 0.07, t=0.35))
for e, o in ((AGX0 + 0.5, AX0 + 0.1), (AGX1 - 0.5, AX1 + 0.3)):
    K.prism_y('tile', AGY0 - 0.6, AGY1 + 0.6, coursed_lean(e, AH2 + 0.15, o, AH1 + 0.35, 9, 0.07, t=0.35))

# ------------------------------------------------------------------ the statue of Nuno Álvares Pereira on his plinth
SA_ = math.radians(-82.0)
K.turned_box('terrace', SX, SY, 7.4, 5.6, -0.2, 0.35, SA_)
K.turned_box('terrace', SX, SY, 6.6, 4.8, 0.35, 0.7, SA_)
K.turned_box('trim', SX, SY, 5.6, 3.8, 0.7, 1.5, SA_)
K.turned_box('wall', SX, SY, 4.8, 3.0, 1.5, 5.2, SA_)
K.turned_box('trim', SX, SY, 5.3, 3.5, 5.2, 5.55, SA_)
K.turned_box('trim', SX, SY, 5.0, 3.2, 5.55, 5.85, SA_)
for i, (x0, y0) in enumerate(rbox(SX, SY, 4.8, 3.0, SA_)):
    (x1, y1) = rbox(SX, SY, 4.8, 3.0, SA_)[(i + 1) % 4]
    L, nx, ny = along(x0, y0, x1, y1)
    rel('trim', x0, y0, nx, ny, -0.1, 0.14, band(L - 0.7, 3.1, L - 1.0, 2.95, 'rect'), 1.85, L / 2)
BRONZE = material('btBronze', '#4b4a3c', 0.45, vary='#5d6a52', vary_scale=30, metallic=0.7)
rider = import_model('equestrian-napoleon', 'riderSource')
stand_sourced(rider, cut=0.02, turn=8.0, height=6.6 * S, z=0.0, mat=BRONZE, report=False)
rider.matrix_world = Matrix.Translation(PL.p(SX, SY, 5.85))

K.build(ROLES, 'bt')

SPOTS = [(XW - 6.5, -1.2), (XW - 8.0, 1.6), (XW - 11.0, -3.5), (XW - 9.5, 5.5), (XW - 14.0, 0.8), (XW - 5.2, 8.5), (XW - 16.0, -7.0),
         (XW - 12.0, -10.5), (XW - 7.0, -14.5), (SX + 6.0, SY + 4.0), (SX - 5.5, SY + 3.2), (SX + 4.5, SY - 5.5), (SX - 2.0, SY - 7.4),
         (SX + 10.5, SY - 1.5), (-15.0, -17.0), (-8.0, -21.5), (0.0, -18.0), (6.0, -24.0), (-12.0, -30.0), (18.0, -23.0), (28.0, -19.0),
         (36.0, -14.0), (-20.0, -40.0), (-40.0, -44.0), (-58.0, -20.0), (-60.0, 14.0), (-52.0, 30.0), (-45.0, 42.0), (8.0, -36.0)]
K.people(SPOTS, PL.people_scale(1.5), seed=11)

TR = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - CB:
    if ob.parent is None:
        ob.matrix_world = TR @ ob.matrix_world


def avoid(x, y, r):
    px, py = to_plan(x, y)
    rr = r / S
    return (kind(px, py) != 'grass' or in_foot(px, py, rr + 3.0)
            or any(kind(px + rr * math.cos(a), py + rr * math.sin(a)) != 'grass' for a in (0.0, 1.57, 3.14, 4.71)))


for k, area in enumerate(([(46.0, -10.0), (95.0, -10.0), (95.0, -85.0), (5.0, -85.0), (22.0, -41.0), (46.0, -29.0)],
                          [(44.0, 21.0), (95.0, 21.0), (95.0, 85.0), (44.0, 85.0)],
                          [(-38.0, 63.0), (44.0, 63.0), (44.0, 90.0), (-38.0, 90.0)])):
    wood(land, [to_tile(*p) for p in area], kind='broadleaf', size=0.055, density=1.2, cap=(48, 30, 30)[k], seed=31 + k, edge=0.3, gaps=0.2,
         avoid=avoid)

render('batalha')
