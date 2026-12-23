# Aranjuez in the high-quality look (hq.py, parts.py, scenery.py): the Royal Palace of Aranjuez. The square main
# block round its courtyard in pink brick framed in white Colmenar stone (pilasters, quoins, string courses,
# cornices, window frames) under hipped slate roofs; on its west front the stone centre bay with its arcade and
# clock pediment, and at the two front corners the pavilions under eight-sided slate domes with lanterns; the
# long arcaded wings reaching west round the gravel Plaza de Armas, each ending in a pavilion. Before the
# south front the parterre: beds edged in clipped box, an inner bed and topiary in each, gravel walks and a
# fountain at the crossing. Plane trees in clumps round about, visitors. The palace drawn a little smaller
# than it stands so it fits whole.
# Run: blender -b --factory-startup -P aranjuez.py -- aranjuez-1024.png 1024 aranjuez.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN
from mathutils import noise as mnoise

setup(base=False)
S = 0.019
PR = Plan(S)
TH = math.radians(25.0)
CT, ST = math.cos(TH), math.sin(TH)
CU, CV = -18.0, -16.0                    # the composition's middle, local metres, set at the tile's middle
OX, OY = 0.0, 0.04
H = 27.0                                 # the main block's half-width
PLAZA = (-62.0, -H, -18.0, 18.0)
PARTERRE = (-20.0, 34.0, -62.0, -33.0)
BEDS = [(-18.0, 3.0, -61.0, -51.5), (13.0, 32.0, -61.0, -51.5), (-18.0, 3.0, -43.5, -34.0), (13.0, 32.0, -43.5, -34.0)]
FOUNT = (8.0, -47.5)


def to_tile(u, v):
    u, v = u - CU, v - CV
    return (OX + (u * CT - v * ST) * S, OY + (u * ST + v * CT) * S)


def to_local(x, y):
    u, v = (x - OX) / S, (y - OY) / S
    return (u * CT + v * ST + CU, -u * ST + v * CT + CV)


def in_rect(u, v, r, m=0.0):
    return r[0] - m < u < r[1] + m and r[2] - m < v < r[3] + m


FOOT = [(-H, H, -H, H), (-71.0, -H, -30.0, -15.0), (-71.0, -H, 15.0, 30.0)]          # the palace's footprints


class Site:
    """The gravel of the Plaza de Armas, the walk round the palace and the parterre's walks; the beds' lawns."""
    order = 0

    def __init__(self, land):
        self.gravel = land.mat(material('ajGravel', '#d4c8ae', 0.95, vary='#c8bba0', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.15 * S)))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        u, v = to_local(x, y)
        if any(in_rect(u, v, b, -1.2) for b in BEDS):
            return None
        if in_rect(u, v, PLAZA) or in_rect(u, v, PARTERRE) or any(in_rect(u, v, f, 4.0) for f in FOOT):
            return self.gravel
        return None

    def clear(self, x, y, r):
        u, v = to_local(x, y)
        m = r / S + 2.0
        return not (in_rect(u, v, PLAZA, m) or in_rect(u, v, PARTERRE, m) or any(in_rect(u, v, f, 4.0 + m) for f in FOOT))

    def dress(self):
        pass


land = Land(grass=('#6f9443', '#88a754'), earth='#8a7a5c')
land.add(Site(land))
land.build(rings=330, segs=1050)
ZC = land.z(*to_tile(0.0, 0.0))

