# The Church of São Francisco de Assis in Ouro Preto, Brazil, in the high-quality look (hq.py, parts.py), laid
# out in metres: Aleijadinho's church of 1766 to 1794, the masterpiece of Minas Gerais' Baroque, white-washed
# walls dressed in grey-green soapstone. The front: its soapstone pilasters, the portal in its carved frame,
# the great medallion of Saint Francis in place of the round window, the two choir windows with their
# balconies, the curving pediment with its volutes, scrolls and cross; the two round towers set back behind
# the front's line, their bands, the belfries' arched openings and the bulbous stone caps with their finials
# and crosses; the nave's windows in soapstone frames under the eaves' cornice, the corner pilasters, the
# tiled roofs, the chancel and the sacristy behind; the churchyard on its terrace with its low wall and steps,
# the square paved round it, a few palms and people.
# Run: blender -b --factory-startup -P ouro-preto.py -- ouro-preto-1024.png 1024 ouro-preto.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import wood_material

setup()
rng = random.Random(1766)
PL = Plan(0.058, origin=(0.0, 1.5))
S = PL.S
M['opWhite'] = cavity(material('opWhite', '#f5f2eb', 0.8, vary='#ece8df', vary_scale=12, bump=0.06, bump_scale=200), 0.03, 0.55)
M['opSoap'] = cavity(material('opSoap', '#8f9886', 0.6, vary='#7f8a78', vary_scale=18, bump=0.18, bump_scale=200), 0.02, 0.45)
M['opSoapDark'] = cavity(material('opSoapDark', '#6f7a6a', 0.65, vary='#606b5c', vary_scale=18, bump=0.2, bump_scale=200), 0.02, 0.45)
M['opTileX'] = banded(material('opTileX', '#b8613f', 0.65, vary='#9e5134', vary_scale=9, bump=0.15, bump_scale=140), 'X', 0.314 / (0.28 * S), strength=0.45)
M['opTileY'] = banded(material('opTileY', '#b8613f', 0.65, vary='#9e5134', vary_scale=9, bump=0.15, bump_scale=140), 'Y', 0.314 / (0.28 * S), strength=0.45)
M['opDoor'] = wood_material('opDoor', '#5d3d24', '#3f2816')
M['opSetts'] = masonry('opSetts', '#a9a196', '#7e776c', scale=150.0, vary='#9b9387')
M['opTerrace'] = masonry('opTerrace', '#c9c0b0', '#9d9585', scale=60.0, vary='#bbb2a1')
M['opGlass'] = material('opGlass', '#3d4c58', 0.2, vary='#4b5c6a', vary_scale=6)
bpy.data.objects['turf'].data.materials[0] = M['opSetts']   # hq.py paints the rim as the ground meeting it
BEFORE = set(bpy.data.objects)
K = Kit(PL)

NW, Y0, Y1 = 6.4, -12.0, 15.0        # the nave's half width, its front and back
ZW = 12.0                            # the walls' top
TR, TX, TY = 2.5, 8.4, -9.4          # the towers' radius and middles
ZT, ZB = 15.5, 20.0                  # the towers' shafts' and belfries' tops

# ------------------------------------------------------------------ the churchyard's terrace, its wall and steps
TER = [(-12.5, -18.5), (12.5, -18.5), (12.5, Y1 + 1.0), (-12.5, Y1 + 1.0)]
K.solid('terrace', TER, -0.2, 0.9)
K.band('soap', TER, 0.75, 1.05, 0.15)
for (ax, ay), (bx, by) in ((TER[0], (-2.4, -18.5)), ((2.4, -18.5), TER[1]), (TER[1], TER[2]), (TER[3], TER[0])):
    length = math.hypot(bx - ax, by - ay)
    a = math.atan2(by - ay, bx - ax)
    K.turned_box('white', (ax + bx) / 2, (ay + by) / 2, length + 0.5, 0.5, 0.9, 1.9, a)
    K.turned_box('soap', (ax + bx) / 2, (ay + by) / 2, length + 0.7, 0.7, 1.9, 2.15, a)
for k in range(5):
    K.box('soap' if k % 2 else 'terraceStep', -2.4, -18.5 - (5 - k) * 0.45, 2.4, -18.4, -0.2, 0.18 * (k + 1))

