# Kunya-Urgench in the high-quality look (hq.py, parts.py), laid out in metres: the old capital of Khwarezm
# in the desert. The Kutlug Timur minaret of 1011, sixty metres of baked brick tapering from twelve metres
# across, banded all the way up in patterned courses, with its little door high on its side and the stub of
# its stalactite balcony where its top broke off; Turabek Khanum's mausoleum of the 1330s, its tall portal
# keeping fragments of turquoise mosaic round its iwan, the twelve-sided drum behind with a tiled niche on
# every face, the low dome on top where its outer cone is lost; Tekesh's mausoleum of 1200, its square hall,
# portal and drum under the ribbed conical roof of turquoise tiles; the sand, the old graves of mud brick,
# the tracks between, saxaul bushes and people.
# Run: blender -b --factory-startup -P kunya-urgench.py -- kunya-urgench-1024.png 1024 kunya-urgench.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import window_outline

setup(top='sand')
rng = random.Random(1011)
PL = Plan(0.034, origin=(-1.0, -2.0))
S = PL.S
M['kuBrick'] = cavity(banded(material('kuBrick', '#cda473', 0.86, vary='#be9566', vary_scale=24, bump=0.22, bump_scale=260), 'Z', 1.0 / (0.1 * S), 0.22), 0.03, 0.45)
M['kuBrick2'] = cavity(banded(material('kuBrick2', '#bd9363', 0.88, vary='#ae8657', vary_scale=24, bump=0.25, bump_scale=260), 'Z', 1.0 / (0.1 * S), 0.25), 0.03, 0.45)
M['kuPattern'] = cavity(chequer('kuPattern', '#d9b382', '#ad8455', scale=1.0 / (0.35 * S), rough=0.85), 0.03, 0.45)
M['kuPattern2'] = cavity(chequer('kuPattern2', '#c99f6e', '#e0bf90', scale=1.0 / (0.22 * S), rough=0.85), 0.03, 0.45)
M['kuTile'] = mosaic('kuTile', [(4, '#2aa3b6'), (3, '#2b56a3'), (3, '#c49c6a'), (0.5, '#f0ead8')], scale=1.0 / (0.3 * S), mortar='#b48c5c', rough=0.35)
M['kuCone'] = mosaic('kuCone', [(6, '#2aa3b6'), (3, '#35b4c2'), (2, '#2290a2')], scale=1.0 / (0.45 * S), mortar='#1f8796', rough=0.3)
M['kuRib'] = material('kuRib', '#24909f', 0.3, coat=0.4)
M['kuRecess'] = material('kuRecess', '#7d5f42', 0.9)
M['kuMud'] = material('kuMud', '#c8ad84', 0.95, vary='#b99d74', vary_scale=20, bump=0.4, bump_scale=200)
M['kuTrack'] = material('kuTrack', '#d6c098', 0.95, vary='#cab38a', vary_scale=40, bump=0.2, bump_scale=400)
M['kuSaxaul'] = material('kuSaxaul', '#8a9a68', 0.9, vary='#7b8b5c', vary_scale=20, bump=0.4, bump_scale=120)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def pishtaq(x, y, nx, ny, W, H, iw, ih, depth, tile_parts=1.0):
    """A portal: piers and a spandrel standing out `depth` from the wall round a pointed iwan, a tiled band
    round the arch (only `tile_parts` of it left), a tiled panel and a door at the back."""
    for side in (-1, 1):
        K.relief('brick', x, y, nx, ny, -0.1, depth, [(side * iw / 2, -0.2), (side * W / 2, -0.2), (side * W / 2, H), (side * iw / 2, H)])
    arch = [(u, v) for u, v in reversed(window_outline(iw, ih, 'pointed')[2:])]
    K.relief('brick', x, y, nx, ny, -0.1, depth, arch + [(iw / 2, H), (-iw / 2, H)])
    fx, fy = x + nx * depth, y + ny * depth
    band = [(u, v) for u, v in Kit.arch_band(iw + 1.0, ih + 0.5, iw, ih, 'pointed')]
    n = len(band) // 2
    keep = max(2, int(n * tile_parts))
    K.relief('tile', fx, fy, nx, ny, -0.05, 0.12, band[:keep] + band[len(band) - keep:])
    K.relief('pattern2', fx, fy, nx, ny, -0.05, 0.08, [(-W / 2 + 0.5, H - 2.6), (W / 2 - 0.5, H - 2.6), (W / 2 - 0.5, H - 0.6), (-W / 2 + 0.5, H - 0.6)])
    K.opening('tile', x, y, ih * 0.45, iw - 1.4, ih * 0.25, nx, ny, 'rect', 0.15)
    K.opening('door', x, y, 0.0, min(2.4, iw * 0.4), min(3.8, ih * 0.35), nx, ny, 'pointed', 0.3)