# ------------------------------------------------------------------ materials
BRICK = ashlar('ajBrick', '#d3a086', '#bd8d74', '#d9a88f', 0.28, 0.08, S)
STONE = cavity(material('ajStone', '#ebe4d4', 0.85, vary='#dfd7c5', vary_scale=1.0 / (1.0 * S), bump=0.15, bump_scale=1.0 / (0.15 * S)), 0.02, 0.55)
SLATE = material('ajSlate', '#5e6873', 0.55, vary='#55606a', vary_scale=1.0 / (1.5 * S), bump=0.3, bump_scale=1.0 / (0.2 * S))
LEAD = material('ajLead', '#6d767f', 0.45)
HEDGE = material('ajHedge', '#3f6735', 0.9, vary='#365c2e', vary_scale=1.0 / (0.6 * S), bump=0.6, bump_scale=1.0 / (0.12 * S))
WATER = material('ajWater', '#5b9aa5', 0.06, vary='#548f9a', vary_scale=1.0 / (3.0 * S), bump=0.05, bump_scale=1.0 / (0.4 * S))
GILT = material('ajGilt', '#c9a045', 0.35, metallic=0.6)
SHADE = material('ajShade', '#2b2724', 0.95)
MATS = {'brick': BRICK, 'stone': STONE, 'slate': SLATE, 'lead': LEAD, 'hedge': HEDGE, 'water': WATER, 'gilt': GILT, 'shade': SHADE,
        'dark': SHADE, 'trim': STONE, 'glass': SHADE}


def block(K, x0, y0, x1, y1, h, floors, wins, arcade=None):
    """A range in pink brick framed in white stone: a plinth, quoins, string courses, a cornice, and windows
    in stone frames on its faces; `arcade` names the faces whose ground floor is an open arcade."""
    K.box('brick', x0, y0, x1, y1, -1.0, h)
    K.box('stone', x0 - 0.3, y0 - 0.3, x1 + 0.3, y1 + 0.3, -1.0, 1.0)
    K.box('stone', x0 - 0.45, y0 - 0.45, x1 + 0.45, y1 + 0.45, h - 0.9, h)
    for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        K.box('stone', x - 0.7, y - 0.7, x + 0.7, y + 0.7, 0.0, h - 0.5)
    fh = (h - 1.0) / floors
    for f in range(1, floors):
        K.box('stone', x0 - 0.2, y0 - 0.2, x1 + 0.2, y1 + 0.2, 1.0 + f * fh - 0.3, 1.0 + f * fh)
    for (ax, ay, bx, by, nx, ny, face) in ((x0, y0, x1, y0, 0.0, -1.0, 's'), (x0, y1, x1, y1, 0.0, 1.0, 'n'),
                                           (x0, y0, x0, y1, -1.0, 0.0, 'w'), (x1, y0, x1, y1, 1.0, 0.0, 'e')):
        L = math.hypot(bx - ax, by - ay)
        n = max(1, int(L / wins))
        for i in range(n):
            t = (i + 0.5) / n
            px, py = ax + (bx - ax) * t, ay + (by - ay) * t
            for f in range(floors):
                z = 1.0 + f * fh + fh * 0.22
                if f == 0 and arcade and face in arcade:
                    K.opening('shade', px, py, 1.0, wins * 0.62, fh * 0.8, nx, ny, 'round', 0.6)
                else:
                    K.window(px, py, z, 1.3, fh * 0.5, nx, ny, 'rect', frame='trim', glass='glass', sill=True, bars=False)


def dome(name, cx, cy, z0, r):
    """An eight-sided slate dome, bell-shaped, with its lantern and a gilt finial: faceted, never a smooth cap."""
    base = PR.p(cx, cy, 0.0)
    m = Matrix.Translation(base) @ Matrix.Rotation(math.radians(22.5), 4, 'Z') @ Matrix.Translation(-base)
    prof = [(r * 1.05, 0.0), (r * 1.02, 0.25 * r), (r * 0.86, 0.7 * r), (r * 0.6, 1.0 * r), (r * 0.28, 1.15 * r), (0.0, 1.17 * r)]
    lathe(name, SLATE, [(a * S, (z0 + b) * S) for a, b in prof], base, segs=8, matrix=m)
    zl = z0 + 1.12 * r
    lathe(name + 'Lantern', STONE, [(0.24 * r * S, zl * S), (0.24 * r * S, (zl + 0.42 * r) * S), (0.3 * r * S, (zl + 0.46 * r) * S), (0.0, (zl + 0.46 * r) * S)],
          base, segs=8, matrix=m)
    lathe(name + 'Cap', LEAD, [(0.28 * r * S, (zl + 0.45 * r) * S), (0.1 * r * S, (zl + 0.66 * r) * S), (0.0, (zl + 0.7 * r) * S)], base, segs=8, matrix=m)
    cylinder(name + 'Finial', GILT, 0.12 * S, 1.6 * S, PR.p(cx, cy, zl + 0.68 * r), segs=6)