# ------------------------------------------------------------------ the nave, its windows, cornice and roof
NAVE = [(-NW, Y0), (NW, Y0), (NW, Y1), (-NW, Y1)]
K.solid('white', NAVE, 0.7, ZW)
K.plinth('soap', NAVE, h=1.8, out=0.25)
K.cornice('soap', NAVE, ZW + 0.5, out=0.7, h=1.0)
for sx in (-1, 1):
    for y in (Y0 + 5.5, Y0 + 11.0, Y0 + 16.5, Y0 + 22.0):
        K.window(sx * NW, y, 7.0, 1.5, 2.6, float(sx), 0.0, shape='round', frame='soap', glass='glass', sill=True, hood='cornice', bars=False)
        K.window(sx * NW, y, 2.6, 1.2, 1.8, float(sx), 0.0, shape='rect', frame='soap', glass='glass', sill=True, bars=False)
    for y in (Y0, Y1):
        K.relief('soap', sx * NW, y, float(sx), 0.0, -0.2, 0.3, [(-0.6, 0.7), (0.6, 0.7), (0.6, ZW - 0.4), (-0.6, ZW - 0.4)])
K.prism_y('tileY', Y0 + 0.6, Y1 + 0.6, [(-NW - 0.9, ZW + 0.35), (NW + 0.9, ZW + 0.35), (0.0, ZW + 6.4)])
# the chancel and the sacristy behind
CH = [(-4.8, Y1), (4.8, Y1), (4.8, Y1 + 6.0), (-4.8, Y1 + 6.0)]
K.solid('white', CH, 0.7, ZW - 1.4)
K.cornice('soap', CH, ZW - 0.9, out=0.6, h=0.9)
K.prism_y('tileY', Y1, Y1 + 6.6, [(-5.6, ZW - 1.2), (5.6, ZW - 1.2), (0.0, ZW + 3.6)])
SAC = [(-7.6, Y1 + 6.0), (7.6, Y1 + 6.0), (7.6, Y1 + 9.5), (-7.6, Y1 + 9.5)]
K.solid('white', SAC, -0.2, 7.2)
K.cornice('soap', SAC, 7.7, out=0.6, h=0.9)
K.hip('tileX', -7.6, Y1 + 6.0, 7.6, Y1 + 9.5, 7.5, 2.4, over=0.6)
for x in (-5.4, -1.8, 1.8, 5.4):
    K.window(x, Y1 + 9.5, 3.0, 1.2, 2.0, 0.0, 1.0, frame='soap', glass='glass', bars=False)
for sx in (-1, 1):
    K.window(sx * 7.6, Y1 + 7.75, 3.0, 1.2, 2.0, float(sx), 0.0, frame='soap', glass='glass', bars=False)

# ------------------------------------------------------------------ the front
FY = Y0 - 0.6
FRONT = [(-NW, FY), (NW, FY), (NW, Y0 + 0.5), (-NW, Y0 + 0.5)]
K.solid('white', FRONT, 0.7, ZW + 0.6)
K.plinth('soap', FRONT, h=1.8, out=0.25)
for u in (-NW, NW):                                                                 # the corner pilasters
    K.relief('soap', u, FY, 0.0, -1.0, -0.2, 0.35, [(-0.75, 0.7), (0.75, 0.7), (0.75, ZW), (-0.75, ZW)])
    K.relief('soap', u, FY, 0.0, -1.0, -0.2, 0.55, [(-0.95, ZW - 0.6), (0.95, ZW - 0.6), (0.95, ZW), (-0.95, ZW)])
for u in (-2.9, 2.9):                                                               # the frontispiece's paired columns
    for du in (-0.45, 0.45):
        column(f'frontCol{u:.0f}{du:.1f}', M['opSoap'], *PL.xy(u + du, FY - 0.6), PL.p(0, 0, 1.8).z, 6.2 * S, 0.3 * S, cap_mat=M['opSoap'], segs=14)
    K.box('soap', u - 0.95, FY - 1.0, u + 0.95, FY, 0.7, 1.85)
    K.box('soap', u - 0.95, FY - 1.0, u + 0.95, FY, 8.0, 8.7)
K.cornice('soap', [(-NW - 0.4, FY), (NW + 0.4, FY), (NW + 0.4, FY + 0.6), (-NW - 0.4, FY + 0.6)], ZW + 0.6, out=0.7, h=1.0)
# the portal and its carved frame
K.portal(0.0, FY, 0.7, 2.4, 4.4, 0.0, -1.0, orders=2, shape='round', frame='soap', inner='soapDark', door='door', step=0.35)
K.relief('soap', 0.0, FY, 0.0, -1.0, -0.2, 0.6, [(-1.9, 5.9), (1.9, 5.9), (1.9, 6.3), (0.9, 6.7), (0.0, 7.1), (-0.9, 6.7), (-1.9, 6.3)])
# the medallion of Saint Francis in place of the round window
rot = Matrix.Rotation(math.pi / 2, 4, 'X')
cylinder('medallion', M['opSoap'], 1.0 * S, 0.5 * S, (0, 0, 0), segs=40, matrix=Matrix.Translation(PL.p(0.0, FY - 0.05, 9.0)) @ rot @ Matrix.Diagonal((1.25, 1.6, 1.0, 1.0)))
annulus('medallionRim', M['opSoapDark'], 1.12 * 1.35 * S, 1.0 * 1.35 * S, 0.0, 0.7 * S, segs=48,
        matrix=Matrix.Translation(PL.p(0.0, FY - 0.05, 9.0)) @ rot @ Matrix.Diagonal((1.0, 1.26, 1.0, 1.0)))
