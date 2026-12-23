# The New Cathedral of Cuenca (the Cathedral of the Immaculate Conception) in the high-quality look (hq.py,
# parts.py), laid out in metres along its axis (u from the front back to the apse, v across, the camera
# seeing the front and the west side), its length drawn a little short to fit the tile. The front of
# brick trimmed in pale marble: the three round-arched portals in their orders, the rose window, the
# blind arcade under the gable, and the two bell towers cut short, their belfry openings, cornices and
# balustrades. The nave and aisles in bays between pilasters, round-arched windows, tiled roofs; the
# transepts with their gables; the choir with its chapels and round apse. Over the crossing the great dome
# and, over the transepts' arms, the two smaller ones: glazed in sky blue with white ribs, on white
# drums ringed with windows between pilasters, each with its lantern and cross. Round it the paved square
# up the front steps, groups of trees at its corners, lamps, and people about.
# Run: blender -b --factory-startup -P cuenca-new-cathedral.py -- cuenca-new-cathedral-1024.png 1024 cuenca-new-cathedral.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood

setup()
rng = random.Random(1885)
PL = Plan(1.494 / 62.0)
S = PL.S
K = Kit(PL)

AL = math.radians(10.0)
AX, AY = math.sin(AL), math.cos(AL)                                   # along the axis, front to apse
PX, PY = -math.cos(AL), math.sin(AL)                                  # across it, +v the west side the camera sees
U0 = 51.0


def P2(u, v):
    return ((u - U0) * AX + v * PX, (u - U0) * AY + v * PY)


def N2(nu, nv):
    return (nu * AX + nv * PX, nu * AY + nv * PY)


def plan(x, y):
    return x * AX + y * AY + U0, x * PX + y * PY


def rect(u0, u1, v0, v1):
    return [P2(u0, v0), P2(u1, v0), P2(u1, v1), P2(u0, v1)]


# ------------------------------------------------------------------ materials
M['cnBrick'] = cavity(banded(material('cnBrick', '#b65c3d', 0.85, vary='#9f4e34', vary_scale=1.0 / (2.0 * S), bump=0.2, bump_scale=1.0 / (0.08 * S)),
                             'Z', 0.628 / (0.34 * S), strength=0.25), 0.02, 0.5)
M['cnTrim'] = cavity(material('cnTrim', '#eddccb', 0.6, vary='#e0cbb7', vary_scale=1.0 / (1.5 * S)), 0.02, 0.6)
M['cnMarble'] = material('cnMarble', '#d9b3a1', 0.45, vary='#cfa391', vary_scale=1.0 / (1.0 * S))
M['cnWhite'] = cavity(material('cnWhite', '#f3efe7', 0.6, vary='#e8e2d6', vary_scale=1.0 / (2.0 * S)), 0.02, 0.6)
M['cnDome'] = banded(material('cnDome', '#3d8fd2', 0.22, vary='#5aa6de', vary_scale=1.0 / (2.0 * S)), 'Z', 0.628 / (0.5 * S), strength=0.15)
M['cnRib'] = material('cnRib', '#f5f7f8', 0.3)
M['cnTile'] = material('cnTile', '#b36540', 0.85, vary='#9c5535', vary_scale=1.0 / (1.5 * S), bump=0.4, bump_scale=1.0 / (0.12 * S))
M['cnGlass'] = material('cnGlass', '#2f3d4c', 0.3)
M['cnDark'] = material('cnDark', '#2a2420', 0.9)
M['cnDoor'] = material('cnDoor', '#4b3121', 0.7, vary='#3d281b', vary_scale=1.0 / (0.3 * S))
M['cnPave'] = rubble('cnPave', '#d2c9bb', '#b2a898', 1.2, 0.8, S, vary='#c5bbac')
M['cnStep'] = material('cnStep', '#cfc5b6', 0.8, vary='#c2b8a8', vary_scale=1.0 / (1.0 * S))
M['cnIron'] = material('cnIron', '#2c2c2a', 0.5, metallic=0.6)
M['cnLamp'] = material('cnLamp', '#f1e8c8', 0.4)

# ------------------------------------------------------------------ the square
slab('square', M['cnPave'], [PL.xy(80.0 * math.cos(2 * math.pi * k / 96), 80.0 * math.sin(2 * math.pi * k / 96)) for k in range(96)], G - 0.004, G + 0.03 * S,
     margin=0.006)
