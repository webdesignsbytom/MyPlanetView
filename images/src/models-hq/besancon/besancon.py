# The Citadel of Besançon in the high-quality look (hq.py, parts.py), laid out in metres: Vauban's
# citadel along the ridge of Mont Saint-Étienne, drawn lower and shorter than it is, in pale limestone.
# At the left end the Front Royal, the great battered curtain across the ridge with its cordon,
# its parapet pierced with embrasures and its gate, between two half-bastions whose salients carry
# the stone sentry boxes; the dry ditch cut across the ridge in front of it, its counterscarp wall and
# the arched bridge to the gate. Along both edges of the ridge the battered ramparts on the cliffs,
# their rounded cordon, the sloped parapet with its embrasures, sentry boxes at their corners. On the
# parade ground inside, the two long barracks with their rows of framed windows, middle bays under
# pediments, slate roofs with dormers and chimneys; the Chapel of Saint-Étienne with its pilastered
# front, pediment and little belfry; the well house and lime trees. At the right end the lower Front
# Saint-Étienne with its gate. Below, the limestone cliffs and the wooded slopes falling to the road
# along the Doubs; people about the citadel.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P besancon.py -- besancon-1024.png 1024 besancon.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1668)
PL = Plan(0.0257, origin=(0.0, -6.0))
S = PL.S

