# The Dome of Soltaniyeh in the high-quality look (hq.py, parts.py), laid out in metres: Oljeitu's
# mausoleum of 1302 to 1312 on the plain, its octagon of buff brick with a great pointed recess on every
# face, two storeys of arched openings inside each, tile bands framing them, the gallery of three arches a
# face running round the top under the stalactite cornice, the eight slender minarets standing at its
# corners with their balconies and blue bands, and the egg-pointed dome of turquoise tiles rising from its
# ring, the largest brick dome of its age; the lower mortuary hall against its south face with its portal;
# the paved apron, the low wall round it, the dry plain, a few trees and people.
# Run: blender -b --factory-startup -P soltaniyeh.py -- soltaniyeh-1024.png 1024 soltaniyeh.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import window_outline

setup(top='grass')
rng = random.Random(1312)
PL = Plan(0.041, origin=(0.0, 2.5))
S = PL.S
M['soBrick'] = cavity(banded(material('soBrick', '#d2b083', 0.85, vary='#c4a274', vary_scale=24, bump=0.2, bump_scale=260), 'Z', 1.0 / (0.12 * S), 0.18), 0.03, 0.45)
M['soBrick2'] = cavity(banded(material('soBrick2', '#c39f71', 0.88, vary='#b59265', vary_scale=24, bump=0.25, bump_scale=260), 'Z', 1.0 / (0.12 * S), 0.22), 0.03, 0.45)
M['soDome'] = mosaic('soDome', [(6, '#2aa3b4'), (3, '#35b4c2'), (3, '#2290a2'), (0.4, '#c7a77b')], scale=1.0 / (0.6 * S), mortar='#1f8796', rough=0.3)
M['soTile'] = mosaic('soTile', [(5, '#2b5ea8'), (4, '#2aa3b4'), (1, '#f0e8d4')], scale=1.0 / (0.25 * S), mortar='#244f8c', rough=0.3)
M['soTurq'] = material('soTurq', '#2aa3b4', 0.3, vary='#2492a3', vary_scale=30, coat=0.4)
M['soRecess'] = material('soRecess', '#7d5f42', 0.9)
M['soTop'] = material('soTop', '#c9ad86', 0.9, vary='#bc9f78', vary_scale=20, bump=0.15, bump_scale=300)
M['soApron'] = masonry('soApron', '#d9cbb0', '#bcae92', scale=1.0 / (1.2 * S), vary='#cfc0a4')
M['soPlain'] = material('soPlain', '#c2b27a', 0.9, vary='#b1a86c', vary_scale=7, bump=0.3, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['soPlain']
BEFORE = set(bpy.data.objects)
K = Kit(PL)

R, H, DR = 19.5, 28.0, 12.6                            # the octagon's corners' radius, its walls' height, the dome's radius
APO = R * math.cos(math.pi / 8)
SIDE = 2 * R * math.sin(math.pi / 8)
OCT = [(R * math.cos(math.pi / 8 + k * math.pi / 4), R * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def tile_frame(x, y, nx, ny, w, z0, z1, band=0.7, d=0.35):
    """A tiled band framing a recess: up both sides and across the top."""
    K.relief('tile', x, y, nx, ny, -0.1, d, [(-w / 2 - band, z0), (-w / 2, z0), (-w / 2, z1), (w / 2, z1), (w / 2, z0), (w / 2 + band, z0),
                                             (w / 2 + band, z1 + band), (-w / 2 - band, z1 + band)])


# ------------------------------------------------------------------ the octagon
K.solid('brick', OCT, -0.2, H)
K.plinth('brick2', OCT, h=1.2, out=0.4)
for k in range(8):
    a = k * math.pi / 4
    c, s_ = math.cos(a), math.sin(a)
    x, y = APO * c, APO * s_
    if k == 2:                                                                                     # the south face carries the mortuary hall
        continue
    PD, IW = 1.8, SIDE - 4.6                                                                     # the piers and arch stand out PD in front of the recess's back
    for side in (-1, 1):                                                                         # the piers either side
        K.relief('brick', x, y, c, s_, -0.1, PD, [(side * IW / 2, -0.2), (side * SIDE / 2, -0.2), (side * SIDE / 2, 22.0), (side * IW / 2, 22.0)])
    arch = [(u, 1.0 + v) for u, v in reversed(window_outline(IW, 19.8, 'pointed')[2:])]           # the spandrel over the pointed arch, left to right
    K.relief('brick', x, y, c, s_, -0.1, PD, arch + [(IW / 2, 22.0), (-IW / 2, 22.0)])
    tile_frame(x + c * PD, y + s_ * PD, c, s_, IW + 0.2, 0.0, 21.0, band=0.6, d=0.12)
    K.relief('tile', x + c * PD, y + s_ * PD, c, s_, -0.05, 0.1, [(u, 1.0 + v) for u, v in Kit.arch_band(IW + 0.9, 20.25, IW, 19.8, 'pointed')])
    K.opening('door', x, y, 0.0, 2.6, 4.4, c, s_, 'pointed', 0.3)
    for u in (-3.0, 3.0):
        K.opening('dark', x - s_ * u, y + c * u, 0.6, 1.6, 3.6, c, s_, 'pointed', 0.3)
    K.relief('brick2', x, y, c, s_, -0.1, 0.4, [(-IW / 2, 6.4), (IW / 2, 6.4), (IW / 2, 7.0), (-IW / 2, 7.0)])
    for u in (-3.0, 0.0, 3.0):                                                                    # the upper storey inside the recess
        K.opening('dark', x - s_ * u, y + c * u, 8.2, 1.9, 5.2, c, s_, 'pointed', 0.3)
        K.relief('tile', x - s_ * u, y + c * u, c, s_, -0.1, 0.32, [(uu, 8.0 + zz) for uu, zz in Kit.arch_band(2.6, 5.7, 1.9, 5.2, 'pointed')])
    K.opening('tile', x, y, 14.6, 4.6, 2.6, c, s_, 'rect', 0.25)                                    # the tiled panel in the recess's head
    K.relief('brick2', x, y, c, s_, -0.1, 0.4, [(-SIDE / 2, 22.0), (SIDE / 2, 22.0), (SIDE / 2, 22.5), (-SIDE / 2, 22.5)])
    for u in (-4.4, 0.0, 4.4):                                                                    # the gallery's three arches
        K.opening('dark', x - s_ * u, y + c * u, 22.9, 3.2, 3.8, c, s_, 'pointed', 0.5)
        K.relief('tile', x - s_ * u, y + c * u, c, s_, -0.1, 0.3, [(uu, 22.75 + zz) for uu, zz in Kit.arch_band(3.9, 4.25, 3.2, 3.8, 'pointed')])
K.band('tile', OCT, 21.4, 22.0, 0.3)
for t in range(4):                                                                                # the stalactite cornice, stepping out
    K.band('brick2' if t % 2 else 'tile', OCT, H - 1.6 + t * 0.4, H - 1.2 + t * 0.4, 0.2 + 0.2 * t)
K.band('brick', OCT, H, H + 1.1, -0.6)                                                            # the parapet
slab('roof', M['soTop'], [PL.xy(x * 0.99, y * 0.99) for x, y in OCT], PL.p(0, 0, H - 0.02).z, PL.p(0, 0, H + 0.12).z, margin=0.004, ground=False)

# ------------------------------------------------------------------ the eight minarets at the corners
for k, (mx, my) in enumerate(OCT):
    mx, my = mx * 0.93, my * 0.93
    lathe(f'minaretFoot{k}', M['soBrick2'], [(2.0 * S, 0.0), (2.0 * S, 2.2 * S), (1.45 * S, 2.6 * S), (0.0, 2.6 * S)], PL.p(mx, my, H - 0.1), segs=16)
    lathe(f'minaret{k}', M['soBrick'], [(1.35 * S, 0.0), (1.15 * S, 9.4 * S), (0.0, 9.4 * S)], PL.p(mx, my, H + 2.5), segs=16)
    for zz in (H + 5.0, H + 8.6):
        lathe(f'minaretBand{k}{zz:.0f}', M['soTile'], [(1.3 * S, 0.0), (1.3 * S, 0.9 * S), (0.0, 0.9 * S)], PL.p(mx, my, zz), segs=16)
    lathe(f'balcony{k}', M['soBrick2'], [(1.2 * S, 0.0), (2.0 * S, 0.7 * S), (2.0 * S, 1.3 * S), (0.0, 1.3 * S)], PL.p(mx, my, H + 11.7), segs=16)
    lathe(f'minaretTop{k}', M['soTurq'], [(0.9 * S, 0.0), (0.9 * S, 1.8 * S), (0.0, 3.4 * S)], PL.p(mx, my, H + 12.9), segs=16, smooth=True)

# ------------------------------------------------------------------ the dome on its ring
lathe('domeRing', M['soBrick2'], [(DR * S, 0.0), (DR * S, 2.6 * S), ((DR + 0.4) * S, 2.6 * S), ((DR + 0.4) * S, 3.4 * S), (0.0, 3.4 * S)], PL.p(0, 0, H - 0.1), segs=64)
lathe('domeBand', M['soTile'], [((DR + 0.15) * S, 0.0), ((DR + 0.15) * S, 1.4 * S), (0.0, 1.4 * S)], PL.p(0, 0, H + 0.6), segs=64)
RHO = DR * 1.28                                                                                   # the pointed profile: two arcs meeting at the top
TOP = math.acos((RHO - DR) / RHO)
prof = [((DR - RHO + RHO * math.cos(t)) * S, RHO * math.sin(t) * S) for t in [TOP * k / 24 for k in range(25)]]
prof[-1] = (0.0, prof[-1][1])
lathe('dome', M['soDome'], prof, PL.p(0, 0, H + 3.3), segs=96, smooth=True)
DTOP = H + 3.3 + RHO * math.sin(TOP)
K.spire(0.0, 0.0, DTOP - 0.4, 0.4, 2.4, M['bronze'], sides=8, finial='ball', finial_mat=M['gold'], name='domeFinial')

# ------------------------------------------------------------------ the mortuary hall on the south face
HX, HY0, HY1, HH = 8.0, APO - 0.5, APO + 13.0, 15.0
K.box('brick', -HX, HY0, HX, HY1, -0.2, HH)
K.plinth('brick2', rect(-HX, HY0, HX, HY1), h=1.0, out=0.3)
K.cornice('tile', rect(-HX, HY0 + 0.5, HX, HY1), HH, out=0.4, h=0.6)
K.band('brick', rect(-HX, HY0 + 0.5, HX, HY1), HH, HH + 0.9, -0.5)
for y in (HY0 + 3.5, HY0 + 9.5):
    for x, nx in ((-HX, -1.0), (HX, 1.0)):
        tile_frame(x, y, nx, 0.0, 2.6, 1.0, 9.0, band=0.5, d=0.3)
        K.opening('recess', x, y, 1.0, 2.6, 8.0, nx, 0.0, 'pointed', 0.8)
        K.opening('dark', x, y, 4.5, 1.0, 2.6, nx, 0.0, 'pointed', 1.0)
tile_frame(0.0, HY1, 0.0, 1.0, 5.0, 0.0, 10.5, band=0.6, d=0.4)
K.opening('recess', 0.0, HY1, 0.0, 5.0, 10.0, 0.0, 1.0, 'pointed', 1.4)
K.opening('door', 0.0, HY1 - 0.5, 0.0, 2.2, 3.8, 0.0, 1.0, 'pointed', 0.3)
slab('hallRoof', M['soTop'], [PL.xy(x, y) for x, y in rect(-HX + 0.1, HY0 + 0.6, HX - 0.1, HY1 - 0.1)], PL.p(0, 0, HH - 0.02).z, PL.p(0, 0, HH + 0.12).z,
     margin=0.004, ground=False)

# ------------------------------------------------------------------ the apron, its low wall, trees and people
apron = [((R + 6.0) * math.cos(math.pi / 8 + k * math.pi / 4), (R + 6.0) * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
slab('apron', M['soApron'], [PL.xy(x, y) for x, y in apron], G - 0.003, G, margin=0.006)
for (ax, ay), (bx, by) in zip(apron, apron[1:] + apron[:1]):
    if ay < -10.0 and by < -10.0:                                                                 # an opening in the wall on the north side
        mx, my = (ax + bx) / 2, (ay + by) / 2
        for (px, py), (qx, qy) in (((ax, ay), (mx + (ax - mx) * 0.25, my + (ay - my) * 0.25)), ((mx + (bx - mx) * 0.25, my + (by - my) * 0.25), (bx, by))):
            K.turned_box('brick2', (px + qx) / 2, (py + qy) / 2, math.hypot(qx - px, qy - py), 0.6, -0.2, 1.0, math.atan2(qy - py, qx - px))
        continue
    K.turned_box('brick2', (ax + bx) / 2, (ay + by) / 2, math.hypot(bx - ax, by - ay) + 0.4, 0.6, -0.2, 1.0, math.atan2(by - ay, bx - ax))
slab('path', M['soApron'], [PL.xy(x, y) for x, y in rect(-2.5, -50.0, 2.5, -R - 5.0)], G - 0.003, G, margin=0.006)
for x, y in ((-30.0, 8.0), (-27.0, 17.0), (28.0, -10.0), (24.0, 22.0)):
    if PL.r(x, y) + 3.5 < PL.reach - 0.3:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=8.0 * S, r=3.2 * S, mat=rng.choice(('leaf', 'leafDark')))
K.people([(rng.uniform(-2.0, 2.0), rng.uniform(-32.0, -23.0)) for _ in range(5)] + [(rng.uniform(-18.0, -6.0), rng.uniform(-22.0, -18.0)) for _ in range(4)],
         PL.people_scale(), seed=1312)

K.build({'brick': M['soBrick'], 'brick2': M['soBrick2'], 'tile': M['soTile'], 'recess': M['soRecess'], 'dark': M['shadow'], 'door': M['door']})

TURN = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('soltaniyeh')
