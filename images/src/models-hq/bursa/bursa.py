# Bursa's Green Mosque and Green Tomb in the high-quality look (hq.py, parts.py), laid out in metres: the
# Yeşil Camii of 1419 to 1421, its block of pale cut stone with marble mouldings, the two great lead domes
# on the axis (the front one over the court with its lantern, the larger one over the prayer hall), the
# smaller domes of the side halls, the tall portal with its stalactite niche, two tiers of windows in
# carved marble frames under pointed relieving arches, and its two short minarets with their balconies
# and green-tiled shafts; across the way the Yeşil Türbe, Mehmed I's octagonal tomb sheathed in turquoise
# tiles, its windows in marble frames over tiled lunettes, the portal with its niche, and its lead dome on
# a drum; the tomb's raised terrace and steps, the paved yard, plane trees, cypresses, and people.
# Run: blender -b --factory-startup -P bursa.py -- bursa-1024.png 1024 bursa.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='paving')
rng = random.Random(1419)
PL = Plan(0.046, origin=(0.0, 2.0))
S = PL.S
M['bgStone'] = cavity(ashlar('bgStone', '#e2d9c6', '#d2c8b4', '#d6ccb7', 1.1, 0.5, S), 0.02, 0.5)
M['bgMarble'] = cavity(material('bgMarble', '#f4f1ea', 0.35, vary='#e8e3d8', vary_scale=16, bump=0.04, bump_scale=200, sss=0.03), 0.02, 0.55)
M['bgTile'] = mosaic('bgTile', [(5, '#1d9a8c'), (3, '#26ab9c'), (2, '#18847a')], scale=95.0, mortar='#14695f', rough=0.25)
M['bgGreen'] = material('bgGreen', '#1f9184', 0.3, vary='#1a8276', vary_scale=30, coat=0.4)
M['bgLunette'] = mosaic('bgLunette', [(4, '#1e4f9c'), (3, '#24a194'), (2, '#f0ead8'), (1, '#e4b54a')], scale=260.0, mortar='#1a3f7c', rough=0.3)
M['bgLead'] = banded(material('bgLead', '#b9bfc2', 0.45, vary='#aab0b4', vary_scale=10, metallic=0.25), 'Z', 1.0 / (0.6 * S), strength=0.15)
M['bgRecess'] = material('bgRecess', '#6e6458', 0.85)
M['bgYard'] = masonry('bgYard', '#d8ccb4', '#b9ac93', scale=1.0 / (0.8 * S), vary='#cec0a6')
M['bgTerrace'] = cavity(ashlar('bgTerrace', '#cdbfa5', '#b3a68c', '#c2b49a', 0.9, 0.45, S), 0.02, 0.5)
M['bgLawn'] = material('bgLawn', '#6aa443', 0.85, vary='#76b04e', vary_scale=12, bump=0.3, bump_scale=200)
M['bgPlane'] = material('bgPlane', '#4f8a36', 0.85, vary='#5d9a40', vary_scale=14, bump=0.4, bump_scale=90)
bpy.data.objects['turf'].data.materials[0] = M['bgYard']
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def window(x, y, z, nx, ny, w=1.4, h=2.2, lunette='bgLunette'):
    """An Ottoman window: a grilled light in its marble frame, a tiled lunette under a pointed relieving arch over it."""
    K.window(x, y, z, w, h, nx, ny, frame='trim', glass='glass', hood='cornice')
    top = z + h + 0.9
    K.opening(lunette, x, y, top, w, w * 0.8, nx, ny, 'pointed', 0.16)
    K.relief('trim', x, y, nx, ny, -0.1, 0.2, [(u, top - 0.05 + v) for u, v in Kit.arch_band(w + 0.7, w * 0.8 + 0.45, w, w * 0.8, 'pointed')])


def upper_window(x, y, z, nx, ny, w=0.9, h=1.7):
    """A pointed window high in the wall, in a marble frame."""
    K.opening('trim', x, y, z - 0.2, w + 0.5, h + 0.45, nx, ny, 'pointed', 0.3)
    K.opening('glass', x, y, z, w, h, nx, ny, 'pointed', 0.38)