def drum(cx, cy, r, z0, z1, n, role='brick', niche_role='tile'):
    """A many-sided drum with a framed niche on every face."""
    pts = [(cx + r * math.cos(math.pi / n + k * 2 * math.pi / n), cy + r * math.sin(math.pi / n + k * 2 * math.pi / n)) for k in range(n)]
    K.solid(role, pts, z0, z1)
    K.band('pattern2', pts, z1 - 1.2, z1, 0.25)
    rin, side = r * math.cos(math.pi / n), 2 * r * math.sin(math.pi / n)
    for k in range(n):
        a = k * 2 * math.pi / n
        c, s_ = math.cos(a), math.sin(a)
        x, y = cx + rin * c, cy + rin * s_
        h = z1 - z0 - 2.4
        K.opening('recess', x, y, z0 + 0.6, side - 1.0, h, c, s_, 'pointed', 0.1)
        K.relief(niche_role, x, y, c, s_, -0.1, 0.25, [(u, z0 + 0.6 + v) for u, v in Kit.arch_band(side - 0.4, h + 0.3, side - 1.0, h, 'pointed')])
        if k % 2 == 0:
            K.opening('dark', x, y, z0 + 2.0, 0.7, 2.0, c, s_, 'pointed', 0.3)
    return pts


# ------------------------------------------------------------------ the Kutlug Timur minaret
MX, MY, MH = -7.0, 8.0, 59.5


def minaret_r(z):
    """The minaret's radius at height z: twelve metres across at its foot, tapering to under three at its top."""
    return 6.0 - 4.7 * (z / MH) ** 0.8


lathe('minaretFoot', M['kuBrick2'], [(7.2 * S, -0.2 * S), (7.2 * S, 1.6 * S), (6.4 * S, 2.2 * S), (0.0, 2.2 * S)], PL.p(MX, MY, 0.0), segs=48)
ZS = [0.0] + [2.2 + k * (MH - 2.2) / 24 for k in range(25)]
for k in range(len(ZS) - 1):                                                                       # its bands, plain and patterned in turn
    za, zb = ZS[k], ZS[k + 1]
    mat = M['kuPattern'] if k % 3 == 1 else M['kuPattern2'] if k % 6 == 4 else M['kuBrick']
    lathe(f'minaret{k}', mat, [(minaret_r(za) * S, 0.0), (minaret_r(zb) * S, (zb - za) * S), (0.0, (zb - za) * S)], PL.p(MX, MY, za), segs=48)
    if k % 3 == 0 and k > 0:
        lathe(f'minaretRing{k}', M['kuBrick2'], [((minaret_r(za) + 0.12) * S, 0.0), ((minaret_r(za + 0.4) + 0.12) * S, 0.4 * S), (0.0, 0.4 * S)],
              PL.p(MX, MY, za - 0.2), segs=48)