for k, (u0, z1) in enumerate(((-4.0, 0.4), (-2.7, 0.8), (-1.35, 1.2))):
    K.solid('step', rect(u0, 0.5, -23.0 + k, 23.0 - k), -0.1, z1)
FL = 1.2                                                              # the church's floor, up the steps


# ------------------------------------------------------------------ helpers
def gable_u(role, u0, u1, v0, v1, z0, rise, courses, over=0.4):
    """A tiled roof with its ridge along the axis."""
    bm = K.bm(role)
    prof = coursed_profile(v0 - over, v1 + over, z0 - 0.1, 0.5 * (v0 + v1), z0 + rise, courses, lip=0.09)
    add_prism(bm, [bm.verts.new(PL.p(*P2(u0, b), z)) for b, z in prof], [bm.verts.new(PL.p(*P2(u1, b), z)) for b, z in prof])


def gable_v(role, u0, u1, v0, v1, z0, rise, courses, over=0.4):
    """A tiled roof with its ridge across the axis."""
    bm = K.bm(role)
    prof = coursed_profile(u0 - over, u1 + over, z0 - 0.1, 0.5 * (u0 + u1), z0 + rise, courses, lip=0.09)
    add_prism(bm, [bm.verts.new(PL.p(*P2(a, v0), z)) for a, z in prof], [bm.verts.new(PL.p(*P2(a, v1), z)) for a, z in prof])


def prism_u(role, u0, u1, prof):
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(*P2(u0, b), z)) for b, z in prof], [bm.verts.new(PL.p(*P2(u1, b), z)) for b, z in prof])


def prism_v(role, v0, v1, prof):
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(*P2(a, v0), z)) for a, z in prof], [bm.verts.new(PL.p(*P2(a, v1), z)) for a, z in prof])


def block(role, u0, u1, v0, v1, z0, z1):
    K.solid(role, rect(u0, u1, v0, v1), z0, z1)


def arch_window(u, v, nu, nv, z, w, h, frame='trim', hood=True):
    nx, ny = N2(nu, nv)
    x, y = P2(u, v)
    K.window(x, y, z, w, h, nx, ny, shape='round', frame=frame, glass='glass', sill=True, bars=False, depth=0.4)
    if hood:
        K.relief(frame, x, y, nx, ny, -0.1, 0.4, [(u_, z - 0.3 + z_) for u_, z_ in Kit.arch_band(w + 1.4, h + 1.0, w + 0.7, h + 0.62, 'round')])


def wall_bays(u0, u1, v, nv, n, z0, z1, win_z, win_w, win_h):
    """A wall along the axis in n bays: pilasters between them, a round-arched window in each."""
    nx, ny = N2(0.0, nv)
    a, b = (P2(u1, v), P2(u0, v)) if nv > 0 else (P2(u0, v), P2(u1, v))
    K.pilasters(*a, *b, n, z0, z1, w=1.0, out=0.35, role='trim')
    for k in range(n):
        u = u0 + (u1 - u0) * (k + 0.5) / n
        arch_window(u, v, 0.0, nv, win_z, win_w, win_h)


# ------------------------------------------------------------------ the front: two towers cut short, the gabled middle
FRONT_N = N2(-1.0, 0.0)
for sv in (-1.0, 1.0):
    v0, v1 = sorted((sv * 13.0, sv * 22.0))
    block('brick', 0.0, 10.0, v0, v1, -0.2, 40.0)
    out = rect(0.0, 10.0, v0, v1)
    K.plinth('trim', out, h=FL + 1.0, out=0.35)
    for z in (13.0, 23.0, 31.0):
        K.string_course('trim', out, z, out=0.3, h=0.5)
    K.cornice('trim', out, 40.0, out=0.8, h=1.2)
    K.parapet(rect(0.2, 9.8, v0 + 0.2, v1 - 0.2), 40.0, closed=True, h=1.2, spacing=0.7, role='white')
    for cu, cv in ((0.4, v0 + 0.4), (9.6, v0 + 0.4), (9.6, v1 - 0.4), (0.4, v1 - 0.4)):
        K.spire(*P2(cu, cv), 40.0, 0.55, 2.4, M['cnWhite'], sides=4, finial='ball', finial_mat=M['cnWhite'], name=f'obelisk{sv:+.0f}{cu:.0f}{cv:.0f}')
    vm = 0.5 * (v0 + v1)
    # the front face of each tower: the side portal, a window, the belfry's paired openings
    K.portal(*P2(0.0, vm), FL, 2.6, 5.2, *FRONT_N, orders=3, shape='round', frame='trim', inner='marble', door='door', step=0.35)
    arch_window(0.0, vm, -1.0, 0.0, 15.0, 1.7, 4.2)
    for dv in (-1.4, 1.4):
        arch_window(0.0, vm + dv, -1.0, 0.0, 32.5, 1.3, 5.2)
    # the outer face (only the west tower's shows)
    if sv > 0:
        nx, ny = N2(0.0, 1.0)
        for du in (-1.4, 1.4):
            arch_window(5.0 + du, v1, 0.0, 1.0, 32.5, 1.3, 5.2)
        arch_window(5.0, v1, 0.0, 1.0, 15.0, 1.7, 4.2)
        arch_window(5.0, v1, 0.0, 1.0, 5.0, 1.5, 3.4)
    # pilasters at the corners of every stage
    for a, b in ((P2(0.0, v1), P2(0.0, v0)), (P2(10.0, v1), P2(0.0, v1))):
        K.pilasters(*a, *b, 1, FL + 1.0, 39.0, w=1.1, out=0.3, role='trim', capitals=False)

