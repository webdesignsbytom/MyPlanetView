# The Royal Court of Tiébélé (the Kassena chief's compound in Burkina Faso) in the high-quality look (hq.py,
# parts.py), laid out in metres (x east, y north). The earthen houses of the court, each painted by the
# women in black, white and earth-brown: a black foot, a row of white teeth rising into a row of black ones
# coming down, checkered bands under the roof, white door surrounds; their flat terrace roofs behind low
# rounded parapets, with sorghum drying and pots on them and forked log ladders leaning up. The chief's long
# house in the middle, the figure-of-eight houses of the elders, the round houses, square houses for the
# couples, round granaries under their straw hats, and the low painted walls that join them into
# courtyards. Round the court the trodden earth, grass in drifts at the edge, shea trees grouped behind,
# and people about.
# Run: blender -b --factory-startup -P tiebele.py -- tiebele-1024.png 1024 tiebele.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood, grass_drifts

setup()
rng = random.Random(1400)
PL = Plan(1.494 / 21.0)
S = PL.S
K = Kit(PL)

# ------------------------------------------------------------------ materials
M['tbWall'] = cavity(material('tbWall', '#9c5d3a', 0.92, vary='#8c5233', vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.06 * S)), 0.03, 0.55)
M['tbWall2'] = cavity(material('tbWall2', '#a9694a', 0.92, vary='#985c3f', vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.06 * S)), 0.03, 0.55)
M['tbBlack'] = material('tbBlack', '#26211d', 0.75)
M['tbWhite'] = material('tbWhite', '#ede6d8', 0.75)
M['tbDark'] = material('tbDark', '#1d1915', 0.95)
M['tbWood'] = material('tbWood', '#6b5139', 0.85, vary='#5a432f', vary_scale=1.0 / (0.3 * S))
M['tbStraw'] = thatch('tbStraw', '#c9a75e', '#a8874a')
M['tbSorghum'] = material('tbSorghum', '#d2a948', 0.9, vary='#c09538', vary_scale=1.0 / (0.3 * S), bump=0.4, bump_scale=1.0 / (0.04 * S))
M['tbPot'] = material('tbPot', '#7e4a2e', 0.7)
M['tbEarth'] = material('tbEarth', '#cfae80', 0.95, vary='#c2a073', vary_scale=1.0 / (3.0 * S), bump=0.3, bump_scale=1.0 / (0.05 * S))

slab('earth', M['tbEarth'], [PL.xy(30.0 * math.cos(2 * math.pi * k / 96), 30.0 * math.sin(2 * math.pi * k / 96)) for k in range(96)], G - 0.004, G + 0.02 * S,
     margin=0.006)

H = 3.1                                                               # the houses' walls
FOOT = []                                                             # footprints, to keep scenery and people clear


def circle(cx, cy, r, n=28):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def beam(role, a, b, t):
    bm = K.bm(role)
    A, B = PL.p(*a), PL.p(*b)
    d = (B - A).normalized()
    side = d.cross(Vector((0.0, 0.0, 1.0)))
    side = side.normalized() if side.length > 1e-6 else Vector((1.0, 0.0, 0.0))
    up = side.cross(d).normalized()
    h = 0.5 * t * S
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    add_prism(bm, [bm.verts.new(A + side * (h * i) + up * (h * j)) for i, j in corners], [bm.verts.new(B + side * (h * i) + up * (h * j)) for i, j in corners])


def motifs(x, y, nx, ny, h, w, k, style):
    """One bay's painting on a wall: white teeth rising, black teeth coming down between them, a checker
    band under the roof (alternating squares), in one of a few styles."""
    hw = w / 2
    K.relief('white', x, y, nx, ny, -0.06, 0.04, [(-hw, 0.45), (hw, 0.45), (0.0, 1.15)])
    K.relief('black', x, y, nx, ny, -0.06, 0.04, [(-hw, 1.75), (hw, 1.75), (0.0, 1.15)] if style else [(-hw * 0.6, 1.3), (hw * 0.6, 1.3), (hw * 0.6, 1.62), (-hw * 0.6, 1.62)])
    for row, z in enumerate((h - 0.95, h - 0.62)):
        role = 'black' if (k + row) % 2 else 'white'
        K.relief(role, x, y, nx, ny, -0.06, 0.04, [(-hw, z), (hw, z), (hw, z + 0.31), (-hw, z + 0.31)])


