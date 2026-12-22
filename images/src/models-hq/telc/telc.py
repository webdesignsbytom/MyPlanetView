# Telč, Czech Republic, in the high-quality look (hq.py, parts.py), laid out in metres: a stretch of the
# arcaded houses on the south side of Zachariáš of Hradec Square. Six narrow burghers' houses side by
# side in their pastel paints (pink, yellow, mint, white, sky blue, ochre), one in grey sgraffito
# rustication, each on its ground-floor arcade, round arches on piers framed in archivolts, shop doors
# and windows in the shade behind; above, one or two storeys of framed windows with sills, cornice or
# pediment hoods, a string course and corner lesenes, the eaves cornice; and their gables to the square,
# each its own: Renaissance volute gables climbing in scrolled stages with obelisk pinnacles and balls,
# a Baroque bell gable with its little pediment, a Venetian stepped gable with round shells, a
# straight attic with swallow-tail merlons; coursed tile roofs behind them. The square's cobbles and
# the flagstones along the arcades, the Marian column on its balustraded pedestal, the round fountain,
# lime trees, lamps, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P telc.py -- telc-1024.png 1024 telc.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1530)
PL = Plan(0.056, origin=(0.0, -2.5))
S = PL.S

PAINTS = ['#eab9a6', '#efd98f', '#bfdcc0', '#f3eee3', '#b9cfe2', '#e3b175']
for k, c in enumerate(PAINTS):
    M[f'tePaint{k}'] = cavity(material(f'tePaint{k}', c, 0.75, vary=c, vary_scale=14, bump=0.08, bump_scale=220), 0.02, 0.5)
M['teSgraffito'] = cavity(ashlar('teSgraffito', '#d8d4c9', '#7d7a74', '#ccc8bc', 0.55, 0.32, S), 0.02, 0.5)
M['teTrim'] = cavity(material('teTrim', '#f6f2e8', 0.6, vary='#ece7da', vary_scale=14, bump=0.05, bump_scale=220), 0.02, 0.55)
M['teStone'] = cavity(ashlar('teStone', '#cdc4b2', '#a09783', '#c2b9a6', 0.8, 0.45, S), 0.02, 0.5)
M['teRoof'] = cavity(banded(material('teRoof', '#a65233', 0.75, vary='#954529', vary_scale=9, bump=0.15, bump_scale=160), 'Z', 0.314 / (0.28 * S), strength=0.35), 0.02, 0.5)
M['teGlass'] = material('teGlass', '#3e4c58', 0.3, vary='#4a5a68', vary_scale=4)
M['teDoor'] = material('teDoor', '#5c3b23', 0.7, vary='#4f321d', vary_scale=30)
M['teShade'] = material('teShade', '#3b3530', 0.9)
M['teIron'] = material('teIron', '#2e3134', 0.5, metallic=0.6)
M['teLampGlass'] = material('teLampGlass', '#f4e7c4', 0.3)
M['teWater'] = material('teWater', '#5a8fa8', 0.08, vary='#6a9cb4', vary_scale=4, coat=0.8)
M['teStatue'] = cavity(material('teStatue', '#cfc3a6', 0.7, vary='#bfb393', vary_scale=30), 0.02, 0.5)
M['teCobble'] = ashlar('teCobble', '#b2a995', '#867d6c', '#a69c88', 0.42, 0.34, S)
M['teFlags'] = ashlar('teFlags', '#cbc2ae', '#a0977f', '#c0b7a2', 1.1, 0.8, S)

YF = 0.0                                   # the houses' fronts (each a little in or out of it)
RC = 55.0                                  # the row bends round the square: its fronts on a circle this far in front
COLUMN = (12.0, -14.0)
FOUNTAIN = (-10.5, -15.0)
TREES = [(-12.0, -20.5), (20.0, -14.0)]
roles = {f'paint{k}': M[f'tePaint{k}'] for k in range(len(PAINTS))}
roles.update({'sgraffito': M['teSgraffito'], 'trim': M['teTrim'], 'stone': M['teStone'], 'roof': M['teRoof'], 'glass': M['teGlass'], 'door': M['teDoor'],
              'shade': M['teShade'], 'iron': M['teIron'], 'lampGlass': M['teLampGlass']})