def niche_portal(x, y, nx, ny, w, h, door_w, door_h):
    """A portal in its marble frame: a pointed niche whose head is filled with tiers of stalactites, the door at its foot."""
    fw = w + 2.4
    K.relief('trim', x, y, nx, ny, -0.2, 0.9, [(-fw / 2, 0.0), (fw / 2, 0.0), (fw / 2, h + 2.0), (-fw / 2, h + 2.0)])
    K.relief('stone', x, y, nx, ny, -0.2, 1.0, [(-fw / 2 - 0.4, h + 2.0), (fw / 2 + 0.4, h + 2.0), (fw / 2 + 0.4, h + 2.6), (-fw / 2 - 0.4, h + 2.6)])
    K.relief('trim', x, y, nx, ny, -0.2, 1.15, [(u, 0.0 + v) for u, v in Kit.arch_band(w + 0.9, h + 0.6, w, h, 'pointed')])
    K.opening('recess', x + nx * 0.9, y + ny * 0.9, 0.0, w, h, nx, ny, 'pointed', 0.2)
    # the stalactite tiers: rows of little pointed cells, each row narrower and further in
    for t in range(5):
        n = 7 - t
        zt = h - w * 0.75 - 0.9 + t * 0.75
        span = w * (1.0 - t * 0.17)
        for k in range(n):
            u = -span / 2 + span * (k + 0.5) / n
            K.opening('trim', x + nx * 0.85 - ny * u, y + ny * 0.85 + nx * u, zt, span / n - 0.12, 0.62, nx, ny, 'pointed', 0.35)
            K.opening('recess', x + nx * 0.85 - ny * u, y + ny * 0.85 + nx * u, zt + 0.08, span / n - 0.32, 0.44, nx, ny, 'pointed', 0.42)
    K.opening('door', x + nx * 0.9, y + ny * 0.9, 0.0, door_w, door_h, nx, ny, 'rect', 0.3)
    K.relief('trim', x + nx * 0.9, y + ny * 0.9, nx, ny, -0.1, 0.3, [(-door_w / 2 - 0.4, door_h), (door_w / 2 + 0.4, door_h), (door_w / 2 + 0.4, door_h + 0.5), (-door_w / 2 - 0.4, door_h + 0.5)])


def dome_on_base(cx, cy, half, z, r, rise, lantern=False, name='dome'):
    """A lead dome on its square base, the corners cut back in the Turkish triangles, a drum ring and a crescent finial."""
    K.box('stone', cx - half, cy - half, cx + half, cy + half, z - 0.5, z + 1.2)
    K.cornice('trim', rect(cx - half, cy - half, cx + half, cy + half), z + 1.2, out=0.35, h=0.5)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):                                          # the Turkish triangles at the corners
        K.solid('stone', [(cx + sx * half, cy + sy * (half - 2.2)), (cx + sx * half, cy + sy * half), (cx + sx * (half - 2.2), cy + sy * half)], z + 1.1, z + 2.0)
    K.solid('stone', [(cx + r * 1.04 * math.cos(k * math.pi / 8), cy + r * 1.04 * math.sin(k * math.pi / 8)) for k in range(16)], z + 1.1, z + 2.4)
    K.band('trim', [(cx + r * 1.04 * math.cos(k * math.pi / 8), cy + r * 1.04 * math.sin(k * math.pi / 8)) for k in range(16)], z + 2.1, z + 2.4, 0.25)
    for k in range(16):                                                                           # the drum's little windows
        if k % 2:
            a = k * math.pi / 8
            K.opening('glass', cx + r * 1.04 * math.cos(a), cy + r * 1.04 * math.sin(a), z + 1.35, 0.35, 0.6, math.cos(a), math.sin(a), 'round', 0.3)
    K.dome(cx, cy, z + 2.35, r, rise, M['bgLead'], lantern_mat=M['bgLead'] if lantern else None, finial='ball', finial_mat=M['gold'], name=name)
    if not lantern:
        crescent(cx, cy, z + 2.35 + rise - 0.1, name)


def crescent(x, y, z, name):
    """The gilt alem: a rod with balls and a crescent at its tip."""
    cylinder(f'{name}Rod', M['gold'], 0.08 * S, 2.0 * S, PL.p(x, y, z), segs=6)
    for zz, rr in ((0.6, 0.28), (1.2, 0.22)):
        lathe(f'{name}Ball{zz}', M['gold'], [(0.0, 0.0), (rr * S, rr * S), (0.0, 2 * rr * S)], PL.p(x, y, z + zz - rr), segs=12, smooth=True)
    pts = [PL.p(x + 0.45 * math.cos(a), y, z + 2.25 + 0.45 * math.sin(a)) for a in [math.radians(200 + 14 * k) for k in range(11)]]
    tube(f'{name}Crescent', M['gold'], pts, 0.07 * S)