def round_house(cx, cy, r, h=H, door=None, seed=0, role='wall'):
    """A round house: its wall painted round, a flat roof behind a rounded parapet, a little door."""
    pts = circle(cx, cy, r)
    K.solid(role, pts, -0.2, h)
    K.band('black', pts, -0.2, 0.45, 0.03)
    K.band(role, pts, h - 0.05, h + 0.42, -0.28)                      # the parapet
    K.band('white', pts, h - 0.32, h - 0.12, 0.03)
    n = max(8, int(2 * math.pi * r / 0.62))
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        if door is not None and abs(math.atan2(math.sin(a - door), math.cos(a - door))) < 0.45:
            continue
        motifs(cx + r * math.cos(a), cy + r * math.sin(a), math.cos(a), math.sin(a), h, 2 * math.pi * r / n * 0.94, k, seed % 2)
    if door is not None:
        dx, dy = math.cos(door), math.sin(door)
        K.opening('white', cx + r * dx, cy + r * dy, 0.0, 1.25, 1.35, dx, dy, 'round', 0.22)
        K.opening('dark', cx + r * dx, cy + r * dy, 0.0, 0.75, 1.05, dx, dy, 'round', 0.3)
    FOOT.append((cx, cy, r))


def rect_house(cx, cy, w, d, ang, h=H, door_side=-1.0, role='wall2', seed=0):
    """A square house: the same painting on each face, a parapet round its roof, a door in a white surround."""
    c, s_ = math.cos(ang), math.sin(ang)

    def W(u, v):
        return cx + c * u - s_ * v, cy + s_ * u + c * v

    pts = [W(-w / 2, -d / 2), W(w / 2, -d / 2), W(w / 2, d / 2), W(-w / 2, d / 2)]
    K.solid(role, pts, -0.2, h)
    K.band('black', pts, -0.2, 0.45, 0.03)
    K.band(role, pts, h - 0.05, h + 0.42, -0.3)
    K.band('white', pts, h - 0.32, h - 0.12, 0.03)
    for (u0, v0), (u1, v1), (nu, nv) in (((-w / 2, -d / 2), (w / 2, -d / 2), (0.0, -1.0)), ((w / 2, -d / 2), (w / 2, d / 2), (1.0, 0.0)),
                                          ((w / 2, d / 2), (-w / 2, d / 2), (0.0, 1.0)), ((-w / 2, d / 2), (-w / 2, -d / 2), (-1.0, 0.0))):
        L = math.hypot(u1 - u0, v1 - v0)
        n = max(2, int(L / 0.62))
        nx, ny = c * nu - s_ * nv, s_ * nu + c * nv
        for k in range(n):
            t = (k + 0.5) / n
            if nv == door_side and abs(t - 0.5) < 0.12:
                continue
            motifs(*W(u0 + (u1 - u0) * t, v0 + (v1 - v0) * t), nx, ny, h, L / n * 0.94, k, seed % 2)
    nx, ny = -s_ * door_side, c * door_side
    x, y = W(0.0, door_side * d / 2)
    K.opening('white', x, y, 0.0, 1.3, 1.4, nx, ny, 'round', 0.22)
    K.opening('dark', x, y, 0.0, 0.8, 1.1, nx, ny, 'round', 0.3)
    FOOT.append((cx, cy, 0.5 * math.hypot(w, d)))
    return W


def eight_house(cx, cy, ang, r, sep, h=H, seed=0):
    """A figure-of-eight house: two round rooms run together, the one a hair taller than the other."""
    c, s_ = math.cos(ang), math.sin(ang)
    for j, sg in enumerate((-1.0, 1.0)):
        ox, oy = cx + c * sg * sep / 2, cy + s_ * sg * sep / 2
        hh = h + 0.03 * j
        pts = circle(ox, oy, r)
        K.solid('wall', pts, -0.2, hh)
        K.band('black', pts, -0.2, 0.45, 0.03)
        K.band('wall', pts, hh - 0.05, hh + 0.42, -0.28)
        K.band('white', pts, hh - 0.32, hh - 0.12, 0.03)
        n = int(2 * math.pi * r / 0.62)
        for k in range(n):
            a = 2 * math.pi * (k + 0.5) / n
            px, py = ox + r * math.cos(a), oy + r * math.sin(a)
            qx, qy = cx + c * -sg * sep / 2, cy + s_ * -sg * sep / 2
            if math.hypot(px - qx, py - qy) < r + 0.3:
                continue                                              # inside its twin
            motifs(px, py, math.cos(a), math.sin(a), hh, 2 * math.pi * r / n * 0.94, k + j, seed % 2)
        FOOT.append((ox, oy, r))
    door = ang - math.pi / 2
    dx, dy = math.cos(door), math.sin(door)
    rr = math.sqrt(max(r * r - (sep / 2) ** 2, 0.0))
    x, y = cx + rr * dx, cy + rr * dy
    K.opening('white', x, y, 0.0, 1.25, 1.35, dx, dy, 'round', 0.5)
    K.opening('dark', x, y, 0.0, 0.75, 1.05, dx, dy, 'round', 0.6)


