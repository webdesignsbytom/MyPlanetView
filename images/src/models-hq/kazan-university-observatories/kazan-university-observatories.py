# Kazan University's Engelhardt Astronomical Observatory in the high-quality look (hq.py, parts.py, scenery.py):
# in its clearing in the forest outside Kazan, the long low neoclassical main building, pale yellow with white
# pilasters, cornices and window frames, its two-storey middle with a portico of four columns under a pediment,
# the drum and great silver dome of the big refractor rising from it, its wings ending in towers with their own
# domes; out on the lawn a round domed pavilion, a small square one with its dome and the meridian-circle hall
# with the slits across its roof; gravel paths among them fading out in the grass; birch and pine round the
# clearing in groups. The ground is one piece with the base.
# Run: blender -b --factory-startup -P kazan-university-observatories.py -- kazan-university-observatories-1024.png 1024 kazan-university-observatories.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN
from mathutils import noise as mnoise

setup(base=False)
S = 0.05
PK = Plan(S)
TH = math.radians(-20.0)                      # the main front turned to the camera
CT, ST = math.cos(TH), math.sin(TH)
MAIN = (-6.5, 6.5, -1.0, 13.0)                # the two-storey middle
WINGS = [(-17.0, -6.5, 1.0, 11.0), (6.5, 17.0, 1.0, 11.0)]
TOWERS = [(-23.0, -17.0, 0.0, 12.0), (17.0, 23.0, 0.0, 12.0)]
E_MAIN, E_WING, E_TOWER = 10.5, 6.8, 9.5
DOME_C = (0.0, 6.0)
ROUND = (-14.0, -14.5)                        # the round domed pavilion
SQUARE = (-23.5, -8.0)                        # the small square one
MERID = (10.5, 17.5, -16.0, -10.5)            # the meridian-circle hall
PATHS = [[(0.0, -5.6), (0.0, -11.5)], [(0.0, -11.5), (-11.2, -13.6)], [(-14.0, -11.6), (-23.5, -11.4)], [(0.0, -11.5), (6.0, -17.2), (11.6, -17.2)]]
APPROACH = ((0.0, -11.5), (-1.5, -27.0))
BACK_WOOD = [(-17.0, 21.0, 6.0), (15.0, 20.0, 6.0)]                # tall pines and birch behind, over the wings
SIDE_WOOD = [(-26.5, 5.0, 4.0), (26.5, 5.0, 4.0), (25.5, -6.5, 3.0)]  # beside the end towers, clear of them
FRONT_WOOD = [(-19.5, -18.0, 2.5), (21.0, -17.0, 2.5)]              # low birch at the front corners, clear of the pavilions' view


def to_tile(u, v):
    return ((u * CT - v * ST) * S, (u * ST + v * CT) * S)


def to_local(x, y):
    u, v = x / S, y / S
    return (u * CT + v * ST, -u * ST + v * CT)


def in_rect(u, v, r, m=0.0):
    return r[0] - m < u < r[1] + m and r[2] - m < v < r[3] + m


