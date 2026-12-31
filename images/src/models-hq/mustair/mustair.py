# The Benedictine Convent of St John at Müstair (Val Müstair, Graubünden) in the high-quality look (hq.py,
# parts.py, scenery.py), laid out in metres with x to the church's east and y to its north, then turned so
# the camera looks on from the south-east: the whitewashed Carolingian church of about 800, its three apses
# at the east, each with lesenes rising into a blind arcade under a moulded eave and small round-headed
# windows deep in splayed recesses, its tall steep roof in coursed larch shingles, the late Gothic windows
# of the hall church of 1492 and a round-arched portal in two orders in its south wall; the Romanesque bell
# tower on the south side, ashlar below and whitewashed above, its corner lesenes and arched friezes, twin then triple belfry
# openings on colonnettes and a steep coursed spire; the Planta Tower to the north, the abbess's tower of
# the 10th century, its small windows deep in thick walls in stone frames and its swallowtail merlons round
# a low coursed roof; the convent's ranges round the cloister court under coursed tile roofs with their
# doors, windows and chimneys; the Holy Cross chapel on its trefoil plan to the south; the cemetery with its
# graves, the walled garden with its beds and fruit trees; Engadine houses of the village with deep funnel
# windows and sgraffito panels framed in relief, their barn gates and shallow roofs of stone slabs; the
# meadows of the valley with spruce and larch in groups; people.
# Every window and door is a real opening cut through its wall (the wall's face built as a pierced slab, its
# reveal running in), its glass, door leaves or belfry lights set back inside.
# Run: blender -b --factory-startup -P mustair.py -- mustair-1024.png 1024 mustair.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import window_outline
from parts import *
from scenery import Land, wood, grass_drifts, RIM_IN
from mathutils.geometry import tessellate_polygon

setup(base=False)
BEFORE = set(bpy.data.objects)
OX, OY = -10.0, -2.5
PL = Plan(0.042, origin=(OX, OY))
S = PL.S
TURN = math.radians(-100.0)                       # the church's east end and its apses turned to the camera, the south side to its left
rng = random.Random(5151)


# ------------------------------------------------------------------ materials
def plaster(name, base, vary):
    return cavity(material(name, base, 0.88, vary=vary, vary_scale=9, bump=0.05, bump_scale=260), 0.02, 0.5)


M['msRender'] = plaster('msRender', '#f1ece2', '#e7e0d2')
M['msRenderB'] = plaster('msRenderB', '#eddcba', '#e3d1ab')
M['msRenderC'] = plaster('msRenderC', '#e2e1da', '#d6d4cb')
M['msStone'] = cavity(ashlar('msStone', '#d0c7b3', '#a39985', '#c4baa4', 0.95, 0.42, S), 0.02, 0.5)
M['msTrim'] = cavity(material('msTrim', '#cdc5b3', 0.8, vary='#bfb6a3', vary_scale=20, bump=0.1, bump_scale=300), 0.015, 0.55)
M['msShingle'] = cavity(material('msShingle', '#73685b', 0.85, vary='#62584c', vary_scale=30, bump=0.3, bump_scale=600), 0.012, 0.6)
M['msTileX'] = banded(material('msTileX', '#9a6a51', 0.75, vary='#875a43', vary_scale=22), 'X', 55.0, strength=0.4)
M['msTileY'] = banded(material('msTileY', '#9a6a51', 0.75, vary='#875a43', vary_scale=22), 'Y', 55.0, strength=0.4)
M['msSlate'] = cavity(material('msSlate', '#7f7d77', 0.85, vary='#6e6c66', vary_scale=30, bump=0.3, bump_scale=500), 0.012, 0.6)
M['msRidge'] = material('msRidge', '#5a5249', 0.8)
M['msRidgeT'] = material('msRidgeT', '#7c5340', 0.8)
M['msFrame'] = material('msFrame', '#ece7dd', 0.6)
M['msFrameS'] = cavity(material('msFrameS', '#dcd6ca', 0.85, vary='#d2ccbf', vary_scale=20), 0.015, 0.6)
M['msSgraf'] = chequer('msSgraf', '#9a958c', '#ede7da', scale=1.0 / (0.3 * S), rough=0.88)
M['msDoor'] = boarded(material('msDoor', '#6e4c30', 0.7, vary='#5c3e26', vary_scale=60), 0.16 * S, strength=0.3)
M['msBarn'] = boarded(material('msBarn', '#87613f', 0.75, vary='#734f31', vary_scale=60), 0.2 * S, strength=0.35)
M['msGravel'] = material('msGravel', '#d4cab5', 0.95, vary='#c7bca4', vary_scale=60, bump=0.15, bump_scale=400)
M['msSoil'] = material('msSoil', '#6e5139', 0.95, vary='#5f4430', vary_scale=80, bump=0.3, bump_scale=600)
M['msBoard'] = material('msBoard', '#8a6a48', 0.8, vary='#7a5b3c', vary_scale=60)
M['msBed'] = material('msBed', '#557f39', 0.85, vary='#4a7232', vary_scale=90, bump=0.3, bump_scale=700)
M['msVeg'] = material('msVeg', '#6fa548', 0.8, vary='#5d9440', vary_scale=60, bump=0.3, bump_scale=300)
M['msFlowerY'] = material('msFlowerY', '#e9c24a', 0.7)
M['msFlowerW'] = material('msFlowerW', '#f1efe6', 0.7)
ROLES = {'render': M['msRender'], 'renderB': M['msRenderB'], 'renderC': M['msRenderC'], 'stone': M['msStone'], 'trim': M['msTrim'],
         'shingle': M['msShingle'], 'tileX': M['msTileX'], 'tileY': M['msTileY'], 'slate': M['msSlate'], 'ridge': M['msRidge'],
         'ridgeT': M['msRidgeT'], 'frame': M['msFrame'], 'frameS': M['msFrameS'], 'sgraf': M['msSgraf'], 'glass': M['window'],
         'door': M['msDoor'], 'barn': M['msBarn'], 'iron': M['iron'], 'shade': M['shadow'], 'board': M['msBoard'], 'soil': M['msSoil'],
         'bed': M['msBed'], 'veg': M['msVeg'], 'flowerY': M['msFlowerY'], 'flowerW': M['msFlowerW'], 'water': M['water']}