def granary(cx, cy, r, h=2.3):
    """A round granary on its stones under a straw hat."""
    for k in range(5):
        a = 2 * math.pi * k / 5
        K.blob('stone', cx + r * 0.7 * math.cos(a), cy + r * 0.7 * math.sin(a), 0.15, 0.3, 0.8)
    lathe(f'gran{len(FOOT)}', M['tbWall2'], [(r * 0.8 * S, 0.3 * S), (r * S, 1.0 * S), (r * 0.95 * S, h * S), (0.0, h * S)], PL.p(cx, cy, 0.0), segs=20,
          smooth=True)
    hat = [((r + 0.45) * S, 0.0), ((r + 0.2) * S, 0.35 * S), (r * 0.62 * S, 1.0 * S), (r * 0.3 * S, 1.45 * S), (0.1 * S, 1.65 * S), (0.0, 1.7 * S)]
    lathe(f'granHat{len(FOOT)}', M['tbStraw'], hat, PL.p(cx, cy, h - 0.35), segs=20, smooth=True)
    FOOT.append((cx, cy, r + 0.5))


def low_wall(a, b, h=1.5, gap=None):
    """A low painted wall from a to b: its black foot, white teeth along it, a rounded coping."""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    tx, ty = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx, ny = ty, -tx
    spans = [(0.0, L)] if gap is None else [(0.0, L / 2 - gap / 2), (L / 2 + gap / 2, L)]
    for s0, s1 in spans:
        p0, p1 = (a[0] + tx * s0, a[1] + ty * s0), (a[0] + tx * s1, a[1] + ty * s1)
        poly = [(p0[0] + nx * 0.22, p0[1] + ny * 0.22), (p1[0] + nx * 0.22, p1[1] + ny * 0.22), (p1[0] - nx * 0.22, p1[1] - ny * 0.22), (p0[0] - nx * 0.22, p0[1] - ny * 0.22)]
        K.solid('wall2', poly, -0.2, h)
        K.solid('wall2', [(p0[0] + nx * 0.16, p0[1] + ny * 0.16), (p1[0] + nx * 0.16, p1[1] + ny * 0.16), (p1[0] - nx * 0.16, p1[1] - ny * 0.16),
                          (p0[0] - nx * 0.16, p0[1] - ny * 0.16)], h - 0.05, h + 0.18)
        for side in (1.0, -1.0):
            n = max(1, int((s1 - s0) / 0.6))
            for k in range(n):
                t = s0 + (s1 - s0) * (k + 0.5) / n
                x, y = a[0] + tx * t + side * nx * 0.22, a[1] + ty * t + side * ny * 0.22
                K.relief('black', x, y, side * nx, side * ny, -0.06, 0.04, [(-0.3, -0.2), (0.3, -0.2), (0.3, 0.35), (-0.3, 0.35)])
                K.relief('white', x, y, side * nx, side * ny, -0.06, 0.04, [(-0.28, 0.35), (0.28, 0.35), (0.0, 0.95)])


# ------------------------------------------------------------------ the court
W = rect_house(0.0, 5.0, 9.0, 6.0, 0.0, h=3.5, door_side=-1.0, role='wall2', seed=1)          # the chief's long house
for k in range(4):                                                    # the chief's house: a frieze of white lozenges along its front
    x, y = W(-3.2 + 2.1 * k, -3.0)
    K.relief('white', x, y, 0.0, -1.0, -0.06, 0.06, [(0.0, 2.1), (0.45, 2.45), (0.0, 2.8), (-0.45, 2.45)])
round_house(-3.5, -6.5, 2.2, door=math.radians(-100), seed=0)
round_house(4.0, -8.5, 2.0, door=math.radians(-80), seed=1)
round_house(-12.0, -4.5, 2.3, door=math.radians(-60), seed=1)
round_house(12.5, 6.5, 2.2, door=math.radians(-130), seed=0)
round_house(-6.5, 12.5, 2.1, door=math.radians(-80), seed=0)
round_house(6.0, 13.5, 2.2, door=math.radians(-100), seed=1)
round_house(14.5, -7.5, 1.9, door=math.radians(-120), seed=0)
eight_house(-9.5, 4.0, math.radians(20.0), 2.5, 3.0, seed=0)
eight_house(8.5, 0.5, math.radians(-30.0), 2.4, 2.9, seed=1)
rect_house(-14.5, 9.0, 5.0, 4.0, math.radians(15.0), door_side=-1.0, seed=0)
rect_house(10.0, -13.0, 5.0, 3.8, math.radians(-20.0), door_side=-1.0, seed=1)
for gx, gy, gr in ((-16.5, 0.0, 1.3), (17.0, 1.5, 1.3), (-1.0, 16.5, 1.2), (-13.5, -10.5, 1.2)):
    granary(gx, gy, gr)