for k in range(9):                                                                  # its carving: the saint, the seraph and the clouds
    a = 2 * math.pi * k / 9
    K.blob('soapDark', 0.55 * math.cos(a) * 0.9, FY - 0.55, 9.0 + 1.0 * math.sin(a), 0.28, 1.0)
K.blob('soapDark', 0.0, FY - 0.6, 9.3, 0.45, 1.3)
for s in (-1, 1):                                                                   # the scrolls round it
    K.blob('soap', s * 1.75, FY - 0.45, 10.4, 0.42, 1.0)
    K.blob('soap', s * 1.65, FY - 0.45, 7.6, 0.36, 1.0)
# the choir windows and their balconies
for s in (-1, 1):
    x = s * 4.4
    K.window(x, FY, 7.6, 1.3, 2.5, 0.0, -1.0, shape='round', frame='soap', glass='glass', sill=False, hood='cornice', bars=False)
    K.balcony(x, FY, 7.5, 2.2, 0.0, -1.0, depth=0.8, slab='soap', rail='iron')
    K.window(x, FY, 3.2, 1.1, 1.8, 0.0, -1.0, shape='rect', frame='soap', glass='glass', sill=True, bars=False)
# the curving pediment, its volutes and the cross
prof = []
for k in range(25):
    t = k / 24
    u = -NW + 2 * NW * t
    z = ZW + 0.6 + 5.2 * math.sin(math.pi * t) ** 1.6 + 0.9 * math.sin(3 * math.pi * t) * (1 - abs(2 * t - 1))
    prof.append((u, z))
K.relief('white', 0.0, FY + 0.25, 0.0, -1.0, -0.4, 0.0, [(-NW, ZW + 0.5)] + prof + [(NW, ZW + 0.5)])
for (ua, za), (ub, zb) in zip(prof, prof[1:]):                                       # its coping
    length = math.hypot(ub - ua, zb - za)
    nu, nz = -(zb - za) / length * 0.35, (ub - ua) / length * 0.35
    K.relief('soap', 0.0, FY + 0.25, 0.0, -1.0, -0.4, 0.45, [(ua - nu * 0.2, za - nz * 0.2), (ub - nu * 0.2, zb - nz * 0.2), (ub + nu, zb + nz), (ua + nu, za + nz)])
for s in (-1, 1):
    K.blob('soap', s * (NW - 0.6), FY - 0.2, ZW + 1.3, 0.55, 1.0)
    K.blob('soap', s * 2.6, FY - 0.2, ZW + 5.2, 0.45, 1.0)
K.opening('soapDark', 0.0, FY + 0.25, ZW + 2.8, 1.2, 1.6, 0.0, -1.0, 'round', 0.42)
cylinder('frontCross', M['opSoapDark'], 0.14 * S, 3.0 * S, PL.p(0.0, FY + 0.1, ZW + 5.6), segs=6)
bar('frontCrossBar', M['opSoapDark'], PL.p(-0.85, FY + 0.1, ZW + 7.6), PL.p(0.85, FY + 0.1, ZW + 7.6), 0.22 * S)