M['bsWall'] = cavity(ashlar('bsWall', '#dcd3c0', '#b3a992', '#d1c7b2', 1.3, 0.55, S), 0.025, 0.45)
M['bsTrim'] = cavity(material('bsTrim', '#ebe4d4', 0.65, vary='#e1d9c7', vary_scale=14, bump=0.06, bump_scale=220), 0.02, 0.55)
M['bsRender'] = cavity(material('bsRender', '#e6dccb', 0.8, vary='#ddd2bf', vary_scale=14, bump=0.06, bump_scale=200), 0.02, 0.55)
M['bsSlate'] = cavity(banded(material('bsSlate', '#4f5967', 0.6, vary='#46505d', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 0.314 / (0.35 * S), strength=0.3),
                      0.02, 0.5)
M['bsShade'] = material('bsShade', '#3b362f', 0.9)
M['bsDark'] = material('bsDark', '#2a2724', 0.9)
M['bsGlass'] = material('bsGlass', '#44515d', 0.3, vary='#4f5e6b', vary_scale=4)
M['bsDoor'] = material('bsDoor', '#5b3b24', 0.7, vary='#4c311e', vary_scale=30)
M['bsIron'] = material('bsIron', '#2e3134', 0.5, metallic=0.6)
M['bsGrass'] = material('bsGrass', '#74a44c', 0.9, vary='#669542', vary_scale=12, bump=0.3, bump_scale=200)
M['bsGravel'] = material('bsGravel', '#d4c9b2', 0.95, vary='#c9bda5', vary_scale=50, bump=0.3, bump_scale=300)
M['bsRock'] = cavity(layered('bsRock', ['#a9a18c', '#938b77', '#b8b09b', '#857e6b', '#a19985'], scale=40.0, distortion=1.8, rough=0.9, bump=0.8, bump_scale=60),
                     0.04, 0.4)
M['bsSlope'] = material('bsSlope', '#5f8f3f', 0.9, vary='#527f36', vary_scale=10, bump=0.4, bump_scale=160)
M['bsWater'] = material('bsWater', '#3f86ad', 0.06, vary='#4b94ba', vary_scale=4, coat=0.8, bump=0.05, bump_scale=40)
M['bsRoad'] = material('bsRoad', '#6b6a6c', 0.8, vary='#626163', vary_scale=40)
M['bsChimney'] = cavity(material('bsChimney', '#b0705a', 0.8, vary='#a26350', vary_scale=20), 0.02, 0.5)

H = 16.0                                  # the ridge's top, drawn lower than it is
EDGE = 15.0                               # the ridge's half width
WL = 0.0                                  # the Doubs
FOOT = 0.9                                # the riverside's level
FRO, FRI = -38.0, -33.0                   # the Front Royal's outer and inner faces
DX0 = -48.0                               # the ditch's outer edge
DITCH = H - 7.0                           # its floor
FSE = 38.0                                # the Front Saint-Étienne's inner face


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def slope(d):
    """The ridge's flank d metres out from its edge: a cliff, then wooded slopes to the river."""
    if d <= 0.0:
        return H
    if d < 1.0:
        return H - 2.0 * d
    if d < 5.0:
        return H - 2.0 - 9.0 * (d - 1.0) / 4.0
    if d < 21.0:
        return FOOT + (H - 11.0 - FOOT) * (1.0 - ease((d - 5.0) / 16.0))
    return FOOT - 1.9 * ease((d - 23.0) / 4.0)


def gh(x, y):
    h = slope(abs(y) - EDGE - max(0.0, 0.9 * math.sin(x * 0.21) + 0.6 * math.sin(x * 0.53 + 1.0)) * ease((abs(y) - EDGE - 1.0) / 2.0))
    if DX0 <= x < FRO:
        h = min(h, DITCH)
    elif x < DX0:
        h = min(h, H - 7.0 * ease((DX0 - x) / 14.0))
    return max(h, WL)


# ------------------------------------------------------------------ the ground: the ridge, its cliffs and slopes, the ditch, the river
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if z / S < WL + 0.03:
        return 4
    d = abs(Y) - EDGE
    if d > 0.3:
        if nz < 0.62:
            return 2
        if Y < 0 and 19.5 < d < 22.5:
            return 5
        return 3
    if -26.0 < X < 30.0 and -4.5 < Y < 4.5:
        return 1
    return 0


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M['bsGrass'], M['bsGravel'], M['bsRock'], M['bsSlope'], M['bsWater'], M['bsRoad']], pick,
                   rings=380, segs=1100)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def sentry_box(name, x, y, z, a):
    """A Vauban sentry box on its corbel at the angle of a wall: the round stone cell with its slits,
    its domed cap and finial, facing the angle a."""
    lathe(name + 'Corbel', M['bsTrim'], [(0.0, 0.0), (0.3 * S, 0.0), (0.7 * S, 0.6 * S), (1.05 * S, 1.3 * S), (1.15 * S, 1.6 * S), (0.0, 1.6 * S)],
          PL.p(x, y, z - 1.6), segs=20)
    lathe(name, M['bsWall'], [(1.0 * S, 0.0), (1.0 * S, 2.3 * S), (1.15 * S, 2.3 * S), (1.15 * S, 2.55 * S), (0.0, 2.55 * S)], PL.p(x, y, z), segs=20)
    lathe(name + 'Dome', M['bsTrim'], [(1.05 * S, 0.0), (0.95 * S, 0.45 * S), (0.6 * S, 0.95 * S), (0.2 * S, 1.2 * S), (0.0, 1.25 * S)], PL.p(x, y, z + 2.5), segs=20,
          smooth=True)
    lathe(name + 'Finial', M['bsTrim'], [(0.0, 0.0), (0.22 * S, 0.15 * S), (0.0, 0.6 * S)], PL.p(x, y, z + 3.7), segs=10, smooth=True)
    for da in (-0.9, 0.0, 0.9):
        ca, sa = math.cos(a + da), math.sin(a + da)
        K.opening('dark', x + ca, y + sa, z + 0.8, 0.16, 0.9, ca, sa, 'rect', 0.2)


