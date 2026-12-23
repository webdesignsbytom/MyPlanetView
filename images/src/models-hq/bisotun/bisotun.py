# Bisotun, Kermanshah, Iran, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and kept low,
# as a museum model. At the foot of the great limestone cliff of Mount Bisotun, on the old road from Babylon to
# Ecbatana, stands the Safavid caravanserai of Shah Abbas: a square of buff brick round its courtyard, round towers at
# its corners and little domes over its cells, its tall portal with a pointed iwan under a band of turquoise tile.
# Inside, arcades of pointed arches run round the court with an iwan in the middle of each side and a platform in its
# middle. A camel caravan comes along the road to the gate past groves of poplars on the dry steppe.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P bisotun.py -- bisotun-1024.png 1024 bisotun.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.055, origin=(0.0, 0.0))
S = PL.S
OX0, OX1, OY0, OY1 = -12.0, 12.0, -16.0, 8.0       # the caravanserai, outside
IX0, IX1, IY0, IY1 = -7.0, 7.0, -11.0, 3.0          # its courtyard
TOP = 7.0                                           # the walls' height, metres
ROAD = [(0.0, -17.5), (-6.0, -20.5), (-14.0, -19.5), (-19.5, -14.0)]
ROAD_HALF = 1.6


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def road_half(x, y):
    """The road's half-width where (x, y) metres lies nearest it, tapering to nothing over its last 5 m, and how far off
    its line (x, y) is."""
    best, total, along = 1e9, 0.0, 0.0
    for (ax, ay), (bx, by) in zip(ROAD, ROAD[1:]):
        dx, dy = bx - ax, by - ay
        seg = math.hypot(dx, dy)
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (seg * seg)))
        d = math.hypot(x - ax - t * dx, y - ay - t * dy)
        if d < best:
            best, along = d, total + t * seg
        total += seg
    return ROAD_HALF * smooth((total - along) / 5.0), best


class Road:
    """The old road of beaten earth to the caravanserai's gate, narrowing away into the steppe before the rim."""
    order = 0

    def __init__(self, land_):
        self.i = land_.mat(material('biRoad', '#cbb58c', 0.95, vary='#c0a981', vary_scale=40.0, bump=0.3, bump_scale=300.0))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        half, d = road_half(x / S, y / S)
        if d >= half:
            return None
        return self.i

    def clear(self, x, y, r):
        half, d = road_half(x / S, y / S)
        return d > half + r / S

    def dress(self):
        """Nothing to lay: the road is its colour."""


land = Land(grass=('#c2b383', '#b3a474'), earth='#aaa69c')            # the steep ground in the cliff's grey, no tan seams
land.add(Road(land))
ROCK = cliff(land, [(-1.4, 0.68), (-0.8, 0.76), (-0.2, 0.84), (0.4, 0.8), (1.0, 0.72), (1.4, 0.64)], height=0.5, seed=23,
             colours=('#aaa69c',), talus='#aaa69c', fade=0.3, back=0.35)
ROCK.R = 0.0                                        # one grey and no bed ledges: no lines across the face, the buttresses kept
land.build()
K = Kit(PL)


def gz(x, y, r=0.0):
    return land.ground(x * S, y * S, r * S) / S


def outline(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def ccw(pts):
    """The outline counter-clockwise, as the solids want it."""
    area = sum(ax * by - bx * ay for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]))
    return pts if area > 0 else pts[::-1]


def caravanserai(x, y, r):
    return OX0 - 2.6 - r < x < OX1 + 2.6 + r and OY0 - 2.6 - r < y < OY1 + 2.6 + r


# ------------------------------------------------------------------ materials
BRICK = material('biBrick', '#c9a878', 0.9, vary='#bf9d6e', vary_scale=30, bump=0.25, bump_scale=500)
ROOF = material('biRoof', '#c4ae86', 0.92, vary='#baa47c', vary_scale=40)
CAMEL = material('biCamel', '#b88a55', 0.9, vary='#ab7e4b', vary_scale=200, bump=0.4, bump_scale=900)
BLOBS = {}
SPOTS = []


def blob(mat, x, y, z, r, squash=1.0):
    BLOBS.setdefault(mat, []).append((PL.p(x, y, z), r * S, squash))


# ------------------------------------------------------------------ the caravanserai: its four ranges of cells round the court
for x0, y0, x1, y1 in ((OX0, OY0, OX1, IY0), (OX0, IY1, OX1, OY1), (OX0, IY0, IX0, IY1), (IX1, IY0, OX1, IY1)):
    K.box('brick', x0, y0, x1, y1, -1.0, TOP)
    K.box('roof', x0 + 0.25, y0 + 0.25, x1 - 0.25, y1 - 0.25, TOP - 0.1, TOP + 0.06)