# ------------------------------------------------------------------ the Green Mosque
MX0, MX1, MY0, MY1, MH = -25.0, 3.0, -13.0, 14.0, 12.0
MC = (MX0 + MX1) / 2
K.box('stone', MX0, MY0, MX1, MY1, -0.2, MH)
K.plinth('trim', rect(MX0, MY0, MX1, MY1), h=0.8, out=0.3)
K.string_course('trim', rect(MX0, MY0, MX1, MY1), 6.4, out=0.2, h=0.3)
K.cornice('trim', rect(MX0, MY0, MX1, MY1), MH, out=0.6, h=0.9)
niche_portal(MC, MY0, 0.0, -1.0, 4.2, 9.0, 2.2, 3.6)
for x in (MX0 + 3.0, MX0 + 7.2, MX1 - 7.2, MX1 - 3.0):                                       # the front: two tiers either side of the portal
    window(x, MY0, 1.6, 0.0, -1.0)
    upper_window(x, MY0, 7.8, 0.0, -1.0)
for y in (MY0 + 3.5, MY0 + 8.5, MY0 + 15.5, MY0 + 21.5):                                    # the west side
    window(MX0, y, 1.6, -1.0, 0.0)
    upper_window(MX0, y, 7.8, -1.0, 0.0)
for y in (MY0 + 3.5, MY0 + 8.5, MY0 + 15.5, MY0 + 21.5):
    window(MX1, y, 1.6, 1.0, 0.0)
# the domes: the court's with its lantern, the prayer hall's beyond, and the side halls'
dome_on_base(MC, -3.0, 6.2, MH, 5.4, 4.6, lantern=True, name='courtDome')
dome_on_base(MC, 7.6, 6.6, MH, 5.9, 5.0, name='hallDome')
for cx in (MX0 + 4.5, MX1 - 4.5):
    for cy in (-6.5, 7.6):
        dome_on_base(cx, cy, 3.7, MH, 3.2, 2.8, name=f'sideDome{cx:.0f}{cy:.0f}')
for cx in (MX0 + 4.5, MX1 - 4.5):                                                            # the low roofs between the domes
    K.box('stone', cx - 3.9, -2.8, cx + 3.9, 3.0, MH - 0.3, MH + 0.6)