# ------------------------------------------------------------------ the ramparts along both edges of the ridge
for sg in (-1, 1):
    def yy(v):
        return sg * v
    K.prism_x('wall', FRI - 1.0, FSE + 2.0, [(yy(EDGE + 2.0), H - 6.0), (yy(13.5), H - 6.0), (yy(13.5), H + 2.4), (yy(EDGE + 1.4), H + 2.4)])
    K.prism_x('trim', FRI - 1.0, FSE + 2.0, [(yy(EDGE + 1.45), H + 0.6), (yy(EDGE + 1.75), H + 0.75), (yy(EDGE + 1.9), H + 1.0), (yy(EDGE + 1.75), H + 1.25),
                                            (yy(EDGE + 1.4), H + 1.4), (yy(EDGE), H + 1.4), (yy(EDGE), H + 0.6)])
    K.prism_x('wall', FRI - 1.0, FSE + 2.0, [(yy(EDGE + 1.45), H + 2.3), (yy(13.9), H + 2.3), (yy(13.9), H + 3.4), (yy(EDGE + 1.25), H + 3.9)])
    for k in range(10):
        x = FRI + 4.0 + (FSE - FRI - 8.0) * (k + 0.5) / 10
        K.opening('shade', x, yy(EDGE + 1.38), H + 2.55, 0.9, 0.85, 0.0, float(sg), 'rect', 0.45)
    for x in (FRI + 2.5, FSE - 1.5):
        sentry_box(f'sentry{sg}{x:.0f}', x, yy(EDGE + 2.1), H + 3.0, math.atan2(sg, 0.0))

# ------------------------------------------------------------------ the Front Royal, its half-bastions, the ditch, its counterscarp and bridge
K.prism_y('wall', -EDGE - 1.0, EDGE + 1.0, [(FRO - 1.2, DITCH - 0.5), (FRI, DITCH - 0.5), (FRI, H + 13.0), (FRO, H + 13.0)])
K.prism_y('trim', -EDGE - 1.0, EDGE + 1.0, [(FRO - 0.25, H + 10.2), (FRO - 0.7, H + 10.35), (FRO - 0.85, H + 10.6), (FRO - 0.7, H + 10.85), (FRO - 0.2, H + 11.0),
                                            (FRO + 0.8, H + 11.0), (FRO + 0.8, H + 10.2)])
K.prism_y('wall', -EDGE - 1.0, EDGE + 1.0, [(FRO - 0.2, H + 12.9), (FRO + 2.2, H + 12.9), (FRO + 2.2, H + 14.1), (FRO, H + 14.6)])
for k in range(6):
    y = -EDGE + 2.0 + (2 * EDGE - 4.0) * (k + 0.5) / 6
    if abs(y) > 3.0:
        K.opening('shade', FRO - 0.1, y, H + 13.2, 1.0, 0.9, -1.0, 0.0, 'rect', 0.45)
K.box('wall', FRI - 0.1, -EDGE - 1.0, FRI + 4.0, EDGE + 1.0, H - 0.5, H + 2.4)                       # the rampart's terrace behind it
K.portal(FRO - 0.85, 0.0, H + 0.1, 3.4, 4.8, -1.0, 0.0, orders=2, shape='round', frame='trim', inner='wall', door='door', step=0.45)
K.relief('trim', FRO - 0.6, 0.0, -1.0, 0.0, -0.3, 0.9, [(-3.6, H + 6.2), (3.6, H + 6.2), (3.6, H + 6.8), (-3.6, H + 6.8)])
K.relief('trim', FRO - 0.6, 0.0, -1.0, 0.0, -0.3, 0.8, [(-3.6, H + 6.8), (3.6, H + 6.8), (0.0, H + 8.6)])
for sg in (-1, 1):
    ys = sg * 18.5
    pent = [(FRI, ys - 5.0), (FRO, ys - 5.0), (FRO - 6.5, ys), (FRO, ys + 5.0), (FRI, ys + 5.0)]
    K.solid('wall', pent, H - 14.0, H + 12.0)
    K.band('wall', pent, H - 14.0, DITCH + 2.0, 0.7)
    K.band('trim', pent, H + 9.4, H + 9.9, 0.3)
    K.band('wall', offset_outline(pent, -1.6), H + 11.9, H + 13.3, 1.6)
    sentry_box(f'bastionSentry{sg}', FRO - 6.5 - 0.9, ys, H + 12.3, math.pi)
    for (ax, ay), (bx, by) in ((pent[1], pent[2]), (pent[2], pent[3])):
        length = math.hypot(bx - ax, by - ay)
        nx, ny = (by - ay) / length, -(bx - ax) / length
        if sg > 0:
            nx, ny = -nx, -ny
        if nx < 0:
            K.opening('shade', (ax + bx) / 2 + nx * 1.6, (ay + by) / 2 + ny * 1.6, H + 12.15, 1.0, 0.9, nx, ny, 'rect', 0.45)
