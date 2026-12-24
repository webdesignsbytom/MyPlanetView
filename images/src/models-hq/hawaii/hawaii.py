# ʻIolani Palace, Honolulu, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres with north
# up and seen from the south-west: the royal palace of 1882 in its American Florentine dress, its walls of sand
# coloured stucco scored like stone over a rusticated basement. Four square corner towers and the taller central
# tower at front and back, each with quoins up its corners, string courses, tall arched windows in moulded
# surrounds with keystones, sills on brackets and cornice or pediment hoods, paired arched windows in their top
# stage, a bracketed cornice and a concave slate roof with lead hips, an iron cresting and a finial; the central
# tower's arched doorway between pilasters under its pediment, the balcony over it, the royal crest, the flagpole on
# its roof. Between the towers the two-storey verandas (lanai) on four sides: turned Corinthian columns on both
# floors, the balustrades between them, the entablatures, the French windows behind; the balustraded parapet over
# all and the low slate roof behind it. The grand flight of steps to the front door with its cheek walls and lamps.
# The grounds: the lawn, the walk from the gate, the iron fence on its coping between stucco piers with the great
# gate between lamp piers, its leaves standing open; the octagonal Coronation Pavilion on its platform, eight
# columns under a copper dome and lantern; the great banyan with its aerial roots, royal palms, groups of shade
# trees behind; visitors.
# Run: blender -b --factory-startup -P hawaii.py -- hawaii-1024.png 1024 hawaii.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import scenery
from hq import window_outline

setup(base=False)
PL = Plan(0.033, origin=(0.0, 1.0))
S = PL.S
rng = random.Random(1882)
UID = [0]


def nm(prefix):
    UID[0] += 1
    return f'{prefix}{UID[0]}'


# ------------------------------------------------------------------ the plan, in metres (x east, y north, King Street to the south)
ZB, Z2, ZC = 2.6, 7.9, 13.2                         # the main floor, the upper floor, the main cornice's top
ZT, ZCT = 18.0, 20.6                                 # the corner towers' and the central towers' walls
TW = 4.0                                             # a corner tower's half width
CORNERS = [(-17.5, -5.0), (17.5, -5.0), (-17.5, 17.0), (17.5, 17.0)]
FRONT_T = (-5.0, -10.5, 5.0, -0.5)                   # the central towers
BACK_T = (-5.0, 12.5, 5.0, 22.5)
FY = -30.0                                           # the fence along King Street
GATE = 2.6                                           # half the gateway
STEP_Y = -12.0                                       # the landing's front; the flight runs down south from it
NSTEP, RUN = 13, 0.46
PV = (-26.0, -15.5)                                  # the Coronation Pavilion
BANYAN = (-31.5, 17.5)
WALKS = [((0.0, FY - 3.0), (0.0, STEP_Y - NSTEP * RUN), 2.9), ((0.0, -21.5), PV, 1.1), ((0.0, -20.0), (20.0, -20.0), 1.1)]


def seg_d(x, y, a, b):
    (ax, ay), (bx, by) = a, b
    vx, vy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy)))
    return math.hypot(x - ax - vx * t, y - ay - vy * t)


def on_walk(x, y, m=0.0):
    if any(seg_d(x, y, a, b) < w + m for a, b, w in WALKS):
        return True
    rp = math.hypot(x - PV[0], y - PV[1])
    return 4.4 - m < rp < 6.4 + m or (-22.0 - m < x < 22.0 + m and -11.6 - m < y < -9.3 + m)


def roll(x, y):
    """The lawn all but level, a faint roll in it out by the rim, down to the base's top at the edge."""
    r = math.hypot(x, y)
    return 0.004 * scenery._nz(x * 2.0, y * 2.0, 3.1) * sst(0.95, 1.2, r) * (1.0 - sst(1.3, 1.45, r))


class Site:
    """The walks' paving and the path round the pavilion, stopping short of the rim; the rest is lawn."""
    order = 0

    def __init__(self, land_):
        self.walk = land_.mat(ashlar('hiWalk', '#d9d1c1', '#b3ab9b', '#d1c9b8', 0.9, 0.9, S))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > scenery.RIM_IN:
            return None
        xm, ym = x / S + PL.ox, y / S + PL.oy
        if on_walk(xm, ym) and PL.r(xm, ym) < PL.reach - 5.0 + 0.8 * scenery._nz(x * 4.0, y * 4.0, 2.2):
            return self.walk
        return None

    def clear(self, x, y, r):
        return True

    def dress(self):
        """Nothing to lay: the paving is its colour."""


land = Land(base=roll, grass=('#6f9a43', '#79a34a'))
land.add(Site(land))
land.build(rings=320, segs=1000)
K = Kit(PL)