def seg_d(u, v, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((u - a[0]) * dx + (v - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(u - a[0] - t * dx, v - a[1] - t * dy), t


def path_d(u, v):
    return min(seg_d(u, v, a, b)[0] for p in PATHS for a, b in zip(p, p[1:]))


def hill(x, y):
    """The clearing nearly level, the forest floor rising a little behind, all coming down inside the rim."""
    u, v = to_local(x, y)
    z = 1.6 * sst(14.0, 30.0, v) + 0.2 * mnoise.noise(Vector((x * 2.4, y * 2.4, 1.3)))
    return S * z * (1.0 - sst(1.1, 1.42, math.hypot(x, y))) + 0.004 * mnoise.noise(Vector((x * 1.6, y * 1.6, 3.7)))


BUILT = [MAIN, (-6.5, 6.5, -5.8, -1.0)] + WINGS + TOWERS + [MERID, (ROUND[0] - 3.2, ROUND[0] + 3.2, ROUND[1] - 3.2, ROUND[1] + 3.2),
                                                           (SQUARE[0] - 2.8, SQUARE[0] + 2.8, SQUARE[1] - 2.8, SQUARE[1] + 2.8)]


class Site:
    """The gravel paths, the lawn round the buildings kept clear."""
    order = 0

    def __init__(self, land):
        self.gravel = land.mat(material('kzGravel', '#c9bea6', 0.95, vary='#bcb199', vary_scale=1.0 / (0.6 * S), bump=0.4, bump_scale=1.0 / (0.06 * S)))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        u, v = to_local(x, y)
        if path_d(u, v) < 0.9:
            return self.gravel
        d, t = seg_d(u, v, *APPROACH)
        if d < 1.4 * (1.0 - t ** 1.5):
            return self.gravel
        return 0

    def clear(self, x, y, r):
        u, v = to_local(x, y)
        m = r / S + 0.6
        if any(in_rect(u, v, b, m) for b in BUILT):
            return False
        return path_d(u, v) > 1.2 + m and seg_d(u, v, *APPROACH)[0] > 1.6 + m

    def dress(self):
        pass


land = Land(base=hill, grass=('#6d8f47', '#7b9b52'), earth='#7a5f42')
site = land.add(Site(land))
land.build(rings=320, segs=1000)


def zg(u, v):
    return land.z(*to_tile(u, v)) / S


# ------------------------------------------------------------------ materials
WALL = cavity(material('kzWall', '#e4cf92', 0.85, vary='#dcc688', vary_scale=1.0 / (2.0 * S), bump=0.15, bump_scale=1.0 / (0.05 * S)), 0.03, 0.55)
TRIM = cavity(material('kzTrim', '#efece3', 0.8, vary='#e6e3da', vary_scale=1.0 / (2.0 * S)), 0.03, 0.55)
SOCLE = cavity(material('kzSocle', '#b9b3a6', 0.9, vary='#aea89b', vary_scale=1.0 / (0.6 * S), bump=0.3, bump_scale=1.0 / (0.05 * S)), 0.03, 0.55)
ROOF = cavity(banded(material('kzRoof', '#647468', 0.6, vary='#5d6c61', vary_scale=1.0 / (2.0 * S), metallic=0.3), 'X', 0.5 / (0.55 * S), strength=0.25), 0.03, 0.6)
DOME = material('kzDome', '#c6cacc', 0.32, vary='#babfc2', vary_scale=1.0 / (1.5 * S), metallic=0.75)
GLASS = material('kzGlass', '#3c4852', 0.35)
DARK = material('kzDark', '#2a2d30', 0.9)
STEP = cavity(material('kzStep', '#bdb8ac', 0.9, vary='#b2ada1', vary_scale=1.0 / (0.5 * S), bump=0.3, bump_scale=1.0 / (0.05 * S)), 0.03, 0.55)
MATS = {'wall': WALL, 'trim': TRIM, 'socle': SOCLE, 'roof': ROOF, 'dome': DOME, 'glass': GLASS, 'dark': DARK, 'step': STEP}


def lathe_m(name, mat, prof, cx, cy, z0, segs=32, smooth=False):
    lathe(name, mat, [(r * S, z * S) for r, z in prof], PK.p(cx, cy, z0), segs=segs, smooth=smooth)


def place(build, z):
    """Builds a piece in the site's own frame, turns it into the scene's and sets it z (tile units) up."""
    before = set(bpy.data.objects)
    build()
    mw = Matrix.Translation((0.0, 0.0, z)) @ Matrix.Rotation(TH, 4, 'Z')
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = mw @ ob.matrix_world


def outline(r):
    u0, u1, v0, v1 = r
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


# ------------------------------------------------------------------ the pieces
def block(K, r, eave, rise, storeys, front_windows, left_windows, bays=None):
    """A block of the main building: its socle, its pale yellow walls, white pilasters at its corners and between
    the bays, its cornice, its windows framed in white, and its low hipped iron roof."""
    u0, u1, v0, v1 = r
    K.band('socle', outline(r), -0.8, 0.9, 0.25)
    K.box('wall', u0, v0, u1, v1, 0.0, eave)
    K.cornice('trim', outline(r), eave, out=0.6, h=0.9)
    for z in [eave * k / storeys for k in range(1, storeys)]:
        K.string_course('trim', outline(r), z, out=0.18, h=0.3)
    hs = eave / storeys
    for us in front_windows:
        for k in range(storeys):
            K.window(us, v0, 1.3 + k * hs + (0.2 if k else 0.0), 1.25, hs - 2.6, 0.0, -1.0, shape='rect', frame='trim', glass='glass', sill=True, hood='cornice' if k == 0 else None, bars=True)
    for vs in left_windows:
        for k in range(storeys):
            K.window(u0, vs, 1.3 + k * hs + (0.2 if k else 0.0), 1.25, hs - 2.6, -1.0, 0.0, shape='rect', frame='trim', glass='glass', sill=True, hood='cornice' if k == 0 else None, bars=True)
    if bays:
        K.pilasters(u0 + 0.3, v0, u1 - 0.3, v0, bays, 0.9, eave - 0.9, w=0.7, out=0.18)
    if rise:
        K.hip('roof', u0, v0, u1, v1, eave, rise, over=0.55)


def drum_dome(K, name, cx, cy, z0, r, h, dr, windows, facing):
    """A round drum on the roof, its windows round-headed in white frames, a cornice ring, and the observing dome
    of silver iron on its ring with the dark shutter slit up its face."""
    lathe_m(f'{name}Drum', WALL, [(r, 0.0), (r, h), (0.0, h)], cx, cy, z0, segs=40)
    lathe_m(f'{name}Base', TRIM, [(r + 0.25, 0.0), (r + 0.25, 0.6), (0.0, 0.6)], cx, cy, z0 - 0.1, segs=40)
    lathe_m(f'{name}Cornice', TRIM, [(r, 0.0), (r + 0.45, 0.25), (r + 0.45, 0.6), (0.0, 0.6)], cx, cy, z0 + h - 0.6, segs=40)
    for k in range(windows):
        t = 2 * math.pi * (k + 0.5) / windows
        c, s = math.cos(t), math.sin(t)
        K.window(cx + r * c, cy + r * s, z0 + 0.9, 0.8 if r < 3.5 else 1.0, h - 2.3, c, s, shape='round', frame='trim', glass='glass', sill=False, bars=False)
    zd = z0 + h
    lathe_m(f'{name}Ring', TRIM, [(dr + 0.12, 0.0), (dr + 0.12, 0.35), (0.0, 0.35)], cx, cy, zd, segs=40)
    prof = [(dr * math.cos(t * math.pi / 2), dr * math.sin(t * math.pi / 2)) for t in [k / 18 for k in range(19)]]
    lathe_m(f'{name}Dome', DOME, [(max(a, 0.0), b) for a, b in prof], cx, cy, zd + 0.3, segs=48, smooth=True)
    f = math.radians(facing)
    fx, fy = math.sin(f), -math.cos(f)
    for k in range(14):
        t0 = (k / 14) * math.pi / 2 * 0.95
        q, z = (dr + 0.02) * math.cos(t0), dr * math.sin(t0)
        K.relief('dark', cx + q * fx, cy + q * fy, fx, fy, -0.12, 0.05, [(-0.12 * dr - 0.1, zd + 0.3 + z - 0.2), (0.12 * dr + 0.1, zd + 0.3 + z - 0.2),
                                                                     (0.12 * dr + 0.1, zd + 0.3 + z + 0.2), (-0.12 * dr - 0.1, zd + 0.3 + z + 0.2)])


def main_building():
    K = Kit(PK)
    block(K, MAIN, E_MAIN, 1.2, 2, [-2.8, 2.8], [1.5, 5.5, 9.5], bays=None)
    for k, w in enumerate(WINGS):
        u0, u1 = w[0], w[1]
        n = 4
        block(K, w, E_WING, 2.4, 1, [u0 + (u1 - u0) * (j + 0.5) / n for j in range(n)], [3.5, 8.5] if k == 0 else [], bays=n)
    for k, t in enumerate(TOWERS):
        u0, u1 = t[0], t[1]
        block(K, t, E_TOWER, 0.9, 2, [(u0 + u1) / 2], [3.0, 9.0] if k == 0 else [], bays=None)
        K.pilasters(u0 + 0.35, t[2], u1 - 0.35, t[2], 1, 0.9, E_TOWER - 0.9, w=0.7, out=0.2)
        drum_dome(K, f'kzTower{k}', (u0 + u1) / 2, 6.0, E_TOWER + 0.1, 2.6, 3.0, 2.85, 6, -20.0)
    # the portico: steps, four columns, the entablature, the pediment and its roof
    for k, (v0, z1) in enumerate(((-5.8, 0.4), (-5.4, 0.8), (-5.0, 1.2))):
        K.box('step', -5.6 + 0.2 * k, v0, 5.6 - 0.2 * k, -1.0, -0.5, z1)
    K.colonnade(-4.2, -3.9, 4.2, -3.9, 4, 1.2, 7.6, 0.42, TRIM, cap_mat=TRIM, name='kzCol')
    K.box('trim', -5.0, -4.5, 5.0, -1.0, 8.8, 9.8)
    K.prism_y('roof', -4.5, -1.0, [(-5.3, 9.8), (5.3, 9.8), (0.0, 12.0)])
    K.pediment(-5.0, -4.5, 5.0, -4.5, 9.8, 2.0, out=0.45, role='trim', fill='wall')
    K.window(0.0, -1.0, 1.2, 1.8, 3.6, 0.0, -1.0, shape='round', frame='trim', glass='dark', sill=False, bars=False)   # the door
    drum_dome(K, 'kzMain', *DOME_C, E_MAIN + 0.2, 4.3, 4.6, 4.5, 8, -15.0)
    K.build(MATS, 'kzMain')


def pavilions():
    K = Kit(PK)
    # the round pavilion
    x, y = ROUND
    z = zg(x, y)
    lathe_m('kzRoundSocle', SOCLE, [(2.9, -0.6), (2.9, 0.7), (0.0, 0.7)], x, y, z, segs=40)
    drum_dome(K, 'kzRound', x, y, z + 0.7, 2.6, 4.2, 2.8, 4, -10.0)
    K.window(x, y - 2.6, z + 0.7, 1.1, 2.4, 0.0, -1.0, shape='round', frame='trim', glass='dark', sill=False, bars=False)
    # the small square pavilion with its dome
    x, y = SQUARE
    z = zg(x, y)
    r = (x - 2.4, x + 2.4, y - 2.4, y + 2.4)
    K.band('socle', outline(r), z - 0.8, z + 0.7, 0.2)
    K.box('wall', r[0], r[2], r[1], r[3], z, z + 4.2)
    K.cornice('trim', outline(r), z + 4.2, out=0.45, h=0.7)
    K.box('trim', r[0] + 0.2, r[2] + 0.2, r[1] - 0.2, r[3] - 0.2, z + 4.2, z + 4.5)
    K.window(x, r[2], z + 0.7, 1.0, 2.3, 0.0, -1.0, shape='rect', frame='trim', glass='dark', sill=False, bars=False)
    K.window(r[0], y, z + 1.5, 0.9, 1.6, -1.0, 0.0, shape='rect', frame='trim', glass='glass', sill=True, bars=True)
    lathe_m('kzSquareRing', TRIM, [(2.2, 0.0), (2.2, 0.3), (0.0, 0.3)], x, y, z + 4.5, segs=40)
    prof = [(2.0 * math.cos(t * math.pi / 2), 2.0 * math.sin(t * math.pi / 2)) for t in [k / 16 for k in range(17)]]
    lathe_m('kzSquareDome', DOME, [(max(a, 0.0), b) for a, b in prof], x, y, z + 4.8, segs=40, smooth=True)
    for k in range(10):
        t0 = (k / 10) * math.pi / 2 * 0.95
        q, zz = 2.02 * math.cos(t0), 2.0 * math.sin(t0)
        K.relief('dark', x - q * 0.34, y - q * 0.94, -0.34, -0.94, -0.1, 0.04, [(-0.3, z + 4.8 + zz - 0.16), (0.3, z + 4.8 + zz - 0.16), (0.3, z + 4.8 + zz + 0.16), (-0.3, z + 4.8 + zz + 0.16)])
    # the meridian-circle hall: a long low hall, its gable roof cut across by the two meridian slits
    u0, u1, v0, v1 = MERID
    z = min(zg(u0, v0), zg(u1, v0), zg(u0, v1), zg(u1, v1))
    eave, ridge = z + 4.4, z + 6.6
    vm = (v0 + v1) / 2
    K.band('socle', outline(MERID), z - 0.8, z + 0.7, 0.2)
    K.box('wall', u0, v0, u1, v1, z, eave)
    K.cornice('trim', outline(MERID), eave, out=0.4, h=0.6)
    for side in (-1.0, 1.0):                                         # the two roof slopes, the slits left open between their panels
        va, vb = (v0 - 0.5, vm) if side < 0 else (vm, v1 + 0.5)
        cuts = [u0 - 0.5, 12.6, 13.2, 14.8, 15.4, u1 + 0.5]
        for a, b in zip(cuts[0::2], cuts[1::2]):
            prof = [(va, eave - 0.05), (vm, ridge), (vm, ridge + 0.22), (va, eave + 0.17)] if side < 0 else [(vm, ridge + 0.22), (vm, ridge), (vb, eave - 0.05), (vb, eave + 0.17)]
            K.prism_x('roof', a, b, prof)
    for a, b in ((u0, 12.6), (13.2, 14.8), (15.4, u1)):                 # the gable's fill under the panels
        K.prism_x('wall', a, b, [(v0, eave), (v1, eave), (vm, ridge - 0.05)])
    for a, b in ((12.6, 13.2), (14.8, 15.4)):                           # and the slits' dark insides, set down
        K.prism_x('dark', a, b, [(v0 + 0.05, eave - 0.25), (v1 - 0.05, eave - 0.25), (vm, ridge - 0.35)])
    for uu in (12.9, 15.1):                                          # and down the front wall
        K.relief('dark', uu, v0, 0.0, -1.0, -0.05, 0.04, [(-0.3, z + 1.0), (0.3, z + 1.0), (0.3, eave - 0.2), (-0.3, eave - 0.2)])
    K.window(11.6, v0, z + 0.7, 0.95, 2.3, 0.0, -1.0, shape='rect', frame='trim', glass='dark', sill=False, bars=False)
    K.window(16.6, v0, z + 1.5, 0.9, 1.6, 0.0, -1.0, shape='rect', frame='trim', glass='glass', sill=True, bars=True)
    K.window(u0, vm, z + 1.5, 0.9, 1.6, -1.0, 0.0, shape='rect', frame='trim', glass='glass', sill=True, bars=True)
    K.build(MATS, 'kzPavilions')


Z0 = land.z(*to_tile(0.0, 6.0))
place(main_building, Z0)
place(pavilions, 0.0)


# ------------------------------------------------------------------ birch and pine round the clearing in groups, the lawn, the visitors
def groves(groups):
    def mask(x, y):
        u, v = to_local(x, y)
        return max(1.0 - math.hypot(u - cu, v - cv) / r for cu, cv, r in groups) + 0.25 * mnoise.noise(Vector((x * 2.4, y * 2.4, 6.6)))
    return mask


PINE = ('#38593a', '#2f4f33', '#41633f')
BIRCH = ('#7da650', '#8cb35a', '#6f9a48')
wood(land, groves(BACK_WOOD), kind='conifer', size=0.13, density=1.4, cap=60, seed=55, colours=PINE, gaps=0.05, edge=0.0)
wood(land, groves(SIDE_WOOD), kind='conifer', size=0.1, density=1.4, cap=50, seed=56, colours=PINE, gaps=0.05, edge=0.0)
wood(land, groves(BACK_WOOD + SIDE_WOOD), kind='broadleaf', size=0.07, density=1.8, cap=120, seed=57, colours=BIRCH, gaps=0.05, edge=0.0)
wood(land, groves(FRONT_WOOD), kind='broadleaf', size=0.05, density=2.6, cap=50, seed=58, colours=BIRCH, gaps=0.05, edge=0.0)
grass_drifts(land, None, size=0.016, density=2.2, cap=900, seed=29, colours=('#62833d', '#71904a', '#5a7a38'))

KP = Kit(PK)
spots = []
for u, v in ((-0.8, -8.5), (0.9, -13.5), (-7.0, -12.8), (6.5, -12.3), (-1.0, -20.0), (-17.5, -11.0)):
    x, y = to_tile(u, v)
    spots.append((x / S, y / S, land.z(x, y) / S))
KP.people(spots, PK.people_scale(1.5), seed=122730525)

render('kazan-university-observatories')
