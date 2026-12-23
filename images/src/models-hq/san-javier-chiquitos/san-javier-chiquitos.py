# The mission church of San Javier (the Jesuit Missions of the Chiquitos, Bolivia) in the high-quality look
# (hq.py, parts.py), laid out in metres along its axis (u from the front back, v across; the camera sees
# the front and the west gallery), its length drawn a little short to fit. Martin Schmid's church of the
# 1750s: the great roof of clay tiles in courses, running far out over the open porch in front and the
# galleries down both sides on carved wooden columns with their brackets; under it the adobe walls,
# washed cream and painted in brown with pilasters, panels and scrolls, the front with its carved arched
# doorway, side doors, windows in painted frames and the round window in its gable. Beside it the bell
# tower: an adobe stage painted to match, the open wooden belfry with its rail and bells, a tiled hipped
# roof and cross. In front the mission square: lawn, red-earth paths, the tall cross on its steps, motacú
# palms; trees grouped behind, people about.
# Run: blender -b --factory-startup -P san-javier-chiquitos.py -- san-javier-chiquitos-1024.png 1024 san-javier-chiquitos.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood

setup()
rng = random.Random(1752)
PL = Plan(1.494 / 35.0)
S = PL.S
K = Kit(PL)

AL = math.radians(14.0)
AX, AY = math.sin(AL), math.cos(AL)
PX, PY = -math.cos(AL), math.sin(AL)                                  # +v the west side the camera sees
U0 = 17.0


def P2(u, v):
    return ((u - U0) * AX + v * PX, (u - U0) * AY + v * PY)


def N2(nu, nv):
    return (nu * AX + nv * PX, nu * AY + nv * PY)


def plan(x, y):
    return x * AX + y * AY + U0, x * PX + y * PY


def rect(u0, u1, v0, v1):
    return [P2(u0, v0), P2(u1, v0), P2(u1, v1), P2(u0, v1)]


# ------------------------------------------------------------------ materials
M['sjAdobe'] = cavity(material('sjAdobe', '#e8d3a8', 0.9, vary='#dcc497', vary_scale=1.0 / (2.0 * S), bump=0.25, bump_scale=1.0 / (0.08 * S)), 0.03, 0.55)
M['sjPaint'] = material('sjPaint', '#7b4c2b', 0.8, vary='#6c4226', vary_scale=1.0 / (0.6 * S))
M['sjOchre'] = material('sjOchre', '#c99a52', 0.85, vary='#bb8c47', vary_scale=1.0 / (0.6 * S))
M['sjTile'] = material('sjTile', '#b5623d', 0.85, vary='#9e5333', vary_scale=1.0 / (1.2 * S), bump=0.4, bump_scale=1.0 / (0.1 * S))
M['sjWood'] = material('sjWood', '#6d4a2e', 0.8, vary='#5c3e26', vary_scale=1.0 / (0.4 * S))
M['sjDoor'] = boarded(material('sjDoor', '#5b3a22', 0.75), 0.3 * S, strength=0.3, gap=0.3)
M['sjDark'] = material('sjDark', '#2b221b', 0.95)
M['sjGlass'] = material('sjGlass', '#3a3a36', 0.4)
M['sjBronze'] = material('sjBronze', '#8a6a3a', 0.4, metallic=0.7)
M['sjPath'] = material('sjPath', '#b98a5e', 0.95, vary='#aa7c52', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.05 * S))
M['sjStep'] = material('sjStep', '#c9b79c', 0.85)
M['sjPalm'] = material('sjPalm', '#4b7e37', 0.75, vary='#3e6d2e', vary_scale=14, bump=0.3, bump_scale=120)

# ------------------------------------------------------------------ the plan
L0, L1 = 0.0, 40.0                                                    # the church's walls
WV = 9.0                                                              # the nave's half-width
GV = 14.2                                                             # the galleries' column line
EAVE, RIDGE = 4.4, 14.0
FRONT = -5.6                                                          # the porch roof's front edge
WALL_H = EAVE + (RIDGE - EAVE) * (GV + 0.8 - WV) / (GV + 0.8) - 0.15


def roof_z(v):
    return EAVE + (RIDGE - EAVE) * (1.0 - abs(v) / (GV + 0.8))