K.box('wall', DX0 - 1.2, -21.0, DX0 + 0.25, 21.0, DITCH - 0.3, H + 0.35)                             # the counterscarp
K.box('trim', DX0 - 1.4, -21.0, DX0 + 0.45, 21.0, H + 0.35, H + 0.6)
K.box('wall', DX0, -2.6, FRO - 0.6, 2.6, DITCH - 0.3, H + 0.1)                                     # the bridge over the ditch, on three arches
for xa, xb in ((DX0 + 0.6, -45.4), (-44.2, -41.8), (-40.6, FRO - 1.4)):
    for sg in (-1, 1):
        K.opening('shade', (xa + xb) / 2, sg * 2.6, DITCH - 0.1, xb - xa, 5.2, 0.0, float(sg), 'round', 0.3)
for sg in (-1, 1):
    K.box('wall', DX0, sg * 2.6 - 0.25, FRO - 0.6, sg * 2.6 + 0.25, H + 0.1, H + 1.2)
    K.box('trim', DX0, sg * 2.6 - 0.35, FRO - 0.6, sg * 2.6 + 0.35, H + 1.2, H + 1.4)

# ------------------------------------------------------------------ the Front Saint-Étienne at the other end
K.prism_y('wall', -EDGE - 1.0, EDGE + 1.0, [(FSE + 5.0, H - 6.0), (FSE, H - 6.0), (FSE, H + 7.5), (FSE + 4.4, H + 7.5)])
K.prism_y('wall', -EDGE - 1.0, EDGE + 1.0, [(FSE + 4.45, H + 7.4), (FSE + 2.2, H + 7.4), (FSE + 2.2, H + 8.6), (FSE + 4.2, H + 9.1)])
K.band('trim', [(FSE, -EDGE - 1.0), (FSE + 4.4, -EDGE - 1.0), (FSE + 4.4, EDGE + 1.0), (FSE, EDGE + 1.0)], H + 5.6, H + 6.1, 0.3)
K.portal(FSE, 0.0, H, 3.4, 4.8, -1.0, 0.0, orders=2, shape='round', frame='trim', inner='wall', door='door', step=0.45)
K.relief('trim', FSE, 0.0, -1.0, 0.0, -0.2, 0.75, [(-3.4, H + 5.7), (3.4, H + 5.7), (0.0, H + 7.2)])
sentry_box('fseSentry', FSE + 4.9, -EDGE - 1.6, H + 7.9, -math.pi / 4)


