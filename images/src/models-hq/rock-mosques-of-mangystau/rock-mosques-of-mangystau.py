# The Rock Mosques of Mangystau (Beket-Ata, Kazakhstan), built to the HQ standard (hq.py, parts.py, scenery.py),
# seen from the corner over the desert floor: the chalk-white and pale limestone cliff of the Ustyurt plateau's
# edge (scenery.py's cliff, its beds all chalk tones so no stripes show, dying away before the rim) filling the
# tile; the underground mosque cut into it, its dressed front with dark arched doorways and openings over a
# stone terrace, and the small whitewashed domed entrance pavilion on the terrace; the stone stairs running
# down across the cliff face to it; on the plateau above, the old necropolis: carved stone kulpytas in groups,
# box tombs and a few small domed mausoleums; the sparse steppe and desert, dry grass in drifts and low saxaul
# scrub in groups, top and bottom; a few pilgrims.
# Run: blender -b --factory-startup -P rock-mosques-of-mangystau.py -- out.png 1024 out.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts, cliff, scenery_rock
from mathutils import Vector, noise as mnoise

setup(base=False)
rng = random.Random(2601)
R = 80.0
PL = Plan(1.494 / R)
S = PL.S                                                              # tile units to the metre
K = Kit(PL)

AV = math.atan2(0.73, 0.68)
VX, VY = math.cos(AV), math.sin(AV)                                   # away from the camera, into the plateau
UX, UY = VY, -VX                                                      # along the cliff, to the right on screen


def T(u, v):
    """A point on the tile (tile units) from u along the cliff and v back into the plateau."""
    return (u * UX + v * VX, u * UY + v * VY)


def m(p):
    """Tile units to the Kit's metres."""
    return (p[0] / S, p[1] / S)


# ------------------------------------------------------------------ materials
M['bkChalk'] = scenery_rock('bkChalk', '#e9e4d7', dark='#ddd7c7', scale=0.05, bump=0.5)
M['bkDressed'] = cavity(material('bkDressed', '#efebe1', 0.85, vary='#e6e1d4', vary_scale=1.0 / (1.2 * S)), 0.02, 0.6)
M['bkFlag'] = masonry('bkFlag', '#c7b28a', '#b09b74', scale=1.0 / (0.6 * S), vary='#bfaa82')         # warmer buff, so the stairs read on the chalk
M['bkStele'] = cavity(material('bkStele', '#ddd3bb', 0.85, vary='#d2c7ad', vary_scale=1.0 / (0.4 * S), bump=0.3, bump_scale=1.0 / (0.05 * S)), 0.03, 0.6)
M['bkSteleD'] = cavity(material('bkSteleD', '#cbbf9f', 0.88, vary='#c0b493', vary_scale=1.0 / (0.4 * S), bump=0.3, bump_scale=1.0 / (0.05 * S)), 0.03, 0.6)
M['bkCarve'] = material('bkCarve', '#a89a7a', 0.9)
M['bkWhite'] = cavity(material('bkWhite', '#f3f0e8', 0.8, vary='#ebe7dd', vary_scale=1.0 / (1.0 * S)), 0.02, 0.6)
M['bkDark'] = material('bkDark', '#26221e', 0.95)
M['bkDoor'] = boarded(material('bkDoor', '#5b4029', 0.75), 0.25 * S, strength=0.3, gap=0.3)

# ------------------------------------------------------------------ the land: the desert floor, the cliff of the plateau's edge across the tile, the plateau behind
land = Land(base=lambda x, y: 0.004 * mnoise.noise(Vector((x * 1.8, y * 1.8, 2.3))), grass=('#a48c62', '#ad966b'), earth='#a08960', cut='#9c855c')
CLIFF = [T(u, v) for u, v in ((-1.34, -0.16), (-0.68, -0.07), (0.0, -0.03), (0.68, -0.07), (1.34, -0.17))]
CH = 0.58                                                             # the cliff's height (tile units): some 31 m
cl = cliff(land, CLIFF, height=CH, seed=2603, colours=('#ece7da', '#e6e0d0', '#efebe2', '#e3dccb'), talus='#d9d1bd', fade=0.22, back=0.6)


def frame_k(u):
    return cl.frame(*T(u, 0.05))[0]


def face(k, zz):
    """The cliff's face at frame k and height zz above G (tile units), before its beds' relief: (x, y, nx, ny, ztop),
    n pointing into the cliff."""
    x, y, nx, ny = cl.F[k][:4]
    bk, wf = cl.bk[k], cl.wf[k]
    ztop = land.z_upto(cl, x + nx * bk, y + ny * bk) + cl.T[k]
    zin = land.z_upto(cl, x + nx * (bk - wf), y + ny * (bk - wf))
    zfoot = zin - 0.012
    t = min(1.0, max(0.0, (zz - zfoot) / (ztop - zfoot)))
    dd = bk - wf * (1.0 - t) ** 1.3
    return x + nx * dd, y + ny * dd, nx, ny, ztop