# ------------------------------------------------------------------ the ground: paths of red earth across the lawn
PATHS = [[(-40.0, 0.0), (FRONT - 1.0, 0.0)], [(-14.0, -30.0), (-14.0, 30.0)], [(FRONT - 1.0, -21.0), (FRONT - 1.0, 21.0)]]
for k, line in enumerate(PATHS):
    (ua, va), (ub, vb) = line
    w = 1.6
    if ua == ub:
        poly = rect(ua - w, ua + w, va, vb)
    else:
        poly = rect(ua, ub, va - w, va + w)
    slab(f'path{k}', M['sjPath'], [PL.xy(*p) for p in poly], G - 0.004 + 0.001 * k, G + (0.03 + 0.004 * k) * S, margin=0.006)
slab('porchFloor', M['sjStep'], [PL.xy(*p) for p in rect(FRONT, L0 + 0.2, -GV - 0.4, GV + 0.4)], G - 0.002, G + 0.25 * S, margin=0.02)
for sv in (-1.0, 1.0):
    va, vb = sorted((sv * (WV - 0.2), sv * (GV + 0.4)))
    slab(f'gallery{sv:+.0f}', M['sjStep'], [PL.xy(*p) for p in rect(L0 + 0.2, L1 + 1.0, va, vb)], G - 0.002, G + 0.24 * S, margin=0.02)


# ------------------------------------------------------------------ helpers
def slope(role, u0, u1, v_eave, v_ridge, thick=0.35, courses=9):
    """One slope of the great roof, from its eave to the ridge, laid in courses of tiles (each course's
    lower edge standing proud), with the roof's thickness under it."""
    bm = K.bm(role)
    prof = []
    for i in range(courses):
        t0, t1 = i / courses, (i + 1) / courses
        va, vb = v_eave + (v_ridge - v_eave) * t0, v_eave + (v_ridge - v_eave) * t1
        prof += [(va, roof_z(va) + 0.12), (vb, roof_z(vb))]
    prof += [(v_ridge, roof_z(v_ridge) - thick), (v_eave, roof_z(v_eave) - thick)]
    add_prism(bm, [bm.verts.new(PL.p(*P2(u0, v), z)) for v, z in prof], [bm.verts.new(PL.p(*P2(u1, v), z)) for v, z in prof])


def column(u, v, h, name):
    """A carved wooden column: its base, a turned shaft ringed with carving, a bracket under the beam."""
    x, y = P2(u, v)
    prof = [(0.38, 0.0), (0.38, 0.35), (0.26, 0.45)]
    for k in range(6):
        z = 0.6 + (h - 1.4) * k / 6
        prof += [(0.24, z), (0.3, z + 0.12), (0.24, z + 0.24)]
    prof += [(0.24, h - 0.7), (0.34, h - 0.55), (0.34, h - 0.4), (0.0, h - 0.4)]
    lathe(name, M['sjWood'], [(r * S, z * S) for r, z in prof], PL.p(x, y, 0.2), segs=10)
    K.box('wood', x - 0.32, y - 0.32, x + 0.32, y + 0.32, h - 0.45, h - 0.1)


def painted_panel(u, v, nu, nv, z0, z1, w, role='paint'):
    """A painted frame on the wall: a brown border round a cream field, a scroll at its head."""
    x, y = P2(u, v)
    nx, ny = N2(nu, nv)
    hw = w / 2
    for prof in ([(-hw, z0), (hw, z0), (hw, z0 + 0.18), (-hw, z0 + 0.18)], [(-hw, z1 - 0.18), (hw, z1 - 0.18), (hw, z1), (-hw, z1)],
                 [(-hw, z0), (-hw + 0.18, z0), (-hw + 0.18, z1), (-hw, z1)], [(hw - 0.18, z0), (hw, z0), (hw, z1), (hw - 0.18, z1)]):
        K.relief(role, x, y, nx, ny, -0.05, 0.04, prof)
    K.relief('ochre', x, y, nx, ny, -0.05, 0.03, [(-hw * 0.55, z1 + 0.15), (hw * 0.55, z1 + 0.15), (0.0, z1 + 0.15 + hw * 0.7)])


# ------------------------------------------------------------------ the church: walls, galleries, the great roof
K.solid('adobe', rect(L0, L1, -WV, WV), -0.2, WALL_H)
K.band('paint', rect(L0, L1, -WV, WV), -0.2, 0.7, 0.06)
K.band('paint', rect(L0, L1, -WV, WV), WALL_H - 0.7, WALL_H - 0.4, 0.05)
# the front's gable wall up under the roof
bm = K.bm('adobe')
gprof = [(-WV, WALL_H - 0.1), (WV, WALL_H - 0.1), (WV, roof_z(WV) - 0.3), (0.0, RIDGE - 0.4), (-WV, roof_z(WV) - 0.3)]
add_prism(bm, [bm.verts.new(PL.p(*P2(L0 - 0.01, v), z)) for v, z in gprof], [bm.verts.new(PL.p(*P2(L0 + 0.6, v), z)) for v, z in gprof])
for sv in (-1.0, 1.0):
    slope('tile', FRONT, L1 + 1.6, sv * (GV + 0.8), 0.0)
