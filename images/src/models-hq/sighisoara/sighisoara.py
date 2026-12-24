# Sighișoara's Clock Tower in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and turned
# three-quarters to the camera: the 64 m gate tower of the Saxon citadel, its foot faced in coursed stone round the
# vaulted gateway with its ring of voussoirs, the plastered shaft above with its stone quoins, string courses and
# framed windows, the clock with its dial, numerals and hands in a stone surround between the round-headed niches of
# the figures, the wooden gallery running round under the eaves on its brackets with its arched openings, and the
# steep roof laid tile by tile in coloured glazed tiles, green lines drawing lozenges over the red with yellow at
# their hearts, its hips rolled, the four corner turrets with their own tiled spires and gilded balls, and the
# spire's ball and vane; the citadel's wall either side in coursed stone with its arrow slits under a shingled roof,
# turning back at both ends to a guild tower among the trees; the burgher houses of the citadel above the wall and
# of the lower town in front, plastered in their colours on stone plinths, with string courses and cornices, framed
# windows, round-arched cart gates, steep roofs in tile courses with their eyebrow dormers and chimneys; the cobbled
# lane climbing to the gate and its little square, woods on the hill behind, the grass, people.
# The ground is one piece with the base (ground_tile, through scenery.py's Land), its own surface wrapping over
# the rounded edge and down the side to the wooden band.
# Run: blender -b --factory-startup -P sighisoara.py -- sighisoara-1024.png 1024 sighisoara.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise

setup(base=False)
BEFORE = set(bpy.data.objects)


class HPlan(Plan):
    """A Plan in metres from the tile's centre; set() puts a building's own frame (centre, turn, floor) in place."""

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


def ccw(poly):
    """The outline turned anticlockwise."""
    a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))
    return poly if a > 0 else poly[::-1]