# ------------------------------------------------------------------ the plan, in metres
CHURCH = (-19.0, -7.2, 0.0, 7.2)
TOWER = (-10.5, -13.9, -3.8, -6.8)
PLANTA = (-7.5, 8.8, 0.5, 16.8)
NORTH = (-26.0, 17.2, 4.5, 22.8)
WEST = (-27.0, -5.5, -20.4, 17.6)
CHAPEL = (-2.0, -29.0, 4.0, -23.0)
GARDEN = (6.0, 4.5, 17.0, 15.5)
CEMETERY = (4.0, -20.0, 14.0, 3.0)
COURT = (-20.4, 7.2, -7.5, 17.2)
FORE = (-20.0, -19.0, -2.0, -7.2)
HOUSES = [(-35.5, -15.5, -26.5, -5.5), (-30.0, -26.0, -22.5, -17.0), (-20.0, -31.0, -11.5, -23.0)]
APSES = [(-0.15, 0.0, 2.7), (-0.15, -4.85, 2.05), (-0.15, 4.85, 2.05)]
CONCHS = [(3.85, -26.0, 2.3), (1.0, -28.85, 2.3), (1.0, -23.15, 2.3)]
FOOT = [CHURCH, TOWER, PLANTA, NORTH, WEST, CHAPEL] + HOUSES
GRAVE_COLS = (6.2, 9.0, 11.8)
PATHS = [([(-20.0, -13.0), (-21.25, -16.25), (-37.0, -16.25)], 0.65),
         ([(-21.25, -16.25), (-21.25, -33.0)], 0.7),
         ([(-9.5, -19.0), (-5.5, -26.0), (-2.4, -26.0)], 0.6),
         ([(-2.0, -18.8), (2.9, -8.5), (2.9, 9.0), (1.6, 13.2)], 0.6),
         ([(2.9, 3.7), (9.0, 3.7), (9.0, 4.8)], 0.55),
         ([(2.9, -6.0), (4.8, -6.0)], 0.5),
         ([(9.0, 3.75), (40.0, 3.75)], 0.6)]                         # the lane out to the meadows


def to_m(x, y):
    return x / S + OX, y / S + OY


def in_rect(xm, ym, r, m=0.0):
    x0, y0, x1, y1 = r
    return x0 - m < xm < x1 + m and y0 - m < ym < y1 + m


def sd_rect(xm, ym, r):
    x0, y0, x1, y1 = r
    qx = abs(xm - (x0 + x1) / 2) - (x1 - x0) / 2
    qy = abs(ym - (y0 + y1) / 2) - (y1 - y0) / 2
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0)


def seg_d(px, py, a, b):
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def foot_d(xm, ym):
    d = min(sd_rect(xm, ym, r) for r in FOOT)
    for cx, cy, r in APSES + CONCHS:
        d = min(d, math.hypot(xm - cx, ym - cy) - r)
    return d


def gravel_at(xm, ym):
    if in_rect(xm, ym, GARDEN) or in_rect(xm, ym, COURT) or in_rect(xm, ym, FORE):
        return True
    if in_rect(xm, ym, CEMETERY):
        return ym > 2.0 or ym < -19.0 or not any(abs(xm - c) < 1.1 for c in GRAVE_COLS)
    if foot_d(xm, ym) < 1.0:
        return True
    return any(seg_d(xm, ym, a, b) < w for p, w in PATHS for a, b in zip(p, p[1:]))


class Ground(Land):
    """The valley's meadow, gravel round the buildings, along the lanes and paths, in the courts and the garden."""
    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) < RIM_IN - 0.02:
            xm, ym = to_m(x, y)
            if gravel_at(xm, ym):
                return IGRAVEL
        return Land.pick(self, z, nzv, x, y)


land = Ground(base=lambda x, y: 0.0, grass=('#6d9c44', '#78a64b'))
IGRAVEL = land.mat(M['msGravel'])
land.build()
K = Kit(PL)


# ------------------------------------------------------------------ walls with real openings
def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


class Face:
    """A wall's outer face from (ax, ay) to (bx, by), the building on its left: at(u, d) is the point u metres
    along it and d out from it; (nx, ny) its outward normal."""
    def __init__(self, ax, ay, bx, by):
        self.L = math.hypot(bx - ax, by - ay)
        self.ax, self.ay = ax, ay
        self.ux, self.uy = (bx - ax) / self.L, (by - ay) / self.L
        self.nx, self.ny = self.uy, -self.ux

    def at(self, u, d=0.0):
        return self.ax + self.ux * u + self.nx * d, self.ay + self.uy * u + self.ny * d


def faces_of(box):
    x0, y0, x1, y1 = box
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return [Face(*pts[k], *pts[(k + 1) % 4]) for k in range(4)]


def H(u, z, w, h, shape='rect', sp=0.0, sb=None):
    """An opening u along a wall, its sill at z, w x h at the glass; its reveal flares by sp at the face (sb at the sill)."""
    return (u, z, w, h, shape, sp, sp if sb is None else sb)


def outline(w, h, shape):
    if shape == 'circle':
        return [(w / 2 * math.cos(a), h / 2 + h / 2 * math.sin(a)) for a in (2 * math.pi * k / 20 - math.pi / 2 for k in range(20))]
    return window_outline(w, h, shape)


def hole_front(hole):
    u, z, w, h, shape, sp, sb = hole
    return [(u + a, z - sb + b) for a, b in outline(w + 2 * sp, h + sp + sb, shape)]


def hole_back(hole):
    u, z, w, h, shape, sp, sb = hole
    return [(u + a, z + b) for a, b in outline(w, h, shape)]


def piece(role, f, prof, t, holes=(), ins=(0.0, 0.0)):
    """A wall's face as a solid slab t metres thick behind its face, its outline prof [(u, z)] pierced right
    through by its openings, each reveal running in from the face to the back (flaring towards the face);
    ins draws the back's ends in (a mitre, for a round wall built of facets)."""
    bm = K.bm(role)
    k = (f.L - ins[0] - ins[1]) / f.L
    fronts = [list(prof)] + [hole_front(h) for h in holes]
    backs = [[(ins[0] + u * k, z) for u, z in prof]] + [hole_back(h) for h in holes]
    rings = []
    for polys, d in ((fronts, 0.0), (backs, -t)):
        rs = [[bm.verts.new(PL.p(*f.at(u, d), z)) for u, z in p] for p in polys]
        flat = [v for r in rs for v in r]
        for a, b, c in tessellate_polygon([[Vector((u, z, 0.0)) for u, z in p] for p in polys]):
            bm.faces.new((flat[a], flat[b], flat[c]))
        rings.append(rs)
    for fr, br in zip(*rings):
        n = len(fr)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((fr[i], fr[j], br[j], br[i]))


def ring_relief(role, f, u, zc, ro, ri, d0, d1):
    """A ring standing on a wall (an oculus's frame), as two half rings."""
    xf, yf = f.at(u)
    band = K.arch_band(2 * ro, ro + 0.001, 2 * ri, ri + 0.001, 'round')
    K.relief(role, xf, yf, f.nx, f.ny, d0, d1, [(a, zc + b) for a, b in band])
    K.relief(role, xf, yf, f.nx, f.ny, d0, d1, [(a, zc - b) for a, b in band])


def glaze(f, hole, t, frame='frame', bars=True, sill='trim'):
    """The glass at the back of an opening's reveal, its frame and glazing bars standing in front of it, and
    a stone sill under the opening on the wall's face."""
    u, z, w, h, shape, sp, sb = hole
    x, y = f.at(u, -t + 0.02)
    K.opening('glass', x, y, z - 0.05, w + 0.12, h + 0.1, f.nx, f.ny, 'round' if shape == 'circle' else shape, 0.12)
    xf, yf = f.at(u)
    d0, d1 = -t + 0.06, -t + 0.13
    if frame and shape == 'circle':
        ring_relief(frame, f, u, z + h / 2, w / 2 + 0.06, w / 2 - 0.07, d0, d1)
    elif frame:
        K.relief(frame, xf, yf, f.nx, f.ny, d0, d1, [(a, z - 0.05 + b) for a, b in K.arch_band(w + 0.12, h + 0.1, w - 0.12, h - 0.13, shape)])
        K.relief(frame, xf, yf, f.nx, f.ny, d0, d1, quad(-(w + 0.12) / 2, z - 0.05, (w + 0.12) / 2, z + 0.07))
    if bars and shape in ('rect', 'round'):
        top = z + h - 0.06
        cross = z + (h - w / 2 if shape == 'round' else h * 0.58)
        K.relief(frame or 'frame', xf, yf, f.nx, f.ny, d0, d1 - 0.02, quad(-0.035, z + 0.05, 0.035, top))
        K.relief(frame or 'frame', xf, yf, f.nx, f.ny, d0, d1 - 0.02, quad(-w / 2, cross - 0.035, w / 2, cross + 0.035))
    if sill:
        hw = w / 2 + sp + 0.14
        K.relief(sill, xf, yf, f.nx, f.ny, -0.12, 0.16, quad(-hw, z - sb - 0.14, hw, z - sb + 0.03))