K.prism_x('tile', 0.0, 0.0, [])  if False else None
# the ridge
bmr = K.bm('tile')
add_prism(bmr, [bmr.verts.new(PL.p(*P2(FRONT, v), z)) for v, z in ((-0.35, RIDGE - 0.1), (0.35, RIDGE - 0.1), (0.0, RIDGE + 0.35))],
          [bmr.verts.new(PL.p(*P2(L1 + 1.6, v), z)) for v, z in ((-0.35, RIDGE - 0.1), (0.35, RIDGE - 0.1), (0.0, RIDGE + 0.35))])
# the barge boards along the front gable of the porch roof
for sv in (-1.0, 1.0):
    K.side_prism('wood', *P2(FRONT, sv * 0.5 * (GV + 0.8)), *N2(-1.0, 0.0), GV + 0.8, [(-0.1, 0.0), (0.3, 0.0), (0.3, 0.1), (-0.1, 0.1)])
    beam_pts = [(FRONT - 0.05, sv * (GV + 0.8)), (FRONT - 0.05, 0.0)]
    bm2 = K.bm('wood')
    prof = [(v, roof_z(v) - 0.35) for v in (sv * (GV + 0.8), 0.0)]
    add_prism(bm2, [bm2.verts.new(PL.p(*P2(FRONT - 0.25, v), z)) for v, z in prof + [(0.0, RIDGE + 0.2), (sv * (GV + 0.8), EAVE + 0.2)]],
              [bm2.verts.new(PL.p(*P2(FRONT + 0.05, v), z)) for v, z in prof + [(0.0, RIDGE + 0.2), (sv * (GV + 0.8), EAVE + 0.2)]])
# the porch's beam and columns across the front, the galleries' columns down the sides
NCOL = 0
for k in range(7):
    v = -12.0 + 4.0 * k
    column(FRONT + 0.6, v, roof_z(v) - 0.4 if abs(v) > 6.0 else EAVE + 1.2, f'colF{k}')
K.solid('wood', rect(FRONT + 0.3, FRONT + 0.9, -GV, GV), EAVE + 0.8, EAVE + 1.2)
for sv in (-1.0, 1.0):
    for k in range(12):
        u = L0 + 1.0 + k * 3.5
        column(u, sv * GV, EAVE - 0.1, f'colS{sv:+.0f}{k}')
    K.solid('wood', rect(FRONT + 0.3, L1 + 1.2, *sorted((sv * (GV - 0.3), sv * (GV + 0.3)))), EAVE - 0.5, EAVE - 0.1)

# ------------------------------------------------------------------ the front: the carved doorway, side doors, windows, painting, the round window
FN = N2(-1.0, 0.0)
x, y = P2(L0, 0.0)
K.portal(x, y, 0.25, 2.6, 4.6, *FN, orders=3, shape='round', frame='wood', inner='ochre', door='door', step=0.35)
K.relief('paint', x, y, *FN, -0.05, 0.06, [(-3.2, 6.0), (3.2, 6.0), (3.2, 6.35), (-3.2, 6.35)])
for dv in (-5.6, 5.6):
    x, y = P2(L0, dv)
    K.opening('wood', x, y, 0.25, 1.9, 3.2, *FN, 'round', 0.3)
    K.opening('door', x, y, 0.25, 1.4, 2.9, *FN, 'round', 0.42)
    K.window(x, y, 4.6, 1.0, 1.3, *FN, shape='round', frame='wood', glass='glass', sill=False, bars=False, depth=0.3)
for dv in (-8.2, -3.6, 3.6, 8.2):                                       # brown pilasters painted between the bays
    x, y = P2(L0, dv)
    K.relief('paint', x, y, *FN, -0.05, 0.05, [(-0.35, 0.7), (0.35, 0.7), (0.35, WALL_H - 0.4), (-0.35, WALL_H - 0.4)])
    K.relief('ochre', x, y, *FN, -0.05, 0.07, [(-0.55, WALL_H - 0.9), (0.55, WALL_H - 0.9), (0.55, WALL_H - 0.55), (-0.55, WALL_H - 0.55)])