# ------------------------------------------------------------------ the underground mosque: its dressed front cut into the cliff, its doorways and openings, the terrace
KM = min(range(frame_k(-0.40), frame_k(-0.12)), key=lambda k: cl.th[k])       # where the talus is lowest
xm, ym, nx, ny, _zt = face(KM, 0.04)
tx, ty = cl.F[KM][4], cl.F[KM][5]
ox, oy = -nx, -ny                                                     # out of the cliff, towards the camera
PW, PH, TD = 14.0 * S, 10.0 * S, 7.0 * S                              # the front's width and height, the terrace's depth
OUT = cl.R + 0.008                                                    # in front of the boldest bed


def at(a, d, p=(xm, ym)):
    """A point a along the cliff and d out from it (tile units) about p."""
    return (p[0] + tx * a + ox * d, p[1] + ty * a + oy * d)


samples = [at(a, d) for a in (-PW / 2 - 3.5 * S, -PW / 4, 0.0, PW / 4, PW / 2 + 3.5 * S, PW / 2 + 5.5 * S) for d in (OUT, OUT + TD / 2, OUT + TD)]
ZT = max(land.z(*p) for p in samples) + 0.2 * S                      # the terrace's top, over the talus
ZLO = min(land.z(*p) for p in samples) - 0.6 * S
TA0, TA1 = -PW / 2 - 4.0 * S, PW / 2 + 6.0 * S
terrace = [at(TA0, OUT - 0.002), at(TA1, OUT - 0.002), at(TA1, OUT + TD), at(TA0, OUT + TD)]
K.solid('flag', [m(p) for p in terrace], ZLO / S, ZT / S)
K.turned_box('dressed', *m(at((TA0 + TA1) / 2, OUT + TD - 0.25 * S)), (TA1 - TA0) / S, 0.5, ZT / S, ZT / S + 0.7, math.atan2(ty, tx))   # its low parapet
_x, _y, _nx, _ny, ztopm = face(KM, ZT + PH)
back = max(cl.bk[k] - cl.wf[k] * (1.0 - min(1.0, (ZT + PH) / ztopm)) ** 1.3 for k in range(KM - 40, KM + 41)) + 0.012
d_back = (xm - cl.F[KM][0]) * nx + (ym - cl.F[KM][1]) * ny
front = [at(-PW / 2, OUT), at(PW / 2, OUT), at(PW / 2, -(back - d_back)), at(-PW / 2, -(back - d_back))]
K.solid('dressed', [m(p) for p in front], ZT / S - 0.3, (ZT + PH) / S)
K.solid('dressed', [m(at(-PW / 2 - 0.4 * S, OUT + 0.3 * S)), m(at(PW / 2 + 0.4 * S, OUT + 0.3 * S)), m(at(PW / 2 + 0.4 * S, OUT - 1.0 * S)),
                    m(at(-PW / 2 - 0.4 * S, OUT - 1.0 * S))], (ZT + PH) / S - 0.6, (ZT + PH) / S)              # the cornice ledge over it
fx, fy = m(at(0.0, OUT))
for a, z, w, h in ((0.0, 0.0, 3.2, 4.8), (-4.6, 0.0, 2.2, 3.4), (4.6, 0.0, 2.2, 3.4), (-4.6, 6.0, 1.2, 1.9), (0.0, 6.2, 1.5, 2.3), (4.6, 6.0, 1.2, 1.9)):
    K.window(fx + tx * a, fy + ty * a, ZT / S + z, w, h, ox, oy, shape='round', frame='dressedL', glass='dark', sill=False, bars=False, depth=0.4)
for a in (-2.4, 2.4):                                                 # carved pilasters between the doorways
    K.relief('dressedL', fx + tx * a, fy + ty * a, ox, oy, 0.0, 0.25, [(-0.3, ZT / S), (0.3, ZT / S), (0.3, (ZT + PH) / S - 0.6), (-0.3, (ZT + PH) / S - 0.6)])
land.occupy(*at(0.0, OUT + TD / 2), PW / 2 + 5.0 * S)