outer, court = outline(OX0, OY0, OX1, OY1), outline(IX0, IY0, IX1, IY1)
K.band('trim', outer, -0.5, 0.6, 0.25)
K.band('brick', outer, TOP - 0.3, TOP + 0.6, 0.2)                        # the parapets round the roof's edges
K.band('brick', court, TOP - 0.3, TOP + 0.6, 0.2)
for k in range(7):                                  # little domes over the cells, a row along each range
    t = (k + 0.5) / 7
    for x, y in ((OX0 + (OX1 - OX0) * t, (OY0 + IY0) / 2), (OX0 + (OX1 - OX0) * t, (IY1 + OY1) / 2)):
        blob(ROOF, x, y, TOP + 0.05, 1.15, 0.6)
for k in range(4):
    t = (k + 0.5) / 4
    for x in ((OX0 + IX0) / 2, (IX1 + OX1) / 2):
        blob(ROOF, x, IY0 + (IY1 - IY0) * t, TOP + 0.05, 1.15, 0.6)
for k, (x, y) in enumerate(outer):                  # the round towers at the corners
    lathe(f'tower{k}', BRICK, [(2.4 * S, 0.0), (2.4 * S, (TOP + 2.0) * S), (0.0, (TOP + 2.0) * S)], PL.p(x, y, -1.0), segs=32)
    lathe(f'towerBand{k}', BRICK, [(2.6 * S, 0.0), (2.6 * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(x, y, TOP + 1.0), segs=32)
    blob(ROOF, x, y, TOP + 1.95, 1.4, 0.55)

# the outer faces: blind pointed niches; the gate's tall portal with its iwan, its door and the band of tile
for xa, xb in ((OX0 + 2.8, -5.2), (5.2, OX1 - 2.8)):
    K.row('shade', xa, OY0, xb, OY0, 2, 1.0, 1.5, 4.2, 'pointed', 0.3)
K.row('shade', OX1, OY0 + 2.8, OX1, OY1 - 2.8, 6, 1.0, 1.9, 4.2, 'pointed', 0.3)
K.row('shade', OX0, OY1 - 2.8, OX0, OY0 + 2.8, 6, 1.0, 1.9, 4.2, 'pointed', 0.3)
K.box('brick', -4.6, OY0 - 1.2, 4.6, OY0 + 0.5, -1.0, 11.0)
K.box('trim', -4.9, OY0 - 1.4, 4.9, OY0 + 0.5, 10.6, 11.4)
K.box('tile', -4.3, OY0 - 1.32, 4.3, OY0 - 1.2, 9.0, 10.4)
K.opening('trim', 0.0, OY0 - 1.2, -0.1, 6.6, 9.0, 0.0, -1.0, 'pointed', 0.6)
K.opening('shade', 0.0, OY0 - 1.2, 0.0, 5.4, 8.4, 0.0, -1.0, 'pointed', 0.9)
K.opening('door', 0.0, OY0 - 1.2, 0.0, 2.4, 3.8, 0.0, -1.0, 'pointed', 1.1)
for x in (-4.6, 4.6):                               # the portal's slender corner shafts
    lathe(f'portalShaft{x:+.0f}', BRICK, [(0.35 * S, 0.0), (0.35 * S, 11.6 * S), (0.5 * S, 11.9 * S), (0.0, 12.3 * S)],
          PL.p(x, OY0 - 1.2, 0.0), segs=12)

# the court: arcades of pointed arches round it, an iwan rising in the middle of each side, the platform in the middle
for (xa, ya), (xb, yb), (ix, iy, nx, ny) in (((IX0, IY1), (IX1, IY1), (0.0, IY1, 0.0, -1.0)), ((IX0, IY0), (IX0, IY1), (IX0, -4.0, 1.0, 0.0)),
                                             ((IX1, IY1), (IX1, IY0), (IX1, -4.0, -1.0, 0.0)), ((IX1, IY0), (IX0, IY0), (0.0, IY0, 0.0, 1.0))):
    L = math.hypot(xb - xa, yb - ya)
    ux, uy = (xb - xa) / L, (yb - ya) / L
    for u0, u1 in ((0.0, L / 2 - 2.8), (L / 2 + 2.8, L)):
        K.row('shade', xa + ux * u0, ya + uy * u0, xa + ux * u1, ya + uy * u1, 2, 0.4, 1.5, 3.6, 'pointed', 0.4)
    iwan = [(ix - 2.8 * ux, iy - 2.8 * uy), (ix + 2.8 * ux, iy + 2.8 * uy), (ix + 2.8 * ux + 0.9 * nx, iy + 2.8 * uy + 0.9 * ny),
            (ix - 2.8 * ux + 0.9 * nx, iy - 2.8 * uy + 0.9 * ny)]          # along the side, then out into the court
    K.solid('brick', ccw(iwan), -0.3, TOP + 2.2)
    K.opening('shade', ix + 0.9 * nx, iy + 0.9 * ny, 0.3, 3.8, 6.0, nx, ny, 'pointed', 0.6)
    K.opening('tile', ix + 0.9 * nx, iy + 0.9 * ny, TOP + 0.6, 4.8, 1.0, nx, ny, 'rect', 0.2)
K.box('yard', IX0, IY0, IX1, IY1, -0.3, 0.08)
K.box('trim', -2.6, -6.6, 2.6, -1.4, -0.3, 0.7)
SPOTS += [(-1.2, -3.0, 0.7), (3.4, -8.0, 0.08), (-4.6, 1.0, 0.08), (2.6, OY0 - 2.6, gz(2.6, OY0 - 2.6)), (-2.0, OY0 - 2.2, gz(-2.0, OY0 - 2.2))]


# ------------------------------------------------------------------ the caravan on the road
def local(x0, y0, a, u, v):
    return x0 + u * math.cos(a) - v * math.sin(a), y0 + u * math.sin(a) + v * math.cos(a)


def camel(x, y, a, load):
    """A dromedary standing on the road: body, hump, the long neck and head, its legs; a bundle on its back."""
    z = gz(x, y, 1.0)
    zb = z + 1.9
    blob(CAMEL, x, y, zb, 0.95, 0.72)
    blob(CAMEL, *local(x, y, a, -0.1, 0.0), zb + 0.75, 0.55, 0.8)
    nx, ny = local(x, y, a, 1.0, 0.0)
    hx, hy = local(x, y, a, 1.75, 0.0)
    tube(f'camelNeck{x:.0f}', CAMEL, [PL.p(nx, ny, zb + 0.1), PL.p(*local(x, y, a, 1.5, 0.0), zb + 0.4), PL.p(hx, hy, zb + 1.2)], 0.2 * S)
    blob(CAMEL, *local(x, y, a, 1.95, 0.0), zb + 1.2, 0.3, 0.75)
    for u in (-0.6, 0.6):
        for v in (-0.3, 0.3):
            lx, ly = local(x, y, a, u, v)
            tube(f'camelLeg{x:.0f}_{u:.1f}_{v:.1f}', CAMEL, [PL.p(lx, ly, z - 0.1), PL.p(lx, ly, zb - 0.3)], 0.1 * S)
    if load:
        for v in (-0.75, 0.75):
            blob(load, *local(x, y, a, -0.2, v), zb + 0.35, 0.5, 0.85)
    land.occupy(x * S, y * S, 1.8 * S)


BUNDLE = material('biBundle', '#5f7f8c', 0.9)
for x, y, a in ((-6.6, -20.4, 0.25), (-10.4, -20.5, 0.1), (-14.2, -19.1, -0.6)):
    camel(x, y, a, BUNDLE)
SPOTS += [(-3.9, -19.5, gz(-3.9, -19.5)), (-16.6, -17.2, gz(-16.6, -17.2))]

# ------------------------------------------------------------------ poplars at the sides, the dry steppe's tufts
POPLAR = ('#6b8a3e', '#7a9848', '#5f7e37')
for k, area in enumerate(((-0.98, -0.12, 0.14), (0.98, -0.2, 0.14), (-1.08, 0.38, 0.1))):      # tight stands, no strays
    wood(land, area, kind='conifer', size=0.045, density=2.4, edge=0.05, gaps=0.0, cap=24, seed=61 + k, colours=POPLAR,
         avoid=lambda x, y, r: caravanserai(x / S, y / S, r / S))
grass_drifts(land, None, size=0.032, density=1.6, cap=620, seed=64, colours=('#b3a868', '#a49a5c', '#c0b477'),
             avoid=lambda x, y, r: caravanserai(x / S, y / S, r / S))

for mat, els in BLOBS.items():
    blob_cloud(f'{mat.name}Blobs', mat, els, subdivisions=2)
K.people(SPOTS, PL.people_scale(1.5), seed=6547)
K.build({'brick': BRICK, 'roof': ROOF, 'trim': material('biTrim', '#d8bf93', 0.88, vary='#cfb489', vary_scale=40),
         'shade': material('biShade', '#4a3f36', 0.9), 'door': material('biDoor', '#3d2e22', 0.85),
         'tile': material('biTile', '#3d8f9c', 0.35, vary='#357f8b', vary_scale=200, coat=0.4),
         'yard': material('biYard', '#d3c19c', 0.92, vary='#c9b692', vary_scale=40)})

R_TURN = Matrix.Rotation(math.radians(-32.0), 4, 'Z')   # the gate and the court to the camera, the cliff behind
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('bisotun')
