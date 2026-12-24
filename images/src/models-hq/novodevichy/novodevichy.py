# The Novodevichy Convent in Moscow in the high-quality look (hq.py, parts.py, scenery.py), laid out in
# metres (its walls drawn closer in, its bell tower lower than its 72 metres). The red brick walls run
# round it with a white plinth, a frieze of little white arches and a white string course under their
# swallowtail merlons, slits in the merlons and a blind arcade along their inner side; round towers at
# the corners and square ones between, each with its gallery of arches and a white openwork crown of
# pinnacles round a white tent. Inside stands the white Smolensk Cathedral on its arcaded podium: lesenes
# into bays, two tiers of windows, a semicircular zakomara over every bay, three apses, and five tall
# drums with their arcading, the middle dome gilded and the four round it green-grey. The tall bell tower
# steps up from its square base in five octagonal tiers, white columns at their corners, belfry arches
# and balustrades, to a gilded dome; the red and white gate church of the Transfiguration rises over the
# front wall with its scallop gables and five gilded domes; the refectory with the Church of the
# Assumption and the Lopukhina chambers behind, trees in groups in the grounds. In front, the path along
# the wall and the pond on its lawn, its soft banks with sedges, willows and swans; woods round about.
# Run: blender -b --factory-startup -P novodevichy.py -- novodevichy-1024.png 1024 novodevichy.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts
from mathutils import noise

setup(base=False)

PL = Plan(0.0215)
S = PL.S
K = Kit(PL)
RIN = (PLINTH_R - 0.01) / S                                            # where the ground tile's top meets its rounded edge, in metres
WL = -0.5                                                              # the pond's level


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def nz(a, b, c):
    return noise.noise(Vector((a, b, c)))


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def edges(outline):
    """Each edge of an anticlockwise outline with its length, its direction and its outward normal."""
    for (ax, ay), (bx, by) in zip(outline, outline[1:] + outline[:1]):
        length = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / length, (by - ay) / length
        yield ax, ay, bx, by, length, ux, uy, uy, -ux


def seg_d(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def inside(poly, px, py):
    hit = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > py) != (by > py) and px < ax + (py - ay) * (bx - ax) / (by - ay):
            hit = not hit
    return hit


def half_disc(r, z, n=12):
    return [(r * math.cos(math.pi * k / n), z + r * math.sin(math.pi * k / n)) for k in range(n + 1)]


def ring(name, mat, x, y, r, z0, z1, segs=40):
    lathe(name, M[mat], [(r * S, 0.0), (r * S, (z1 - z0) * S)], PL.p(x, y, z0), segs=segs)


# ------------------------------------------------------------------ materials
M['ndRed'] = cavity(material('ndRed', '#a5402f', 0.85, vary='#92372a', vary_scale=1.0 / (1.6 * S), bump=0.25, bump_scale=1.0 / (0.07 * S)), 0.03, 0.7)
M['ndWhite'] = cavity(material('ndWhite', '#ebe6db', 0.8, vary='#dcd6c9', vary_scale=1.0 / (2.0 * S), bump=0.12, bump_scale=1.0 / (0.06 * S)), 0.03, 0.75)
M['ndTrim'] = cavity(material('ndTrim', '#f6f3eb', 0.75, vary='#ebe7de', vary_scale=1.0 / (1.5 * S), bump=0.1, bump_scale=1.0 / (0.05 * S)), 0.02, 0.8)
M['ndStone'] = material('ndStone', '#d3ccbe', 0.85, vary='#c4bdaf', vary_scale=1.0 / (0.8 * S), bump=0.3, bump_scale=1.0 / (0.05 * S))
M['ndRecess'] = material('ndRecess', '#82301f', 0.85, vary='#762b1d', vary_scale=1.0 / (0.6 * S))
M['ndWRecess'] = material('ndWRecess', '#d2cabb', 0.85)
M['ndRoof'] = material('ndRoof', '#5f786b', 0.5, vary='#566e61', vary_scale=1.0 / (1.5 * S), bump=0.1, bump_scale=1.0 / (0.3 * S), metallic=0.2)
M['ndGold'] = material('ndGold', '#dcab40', 0.26, vary='#c99a33', vary_scale=1.0 / S, metallic=0.9)
M['ndDome'] = material('ndDome', '#6f8d81', 0.4, vary='#65827a', vary_scale=1.0 / S, metallic=0.35, coat=0.2)
M['ndDoor'] = material('ndDoor', '#5a3b27', 0.7)
M['ndWater'] = material('ndWater', '#4d6c60', 0.32, vary='#46645a', vary_scale=1.0 / (6.0 * S), bump=0.03, bump_scale=1.0 / (0.8 * S))
M['ndSwan'] = material('ndSwan', '#f6f4ee', 0.6)


# ------------------------------------------------------------------ the plan: the walls, the pond
WALL = [(-44.0, -16.0), (42.0, -16.0), (52.0, 12.0), (32.0, 44.0), (-28.0, 46.0), (-52.0, 14.0)]   # the outer face, anticlockwise
ZW, TH = 9.0, 3.0                                                      # the walls' height to the walk, their thickness
GX, GY0, GY1 = -8.0, -21.0, -9.0                                       # the gate church: its middle, its front and back


def wall_d(x, y):
    """How far (m) from the walls' outer face, positive outside the convent."""
    d = min(seg_d(x, y, ax, ay, bx, by) for (ax, ay), (bx, by) in zip(WALL, WALL[1:] + WALL[:1]))
    return -d if inside(WALL, x, y) else d


PX, PY, AX, AY = -6.0, -42.5, 30.0, 11.0                               # the pond: its middle and half-sizes
POND = []
for k in range(96):
    t = 2 * math.pi * k / 96
    c, s_ = math.cos(t), math.sin(t)
    e = (abs(c) ** 2.6 + abs(s_) ** 2.6) ** (-1.0 / 2.6)
    f = 1.0 + 0.06 * nz(c * 1.5, s_ * 1.5, 6.0) + 0.025 * nz(c * 4.0, s_ * 4.0, 6.5)
    POND.append((PX + AX * c * e * f, PY + AY * s_ * e * f))