# the small domed entrance pavilion on the terrace's right
pa, pd = PW / 2 + 3.2 * S, OUT + 3.4 * S
cx, cy = m(at(pa, pd))
K.turned_box('white', cx, cy, 4.4, 4.4, ZT / S - 0.2, ZT / S + 3.8, math.atan2(ty, tx))
K.turned_box('white', cx, cy, 4.8, 4.8, ZT / S + 3.8, ZT / S + 4.2, math.atan2(ty, tx))
K.window(cx + ox * 2.2, cy + oy * 2.2, ZT / S, 1.5, 2.5, ox, oy, shape='round', frame='white', glass='dark', sill=False, bars=False, depth=0.3)
K.window(cx - tx * 2.2, cy - ty * 2.2, ZT / S + 1.2, 0.8, 1.2, -tx, -ty, shape='round', frame='white', glass='dark', sill=False, bars=False, depth=0.3)
K.dome(cx, cy, ZT / S + 4.2, 2.0, 2.3, M['bkWhite'], drum=0.7, drum_mat=M['bkWhite'], name='pavilionDome')
K.blob('white', cx, cy, ZT / S + 7.35, 0.25, 1.6)

# ------------------------------------------------------------------ the stone stairs down across the cliff face to the terrace, a low parapet on their outer edge
K1, K2 = frame_k(-0.95), frame_k(-0.33)
K2 = min(K2, KM - int((PW / 2 + 3.0 * S) / cl.ds))
z1 = face(K1, CH)[4] - 0.003
STEPS = max(12, int((z1 - ZT) / (0.32 * S)))
for i in range(STEPS + 1):
    f = i / STEPS
    k = int(round(K1 + (K2 - K1) * f))
    z = z1 + (ZT - z1) * f
    x, y, nx_, ny_, zt_ = face(k, z)
    z = min(z, zt_ - 0.002)
    tkx, tky = cl.F[k][4], cl.F[k][5]
    run = abs(K2 - K1) * cl.ds / STEPS
    o_in, o_out = -0.006, cl.R + 2.4 * S                              # into the rock behind; out in front of the boldest bed
    quad = [(x - nx_ * o_in + tkx * s_ * run * 0.55, y - ny_ * o_in + tky * s_ * run * 0.55) for s_ in (-1, 1)]
    quad += [(x - nx_ * o_out + tkx * s_ * run * 0.55, y - ny_ * o_out + tky * s_ * run * 0.55) for s_ in (1, -1)]
    K.solid('flag', [m(p) for p in quad], z / S - 1.4, z / S)
    wq = [(x - nx_ * (o_out - 0.35 * S) + tkx * s_ * run * 0.55, y - ny_ * (o_out - 0.35 * S) + tky * s_ * run * 0.55) for s_ in (-1, 1)]
    wq += [(x - nx_ * o_out + tkx * s_ * run * 0.55, y - ny_ * o_out + tky * s_ * run * 0.55) for s_ in (1, -1)]
    K.solid('flag', [m(p) for p in wq], z / S, z / S + 0.75)
    land.occupy(x - nx_ * o_out * 0.5, y - ny_ * o_out * 0.5, 0.03)
TOP = face(K1, CH)
for j in range(6):                                                    # flags leading from the stairs' head onto the plateau
    p = (TOP[0] + TOP[2] * (0.012 + 0.016 * j), TOP[1] + TOP[3] * (0.012 + 0.016 * j))
    K.turned_box('flag', *m(p), 2.4, 0.75, land.z(*p) / S - 0.5, land.z(*p) / S + 0.12, math.atan2(cl.F[K1][5], cl.F[K1][4]))

# ------------------------------------------------------------------ the necropolis on the plateau: kulpytas in groups, box tombs, small domed mausoleums
def on_plateau(p, margin=0.05, r=0.02):
    k, d, beyond = cl.frame(*p)
    return (not beyond) and d - cl.bk[k] > margin and math.hypot(*p) < 1.12 and land.clear(p[0], p[1], r)


def kulpyta(p, h, rot, role):
    x, y = m(p)
    z = land.ground(p[0], p[1], 0.4 * S) / S
    K.turned_box(role, x, y, 0.55, 0.42, z - 0.4, z + h * 0.82, rot)
    K.turned_box(role, x, y, 0.7, 0.55, z + h * 0.82, z + h * 0.88, rot)
    K.blob(role, x, y, z + h * 0.95, 0.3, 1.25)
    c, s_ = math.cos(rot), math.sin(rot)
    K.relief('carve', x + s_ * 0.2, y - c * 0.2, s_, -c, 0.0, 0.04, [(-0.17, z + 0.6), (0.17, z + 0.6), (0.17, z + h * 0.72), (-0.17, z + h * 0.72)])   # its carved face to the camera