# ------------------------------------------------------------------ materials
WALL = cavity(ashlar('hiWall', '#d2c19c', '#bba985', '#cbb994', 1.5, 0.62, S), 0.02, 0.55)
MATS = {
    'wall': WALL,
    'trim': cavity(material('hiTrim', '#f3eee2', 0.65, vary='#ebe5d6', vary_scale=1.0 / (1.0 * S), bump=0.08, bump_scale=1.0 / (0.05 * S)), 0.02, 0.5),
    'slate': cavity(banded(material('hiSlate', '#4a5058', 0.55, vary='#424850', vary_scale=1.0 / (1.0 * S), bump=0.2, bump_scale=1.0 / (0.12 * S)),
                           'Z', 1.0 / (0.3 * S), strength=0.4), 0.02, 0.5),
    'lead': material('hiLead', '#5d656c', 0.45, metallic=0.3),
    'iron': material('hiIron', '#26282b', 0.45, metallic=0.6),
    'gilt': material('hiGilt', '#c9a446', 0.3, metallic=0.85),
    'glass': material('hiGlass', '#2c3640', 0.22),
    'door': material('hiDoor', '#6a3f24', 0.55, vary='#5c361e', vary_scale=1.0 / (0.3 * S)),
    'shade': material('hiShade', '#2a2621', 0.95),
    'deck': material('hiDeck', '#a3967f', 0.8, vary='#968a74', vary_scale=1.0 / (0.8 * S)),
    'copper': cavity(banded(material('hiCopper', '#6a978a', 0.5, vary='#5f8a7d', vary_scale=1.0 / (1.0 * S), metallic=0.2), 'Z', 1.0 / (0.35 * S), strength=0.25), 0.02, 0.5),
    'step': cavity(material('hiStep', '#d6cdbb', 0.8, vary='#cbc2af', vary_scale=1.0 / (1.0 * S)), 0.015, 0.55),
    'lampGlass': material('hiLampGlass', '#f5edcf', 0.3),
    'bark': material('hiBark', '#8b8174', 0.9, vary='#7c7266', vary_scale=1.0 / (0.6 * S), bump=0.4, bump_scale=1.0 / (0.1 * S)),
    'palmTrunk': material('hiPalmTrunk', '#aaa395', 0.85, vary='#9d968a', vary_scale=1.0 / (0.4 * S)),
    'shaft': material('hiShaft', '#6f9440', 0.6),
    'frond': material('hiFrond', '#4f8034', 0.75, vary='#467530', vary_scale=1.0 / (0.6 * S)),
    'frond2': material('hiFrond2', '#5f903c', 0.75, vary='#558536', vary_scale=1.0 / (0.6 * S)),
    'banyan': material('hiBanyan', '#3f6d2e', 0.85, vary='#365f28', vary_scale=1.0 / (2.0 * S), bump=0.4, bump_scale=1.0 / (0.2 * S)),
    'banyan2': material('hiBanyan2', '#4a7b35', 0.85, vary='#416d2f', vary_scale=1.0 / (2.0 * S), bump=0.4, bump_scale=1.0 / (0.2 * S)),
}


def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def lathe_bm(role, x, y, z, prof, segs=10):
    """A turned solid (a column, a baluster, a finial) into a role's mesh: (radius, height) pairs from the foot up."""
    bm = K.bm(role)
    rings = []
    for r, h in prof:
        if r < 1e-4:
            rings.append([bm.verts.new(PL.p(x, y, z + h))])
        else:
            rings.append([bm.verts.new(PL.p(x + r * math.cos(2 * math.pi * k / segs), y + r * math.sin(2 * math.pi * k / segs), z + h)) for k in range(segs)])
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


def rod(role, a, b, t):
    """A square bar t thick from a to b, (x, y, z) in metres."""
    ax, ay, az = a
    bx, by, bz = b
    d = Vector((bx - ax, by - ay, bz - az)).normalized()
    u = d.cross(Vector((0.0, 0.0, 1.0)) if abs(d.z) < 0.9 else Vector((1.0, 0.0, 0.0))).normalized() * (t / 2)
    v = d.cross(u).normalized() * (t / 2)
    bm = K.bm(role)
    ring = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    r0 = [bm.verts.new(PL.p(ax + u.x * i + v.x * j, ay + u.y * i + v.y * j, az + u.z * i + v.z * j)) for i, j in ring]
    r1 = [bm.verts.new(PL.p(bx + u.x * i + v.x * j, by + u.y * i + v.y * j, bz + u.z * i + v.z * j)) for i, j in ring]
    add_prism(bm, r0, r1)


COLUMN = [(0.44, 0.0), (0.44, 0.2), (0.38, 0.26), (0.38, 0.34), (0.32, 0.42), (0.3, 1.0)]


def column(x, y, z, h, role='trim'):
    """A turned Corinthian column: its square-ish base, a tapering shaft with a necking, the bell of its capital
    flaring to the abacus."""
    prof = COLUMN + [(0.27, h - 0.95), (0.31, h - 0.9), (0.31, h - 0.82), (0.29, h - 0.78), (0.36, h - 0.5), (0.46, h - 0.22), (0.5, h - 0.2), (0.5, h)]
    lathe_bm(role, x, y, z, prof, segs=12)


def baluster(x, y, z, h):
    lathe_bm('trim', x, y, z, [(0.11, 0.0), (0.11, 0.08), (0.07, 0.14), (0.14, h * 0.38), (0.12, h * 0.55), (0.06, h * 0.78), (0.09, h * 0.86), (0.09, h)], segs=8)


def balustrade(a, b, z, h=1.05, pitch=0.3, posts=True):
    """A balustrade from a to b on the line: its plinth, turned balusters, the rail on top and posts at the ends."""
    (ax, ay), (bx, by) = a, b
    ln = math.hypot(bx - ax, by - ay)
    ang = math.atan2(by - ay, bx - ax)
    K.turned_box('trim', (ax + bx) / 2, (ay + by) / 2, ln, 0.42, z, z + 0.16, ang)
    K.turned_box('trim', (ax + bx) / 2, (ay + by) / 2, ln + 0.1, 0.4, z + h - 0.18, z + h, ang)
    K.turned_box('trim', (ax + bx) / 2, (ay + by) / 2, ln + 0.1, 0.3, z + h - 0.24, z + h - 0.18, ang)
    n = max(1, int(ln / pitch))
    for k in range(n):
        t = (k + 0.5) / n
        baluster(ax + (bx - ax) * t, ay + (by - ay) * t, z + 0.16, h - 0.4)
    if posts:
        for px, py in (a, b):
            K.turned_box('trim', px, py, 0.5, 0.5, z, z + h + 0.12, ang)