def surround(role, f, hole, m=0.0, fw=0.16, d0=-0.04, d1=0.08):
    """A frame standing proud round an opening's mouth, m metres clear of it, fw wide (stone, or a sgraffito
    panel's relief frame)."""
    u, z, w, h, shape, sp, sb = hole
    W, zb, zt = w + 2 * sp, z - sb, z + h + sp
    a0, a1 = -W / 2 - 0.03 - m, W / 2 + 0.03 + m
    xf, yf = f.at(u)
    for q in (quad(a0 - fw, zt + 0.03 + m, a1 + fw, zt + 0.03 + m + fw), quad(a0 - fw, zb - 0.03 - m - fw, a1 + fw, zb - 0.03 - m),
              quad(a0 - fw, zb - 0.03 - m, a0 + 0.02, zt + 0.03 + m), quad(a1 - 0.02, zb - 0.03 - m, a1 + fw, zt + 0.03 + m)):
        K.relief(role, xf, yf, f.nx, f.ny, d0, d1, q)


def sgraffito(f, hole, m=0.3, fw=0.1):
    """An Engadine window's sgraffito panel: the patterned plaster round its funnel, framed in relief."""
    u, z, w, h, shape, sp, sb = hole
    W, zb, zt = w + 2 * sp, z - sb, z + h + sp
    a0, a1 = -W / 2 - 0.03 - m, W / 2 + 0.03 + m
    xf, yf = f.at(u)
    for q in (quad(a0, zt + 0.03, a1, zt + 0.03 + m), quad(a0, zb - 0.03 - m, a1, zb - 0.03),
              quad(a0, zb - 0.03, -W / 2 - 0.03, zt + 0.03), quad(W / 2 + 0.03, zb - 0.03, a1, zt + 0.03)):
        K.relief('sgraf', xf, yf, f.nx, f.ny, -0.03, 0.025, q)
    surround('frameS', f, hole, m - 0.02, fw, -0.03, 0.09)


def door_hole(u, w, h, orders=1, step=0.28, z=0.0):
    return H(u, z, w + 2 * step * orders, h + 1.1 * step * orders, 'round')


def portal(f, u, w, h, t, orders=1, step=0.28, frame='trim', z=0.0, leaf='door'):
    """A round-arched doorway in its orders, each stepping back into the wall's thickness, the door's two
    leaves deep inside with their iron straps, a stone step before it."""
    sizes = [(w + 2 * step * k, h + 1.1 * step * k) for k in range(orders + 1)]
    xf, yf = f.at(u)
    for k in range(orders, 0, -1):
        (wo, ho), (wi, hi) = sizes[k], sizes[k - 1]
        K.relief(frame, xf, yf, f.nx, f.ny, -t - 0.05, -0.24 * (orders - k + 1), [(a, z + b) for a, b in K.arch_band(wo + 0.1, ho + 0.05, wi, hi, 'round')])
    x, y = f.at(u, -t + 0.1)
    K.opening(leaf, x, y, z, w + 0.1, h + 0.05, f.nx, f.ny, 'round', 0.14)
    K.relief('iron', xf, yf, f.nx, f.ny, -t + 0.12, -t + 0.2, quad(-0.04, z, 0.04, z + h - w / 2))
    for zz in (z + 0.55, z + h - w / 2 - 0.55):
        for s in (-1.0, 1.0):
            K.relief('iron', xf, yf, f.nx, f.ny, -t + 0.12, -t + 0.19, quad(min(s * 0.14, s * (w / 2 - 0.08)), zz, max(s * 0.14, s * (w / 2 - 0.08)), zz + 0.09))
    wo = sizes[-1][0]
    K.relief(frame, xf, yf, f.nx, f.ny, -t, 0.5, quad(-wo / 2 - 0.25, -0.3, wo / 2 + 0.25, z + 0.15))


def frieze(role, f, u0, u1, z, n, h=0.62, d=0.16):
    """A Lombard band: little round arches hanging under a corbel course, standing out of the wall."""
    w = (u1 - u0) / n
    for j in range(n):
        x, y = f.at(u0 + w * (j + 0.5))
        K.relief(role, x, y, f.nx, f.ny, -0.1, d, [(a, z - h + b) for a, b in K.arch_band(w, h, w - 0.24, h - 0.12, 'round')])
    x, y = f.at((u0 + u1) / 2)
    K.relief(role, x, y, f.nx, f.ny, -0.1, d + 0.08, quad(-(u1 - u0) / 2, z - 0.02, (u1 - u0) / 2, z + 0.28))


# ------------------------------------------------------------------ roofs
def gabled(box, eave, pitch, along, wall, roof, t, holes=None, over=0.55, verge=0.45, course=0.62, thick=0.34, ridge='ridge', lip=0.08):
    """A building's walls as pierced slabs (the gable ends whole, the eaves walls between them) under a gable
    roof: a shell of coursed shingles, slates or tiles, each course's lower edge standing proud, with its
    ridge cap. eave is the roof's top over the wall's face. Returns the four faces, the walls' top and the ridge."""
    tp = math.tan(math.radians(pitch))
    fs = faces_of(box)
    x0, y0, x1, y1 = box
    gables = (1, 3) if along == 'x' else (0, 2)
    hw = ((y1 - y0) if along == 'x' else (x1 - x0)) / 2
    wt = eave - thick + 0.12
    for k, f in enumerate(fs):
        if k in gables:
            prof = [(0.0, -0.3), (f.L, -0.3), (f.L, wt), (f.L / 2, wt + hw * tp), (0.0, wt)]
        else:
            prof = quad(t, -0.3, f.L - t, wt)
        piece(wall, f, prof, t, (holes or {}).get(k, ()))
    a = hw + over
    z0, z1 = eave - over * tp, eave + hw * tp
    n = max(3, round(a / math.cos(math.atan(tp)) / course))
    prof = coursed_profile(-a, a, z0, 0.0, z1, n, lip) + [(a, z0 - thick), (0.0, z1 - thick), (-a, z0 - thick)]
    cap = [(-0.24, z1 - 0.3), (0.24, z1 - 0.3), (0.24, z1 + 0.06), (0.13, z1 + 0.2), (-0.13, z1 + 0.2), (-0.24, z1 + 0.06)]
    if along == 'x':
        c = (y0 + y1) / 2
        K.prism_x(roof, x0 - verge, x1 + verge, [(c + v, z) for v, z in prof])
        K.prism_x(ridge, x0 - verge - 0.05, x1 + verge + 0.05, [(c + v, z) for v, z in cap])
    else:
        c = (x0 + x1) / 2
        K.prism_y(roof, y0 - verge, y1 + verge, [(c + v, z) for v, z in prof])
        K.prism_y(ridge, y0 - verge - 0.05, y1 + verge + 0.05, [(c + v, z) for v, z in cap])
    return fs, wt, z1