# ------------------------------------------------------------------ the round towers
for s in (-1, 1):
    cx, cy = s * TX, TY
    lathe(f'tower{s}', M['opWhite'], [(TR * S, 0.0), (TR * S, (ZT - 0.7) * S)], PL.p(cx, cy, 0.7), segs=40)
    lathe(f'towerPlinth{s}', M['opSoap'], [((TR + 0.25) * S, 0.0), ((TR + 0.25) * S, 1.3 * S), ((TR + 0.1) * S, 1.6 * S), (0.0, 1.6 * S)], PL.p(cx, cy, 0.7), segs=40)
    for z in (ZW - 0.3, ZT):
        lathe(f'towerBand{s}{z:.0f}', M['opSoap'], [((TR + 0.3) * S, 0.0), ((TR + 0.55) * S, 0.5 * S), ((TR + 0.55) * S, 0.8 * S), (0.0, 0.8 * S)], PL.p(cx, cy, z - 0.4),
              segs=40)
    for k in range(6):                                                                  # its pilaster strips
        a = math.radians(120 + 60 * k)
        K.relief('soap', cx + TR * math.cos(a), cy + TR * math.sin(a), math.cos(a), math.sin(a), -0.2, 0.25, [(-0.35, 1.8), (0.35, 1.8), (0.35, ZT - 0.4), (-0.35, ZT - 0.4)])
    for z in (4.0, 9.0):
        a = math.radians(-90 + s * 35)
        K.window(cx + TR * math.cos(a), cy + TR * math.sin(a), z, 0.8, 1.6, math.cos(a), math.sin(a), shape='round', frame='soap', glass='glass', sill=True, bars=False)
    lathe(f'belfry{s}', M['opWhite'], [((TR - 0.2) * S, 0.0), ((TR - 0.2) * S, (ZB - ZT) * S)], PL.p(cx, cy, ZT + 0.4), segs=40)
    lathe(f'belfryCornice{s}', M['opSoap'], [((TR + 0.1) * S, 0.0), ((TR + 0.45) * S, 0.45 * S), ((TR + 0.45) * S, 0.8 * S), (0.0, 0.8 * S)], PL.p(cx, cy, ZB), segs=40)
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k
        c, s_ = math.cos(a), math.sin(a)
        K.opening('soap', cx + (TR - 0.2) * c, cy + (TR - 0.2) * s_, ZT + 0.9, 1.7, 3.2, c, s_, 'round', 0.3)
        K.opening('dark', cx + (TR - 0.2) * c, cy + (TR - 0.2) * s_, ZT + 1.1, 1.2, 2.8, c, s_, 'round', 0.42)
    cap = [(TR + 0.2, 0.0), (TR + 0.05, 0.6), (TR * 0.95, 1.4), (TR * 0.7, 2.6), (TR * 0.38, 3.4), (TR * 0.3, 3.9), (TR * 0.42, 4.3), (TR * 0.2, 5.0), (0.0, 5.2)]
    lathe(f'cap{s}', M['opSoap'], [(r * S, z * S) for r, z in cap], PL.p(cx, cy, ZB + 0.8), segs=40, smooth=True)
    for k in range(8):                                                                  # the cap's ribs
        a = 2 * math.pi * k / 8
        tube(f'capRib{s}{k}', M['opSoapDark'], [PL.p(cx + (r + 0.06) * math.cos(a), cy + (r + 0.06) * math.sin(a), ZB + 0.8 + z) for r, z in cap[:6]], 0.11 * S)
    lathe(f'finial{s}', M['opSoapDark'], [(0.3 * S, 0.0), (0.42 * S, 0.35 * S), (0.15 * S, 0.7 * S), (0.0, 1.0 * S)], PL.p(cx, cy, ZB + 5.9), segs=10, smooth=True)
    cylinder(f'towerCross{s}', M['opSoapDark'], 0.11 * S, 2.0 * S, PL.p(cx, cy, ZB + 6.8), segs=6)
    bar(f'towerCrossBar{s}', M['opSoapDark'], PL.p(cx - 0.6, cy, ZB + 8.2), PL.p(cx + 0.6, cy, ZB + 8.2), 0.16 * S)
    for k in range(4):                                                                  # the urns round the belfry's cornice
        a = math.pi / 4 + math.pi / 2 * k
        lathe(f'urn{s}{k}', M['opSoap'], [(0.25 * S, 0.0), (0.4 * S, 0.35 * S), (0.2 * S, 0.75 * S), (0.0, 1.0 * S)],
              PL.p(cx + (TR + 0.25) * math.cos(a), cy + (TR + 0.25) * math.sin(a), ZB + 0.8), segs=10, smooth=True)
    K.box('white', min(cx, s * NW), cy - 1.6, max(cx, s * NW), cy + 1.6, 0.7, ZW - 0.3)     # joined to the nave

# ------------------------------------------------------------------ palms and people
for k, (x, y) in enumerate(((-15.5, 10.0), (15.5, 10.0))):
    if PL.r(x, y) < PL.reach - 3.0:
        K.palm(x, y, 10.0 + (k % 2), name=f'palm{k}')
K.people([(rng.uniform(-9.0, 9.0), rng.uniform(-17.5, -14.0), 0.9) for _ in range(6)] + [(rng.uniform(-4.0, 4.0), rng.uniform(-21.5, -20.0)) for _ in range(3)],
         PL.people_scale(), seed=1766)

K.build({'white': M['opWhite'], 'soap': M['opSoap'], 'soapDark': M['opSoapDark'], 'tileY': M['opTileY'], 'tileX': M['opTileX'], 'door': M['opDoor'],
         'glass': M['opGlass'], 'terrace': M['opTerrace'], 'terraceStep': M['opTerrace'], 'dark': M['shadow'], 'iron': M['iron'], 'palm': M['leaf']})

R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('ouro-preto')