# the minarets: short octagonal shafts on square bases, green-tiled under their balconies, with conical caps
for mx in (MX0 + 1.2, MX1 - 1.2):
    my = MY0 + 1.2
    K.box('stone', mx - 1.8, my - 1.8, mx + 1.8, my + 1.8, MH, MH + 2.0)
    K.cornice('trim', rect(mx - 1.8, my - 1.8, mx + 1.8, my + 1.8), MH + 2.0, out=0.25, h=0.4)
    shaft = [(mx + 1.25 * math.cos(math.pi / 8 + k * math.pi / 4), my + 1.25 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    K.solid('stone', shaft, MH + 2.0, MH + 9.0)
    K.solid('green', shaft, MH + 9.0, MH + 12.5)
    for zz in (MH + 9.0, MH + 12.5):
        K.band('trim', shaft, zz - 0.15, zz + 0.15, 0.12)
    K.band('trim', shaft, MH + 12.5, MH + 13.1, 0.9)                                          # the balcony and its parapet
    lathe(f'balconyRail{mx:.0f}', M['bgMarble'], [(2.15 * S, 0.0), (2.15 * S, 0.9 * S), (1.95 * S, 0.9 * S), (1.95 * S, 0.0)], PL.p(mx, my, MH + 13.1), segs=16)
    K.solid('stone', [(mx + 0.95 * math.cos(math.pi / 8 + k * math.pi / 4), my + 0.95 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)], MH + 13.1, MH + 15.8)
    K.spire(mx, my, MH + 15.8, 1.25, 4.6, M['bgLead'], sides=16, finial='ball', finial_mat=M['gold'], name=f'minaretCap{mx:.0f}')
    crescent(mx, my, MH + 20.3, f'minaret{mx:.0f}')

# ------------------------------------------------------------------ the Green Tomb on its terrace
TX, TY, TR, TH, TZ = 17.0, 4.0, 7.2, 13.0, 1.8
TER = rect(TX - 10.5, TY - 10.0, TX + 10.5, TY + 10.0)
K.box('terrace', TX - 10.5, TY - 10.0, TX + 10.5, TY + 10.0, -0.2, TZ)
K.band('trim', TER, TZ - 0.25, TZ, 0.2)
for k in range(5):                                                                            # the steps up from the yard
    K.box('trim', TX - 2.6, TY - 10.0 - 1.9 + k * 0.38, TX + 2.6, TY - 10.0, -0.2, TZ * (k + 1) / 5)
slab('tombLawn', M['bgLawn'], [PL.xy(x, y) for x, y in rect(TX - 10.2, TY - 9.7, TX + 10.2, TY + 9.7)], PL.p(0, 0, TZ).z, PL.p(0, 0, TZ + 0.04).z,
     margin=0.004, ground=False)
slab('tombPath', M['bgYard'], [PL.xy(x, y) for x, y in rect(TX - 1.6, TY - 9.7, TX + 1.6, TY - TR + 0.4)], PL.p(0, 0, TZ + 0.04).z, PL.p(0, 0, TZ + 0.08).z,
     margin=0.004, ground=False)
OCT = [(TX + TR * math.cos(math.pi / 8 + k * math.pi / 4), TY + TR * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
K.solid('tile', OCT, TZ - 0.1, TZ + TH)
K.plinth('trim', OCT, h=TZ + 0.9, out=0.3)
K.cornice('trim', OCT, TZ + TH, out=0.6, h=0.9)
K.string_course('trim', OCT, TZ + 6.6, out=0.15, h=0.25)
APO = TR * math.cos(math.pi / 8)
for k in range(8):                                                                            # each face: a window below, a pointed one above
    a = math.pi / 4 + k * math.pi / 4
    c, s_ = math.cos(a), math.sin(a)
    if k == 5:                                                                                # the portal faces the mosque's yard (-y)
        niche_portal(TX + APO * c, TY + APO * s_, c, s_, 2.6, 6.2, 1.6, 2.8)
        continue
    window(TX + APO * c, TY + APO * s_, TZ + 1.8, c, s_, 1.3, 2.0)
    upper_window(TX + APO * c, TY + APO * s_, TZ + 8.0, c, s_, 1.0, 2.2)
    K.relief('trim', TX + APO * c, TY + APO * s_, c, s_, -0.1, 0.12, [(-1.8, TZ + 7.4), (1.8, TZ + 7.4), (1.8, TZ + 11.6), (-1.8, TZ + 11.6), (-1.8, TZ + 7.4),
                                                                      (-1.6, TZ + 7.6), (-1.6, TZ + 11.4), (1.6, TZ + 11.4), (1.6, TZ + 7.6), (-1.6, TZ + 7.6)])
DRUM = [(TX + 5.6 * math.cos(math.pi / 8 + k * math.pi / 4), TY + 5.6 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
K.solid('stone', DRUM, TZ + TH - 0.4, TZ + TH + 2.6)
K.cornice('trim', DRUM, TZ + TH + 2.6, out=0.35, h=0.5)
for k in range(8):
    a = math.pi / 4 + k * math.pi / 4
    K.opening('glass', TX + 5.6 * math.cos(math.pi / 8) * math.cos(a), TY + 5.6 * math.cos(math.pi / 8) * math.sin(a), TZ + TH + 0.5, 0.7, 1.3,
              math.cos(a), math.sin(a), 'round', 0.3)
K.dome(TX, TY, TZ + TH + 2.55, 5.3, 5.2, M['bgLead'], name='tombDome')
crescent(TX, TY, TZ + TH + 2.55 + 5.1, 'tomb')

# ------------------------------------------------------------------ the yard, trees and people
for x, y in ((TX - 9.0, TY + 8.0), (TX + 9.0, TY + 8.0), (TX + 9.0, TY - 1.0), (TX - 8.6, TY + 1.0), (TX + 4.0, TY + 8.6), (TX - 4.0, TY + 8.6)):
    cypress(f'cypress{x:.0f}{y:.0f}', *PL.xy(x, y), h=rng.uniform(9.0, 11.5) * S, r=1.2 * S, z=PL.p(0, 0, TZ + 0.04).z)
for x, y in ((-28.0, 8.0), (-14.0, 20.0), (4.0, 20.0), (29.0, 14.0)):
    if PL.r(x, y) + 4.0 < PL.reach - 0.3:
        tree(f'plane{x:.0f}{y:.0f}', *PL.xy(x, y), h=rng.uniform(10.0, 12.0) * S, r=4.2 * S, mat='bgPlane')
for x, y in ((-17.0, -17.0), (-3.0, -17.0), (8.0, -10.0)):
    K.lamp(x, y, 3.6)
K.people([(rng.uniform(-18.0, -2.0), rng.uniform(-24.0, -15.0)) for _ in range(6)] + [(rng.uniform(6.0, 12.0), rng.uniform(-14.0, -4.0)) for _ in range(3)]
         + [(rng.uniform(TX - 6.0, TX + 6.0), TY - 8.6, TZ + 0.05) for _ in range(2)], PL.people_scale(), seed=1419)

K.build({'stone': M['bgStone'], 'trim': M['bgMarble'], 'recess': M['bgRecess'], 'glass': M['window'], 'dark': M['shadow'], 'door': M['door'],
         'tile': M['bgTile'], 'green': M['bgGreen'], 'bgLunette': M['bgLunette'], 'terrace': M['bgTerrace'], 'iron': M['iron'],
         'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(8.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('bursa')