x, y = P2(L0, 0.0)
K.rose(x, y, 9.8, 1.2, *FN, M['sjWood'], M['sjGlass'], spokes=8, name='oculus')
for k in range(5):                                                    # painted scrolls fanning round the round window
    a = math.radians(200.0 + 35.0 * k)
    K.relief('paint', x, y, *FN, -0.05, 0.04, [(2.0 * math.cos(a) - 0.25, 9.8 + 2.0 * math.sin(a) - 0.25), (2.0 * math.cos(a) + 0.25, 9.8 + 2.0 * math.sin(a) - 0.25),
                                              (2.6 * math.cos(a) + 0.15, 9.8 + 2.6 * math.sin(a) + 0.15), (2.6 * math.cos(a) - 0.15, 9.8 + 2.6 * math.sin(a) + 0.15)])
for dv in (-5.0, 5.0):
    painted_panel(L0, dv, -1.0, 0.0, 8.0, 10.6, 1.8)
# the west side under its gallery: doors and windows in painted frames
SN_ = N2(0.0, 1.0)
for k in range(5):
    u = L0 + 4.0 + 8.0 * k
    x, y = P2(u, WV)
    if k in (1, 3):
        K.opening('wood', x, y, 0.25, 1.9, 3.1, *SN_, 'round', 0.3)
        K.opening('door', x, y, 0.25, 1.4, 2.8, *SN_, 'round', 0.42)
    else:
        K.window(x, y, 2.2, 1.2, 1.8, *SN_, shape='round', frame='wood', glass='glass', sill=True, bars=True, depth=0.3)
    painted_panel(u + 4.0, WV, 0.0, 1.0, 1.2, 4.6, 1.6)

# ------------------------------------------------------------------ the bell tower beside it
TU, TV = 6.0, -21.0
K.solid('adobe', rect(TU - 3.0, TU + 3.0, TV - 3.0, TV + 3.0), -0.2, 8.0)
K.band('paint', rect(TU - 3.0, TU + 3.0, TV - 3.0, TV + 3.0), -0.2, 0.7, 0.06)
K.band('paint', rect(TU - 3.0, TU + 3.0, TV - 3.0, TV + 3.0), 7.6, 8.1, 0.15)
for nu, nv, pu, pv in ((-1.0, 0.0, TU - 3.0, TV), (0.0, 1.0, TU, TV + 3.0)):
    painted_panel(pu, pv, nu, nv, 1.4, 6.6, 3.4)
x, y = P2(TU - 3.0, TV)
K.opening('door', x, y, 0.0, 1.2, 2.4, *N2(-1.0, 0.0), 'round', 0.3)
K.solid('wood', rect(TU - 3.3, TU + 3.3, TV - 3.3, TV + 3.3), 8.0, 8.4)                     # the belfry's floor
for cu, cv in ((-2.9, -2.9), (2.9, -2.9), (2.9, 2.9), (-2.9, 2.9), (-2.9, 0.0), (2.9, 0.0), (0.0, -2.9), (0.0, 2.9)):
    x, y = P2(TU + cu, TV + cv)
    K.box('wood', x - 0.22, y - 0.22, x + 0.22, y + 0.22, 8.4, 12.6)
K.parapet(rect(TU - 3.0, TU + 3.0, TV - 3.0, TV + 3.0), 8.4, closed=True, h=1.0, spacing=0.5, role='wood')
K.solid('wood', rect(TU - 3.2, TU + 3.2, TV - 3.2, TV + 3.2), 12.5, 12.9)
for k, (cu, cv) in enumerate(((-1.0, -1.0), (1.0, 1.0), (0.0, 0.0))):
    x, y = P2(TU + cu, TV + cv)
    lathe(f'bell{k}', M['sjBronze'], [(0.0, 0.0), (0.55 * S, 0.0), (0.5 * S, 0.2 * S), (0.36 * S, 0.7 * S), (0.3 * S, 1.0 * S), (0.0, 1.05 * S)], PL.p(x, y, 10.4),
          segs=14, smooth=True)
    K.box('wood', x - 0.06, y - 0.06, x + 0.06, y + 0.06, 11.4, 12.5)