for t in range(3):                                                                                 # the stub of its stalactite balcony
    r = minaret_r(MH) + 0.3 + 0.35 * t
    lathe(f'minaretCornice{t}', M['kuBrick2'] if t % 2 else M['kuPattern2'], [(r * S, 0.0), (r * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(MX, MY, MH - 1.6 + t * 0.5), segs=48)
lathe('minaretBreak', M['kuBrick'], [((minaret_r(MH) + 0.9) * S, 0.0), ((minaret_r(MH) + 0.5) * S, 0.7 * S), (0.0, 0.4 * S)], PL.p(MX, MY, MH - 0.1), segs=24)
DA = math.radians(-120.0)                                                                          # the door, high on the side facing the camera
dz = 9.0
dr = minaret_r(dz + 1.2)
K.opening('dark', MX + dr * math.cos(DA), MY + dr * math.sin(DA), dz, 1.0, 2.2, math.cos(DA), math.sin(DA), 'pointed', 0.6)
K.relief('pattern2', MX + dr * math.cos(DA), MY + dr * math.sin(DA), math.cos(DA), math.sin(DA), -0.3, 0.45, [(u, dz + v) for u, v in Kit.arch_band(1.8, 2.7, 1.0, 2.2, 'pointed')])

# ------------------------------------------------------------------ Turabek Khanum's mausoleum
TX, TY = 15.0, -3.0
K.box('brick', TX - 8.0, TY - 7.0, TX + 8.0, TY + 8.0, -0.2, 13.0)
K.plinth('brick2', rect(TX - 8.0, TY - 7.0, TX + 8.0, TY + 8.0), h=0.9, out=0.3)
K.cornice('pattern2', rect(TX - 8.0, TY - 7.0, TX + 8.0, TY + 8.0), 13.0, out=0.35, h=0.6)
pts = drum(TX, TY + 1.5, 7.6, 12.8, 23.0, 12)
K.cornice('pattern2', pts, 23.0, out=0.4, h=0.7)
K.dome(TX, TY + 1.5, 22.95, 6.8, 3.4, M['kuBrick2'], name='turabekDome')
K.box('brick', TX - 7.5, TY - 10.0, TX + 7.5, TY - 7.0, -0.2, 25.0)                                    # the portal's block, rising over the drum
K.band('brick2', rect(TX - 7.5, TY - 10.0, TX + 7.5, TY - 7.0), 24.4, 25.0, 0.3)
for k in range(6):                                                                                 # its broken top, uneven
    x0 = TX - 7.5 + k * 2.5
    K.box('brick', x0, TY - 10.0, x0 + 2.5, TY - 7.0, 24.8, 25.0 + rng.uniform(0.2, 1.4))
pishtaq(TX, TY - 10.0, 0.0, -1.0, 15.0, 25.0, 7.0, 17.5, 1.2, tile_parts=0.7)
for side in (-1, 1):                                                                               # the portal's side niches
    for z in (1.0, 9.0):
        K.opening('recess', TX + side * 5.6, TY - 11.2, z, 1.8, 6.0, 0.0, -1.0, 'pointed', 0.12)
        K.relief('tile', TX + side * 5.6, TY - 11.2, 0.0, -1.0, -0.1, 0.25, [(u, z + v) for u, v in Kit.arch_band(2.4, 6.35, 1.8, 6.0, 'pointed')])

# ------------------------------------------------------------------ Tekesh's mausoleum and its ribbed cone of turquoise tiles
EX, EY = -28.0, 3.0
K.box('brick', EX - 6.5, EY - 6.5, EX + 6.5, EY + 6.5, -0.2, 12.0)
K.plinth('brick2', rect(EX - 6.5, EY - 6.5, EX + 6.5, EY + 6.5), h=0.9, out=0.3)
K.cornice('pattern2', rect(EX - 6.5, EY - 6.5, EX + 6.5, EY + 6.5), 12.0, out=0.35, h=0.6)
for x, y, nx, ny in ((EX - 6.5, EY, -1.0, 0.0), (EX + 6.5, EY, 1.0, 0.0), (EX, EY + 6.5, 0.0, 1.0)):
    K.opening('recess', x, y, 1.0, 5.0, 9.0, nx, ny, 'pointed', 0.12)
    K.relief('pattern2', x, y, nx, ny, -0.1, 0.3, [(u, 1.0 + v) for u, v in Kit.arch_band(6.0, 9.5, 5.0, 9.0, 'pointed')])
    K.opening('dark', x, y, 5.0, 1.0, 2.4, nx, ny, 'pointed', 0.3)
K.box('brick', EX - 5.0, EY - 7.8, EX + 5.0, EY - 6.4, -0.2, 15.0)
K.band('pattern2', rect(EX - 5.0, EY - 7.8, EX + 5.0, EY - 6.4), 14.3, 15.0, 0.25)
pishtaq(EX, EY - 7.8, 0.0, -1.0, 10.0, 15.0, 5.0, 11.0, 0.9, tile_parts=0.4)
pts = drum(EX, EY, 5.6, 11.8, 16.5, 12, niche_role='pattern2')
lathe('tekeshBand', M['kuTile'], [(5.9 * S, 0.0), (5.9 * S, 1.0 * S), (0.0, 1.0 * S)], PL.p(EX, EY, 15.4), segs=48)
NC = 24
lathe('tekeshCone', M['kuCone'], [(6.1 * S, 0.0), (5.9 * S, 0.6 * S), (0.0, 9.0 * S)], PL.p(EX, EY, 16.4), segs=NC)
for k in range(NC):                                                                                # the cone's ribs
    a = 2 * math.pi * k / NC
    tube(f'coneRib{k}', M['kuRib'], [PL.p(EX + 6.15 * math.cos(a), EY + 6.15 * math.sin(a), 16.5), PL.p(EX + 0.3 * math.cos(a), EY + 0.3 * math.sin(a), 25.2)],
         0.16 * S)

# ------------------------------------------------------------------ the sand, old graves, tracks, saxaul and people
for poly in (((-4.0, -45.0), (-1.0, -45.0), (TX - 1.2, TY - 12.0), (TX + 1.2, TY - 12.0), (2.0, -45.0)),
             ((-4.0, -30.0), (-1.5, -28.0), (EX + 1.0, EY - 8.5), (EX - 1.0, EY - 8.5)),
             ((-2.0, -26.0), (0.5, -26.0), (MX + 4.0, MY - 4.0), (MX + 2.0, MY - 5.5))):
    slab(f'track{poly[2][0]:.0f}', M['kuTrack'], [PL.xy(x, y) for x, y in poly], G - 0.003, G + 0.0004, margin=0.006)
for k in range(46):                                                                                # the old graves of mud brick
    x, y = rng.uniform(-38.0, 38.0), rng.uniform(-36.0, 38.0)
    if PL.r(x, y) > PL.reach - 3.0 or math.hypot(x - MX, y - MY) < 10.0 or (abs(x - TX) < 11.0 and -18.0 < y - TY < 11.0) \
            or (abs(x - EX) < 9.5 and abs(y - EY) < 10.5) or abs(x + 1.0) < 4.0:
        continue
    a = rng.uniform(0, math.pi)
    K.turned_box('mud', x, y, rng.uniform(1.8, 2.6), rng.uniform(0.9, 1.3), -0.2, rng.uniform(0.4, 0.8), a)
    if k % 4 == 0:
        K.turned_box('mud', x + 1.4 * math.cos(a), y + 1.4 * math.sin(a), 0.4, 0.8, -0.2, 1.6, a)
for k in range(26):                                                                                # saxaul bushes
    x, y = rng.uniform(-40.0, 40.0), rng.uniform(-40.0, 40.0)
    if PL.r(x, y) > PL.reach - 2.5 or math.hypot(x - MX, y - MY) < 9.0 or (abs(x - TX) < 10.0 and abs(y - TY) < 12.0) or (abs(x - EX) < 8.5 and abs(y - EY) < 9.5):
        continue
    K.blob('saxaul', x, y, 0.8, 1.2, 0.7)
K.people([(rng.uniform(-3.0, 1.0), rng.uniform(-40.0, -28.0)) for _ in range(4)] + [(rng.uniform(TX - 3.0, TX + 3.0), rng.uniform(TY - 17.0, TY - 12.5)) for _ in range(3)]
         + [(MX + rng.uniform(-9.0, -7.0), MY + rng.uniform(-6.0, -3.0)) for _ in range(2)], PL.people_scale(), seed=1011)

K.build({'brick': M['kuBrick'], 'brick2': M['kuBrick2'], 'pattern2': M['kuPattern2'], 'tile': M['kuTile'], 'recess': M['kuRecess'], 'dark': M['shadow'],
         'door': M['door'], 'mud': M['kuMud'], 'saxaul': M['kuSaxaul']})

TURN = Matrix.Rotation(math.radians(8.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('kunya-urgench')