GX0, GY0_, GS, GNX, GNY = -42.0, -60.0, 0.5, 149, 73                   # the pond's distance field, on a grid
SDF = []
for j in range(GNY):
    row = []
    for i in range(GNX):
        px, py = GX0 + i * GS, GY0_ + j * GS
        dist = min(seg_d(px, py, ax, ay, bx, by) for (ax, ay), (bx, by) in zip(POND, POND[1:] + POND[:1]))
        row.append(dist if inside(POND, px, py) else -dist)
    SDF.append(row)


def pond_d(x, y):
    """How far (m) into the pond (negative on land)."""
    fx, fy = (x - GX0) / GS, (y - GY0_) / GS
    if not (0.0 <= fx < GNX - 1 and 0.0 <= fy < GNY - 1):
        return -9.0
    i, j = int(fx), int(fy)
    tx, ty = fx - i, fy - j
    a = SDF[j][i] + (SDF[j][i + 1] - SDF[j][i]) * tx
    b = SDF[j + 1][i] + (SDF[j + 1][i + 1] - SDF[j + 1][i]) * tx
    return a + (b - a) * ty


# the paths, as (from, to, half-width), and the paved squares round the buildings
PATHS = [((-8.0, -12.0), (-15.25, 3.5), 2.0), ((-15.0, 3.0), (18.0, 3.0), 1.6), ((26.0, 12.0), (16.0, 26.0), 1.5), ((-30.0, -5.0), (-17.0, 3.0), 1.3),
         ((GX, -26.0), (GX, -20.0), 3.0)]
SQUARES = [(-29.0, 4.0, 7.0, 34.5), (18.0, -4.0, 34.0, 12.0), (2.0, 25.5, 30.0, 28.0)]


def on_path(x, y, grow=0.0):
    e = 0.3 * nz(x * 0.3, y * 0.3, 8.0)
    if wall_d(x, y) > 0.0 and -23.5 - grow < y + e < -19.0 + grow:     # the path along the front wall
        return True
    if any(seg_d(x, y, ax, ay, bx, by) < hw + grow + e for (ax, ay), (bx, by), hw in PATHS):
        return True
    return any(x0 - grow < x < x1 + grow and y0 - grow < y < y1 + grow for x0, y0, x1, y1 in SQUARES)


# ------------------------------------------------------------------ the ground: the lawns, the pond's soft banks and its bed
def bed(d):
    return WL + 0.05 - 0.35 * smooth(d / 0.8) - 0.8 * smooth(d / 4.0)


def ground(x, y):
    d = pond_d(x, y)
    if d > 0.0:
        return bed(d)
    out = smooth((wall_d(x, y) - 5.0) / 8.0) * smooth((RIN - math.hypot(x, y)) / 8.0)
    lawn = 0.35 * nz(x * 0.045, y * 0.045, 2.0) * out + 0.03 * nz(x * 0.5, y * 0.5, 4.0)
    return WL + 0.05 + (lawn - WL - 0.05) * smooth(-d / 3.0)


class Ground(Land):
    def pick(self, z, nzv, x, y):
        mx, my = x / S, y / S
        if math.hypot(x, y) > PLINTH_R - 0.03:
            return 0
        d = pond_d(mx, my)
        if d > -0.05:
            return self.i['bed']
        if d > -0.6 + 0.2 * nzv:
            return self.i['mud']
        if on_path(mx, my):
            return self.i['pave']
        return 0


land = Ground(base=lambda x, y: ground(x / S, y / S) * S, grass=('#6a9a44', '#75a24b'), earth='#76603f')
land.i = {'pave': land.mat(material('ndPave', '#bdb4a3', 0.9, vary='#ada493', vary_scale=1.0 / (1.2 * S), bump=0.3, bump_scale=1.0 / (0.06 * S))),
          'mud': land.mat(material('ndMud', '#6c6448', 0.9, vary='#5e573f', vary_scale=1.0 / (0.6 * S), bump=0.3, bump_scale=1.0 / (0.05 * S))),
          'bed': land.mat(material('ndBed', '#4a4b3a', 0.9))}
land.build()

K.solid('water', [(PX + (x - PX) * 1.03 + (0.8 if x > PX else -0.8), y + (0.8 if y > PY else -0.8)) for x, y in POND], WL - 0.4, WL)
for k, (x, y) in enumerate(((-13.0, -44.0), (-9.5, -46.5), (7.0, -40.5))):     # swans
    K.blob('swan', x, y, WL + 0.25, 0.55, 0.55)
    K.blob('swan', x - 0.45, y + 0.1, WL + 0.95, 0.16, 3.2)
    K.blob('swan', x - 0.6, y + 0.12, WL + 1.35, 0.17, 1.2)


# ------------------------------------------------------------------ the towers
def onion(name, mat, x, y, z0, r, h):
    """An onion dome at (x, y, z0), its gilt cross over it."""
    lathe(name, mat, [(rr * S, zz * S) for rr, zz in ((r * 0.78, 0.0), (r * 1.02, h * 0.16), (r * 1.06, h * 0.3), (r * 0.94, h * 0.47), (r * 0.62, h * 0.66),
                                                      (r * 0.3, h * 0.82), (r * 0.12, h * 0.93), (r * 0.05, h))], PL.p(x, y, z0), segs=36, smooth=True)
    c = h * 0.45
    bar(name + 'Cross', M['ndGold'], PL.p(x, y, z0 + h - 0.2), PL.p(x, y, z0 + h + c * 1.4), 0.07 * c * S)
    bar(name + 'CrossArm', M['ndGold'], PL.p(x - c * 0.32, y, z0 + h + c * 0.95), PL.p(x + c * 0.32, y, z0 + h + c * 0.95), 0.06 * c * S)
    bar(name + 'CrossTop', M['ndGold'], PL.p(x - c * 0.14, y, z0 + h + c * 1.22), PL.p(x + c * 0.14, y, z0 + h + c * 1.22), 0.05 * c * S)
    bar(name + 'CrossFoot', M['ndGold'], PL.p(x - c * 0.2, y, z0 + h + c * 0.38), PL.p(x + c * 0.2, y, z0 + h + c * 0.55), 0.05 * c * S)