K.hip('tile', *P2(TU - 3.0, TV - 3.0), *P2(TU + 3.0, TV + 3.0), 12.85, 3.6, over=0.9) if False else None
bmh = K.bm('tile')
eaves = rect(TU - 4.0, TU + 4.0, TV - 4.0, TV + 4.0)
add_prism(bmh, [bmh.verts.new(PL.p(*p, 12.8)) for p in eaves], [bmh.verts.new(PL.p(*P2(TU, TV), 16.6)) for _ in eaves])
K.spire(*P2(TU, TV), 16.4, 0.12, 0.4, M['sjWood'], sides=6, finial='cross', finial_mat=M['sjWood'], name='towerCross')
K.solid('adobe', rect(TU - 1.0, TU + 1.0, -WV - 0.1, TV + 2.9), -0.2, 3.2)                     # the wall joining it to the church

# ------------------------------------------------------------------ the square: the tall cross on its steps, motacú palms, trees behind, people
CU, CV = -14.0, 0.0
for k, (half, z1) in enumerate(((2.2, 0.35), (1.6, 0.7), (1.0, 1.05))):
    K.solid('step', rect(CU - half, CU + half, CV - half, CV + half), -0.1 + 0.01 * k, z1)
x, y = P2(CU, CV)
K.box('wood', x - 0.22, y - 0.22, x + 0.22, y + 0.22, 1.0, 9.0)
cx2, cy2 = N2(0.0, 1.0)
K.solid('wood', [(x + cx2 * 1.8 - 0.18 * cy2, y + cy2 * 1.8 + 0.18 * cx2), (x + cx2 * 1.8 + 0.18 * cy2, y + cy2 * 1.8 - 0.18 * cx2),
                 (x - cx2 * 1.8 + 0.18 * cy2, y - cy2 * 1.8 - 0.18 * cx2), (x - cx2 * 1.8 - 0.18 * cy2, y - cy2 * 1.8 + 0.18 * cx2)], 6.9, 7.3)
for k, (pu, pv) in enumerate(((-9.0, -18.5), (-15.0, -24.0), (-22.0, -17.0), (-9.0, 18.5), (-15.0, 24.5), (-22.0, 17.5), (-27.5, 7.0), (-27.0, -6.5))):
    x, y = P2(pu, pv)
    if math.hypot(x, y) < PL.reach - 4.0:
        K.palm(x, y, rng.uniform(8.0, 10.5), name=f'palm{k}')


def near_church(x, y, g):
    u, v = plan(x / S, y / S)
    return (FRONT - g < u < L1 + 2.0 + g and abs(v) < GV + 1.0 + g) or (TU - 4.5 - g < u < TU + 4.5 + g and TV - 4.5 - g < v < TV + 4.5 + g)


GROVES = [(46.0, 18.0, 6.0), (46.0, -14.0, 6.0), (30.0, -24.0, 4.5)]
GT = [(P2(gu, gv)[0] * S, P2(gu, gv)[1] * S, gr * S) for gu, gv, gr in GROVES]
wood(None, lambda x, y: max(1.0 - math.hypot(x - gx, y - gy) / gr for gx, gy, gr in GT), kind='broadleaf', size=0.09, density=1.0, cap=30, seed=1752, gaps=0.15,
     avoid=lambda x, y, r: near_church(x, y, 1.0 + r / S))
SPOTS = []
for _ in range(5000):
    if len(SPOTS) >= 26:
        break
    u, v = rng.uniform(-30.0, 44.0), rng.uniform(-30.0, 30.0)
    x, y = P2(u, v)
    if math.hypot(x, y) > PL.reach - 2.5 or near_church(x * S, y * S, 0.8) and not (FRONT + 1.2 < u < L0 - 0.8 and abs(v) < GV - 0.6):
        continue
    if abs(u - CU) < 3.0 and abs(v - CV) < 3.0 or any(math.hypot(x - p, y - q) < 2.2 for p, q, _z in SPOTS):
        continue
    if u > L0 + 2.0 and rng.random() < 0.7:
        continue
    SPOTS.append((x, y, 0.25 if FRONT < u < L0 else 0.0))
K.people(SPOTS, PL.people_scale(1.5), seed=1752)

K.build({'adobe': M['sjAdobe'], 'paint': M['sjPaint'], 'ochre': M['sjOchre'], 'tile': M['sjTile'], 'wood': M['sjWood'], 'door': M['sjDoor'], 'dark': M['sjDark'],
         'glass': M['sjGlass'], 'step': M['sjStep'], 'palm': M['sjPalm']})
render('san-javier-chiquitos')