# ------------------------------------------------------------------ the barracks, the chapel and the well house on the parade ground
def barracks(x0, y0, x1, y1, front):
    """A long barracks: plinth, three storeys of framed windows, a middle bay under a pediment with its
    door, the cornice, a slate roof hipped at the ends with dormers and chimneys."""
    h = 11.0
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('render', x0, y0, x1, y1, H - 0.3, H + h)
    K.plinth('trim', out, h=1.0, out=0.25)
    K.cornice('trim', out, H + h + 0.4, out=0.6, h=0.8)
    for (ax, ay), (bx, by), nx, ny in (((x0, y0), (x1, y0), 0.0, -1.0), ((x1, y1), (x0, y1), 0.0, 1.0)):
        n = int((x1 - x0) / 3.2)
        for k in range(n):
            t = (k + 0.5) / n
            x = ax + (bx - ax) * t
            for f in range(3):
                if f == 0 and k == n // 2 and ny == front:
                    continue
                K.window(x, ay, H + 1.6 + 3.3 * f, 1.1, 1.9, nx, ny, shape='rect', frame='trim', glass='glass', sill=True, bars=True, depth=0.25)
            if k % 2 == 0:
                K.dormer(x, ay - ny * 1.6, H + h + 1.9, 1.2, 1.4, nx, ny, wall='trim', roof='slate', glass='glass', out=1.2)
    for x in (x0, x1):
        for k in range(2):
            y = y0 + (y1 - y0) * (k + 0.5) / 2
            for f in range(3):
                K.window(x, y, H + 1.6 + 3.3 * f, 1.1, 1.9, -1.0 if x == x0 else 1.0, 0.0, shape='rect', frame='trim', glass='glass', sill=True, bars=True, depth=0.25)
    xm = (x0 + x1) / 2
    yf = y0 if front < 0 else y1
    K.side_prism('trim', xm, yf, 0.0, front, 7.0, [(-0.2, H - 0.3), (0.5, H - 0.3), (0.5, H + h), (-0.2, H + h)])
    K.portal(xm, yf + front * 0.5, H, 2.0, 3.4, 0.0, front, orders=1, shape='round', frame='trim', inner='render', door='door', step=0.4)
    xa, xb = (xm - 3.5, xm + 3.5) if front < 0 else (xm + 3.5, xm - 3.5)
    K.pediment(xa, yf + front * 0.5, xb, yf + front * 0.5, H + h - 0.2, 2.6, out=0.6, role='trim', fill='render')
    K.hip('slate', x0, y0, x1, y1, H + h + 0.3, 6.2, over=0.6)
    for x in (x0 + 6.0, xm - 8.0, xm + 8.0, x1 - 6.0):
        K.chimney(x, (y0 + y1) / 2, H + h + 4.0, 3.6, w=1.0, role='chimney', cap='trim')


barracks(-27.0, -12.6, 12.0, -5.2, 1.0)
barracks(-27.0, 5.6, 12.0, 13.0, -1.0)
CX0, CX1, CY0, CY1 = 19.0, 31.0, -4.2, 4.2                               # the chapel
CH = [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)]
K.box('render', CX0, CY0, CX1, CY1, H - 0.3, H + 9.0)
K.plinth('trim', CH, h=0.9, out=0.25)
K.cornice('trim', CH, H + 9.4, out=0.55, h=0.7)
K.prism_x('slate', CX0 + 0.6, CX1 + 0.5, coursed_profile(CY0 - 0.6, CY1 + 0.6, H + 9.3, 0.0, H + 14.2, 8))
K.prism_x('render', CX0, CX0 + 0.8, [(CY0, H + 9.0), (CY1, H + 9.0), (0.0, H + 13.4)])
K.pilasters(CX0, CY1, CX0, CY0, 3, H + 0.9, H + 8.7, w=0.8, out=0.3, role='trim')
K.pediment(CX0, CY1, CX0, CY0, H + 9.4, 3.6, out=0.6, role='trim', fill='render')
K.portal(CX0, 0.0, H, 1.9, 3.6, -1.0, 0.0, orders=2, shape='round', frame='trim', inner='render', door='door', step=0.4)
K.window(CX0, 0.0, H + 5.4, 1.4, 1.4, -1.0, 0.0, shape='round', frame='trim', glass='glass', sill=False, bars=False)
for y in (-2.6, 2.6):
    K.relief('trim', CX0, y, -1.0, 0.0, -0.1, 0.12, [(-0.6, H + 2.0), (0.6, H + 2.0), (0.6, H + 5.2), (-0.6, H + 5.2)])