def drum(name, x, y, z0, z1, r, wall, n=8):
    """A drum: lesenes, round-headed windows between them, an arcade frieze under its cornice."""
    ring(name, wall, x, y, r, z0, z1)
    ring(name + 'Foot', 'ndTrim', x, y, r + 0.25, z0, z0 + 0.5)
    for k in range(n):
        a = 2 * math.pi * k / n
        c, s_ = math.cos(a), math.sin(a)
        K.relief('trim', x + r * c, y + r * s_, c, s_, -0.15, 0.16, [(-0.15 * r, z0 + 0.5), (0.15 * r, z0 + 0.5), (0.15 * r, z1 - 1.2), (-0.15 * r, z1 - 1.2)])
        c, s_ = math.cos(a + math.pi / n), math.sin(a + math.pi / n)
        win(x + r * c, y + r * s_, z0 + (z1 - z0) * 0.28, 0.2 * r, (z1 - z0) * 0.36, c, s_, m=0.12 + 0.03 * r, out=0.26, sill=False)
    m = n * 2
    w = 2 * math.pi * r / m
    for k in range(m):
        a = 2 * math.pi * (k + 0.5) / m
        c, s_ = math.cos(a), math.sin(a)
        K.relief('trim', x + r * c, y + r * s_, c, s_, -0.1, 0.2, [(u, z1 - 1.05 + v) for u, v in Kit.arch_band(w, 0.65, w - 0.2, 0.52, 'round')])
    lathe(name + 'Cornice', M['ndTrim'], [((r + 0.2) * S, 0.0), ((r + 0.2) * S, 0.3 * S), ((r + 0.42) * S, 0.3 * S), ((r + 0.42) * S, 0.55 * S), (0.0, 0.55 * S)],
          PL.p(x, y, z1 - 0.5), segs=40)


def arch(x, y, z, w, h, nx, ny, role='trim', band=0.4, out=0.36, dark='dark'):
    """An open arch: its dark opening, the band of its arch standing proud round it."""
    K.opening(dark, x, y, z, w, h, nx, ny, 'round', 0.3)
    K.relief(role, x, y, nx, ny, -0.2, out, [(u, z + v) for u, v in Kit.arch_band(w + 2 * band, h + band, w, h, 'round')])


def crown(name, pts, z, tent, hc=2.2):
    """A tower's white openwork crown on the outline pts at z: an arcaded parapet hc high, its arches
    set back in their bands, pinnacles at its corners and between, a white tent `tent` high inside, a
    gilt ball and spike."""
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    K.solid('trim', pts, z - 0.05, z + hc)
    K.band('trim', pts, z + hc - 0.25, z + hc, 0.15)
    for ax, ay, bx, by, length, ux, uy, nx, ny in edges(pts):
        n = max(1, round(length / 1.2))
        for k in range(n):
            t = (k + 0.5) / n
            arch(ax + (bx - ax) * t, ay + (by - ay) * t, z + 0.3, length / n * 0.58, hc - 0.75, nx, ny, band=0.14, out=0.24)
        for t in (0.0, 0.5):
            px, py = ax + (bx - ax) * t, ay + (by - ay) * t
            K.box('trim', px - 0.3, py - 0.3, px + 0.3, py + 0.3, z + hc - 0.1, z + hc + 0.45)
            K.polygon_roof('trim', [(px - 0.3, py - 0.3), (px + 0.3, py - 0.3), (px + 0.3, py + 0.3), (px - 0.3, py + 0.3)], (px, py, z + hc + 2.5), z + hc + 0.45)
    inner = offset_outline(pts, -0.45)
    K.polygon_roof('trim', inner, (cx, cy, z + hc + tent), z + hc - 0.05)
    lathe(name + 'Ball', M['ndGold'], [(0.0, 0.0), (0.42 * S, 0.25 * S), (0.42 * S, 0.6 * S), (0.0, 0.85 * S)], PL.p(cx, cy, z + hc - 0.15 + tent), segs=12, smooth=True)
    bar(name + 'Spike', M['ndGold'], PL.p(cx, cy, z + hc + 0.6 + tent), PL.p(cx, cy, z + hc + 2.0 + tent), 0.09 * S)