def arc_y(x):
    """How far forward the row's front comes at x, as it bends round the square."""
    return YF - RC * (1.0 - math.cos(math.asin(max(-1.0, min(1.0, x / RC)))))


# ------------------------------------------------------------------ the ground: cobbles, flagstones along the arcades
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y > arc_y(X) - 3.0:
        return 1
    if math.hypot(X - COLUMN[0], Y - COLUMN[1]) < 4.2:
        return 1
    return 0


land = ground_tile(lambda x, y: 0.0, [M['teCobble'], M['teFlags']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ the gables
def stages(hw, z0, H, widths, curve):
    """A gable climbing in stages: each stage a short upright then a scroll (`curve` 'scroll', a convex
    quarter round) in to the next width; a round crown on top. Returns the outline and the pinnacles'
    spots as (u, z) points."""
    n = len(widths) - 1
    hs = H / (n + 0.6)
    left, spots = [(-hw, z0)], []
    z = z0
    for i in range(n):
        wo, wi = widths[i] * hw, widths[i + 1] * hw
        left.append((-wo, z + hs * 0.3))
        spots.append((-wo, z + hs * 0.3))
        for k in range(1, 9):
            a = math.pi / 2 * k / 8
            if curve == 'scroll':
                left.append((-(wi + (wo - wi) * math.cos(a)), z + hs * 0.3 + hs * 0.7 * math.sin(a)))
            else:
                left.append((-(wi + (wo - wi) * (1 - math.sin(a))), z + hs * 0.3 + hs * 0.7 * (1 - math.cos(a))))
        z += hs
        left.append((-wi - 0.25, z))
        left.append((-wi - 0.25, z + 0.25))
        left.append((-wi, z + 0.25))
        z += 0.25
    wt = widths[-1] * hw
    crown = [(-wt * math.cos(math.pi * k / 12), z + wt * 0.9 * math.sin(math.pi * k / 12)) for k in range(13)]
    spots.append((0.0, z + wt * 0.9))
    outline = left + crown[1:-1] + [(-u, v) for u, v in reversed(left)]
    return outline, spots + [(-u, v) for u, v in spots if u != 0.0]


def bell(hw, z0, H):
    left = []
    for k in range(13):
        t = k / 12
        s = t * t * (3 - 2 * t)
        left.append((-hw * (1.0 - 0.72 * s), z0 + H * 0.78 * t))
    top = z0 + H * 0.78
    wt = hw * 0.28
    left += [(-wt - 0.3, top), (-wt - 0.3, top + 0.3)]
    crown = [(-wt - 0.3, top + 0.3), (0.0, top + H * 0.22), (wt + 0.3, top + 0.3)]
    outline = left + crown[1:-1] + [(-u, v) for u, v in reversed(left)]
    return outline, [(-hw, z0), (hw, z0), (0.0, top + H * 0.22)]


def attic(hw, z0, H):
    """A straight Renaissance attic: its parapet with swallow-tail merlons along the top."""
    hz = z0 + H * 0.45
    pts = [(-hw, z0), (-hw, hz)]
    n = max(3, int(hw * 2 / 1.5))
    step = 2 * hw / n
    for i in range(n):
        ua = -hw + step * (i + 0.12)
        ub = ua + step * 0.76
        pts += [(ua, hz + 1.0), ((ua + ub) / 2, hz + 0.5), (ub, hz + 1.0), (ub, hz)]
    pts.append((hw, z0))
    return pts, []


# ------------------------------------------------------------------ a house: its arcade, storeys, gable and roof
def house(x0, x1, yf, floors, kind, paint, rise, depth, side=0):
    w, xc = x1 - x0, (x0 + x1) / 2
    hw = w / 2
    yb = yf + depth
    eave = 4.8 + 3.4 * floors
    # the arcade: piers and round arches along the front, the shaded walk, the shops behind
    n = max(2, round(w / 3.6))
    pier = 0.85
    aw = (w - (n + 1) * pier) / n
    spring = 2.5
    K.box(paint, x0, yf + 3.0, x1, yb, -0.2, 4.8)
    K.box(paint, x0, yf + 0.8, x1, yf + 3.0, 4.1, 4.8)
    for i in range(n + 1):
        px = x0 + i * (aw + pier)
        K.box(paint, px, yf, px + pier, yf + 0.8, -0.2, 4.8)
        K.relief('stone', px + pier / 2, yf, 0.0, -1.0, -0.1, 0.12, [(-pier / 2 - 0.08, -0.2), (pier / 2 + 0.08, -0.2), (pier / 2 + 0.08, 0.7), (-pier / 2 - 0.08, 0.7)])
    for i in range(n):
        ax = x0 + pier + i * (aw + pier) + aw / 2
        xs = [ax - aw / 2 * math.cos(math.pi * k / 16) for k in range(17)]
        for xa, xb in zip(xs, xs[1:]):
            za = spring + math.sqrt(max(0.0, (aw / 2) ** 2 - (xa - ax) ** 2))
            zb = spring + math.sqrt(max(0.0, (aw / 2) ** 2 - (xb - ax) ** 2))
            K.prism_y(paint, yf, yf + 0.8, [(xa, za), (xb, zb), (xb, 4.85), (xa, 4.85)])
        K.relief('trim', ax, yf, 0.0, -1.0, -0.1, 0.15, [(u, z) for u, z in Kit.arch_band(aw + 0.5, spring + aw / 2 + 0.25, aw, spring + aw / 2, 'round')])
        K.relief('trim', ax, yf, 0.0, -1.0, -0.1, 0.25, [(-0.22, spring + aw / 2 - 0.05), (0.22, spring + aw / 2 - 0.05), (0.3, spring + aw / 2 + 0.45), (-0.3, spring + aw / 2 + 0.45)])
        if i % 2 == 0:
            K.window(ax, yf + 3.0, 0.0, 1.1, 2.2, 0.0, -1.0, frame='trim', glass='door', sill=False, bars=False)
        else:
            K.window(ax, yf + 3.0, 0.9, 1.4, 1.5, 0.0, -1.0, frame='trim', glass='glass', sill=True)
    # the storeys over it: string course, lesenes, windows, the eaves cornice
    K.relief('trim', xc, yf, 0.0, -1.0, -0.1, 0.3, [(-hw, 4.75), (hw, 4.75), (hw, 5.15), (-hw, 5.15)])
    K.box(paint, x0, yf, x1, yb, 4.8, eave)
    for s in (-1, 1):
        K.relief('trim', xc + s * (hw - 0.3), yf, 0.0, -1.0, -0.1, 0.12, [(-0.3, 5.15), (0.3, 5.15), (0.3, eave - 0.4), (-0.3, eave - 0.4)])
    nw = 3 if w > 7.0 else 2
    for f in range(floors):
        for i in range(nw):
            u = -hw + w * (i + 0.5) / nw
            K.window(xc + u, yf, 5.9 + 3.4 * f, 1.15, 1.75, 0.0, -1.0, frame='trim', glass='glass', sill=True, hood='pediment' if (f + i) % 2 == 0 else 'cornice')
        if f + 1 < floors:
            K.relief('trim', xc, yf, 0.0, -1.0, -0.1, 0.18, [(-hw, 8.25 + 3.4 * f), (hw, 8.25 + 3.4 * f), (hw, 8.45 + 3.4 * f), (-hw, 8.45 + 3.4 * f)])
    K.relief('trim', xc, yf, 0.0, -1.0, -0.1, 0.25, [(-hw, eave - 0.45), (hw, eave - 0.45), (hw, eave - 0.2), (-hw, eave - 0.2)])
    K.relief('trim', xc, yf, 0.0, -1.0, -0.1, 0.5, [(-hw - 0.05, eave - 0.2), (hw + 0.05, eave - 0.2), (hw + 0.05, eave + 0.05), (-hw - 0.05, eave + 0.05)])
    if side:                                                                 # an end house's open side: its windows
        xe = x1 if side > 0 else x0
        for i in range(3):
            y = yf + depth * (i + 0.5) / 3
            K.window(xe, y, 1.0, 1.2, 1.6, side, 0.0, frame='trim', glass='glass', sill=True)
            for f in range(floors):
                K.window(xe, y, 5.9 + 3.4 * f, 1.1, 1.65, side, 0.0, frame='trim', glass='glass', sill=True, hood='cornice')
    # the gable and the roof behind it
    H = rise + 2.2
    if kind == 'volute':
        outline, spots = stages(hw - 0.05, eave, H, [1.0, 0.64, 0.33], 'scroll')
    elif kind == 'shell':
        outline, spots = stages(hw - 0.05, eave, H, [1.0, 0.68, 0.36], 'shell')
    elif kind == 'bell':
        outline, spots = bell(hw - 0.05, eave, H)
    else:
        outline, spots = attic(hw - 0.05, eave, H)
    K.relief(paint, xc, yf, 0.0, -1.0, -0.7, 0.05, outline)
    K.relief('trim', xc, yf, 0.0, -1.0, -0.75, -0.02, offset_outline(outline, 0.16))
    for u, v in spots:
        K.box('trim', xc + u - 0.17, yf - 0.25, xc + u + 0.17, yf + 0.1, v, v + 0.75)
        K.blob('trim', xc + u, yf - 0.08, v + 0.95, 0.2)
    if kind != 'attic':
        K.window(xc, yf, eave + 0.7, 0.9, 1.3, 0.0, -1.0, frame='trim', glass='glass', sill=True, bars=True)
        K.opening('trim', xc, yf, eave + H * 0.55, 0.9, 0.9, 0.0, -1.0, 'round', 0.3)
        K.opening('glass', xc, yf, eave + H * 0.55 + 0.15, 0.6, 0.6, 0.0, -1.0, 'round', 0.36)
        K.prism_y('roof', yf + 0.4, yb + 0.4, coursed_profile(x0 - 0.25, x1 + 0.25, eave, xc, eave + rise, 9))
        K.prism_y(paint, yb - 0.3, yb, [(x0, eave), (x1, eave), (xc, eave + rise - 0.4)])
    else:
        K.box(paint, x0 + 0.1, yf + 0.3, x1 - 0.1, yb, eave, eave + H * 0.45 - 0.3)
        K.prism_x('roof', x0 - 0.1, x1 + 0.1, coursed_profile(yf + 0.6, yb + 0.3, eave + H * 0.45 - 0.35, (yf + yb) / 2, eave + H * 0.45 + 1.6, 7))
        for i in range(2):
            u = -hw / 2 + hw * i
            K.opening('trim', xc + u, yf, eave + 0.6, 1.1, 1.1, 0.0, -1.0, 'round', 0.3)
            K.opening('glass', xc + u, yf, eave + 0.75, 0.8, 0.8, 0.0, -1.0, 'round', 0.36)


HOUSES = [(8.0, 'bell', 0, 2, 0.0, 4.4), (7.2, 'volute', 1, 2, -0.5, 5.0), (8.6, 'attic', 6, 1, 0.3, 3.8),
          (7.4, 'shell', 2, 2, -0.3, 4.8), (7.8, 'volute', 3, 2, 0.2, 4.6), (8.4, 'bell', 4, 1, -0.4, 4.2)]
s_ = -sum(h[0] for h in HOUSES) / 2
for k, (w, kind, paint, floors, dy, rise) in enumerate(HOUSES):           # each house built about its front's middle, then set on the curve
    role = 'sgraffito' if paint == 6 else f'paint{paint}'
    made = set(bpy.data.objects)
    K = Kit(PL)
    house(-w / 2 + 0.02, w / 2 - 0.02, dy, floors, kind, role, rise, 7.4 if k in (0, len(HOUSES) - 1) else 10.0, side=-1 if k == 0 else (1 if k == len(HOUSES) - 1 else 0))
    K.build(roles, name=f'house{k}')
    a = (s_ + w / 2) / RC
    (cx, cy), (tx, ty) = PL.xy(0.0, 0.0), PL.xy(RC * math.sin(a), YF - RC * (1.0 - math.cos(a)))
    m = Matrix.Translation((tx, ty, 0.0)) @ Matrix.Rotation(-a, 4, 'Z') @ Matrix.Translation((-cx, -cy, 0.0))
    for ob in set(bpy.data.objects) - made:
        ob.matrix_world = m @ ob.matrix_world
    s_ += w
K = Kit(PL)

# ------------------------------------------------------------------ the Marian column, the fountain
CXc, CYc = COLUMN
K.box('stone', CXc - 3.0, CYc - 3.0, CXc + 3.0, CYc + 3.0, -0.2, 0.5)
K.parapet([(CXc - 2.7, CYc - 2.7), (CXc + 2.7, CYc - 2.7), (CXc + 2.7, CYc + 2.7), (CXc - 2.7, CYc + 2.7)], 0.5, closed=True, h=1.0, spacing=0.5, role='trim')
K.box('stone', CXc - 1.3, CYc - 1.3, CXc + 1.3, CYc + 1.3, 0.45, 3.4)
K.cornice('trim', [(CXc - 1.3, CYc - 1.3), (CXc + 1.3, CYc - 1.3), (CXc + 1.3, CYc + 1.3), (CXc - 1.3, CYc + 1.3)], 3.8, out=0.35, h=0.5)
K.band('trim', [(CXc - 1.3, CYc - 1.3), (CXc + 1.3, CYc - 1.3), (CXc + 1.3, CYc + 1.3), (CXc - 1.3, CYc + 1.3)], 0.45, 0.9, 0.2)
for a in range(4):
    c, s_ = math.cos(math.pi / 2 * a), math.sin(math.pi / 2 * a)
    K.opening('shade', CXc + 1.3 * c, CYc + 1.3 * s_, 1.4, 1.1, 1.6, c, s_, 'round', 0.3)
lathe('marianShaft', M['teTrim'], [(0.62 * S, 0.0), (0.58 * S, 3.0 * S), (0.48 * S, 8.0 * S), (0.0, 8.0 * S)], PL.p(CXc, CYc, 3.8), segs=24)
lathe('marianCap', M['teTrim'], [(0.48 * S, 0.0), (0.6 * S, 0.4 * S), (0.85 * S, 0.9 * S), (0.85 * S, 1.1 * S), (0.0, 1.1 * S)], PL.p(CXc, CYc, 11.8), segs=24)
madonna = import_model('madonnina', 'marianStatue')
stand_sourced(madonna, cut=0.0, turn=200.0, height=2.6 * S, z=0.0, mat=M['teStatue'], report=False)
madonna.data.transform(Matrix.Translation(PL.p(CXc, CYc, 12.9)))
FXc, FYc = FOUNTAIN
annulus('fountainRim', M['teStone'], 3.0 * S, 2.6 * S, 0.0, 0.85 * S, segs=48, matrix=Matrix.Translation(PL.p(FXc, FYc, -0.1)))
cylinder('fountainWater', M['teWater'], 2.62 * S, 0.62 * S, PL.p(FXc, FYc, -0.1), segs=48)
lathe('fountainPost', M['teStone'], [(0.5 * S, 0.0), (0.45 * S, 1.6 * S), (0.9 * S, 1.8 * S), (0.9 * S, 2.0 * S), (0.3 * S, 2.1 * S), (0.25 * S, 3.0 * S), (0.0, 3.2 * S)],
      PL.p(FXc, FYc, 0.4), segs=24)
K.blob('trim', FXc, FYc, 3.8, 0.35)

# ------------------------------------------------------------------ lime trees, lamps, people
for k, (x, y) in enumerate(TREES):
    p = PL.p(x, y, 0.0)
    tree(f'lime{k}', p.x, p.y, h=8.0 * S, r=2.5 * S, z=p.z, mat='leaf')
for x in (-15.0, -4.0, 7.0, 17.5):
    K.lamp(x, arc_y(x) - 3.2, h=4.0, role='iron')
K.people([(x, arc_y(x) + dy) for x, dy in ((-17.0, -1.5), (-9.0, 1.6), (-2.0, -2.0), (4.0, 1.6), (11.0, -1.8), (15.5, 1.5))]
         + [(-6.0, -10.0), (-4.5, -11.0), (3.0, -15.0), (8.0, -9.0), (-7.5, -19.0), (5.0, -22.0), (16.0, -20.5), (-1.0, -20.0)], PL.people_scale(), seed=1530)
K.build(roles)

R = Matrix.Rotation(math.radians(-6.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('telc')