def palace():
    K = Kit(Plan(S))
    # the main block's four ranges round the courtyard
    c = 10.0
    block(K, -H, -H, H, -c, 19.0, 3, 4.2)
    block(K, -H, c, H, H, 19.0, 3, 4.2)
    block(K, -H, -c, -c, c, 19.0, 3, 4.2)
    block(K, c, -c, H, c, 19.0, 3, 4.2)
    K.hip('slate', -H, -H, H, -c, 18.9, 5.2, over=0.6)
    K.hip('slate', -H, c, H, H, 18.9, 5.2, over=0.6)
    K.hip('slate', -H, -c, -c, c, 18.9, 5.2, over=0.6)
    K.hip('slate', c, -c, H, c, 18.9, 5.2, over=0.6)
    # the west front's stone centre bay: its arcade, its balcony and the clock's pediment
    K.box('stone', -H - 1.6, -8.0, -H, 8.0, -1.0, 20.0)
    for y in (-4.8, 0.0, 4.8):
        K.opening('shade', -H - 1.6, y, 1.0, 3.2, 5.4, -1.0, 0.0, 'round', 0.7)
        K.window(-H - 1.6, y, 8.6, 1.6, 3.2, -1.0, 0.0, 'round', frame='trim', glass='glass', sill=True, bars=False)
        K.window(-H - 1.6, y, 14.2, 1.4, 2.4, -1.0, 0.0, 'rect', frame='trim', glass='glass', sill=True, bars=False)
    K.box('stone', -H - 2.6, -7.0, -H - 1.6, 7.0, 7.4, 7.8)
    K.prism_y('stone', -8.4, 8.4, [(-H - 1.8, 19.9), (-H + 0.5, 19.9), (-H + 0.5, 24.0)])
    K.opening('shade', -H - 1.8, 0.0, 20.4, 1.8, 1.8, -1.0, 0.0, 'round', 0.3)
    # the domed pavilions at the front corners
    for sy in (-1.0, 1.0):
        cx, cy = -H, sy * H
        block(K, cx - 6.5, cy - 6.5, cx + 6.5, cy + 6.5, 23.0, 4, 4.4)
        dome(f'ajDome{int(sy)}', cx, cy, 22.9, 6.6)
    # the arcaded wings round the Plaza de Armas, each ending in a pavilion
    for sy in (-1.0, 1.0):
        y0, y1 = sorted((sy * 18.0, sy * 27.0))
        block(K, -62.0, y0, -H - 6.5, y1, 12.0, 2, 3.6, arcade=('n' if sy < 0 else 's',))
        K.hip('slate', -62.0, y0, -H - 6.5, y1, 11.9, 3.4, over=0.5)
        p0, p1 = sorted((sy * 15.0, sy * 30.0))
        block(K, -71.0, p0, -62.0, p1, 15.0, 3, 3.8)
        K.hip('slate', -71.0, p0, -62.0, p1, 14.9, 4.6, over=0.5)
    # the parterre: beds edged in clipped box, an inner bed and topiary in each, the fountain at the crossing
    for x0, x1, y0, y1 in BEDS:
        for a0, b0, a1, b1 in ((x0, y0, x1, y0 + 0.8), (x0, y1 - 0.8, x1, y1), (x0, y0, x0 + 0.8, y1), (x1 - 0.8, y0, x1, y1)):
            K.box('hedge', a0, b0, a1, b1, -0.5, 0.9)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        hx, hy = (x1 - x0) / 2 - 3.2, (y1 - y0) / 2 - 2.6
        for a0, b0, a1, b1 in ((mx - hx, my - hy, mx + hx, my - hy + 0.7), (mx - hx, my + hy - 0.7, mx + hx, my + hy),
                               (mx - hx, my - hy, mx - hx + 0.7, my + hy), (mx + hx - 0.7, my - hy, mx + hx, my + hy)):
            K.box('hedge', a0, b0, a1, b1, -0.5, 0.75)
        K.box('hedge', mx - 0.35, my - hy, mx + 0.35, my + hy, -0.5, 0.75)
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                K.blob('hedge', x0 + 1.6 if sx < 0 else x1 - 1.6, y0 + 1.6 if sy < 0 else y1 - 1.6, 1.4, 1.1, 1.2)
    fx, fy = FOUNT
    base = PR.p(fx, fy, 0.0)
    lathe('ajBasin', STONE, [(3.4 * S, -0.5 * S), (3.4 * S, 0.7 * S), (3.0 * S, 0.7 * S), (3.0 * S, 0.2 * S), (0.0, 0.2 * S)], base, segs=40)
    lathe('ajPool', WATER, [(3.02 * S, 0.45 * S), (0.0, 0.45 * S)], base, segs=40)
    lathe('ajFountain', STONE, [(1.4 * S, 0.4 * S), (1.0 * S, 1.2 * S), (0.6 * S, 2.6 * S), (1.3 * S, 3.0 * S), (1.3 * S, 3.3 * S), (0.0, 3.3 * S)], base, segs=16)
    K.blob('stone', fx, fy, 4.2, 0.9, 1.4)
    K.build(MATS, 'aj')