low_wall((-5.5, -7.2), (-10.0, -5.4))
low_wall((-1.4, -7.4), (2.1, -8.6), gap=1.6)
low_wall((5.9, -8.6), (12.7, -7.9))
low_wall((13.4, -5.7), (10.3, -1.6))
low_wall((-10.6, -2.4), (-10.7, 1.6))
low_wall((-12.3, 5.9), (-13.6, 6.9))
low_wall((-12.0, 10.0), (-8.4, 12.0))
low_wall((-4.4, 12.8), (3.8, 13.4))
low_wall((8.0, 12.6), (11.3, 8.4))
low_wall((11.6, 4.5), (10.2, 2.4))
# ladders up to the roofs: a forked log, notched
for (bx, by), (tx, ty) in (((-1.6, -9.6), (-2.4, -8.3)), ((-13.6, -7.9), (-13.1, -6.4)), ((3.0, 1.0), (2.6, 1.9)), ((14.5, 9.7), (13.6, 8.3)),
                           ((10.8, -16.3), (10.4, -14.8))):
    beam('wood', (bx, by, 0.0), (tx, ty, H + 0.5), 0.26)
    for k in range(1, 6):
        t = k / 6.0
        px, py = bx + (tx - bx) * t, by + (ty - by) * t
        K.blob('wood', px, py, (H + 0.5) * t, 0.16, 0.6)
# on the roofs: sorghum drying on mats, pots
for cx, cy, w, z in ((-3.5, -6.5, 1.6, H), (-12.0, -4.5, 1.8, H), (0.0, 5.0, 3.0, 3.5), (6.0, 13.5, 1.5, H), (-8.1, 4.5, 1.4, H)):
    K.solid('sorghum', circle(cx, cy, w * 0.5, 14), z, z + 0.12)
for cx, cy in ((4.0, -8.5), (12.5, 6.5), (-6.5, 12.5), (-1.5, 6.5), (2.5, 3.5)):
    z = 3.5 if abs(cy - 5.0) < 3.1 and abs(cx) < 4.5 else H
    lathe(f'pot{cx}{cy}', M['tbPot'], [(0.25 * S, 0.0), (0.38 * S, 0.25 * S), (0.3 * S, 0.5 * S), (0.18 * S, 0.6 * S), (0.2 * S, 0.68 * S), (0.0, 0.68 * S)],
          PL.p(cx, cy, z), segs=12, smooth=True)

# ------------------------------------------------------------------ round the court: grass at the edge, shea trees behind, people
BACK = (math.sin(math.radians(32.0)), math.cos(math.radians(32.0)))


def clear_of_court(x, y, g):
    return all(math.hypot(x / S - fx, y / S - fy) > fr + g for fx, fy, fr in FOOT)


def behind(x, y):
    r = math.hypot(x, y)
    if r < 1e-6 or not clear_of_court(x, y, 1.5):
        return -1.0
    return min(r - 17.0 * S, 1.47 - r, ((x * BACK[0] + y * BACK[1]) / r - 0.2) * 0.3) * 10.0


def edge(x, y):
    r = math.hypot(x, y)
    if not clear_of_court(x, y, 1.0):
        return -1.0
    return min(r - 16.5 * S, 1.47 - r) * 10.0


wood(None, behind, kind='broadleaf', size=0.17, density=1.0, cap=14, seed=1400, gaps=0.2)
grass_drifts(None, edge, size=0.045, density=0.9, cap=170, seed=1401, colours=('#a39a52', '#b6a65c', '#8a8f48'))
SPOTS = []
for _ in range(4000):
    if len(SPOTS) >= 16:
        break
    x, y = rng.uniform(-17.0, 17.0), rng.uniform(-18.0, 14.0)
    if math.hypot(x, y) > PL.reach - 2.0 or not clear_of_court(x * S, y * S, 0.8) or any(math.hypot(x - p, y - q) < 2.2 for p, q in SPOTS):
        continue
    SPOTS.append((x, y))
K.people(SPOTS, PL.people_scale(1.5), seed=1400)

K.build({'wall': M['tbWall'], 'wall2': M['tbWall2'], 'black': M['tbBlack'], 'white': M['tbWhite'], 'dark': M['tbDark'], 'wood': M['tbWood'],
         'stone': M['rock'], 'sorghum': M['tbSorghum']})
render('tiebele')