block('brick', 0.0, 10.0, -13.0, 13.0, -0.2, 28.0)
K.plinth('trim', rect(0.0, 10.0, -13.0, 13.0), h=FL + 1.0, out=0.35)
K.cornice('trim', rect(0.0, 10.0, -13.0, 13.0), 28.0, out=0.7, h=1.0)
prism_u('brick', 0.0, 1.8, [(-13.0, 27.9), (13.0, 27.9), (0.0, 36.5)])                 # the gable
prism_u('trim', -0.3, 2.0, [(-13.6, 27.7), (-12.8, 27.7), (0.0, 36.0), (0.0, 37.2)])                 # its copings
prism_u('trim', -0.3, 2.0, [(0.0, 37.2), (0.0, 36.0), (12.8, 27.7), (13.6, 27.7)])
K.spire(*P2(0.6, 0.0), 37.0, 0.35, 0.6, M['cnTrim'], sides=6, finial='cross', finial_mat=M['gold'], name='gableCross')
K.portal(*P2(0.0, 0.0), FL, 4.4, 7.6, *FRONT_N, orders=4, shape='round', frame='trim', inner='marble', door='door', step=0.45)
K.rose(*P2(-0.1, 0.0), 19.5, 4.2, *FRONT_N, M['cnTrim'], M['cnGlass'], spokes=16, name='rose')
for dv in (-7.5, 7.5):
    arch_window(0.0, dv, -1.0, 0.0, 9.0, 2.0, 5.0)
    K.portal(*P2(0.0, dv), FL, 1.6, 3.6, *FRONT_N, orders=2, shape='round', frame='trim', inner='marble', door='door', step=0.3)
K.row('trim', *P2(0.0, 12.0), *P2(0.0, -12.0), 11, 25.0, 1.4, 2.2, shape='round', depth=0.35)
K.string_course('trim', rect(0.0, 10.0, -13.0, 13.0), 13.5, out=0.3, h=0.45)
K.pilasters(*P2(0.0, 13.0), *P2(0.0, -13.0), 4, FL + 1.0, 13.3, w=1.0, out=0.35, role='marble')

# ------------------------------------------------------------------ the nave and aisles
NB = 7
block('brick', 10.0, 62.0, -9.0, 9.0, -0.2, 26.0)
gable_u('tile', 9.5, 62.0, -9.0, 9.0, 26.0, 7.0, 7)
K.cornice('trim', rect(10.0, 62.0, -9.0, 9.0), 26.0, out=0.6, h=0.9)
for sv in (-1.0, 1.0):
    va, vb = sorted((sv * 9.0, sv * 19.0))
    block('brick', 10.0, 62.0, va, vb, -0.2, 15.0)
    K.cornice('trim', rect(10.0, 62.0, va, vb), 15.0, out=0.5, h=0.8)
    K.plinth('trim', rect(10.0, 62.0, va, vb), h=FL + 0.8, out=0.3)
    prism_u('tile', 10.0, 62.0, [(sv * 8.6, 18.7), (sv * 19.6, 14.85), (sv * 19.6, 15.25), (sv * 8.6, 19.1)])