# ------------------------------------------------------------------ windows and doors, all standing proud or set back
def pwin(x, y, nx, ny, z, w, h, hood='cornice', door=False, m=0.3):
    """A tall arched window (or a door) in its moulded surround standing 0.32 m proud, the glass (or the koa door)
    set deep inside it with its glazing bars, a sill on brackets, a keystone, and over it a cornice or a segmental
    pediment on consoles."""
    K.relief('trim', x, y, nx, ny, -0.1, 0.32, [(a, z + b) for a, b in K.arch_band(w + 2 * m, h + m, w, h, 'round')])
    K.opening('door' if door else 'glass', x, y, z, w, h, nx, ny, 'round', 0.1)
    if door:
        for zz0, zz1 in ((z + 0.3, z + h * 0.42), (z + h * 0.5, z + h - w / 2 - 0.15)):
            for u0, u1 in ((-w / 2 + 0.12, -0.08), (0.08, w / 2 - 0.12)):
                K.relief('door', x, y, nx, ny, -0.05, 0.13, quad(u0, zz0, u1, zz1))
        K.relief('glass', x, y, nx, ny, -0.05, 0.08, [(0.9 * u, z + h - w / 2 + 0.9 * (v - h + w / 2)) for u, v in window_outline(w, h, 'round')[2:]])
    else:
        K.relief('trim', x, y, nx, ny, -0.05, 0.14, quad(-0.05, z, 0.05, z + h - 0.05))
        for zz in (z + h * 0.32, z + h * 0.62):
            K.relief('trim', x, y, nx, ny, -0.05, 0.14, quad(-w / 2, zz - 0.05, w / 2, zz + 0.05))
        hw = w / 2 + m + 0.12
        K.relief('trim', x, y, nx, ny, -0.1, 0.48, quad(-hw, z - 0.24, hw, z + 0.02))
        for s in (-1, 1):
            K.side_prism('trim', x - ny * s * (hw - 0.2), y + nx * s * (hw - 0.2), nx, ny, 0.18, [(-0.1, z - 0.62), (0.12, z - 0.62), (0.4, z - 0.24), (-0.1, z - 0.24)])
    top = z + h + m
    K.relief('trim', x, y, nx, ny, -0.1, 0.42, [(-0.24, top - m - 0.05), (0.24, top - m - 0.05), (0.32, top + 0.08), (-0.32, top + 0.08)])
    hw = w / 2 + m + 0.2
    if hood == 'pediment':
        K.relief('trim', x, y, nx, ny, -0.1, 0.46, quad(-hw - 0.1, top + 0.1, hw + 0.1, top + 0.3))
        outer = [(hw * math.cos(math.pi * k / 10), top + 0.3 + 0.8 * math.sin(math.pi * k / 10)) for k in range(11)]
        inner = [((hw - 0.22) * math.cos(math.pi * k / 10), top + 0.3 + 0.58 * math.sin(math.pi * k / 10)) for k in range(11)]
        K.relief('trim', x, y, nx, ny, -0.1, 0.54, outer + inner[::-1])
        K.relief('wall', x, y, nx, ny, -0.1, 0.3, inner)
    elif hood == 'cornice':
        K.relief('trim', x, y, nx, ny, -0.1, 0.4, quad(-hw + 0.1, top + 0.08, hw - 0.1, top + 0.3))
        K.relief('trim', x, y, nx, ny, -0.1, 0.56, quad(-hw, top + 0.3, hw, top + 0.48))
    if hood:
        for s in (-1, 1):
            K.side_prism('trim', x - ny * s * (hw - 0.15), y + nx * s * (hw - 0.15), nx, ny, 0.2, [(-0.1, top - 0.55), (0.26, top - 0.55), (0.4, top + 0.1), (-0.1, top + 0.1)])


def twin(x, y, nx, ny, z):
    """The paired arched windows of a tower's top stage: their surrounds, the pier between, the sill."""
    for s in (-0.65, 0.65):
        pwin(x - ny * s, y + nx * s, nx, ny, z, 0.78, 2.1, hood=None, m=0.2)
    K.relief('trim', x, y, nx, ny, -0.1, 0.48, quad(-1.5, z - 0.22, 1.5, z + 0.02))


def quoins(cx, cy, hw, z0, z1, faces):
    """Quoins up a tower's corners, long and short blocks in turn, standing 0.18 m proud on both faces."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            if (sx, 0) not in faces and (0, sy) not in faces:
                continue
            px, py = cx + sx * hw, cy + sy * hw
            k, z = 0, z0
            while z < z1 - 0.3:
                a, b = (1.05, 0.55) if k % 2 else (0.55, 1.05)
                K.box('trim', px - sx * a, py - sy * b, px + sx * 0.18, py + sy * 0.18, z + 0.04, z + 0.56)
                z += 0.62
                k += 1


def modillions(x, y, nx, ny, half, z):
    """Brackets under a cornice along a face, `half` either side of (x, y), their tops at z."""
    n = int(2 * half / 0.75)
    for k in range(n + 1):
        u = -half + 2 * half * k / n
        K.side_prism('trim', x - ny * u, y + nx * u, nx, ny, 0.16, [(-0.1, z - 0.45), (0.22, z - 0.45), (0.5, z - 0.1), (0.5, z), (-0.1, z)])


def tower_roof(cx, cy, hw, z, rise, top_hw, crest=1.0, finial=True):
    """A concave slate roof over a square tower: its flared eaves, lead rolls up the hips, the flat at the top
    ringed with an iron cresting of posts, rail and spikes, and a finial."""
    bm = K.bm('slate')
    rings, prof = [], []
    for i in range(9):
        t = i / 8
        h = top_hw + (hw - top_hw) * (1.0 - t) ** 1.8
        prof.append((h, z + rise * t))
        rings.append([bm.verts.new(PL.p(cx + sx * h, cy + sy * h, z + rise * t)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(4):
            k = (j + 1) % 4
            bm.faces.new((r0[j], r0[k], r1[k], r1[j]))
    bm.faces.new(rings[-1])
    bm.faces.new(list(reversed(rings[0])))
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        for (h0, z0), (h1, z1) in zip(prof, prof[1:]):
            rod('lead', (cx + sx * (h0 + 0.05), cy + sy * (h0 + 0.05), z0 + 0.05), (cx + sx * (h1 + 0.05), cy + sy * (h1 + 0.05), z1 + 0.05), 0.2)
    zt = z + rise
    K.box('lead', cx - top_hw - 0.1, cy - top_hw - 0.1, cx + top_hw + 0.1, cy + top_hw + 0.1, zt - 0.05, zt + 0.15)
    ring = [(cx - top_hw, cy - top_hw), (cx + top_hw, cy - top_hw), (cx + top_hw, cy + top_hw), (cx - top_hw, cy + top_hw)]
    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
        n = max(2, int(math.hypot(bx - ax, by - ay) / 0.28))
        for k in range(n):
            px, py = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
            hh = crest * (1.0 if k % 2 else 0.7)
            K.box('iron', px - 0.03, py - 0.03, px + 0.03, py + 0.03, zt + 0.15, zt + 0.15 + hh)
            lathe_bm('iron', px, py, zt + 0.15 + hh, [(0.08, 0.0), (0.0, 0.22)], segs=4)
        rod('iron', (ax, ay, zt + 0.15 + crest * 0.55), (bx, by, zt + 0.15 + crest * 0.55), 0.06)
    for px, py in ring:
        lathe_bm('iron', px, py, zt + 0.15, [(0.1, 0.0), (0.1, crest + 0.3), (0.2, crest + 0.4), (0.0, crest + 0.9)], segs=6)
    if finial:
        lathe_bm('iron', cx, cy, zt + 0.15, [(0.16, 0.0), (0.12, 0.9), (0.24, 1.1), (0.08, 1.4), (0.0, 1.9)], segs=8)


def rusticate(outline, z0, z1, out=0.22):
    """The basement's rustication: deep bands with grooves between them, round an outline."""
    z = z0
    while z < z1 - 0.2:
        K.band('wall', outline, z, min(z1, z + 0.52), out)
        z += 0.62


