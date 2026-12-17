# The Great Mosque and Hospital of Divriği in the high-quality look (hq.py, parts.py), laid out in metres:
# the stone complex of 1228 on its hillside terrace, the mosque at the north end and the hospital against
# its qibla wall. Its three carved portals: the North Portal's great frame round a deep pointed niche,
# its high-relief palmettes and bulging rosettes; the West Portal's frame worked like woven cloth in a
# grid of knots; the hospital's portal under its pierced oculus between two medallions. The mosque's
# tented roof of stone over the mihrab's dome, its lantern over the middle bay, the octagonal minaret with
# its balcony and cap, the hospital's lantern over its pool; the ashlar walls with their small framed
# windows, string course, cornice, parapets and spouts; the terrace, steps, poplars and people.
# Run: blender -b --factory-startup -P divrigi.py -- divrigi-1024.png 1024 divrigi.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='paving')
rng = random.Random(1228)
PL = Plan(0.044, origin=(0.0, 0.0))
S = PL.S
M['dvStone'] = cavity(ashlar('dvStone', '#cbb99b', '#c0ae90', '#c4b294', 1.3, 0.6, S), 0.02, 0.45)
M['dvCarve'] = cavity(material('dvCarve', '#d8c8aa', 0.8, vary='#ccbb9c', vary_scale=40, bump=0.3, bump_scale=500), 0.03, 0.35)
M['dvRecess'] = material('dvRecess', '#7c6c57', 0.9)
M['dvRoof'] = banded(material('dvRoof', '#a89a84', 0.85, vary='#9c8e78', vary_scale=12, bump=0.1, bump_scale=200), 'Z', 1.0 / (0.45 * S), strength=0.3)
M['dvTop'] = masonry('dvTop', '#bcae97', '#a69882', scale=1.0 / (1.4 * S), vary='#b2a48c')
M['dvYard'] = masonry('dvYard', '#d2c6ae', '#b3a68e', scale=1.0 / (0.9 * S), vary='#c8bba1')
M['dvLawn'] = material('dvLawn', '#86a24a', 0.85, vary='#93ad55', vary_scale=12, bump=0.3, bump_scale=200)
M['dvPoplar'] = material('dvPoplar', '#5c8c3a', 0.8, vary='#4e7d31', vary_scale=14, bump=0.4, bump_scale=90)
bpy.data.objects['turf'].data.materials[0] = M['dvYard']
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def frame(x, y, nx, ny, w, h, d0, d1, band, role='carve'):
    """A rectangular frame `band` metres wide standing out from the wall, open at its foot."""
    K.relief(role, x, y, nx, ny, d0, d1, [(-w / 2, 0.0), (w / 2, 0.0), (w / 2, h), (-w / 2, h), (-w / 2, 0.0), (-w / 2 + band, 0.0),
                                          (-w / 2 + band, h - band), (w / 2 - band, h - band), (w / 2 - band, 0.0)])


def at(x, y, nx, ny, u, d):
    """The point u along a wall and d out from it."""
    return x - ny * u + nx * d, y + nx * u + ny * d