wall_bays(10.0, 62.0, 19.0, 1.0, NB, FL + 0.8, 14.0, 5.5, 2.4, 5.6)
wall_bays(10.0, 62.0, 9.0, 1.0, NB, 19.2, 25.0, 20.0, 1.8, 3.6)

# ------------------------------------------------------------------ the transepts
block('brick', 62.0, 80.0, -22.0, 22.0, -0.2, 26.0)
K.plinth('trim', rect(62.0, 80.0, -22.0, 22.0), h=FL + 0.8, out=0.3)
K.cornice('trim', rect(62.0, 80.0, -22.0, 22.0), 26.0, out=0.6, h=0.9)
gable_v('tile', 62.0, 80.0, -22.1, 22.1, 26.0, 7.0, 7)
for sv in (-1.0, 1.0):
    va, vb = sorted((sv * 21.9, sv * 22.7))
    prism_v('brick', va, vb, [(61.8, 25.4), (80.2, 25.4), (71.0, 33.6)])                # the gable ends, standing proud of the roof
    for cop in ([(61.4, 25.6), (62.2, 25.6), (71.0, 33.4), (71.0, 34.4)], [(71.0, 34.4), (71.0, 33.4), (79.8, 25.6), (80.6, 25.6)]):
        prism_v('trim', *sorted((sv * 21.8, sv * 23.0)), cop)
gn = 1.0
for sv in (-1.0, 1.0):                                                # the two smaller domes, over the transepts' arms
    K.dome(*P2(71.0, sv * 16.3), 29.0, 4.5, 5.2, M['cnDome'], ribs=12, rib_mat=M['cnRib'], drum=6.8, drum_mat=M['cnWhite'], cornice_mat=M['cnWhite'],
           drum_windows=8, frame='white', glass='glass', lantern_mat=M['cnWhite'], finial='cross', finial_mat=M['gold'], name=f'smallDome{sv:+.0f}')
K.rose(*P2(71.0, 22.0), 17.5, 3.2, *N2(0.0, gn), M['cnTrim'], M['cnGlass'], spokes=12, name='roseW')
K.portal(*P2(71.0, 22.0), FL, 3.0, 5.8, *N2(0.0, gn), orders=3, shape='round', frame='trim', inner='marble', door='door', step=0.35)
for du in (-5.5, 5.5):
    arch_window(71.0 + du, 22.0, 0.0, 1.0, 8.0, 2.0, 5.0)
K.pilasters(*P2(80.0, 22.0), *P2(62.0, 22.0), 2, FL + 0.8, 25.2, w=1.1, out=0.35, role='trim')
arch_window(62.0, 20.6, -1.0, 0.0, 17.0, 1.4, 4.0)                    # the transept's front face, beside the aisle

# ------------------------------------------------------------------ the crossing and the great dome
block('brick', 61.5, 80.5, -9.5, 9.5, 25.0, 34.0)
K.cornice('trim', rect(61.5, 80.5, -9.5, 9.5), 34.0, out=0.6, h=0.9)
K.parapet(rect(61.8, 80.2, -9.2, 9.2), 34.0, closed=True, h=1.1, spacing=0.7, role='white')
for su, sv in ((61.5, -9.5), (80.5, -9.5), (80.5, 9.5), (61.5, 9.5)):
    K.spire(*P2(su, sv), 34.0, 0.6, 2.6, M['cnWhite'], sides=4, finial='ball', finial_mat=M['cnWhite'], name=f'cornerOb{su:.0f}{sv:.0f}')
K.dome(*P2(71.0, 0.0), 34.0, 9.2, 10.5, M['cnDome'], ribs=16, rib_mat=M['cnRib'], drum=9.0, drum_mat=M['cnWhite'], cornice_mat=M['cnWhite'],
       drum_windows=12, frame='white', glass='glass', lantern_mat=M['cnWhite'], finial='cross', finial_mat=M['gold'], name='bigDome')

# ------------------------------------------------------------------ the choir, its chapels with their domes, the apse
block('brick', 80.0, 96.0, -10.0, 10.0, -0.2, 24.0)
gable_u('tile', 80.0, 96.2, -10.0, 10.0, 24.0, 6.5, 6)
K.cornice('trim', rect(80.0, 96.0, -10.0, 10.0), 24.0, out=0.6, h=0.9)
for sv in (-1.0, 1.0):
    va, vb = sorted((sv * 10.0, sv * 20.0))
    block('brick', 80.0, 96.0, va, vb, -0.2, 18.0)
    K.plinth('trim', rect(80.0, 96.0, va, vb), h=FL + 0.8, out=0.3)
    K.cornice('trim', rect(80.0, 96.0, va, vb), 18.0, out=0.6, h=0.9)
    K.parapet(rect(80.3, 95.7, va + 0.3, vb - 0.3), 18.0, closed=True, h=1.0, spacing=0.7, role='white')