before = set(bpy.data.objects)
palace()
MW = Matrix.Translation((*to_tile(0.0, 0.0), ZC)) @ Matrix.Rotation(TH, 4, 'Z')
for ob in set(bpy.data.objects) - before:
    ob.matrix_world = MW @ ob.matrix_world


# ------------------------------------------------------------------ plane trees in clumps round about, grass, visitors
def clumps(x, y):
    u, v = to_local(x, y)
    if in_rect(u, v, PLAZA, 4.0) or in_rect(u, v, PARTERRE, 4.0) or any(in_rect(u, v, f, 7.0) for f in FOOT):
        return -1.0
    if y < -0.25 and abs(x) < 1.0:                       # the front kept open, so nothing hides the palace or the parterre
        return -1.0
    return (mnoise.noise(Vector((x * 1.3, y * 1.3, 2.9))) + 0.3) * 7.0


wood(land, clumps, kind='broadleaf', size=0.065, density=2.4, cap=170, seed=21, colours=('#4d7a36', '#5a873d', '#44702f'), gaps=0.1, edge=0.0)
grass_drifts(land, None, size=0.026, density=1.6, cap=700, seed=9, colours=('#6a8c3c', '#86a04c', '#5f8236'))
grass_drifts(land, lambda x, y: ((mnoise.noise(Vector((x * 2.2, y * 2.2, 8.8))) + 0.1) * 6.0 if y < -0.1 else -1.0), size=0.03,
             density=2.2, cap=700, seed=27, colours=('#7d9a46', '#94a656', '#6f8f3e'))

KP = Kit(PR)
spots = []
for u, v in ((-45.0, -4.0), (-43.5, -5.0), (-38.0, 8.0), (-55.0, 10.0), (8.0, -40.5), (-4.0, -47.5), (20.0, -47.0), (-33.0, -31.0)):
    x, y = to_tile(u, v)
    spots.append((x / S, y / S, land.z(x, y) / S))
KP.people(spots, PR.people_scale(1.5), seed=6057341)
KP.build({'dark': SHADE}, 'ajPeople')

render('aranjuez')