for k in range(3):
    x = CX0 + 3.0 + 3.0 * k
    K.window(x, CY0, H + 2.4, 1.4, 4.2, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
BX, BW = CX0 + 2.2, 1.4                                                    # the little belfry over the front
K.box('render', BX - BW, -BW, BX + BW, BW, H + 11.0, H + 16.6)
K.cornice('trim', [(BX - BW, -BW), (BX + BW, -BW), (BX + BW, BW), (BX - BW, BW)], H + 17.0, out=0.35, h=0.5)
for nx, ny in ((-1.0, 0.0), (0.0, -1.0), (1.0, 0.0), (0.0, 1.0)):
    K.opening('dark', BX + nx * BW, ny * BW, H + 14.2, 1.0, 1.9, nx, ny, 'round', 0.3)
K.hip('slate', BX - BW, -BW, BX + BW, BW, H + 16.9, 2.4, over=0.3)
cylinder('chapelCross', M['bsIron'], 0.08 * S, 2.0 * S, PL.p(BX, 0.0, H + 19.0), segs=6)
bar('chapelCrossBar', M['bsIron'], PL.p(BX, -0.5, H + 20.4), PL.p(BX, 0.5, H + 20.4), 0.14 * S)
WX, WY = 16.0, 8.5                                                         # the well house
K.box('render', WX - 2.2, WY - 2.2, WX + 2.2, WY + 2.2, H - 0.3, H + 4.2)
K.cornice('trim', [(WX - 2.2, WY - 2.2), (WX + 2.2, WY - 2.2), (WX + 2.2, WY + 2.2), (WX - 2.2, WY + 2.2)], H + 4.5, out=0.35, h=0.5)
K.hip('slate', WX - 2.2, WY - 2.2, WX + 2.2, WY + 2.2, H + 4.4, 2.6, over=0.35)
K.portal(WX, WY - 2.2, H, 1.3, 2.4, 0.0, -1.0, orders=1, shape='round', frame='trim', inner='render', door='door', step=0.35)

# ------------------------------------------------------------------ trees on the parade ground and the slopes, people
for k, (x, y) in enumerate(((16.0, -2.5), (34.0, -9.0), (34.0, 9.0), (-30.0, -9.0), (-30.0, 9.5), (15.5, -10.5))):
    c = PL.p(x, y, H)
    tree(f'lime{k}', c.x, c.y, h=7.5 * S, r=2.8 * S, mat='leaf', z=c.z)
k = 0
for _ in range(60):
    x, y = rng.uniform(-50.0, 50.0), -EDGE - rng.uniform(7.0, 18.0)
    if PL.r(x, y) > PL.reach - 4.0:
        continue
    z = slope(-y - EDGE)
    c = PL.p(x, y, z - 0.5)
    tree(f'slopeTree{k}', c.x, c.y, h=rng.uniform(6.5, 8.5) * S, r=rng.uniform(2.4, 3.2) * S, mat=rng.choice(('leaf', 'leafDark')), z=c.z)
    k += 1
    if k >= 22:
        break
for _ in range(70):                                                         # bushes clinging to the cliffs under the ramparts
    x, d = rng.uniform(FRI + 2.0, FSE + 6.0), rng.uniform(2.0, 6.0)
    y = -EDGE - d
    if PL.r(x, y) < PL.reach - 3.0:
        K.blob('bush', x, y, gh(x, y) + 0.2, rng.uniform(0.7, 1.3), 0.8)
spots = [(rng.uniform(-24.0, 28.0), rng.uniform(-3.8, 3.8), H) for _ in range(12)] + [(rng.uniform(DX0 - 10.0, DX0 - 2.0), rng.uniform(-2.0, 2.0), H) for _ in range(3)] + \
        [(rng.uniform(DX0 + 0.5, FRO - 1.2), rng.uniform(-1.8, 1.8), H + 0.1) for _ in range(2)] + [(rng.uniform(-30.0, 30.0), -EDGE + 1.2, H + 2.4) for _ in range(3)]
K.people(spots, PL.people_scale(), seed=1668)
K.build({'wall': M['bsWall'], 'trim': M['bsTrim'], 'render': M['bsRender'], 'slate': M['bsSlate'], 'shade': M['bsShade'], 'dark': M['bsDark'],
         'glass': M['bsGlass'], 'door': M['bsDoor'], 'iron': M['bsIron'], 'chimney': M['bsChimney'], 'bush': M['leafDark']})

R = Matrix.Rotation(math.radians(2.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('besancon')