def revolve(role, cx, cy, prof, a0, a1, segs, closed=False):
    """A profile [(r, z)] turned about (cx, cy) from angle a0 to a1 in segs steps (all the way round when
    closed, else capped at both ends)."""
    bm = K.bm(role)
    rows, axis = [], {}
    count = segs if closed else segs + 1
    for s in range(count):
        a = a0 + (a1 - a0) * s / segs
        row = []
        for k, (r, z) in enumerate(prof):
            if r < 1e-6:
                if k not in axis:
                    axis[k] = bm.verts.new(PL.p(cx, cy, z))
                row.append(axis[k])
            else:
                row.append(bm.verts.new(PL.p(cx + r * math.cos(a), cy + r * math.sin(a), z)))
        rows.append(row)

    def uniq(vs):
        out = []
        for v in vs:
            if v not in out:
                out.append(v)
        return out
    m = len(prof)
    for s in range(segs):
        A, B = rows[s], rows[(s + 1) % count]
        for k in range(m):
            q = uniq([A[k], A[(k + 1) % m], B[(k + 1) % m], B[k]])
            if len(q) >= 3:
                bm.faces.new(q)
    if not closed:
        for row in (rows[0], rows[-1]):
            bm.faces.new(uniq(row))


def coursed_cone(role, cx, cy, R, z0, rise, a0, a1, segs, courses, lip=0.08, thick=0.3, closed=False):
    """A cone or pyramid roof (a half cone against a wall, a pyramid of 4 segs) coursed like coursed_profile:
    each course's lower edge standing lip proud of the one below."""
    prof = [(0.0, z0 - thick), (R, z0 - thick), (R, z0)]
    for i in range(courses):
        t0, t1 = i / courses, (i + 1) / courses
        prof.append((R * (1 - t0), z0 + rise * t0 + lip))
        prof.append((R * (1 - t1), z0 + rise * t1))
    revolve(role, cx, cy, prof, a0, a1, segs, closed)