def sst(a, b, t):
    t = min(1.0, max(0.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


PL = HPlan(0.033)
S = PL.S
K = Kit(PL)
WY = 4.0                                                   # the citadel's wall, through the tower's middle
ZC = 5.0                                                   # the citadel's terrace over the lower town
ZT = ZC + 3.8                                              # the wall's top
XW = 33.0                                                  # where the wall turns back
T2 = 5.0                                                   # the tower's half-width
TOP = 30.0                                                 # the shaft's top, where the gallery runs round
GO = T2 + 1.3                                              # the gallery's half-width
RZ = TOP + 3.2                                             # the roof's eaves
RB = GO + 0.8                                              # the eaves' half-width


# ------------------------------------------------------------------ the ground: the lower town, the citadel's terrace, the wooded hill behind
def base(x, y):
    X, Y = x / S, y / S
    h = ZC * sst(WY - 10.0, WY + 4.0, Y) + 2.0 * sst(WY + 16.0, WY + 30.0, Y)
    return (h * (1.0 - sst(PL.reach - 12.0, PL.reach - 1.0, math.hypot(X, Y))) + 0.12 * noise.noise(Vector((X / 9.0, Y / 9.0, 1.7)))) * S


land = Land(base=base, grass=('#6f8f45', '#7b9a4f'), earth='#6c8c44', cut='#688842')
land.build()


def gz(x, y):
    """The ground's height in metres under (x, y) metres."""
    return land.z(x * S, y * S) / S


# ------------------------------------------------------------------ materials
def mat(name, c, v, rough=0.85, scale=1.0, bump=0.3, bscale=0.05, hollow=False):
    m = material(name, c, rough, vary=v, vary_scale=1.0 / (scale * S), bump=bump, bump_scale=1.0 / (bscale * S))
    return cavity(m, 0.03, 0.7) if hollow else m


GOLD = material('sgGold', '#c9a23c', 0.35, metallic=0.85)
MATS = {'plaster': mat('sgPlaster', '#efe6d2', '#e0d6c0', 0.88, 2.0, 0.12, 0.05, True),
        'stone': mat('sgStone', '#b7ad98', '#aaa08b', 0.85, 0.5, 0.4, 0.05, True),
        'stone2': mat('sgStone2', '#a89e89', '#9b917d', 0.85, 0.5, 0.4, 0.05, True),
        'stone3': mat('sgStone3', '#c3b9a4', '#b6ac97', 0.85, 0.5, 0.4, 0.05, True),
        'shade': material('sgShade', '#2b2724', 0.85),
        'gold': GOLD,
        'wood': mat('sgWood', '#6b4a2e', '#5e4128', 0.75, 0.3, 0.2, 0.03),
        'gallery': mat('sgGallery', '#8a6240', '#7b5738', 0.75, 0.4, 0.25, 0.03),
        'joint': material('sgJoint', '#3a2a22', 0.9),
        'gR': mat('sgTileRed', '#b4532e', '#a84c2a', 0.55, 0.4, 0.2, 0.04),
        'gR2': mat('sgTileBrown', '#8c3f26', '#813a23', 0.55, 0.4, 0.2, 0.04),
        'gG': mat('sgTileGreen', '#3f7a4a', '#386e43', 0.55, 0.4, 0.2, 0.04),
        'gY': mat('sgTileYellow', '#d8a93e', '#cc9d37', 0.55, 0.4, 0.2, 0.04),
        'wallA': mat('sgWallA', '#a9a08e', '#9d9482', 0.9, 0.4, 0.45, 0.04, True),
        'wallB': mat('sgWallB', '#9b927f', '#8f8674', 0.9, 0.4, 0.45, 0.04, True),
        'wallC': mat('sgWallC', '#b5ac9a', '#a9a08e', 0.9, 0.4, 0.45, 0.04, True),
        'mortar': material('sgMortar', '#8a8374', 0.95),
        'shingle': mat('sgShingle', '#6e5640', '#614b38', 0.85, 0.3, 0.35, 0.03, True),
        'trim': mat('sgTrim', '#f2ede2', '#e6e0d3', 0.8, 1.0, 0.1, 0.05),
        'glass': material('sgGlass', '#34404a', 0.25, coat=0.3),
        'door': mat('sgDoor', '#5a3b25', '#4e3320', 0.75, 0.25, 0.25, 0.03),
        'roof': mat('sgRoof', '#a5533a', '#974a33', 0.8, 0.8, 0.35, 0.05, True),
        'cap': mat('sgCap', '#8a4430', '#7d3d2b', 0.8, 0.5, 0.3, 0.05),
        'chimney': mat('sgChimney', '#d9d0bf', '#ccc3b2', 0.9, 0.6, 0.2, 0.04),
        's0': mat('sgSett0', '#9d968a', '#918a7e', 0.9, 0.2, 0.5, 0.03),
        's1': mat('sgSett1', '#8e877b', '#827b70', 0.9, 0.2, 0.5, 0.03),
        's2': mat('sgSett2', '#aaa396', '#9e978a', 0.9, 0.2, 0.5, 0.03)}
TONES = (('#e7c766', '#d9b95a'), ('#d98c7a', '#cc7f6d'), ('#a9c98f', '#9cbc82'), ('#93b6d3', '#86a9c6'), ('#ead9b8', '#ddccab'),
         ('#e3a86b', '#d69b5e'), ('#c9a3c6', '#bc96b9'))
for k, (c, v) in enumerate(TONES):
    MATS[f'h{k}'] = mat(f'sgHouse{k}', c, v, 0.88, 2.0, 0.12, 0.05, True)


# ------------------------------------------------------------------ helpers: coursed stones on a face, glazed-tile roofs
def face_blocks(roles, ax, ay, bx, by, nx, ny, z0, z1, seed, skip=None, ground=None, course=0.6):
    """Stones laid in courses on a wall's face from (ax, ay) to (bx, by), normal (nx, ny), from z0 to z1: their lengths
    and tones mixed, the joints staggered, each standing a little proud of the wall; skip(u0, u1, z0, z1) leaves one out
    (an opening), and with ground(x, y) those under the ground are left out."""
    r = random.Random(seed)
    L = math.hypot(bx - ax, by - ay)
    tx, ty = (bx - ax) / L, (by - ay) / L
    n = max(1, round((z1 - z0) / course))
    hc = (z1 - z0) / n
    for c in range(n):
        za, zb = z0 + c * hc + 0.03, z0 + (c + 1) * hc - 0.03
        u = -r.uniform(0.0, 0.9)
        while u < L:
            step = r.uniform(0.8, 1.7)
            ua, ub = max(0.0, u) + 0.03, min(L, u + step) - 0.03
            u += step
            mx, my = ax + tx * (ua + ub) / 2, ay + ty * (ua + ub) / 2
            if ub - ua < 0.2 or (skip and skip(ua, ub, za, zb)) or (ground and zb < ground(mx, my) - 0.05):
                continue
            hw = (ub - ua) / 2
            K.relief(r.choice(roles), mx, my, nx, ny, -0.05, r.uniform(0.05, 0.11), [(-hw, za), (hw, za), (hw, zb), (-hw, zb)])


def section(prof):
    """A roof's section [(apothem, height)] as a function of slant length: (apothem, height, normal's r, normal's z)."""
    seg = [0.0]
    for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
        seg.append(seg[-1] + math.hypot(r1 - r0, h1 - h0))

    def at(l):
        i = 0
        while i < len(prof) - 2 and l > seg[i + 1]:
            i += 1
        (r0, h0), (r1, h1) = prof[i], prof[i + 1]
        d = seg[i + 1] - seg[i]
        f = (l - seg[i]) / d
        return r0 + (r1 - r0) * f, h0 + (h1 - h0) * f, (h1 - h0) / d, -(r1 - r0) / d
    return at, seg[-1]


def tiled(cx, cy, z0, prof, sides, tile, pattern, roll='gG'):
    """A roof of `sides` faces about (cx, cy) from z0, its section prof [(apothem, height)] from the eaves up, laid tile by
    tile: each course's lower edge standing out over the one below, the colours by pattern(column, course), a dark body
    under them showing in the joints, and rolls of tile up the hips."""
    at, L = section(prof)
    tn = math.tan(math.pi / sides)
    cr = 1.0 / math.cos(math.pi / sides)
    body = K.bm('joint')
    corners = [math.pi / sides + 2 * math.pi * k / sides for k in range(sides)]
    for (ra, ha), (rb, hb) in zip(prof, prof[1:]):         # the body in stacked frusta, each its own closed solid
        add_prism(body, [body.verts.new(PL.p(cx + ra * cr * math.cos(a), cy + ra * cr * math.sin(a), z0 + ha)) for a in corners],
                  [body.verts.new(PL.p(cx + rb * cr * math.cos(a), cy + rb * cr * math.sin(a), z0 + hb)) for a in corners])
    courses = max(1, round(L / tile))
    lc = L / courses
    for k in range(sides):
        th = 2 * math.pi * k / sides
        ex, ey, tx, ty = math.cos(th), math.sin(th), -math.sin(th), math.cos(th)

        def pt(r, h, u, out, nr, nh):
            return PL.p(cx + ex * (r + nr * out) + tx * u, cy + ey * (r + nr * out) + ty * u, z0 + h + nh * out)
        for j in range(courses):
            r0, h0, nr0, nh0 = at(j * lc + 0.03)
            r1, h1, nr1, nh1 = at((j + 1) * lc - 0.03)
            w0, w1 = r0 * tn, r1 * tn
            if w0 < 0.08:
                continue
            n = max(1, round(2 * w0 / tile))
            for i in range(n):
                f0, f1 = i / n, (i + 1) / n
                ub = (-w0 + 2 * w0 * f0 + 0.03, -w0 + 2 * w0 * f1 - 0.03)
                ut = (-w1 + 2 * w1 * f0 + 0.03 * w1 / w0, -w1 + 2 * w1 * f1 - 0.03 * w1 / w0)
                bm = K.bm(pattern(i - n // 2, j))
                inner = [bm.verts.new(pt(r0, h0, ub[0], 0.0, nr0, nh0)), bm.verts.new(pt(r0, h0, ub[1], 0.0, nr0, nh0)),
                         bm.verts.new(pt(r1, h1, ut[1], 0.0, nr1, nh1)), bm.verts.new(pt(r1, h1, ut[0], 0.0, nr1, nh1))]
                outer = [bm.verts.new(pt(r0, h0, ub[0], 0.13, nr0, nh0)), bm.verts.new(pt(r0, h0, ub[1], 0.13, nr0, nh0)),
                         bm.verts.new(pt(r1, h1, ut[1], 0.03, nr1, nh1)), bm.verts.new(pt(r1, h1, ut[0], 0.03, nr1, nh1))]
                add_prism(bm, inner, outer)
        a = th + math.pi / sides                           # the hip after this face, rolled in tile
        hx, hy = math.cos(a), math.sin(a)
        bm = K.bm(roll)
        for (ra, ha), (rb, hb) in zip(prof, prof[1:]):
            add_prism(bm, *[[bm.verts.new(PL.p(cx + hx * (r * cr + dr) - hy * du, cy + hy * (r * cr + dr) + hx * du, z0 + h + dz))
                             for du, dr, dz in ((-0.16, 0.0, 0.05), (0.0, 0.1, 0.2), (0.16, 0.0, 0.05), (0.0, -0.1, -0.05))] for r, h in ((ra, ha), (rb, hb))])


def roof_pattern(q, j):
    """The great roof's tiles: a checked band along the eaves, then green lines drawing lozenges over the red, each
    with a yellow heart in a ring of brown."""
    if j < 2:
        return 'gY' if (q + j) % 2 else 'gG'
    a, b = (q + j) % 6, (q - j) % 6
    if a == 0 or b == 0:
        return 'gG'
    if a == 3 and b == 3:
        return 'gY'
    if abs(a - 3) + abs(b - 3) == 2:
        return 'gR2'
    return 'gR'


def turret_pattern(q, j):
    return ('gG', 'gR', 'gY', 'gR')[(q + j) % 4] if j % 3 else 'gR2'


# ------------------------------------------------------------------ the Clock Tower: its stone foot and gateway, the plastered shaft, quoins, windows
FOOT = [(x, y) for x in (-T2, 0.0, T2) for y in (WY - T2, WY, WY + T2)]
TZ0 = min(gz(x, y) for x, y in FOOT) - 0.4
ZG = gz(0.0, WY - T2 - 0.5)                                # the lane's height at the gateway
YF = WY - T2                                               # the town face
ZB = 9.2                                                   # the top of the stone foot
OUT = [(-T2, YF), (T2, YF), (T2, WY + T2), (-T2, WY + T2)]
K.box('plaster', -T2, YF, T2, WY + T2, TZ0, TOP)
GW, GH = 4.2, 6.2                                          # the gateway's width and height
gate_skip = lambda u0, u1, z0, z1: u1 > T2 - GW / 2 - 0.9 and u0 < T2 + GW / 2 + 0.9 and z0 < ZG + GH + 0.9
face_blocks(('stone', 'stone2', 'stone3'), -T2, YF, T2, YF, 0.0, -1.0, TZ0, ZB, 11, skip=gate_skip, ground=gz)
face_blocks(('stone', 'stone2', 'stone3'), T2, YF, T2, WY + T2, 1.0, 0.0, TZ0, ZB, 12,
            skip=lambda u0, u1, z0, z1: abs((u0 + u1) / 2 - 8.0) < 0.9 and abs((z0 + z1) / 2 - 6.6) < 1.0, ground=gz)
K.string_course('stone2', OUT, ZB, out=0.22, h=0.4)
K.string_course('stone2', OUT, 18.2, out=0.16, h=0.3)
K.opening('shade', 0.0, YF, ZG, GW, GH, 0.0, -1.0, 'round', 0.4)                  # the gateway, set back in its deep arch
RS = GW / 2
for i in range(15):                                        # its ring of voussoirs and the keystone
    t0, t1 = math.pi * i / 15, math.pi * (i + 1) / 15
    zc = ZG + GH - RS
    q = [(RS * math.cos(t), zc + RS * math.sin(t)) for t in (t0, t1)] + [((RS + 0.8) * math.cos(t), zc + (RS + 0.8) * math.sin(t)) for t in (t1, t0)]
    K.relief('stone3' if i == 7 else ('stone' if i % 2 else 'stone2'), 0.0, YF, 0.0, -1.0, -0.05, 0.8 if i == 7 else 0.7, ccw(q))
for s in (-1, 1):                                          # its jambs
    K.relief('stone2', s * (RS + 0.4), YF, 0.0, -1.0, -0.05, 0.7, [(-0.4, ZG - 0.3), (0.4, ZG - 0.3), (0.4, ZG + GH - RS), (-0.4, ZG + GH - RS)])
for ex in (-1, 1):                                         # the quoins, long and short in turn up the shaft
    for ey in (-1, 1):
        for k in range(int((TOP - 0.4 - ZB) / 0.95)):
            z = ZB + 0.3 + k * 0.95
            sx, sy = (1.7, 0.85) if k % 2 == 0 else (0.85, 1.7)
            x0, x1 = sorted((ex * (T2 + 0.09), ex * (T2 + 0.09 - sx)))
            y0, y1 = sorted((WY + ey * (T2 + 0.09), WY + ey * (T2 + 0.09 - sy)))
            K.box('stone2' if k % 3 else 'stone', x0, y0, x1, y1, z, z + 0.85)
for x, z, w, h in ((-2.3, 11.0, 0.8, 1.2), (2.3, 11.0, 0.8, 1.2), (-2.3, 14.4, 0.95, 1.5), (2.3, 14.4, 0.95, 1.5)):
    K.window(x, YF, z, w, h, 0.0, -1.0, frame='stone2', glass='shade', sill=True, bars=True, depth=0.35)
for y, z, w, h in ((WY - 2.0, 11.0, 0.8, 1.2), (WY + 2.0, 11.0, 0.8, 1.2), (WY - 2.0, 14.4, 0.95, 1.5), (WY + 2.0, 14.4, 0.95, 1.5),
                   (WY - 2.0, 20.0, 0.95, 1.5), (WY + 2.0, 20.0, 0.95, 1.5), (WY, 24.2, 1.0, 1.6)):
    K.window(T2, y, z, w, h, 1.0, 0.0, frame='stone2', glass='shade', sill=True, bars=True, depth=0.35)
K.window(T2, WY + 3.0, 6.1, 0.3, 1.1, 1.0, 0.0, frame='stone2', glass='shade', sill=False, bars=False, depth=0.35)   # a slit in the foot

# ------------------------------------------------------------------ the clock and the figures' niches on the town face
ZK = 23.4                                                  # the clock's centre
K.relief('stone2', 0.0, YF, 0.0, -1.0, -0.05, 0.14, [(-2.7, ZK - 2.65), (2.7, ZK - 2.65), (2.7, ZK + 2.65), (-2.7, ZK + 2.65)])
K.relief('stone3', 0.0, YF, 0.0, -1.0, -0.05, 0.2, [(-2.95, ZK + 2.65), (2.95, ZK + 2.65), (2.95, ZK + 3.0), (-2.95, ZK + 3.0)])
C = PL.p(0.0, YF - 0.14, ZK)
FACE = Matrix.Translation(C) @ Matrix.Rotation(math.pi / 2, 4, 'X')                # the dial's own z out of the face, to the town
DIAL = material('sgDial', '#22304d', 0.6)
cylinder('sgDial', DIAL, 2.05 * S, 0.36 * S, (0, 0, 0), segs=48, matrix=FACE)
cylinder('sgDialRim', GOLD, 2.35 * S, 0.3 * S, (0, 0, 0), segs=48, matrix=FACE)
for h in range(12):                                        # the hours, in gilt
    a = 2 * math.pi * h / 12
    K.box('gold', 1.65 * math.sin(a) - 0.13, YF - 0.58, 1.65 * math.sin(a) + 0.13, YF - 0.48, ZK + 1.65 * math.cos(a) - 0.2, ZK + 1.65 * math.cos(a) + 0.2)
bar('sgHandHour', GOLD, PL.p(0.0, YF - 0.62, ZK), PL.p(0.75, YF - 0.62, ZK + 0.95), 0.2 * S)
bar('sgHandMinute', GOLD, PL.p(0.0, YF - 0.68, ZK), PL.p(-1.45, YF - 0.68, ZK + 0.45), 0.14 * S)
lathe('sgDialBoss', GOLD, [(0.0, 0.0), (0.22 * S, 0.0), (0.18 * S, 0.72 * S), (0.0, 0.78 * S)], (0, 0, 0), segs=16, matrix=FACE, smooth=True)
for s in (-1, 1):                                          # the niches the figures turn out of, framed in gilt
    K.opening('gold', s * 3.85, YF, ZK - 2.1, 1.55, 4.1, 0.0, -1.0, 'round', 0.5)
    K.opening('shade', s * 3.85, YF, ZK - 1.95, 1.2, 3.8, 0.0, -1.0, 'round', 0.62)
    K.relief('stone3', s * 3.85, YF, 0.0, -1.0, -0.05, 0.4, [(-1.0, ZK - 2.45), (1.0, ZK - 2.45), (1.0, ZK - 2.1), (-1.0, ZK - 2.1)])

# ------------------------------------------------------------------ the wooden gallery under the eaves, on its brackets
GOUT = [(-GO, WY - GO), (GO, WY - GO), (GO, WY + GO), (-GO, WY + GO)]
K.box('wood', -GO, WY - GO, GO, WY + GO, TOP - 0.4, TOP)
K.box('gallery', -GO + 0.1, WY - GO + 0.1, GO - 0.1, WY + GO - 0.1, TOP, RZ)
K.band('wood', GOUT, RZ - 0.3, RZ, 0.85)                   # the soffit out to the eaves
for nx, ny in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
    for i in range(6):
        u = -GO + 1.2 + i * (2 * GO - 2.4) / 5
        x, y = nx * (GO - 0.1) - ny * u, WY + ny * (GO - 0.1) + nx * u
        K.opening('wood', x, y, TOP + 0.8, 1.3, 1.85, nx, ny, 'round', 0.42)
        K.opening('shade', x, y, TOP + 0.95, 1.0, 1.6, nx, ny, 'round', 0.56)
    K.relief('wood', nx * (GO - 0.1), WY + ny * (GO - 0.1), nx, ny, -0.05, 0.3, [(-GO + 0.1, TOP + 0.7), (GO - 0.1, TOP + 0.7), (GO - 0.1, TOP + 0.95), (-GO + 0.1, TOP + 0.95)])
    for i in range(5):
        u = -T2 + 1.0 + i * (2 * T2 - 2.0) / 4
        K.side_prism('wood', nx * T2 - ny * u, WY + ny * T2 + nx * u, nx, ny, 0.35, [(0.0, TOP - 2.5), (0.25, TOP - 2.5), (GO - T2, TOP - 0.4), (0.0, TOP - 0.4)])

# ------------------------------------------------------------------ the glazed roof, its corner turrets, the spire's ball and vane
RH = 26.0                                                  # the roof's height to its tip
tiled(0.0, WY, RZ, [(RB * (1 - i / 24) ** 1.35 + 0.3 * i / 24, RH * i / 24) for i in range(25)], 4, 0.85, roof_pattern)
lathe('sgSpireBall', GOLD, [(0.0, 0.0), (0.5 * S, 0.25 * S), (0.5 * S, 0.7 * S), (0.0, 1.0 * S)], PL.p(0.0, WY, RZ + RH - 0.1), segs=16, smooth=True)
cylinder('sgSpireRod', GOLD, 0.07 * S, 2.6 * S, PL.p(0.0, WY, RZ + RH + 0.8), segs=8)
K.box('gold', 0.05, WY - 0.03, 1.25, WY + 0.03, RZ + RH + 2.3, RZ + RH + 2.85)    # the vane
TR = 1.0                                                   # the turrets' apothem
OCT = [(TR / math.cos(math.pi / 8) * math.cos(math.pi / 8 + k * math.pi / 4), TR / math.cos(math.pi / 8) * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
for ex in (-1, 1):
    for ey in (-1, 1):
        cx, cy = ex * (RB - 0.4), WY + ey * (RB - 0.4)
        ring = [(cx + x, cy + y) for x, y in OCT]
        K.solid('plaster', ring, RZ - 1.6, RZ + 3.2)
        K.band('stone2', ring, RZ - 1.8, RZ - 1.4, 0.12)
        K.band('stone2', ring, RZ + 3.0, RZ + 3.35, 0.14)
        for k in range(8):
            a = 2 * math.pi * k / 8
            if math.cos(a) * ex + math.sin(a) * ey > 0.6:
                K.opening('shade', cx + TR * math.cos(a), cy + TR * math.sin(a), RZ + 0.9, 0.34, 1.0, math.cos(a), math.sin(a), 'round', 0.2)
        tiled(cx, cy, RZ + 3.35, [(1.25 * (1 - i / 12) ** 1.15 + 0.05 * i / 12, 8.2 * i / 12) for i in range(13)], 8, 0.5, turret_pattern, 'gR2')
        lathe(f'sgTurretBall{ex}{ey}', GOLD, [(0.0, 0.0), (0.3 * S, 0.15 * S), (0.3 * S, 0.45 * S), (0.0, 0.62 * S)], PL.p(cx, cy, RZ + 11.5), segs=12, smooth=True)

# ------------------------------------------------------------------ the citadel's wall either side, in coursed stone under its shingled roof
ARMS = ((T2, XW + 1.0, T2, XW + 1.4), (-XW - 1.0, -T2, -XW - 1.4, -T2))    # (from, to, its roof from, to)
SLITS = (-29.0, -24.0, -19.0, -14.0, -9.0, 9.0, 14.0, 19.0, 24.0, 29.0)
ZS = ZT - 1.8                                              # the arrow slits' sills
for ax, bx, ra, rb in ARMS:
    K.box('mortar', ax, WY - 1.0, bx, WY + 1.0, -0.6, ZT)
    face_blocks(('wallA', 'wallB', 'wallC'), ax, WY - 1.0, bx, WY - 1.0, 0.0, -1.0, -0.6, ZT - 0.05, int(ax),
                skip=lambda u0, u1, z0, z1, ax=ax: z1 > ZS - 0.1 and z0 < ZS + 1.0 and any(u1 > sx - ax - 0.35 and u0 < sx - ax + 0.35 for sx in SLITS),
                ground=gz, course=0.55)
    K.prism_x('shingle', ra, rb, coursed_profile(WY - 1.6, WY + 1.6, ZT, WY, ZT + 1.9, 5, 0.08))
for sx in SLITS:
    K.opening('shade', sx, WY - 1.0, ZS, 0.28, 1.0, 0.0, -1.0, 'rect', 0.06)
GT = 3.3                                                   # the guild towers' half-width
for s in (-1, 1):                                          # the wall turning back at both ends to a guild tower among the trees
    xa, xb = sorted((s * (XW - 1.0), s * (XW + 1.0)))
    K.box('mortar', xa, WY + 1.0, xb, WY + 14.0, -0.6, ZT)
    face_blocks(('wallA', 'wallB', 'wallC'), xb, WY - 1.0 if s > 0 else WY + 1.0, xb, WY + 14.0, 1.0, 0.0, -0.6, ZT - 0.05, 40 + s, ground=gz, course=0.55)
    K.prism_y('shingle', WY - 1.6, WY + 14.3, coursed_profile(s * XW - 1.6, s * XW + 1.6, ZT, s * XW, ZT + 1.9, 5, 0.08))
    gx, gy = s * XW, WY + 14.0 + GT
    g0 = min(gz(gx + i * GT, gy + j * GT) for i in (-1, 1) for j in (-1, 1)) - 0.4
    K.box('mortar', gx - GT, gy - GT, gx + GT, gy + GT, g0, ZT + 6.5)
    face_blocks(('wallA', 'wallB', 'wallC'), gx - GT, gy - GT, gx + GT, gy - GT, 0.0, -1.0, g0, ZT + 6.45, 50 + s, ground=gz, course=0.55)
    face_blocks(('wallA', 'wallB', 'wallC'), gx + GT, gy - GT, gx + GT, gy + GT, 1.0, 0.0, g0, ZT + 6.45, 60 + s, ground=gz, course=0.55)
    for x, y, nx, ny in ((gx, gy - GT, 0.0, -1.0), (gx + GT, gy, 1.0, 0.0)):
        K.window(x, y, ZT + 3.2, 0.7, 1.1, nx, ny, frame='stone2', glass='shade', sill=True, bars=True, depth=0.4)
    tiled(gx, gy, ZT + 6.5, [((GT + 0.6) * (1 - i / 10) + 0.15 * i / 10, 5.5 * i / 10) for i in range(11)], 4, 0.6,
          lambda q, j: 'cap' if (q + j) % 5 == 0 else 'roof', 'cap')


# ------------------------------------------------------------------ the burgher houses
def eyebrow(x, y, z, w, h, nx, ny, slope):
    """An eyebrow dormer in a roof's slope at (x, y), its foot at z: the tiles lifted in a low wave over a dark slit."""
    back = h / slope + 0.4
    outer = [(-w / 2 + w * i / 12, z + h * math.sin(math.pi * i / 12)) for i in range(13)]
    inner = [(0.36 * w - 0.72 * w * i / 12, z + 0.06 + 0.55 * h * math.sin(math.pi * i / 12)) for i in range(13)]
    K.relief('roof', x, y, nx, ny, -back, 0.16, ccw(outer + inner))
    K.relief('shade', x, y, nx, ny, -back, 0.06, ccw(inner))


def saxon(wall, W, D, H, kind, gate, dormers, chimney):
    """A Saxon burgher house about its own frame, its front to -y: plastered walls on a stone plinth, a string course and
    a cornice, framed windows on both floors, a round-arched cart gate at `gate` across the front, and a steep roof in
    tile courses: kind 'eave' its ridge along the front with `dormers` eyebrow dormers in the front slope and a window in
    its east gable, 'gable' its gable to the front with attic windows and the eyebrows in its east slope."""
    x0, x1, y0, y1 = -W / 2, W / 2, -D / 2, D / 2
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box(wall, x0, y0, x1, y1, -1.2, H)
    K.band('stone', out, -1.2, 0.7, 0.12)
    K.string_course('trim', out, 3.55, out=0.12, h=0.24)
    K.cornice('trim', out, H, out=0.4, h=0.55)
    xg = x0 + W * gate
    K.opening('stone', xg, y0, -0.05, 3.1, 3.3, 0.0, -1.0, 'round', 0.45)
    K.opening('door', xg, y0, 0.0, 2.5, 2.95, 0.0, -1.0, 'round', 0.56)
    K.opening('shade', xg, y0, 0.0, 0.06, 2.6, 0.0, -1.0, 'rect', 0.62)
    n = max(2, int(W / 2.5))
    for f, z, hood in ((0, 1.1, None), (1, 4.3, 'cornice')):
        for i in range(n):
            x = x0 + W * (i + 0.5) / n
            if f == 0 and abs(x - xg) < 2.4:
                continue
            K.window(x, y0, z, 0.95, 1.45, 0.0, -1.0, frame='trim', glass='glass', sill=True, hood=hood, bars=True, depth=0.3)
    K.window(x1, -D / 4, 4.3, 0.95, 1.45, 1.0, 0.0, frame='trim', glass='glass', sill=True, hood='cornice', bars=True, depth=0.3)
    if kind == 'eave':
        R = 0.78 * D
        K.prism_x('roof', x0 - 0.45, x1 + 0.45, coursed_profile(y0 - 0.55, y1 + 0.55, H - 0.05, 0.0, H + R, 12, 0.09))
        K.prism_x('cap', x0 - 0.45, x1 + 0.45, ccw([(-0.25, H + R - 0.15), (0.25, H + R - 0.15), (0.0, H + R + 0.22)]))
        for xe, nx in ((x0, -1.0), (x1, 1.0)):
            K.relief(wall, xe, 0.0, nx, 0.0, -0.3, 0.02, [(-D / 2, H - 0.05), (D / 2, H - 0.05), (0.0, H + R - 0.35)])
        K.window(x1 + 0.02, 0.0, H + 1.0, 0.7, 1.0, 1.0, 0.0, frame='trim', glass='glass', sill=True, bars=True, depth=0.25)
        slope = R / (D / 2 + 0.55)
        for i in range(dormers):
            zb = H + R * (0.28 if i % 2 == 0 else 0.5)
            x = x0 + W * (i + 0.5) / dormers
            eyebrow(x, (y0 - 0.55) + (zb - H + 0.05) / slope + 0.06, zb, 1.7, 0.5, 0.0, -1.0, slope)
    else:
        R = 0.85 * W
        K.prism_y('roof', y0 - 0.45, y1 + 0.45, coursed_profile(x0 - 0.55, x1 + 0.55, H - 0.05, 0.0, H + R, 12, 0.09))
        K.prism_y('cap', y0 - 0.45, y1 + 0.45, ccw([(-0.25, H + R - 0.15), (0.25, H + R - 0.15), (0.0, H + R + 0.22)]))
        for ye, ny in ((y0, -1.0), (y1, 1.0)):
            K.relief(wall, 0.0, ye, 0.0, ny, -0.3, 0.02, [(-W / 2, H - 0.05), (W / 2, H - 0.05), (0.0, H + R - 0.35)])
        for x, z in ((-W / 5, H + 0.9), (W / 5, H + 0.9), (0.0, H + 0.5 * R)):
            K.window(x, y0 - 0.02, z, 0.7, 1.0, 0.0, -1.0, frame='trim', glass='glass', sill=True, bars=True, depth=0.25)
        slope = R / (W / 2 + 0.55)
        for i in range(dormers):
            zb = H + R * (0.3 if i % 2 == 0 else 0.48)
            y = y0 + D * (i + 0.5) / dormers
            eyebrow((x1 + 0.55) - (zb - H + 0.05) / slope - 0.06, y, zb, 1.7, 0.5, 1.0, 0.0, slope)
    if chimney:
        cxh, cyh = (W * 0.22, 0.6) if kind == 'eave' else (0.6, D * 0.2)
        K.chimney(cxh, cyh, H + R - 1.4, 2.6, 0.8, 'chimney', 'cap')


HOUSES = []                                                # (x, y, w, d, kind)
hr = random.Random(1191)
for xa, xb, y0 in ((-28.0, -7.5, -30.5), (8.0, 31.0, -30.5), (-38.5, -29.0, -15.0), (4.0, 31.0, WY + 7.0), (0.0, 26.0, WY + 19.0)):
    # the lower town, then the citadel's two rows east of the tower (its west side wooded)
    x = xa
    while True:
        kind = 'eave' if hr.random() < 0.65 else 'gable'
        w = hr.uniform(8.0, 11.0) if kind == 'eave' else hr.uniform(7.0, 8.4)
        if x + w > xb:
            break
        d = hr.uniform(9.0, 10.5)
        if all(math.hypot(cx, cy) < PL.reach - 3.0 for cx in (x, x + w) for cy in (y0, y0 + d)):
            HOUSES.append((x + w / 2, y0 + d / 2, w, d, kind))
        x += w + hr.uniform(0.3, 1.2)
for k, (cx, cy, w, d, kind) in enumerate(HOUSES):
    PL.set(cx, cy, 0.0, min(gz(cx + sx * w / 2, cy + sy * d / 2) for sx in (-1, 0, 1) for sy in (-1, 0, 1)))
    saxon(f'h{(k * 3) % len(TONES)}', w, d, hr.uniform(6.6, 7.4), kind, hr.choice((0.25, 0.75)) if w > 9.0 else 0.5,
          3 if kind == 'eave' and w > 9.5 else 2, k % 2 == 0)
PL.set()
print('HOUSES', len(HOUSES))

# ------------------------------------------------------------------ the cobbled lane climbing to the gate, and its little square
SQ = -11.0                                                 # where the lane opens into the square


def in_lane(x, y):
    return -41.0 < y < YF and abs(x) < (7.5 if y > SQ else 3.2)


sr = random.Random(77)
y = -41.0
while y < YF - 0.05:
    hy = min(sr.uniform(0.5, 0.62), YF - y)
    half = 7.5 if y > SQ else 3.2
    x = -half - sr.uniform(0.0, 0.5)
    while x < half:
        w = sr.uniform(0.5, 0.8)
        xa, xb = max(x, -half) + 0.04, min(x + w, half) - 0.04
        x += w
        fray = max(0.0, 0.8 - (half - max(abs(xa), abs(xb)))) + max(0.0, -36.0 - y) * 0.2
        if xb - xa < 0.15 or sr.random() < fray * 0.6 or math.hypot(xb, y) > PL.reach - 3.0:
            continue
        g = gz((xa + xb) / 2, y + hy / 2)
        K.box(sr.choice(('s0', 's0', 's1', 's2')), xa, y + 0.04, xb, y + hy - 0.04, g - 0.25, g + sr.uniform(0.06, 0.1))
    y += hy
K.build(MATS, 'sg')

# ------------------------------------------------------------------ woods on the hill and at the sides, the grass
RES = [(cx, cy, 0.5 * math.hypot(w, d) + 1.0) for cx, cy, w, d, _ in HOUSES] + [(0.0, WY, RB * 1.42 + 0.8)]


def open_ground(x, y):
    """Above 0 on open grass, clear of the lane, the wall, the tower and the houses (tile units in)."""
    X, Y = x / S, y / S
    near_wall = (abs(Y - WY) < 2.6 and T2 < abs(X) < XW + 2.6) or (abs(abs(X) - XW) < 2.6 and WY < Y < WY + 15.6)
    if near_wall or in_lane(X, Y) or in_lane(X - 0.8, Y) or in_lane(X + 0.8, Y):
        return -1.0
    return min([(PL.reach * S - 0.01 - math.hypot(x, y)) / 0.02] + [(math.hypot(X - hx, Y - hy) - hr_) * S / 0.02 for hx, hy, hr_ in RES])


TREES = []
for k, (cx, cy, r) in enumerate(((-20.0, 19.0, 9.5), (-31.0, 23.0, 6.0), (28.0, 25.0, 6.5), (35.0, -14.0, 5.0))):
    TREES += wood(land, lambda x, y, cx=cx, cy=cy, r=r: min(1.0 - math.hypot(x - cx * S, y - cy * S) / (r * S), open_ground(x, y)), kind='broadleaf', size=0.05,
         density=2.5, cap=40, gaps=0.1, edge=0.15, seed=180 + k, colours=('#6f9a48', '#628c40', '#7aa552'))
print('WOODS', len(TREES))
grass_drifts(land, open_ground, size=0.016, density=2.0, cap=800, seed=31, colours=('#62833d', '#71904a', '#5a7a38'))

# ------------------------------------------------------------------ people in the lane and the square
SPOTS = [(x, y, gz(x, y)) for x, y in ((-1.4, -33.0), (1.6, -26.0), (-0.6, -19.0), (2.2, -13.5), (-4.6, -7.5), (4.8, -5.0), (1.0, -3.0), (-2.2, -2.2))]
K.people(SPOTS, PL.people_scale(1.5), seed=1191)
R_TURN = Matrix.Rotation(math.radians(-54.0), 4, 'Z')   # the tower's town face and its east face to the camera, three-quarters
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('sighisoara')