def polygon(cx, cy, r, n, a0=0.0):
    return [(cx + r * math.cos(a0 + 2 * math.pi * k / n), cy + r * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]


def round_tower(name, x, y, r=4.2, h=15.5):
    """A corner tower: red, its white plinth and bands, slits, a frieze of little arches under its
    cornice, an arcaded gallery stage and the white crown."""
    ring(name, 'ndRed', x, y, r, -0.3, h)
    ring(name + 'Plinth', 'ndTrim', x, y, r + 0.25, -0.3, 1.1)
    ring(name + 'Band', 'ndTrim', x, y, r + 0.18, h * 0.5 - 0.2, h * 0.5 + 0.2)
    n = 18
    w = 2 * math.pi * r / n
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        c, s_ = math.cos(a), math.sin(a)
        K.relief('trim', x + r * c, y + r * s_, c, s_, -0.15, 0.18, [(u, h - 1.7 + v) for u, v in Kit.arch_band(w, 0.95, w - 0.3, 0.8, 'round')])
        K.opening('recess', x + r * c, y + r * s_, h - 1.7, w - 0.3, 0.8, c, s_, 'round', 0.12)
    for k in range(10):
        a = 2 * math.pi * (k + 0.25) / 10
        c, s_ = math.cos(a), math.sin(a)
        for z in (3.2, 9.4):
            K.opening('dark', x + r * c, y + r * s_, z, 0.3, 1.3, c, s_, 'rect', 0.24)
    ring(name + 'Cornice', 'ndTrim', x, y, r + 0.35, h - 0.6, h - 0.2)
    ring(name + 'Cornice2', 'ndTrim', x, y, r + 0.6, h - 0.25, h + 0.05)
    r2 = r * 0.8
    ring(name + 'Stage', 'ndRed', x, y, r2, h - 0.1, h + 3.4)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        c, s_ = math.cos(a), math.sin(a)
        K.opening('dark', x + r2 * c, y + r2 * s_, h + 0.6, 1.1, 2.0, c, s_, 'round', 0.3)
        K.relief('trim', x + r2 * c, y + r2 * s_, c, s_, -0.15, 0.2, [(u, h + 0.6 + v) for u, v in Kit.arch_band(1.6, 2.3, 1.1, 2.0, 'round')])
    ring(name + 'StageCornice', 'ndTrim', x, y, r2 + 0.4, h + 3.0, h + 3.45)
    crown(name, polygon(x, y, r2 * 0.92, 8, math.pi / 8), h + 3.45, 3.4)


def square_tower(name, cx, cy, a, hs=3.4, h=13.5):
    """A middle tower straddling the wall, turned to it: red, its white plinth, bands and corner
    lesenes, slits, an arched frieze, a gallery stage and the white crown."""
    ex, ey = math.cos(a), math.sin(a)

    def at(lx, ly):
        return (cx + ex * lx - ey * ly, cy + ey * lx + ex * ly)

    body = [at(-hs, -hs), at(hs, -hs), at(hs, hs), at(-hs, hs)]
    K.solid('red', body, -0.3, h)
    K.band('trim', body, -0.3, 1.1, 0.25)
    K.band('trim', body, h * 0.5 - 0.2, h * 0.5 + 0.2, 0.2)
    K.band('trim', body, h - 0.6, h - 0.2, 0.35)
    K.band('trim', body, h - 0.25, h + 0.05, 0.6)
    for ax, ay, bx, by, length, ux, uy, nx, ny in edges(body):
        K.arch_frieze(ax + ux * 0.5, ay + uy * 0.5, bx - ux * 0.5, by - uy * 0.5, h - 0.75, 5, 0.9, 'trim', 'recess')
        for t in (0.0, 1.0):
            px, py = ax + (bx - ax) * t - ux * (2 * t - 1) * 0.45, ay + (by - ay) * t - uy * (2 * t - 1) * 0.45
            K.relief('trim', px, py, nx, ny, -0.2, 0.22, [(-0.45, 1.1), (0.45, 1.1), (0.45, h - 0.6), (-0.45, h - 0.6)])
        mx, my = (ax + bx) / 2, (ay + by) / 2
        for z in (3.2, 8.6):
            K.opening('dark', mx, my, z, 0.32, 1.4, nx, ny, 'rect', 0.24)
    stage = [at(-hs * 0.8, -hs * 0.8), at(hs * 0.8, -hs * 0.8), at(hs * 0.8, hs * 0.8), at(-hs * 0.8, hs * 0.8)]
    K.solid('red', stage, h - 0.1, h + 3.2)
    for ax, ay, bx, by, length, ux, uy, nx, ny in edges(stage):
        for t in (0.3, 0.7):
            px, py = ax + (bx - ax) * t, ay + (by - ay) * t
            K.opening('dark', px, py, h + 0.6, 1.0, 1.9, nx, ny, 'round', 0.3)
            K.relief('trim', px, py, nx, ny, -0.15, 0.2, [(u, h + 0.6 + v) for u, v in Kit.arch_band(1.5, 2.2, 1.0, 1.9, 'round')])
    K.band('trim', stage, h + 2.8, h + 3.25, 0.4)
    crown(name, [at(-hs * 0.75, -hs * 0.75), at(hs * 0.75, -hs * 0.75), at(hs * 0.75, hs * 0.75), at(-hs * 0.75, hs * 0.75)], h + 3.25, 3.0)


TOWERS = []                                                            # (x, y, how far along the wall it reaches)
for k, (x, y) in enumerate(WALL):
    round_tower(f'corner{k}', x, y)
    TOWERS.append((x, y, 4.8))
for k, (w, t) in enumerate(((0, 14.0 / 86.0), (2, 0.5), (3, 0.5), (4, 0.5))):
    (ax, ay), (bx, by) = WALL[w], WALL[(w + 1) % len(WALL)]
    length = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / length, (by - ay) / length
    px, py = ax + (bx - ax) * t - uy, ay + (by - ay) * t + ux            # a metre in from the wall's outer face
    square_tower(f'middle{k}', px, py, math.atan2(uy, ux))
    TOWERS.append((px, py, 4.0))


def win(x, y, z, w, h, nx, ny, shape='round', frame='trim', glass='glass', m=0.25, out=0.35, sill=True):
    """A window set back in its frame: the glass, the frame standing proud round it, a sill."""
    K.opening(glass, x, y, z, w, h, nx, ny, shape, 0.2)
    K.relief(frame, x, y, nx, ny, -0.15, out, [(u, z + v) for u, v in Kit.arch_band(w + 2 * m, h + m, w, h, shape)])
    if sill:
        hw = w / 2 + m + 0.15
        K.relief(frame, x, y, nx, ny, -0.15, out + 0.12, [(-hw, z - 0.25), (hw, z - 0.25), (hw, z), (-hw, z)])


# ------------------------------------------------------------------ the walls: plinth, the frieze of little arches, the string course, merlons; the arcade inside
MERLON = [(-0.8, ZW - 0.1), (0.8, ZW - 0.1), (0.8, ZW + 2.0), (0.32, ZW + 2.0), (0.0, ZW + 1.3), (-0.32, ZW + 2.0), (-0.8, ZW + 2.0)]
GATE = (GX - 7.4, GX + 7.4)
for w, ((ax, ay), (bx, by)) in enumerate(zip(WALL, WALL[1:] + WALL[:1])):
    length = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / length, (by - ay) / length
    nx, ny = uy, -ux
    K.solid('red', [(ax, ay), (bx, by), (bx - nx * TH, by - ny * TH), (ax - nx * TH, ay - ny * TH)], -0.3, ZW)
    cuts = []
    for tx, ty, reach in TOWERS:
        u = (tx - ax) * ux + (ty - ay) * uy
        v = (tx - ax) * nx + (ty - ay) * ny
        if -6.0 < v < 6.0 and -reach < u < length + reach:
            cuts.append((u - reach, u + reach))
    if w == 0:
        cuts.append((GATE[0] - ax, GATE[1] - ax))
    cuts.sort()
    spans, u0 = [], 0.0
    for c0, c1 in cuts:
        if c0 > u0 + 1.0:
            spans.append((u0, c0))
        u0 = max(u0, c1)
    if length > u0 + 1.0:
        spans.append((u0, length))
    for s0, s1 in spans:
        sl = s1 - s0
        mx, my = ax + ux * (s0 + s1) / 2, ay + uy * (s0 + s1) / 2
        el = sl / 2 + 1.0                                              # the plinth and the string course run on into the towers
        K.relief('trim', mx, my, nx, ny, -0.2, 0.25, [(-el, -0.3), (el, -0.3), (el, 1.0), (-el, 1.0)])
        K.relief('trim', mx, my, nx, ny, -0.2, 0.32, [(-el, ZW - 1.0), (el, ZW - 1.0), (el, ZW - 0.6), (-el, ZW - 0.6)])
        x0, y0, x1, y1 = ax + ux * s0, ay + uy * s0, ax + ux * s1, ay + uy * s1
        K.arch_frieze(x0, y0, x1, y1, ZW - 1.0, max(2, round(sl / 1.25)), 0.85, 'trim', 'recess')
        n = max(1, int(sl / 2.4))
        for k in range(n):
            u = -sl / 2 + sl * (k + 0.5) / n
            px, py = mx + ux * u, my + uy * u
            K.relief('red', px, py, nx, ny, -0.85, 0.06, MERLON)
            K.opening('dark', px + nx * 0.06, py + ny * 0.06, ZW + 0.3, 0.22, 0.75, nx, ny, 'rect', 0.12)
        n = max(1, round((sl - 2.0) / 3.6))                           # the blind arcade along the inner side
        for k in range(n):
            u = -sl / 2 + 1.0 + (sl - 2.0) * (k + 0.5) / n
            px, py = mx + ux * u - nx * TH, my + uy * u - ny * TH
            K.opening('recess', px, py, 0.6, 2.4, 5.2, -nx, -ny, 'round', 0.16)
            K.relief('red', px, py, -nx, -ny, -0.2, 0.32, [(v, 0.6 + z) for v, z in Kit.arch_band(3.2, 5.6, 2.4, 5.2, 'round')])


# ------------------------------------------------------------------ the gate church of the Transfiguration over the front wall
GCY = (GY0 + GY1) / 2
GO = rect(GX - 7.0, GY0, GX + 7.0, GY1)
K.box('red', GX - 7.0, GY0, GX + 7.0, GY1, -0.3, 16.0)
K.band('trim', GO, -0.3, 1.0, 0.25)
K.band('trim', GO, 7.3, 7.7, 0.3)
K.band('trim', GO, 7.65, 8.0, 0.5)
K.cornice('trim', GO, 16.3, out=0.7, h=1.0)


def shell(x, y, nx, ny, r, z):
    """A scallop gable: a red half-disc in its white rim, white ribs fanning from a white boss."""
    K.relief('red', x, y, nx, ny, -1.4, 0.05, half_disc(r - 0.3, z))
    K.relief('trim', x, y, nx, ny, -1.5, 0.22, half_disc(r, z) + list(reversed(half_disc(r - 0.35, z))))
    for j in range(1, 6):
        a = math.pi * j / 6
        c, s_ = math.cos(a), math.sin(a)
        K.relief('trim', x, y, nx, ny, -0.1, 0.15, [(0.45 * c + 0.07 * s_, z + 0.45 * s_ - 0.07 * c), ((r - 0.32) * c + 0.07 * s_, z + (r - 0.32) * s_ - 0.07 * c),
                                                    ((r - 0.32) * c - 0.07 * s_, z + (r - 0.32) * s_ + 0.07 * c), (0.45 * c - 0.07 * s_, z + 0.45 * s_ + 0.07 * c)])
    K.relief('trim', x, y, nx, ny, -0.1, 0.18, half_disc(0.5, z))


for ax, ay, bx, by, length, ux, uy, nx, ny in edges(GO):
    across = abs(ny) > 0.5
    n = 3 if across else 2
    K.pilasters(ax + ux * 0.4, ay + uy * 0.4, bx - ux * 0.4, by - uy * 0.4, 1, 1.0, 7.3, w=0.8, out=0.35, role='trim')
    K.pilasters(ax + ux * 0.4, ay + uy * 0.4, bx - ux * 0.4, by - uy * 0.4, n, 8.0, 15.3, w=0.7, out=0.35, role='trim')
    for k in range(n):
        t = (k + 0.5) / n
        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
        win(px, py, 9.6, 1.4, 3.1, nx, ny)
        K.relief('trim', px, py, nx, ny, -0.1, 0.5, [(-1.3, 13.2), (1.3, 13.2), (0.0, 14.1)])
        shell(px, py, nx, ny, 2.0 if across else 2.3, 16.3)
    if across:
        mx, my = (ax + bx) / 2, (ay + by) / 2
        arch(mx, my, 0.0, 3.6, 5.6, nx, ny, band=0.45)
        for s in (-1, 1):
            win(mx + ux * s * 4.2, my + uy * s * 4.2, 1.6, 1.1, 3.0, nx, ny, glass='recess', sill=False)
K.hip('roof', GX - 6.8, GY0 + 0.2, GX + 6.8, GY1 - 0.2, 16.25, 2.6, over=0.2)
drum('gateDrum', GX, GCY, 17.6, 22.6, 1.6, 'ndRed', n=8)
onion('gateDome', M['ndGold'], GX, GCY, 22.6, 1.8, 4.4)
for sx in (-1, 1):
    for sy in (-1, 1):
        drum(f'gateDrum{sx}{sy}', GX + sx * 4.4, GCY + sy * 3.4, 17.0, 20.6, 1.0, 'ndRed', n=6)
        onion(f'gateDome{sx}{sy}', M['ndGold'], GX + sx * 4.4, GCY + sy * 3.4, 20.6, 1.15, 2.9)


# ------------------------------------------------------------------ the Smolensk Cathedral on its podium
CX0, CY0, CX1, CY1 = -25.0, 10.0, 1.0, 30.0
CCX, CCY = (CX0 + CX1) / 2, (CY0 + CY1) / 2
ZP, ZC = 2.6, 17.0
POD = rect(CX0 - 2.5, CY0 - 2.5, CX1 + 4.5, CY1 + 2.5)
SX0, SX1 = -17.25, -13.25                                              # the stair up to the podium
K.solid('stone', POD, -0.3, ZP)
K.band('trim', POD, ZP - 0.35, ZP + 0.05, 0.2)
for e, (ax, ay, bx, by, length, ux, uy, nx, ny) in enumerate(edges(POD)):
    n = max(2, round((length - 2.0) / 3.1))
    for k in range(n):
        t = (k + 0.5) / n
        px, py = ax + ux + (bx - ax - 2 * ux) * t, ay + uy + (by - ay - 2 * uy) * t
        if not (e == 0 and SX0 - 1.0 < px < SX1 + 1.0):
            arch(px, py, 0.35, 1.7, 1.5, nx, ny, band=0.3, out=0.3)
    inner = [(ax + ux * 0.6 - nx * 0.4, ay + uy * 0.6 - ny * 0.4), (bx - ux * 0.6 - nx * 0.4, by - uy * 0.6 - ny * 0.4)]
    if e == 0:                                                         # the front's balustrade leaves the stair's head open
        K.parapet([inner[0], (SX0 - 0.3, inner[0][1])], ZP + 0.05, h=0.9, spacing=0.8, role='trim')
        K.parapet([(SX1 + 0.3, inner[0][1]), inner[1]], ZP + 0.05, h=0.9, spacing=0.8, role='trim')
    else:
        K.parapet(inner, ZP + 0.05, h=0.9, spacing=0.8, role='trim')
for i in range(6):
    K.box('stone', SX0, CY0 - 2.5 - (i + 1) * 0.6, SX1, CY0 - 2.5 - i * 0.6, -0.3, ZP * (6 - i) / 7)
for s in (SX0 - 0.35, SX1):                                            # the stair's cheeks
    K.prism_y('trim', CY0 - 2.5 - 3.7, CY0 - 2.45, [(s, -0.3), (s + 0.35, -0.3), (s + 0.35, ZP + 0.4), (s, ZP + 0.4)])

BODY = rect(CX0, CY0, CX1, CY1)
K.box('white', CX0, CY0, CX1, CY1, ZP - 0.3, ZC)
K.band('trim', BODY, ZP - 0.3, ZP + 0.9, 0.3)
K.band('trim', BODY, ZC - 0.6, ZC - 0.2, 0.35)
K.band('trim', BODY, ZC - 0.25, ZC + 0.05, 0.55)
for e, (ax, ay, bx, by, length, ux, uy, nx, ny) in enumerate(edges(BODY)):
    bays = 4 if abs(ny) > 0.5 else 3
    bw = length / bays
    K.pilasters(ax + ux * 0.55, ay + uy * 0.55, bx - ux * 0.55, by - uy * 0.55, bays, ZP + 0.9, ZC - 0.6, w=1.1, out=0.3, role='trim', capitals=False)
    for k in range(bays):
        t = (k + 0.5) / bays
        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
        door = (e == 0 and k == 1) or (e == 3 and k == 1)
        if nx < 0.5:
            if not door:
                win(px, py, ZP + 2.6, 1.2, 3.4, nx, ny)
            win(px, py, ZP + 8.4, 1.05, 2.8, nx, ny)
        r = bw / 2 - 0.15
        K.relief('white', px, py, nx, ny, -2.5, 0.04, half_disc(r, ZC - 0.05, 16))
        K.relief('trim', px, py, nx, ny, -2.6, 0.32, half_disc(r + 0.25, ZC - 0.05, 16) + list(reversed(half_disc(r - 0.12, ZC - 0.05, 16))))
        win(px, py, ZC + r * 0.28, r * 0.32, r * 0.42, nx, ny, frame='trim', glass='wrecess', m=0.18, out=0.25, sill=False)
K.portal(CX0 + 6.5 * 1.5, CY0, ZP, 1.8, 3.6, 0.0, -1.0, orders=3, shape='round', frame='trim', inner='wrecess', door='door', step=0.45)
K.portal(CX0, CCY, ZP, 1.8, 3.6, -1.0, 0.0, orders=3, shape='round', frame='trim', inner='wrecess', door='door', step=0.45)
for cy, r in ((CCY - 6.5, 2.5), (CCY, 2.9), (CCY + 6.5, 2.5)):
    K.apse(CX1, cy, r, ZP + 9.5, 2.2, 0.0, wall='white', roof='roof', trim='trim', recess='wrecess', bays=3, windows=(0,), frieze=2, plinth=ZP + 0.9)
K.hip('roof', CX0 + 0.3, CY0 + 0.3, CX1 - 0.3, CY1 - 0.3, ZC + 0.02, 5.5, over=0.2)
drum('mainDrum', CCX, CCY, ZC + 3.6, ZC + 11.5, 3.0, 'ndWhite', n=8)
onion('mainDome', M['ndGold'], CCX, CCY, ZC + 11.5, 3.3, 7.6)
for sx in (-1, 1):
    for sy in (-1, 1):
        drum(f'drum{sx}{sy}', CCX + sx * 7.6, CCY + sy * 5.6, ZC + 1.2, ZC + 7.6, 2.0, 'ndWhite', n=8)
        onion(f'dome{sx}{sy}', M['ndDome'], CCX + sx * 7.6, CCY + sy * 5.6, ZC + 7.6, 2.25, 5.2)


# ------------------------------------------------------------------ the bell tower: its square base, then five octagonal tiers
BX, BY, B0 = 26.0, 4.0, 6.0
SQ = rect(BX - B0, BY - B0, BX + B0, BY + B0)
K.solid('red', SQ, -0.3, 13.0)
K.band('trim', SQ, -0.3, 1.0, 0.25)
K.band('trim', SQ, 6.7, 7.1, 0.3)
K.cornice('trim', SQ, 13.3, out=0.6, h=0.9)
for ax, ay, bx, by, length, ux, uy, nx, ny in edges(SQ):
    mx, my = (ax + bx) / 2, (ay + by) / 2
    for t in (0.07, 0.17, 0.83, 0.93):                                 # paired columns at the corners
        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
        K.relief('trim', px, py, nx, ny, -0.2, 0.42, [(-0.3, 1.0), (0.3, 1.0), (0.3, 12.4), (-0.3, 12.4)])
    arch(mx, my, 0.0, 3.4, 5.4, nx, ny, band=0.4)
    win(mx, my, 8.0, 1.5, 2.9, nx, ny)
    K.relief('trim', mx, my, nx, ny, -0.1, 0.5, [(-1.3, 11.3), (1.3, 11.3), (0.0, 12.2)])
K.parapet(offset_outline(SQ, -0.3), 13.3, closed=True, h=0.9, spacing=0.75, role='trim')
TIERS = [(5.0, 13.3, 8.0), (4.3, 21.3, 7.4), (3.65, 28.7, 6.8), (3.05, 35.5, 6.1), (2.5, 41.6, 5.3)]
for k, (a, z0, h) in enumerate(TIERS):
    R = a / math.cos(math.pi / 8)
    OCT = polygon(BX, BY, R, 8, math.pi / 8)
    z1 = z0 + h
    K.solid('red', OCT, z0 - 0.1, z1)
    K.band('trim', OCT, z0 - 0.1, z0 + 0.4, 0.2)
    K.band('trim', OCT, z1 - 0.7, z1 - 0.3, 0.3)
    K.band('trim', OCT, z1 - 0.35, z1, 0.5)
    side = 2 * a * math.tan(math.pi / 8)
    for j in range(8):
        va = math.pi / 8 + j * math.pi / 4
        K.relief('trim', BX + R * math.cos(va), BY + R * math.sin(va), math.cos(va), math.sin(va), -0.3, 0.3,
                 [(-0.28, z0 + 0.4), (0.28, z0 + 0.4), (0.28, z1 - 0.7), (-0.28, z1 - 0.7)])
        fa = (j + 1) * math.pi / 4
        fx, fy, c, s_ = BX + a * math.cos(fa), BY + a * math.sin(fa), math.cos(fa), math.sin(fa)
        if k % 2 == 0:
            arch(fx, fy, z0 + 0.9, side * 0.52, h * 0.6, c, s_, band=0.25, out=0.32)
        else:
            win(fx, fy, z0 + 1.7, side * 0.3, h * 0.42, c, s_, m=0.2, out=0.3)
    if k + 1 < len(TIERS):
        K.parapet(offset_outline(OCT, -0.25), z1, closed=True, h=0.8, spacing=0.7, role='trim')
ZT = TIERS[-1][1] + TIERS[-1][2]
drum('bellDrum', BX, BY, ZT - 0.1, ZT + 3.0, 1.5, 'ndRed', n=6)
onion('bellDome', M['ndGold'], BX, BY, ZT + 3.0, 1.75, 4.4)


# ------------------------------------------------------------------ the refectory and the Church of the Assumption; the Lopukhina chambers
def block(outline, h, front, bays, rows, roof_rise, shape='rect'):
    """A red building with white mouldings: plinth, a string course, its cornice, white lesenes and
    framed windows on the faces whose normals are in `front`, a hipped roof."""
    xs, ys = [p[0] for p in outline], [p[1] for p in outline]
    K.solid('red', outline, -0.3, h)
    K.band('trim', outline, -0.3, 0.9, 0.25)
    K.band('trim', outline, h * 0.5 - 0.2, h * 0.5 + 0.2, 0.25)
    K.cornice('trim', outline, h + 0.2, out=0.6, h=0.8)
    for ax, ay, bx, by, length, ux, uy, nx, ny in edges(outline):
        if (round(nx), round(ny)) not in front:
            continue
        n = max(1, round(length / bays))
        K.pilasters(ax + ux * 0.35, ay + uy * 0.35, bx - ux * 0.35, by - uy * 0.35, n, 0.9, h - 0.6, w=0.6, out=0.3, role='trim', capitals=False)
        for k in range(n):
            t = (k + 0.5) / n
            px, py = ax + (bx - ax) * t, ay + (by - ay) * t
            for r in range(rows):
                z = 1.5 + r * h / rows
                win(px, py, z, 1.2, min(2.2, h / rows - 1.6), nx, ny, shape=shape, m=0.2, out=0.3)
    K.hip('roof', min(xs), min(ys), max(xs), max(ys), h + 0.15, roof_rise, over=0.45)


block(rect(4.0, 28.0, 22.0, 36.0), 9.0, ((0, -1), (-1, 0)), 3.0, 2, 3.0)
block(rect(22.0, 27.0, 29.0, 37.0), 12.0, ((0, -1), (-1, 0)), 3.5, 2, 2.4, shape='round')
drum('asDrum', 25.5, 32.0, 13.2, 17.0, 1.3, 'ndRed', n=6)
onion('asDome', M['ndGold'], 25.5, 32.0, 17.0, 1.5, 3.6)
block(rect(-40.0, -9.0, -30.0, -1.0), 8.0, ((0, -1), (-1, 0)), 3.2, 2, 3.0)


# ------------------------------------------------------------------ trees in groups, grass, sedges round the pond
BUILD = [(-29.0, 4.0, 7.0, 34.5), (18.0, -4.0, 34.0, 12.0), (2.0, 25.0, 30.0, 38.0), (-41.0, -10.0, -29.0, 0.0), (GX - 8.0, GY0 - 1.0, GX + 8.0, GY1 + 1.0)]


def built(mx, my, grow):
    if any(x0 - grow < mx < x1 + grow and y0 - grow < my < y1 + grow for x0, y0, x1, y1 in BUILD):
        return True
    if -TH - 2.0 - grow < wall_d(mx, my) < 2.0 + grow:
        return True
    return any(math.hypot(mx - tx, my - ty) < 5.5 + grow for tx, ty, _ in TOWERS)


def avoid(x, y, r):
    mx, my = x / S, y / S
    rm = r / S
    return built(mx, my, rm) or on_path(mx, my, 0.6 * rm) or pond_d(mx, my) > -1.2 - rm


def by_water(x, y, r):
    """The willows: off the buildings and paths, their trunks on the bank, crowns out over the water."""
    mx, my = x / S, y / S
    rm = r / S
    return built(mx, my, rm) or on_path(mx, my, 0.4 * rm) or pond_d(mx, my) > -0.6 - 0.3 * rm


def in_tile(fn):
    return lambda x, y: fn(x / S, y / S)


for k, (cx, cy, r) in enumerate(((-49.0, -33.0, 8.0), (40.0, -34.0, 8.0), (-61.0, -4.0, 7.0), (62.0, 2.0, 6.0), (-50.0, 40.0, 8.0), (-10.0, 60.0, 9.0),
                                 (38.0, 53.0, 8.0), (58.0, 30.0, 6.0), (35.0, -50.0, 6.0))):
    wood(land, (cx * S, cy * S, r * S), kind='broadleaf', size=0.07, density=1.3, cap=18, seed=41 + k, avoid=avoid, gaps=0.15)
for k, (cx, cy, r) in enumerate(((-37.0, 7.0, 6.0), (40.0, 15.0, 5.0), (-38.0, 33.0, 6.0), (12.0, 41.0, 4.0))):
    wood(land, (cx * S, cy * S, r * S), kind='broadleaf', size=0.06, density=1.3, cap=10, seed=61 + k, avoid=avoid, gaps=0.1,
         colours=('#5f8f3c', '#6e9a44', '#557f35'))
for k, (cx, cy) in enumerate(((-36.0, -37.0), (23.0, -35.0), (-31.0, -51.0), (17.0, -50.0))):
    wood(land, (cx * S, cy * S, 2.6 * S), kind='broadleaf', size=0.065, density=1.4, cap=3, seed=81 + k, avoid=by_water, edge=0.1, gaps=0.0,
         colours=('#7c9e48', '#8aa953', '#6c9040'))
grass_drifts(land, in_tile(lambda x, y: 1.0 - abs(pond_d(x, y) + 1.0) / 0.8), size=0.026, density=1.5, cap=260, seed=33,
             colours=('#6b8f3e', '#78974a', '#5d8338'))
grass_drifts(land, in_tile(lambda x, y: 0.35 if wall_d(x, y) > 3.0 and pond_d(x, y) < -3.0 else -1.0), size=0.024, density=0.5, cap=220, seed=35,
             avoid=avoid, colours=('#6a9040', '#76984a', '#5f863a'))
grass_drifts(land, in_tile(lambda x, y: 0.25 if wall_d(x, y) < -4.5 else -1.0), size=0.022, density=0.4, cap=90, seed=37, avoid=avoid,
             colours=('#6a9040', '#76984a', '#5f863a'))


# ------------------------------------------------------------------ people: along the front wall, by the pond, in the grounds
SPOTS = [(x, -21.0 + 1.2 * nz(x * 0.2, 0.0, 9.0)) for x in (-40.0, -33.0, -26.5, -19.0, -11.5, -4.0, 3.5, 9.0, 15.0, 24.5, 31.0, 38.0)]
SPOTS += [(-20.0, -29.6), (-2.0, -29.3), (12.0, -30.4), (-12.5, -4.0), (-10.0, -9.5), (-15.0, 5.0), (-4.0, 4.5), (6.0, 3.0), (14.0, 2.5), (22.0, -5.0),
          (30.0, -5.5), (-27.0, 20.0), (4.5, 6.0), (20.0, 22.0), (-24.0, -2.0)]
K.people(SPOTS, PL.people_scale(1.5), seed=1524)

M['ndGlass'] = material('ndGlass', '#3e4b55', 0.3, metallic=0.2)
K.build({'red': M['ndRed'], 'white': M['ndWhite'], 'trim': M['ndTrim'], 'stone': M['ndStone'], 'recess': M['ndRecess'], 'wrecess': M['ndWRecess'],
         'roof': M['ndRoof'], 'door': M['ndDoor'], 'glass': M['ndGlass'], 'dark': M['shadow'], 'water': M['ndWater'], 'swan': M['ndSwan']}, name='nd')
render('novodevichy')