GRAVE_ROT = math.atan2(ty, tx)                                        # the graves all turned one way
CENTRES = [T(u, v) for u, v in ((-0.62, 0.30), (-0.25, 0.40), (0.12, 0.28), (0.45, 0.42), (0.78, 0.30), (0.05, 0.56))]
placed = []
for gi, c0 in enumerate(CENTRES):
    n_here = 0
    for _ in range(400):
        if n_here >= 7:
            break
        p = (c0[0] + rng.uniform(-0.09, 0.09), c0[1] + rng.uniform(-0.09, 0.09))
        if not on_plateau(p) or any(math.hypot(p[0] - q[0], p[1] - q[1]) < 0.035 for q in placed):
            continue
        placed.append(p)
        n_here += 1
        if rng.random() < 0.7:
            kulpyta(p, rng.uniform(2.0, 2.9), GRAVE_ROT + rng.uniform(-0.08, 0.08), rng.choice(('stele', 'stele', 'steleD')))
            land.occupy(p[0], p[1], 0.015)
        else:                                                         # a box tomb, stepped on top
            x, y = m(p)
            z = land.ground(p[0], p[1], 1.0 * S) / S
            K.turned_box('steleD', x, y, 2.2, 0.9, z - 0.4, z + 0.55, GRAVE_ROT)
            K.turned_box('stele', x, y, 1.9, 0.65, z + 0.55, z + 0.85, GRAVE_ROT)
            land.occupy(p[0], p[1], 0.025)
for gi, (u, v) in enumerate(((-0.42, 0.36), (0.30, 0.34), (0.62, 0.50))):    # small domed mausoleums
    p = T(u, v)
    if not on_plateau(p, 0.06, 0.05):
        continue
    x, y = m(p)
    z = land.ground(p[0], p[1], 2.0 * S) / S
    K.turned_box('steleD', x, y, 3.6, 3.6, z - 0.5, z + 2.4, GRAVE_ROT)
    K.turned_box('stele', x, y, 3.9, 3.9, z + 2.4, z + 2.7, GRAVE_ROT)
    K.window(x + ox * 1.8, y + oy * 1.8, z + 0.2, 0.9, 1.4, ox, oy, shape='round', frame='stele', glass='dark', sill=False, bars=False, depth=0.3)
    K.dome(x, y, z + 2.7, 1.6, 1.7, M['bkStele'], name=f'tombDome{gi}')
    K.blob('stele', x, y, z + 4.5, 0.2, 1.5)
    land.occupy(p[0], p[1], 0.05)

land.build()

# ------------------------------------------------------------------ the steppe and the desert: low saxaul scrub in groups, dry grass in drifts
SCRUB = [T(u, v) + (r_,) for u, v, r_ in ((-0.75, -0.55, 0.10), (0.25, -0.78, 0.09), (0.80, -0.42, 0.10), (-0.20, -1.02, 0.08), (0.62, 0.62, 0.09),
                                            (-0.70, 0.55, 0.08), (0.00, 0.72, 0.07))]
for k, (cx_, cy_, r_) in enumerate(SCRUB):
    wood(land, (cx_, cy_, r_), kind='broadleaf', size=0.014, density=2.2, cap=9, seed=2610 + k, colours=('#7b7f56', '#6d7350', '#878a60'), edge=0.3,
         gaps=0.1, trunks=True)
grass_drifts(land, None, size=0.016, density=0.9, cap=1100, seed=2620, colours=('#8f7f4c', '#9c8a55', '#7f7444'))
grass_drifts(land, None, size=0.012, density=0.4, cap=300, seed=2621, colours=('#7a7650', '#86825a', '#6f6c4a'))

# ------------------------------------------------------------------ pilgrims: on the terrace, on the stairs, among the graves, coming across the floor
SPOTS = []
for a, d in ((-3.0, OUT + 3.0 * S), (2.0, OUT + 4.6 * S), (-6.5, OUT + 2.2 * S)):
    x, y = m(at(a * S, d))
    SPOTS.append((x, y, ZT / S))
for f in (0.35, 0.7):
    k = int(round(K1 + (K2 - K1) * f))
    z = z1 + (ZT - z1) * f
    x, y, nx_, ny_, _ = face(k, z)
    SPOTS.append((*m((x - nx_ * (cl.R + 1.2 * S), y - ny_ * (cl.R + 1.2 * S))), z / S))
for p in (T(-0.30, 0.30), T(0.20, 0.44), T(0.55, 0.36)):
    if on_plateau(p, 0.05, 0.0):
        SPOTS.append((*m(p), land.z(*p) / S))
for p in (T(-0.05, -0.45), T(0.10, -0.62)):
    SPOTS.append((*m(p), land.z(*p) / S))
K.people(SPOTS, PL.people_scale(1.5), seed=2630)

roles = {'dressed': M['bkDressed'], 'dressedL': M['bkWhite'], 'flag': M['bkFlag'], 'stele': M['bkStele'], 'steleD': M['bkSteleD'], 'carve': M['bkCarve'],
         'white': M['bkWhite'], 'dark': M['bkDark'], 'door': M['bkDoor'], 'trim': M['bkWhite'], 'glass': M['bkDark'], 'chalk': M['bkChalk']}
K.build(roles)
render('rock-mosques-of-mangystau')