wall_bays(80.0, 96.0, 20.0, 1.0, 2, FL + 0.8, 17.0, 6.0, 2.2, 5.4)
APSE = [P2(96.0 + 10.0 * math.cos(a), 10.0 * math.sin(a)) for a in [math.pi * (k / 16 - 0.5) for k in range(17)]]
K.solid('brick', APSE, -0.2, 24.0)
K.band('trim', APSE, 23.1, 24.0, 0.5)
K.band('trim', APSE, -0.2, FL + 0.8, 0.3)
RIM = [P2(96.0 + 10.6 * math.cos(a), 10.6 * math.sin(a)) for a in [math.pi * (k / 16 - 0.5) for k in range(17)]]
K.polygon_roof('tile', RIM, (*P2(96.0, 0.0), 30.4), 23.9)
for k in range(1, 8):
    a = math.pi * (k / 8 - 0.5)
    x, y = P2(96.0 + 10.0 * math.cos(a), 10.0 * math.sin(a))
    nx, ny = N2(math.cos(a), math.sin(a))
    if k % 2:
        K.window(x, y, 7.0, 1.9, 5.0, nx, ny, shape='round', frame='trim', glass='glass', sill=True, bars=False, depth=0.4)
    else:
        K.relief('trim', x, y, nx, ny, -0.2, 0.35, [(-0.5, FL + 0.8), (0.5, FL + 0.8), (0.5, 23.2), (-0.5, 23.2)])

# ------------------------------------------------------------------ trees in groups at the square's corners
CHURCH = [(-4.5, 10.5, -24.5, 24.5), (10.0, 62.0, -19.8, 19.8), (62.0, 80.0, -23.5, 23.5), (80.0, 96.5, -20.8, 20.8), (96.0, 107.0, -11.0, 11.0)]


def near_church(x, y, g):
    u, v = plan(x / S, y / S)
    return any(a - g < u < b + g and c - g < v < d + g for a, b, c, d in CHURCH)


GROVES = [(98.0, 33.0, 8.5), (98.0, -33.0, 8.5), (20.0, 38.0, 6.5), (20.0, -38.0, 6.5), (55.0, 40.0, 6.0)]
for k, (gu, gv, gr) in enumerate(GROVES):
    gx, gy = P2(gu, gv)
    wood(None, (gx * S, gy * S, gr * S), kind='broadleaf', size=0.05, density=1.1, cap=14, seed=1885 + k, gaps=0.15,
         avoid=lambda x, y, r: near_church(x, y, 3.0 + r / S))

# ------------------------------------------------------------------ lamps, people
for k in range(5):
    v = -16.0 + 8.0 * k
    K.lamp(*P2(-6.5, v), h=4.2, role='iron')
for u in (25.0, 45.0):
    for sv in (-1.0, 1.0):
        K.lamp(*P2(u, sv * 27.0), h=4.2, role='iron')
SPOTS = []
for _ in range(5000):
    if len(SPOTS) >= 46:
        break
    u, v = rng.uniform(-30.0, 110.0), rng.uniform(-45.0, 45.0)
    x, y = P2(u, v)
    if math.hypot(x, y) > PL.reach - 3.0 or near_church(x * S, y * S, 1.6) or (u < 0.5 and abs(v) < 23.5 and u > -4.5):
        continue
    if rng.random() < (0.85 if u < 15.0 else 0.35) and all(math.hypot(x - p, y - q) > 2.2 for p, q in SPOTS):
        SPOTS.append((x, y))
K.people(SPOTS, PL.people_scale(1.5), seed=1885)

K.build({'brick': M['cnBrick'], 'trim': M['cnTrim'], 'marble': M['cnMarble'], 'white': M['cnWhite'], 'tile': M['cnTile'], 'glass': M['cnGlass'],
         'dark': M['cnDark'], 'door': M['cnDoor'], 'step': M['cnStep'], 'iron': M['cnIron'], 'lampGlass': M['cnLamp']})
render('cuenca-new-cathedral')