def rosette(x, y, nx, ny, u, z, r, d, name):
    """A carved rosette: a disc with a ring of petals and a boss, standing out from the wall."""
    px, py = at(x, y, nx, ny, u, d)
    rot = Matrix.Rotation(math.atan2(ny, nx) + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
    cylinder(f'{name}Disc', M['dvCarve'], r * S, 0.4 * S, (0, 0, 0), segs=24, matrix=Matrix.Translation(PL.p(px, py, z)) @ rot)
    for k in range(10):
        a = 2 * math.pi * k / 10
        qx, qy = at(x, y, nx, ny, u + r * 0.62 * math.cos(a), d + 0.4)
        K.blob('carve', qx, qy, z + r * 0.62 * math.sin(a), r * 0.24, 0.8)
    qx, qy = at(x, y, nx, ny, u, d + 0.55)
    K.blob('carve', qx, qy, z, r * 0.3, 0.9)


def north_portal(x, y):
    """The North Portal: three frames stepping out, the deep pointed niche in them, its head thick with
    palmettes in high relief, bulging rosettes either side, and the door at the foot."""
    nx, ny = 0.0, -1.0
    W, H = 11.0, 15.0
    K.relief('stone', x, y, nx, ny, -0.2, 2.0, [(-W / 2, 0.0), (W / 2, 0.0), (W / 2, H), (-W / 2, H)])
    frame(x, y, nx, ny, W + 0.4, H + 0.3, -0.2, 2.35, 0.7)
    frame(x, y, nx, ny, W - 1.4, H - 1.2, 1.8, 2.6, 0.5)
    frame(x, y, nx, ny, W - 2.8, H - 2.4, 1.8, 2.45, 0.45, role='stone')
    nw, nh = 5.4, 10.6                                                                            # the niche and its orders
    K.relief('carve', x, y, nx, ny, 1.8, 2.7, [(u, v) for u, v in Kit.arch_band(nw + 1.6, nh + 0.9, nw + 0.6, nh + 0.35, 'pointed')])
    K.relief('stone', x, y, nx, ny, 1.8, 2.55, [(u, v) for u, v in Kit.arch_band(nw + 0.6, nh + 0.35, nw, nh, 'pointed')])
    K.opening('recess', x, y + 1.9 * ny, 0.0, nw, nh, nx, ny, 'pointed', 0.3)
    K.opening('door', x, y + 2.0 * ny, 0.0, 2.4, 4.0, nx, ny, 'rect', 0.3)
    K.relief('carve', *at(x, y, nx, ny, 0.0, 1.9), nx, ny, 0.0, 0.5, [(-1.8, 4.0), (1.8, 4.0), (1.8, 4.9), (-1.8, 4.9)])
    for k in range(5):                                                                            # the tympanum's carving: rows of palmettes
        zz = 5.4 + k * 0.95
        span = nw * (0.86 - 0.11 * k)
        n = 6 - k // 2
        for j in range(n):
            u = -span / 2 + span * (j + 0.5) / n
            px, py = at(x, y, nx, ny, u, 2.0 + 0.25 * (k % 2))
            K.blob('carve', px, py, zz, 0.42, 0.85)
            K.blob('carve', px, py - 0.2, zz + 0.38, 0.22, 1.4)
    for s in (-1, 1):                                                                             # the bulging rosettes and their stems
        rosette(x, y, nx, ny, s * (nw / 2 + 1.6), 9.6, 1.05, 2.6, f'npRose{s}')
        rosette(x, y, nx, ny, s * (nw / 2 + 1.6), 5.2, 0.8, 2.5, f'npRoseLow{s}')
        for k in range(8):
            px, py = at(x, y, nx, ny, s * (nw / 2 + 1.5 + 0.25 * math.sin(k)), 2.5)
            K.blob('carve', px, py, 1.2 + k * 1.45, 0.34, 1.3)
    for k in range(9):                                                                            # the crown of palmettes on the top band
        px, py = at(x, y, nx, ny, -W / 2 + 1.0 + k * (W - 2.0) / 8, 2.4)
        K.blob('carve', px, py, H - 0.4, 0.45, 1.2)


def west_portal(x, y):
    """The West Portal: a flatter frame worked like woven cloth, a grid of little raised knots round a pointed door."""
    nx, ny = -1.0, 0.0
    W, H = 8.6, 11.5
    K.relief('stone', x, y, nx, ny, -0.2, 1.1, [(-W / 2, 0.0), (W / 2, 0.0), (W / 2, H), (-W / 2, H)])
    frame(x, y, nx, ny, W + 0.3, H + 0.2, -0.2, 1.35, 0.5)
    for i in range(13):
        for j in range(16):
            u = -W / 2 + 0.85 + i * (W - 1.7) / 12
            zz = 0.8 + j * (H - 1.6) / 15
            if abs(u) < 2.6 and zz < 8.2:
                continue
            px, py = at(x, y, nx, ny, u, 1.15)
            K.box('carve', px - 0.13, py - 0.13, px + 0.13, py + 0.13, zz - 0.13, zz + 0.13)
    K.relief('carve', x, y, nx, ny, 0.9, 1.45, [(u, v) for u, v in Kit.arch_band(5.0, 8.2, 3.9, 7.5, 'pointed')])
    K.opening('recess', x + nx * 1.0, y, 0.0, 3.9, 7.5, nx, ny, 'pointed', 0.3)
    K.opening('door', x + nx * 1.1, y, 0.0, 2.0, 3.4, nx, ny, 'rect', 0.3)


def hospital_portal(x, y):
    """The hospital's portal: its frames, the pointed niche, the pierced oculus over the door and a medallion either side."""
    nx, ny = -1.0, 0.0
    W, H = 9.0, 13.0
    K.relief('stone', x, y, nx, ny, -0.2, 1.4, [(-W / 2, 0.0), (W / 2, 0.0), (W / 2, H), (-W / 2, H)])
    frame(x, y, nx, ny, W + 0.3, H + 0.2, -0.2, 1.7, 0.6)
    frame(x, y, nx, ny, W - 1.3, H - 1.1, 1.2, 1.9, 0.4)
    K.relief('carve', x, y, nx, ny, 1.2, 1.95, [(u, v) for u, v in Kit.arch_band(5.4, 9.6, 4.4, 9.1, 'pointed')])
    K.opening('recess', x + nx * 1.3, y, 0.0, 4.4, 9.1, nx, ny, 'pointed', 0.3)
    K.opening('door', x + nx * 1.4, y, 0.0, 2.0, 3.4, nx, ny, 'rect', 0.3)
    rosette(x, y, nx, ny, 0.0, 6.3, 1.25, 1.35, 'hpOculus')
    for s in (-1, 1):
        rosette(x, y, nx, ny, s * 3.5, 10.6, 0.75, 1.8, f'hpMedal{s}')


# ------------------------------------------------------------------ the walls of the mosque and hospital
X0, X1, Y0, Y1, YQ = -15.0, 15.0, -24.0, 24.0, 6.0
MH, HH = 11.5, 10.0
K.box('stone', X0, Y0, X1, YQ, -0.2, MH)
K.box('stone', X0, YQ, X1, Y1, -0.2, HH)
K.plinth('carve', rect(X0, Y0, X1, Y1), h=0.7, out=0.3)
K.cornice('carve', rect(X0, Y0, X1, YQ), MH, out=0.5, h=0.8)
K.cornice('carve', rect(X0, YQ, X1, Y1), HH, out=0.5, h=0.8)
K.string_course('carve', rect(X0, Y0, X1, Y1), 7.4, out=0.15, h=0.25)
for pts, z in ((rect(X0, Y0, X1, YQ), MH), (rect(X0, YQ, X1, Y1), HH)):
    K.band('stone', pts, z, z + 0.9, -0.6)                                                   # the parapet
def wall_window(x, y, nx, ny):
    """A small pointed window in a carved frame, a little arched panel over it."""
    K.window(x, y, 3.8, 0.9, 1.6, nx, ny, shape='pointed', frame='carve', glass='glass', sill=True, bars=False)
    frame(x, y, nx, ny, 2.4, 4.2, -0.1, 0.22, 0.3)
    K.relief('carve', x, y, nx, ny, -0.1, 0.18, [(-1.2, 2.9), (1.2, 2.9), (1.2, 3.1), (-1.2, 3.1)])
    K.opening('recess', x, y, 6.6, 1.3, 1.1, nx, ny, 'pointed', 0.12)
    K.relief('carve', x, y, nx, ny, -0.1, 0.2, [(u, 6.55 + v) for u, v in Kit.arch_band(1.7, 1.35, 1.3, 1.1, 'pointed')])


for x in (-11.0, 6.5, 11.0):                                                                  # the north wall's windows
    wall_window(x, Y0, 0.0, -1.0)
for y in (-19.5, -13.0, 0.0, 9.5, 21.0):                                                     # the west wall's
    wall_window(X0, y, -1.0, 0.0)
for y in (-19.5, -12.0, -4.5, 11.0, 19.0):
    wall_window(X1, y, 1.0, 0.0)
for x in (-12.0, -4.0, 4.0, 12.0):                                                           # the stone spouts under the parapets
    K.side_prism('carve', x, Y0, 0.0, -1.0, 0.4, [(-0.2, MH - 1.3), (1.2, MH - 1.2), (1.2, MH - 0.95), (-0.2, MH - 0.9)])
for y, top in ((-16.0, MH), (-1.0, MH), (15.0, HH)):
    K.side_prism('carve', X0, y, -1.0, 0.0, 0.4, [(-0.2, top - 1.3), (1.2, top - 1.2), (1.2, top - 0.95), (-0.2, top - 0.9)])
slab('mosqueRoof', M['dvTop'], [PL.xy(x, y) for x, y in rect(X0 + 0.1, Y0 + 0.1, X1 - 0.1, YQ - 0.1)], PL.p(0, 0, MH - 0.02).z, PL.p(0, 0, MH + 0.15).z,
     margin=0.004, ground=False)
slab('hospitalRoof', M['dvTop'], [PL.xy(x, y) for x, y in rect(X0 + 0.1, YQ + 0.1, X1 - 0.1, Y1 - 0.1)], PL.p(0, 0, HH - 0.02).z, PL.p(0, 0, HH + 0.15).z,
     margin=0.004, ground=False)
north_portal(-2.0, Y0)
west_portal(X0, -7.0)
hospital_portal(X0, 15.5)

# ------------------------------------------------------------------ the roofs: the mihrab's tented roof, the lantern, the hospital's lantern
OCT = [(4.0 * math.cos(math.pi / 8 + k * math.pi / 4), 1.0 + 4.0 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
K.solid('stone', OCT, MH, MH + 3.6)
K.cornice('carve', OCT, MH + 3.6, out=0.35, h=0.5)
K.polygon_roof('roof', [(4.4 * math.cos(math.pi / 8 + k * math.pi / 4), 1.0 + 4.4 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)], (0.0, 1.0, MH + 9.4), MH + 3.55)
for k in range(8):
    a = math.pi / 4 + k * math.pi / 4
    K.opening('dark', 3.7 * math.cos(a), 1.0 + 3.7 * math.sin(a), MH + 1.0, 0.45, 1.4, math.cos(a), math.sin(a), 'pointed', 0.3)
K.box('stone', -2.0, -11.0, 2.0, -7.0, MH, MH + 1.8)                                         # the lantern over the middle bay
K.cornice('carve', rect(-2.0, -11.0, 2.0, -7.0), MH + 1.8, out=0.25, h=0.35)
K.hip('roof', -2.0, -11.0, 2.0, -7.0, MH + 1.8, 1.4, over=0.3)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
    K.opening('dark', nx * 2.0, -9.0 + ny * 2.0, MH + 0.4, 1.4, 1.0, nx, ny, 'round', 0.3)
HOCT = [(3.2 * math.cos(math.pi / 8 + k * math.pi / 4), 15.0 + 3.2 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
K.solid('stone', HOCT, HH, HH + 3.2)
K.cornice('carve', HOCT, HH + 3.2, out=0.3, h=0.45)
K.polygon_roof('roof', [(3.6 * math.cos(math.pi / 8 + k * math.pi / 4), 15.0 + 3.6 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)], (0.0, 15.0, HH + 6.6), HH + 3.15)
for k in range(8):
    a = math.pi / 4 + k * math.pi / 4
    K.opening('dark', 3.0 * math.cos(a), 15.0 + 3.0 * math.sin(a), HH + 0.9, 0.9, 1.5, math.cos(a), math.sin(a), 'round', 0.3)

# ------------------------------------------------------------------ the minaret
NX, NY = -11.0, -19.0
K.box('stone', NX - 2.2, NY - 2.2, NX + 2.2, NY + 2.2, MH - 0.3, MH + 2.2)
K.cornice('carve', rect(NX - 2.2, NY - 2.2, NX + 2.2, NY + 2.2), MH + 2.2, out=0.25, h=0.4)
SH = [(NX + 1.5 * math.cos(math.pi / 8 + k * math.pi / 4), NY + 1.5 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
K.solid('stone', SH, MH + 2.2, MH + 13.0)
for zz in (MH + 5.0, MH + 9.0):
    K.band('carve', SH, zz - 0.2, zz + 0.2, 0.12)
for k in range(8):
    a = math.pi / 4 + k * math.pi / 4
    K.opening('recess', NX + 1.39 * math.cos(a), NY + 1.39 * math.sin(a), MH + 10.0, 0.5, 2.2, math.cos(a), math.sin(a), 'pointed', 0.12)
K.band('carve', SH, MH + 12.6, MH + 13.3, 0.9)
K.parapet([(NX + 2.35 * math.cos(k * math.pi / 4), NY + 2.35 * math.sin(k * math.pi / 4)) for k in range(8)], MH + 13.3, closed=True, h=0.9, spacing=0.6, role='carve')
K.solid('stone', [(NX + 1.1 * math.cos(math.pi / 8 + k * math.pi / 4), NY + 1.1 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)], MH + 13.3, MH + 16.0)
K.spire(NX, NY, MH + 16.0, 1.4, 3.6, M['dvRoof'], sides=8, finial='ball', finial_mat=M['bronze'], name='minaretCap')

# ------------------------------------------------------------------ the terrace, lawns, poplars and people
for poly in (rect(-36.0, 4.0, X0 - 4.0, 36.0), rect(X1 + 4.0, -12.0, 36.0, 36.0)):          # lawns either side of the paved terrace
    slab(f'lawn{poly[0][0]:.0f}', M['dvLawn'], [PL.xy(x, y) for x, y in poly], G - 0.003, G + 0.0005, margin=0.008)
for x, y in ((-24.0, 25.0), (-17.0, 29.0), (21.0, -6.0), (22.0, 2.0), (21.0, 10.0), (20.0, 18.0)):
    if PL.r(x, y) + 2.0 < PL.reach - 0.3:
        cypress(f'poplar{x:.0f}{y:.0f}', *PL.xy(x, y), h=rng.uniform(13.0, 16.0) * S, r=1.6 * S)
for x, y in ((24.0, 24.0), (-26.0, 26.0)):
    if PL.r(x, y) + 4.0 < PL.reach - 0.3:
        tree(f'walnut{x:.0f}{y:.0f}', *PL.xy(x, y), h=8.0 * S, r=3.4 * S, mat='dvPoplar')
K.people([(rng.uniform(-8.0, 4.0), rng.uniform(-30.0, -26.0)) for _ in range(5)] + [(rng.uniform(-21.0, -17.0), rng.uniform(-10.0, 18.0)) for _ in range(4)],
         PL.people_scale(), seed=1228)

K.build({'stone': M['dvStone'], 'carve': M['dvCarve'], 'recess': M['dvRecess'], 'roof': M['dvRoof'], 'glass': M['window'], 'dark': M['shadow'],
         'door': M['door']})

R = Matrix.Rotation(math.radians(12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('divrigi')