# ------------------------------------------------------------------ apses: round walls of facets, windows deep in the wide ones
def ring_band(role, cx, cy, r0, r1, a0, a1, z0, z1, n=36):
    outer = [(cx + r1 * math.cos(a0 + (a1 - a0) * k / n), cy + r1 * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    inner = [(cx + r0 * math.cos(a0 + (a1 - a0) * k / n), cy + r0 * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    K.solid(role, outer + list(reversed(inner)), z0, z1)


def curved_band(role, cx, cy, r, am, pairs, d0, d1):
    """A band on a round wall: pairs [(outer (u, z), inner (u, z))] along it, u the arc length from angle am."""
    bm = K.bm(role)

    def P(u, z, d):
        a = am + u / r
        return PL.p(cx + (r + d) * math.cos(a), cy + (r + d) * math.sin(a), z)
    for (o0, i0), (o1, i1) in zip(pairs, pairs[1:]):
        q = (o0, o1, i1, i0)
        add_prism(bm, [bm.verts.new(P(u, z, d1)) for u, z in q], [bm.verts.new(P(u, z, d0)) for u, z in q])


def apse(cx, cy, r, eave, facing, bays, win_bays, t=0.8, win=(0.45, 1.5, 4.0), rise=0.58, wall='render', roof='shingle'):
    """A round apse against a wall at (cx, cy), facing the angle `facing` (degrees): its wall of facets with
    a small round-headed window deep in a splayed recess in each window bay, lesenes between its bays rising
    into a blind arcade, a plinth and a moulded eave, and a coursed half-cone roof."""
    f0 = math.radians(facing)
    a_s = f0 - math.pi / 2
    bay = math.pi / bays
    ww, wh, wz = win
    sp, sb = 0.24, 0.3
    hwin = 0.1
    while r * math.sin(hwin) < ww / 2 + sp + 0.1 or r * math.sin(hwin) - t * math.tan(hwin) < ww / 2 + 0.08:
        hwin += 0.01
    angs, wins = [], set()

    def fill(a0, a1):
        n = max(1, math.ceil((a1 - a0) / 0.12))
        for k in range(n):
            angs.append(a0 + (a1 - a0) * k / n)
    for b in range(bays):
        a0, a1 = a_s + b * bay, a_s + (b + 1) * bay
        if b in win_bays:
            c = (a0 + a1) / 2
            fill(a0, c - hwin)
            wins.add(len(angs))
            angs.append(c - hwin)
            fill(c + hwin, a1)
        else:
            fill(a0, a1)
    angs.append(a_s + math.pi)
    for i in range(len(angs) - 1):
        A = (cx + r * math.cos(angs[i]), cy + r * math.sin(angs[i]))
        B = (cx + r * math.cos(angs[i + 1]), cy + r * math.sin(angs[i + 1]))
        f = Face(*A, *B)
        ins = t * math.tan((angs[i + 1] - angs[i]) / 2)
        holes = [H(f.L / 2, wz, ww, wh, 'round', sp, sb)] if i in wins else []
        piece(wall, f, quad(0.0, -0.3, f.L, eave), t, holes, (ins, ins))
        for hole in holes:
            glaze(f, hole, t, frame='iron', bars=False, sill=None)
    ring_band(wall, cx, cy, r - 0.3, r + 0.2, a_s, a_s + math.pi, -0.3, 0.45)
    ring_band(wall, cx, cy, r - 0.3, r + 0.1, a_s, a_s + math.pi, 0.4, 0.58)
    ring_band(wall, cx, cy, r - 0.3, r + 0.16, a_s, a_s + math.pi, eave - 0.7, eave - 0.45)
    ring_band(wall, cx, cy, r - 0.3, r + 0.32, a_s, a_s + math.pi, eave - 0.47, eave + 0.04)
    rho = bay * r / 2
    zs = eave - 0.55 - rho - 0.27
    for b in range(1, bays):                                                       # the lesenes
        a = a_s + b * bay
        K.relief(wall, cx + r * math.cos(a), cy + r * math.sin(a), math.cos(a), math.sin(a), -0.25, 0.2, quad(-0.27, 0.5, 0.27, zs + 0.02))
    for b in range(bays):                                                          # the blind arcade
        am = a_s + (b + 0.5) * bay
        pairs = [(((rho + 0.27) * math.cos(th), zs + (rho + 0.27) * math.sin(th)), ((rho - 0.27) * math.cos(th), zs + (rho - 0.27) * math.sin(th)))
                 for th in (math.pi - math.pi * k / 16 for k in range(17))]
        curved_band(wall, cx, cy, r, am, pairs, -0.25, 0.2)
    R0 = r + 0.55
    coursed_cone(roof, cx, cy, R0, eave, R0 * rise, a_s, a_s + math.pi, 40, max(4, round(R0 / 0.55)), lip=0.08, thick=0.3)


# ------------------------------------------------------------------ the church of St John
CX0, CY0, CX1, CY1 = CHURCH
TC = 1.0
GW = [H(2.3, 5.6, 1.3, 4.8, 'pointed', 0.3, 0.45), H(6.0, 5.6, 1.3, 4.8, 'pointed', 0.3, 0.45), H(17.0, 5.6, 1.3, 4.8, 'pointed', 0.3, 0.45)]
CDOOR = door_hole(6.0, 1.8, 3.3, 2, 0.3)
EW = [H(7.2, 12.3, 0.75, 1.6, 'round', 0.25, 0.3), H(7.2, 15.0, 1.0, 1.0, 'circle', 0.25, 0.25)]
cf, cwt, cz1 = gabled(CHURCH, 12.0, 44.0, 'x', 'render', 'shingle', TC, {0: GW + [CDOOR], 1: EW}, over=0.6, verge=0.5, course=0.66, thick=0.36)


def gothic(f, hole, t):
    """A late Gothic window in its reveal: the frame, a mullion parting two pointed lights, a ring in the head."""
    u, z, w, h, shape, sp, sb = hole
    glaze(f, hole, t, frame='trim', bars=False, sill='trim')
    xf, yf = f.at(u)
    d0, d1 = -t + 0.06, -t + 0.2
    spring = h - 0.62 * w
    K.relief('trim', xf, yf, f.nx, f.ny, d0, d1, quad(-0.07, z, 0.07, z + spring + 0.12))
    for c in (-w / 4, w / 4):
        x2, y2 = f.at(u + c)
        K.relief('trim', x2, y2, f.nx, f.ny, d0, d1, [(a, z + b) for a, b in K.arch_band(w / 2, h - 0.31 * w, w / 2 - 0.2, h - 0.31 * w - 0.14, 'pointed')])
    ring_relief('trim', f, u, z + h - 0.21 * w, 0.15 * w, 0.15 * w - 0.1, d0, d1)


for hole in GW:
    gothic(cf[0], hole, TC)
portal(cf[0], 6.0, 1.8, 3.3, TC, orders=2, step=0.3)
glaze(cf[1], EW[0], TC, frame='iron', bars=False)
glaze(cf[1], EW[1], TC, frame='trim', bars=False, sill=None)
ring_relief('trim', cf[1], 7.2, 15.5, 0.98, 0.78, -0.08, 0.1)
for k in (0, 2):                                                                    # the eaves' moulding
    f = cf[k]
    x, y = f.at(f.L / 2)
    K.relief('render', x, y, f.nx, f.ny, -0.1, 0.3, quad(-f.L / 2 - 0.3, cwt - 0.55, f.L / 2 + 0.3, cwt))
    K.relief('render', x, y, f.nx, f.ny, -0.1, 0.16, quad(-f.L / 2 - 0.16, cwt - 0.85, f.L / 2 + 0.16, cwt - 0.55))
apse(*APSES[0], 9.6, 0.0, 5, (1, 2, 3), win=(0.45, 1.55, 4.0))
for cx, cy, r in APSES[1:]:
    apse(cx, cy, r, 8.4, 0.0, 3, (1,), win=(0.42, 1.4, 3.6))
K.spire(CX1 + 0.3, 0.0, cz1 + 0.1, 0.08, 0.4, M['iron'], sides=6, finial='cross', finial_mat=M['iron'], name='churchCross')

# ------------------------------------------------------------------ the bell tower
TX0, TY0, TX1, TY1 = TOWER
TH, TT = 25.0, 1.15
TCX, TCY = (TX0 + TX1) / 2, (TY0 + TY1) / 2
tf = faces_of(TOWER)
B1, B2 = 14.0, 19.6
TZ = 7.6                                         # the ashlar storeys end under the first frieze


def belfry(f, u, z, w, h, n, t, c=0.34):
    """A belfry opening's lights: n little arches on n - 1 colonnettes with cushion capitals and bases under
    the opening's arch, the tympanum over them set back in the reveal."""
    xf, yf = f.at(u)
    zs = z + h - w / 2
    ws = (w - (n - 1) * c) / n
    ro = w / 2 + 0.06
    pts = [(ro * math.cos(a), zs + ro * math.sin(a)) for a in (math.pi - math.pi * k / 20 for k in range(21))]
    for j in range(n - 1, -1, -1):
        uc = -w / 2 + ws / 2 + j * (ws + c)
        pts += [(uc + ws / 2 * math.cos(a), zs + ws / 2 * math.sin(a)) for a in (math.pi * k / 10 for k in range(11))]
    pts = [p for i, p in enumerate(pts) if i == 0 or math.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1]) > 1e-4]
    K.relief('trim', xf, yf, f.nx, f.ny, -t - 0.05, -0.3, pts)
    for j in range(1, n):
        uc = -w / 2 + j * (ws + c) - c / 2
        x, y = f.at(u + uc, -t / 2 - 0.05)
        oct_ = [(x + 0.14 * math.cos(math.pi * k / 4), y + 0.14 * math.sin(math.pi * k / 4)) for k in range(8)]
        K.solid('trim', oct_, z + 0.2, zs - 0.4)
        K.box('trim', x - 0.21, y - 0.21, x + 0.21, y + 0.21, z - 0.05, z + 0.22)
        K.relief('trim', xf, yf, f.nx, f.ny, -t - 0.05, -0.3, [(uc - 0.17, zs - 0.42), (uc + 0.17, zs - 0.42), (uc + c / 2 + 0.12, zs + 0.05), (uc - c / 2 - 0.12, zs + 0.05)])
    K.relief('trim', xf, yf, f.nx, f.ny, -0.12, 0.2, quad(-w / 2 - 0.2, z - 0.22, w / 2 + 0.2, z + 0.03))


for k, f in enumerate(tf):
    full = k in (0, 2)
    u0, u1 = (0.0, f.L) if full else (TT, f.L - TT)
    mid = f.L / 2
    holes = [H(mid, B1, 2.7, 3.5, 'round'), H(mid, B2, 3.7, 3.4, 'round')]
    slits = [H(mid, 4.4, 0.32, 1.3, 'round', 0.22, 0.3), H(mid, 9.0, 0.32, 1.3, 'round', 0.22, 0.3)] if k == 0 else (
        [H(mid, 9.0, 0.32, 1.3, 'round', 0.22, 0.3)] if k == 1 else [])
    piece('stone', f, quad(u0, -0.3, u1, TZ), TT, [h for h in slits if h[1] < TZ])       # ashlar below, whitewashed above
    piece('render', f, quad(u0, TZ, u1, TH), TT, holes + [h for h in slits if h[1] > TZ])
    belfry(f, mid, B1, 2.7, 3.5, 2, TT)
    belfry(f, mid, B2, 3.7, 3.4, 3, TT)
    for hole in slits:
        glaze(f, hole, TT, frame='iron', bars=False, sill=None)
    for a, b in ((u0 - 0.22, 0.75), (f.L - 0.75, u1 + 0.22)) if full else ((0.0, 0.75), (f.L - 0.75, f.L)):     # the corner lesenes
        x, y = f.at((a + b) / 2)
        K.relief('stone', x, y, f.nx, f.ny, -0.1, 0.2, quad(-(b - a) / 2, 0.8, (b - a) / 2, TZ))
        K.relief('render', x, y, f.nx, f.ny, -0.1, 0.2, quad(-(b - a) / 2, TZ, (b - a) / 2, TH - 0.6))
    for z in (7.6, 13.1, 19.0, TH - 0.6):
        frieze('trim', f, 0.75, f.L - 0.75, z, max(3, round((f.L - 1.5) / 1.05)))
TOUT = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.band('trim', TOUT, -0.3, 0.8, 0.28)
K.band('trim', TOUT, 0.79, 0.98, 0.14)
K.band('trim', TOUT, TH - 0.3, TH + 0.06, 0.36)
K.box('shade', TX0 + TT + 0.5, TY0 + TT + 0.5, TX1 - TT - 0.5, TY1 - TT - 0.5, 12.9, TH - 0.1)
SR = (TX1 - TX0) / 2 + 0.5
coursed_cone('shingle', TCX, TCY, SR * math.sqrt(2), TH, 13.0, math.pi / 4, math.pi / 4 + 2 * math.pi, 4, 22, lip=0.1, thick=0.45, closed=True)
K.spire(TCX, TCY, TH + 12.85, 0.1, 0.45, M['iron'], sides=8, finial='cross', finial_mat=M['gold'], name='towerCross')

# ------------------------------------------------------------------ the Planta Tower
PX0, PY0, PX1, PY1 = PLANTA
PH, PT = 21.0, 1.3
pf = faces_of(PLANTA)


def pw(u, z, w=0.75, h=1.05):
    return H(u, z, w, h, 'rect', 0.22, 0.3)


PDOOR = door_hole(4.0, 1.4, 2.8, 1, 0.3)
PHOLES = {0: [pw(4.0, 8.4), pw(2.4, 12.4), pw(5.6, 12.4), H(4.0, 16.3, 0.8, 1.5, 'round', 0.22, 0.3), pw(4.0, 19.2, 0.6, 0.75)],
          1: [PDOOR, pw(4.0, 4.6), pw(2.5, 8.4), pw(5.5, 8.4), pw(2.5, 12.4), pw(5.5, 12.4), H(4.0, 16.3, 0.8, 1.5, 'round', 0.22, 0.3), pw(4.0, 19.2, 0.6, 0.75)],
          2: [pw(4.0, 12.4), pw(4.0, 16.4)],
          3: [pw(4.0, 12.4), pw(4.0, 19.2, 0.6, 0.75)]}
for k, f in enumerate(pf):
    full = k in (0, 2)
    piece('render', f, quad(0.0, -0.3, f.L, PH) if full else quad(PT, -0.3, f.L - PT, PH), PT, PHOLES[k])
    for hole in PHOLES[k]:
        if hole is PDOOR:
            continue
        glaze(f, hole, PT, frame='frame', bars=True, sill='trim')
        surround('trim', f, hole)
    if full:                                                                        # the swallowtail merlons
        spots = [0.525 + (f.L - 1.05) * j / 4 for j in range(5)]
    else:
        spots = [PT + 0.4 + 0.525 + (f.L - 2 * PT - 0.8 - 1.05) * j / 2 for j in range(3)]
    for u in spots:
        x, y = f.at(u)
        K.relief('render', x, y, f.nx, f.ny, -0.68, -0.02, [(-0.525, PH - 0.05), (0.525, PH - 0.05), (0.525, PH + 1.95), (0.0, PH + 1.4), (-0.525, PH + 1.95)])
        K.relief('trim', x, y, f.nx, f.ny, -0.71, 0.01, [(-0.56, PH + 2.0), (0.0, PH + 1.46), (0.56, PH + 2.0), (0.525, PH + 1.86), (0.0, PH + 1.32), (-0.525, PH + 1.86)])
portal(pf[1], 4.0, 1.4, 2.8, PT, orders=1, step=0.3)
POUT = [(PX0, PY0), (PX1, PY0), (PX1, PY1), (PX0, PY1)]
for k, f in enumerate(pf):                                                          # the plinth, open at the door
    spans = [(0.0, 4.0 - 1.15), (4.0 + 1.15, f.L)] if k == 1 else [(0.0, f.L)]
    for a, b in spans:
        a, b = (a - 0.24 if a == 0.0 and k in (0, 2) else a), (b + 0.24 if b == f.L and k in (0, 2) else b)
        x, y = f.at((a + b) / 2)
        K.relief('trim', x, y, f.nx, f.ny, -0.1, 0.22, quad(-(b - a) / 2, -0.3, (b - a) / 2, 0.75))
K.band('trim', POUT, PH - 0.3, PH + 0.08, 0.16)
for z in (6.6, 14.4):
    K.band('render', POUT, z - 0.12, z + 0.12, 0.1)
PR = (PX1 - PX0) / 2 - 0.7
coursed_cone('shingle', (PX0 + PX1) / 2, (PY0 + PY1) / 2, PR * math.sqrt(2), PH + 0.35, 4.2, math.pi / 4, math.pi / 4 + 2 * math.pi, 4, 8, lip=0.09, thick=0.45, closed=True)
K.spire((PX0 + PX1) / 2, (PY0 + PY1) / 2, PH + 4.45, 0.08, 0.3, M['iron'], sides=6, finial='ball', finial_mat=M['iron'], name='plantaBall')


# ------------------------------------------------------------------ the convent's ranges round the cloister court
def rw(u, z, w=0.85, h=1.25):
    return H(u, z, w, h, 'rect', 0.18, 0.22)


NDOOR = door_hole(2.6, 1.2, 2.6, 1, 0.25)
NHOLES = {1: [NDOOR, rw(4.55, 1.2), rw(1.7, 4.3), rw(3.9, 4.3), rw(1.7, 7.2), rw(3.9, 7.2), H(2.8, 10.4, 0.6, 0.9, 'round', 0.18, 0.2)],
          0: [rw(1.9 + 3.3 * j, z) for j in range(9) for z in (1.2, 4.3, 7.2)]}
nf, nwt, nz1 = gabled(NORTH, 9.8, 42.0, 'x', 'render', 'tileX', 0.75, NHOLES, ridge='ridgeT')
for k, hs in NHOLES.items():
    for hole in hs:
        if hole is not NDOOR:
            glaze(nf[k], hole, 0.75)
portal(nf[1], 2.6, 1.2, 2.6, 0.75, orders=1, step=0.25)
WDOOR = door_hole(3.3, 1.2, 2.6, 1, 0.25)
WHOLES = {0: [WDOOR, rw(1.3, 1.2), rw(5.3, 1.2), rw(1.8, 4.0), rw(4.8, 4.0), rw(1.8, 6.6), rw(4.8, 6.6), H(3.3, 9.6, 0.6, 0.9, 'round', 0.18, 0.2)]}
wf, wwt, wz1 = gabled(WEST, 9.0, 42.0, 'y', 'render', 'tileY', 0.75, WHOLES, ridge='ridgeT')
for hole in WHOLES[0]:
    if hole is not WDOOR:
        glaze(wf[0], hole, 0.75)
portal(wf[0], 3.3, 1.2, 2.6, 0.75, orders=1, step=0.25)
for x, y, z0 in ((-19.0, 21.5, 11.2), (-9.0, 21.5, 11.2), (1.5, 21.5, 11.2), (-23.7, 3.0, 10.4), (-23.7, 13.0, 10.4)):
    K.chimney(x, y, z0, 2.4, w=0.85, role='render', cap='trim')

# ------------------------------------------------------------------ the Holy Cross chapel, on its trefoil plan
HDOOR = door_hole(3.0, 1.2, 2.6, 1, 0.25)
HHOLES = {3: [HDOOR, H(3.0, 4.7, 0.5, 1.3, 'round', 0.22, 0.28), H(3.0, 8.6, 0.4, 1.0, 'round', 0.18, 0.2)],
          1: [H(3.0, 8.5, 0.4, 1.1, 'round', 0.18, 0.22)]}
hf, hwt, hz1 = gabled(CHAPEL, 8.6, 45.0, 'x', 'render', 'shingle', 0.8, HHOLES, over=0.45, verge=0.35, course=0.6)
for k, hs in HHOLES.items():
    for hole in hs:
        if hole is not HDOOR:
            glaze(hf[k], hole, 0.8, frame='iron', bars=False)
portal(hf[3], 3.0, 1.2, 2.6, 0.8, orders=1, step=0.25)
for (cx, cy, r), facing in zip(CONCHS, (0.0, -90.0, 90.0)):
    apse(cx, cy, r, 5.8, facing, 3, (1,), t=0.75, win=(0.4, 1.3, 2.6))
K.spire(CHAPEL[2] + 0.2, (CHAPEL[1] + CHAPEL[3]) / 2, hz1 + 0.1, 0.07, 0.35, M['iron'], sides=6, finial='cross', finial_mat=M['iron'], name='chapelCross')

# ------------------------------------------------------------------ the walled garden: its gate, beds and fruit trees
GX0, GY0, GX1, GY1 = GARDEN
GT, GH = 0.5, 2.2
gfs = faces_of(GARDEN)
GATE = H(3.0, 0.0, 1.5, 2.55, 'round')
for k, f in enumerate(gfs):
    if k == 0:
        u = GATE[0]
        piece('render', f, [(0.0, -0.3), (f.L, -0.3), (f.L, GH), (u + 1.5, GH), (u + 1.3, 3.5), (u - 1.3, 3.5), (u - 1.5, GH), (0.0, GH)], GT, [GATE])
        x, y = f.at(u)
        K.relief('trim', x, y, f.nx, f.ny, -0.04, 0.08, K.arch_band(1.56 + 0.4, 2.58 + 0.2, 1.56, 2.58, 'round'))
    else:
        piece('render', f, quad(0.0, -0.3, f.L, GH) if k == 2 else quad(GT, -0.3, f.L - GT, GH), GT)
for y0 in (GY0, GY1 - GT):
    K.prism_x('shingle', GX0 - 0.12, GX1 + 0.12, [(y0 - 0.12, GH - 0.06), (y0 + GT + 0.12, GH - 0.06), (y0 + GT / 2, GH + 0.3)])
for x0 in (GX0, GX1 - GT):
    K.prism_y('shingle', GY0 - 0.12, GY1 + 0.12, [(x0 - 0.12, GH - 0.06), (x0 + GT + 0.12, GH - 0.06), (x0 + GT / 2, GH + 0.3)])
K.prism_x('shingle', GX0 + GATE[0] - 1.42, GX0 + GATE[0] + 1.42, [(GY0 - 0.12, 3.44), (GY0 + GT + 0.12, 3.44), (GY0 + GT / 2, 3.75)])
for bx0, bx1 in ((6.7, 8.3), (9.7, 12.8), (13.3, 16.3)):
    for by0, by1 in ((5.3, 9.3), (10.7, 14.8)):
        K.box('board', bx0, by0, bx1, by1, -0.2, 0.35)
        K.box('soil', bx0 + 0.09, by0 + 0.09, bx1 - 0.09, by1 - 0.09, 0.3, 0.39)
        rows = max(1, int((bx1 - bx0) / 0.7))
        for i in range(rows):
            x = bx0 + (bx1 - bx0) * (i + 0.5) / rows
            n = int((by1 - by0) / 0.55)
            for j in range(n):
                K.blob('veg', x, by0 + (by1 - by0) * (j + 0.5) / n, 0.5, rng.uniform(0.2, 0.28), 0.75)

# ------------------------------------------------------------------ the cemetery and its graves
MX0, MY0, MX1, MY1 = CEMETERY
MT, MH = 0.45, 1.3
for x0, y0, x1, y1 in ((MX0, MY0, MX1, MY0 + MT), (MX1 - MT, MY0 + MT, MX1, MY1 - MT), (MX0 + 2.0, MY1 - MT, MX1, MY1), (MX0, MY0 + MT, MX0 + MT, -10.0)):
    K.box('render', x0, y0, x1, y1, -0.3, MH)
    if x1 - x0 > y1 - y0:
        K.prism_x('shingle', x0 - 0.08, x1 + 0.08, [(y0 - 0.1, MH - 0.05), (y1 + 0.1, MH - 0.05), ((y0 + y1) / 2, MH + 0.28)])
    else:
        K.prism_y('shingle', y0 - 0.08, y1 + 0.08, [(x0 - 0.1, MH - 0.05), (x1 + 0.1, MH - 0.05), ((x0 + x1) / 2, MH + 0.28)])
grng = random.Random(77)
for c in GRAVE_COLS:
    y = -18.5
    while y < 1.7:
        if grng.random() < 0.86:
            K.box('trim', c - 0.85, y - 0.42, c + 0.85, y + 0.42, -0.1, 0.16)
            K.box('bed', c - 0.76, y - 0.33, c + 0.76, y + 0.33, 0.08, 0.24)
            if grng.random() < 0.55:                                                  # a wrought-iron cross
                K.box('iron', c - 0.98, y - 0.045, c - 0.9, y + 0.045, -0.1, 1.2)
                K.box('iron', c - 0.97, y - 0.32, c - 0.91, y + 0.32, 0.82, 0.89)
            else:                                                                     # a headstone
                K.box('trim', c - 1.0, y - 0.3, c - 0.86, y + 0.3, -0.1, 0.75)
                K.prism_y('trim', y - 0.3, y + 0.3, [(c - 1.0, 0.74), (c - 0.86, 0.74), (c - 0.93, 0.93)])
            for _ in range(3):
                K.blob(grng.choice(('flowerY', 'flowerW', 'veg')), c - 0.45 + grng.uniform(0.0, 1.0), y + grng.uniform(-0.2, 0.2), 0.3, 0.14)
        y += 1.45


# ------------------------------------------------------------------ the village: Engadine houses
def engadine(box, front, side, wall, seed, eave=9.0, pitch=24.0):
    """An Engadine house: thick rendered walls, its funnel windows deep in splayed reveals, each in a sgraffito
    panel framed in relief; the round-arched barn gate and the house door in the gable front; a shallow roof
    of stone slabs with wide eaves and a chimney."""
    rr = random.Random(seed)
    along = 'y' if front in (0, 2) else 'x'
    T = 0.85
    fs = faces_of(box)
    Lf, Ls = fs[front].L, fs[side].L

    def fw(u, z, w=0.62, h=0.85):
        return H(u, z, w, h, 'rect', 0.38, 0.3)
    gate, door = H(0.32 * Lf, 0.0, 2.6, 3.3, 'round'), H(0.76 * Lf, 0.0, 1.1, 2.4, 'rect')
    top = fw(0.5 * Lf, 9.0, 0.5, 0.6)
    fwins = [fw(0.2 * Lf, 4.3), fw(0.5 * Lf, 4.3), fw(0.8 * Lf, 4.3), fw(0.32 * Lf, 6.9), fw(0.7 * Lf, 6.9)]
    swins = [fw(0.3 * Ls, 1.3, 0.5, 0.7), fw(0.62 * Ls, 1.3, 0.5, 0.7), fw(0.22 * Ls, 4.3), fw(0.5 * Ls, 4.3), fw(0.78 * Ls, 4.3),
             fw(0.35 * Ls, 6.9), fw(0.65 * Ls, 6.9)]
    gabled(box, eave, pitch, along, wall, 'slate', T, {front: [gate, door, top] + fwins, side: swins}, over=0.8, verge=0.8, course=0.55)
    ff, sf = fs[front], fs[side]
    for f, hs in ((ff, fwins), (sf, swins)):
        for hole in hs:
            glaze(f, hole, T, frame='frame', bars=True, sill=None)
            sgraffito(f, hole)
    glaze(ff, top, T, frame='frame', bars=False, sill=None)
    surround('frameS', ff, top, 0.05, 0.12, -0.03, 0.09)
    u = gate[0]                                                                   # the barn gate: its leaves deep in the arch, a sgraffito arch framed in relief
    x, y = ff.at(u, -T + 0.12)
    K.opening('barn', x, y, 0.0, 2.7, 3.35, ff.nx, ff.ny, 'round', 0.14)
    xf, yf = ff.at(u)
    K.relief('door', xf, yf, ff.nx, ff.ny, -T + 0.13, -T + 0.22, quad(-0.06, 0.0, 0.06, 3.3 - 1.3))
    K.relief('door', xf, yf, ff.nx, ff.ny, -T + 0.13, -T + 0.21, quad(-1.15, 0.0, -0.25, 2.1))
    K.relief('sgraf', xf, yf, ff.nx, ff.ny, -0.03, 0.025, K.arch_band(2.66 + 0.7, 3.33 + 0.35, 2.66, 3.33, 'round'))
    K.relief('frameS', xf, yf, ff.nx, ff.ny, -0.03, 0.09, K.arch_band(2.66 + 0.7 + 0.24, 3.33 + 0.35 + 0.12, 2.66 + 0.66, 3.33 + 0.33, 'round'))
    u = door[0]                                                                   # the house door in its stone frame
    x, y = ff.at(u, -T + 0.1)
    K.opening('door', x, y, 0.0, 1.2, 2.45, ff.nx, ff.ny, 'rect', 0.14)
    surround('trim', ff, door, 0.0, 0.2, -0.04, 0.1)
    xf, yf = ff.at(u)
    K.relief('trim', xf, yf, ff.nx, ff.ny, -T, 0.45, quad(-0.85, -0.3, 0.85, 0.15))
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    off = rr.uniform(-0.25, 0.25) * Ls
    if along == 'y':
        K.chimney(cx + 0.6, cy + off, eave + 0.9, 1.9, w=0.8, role=wall, cap='trim')
    else:
        K.chimney(cx + off, cy + 0.6, eave + 0.9, 1.9, w=0.8, role=wall, cap='trim')
    return ff


HOUSE_FRONTS = [engadine(HOUSES[0], 1, 0, 'renderB', 11), engadine(HOUSES[1], 1, 0, 'renderC', 12), engadine(HOUSES[2], 1, 0, 'render', 13)]

K.build(ROLES, 'ms')


# ------------------------------------------------------------------ the valley's meadows: spruce and larch in groups, grass, people
def keep_clear(x, y, r):
    xm, ym = to_m(x, y)
    rm = r / S
    return foot_d(xm, ym) < rm + 1.6 or gravel_at(xm, ym) or in_rect(xm, ym, GARDEN, rm + 1.0) or in_rect(xm, ym, CEMETERY, rm + 1.0)


SPRUCE = ('#2c5232', '#355d38', '#28482f')
LARCH = ('#6f9444', '#7da04c', '#62873d')
for k, (x, y, r, kind, cols, size, cap) in enumerate(((-33.0, 13.0, 7.0, 'conifer', SPRUCE, 0.16, 8), (-33.0, 1.0, 4.5, 'conifer', LARCH, 0.15, 4),
                                                     (-12.0, 27.0, 6.0, 'conifer', SPRUCE, 0.15, 6), (4.0, 26.0, 4.0, 'conifer', LARCH, 0.15, 4),
                                                     (-33.5, -20.5, 3.0, 'broadleaf', None, 0.075, 2))):
    tx, ty = PL.xy(x, y)
    wood(land, (tx, ty, r * S), kind=kind, size=size, density=1.5, cap=cap, seed=31 + 7 * k, colours=cols, edge=0.2, gaps=0.05, avoid=keep_clear)
for k, (x, y) in enumerate(((15.4, 13.9), (7.4, 14.0))):                          # the garden's fruit trees
    tx, ty = PL.xy(x, y)
    wood(land, (tx, ty, 0.9 * S), kind='broadleaf', size=0.06, density=2.0, cap=1, seed=90 + k, colours=('#4f8034', '#5b8b3a', '#477430'), edge=0.0, gaps=0.0)
for k, (x, y, r, cap) in enumerate(((1.0, -33.0, 2.4, 3), (14.5, -24.5, 2.2, 2), (20.5, 9.0, 2.0, 2), (14.5, 19.5, 2.2, 3))):   # low bushes in the meadow
    tx, ty = PL.xy(x, y)
    wood(land, (tx, ty, r * S), kind='broadleaf', size=0.05, density=1.8, cap=cap, seed=70 + k, colours=('#4a7a33', '#568838', '#41702d'), edge=0.0, gaps=0.0, avoid=keep_clear)
for yf, side in ((2.85, -1.0), (4.65, 1.0)):                                     # rail fences along the lane, past the walls, rails outside
    x = 17.7
    while x < 23.6:
        K.box('barn', x - 0.08, yf - 0.08, x + 0.08, yf + 0.08, -0.1, 1.25)
        K.prism_x('barn', x - 0.08, x + 0.08, [(yf - 0.08, 1.25), (yf + 0.08, 1.25), (yf, 1.36)])
        x += 1.95
    for z in (0.55, 1.0):
        K.box('barn', 17.7, min(yf + side * 0.06, yf + side * 0.14), 23.55, max(yf + side * 0.06, yf + side * 0.14), z, z + 0.12)
grass_drifts(land, None, size=0.022, density=1.4, cap=520, seed=58, colours=('#80963f', '#8f9a4a', '#6e8d3b'), avoid=keep_clear)
SPOTS = [(-2.4, -17.0), (-0.8, -18.2), (7.0, -27.4), (3.3, -4.0), (2.6, 1.4), (2.3, 12.0), (2.7, 13.7), (9.7, 3.3), (12.4, 10.0), (6.4, 18.0),
         (7.5, -6.5), (10.4, -12.5), (-24.9, -8.3), (-24.6, -12.8), (-21.0, -19.6), (-3.4, -25.0), (-3.6, -27.2), (21.0, 4.0)]
K.people(SPOTS, PL.people_scale(1.5), seed=5151)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('mustair')