def cellar(x, y, nx, ny):
    """A basement window: its arched surround standing proud of the rustication, the dark light set in it."""
    K.relief('trim', x, y, nx, ny, -0.1, 0.44, [(a, 0.4 + b) for a, b in K.arch_band(1.5, 1.3, 1.0, 1.05, 'round')])
    K.relief('shade', x, y, nx, ny, -0.1, 0.3, [(a, 0.4 + b) for a, b in window_outline(1.0, 1.05, 'round')])
    K.relief('trim', x, y, nx, ny, -0.1, 0.5, [(-0.16, 1.43), (0.16, 1.43), (0.22, 1.72), (-0.22, 1.72)])


# ------------------------------------------------------------------ the towers
def tower(cx, cy, hw, ztop, faces, kind):
    """A tower: its walls with rustication, string courses, quoins and cornice, its windows on each outward face,
    the roof over it."""
    ol = rect(cx - hw, cy - hw, cx + hw, cy + hw) if kind == 'corner' else None
    if kind != 'corner':
        x0, y0, x1, y1 = cx
        ol = rect(x0, y0, x1, y1)
    xs, ys = [p[0] for p in ol], [p[1] for p in ol]
    mx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    hx, hy = (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2
    K.box('wall', min(xs), min(ys), max(xs), max(ys), -0.3, ztop)
    rusticate(ol, -0.2, ZB - 0.05, 0.24)
    for z in (ZB + 0.06, Z2 + 0.06):
        K.string_course('trim', ol, z, out=0.34, h=0.34)
    K.band('trim', ol, ZC - 0.6, ZC + 0.08, 0.5)
    K.band('trim', ol, ZC - 0.9, ZC - 0.6, 0.26)
    K.cornice('trim', ol, ztop + 0.06, out=0.95, h=1.1)
    K.band('trim', ol, ztop - 1.5, ztop - 1.04, 0.2)
    if kind == 'corner':
        quoins(mx, my, hx, ZB + 0.2, ztop - 1.6, faces)
    for fx, fy in faces:
        px, py = mx + fx * hx, my + fy * hy
        half = hy if fx else hx
        modillions(px, py, fx, fy, half - 0.3, ztop - 1.05)
        if kind == 'corner':
            cellar(px, py, fx, fy)
            pwin(px, py, fx, fy, ZB + 0.6, 1.5, 3.0, hood='pediment')
            pwin(px, py, fx, fy, Z2 + 0.55, 1.4, 2.8, hood='cornice')
            twin(px, py, fx, fy, ZC + 0.85)
        elif fy:
            front = fy < 0
            if front:
                for s in (-1, 1):                                                         # the pilasters of the doorway
                    K.relief('trim', px + s * 2.6, py, fx, fy, -0.1, 0.5, quad(-0.4, ZB, 0.4, Z2 - 0.4))
                    K.relief('trim', px + s * 2.6, py, fx, fy, -0.1, 0.65, quad(-0.55, Z2 - 0.9, 0.55, Z2 - 0.4))
                K.relief('trim', px, py, fx, fy, -0.1, 0.62, quad(-3.3, Z2 - 0.42, 3.3, Z2 - 0.1))
                pwin(px, py, fx, fy, ZB + 0.15, 2.4, 4.3, hood=None, door=True, m=0.4)
                K.balcony(px, py, Z2 + 0.32, 3.6, fx, fy, depth=1.1, slab='trim', rail='iron')
                pwin(px, py, fx, fy, Z2 + 0.4, 1.7, 2.9, hood='cornice')
            else:
                pwin(px, py, fx, fy, ZB + 0.15, 2.0, 3.9, hood='cornice', door=True)
                pwin(px, py, fx, fy, Z2 + 0.55, 1.6, 2.8, hood='cornice')
            pwin(px, py, fx, fy, ZC + 0.7, 1.8, 2.4, hood=None)
            K.relief('gilt', px, py, fx, fy, -0.1, 0.42, [(0.55 * math.cos(k * math.pi / 10), ztop - 2.25 + 0.62 * math.sin(k * math.pi / 10)) for k in range(20)])
            K.relief('gilt', px, py, fx, fy, -0.1, 0.52, [(0.3 * math.cos(k * math.pi / 10), ztop - 2.25 + 0.34 * math.sin(k * math.pi / 10)) for k in range(20)])
            for s in (-1, 1):
                K.relief('trim', px + s * (hx - 0.55), py, fx, fy, -0.1, 0.36, quad(-0.42, ZC + 0.1, 0.42, ztop - 1.6))
        else:
            pwin(px, py, fx, fy, ZC + 0.7, 1.4, 2.4, hood=None)
    if kind == 'corner':
        tower_roof(mx, my, hw + 0.75, ztop + 0.02, 4.6, 1.0)
    else:
        tower_roof(mx, my, hx + 0.75, ztop + 0.02, 6.0, 1.2, crest=1.2, finial=my > 0.0)


for (cx, cy), faces in zip(CORNERS, (((0, -1), (-1, 0)), ((0, -1), (1, 0)), ((0, 1), (-1, 0)), ((0, 1), (1, 0)))):
    tower(cx, cy, TW, ZT, faces, 'corner')
tower(FRONT_T, None, 0, ZCT, ((0, -1), (-1, 0), (1, 0)), 'central')
tower(BACK_T, None, 0, ZCT, ((0, 1), (-1, 0), (1, 0)), 'central')
cylinder('hiFlagpole', MATS['iron'], 0.09 * S, 6.8 * S, PL.p(0.0, -5.5, ZCT + 6.1), segs=8)
K.blob('gilt', 0.0, -5.5, ZCT + 13.0, 0.24)

# the core between the towers, under its low slate roof behind the parapet
K.box('wall', -17.5, -5.0, 17.5, 17.0, -0.3, ZC - 0.1)
K.box('lead', -17.3, -4.8, 17.3, 16.8, ZC - 0.2, ZC + 0.04)
K.hip('slate', -15.5, -3.0, 15.5, 15.0, ZC, 2.6, over=0.0)


# ------------------------------------------------------------------ the verandas (lanai) between the towers, on both floors
def veranda(a, b, n, cols):
    """A two-storey veranda along the front line from a to b, its outward normal n, the wall 4 m behind: the
    rusticated basement under its deck, columns on both floors with balustrades between, the entablatures, the
    French windows in the wall behind, the parapet over it."""
    (ax, ay), (bx, by) = a, b
    nx, ny = n
    ln = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / ln, (by - ay) / ln
    dep = 4.0
    back = [(ax - nx * dep, ay - ny * dep), (bx - nx * dep, by - ny * dep)]
    K.solid('wall', [(ax, ay), (bx, by), back[1], back[0]], -0.3, ZB - 0.15)
    mx, my = (ax + bx) / 2, (ay + by) / 2
    z = -0.2
    while z < ZB - 0.3:
        K.relief('wall', mx, my, nx, ny, -0.1, 0.24, quad(-ln / 2, z, ln / 2, min(ZB - 0.2, z + 0.52)))
        z += 0.62
    for k in range(cols - 1):
        t = (k + 1) / cols
        cellar(ax + (bx - ax) * t, ay + (by - ay) * t, nx, ny)
    ext = [(ax + nx * 0.3, ay + ny * 0.3), (bx + nx * 0.3, by + ny * 0.3), back[1], back[0]]
    K.solid('deck', ext, ZB - 0.2, ZB + 0.12)
    K.relief('trim', mx, my, nx, ny, 0.25, 0.42, quad(-ln / 2, ZB - 0.25, ln / 2, ZB + 0.12))
    for lvl, (z0, z1) in enumerate(((ZB + 0.12, Z2 - 1.0), (Z2 + 0.1, ZC - 1.1))):
        pts = []
        for k in range(cols):
            t = (k + 0.5) / cols
            px, py = ax + (bx - ax) * t - nx * 0.5, ay + (by - ay) * t - ny * 0.5
            column(px, py, z0, z1 - z0)
            pts.append((px, py))
        ends = [(ax + ux * 0.25 - nx * 0.5, ay + uy * 0.25 - ny * 0.5)] + pts + [(bx - ux * 0.25 - nx * 0.5, by - uy * 0.25 - ny * 0.5)]
        for (p0x, p0y), (p1x, p1y) in zip(ends, ends[1:]):
            d = math.hypot(p1x - p0x, p1y - p0y)
            if d > 1.2:
                balustrade((p0x + (p1x - p0x) * 0.45 / d, p0y + (p1y - p0y) * 0.45 / d), (p1x - (p1x - p0x) * 0.45 / d, p1y - (p1y - p0y) * 0.45 / d), z0, 1.0, posts=False)
        # the entablature over the columns: architrave, frieze, cornice, the deck or the roof behind it
        K.solid('lead' if lvl else 'deck', ext, z1, z1 + 1.1 if lvl == 0 else z1 + 0.9)
        K.relief('trim', mx, my, nx, ny, -0.1, 0.45, quad(-ln / 2, z1, ln / 2, z1 + 0.38))
        K.relief('trim', mx, my, nx, ny, -0.1, 0.36, quad(-ln / 2, z1 + 0.38, ln / 2, z1 + 0.78))
        K.relief('trim', mx, my, nx, ny, -0.1, 0.7, quad(-ln / 2, z1 + 0.78, ln / 2, z1 + 1.08 if lvl == 0 else z1 + 0.98))
        modillions(mx, my, nx, ny, ln / 2 - 0.3, z1 + 0.78)
        # the French windows in the wall behind, between the columns
        for k in range(cols - 1):
            t = (k + 1) / cols
            qx, qy = ax + (bx - ax) * t - nx * dep, ay + (by - ay) * t - ny * dep
            pwin(qx, qy, nx, ny, z0 + 0.1, 1.3, 3.2 if lvl == 0 else 2.9, hood='cornice', door=(lvl == 0 and k == (cols - 2) // 2))
    zt = ZC - 1.1 + 0.98
    balustrade((ax + nx * 0.05, ay + ny * 0.05), (bx + nx * 0.05, by + ny * 0.05), zt, 1.1, posts=True)


veranda((-13.5, -9.0), (-5.0, -9.0), (0.0, -1.0), 4)
veranda((5.0, -9.0), (13.5, -9.0), (0.0, -1.0), 4)
veranda((-13.5, 21.0), (-5.0, 21.0), (0.0, 1.0), 4)
veranda((5.0, 21.0), (13.5, 21.0), (0.0, 1.0), 4)
veranda((-21.5, -1.0), (-21.5, 13.0), (-1.0, 0.0), 6)
veranda((21.5, -1.0), (21.5, 13.0), (1.0, 0.0), 6)

# the grand flight of steps to the front door: its landing, cheek walls with their copings and lamps
K.box('wall', -3.6, STEP_Y, 3.6, -10.4, -0.3, ZB + 0.1)
K.box('step', -3.5, STEP_Y - 0.05, 3.5, -10.4, ZB + 0.1, ZB + 0.22)
for k in range(NSTEP):
    y1 = STEP_Y - k * RUN
    K.box('step', -3.3, y1 - RUN - 0.04, 3.3, y1, -0.3, ZB - k * ZB / NSTEP)
yb = STEP_Y - NSTEP * RUN
for s in (-1, 1):
    x0, x1 = s * 3.3, s * 4.2
    K.prism_x('wall', min(x0, x1), max(x0, x1), [(yb - 0.6, -0.3), (-10.4, -0.3), (-10.4, ZB + 1.1), (STEP_Y, ZB + 1.1), (yb, 1.1), (yb - 0.6, 1.1)])
    K.prism_x('trim', min(x0, x1) - 0.12, max(x0, x1) + 0.12, [(yb - 0.75, 1.1), (STEP_Y, ZB + 1.1), (-10.4, ZB + 1.1), (-10.4, ZB + 1.35), (STEP_Y, ZB + 1.35), (yb - 0.75, 1.35)])
    for py, pz in ((yb - 0.35, 0.0), (STEP_Y + 0.3, ZB)):
        K.box('trim', s * 3.75 - 0.5, py - 0.5, s * 3.75 + 0.5, py + 0.5, pz - 0.3, pz + 1.55)
        K.box('trim', s * 3.75 - 0.62, py - 0.62, s * 3.75 + 0.62, py + 0.62, pz + 1.55, pz + 1.75)
        cylinder(nm('hiLampPost'), MATS['iron'], 0.07 * S, 1.6 * S, PL.p(s * 3.75, py, pz + 1.75), segs=8)
        K.blob('lampGlass', s * 3.75, py, pz + 3.55, 0.32, 1.15)
        K.blob('iron', s * 3.75, py, pz + 3.98, 0.14)


# ------------------------------------------------------------------ the fence and the gate on King Street
def chord(y, margin):
    return math.sqrt(max(0.0, (PL.reach - margin) ** 2 - (y - PL.oy) ** 2))


FX = chord(FY, 5.0)
PIERS = [-FX] + [-GATE - 1.2 - 5.4 * k for k in range(1, 8) if -GATE - 1.2 - 5.4 * k > -FX + 2.0] + [-GATE - 1.2]
PIERS = sorted(set(round(p, 2) for p in PIERS + [-p for p in PIERS]))
for p0, p1 in zip(PIERS, PIERS[1:]):
    if p0 < 0.0 < p1:
        continue
    K.box('trim', p0, FY - 0.3, p1, FY + 0.3, -0.3, 0.55)
    K.box('trim', p0, FY - 0.38, p1, FY + 0.38, 0.55, 0.68)
    n = int((p1 - p0) / 0.2)
    for k in range(1, n):
        x = p0 + (p1 - p0) * k / n
        K.box('iron', x - 0.03, FY - 0.03, x + 0.03, FY + 0.03, 0.68, 2.0)
        lathe_bm('iron', x, FY, 2.0, [(0.07, 0.0), (0.0, 0.2)], segs=4)
    for zr in (0.9, 1.82):
        K.box('iron', p0, FY - 0.05, p1, FY + 0.05, zr, zr + 0.07)
for p in PIERS:
    big = abs(abs(p) - GATE - 1.2) < 0.1
    w = 0.75 if big else 0.42
    top = 3.3 if big else 2.4
    K.box('trim', p - w, FY - w, p + w, FY + w, -0.3, top)
    K.box('trim', p - w - 0.15, FY - w - 0.15, p + w + 0.15, FY + w + 0.15, top, top + 0.22)
    K.box('trim', p - w - 0.05, FY - w - 0.05, p + w + 0.05, FY + w + 0.05, -0.3, 0.5)
    if big:
        K.box('wall', p - w + 0.1, FY - w - 0.08, p + w - 0.1, FY + w + 0.08, 0.8, top - 0.5)
        cylinder(nm('hiGateLampPost'), MATS['iron'], 0.08 * S, 0.9 * S, PL.p(p, FY, top + 0.22), segs=8)
        K.box('lampGlass', p - 0.26, FY - 0.26, p + 0.26, FY + 0.26, top + 1.1, top + 1.8)
        lathe_bm('iron', p, FY, top + 1.8, [(0.42, 0.0), (0.3, 0.18), (0.0, 0.55)], segs=4)
        for sx in (-1, 1):
            for sy in (-1, 1):
                K.box('iron', p + sx * 0.26 - 0.03, FY + sy * 0.26 - 0.03, p + sx * 0.26 + 0.03, FY + sy * 0.26 + 0.03, top + 1.05, top + 1.82)
    else:
        lathe_bm('trim', p, FY, top + 0.22, [(0.28, 0.0), (0.3, 0.12), (0.16, 0.22), (0.3, 0.45), (0.22, 0.65), (0.0, 0.78)], segs=10)
for s in (-1, 1):                                                                          # the gate's leaves, swung open inward
    hx = s * (GATE + 0.45)
    for k in range(13):
        y = FY + 0.2 + 2.3 * k / 12
        top = 2.6 + 0.5 * math.sin(math.pi * k / 12)
        K.box('iron', hx - 0.035, y - 0.035, hx + 0.035, y + 0.035, 0.12, top)
        lathe_bm('iron', hx, y, top, [(0.07, 0.0), (0.0, 0.2)], segs=4)
    for zr in (0.4, 1.4, 2.35):
        K.box('iron', hx - 0.05, FY + 0.15, hx + 0.05, FY + 2.55, zr, zr + 0.08)
    K.box('iron', hx - 0.06, FY + 0.1, hx + 0.06, FY + 0.22, 0.1, 3.3)
    K.relief('gilt', hx, FY + 1.4, s * 1.0, 0.0, -0.08, 0.08, [(0.38 * math.cos(k * math.pi / 8), 1.85 + 0.38 * math.sin(k * math.pi / 8)) for k in range(16)])


# ------------------------------------------------------------------ the Coronation Pavilion
def octagon(cx, cy, r, rot=math.pi / 8):
    return [(cx + r * math.cos(rot + k * math.pi / 4), cy + r * math.sin(rot + k * math.pi / 4)) for k in range(8)]


px, py = PV
K.solid('wall', octagon(px, py, 4.4), -0.3, 1.2)
K.band('trim', octagon(px, py, 4.4), 1.0, 1.3, 0.3)
K.band('trim', octagon(px, py, 4.4), -0.3, 0.25, 0.22)
K.solid('deck', octagon(px, py, 4.5), 1.2, 1.32)
for k in range(4):                                                                         # its steps, to the walk on the east
    K.box('step', px + 4.0, py - 1.6, px + 4.6 + (k + 1) * 0.4, py + 1.6, -0.3, 0.96 - k * 0.24)
for k, (cx, cy) in enumerate(octagon(px, py, 3.85)):
    column(cx, cy, 1.32, 4.3)
    if k not in (7, 0):
        (ax, ay), (bx, by) = (cx, cy), octagon(px, py, 3.85)[(k + 1) % 8]
        d = math.hypot(bx - ax, by - ay)
        a0 = (ax + (bx - ax) * 0.5 / d, ay + (by - ay) * 0.5 / d)
        a1 = (bx - (bx - ax) * 0.5 / d, by - (by - ay) * 0.5 / d)
        K.turned_box('iron', (a0[0] + a1[0]) / 2, (a0[1] + a1[1]) / 2, d - 1.0, 0.06, 2.2, 2.28, math.atan2(by - ay, bx - ax))
        for j in range(1, int((d - 1.0) / 0.16)):
            t = j / int((d - 1.0) / 0.16)
            K.box('iron', a0[0] + (a1[0] - a0[0]) * t - 0.02, a0[1] + (a1[1] - a0[1]) * t - 0.02, a0[0] + (a1[0] - a0[0]) * t + 0.02,
                  a0[1] + (a1[1] - a0[1]) * t + 0.02, 1.32, 2.2)
ring_in = octagon(px, py, 3.45)
K.band('trim', ring_in, 5.62, 6.1, 0.85)
K.band('wall', ring_in, 6.1, 6.55, 0.75)
K.band('trim', ring_in, 6.55, 6.85, 1.15)
K.solid('trim', ring_in, 5.62, 6.85)
DOME = ((4.5, 0.0), (4.45, 0.35), (4.1, 1.2), (3.4, 2.1), (2.4, 2.8), (1.2, 3.2), (0.0, 3.3))
lathe('hiPavDome', MATS['copper'], [(r * S, z * S) for r, z in DOME], PL.p(px, py, 6.85), segs=40, smooth=True)
for k in range(8):
    a = math.pi / 8 + k * math.pi / 4
    for (r0, z0), (r1, z1) in zip(DOME[1:-2], DOME[2:-1]):
        rod('lead', (px + (r0 + 0.04) * math.cos(a), py + (r0 + 0.04) * math.sin(a), 6.85 + z0), (px + (r1 + 0.04) * math.cos(a), py + (r1 + 0.04) * math.sin(a), 6.85 + z1), 0.16)
K.solid('trim', octagon(px, py, 0.75), 6.85 + 3.0, 6.85 + 4.1)
for k in range(8):                                                                         # the lantern's openings
    a = k * math.pi / 4
    K.relief('shade', px + 0.69 * math.cos(a), py + 0.69 * math.sin(a), math.cos(a), math.sin(a), -0.05, 0.05, quad(-0.15, 6.85 + 3.3, 0.15, 6.85 + 3.85))
lathe_bm('copper', px, py, 6.85 + 4.1, [(1.0, 0.0), (0.9, 0.15), (0.55, 0.5), (0.0, 0.8)], segs=16)
lathe_bm('gilt', px, py, 6.85 + 4.9, [(0.16, 0.0), (0.26, 0.2), (0.2, 0.45), (0.06, 0.55), (0.12, 0.75), (0.0, 0.95)], segs=10)

# lamps along the walk
for s in (-1, 1):
    for yl in (-25.5, -19.5):
        cylinder(nm('hiWalkLampBase'), MATS['iron'], 0.16 * S, 0.5 * S, PL.p(s * 4.4, yl, 0.0), segs=10)
        cylinder(nm('hiWalkLampPost'), MATS['iron'], 0.07 * S, 3.4 * S, PL.p(s * 4.4, yl, 0.0), segs=8)
        K.blob('lampGlass', s * 4.4, yl, 3.75, 0.3, 1.15)
        K.blob('iron', s * 4.4, yl, 4.15, 0.12)
K.build(MATS, 'hi')


# ------------------------------------------------------------------ the banyan, the royal palms, the shade trees
K = Kit(PL)
bx, by = BANYAN
br = random.Random(5)
for k in range(6):                                                                         # the trunk, a knot of stems
    a = k * math.pi / 3 + br.uniform(-0.3, 0.3)
    pts = [PL.p(bx + 0.9 * math.cos(a), by + 0.9 * math.sin(a), -0.2), PL.p(bx + 0.5 * math.cos(a + 0.6), by + 0.5 * math.sin(a + 0.6), 2.2),
           PL.p(bx + 0.7 * math.cos(a + 1.0), by + 0.7 * math.sin(a + 1.0), 4.2)]
    tube(nm('hiBanyanStem'), MATS['bark'], pts, br.uniform(0.35, 0.55) * S)
for k in range(8):                                                                         # its limbs out under the crown
    a = k * math.pi / 4 + br.uniform(-0.25, 0.25)
    ln = br.uniform(4.5, 6.2)
    tube(nm('hiBanyanLimb'), MATS['bark'], [PL.p(bx, by, 3.8), PL.p(bx + ln * 0.5 * math.cos(a), by + ln * 0.5 * math.sin(a), 5.0),
                                            PL.p(bx + ln * math.cos(a), by + ln * math.sin(a), 5.6)], 0.24 * S)
for k in range(22):                                                                        # the aerial roots, some grown into trunks
    a, d = br.uniform(0, 2 * math.pi), br.uniform(2.0, 6.2)
    rx, ry = bx + d * math.cos(a), by + d * math.sin(a)
    thick = br.choice((0.07, 0.09, 0.12, 0.2, 0.3))
    cylinder(nm('hiBanyanRoot'), MATS['bark'], thick * S, (6.0 + 2.6 * (1.0 - (d / 7.6) ** 2) - 0.6) * S, PL.p(rx, ry, -0.2), segs=6)
blobs = []
for k in range(70):
    a, d = br.uniform(0, 2 * math.pi), 7.4 * math.sqrt(br.uniform(0.0, 1.0))
    z = 6.2 + 2.6 * (1.0 - (d / 7.6) ** 2) + br.uniform(-0.4, 0.5)
    blobs.append((k % 3, PL.p(bx + d * math.cos(a), by + d * math.sin(a) * 0.92, z), br.uniform(1.4, 2.3) * S, 0.62))
blob_cloud('hiBanyanCrown', MATS['banyan'], [(p, r, q) for c, p, r, q in blobs if c], subdivisions=2)
blob_cloud('hiBanyanCrown2', MATS['banyan2'], [(p, r, q) for c, p, r, q in blobs if not c], subdivisions=2)


def royal_palm(x, y, h, seed):
    """A royal palm: its smooth grey trunk swelling a little below the middle, ringed faintly, the glossy green
    crownshaft, and the crown of long arching fronds, each a midrib with its leaflets drooping either side."""
    pr = random.Random(seed)
    n = 12
    prof = [((0.36 + 0.1 * math.sin(math.pi * i / n * 0.9) + (0.015 if i % 2 else 0.0)) * S, h * i / n * S) for i in range(n + 1)]
    prof[-1] = (0.3 * S, h * S)
    lathe(nm('hiPalmTrunk'), MATS['palmTrunk'], prof, PL.p(x, y, -0.2), segs=12)
    lathe(nm('hiCrownshaft'), MATS['shaft'], [(r * S, z * S) for r, z in ((0.32, 0.0), (0.36, 0.6), (0.34, 1.6), (0.24, 2.2), (0.12, 2.6))],
          PL.p(x, y, h - 0.2), segs=12)
    top = h + 2.2
    for j in range(15):
        a = 2 * math.pi * j / 15 + pr.uniform(-0.12, 0.12)
        up = j % 3 == 0
        ln = pr.uniform(3.6, 4.4)
        rise, droop = (0.9, 1.15) if up else (0.45, 1.0)
        ca, sa = math.cos(a), math.sin(a)
        bm = K.bm('frond' if j % 3 else 'frond2')
        mid, left, right = [], [], []
        for i in range(12):
            t = i / 11
            cx, cy, cz = x + ca * ln * t, y + sa * ln * t, top + ln * (rise * t - droop * t * t)
            wl = 0.75 * math.sin(math.pi * min(t, 0.97)) ** 0.7 * (1.0 if i % 2 else 0.65)
            mid.append(bm.verts.new(PL.p(cx, cy, cz)))
            left.append(bm.verts.new(PL.p(cx - sa * wl + ca * 0.1, cy + ca * wl + sa * 0.1, cz - 0.45 * wl)))
            right.append(bm.verts.new(PL.p(cx + sa * wl + ca * 0.1, cy - ca * wl + sa * 0.1, cz - 0.45 * wl)))
        for i in range(11):
            bm.faces.new((mid[i], mid[i + 1], left[i + 1], left[i]))
            bm.faces.new((mid[i], right[i], right[i + 1], mid[i + 1]))


PALMS = [(-11.5, -26.5), (11.5, -26.5), (-20.5, -25.5), (25.5, -14.0), (29.5, -3.0), (30.5, 9.0), (27.0, 22.5), (-26.0, -3.5)]
for k, (x, y) in enumerate(PALMS):
    royal_palm(x, y, rng.uniform(11.0, 13.5), 40 + k)
K.build(MATS, 'hiPalm')
STRUCT = [(-22.5, -18.5, 22.5, 23.5), (PV[0] - 6.6, PV[1] - 6.6, PV[0] + 6.6, PV[1] + 6.6), (BANYAN[0] - 8.5, BANYAN[1] - 8.5, BANYAN[0] + 8.5, BANYAN[1] + 8.5)]


def avoid(x, y, r):
    xm, ym, rr = x / S + PL.ox, y / S + PL.oy, r / S + 0.8
    return (ym < FY + 6.0 or on_walk(xm, ym, rr) or any(a - rr < xm < c + rr and b - rr < ym < d + rr for a, b, c, d in STRUCT)
            or any(math.hypot(xm - qx, ym - qy) < rr + 1.5 for qx, qy in PALMS))


def behind(x, y):
    """The groves of shade trees: behind the palace and up its east side."""
    xm, ym = x / S + PL.ox, y / S + PL.oy
    return max(min(1.0, (ym - 23.0) / 6.0), min(1.0, (xm - 24.0) / 6.0, (ym + 2.0) / 6.0), min(1.0, (-xm - 25.0) / 5.0, (ym + 12.0) / 4.0, (8.0 - ym) / 4.0))


wood(land, behind, kind='broadleaf', size=0.075, density=1.0, cap=40, seed=17, edge=0.3, gaps=0.25, colours=('#4a7a32', '#57883a', '#3f6c2c'), avoid=avoid)
grass_drifts(land, None, size=0.018, density=1.2, cap=500, seed=23, colours=('#62833d', '#71904a', '#5a7a38'), avoid=avoid)

# visitors: on the walk, the steps, the verandas, at the pavilion
SPOTS = [(-1.2, -28.0), (1.0, -24.5), (-0.8, -22.0), (1.5, -19.0), (-1.4, -17.0), (0.8, -15.0), (-12.0, -20.4), (-20.0, -17.5), (-22.0, -14.0),
         (9.0, -20.0), (-9.0, -10.4), (14.0, -10.5), (-6.5, -32.5), (5.5, -33.0)]
PEOPLE = [(x, y, 0.0) for x, y in SPOTS] + [(-1.0, STEP_Y - 4 * RUN - 0.23, ZB - 4 * ZB / NSTEP), (1.2, STEP_Y - 9 * RUN - 0.23, ZB - 9 * ZB / NSTEP),
                                            (-9.5, -8.0, ZB + 0.12), (8.0, -7.6, Z2 + 0.1), (PV[0] + 1.0, PV[1], 1.32)]
K.people(PEOPLE, PL.people_scale(1.5), seed=1882)

render('hawaii')
