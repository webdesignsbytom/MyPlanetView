# Gammelstad church town, Luleå, Sweden, in the high-quality look (hq.py, parts.py), laid out in metres:
# Nederluleå church and the cottages round it. The great whitewashed stone church under its steep roof of
# tarred shingles, its crow-stepped gables at both ends worked with blind niches, buttresses, a granite
# plinth and eaves cornice, round-arched glazed windows; the south porch with its own stepped gable and
# arched portal; the sacristy; the tarred bell tower with its louvred belfry, flared spire and vane; the
# churchyard's fieldstone wall under its shingle coping, the whitewashed gatehouse, gravestones and iron
# crosses; and the church cottages along the gravel lanes, Falu red boards with white corner boards,
# framed windows, painted doors, chimneys; birches, people.
# The bell tower is drawn tarred; its true colour is not checked.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P gammelstad.py -- gammelstad-1024.png 1024 gammelstad.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5505)
PL = Plan(0.058, origin=(-2.0, 1.0))
S = PL.S
M['gsWhite'] = cavity(material('gsWhite', '#efebe2', 0.85, vary='#e3ded3', vary_scale=9, bump=0.3, bump_scale=160), 0.02, 0.45)
M['gsNiche'] = cavity(material('gsNiche', '#c3bcaf', 0.9, vary='#b9b2a4', vary_scale=9), 0.02, 0.5)
M['gsShingle'] = cavity(banded(material('gsShingle', '#3d3531', 0.85, vary='#352e2a', vary_scale=12, bump=0.3, bump_scale=200), 'Z', 0.314 / (0.22 * S), strength=0.55), 0.02, 0.5)
M['gsTar'] = cavity(boarded(material('gsTar', '#38302b', 0.8, vary='#2f2824', vary_scale=12), 0.2 * S, strength=0.4, gap=0.4), 0.02, 0.5)
M['gsRed'] = cavity(boarded(material('gsRed', '#8b2c21', 0.85, vary='#7c271d', vary_scale=12, bump=0.15, bump_scale=200), 0.22 * S, strength=0.4, gap=0.35), 0.02, 0.45)
M['gsTrim'] = material('gsTrim', '#f2efe8', 0.6)
M['gsRoofX'] = cavity(banded(material('gsRoofX', '#3f3d3c', 0.7, vary='#383635', vary_scale=12), 'X', 0.314 / (0.45 * S), strength=0.4), 0.02, 0.5)
M['gsRoofY'] = cavity(banded(material('gsRoofY', '#3f3d3c', 0.7, vary='#383635', vary_scale=12), 'Y', 0.314 / (0.45 * S), strength=0.4), 0.02, 0.5)
M['gsStone'] = cavity(rubble('gsStone', '#8f8a82', '#5a5650', 0.6, 0.4, S, vary='#a7a197'), 0.02, 0.5)
M['gsLouvre'] = banded(material('gsLouvre', '#2b2421', 0.8), 'Z', 0.314 / (0.15 * S), strength=0.6)
M['gsGlass'] = material('gsGlass', '#2e3943', 0.3, vary='#3b4854', vary_scale=20)
M['gsDoorG'] = material('gsDoorG', '#45704f', 0.6)
M['gsDoorB'] = material('gsDoorB', '#3f6283', 0.6)
M['gsHead'] = material('gsHead', '#55575a', 0.5, vary='#606266', vary_scale=10)
M['gsBark'] = material('gsBark', '#ece9e2', 0.7, vary='#3a3634', vary_scale=40)
M['gsGrass'] = material('gsGrass', '#7aa24a', 0.9, vary='#6e9543', vary_scale=8, bump=0.3, bump_scale=240)
M['gsGravel'] = material('gsGravel', '#c6bba7', 0.93, vary='#b6ab97', vary_scale=40, bump=0.6, bump_scale=700)
M['gsBirch'] = material('gsBirch', '#7fae4a', 0.85, vary='#719f40', vary_scale=10, bump=0.3, bump_scale=90)
Z0 = 0.05
GATE = -4.0                                   # the gatehouse's x on the churchyard's south wall
WY0 = -10.5                                   # the south wall's line


def on_lane(mx, my):
    return (abs(my + 13.0) < 1.4                                            # the lane along the cottages
            or (abs(mx - GATE) < 1.1 and -11.6 < my < -7.8)                 # the path in to the porch
            or (abs(mx + 18.0) < 1.0 and my > -11.6))                       # the lane by the west cottages


land = ground_tile(lambda x, y: Z0 * S, [M['gsGrass'], M['gsGravel']], lambda z, nz, x, y: 1 if on_lane(x / S + PL.ox, y / S + PL.oy) else 0,
                   rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def plinth_and_eaves(outline, ze):
    K.band('stone', outline, Z0 - 0.3, Z0 + 0.6, 0.22)
    K.band('white', outline, ze - 0.55, ze - 0.28, 0.12)
    K.band('white', outline, ze - 0.29, ze, 0.28)


def church_window(x, y, z, w, h, nx, ny):
    """A round-arched window in its reveal: white glazing bars, a sill."""
    K.window(x, y, z, w, h, nx, ny, 'round', frame='niche', glass='glass', sill=True, bars=False, depth=0.5)
    K.opening('trim', x, y, z, 0.09, h - w / 2, nx, ny, 'rect', 0.64)
    for t in (0.3, 0.6):
        K.opening('trim', x, y, z + (h - w / 2) * t, w, 0.08, nx, ny, 'rect', 0.64)


def gable_niches(x, y0, y1, z, out):
    """The blind niches climbing a stepped gable: pointed, tallest in the middle, small round ones over them."""
    cy = (y0 + y1) / 2
    for u in (-4.2, -2.8, -1.4, 0.0, 1.4, 2.8, 4.2):
        h = 6.2 - 1.05 * abs(u)
        K.opening('niche', x + out * 0.3, cy + u, z + 0.7, 0.75, h, out, 0.0, 'pointed', 0.14)
    for u in (-2.1, 2.1):
        K.opening('niche', x + out * 0.3, cy + u, z + 6.4 - 0.9 * abs(u), 0.8, 0.8, out, 0.0, 'round', 0.14)


# ------------------------------------------------------------------ Nederluleå church: the nave, its shingle roof, the stepped gables, buttresses, windows
CX0, CX1, CY0, CY1 = -13.0, 13.0, -4.5, 8.5
CYM = (CY0 + CY1) / 2
ZE = Z0 + 7.5
K.box('white', CX0, CY0, CX1, CY1, Z0 - 0.3, ZE)
plinth_and_eaves(rect(CX0, CY0, CX1, CY1), ZE)
K.prism_x('shingle', CX0 + 0.3, CX1 - 0.3, coursed_profile(CY0 - 0.7, CY1 + 0.7, ZE - 0.35, CYM, ZE + 9.5, 20, 0.14))
bar('ridge', M['gsTar'], PL.p(CX0 + 0.3, CYM, ZE + 9.5), PL.p(CX1 - 0.3, CYM, ZE + 9.5), 0.16 * S)
K.stepped_gable('white', CX1, CY0, CX1, CY1, ZE - 0.3, 10.2, steps=7, d0=-0.5, d1=0.3, coping='shingle')
K.stepped_gable('white', CX0, CY1, CX0, CY0, ZE - 0.3, 10.2, steps=7, d0=-0.5, d1=0.3, coping='shingle')
gable_niches(CX1, CY0, CY1, ZE, 1.0)
gable_niches(CX0, CY0, CY1, ZE, -1.0)
for x in (-10.2, 1.6, 6.4, 10.4):
    church_window(x, CY0, Z0 + 3.0, 1.3, 2.9, 0.0, -1.0)
    church_window(x, CY1, Z0 + 3.0, 1.3, 2.9, 0.0, 1.0)
church_window(CX1, CYM, Z0 + 3.0, 1.2, 2.6, 1.0, 0.0)
church_window(CX0, CYM, Z0 + 3.0, 1.2, 2.6, -1.0, 0.0)
for x, y, nx, ny in ((CX0 + 0.8, CY0, 0.0, -1.0), (CX1 - 0.8, CY0, 0.0, -1.0), (CX0 + 0.8, CY1, 0.0, 1.0), (CX1 - 0.8, CY1, 0.0, 1.0),
                     (CX0, CY0 + 0.8, -1.0, 0.0), (CX1, CY0 + 0.8, 1.0, 0.0), (CX0, CY1 - 0.8, -1.0, 0.0), (CX1, CY1 - 0.8, 1.0, 0.0),
                     (-0.4, CY0, 0.0, -1.0), (8.4, CY0, 0.0, -1.0), (-0.4, CY1, 0.0, 1.0), (8.4, CY1, 0.0, 1.0)):
    K.buttress(x, y, nx, ny, 1.2, 1.5, Z0 + 5.6, steps=2, role='white', z0=Z0 - 0.3)

# the south porch: its stepped gable and niches, the round-arched portal; the sacristy to the north
PX0, PX1, PY = -6.5, -1.5, CY0 - 3.5
ZP = Z0 + 4.0
K.box('white', PX0, PY, PX1, CY0 + 0.1, Z0 - 0.3, ZP)
plinth_and_eaves(rect(PX0, PY, PX1, CY0), ZP)
K.prism_y('shingle', PY + 0.2, CY0 + 0.4, coursed_profile(PX0 - 0.45, PX1 + 0.45, ZP - 0.25, (PX0 + PX1) / 2, ZP + 3.3, 8, 0.12))
K.stepped_gable('white', PX0, PY, PX1, PY, ZP - 0.1, 3.6, steps=4, d0=-0.4, d1=0.25, coping='shingle')
for u, h in ((-1.4, 1.2), (-0.7, 1.9), (0.0, 2.5), (0.7, 1.9), (1.4, 1.2)):
    K.opening('niche', (PX0 + PX1) / 2 + u, PY - 0.25, ZP + 0.3, 0.42, h, 0.0, -1.0, 'pointed', 0.12)
K.portal((PX0 + PX1) / 2, PY, Z0, 1.5, 2.6, 0.0, -1.0, orders=2, shape='round', frame='white', inner='niche', door='door', step=0.35)
K.box('white', 4.0, CY1 - 0.1, 9.0, CY1 + 3.6, Z0 - 0.3, Z0 + 4.0)
plinth_and_eaves(rect(4.0, CY1, 9.0, CY1 + 3.6), Z0 + 4.0)
K.prism_x('shingle', 3.6, 9.4, coursed_profile(CY1 - 0.3, CY1 + 4.1, Z0 + 3.75, CY1 + 1.8, Z0 + 6.4, 7, 0.12))

# ------------------------------------------------------------------ the bell tower: tarred boards on a stone foot, its skirt roof, louvred belfry, flared spire, vane
TX, TY = 16.2, 0.5
K.box('stone', TX - 2.9, TY - 2.9, TX + 2.9, TY + 2.9, Z0 - 0.3, Z0 + 0.6)
K.box('tar', TX - 2.5, TY - 2.5, TX + 2.5, TY + 2.5, Z0 + 0.5, Z0 + 3.2)
K.hip('shingle', TX - 3.2, TY - 3.2, TX + 3.2, TY + 3.2, Z0 + 3.2, 2.6, over=0.0)
K.box('tar', TX - 1.7, TY - 1.7, TX + 1.7, TY + 1.7, Z0 + 3.0, Z0 + 12.0)
K.band('trim', rect(TX - 1.7, TY - 1.7, TX + 1.7, TY + 1.7), Z0 + 7.7, Z0 + 7.95, 0.12)
K.band('trim', rect(TX - 1.7, TY - 1.7, TX + 1.7, TY + 1.7), Z0 + 11.7, Z0 + 12.0, 0.25)
for nx, ny in ((0.0, -1.0), (0.0, 1.0), (-1.0, 0.0), (1.0, 0.0)):
    fx, fy = TX + nx * 1.7, TY + ny * 1.7
    K.opening('trim', fx, fy, Z0 + 8.6, 1.5, 2.4, nx, ny, 'round', 0.3)
    K.opening('louvre', fx, fy, Z0 + 8.8, 1.1, 2.0, nx, ny, 'round', 0.4)
K.opening('door', TX, TY - 2.5, Z0 + 0.5, 0.9, 1.9, 0.0, -1.0, 'rect', 0.3)
K.hip('shingle', TX - 2.3, TY - 2.3, TX + 2.3, TY + 2.3, Z0 + 12.0, 1.3, over=0.0)
K.hip('shingle', TX - 1.45, TY - 1.45, TX + 1.45, TY + 1.45, Z0 + 12.6, 6.6, over=0.0)
lathe('vaneBall', M['gold'], [(0.0, 0.0), (0.22 * S, 0.1 * S), (0.24 * S, 0.3 * S), (0.0, 0.5 * S)], PL.p(TX, TY, Z0 + 19.1), segs=12, smooth=True)
bar('vaneRod', M['iron'], PL.p(TX, TY, Z0 + 19.0), PL.p(TX, TY, Z0 + 20.8), 0.05 * S)
bar('vane', M['gold'], PL.p(TX, TY, Z0 + 20.4), PL.p(TX + 0.9, TY, Z0 + 20.4), 0.12 * S)


# ------------------------------------------------------------------ the churchyard: its fieldstone wall under a shingle coping, the gatehouse, gravestones
def wall_run(x0, y0, x1, y1):
    if abs(y1 - y0) < 0.1:
        a, b = min(x0, x1), max(x0, x1)
        K.box('stone', a - 0.4, y0 - 0.4, b + 0.4, y0 + 0.4, Z0 - 0.3, Z0 + 1.1)
        K.prism_x('shingle', a - 0.5, b + 0.5, [(y0 - 0.6, Z0 + 1.05), (y0 + 0.6, Z0 + 1.05), (y0, Z0 + 1.55)])
    else:
        a, b = min(y0, y1), max(y0, y1)
        K.box('stone', x0 - 0.4, a - 0.4, x0 + 0.4, b + 0.4, Z0 - 0.3, Z0 + 1.1)
        K.prism_y('shingle', a - 0.5, b + 0.5, [(x0 - 0.6, Z0 + 1.05), (x0 + 0.6, Z0 + 1.05), (x0, Z0 + 1.55)])


WX0, WX1, WY1 = -16.5, 20.0, 14.0
wall_run(WX0, WY0, GATE - 2.0, WY0)
wall_run(GATE + 2.0, WY0, WX1, WY0)
wall_run(WX0, WY0, WX0, WY1)
wall_run(WX1, WY0, WX1, 9.0)
wall_run(WX0, WY1, 14.0, WY1)
K.box('white', GATE - 2.0, WY0 - 1.4, GATE + 2.0, WY0 + 1.4, Z0 - 0.3, Z0 + 3.0)          # the gatehouse, its arch through it
K.band('stone', rect(GATE - 2.0, WY0 - 1.4, GATE + 2.0, WY0 + 1.4), Z0 - 0.3, Z0 + 0.45, 0.15)
K.hip('shingle', GATE - 2.0, WY0 - 1.4, GATE + 2.0, WY0 + 1.4, Z0 + 3.0, 2.4, over=0.5)
for ny in (-1.0, 1.0):
    K.opening('niche', GATE, WY0 + ny * 1.4, Z0, 2.0, 2.3, 0.0, ny, 'round', 0.3)
    K.opening('shade', GATE, WY0 + ny * 1.4, Z0, 1.6, 2.1, 0.0, ny, 'round', 0.36)
for j, (x, y) in enumerate(((-15.0, -8.8), (-12.6, -8.6), (-10.4, -8.9), (-8.4, -8.6), (0.6, -8.8), (2.8, -8.6), (5.0, -8.9), (7.4, -8.7),
                            (9.6, -8.8), (11.8, -8.6), (14.2, -8.9), (16.6, -8.6), (18.4, -8.8), (-15.0, -6.4), (-12.4, -6.6),
                            (13.8, -6.2), (18.6, -5.4), (13.9, 4.5), (18.6, 5.6), (-15.0, 0.0), (-15.0, 4.0), (-15.0, 8.0))):
    if j % 4 == 3:
        bar(f'cross{j}', M['iron'], PL.p(x, y, Z0), PL.p(x, y, Z0 + 1.2), 0.05 * S)
        bar(f'crossArm{j}', M['iron'], PL.p(x - 0.35, y, Z0 + 0.9), PL.p(x + 0.35, y, Z0 + 0.9), 0.05 * S)
    else:
        hw, hh = rng.uniform(0.3, 0.42), rng.uniform(0.6, 0.95)
        K.box('head', x - hw, y - 0.08, x + hw, y + 0.08, Z0 - 0.1, Z0 + hh)


# ------------------------------------------------------------------ the church cottages: Falu red boards, white corner boards and frames, painted doors, chimneys
def cottage(x, y, w, d, h, face, door, along_x=True):
    """A church cottage centred at (x, y), w long and d deep, h to the eaves, its long side with the door
    turned to `face` (+1 or -1, north or south when along x, east or west when along y)."""
    if along_x:
        x0, x1, y0, y1 = x - w / 2, x + w / 2, y - d / 2, y + d / 2
    else:
        x0, x1, y0, y1 = x - d / 2, x + d / 2, y - w / 2, y + w / 2
    K.box('stone', x0 - 0.12, y0 - 0.12, x1 + 0.12, y1 + 0.12, Z0 - 0.3, Z0 + 0.4)
    K.box('red', x0, y0, x1, y1, Z0 + 0.35, Z0 + h)
    for cx in (x0, x1):
        for cy in (y0, y1):
            K.box('trim', cx - 0.12, cy - 0.12, cx + 0.12, cy + 0.12, Z0 + 0.35, Z0 + h + 0.02)
    rise = d * 0.42
    if along_x:
        K.prism_x('red', x0, x1, [(y0, Z0 + h), (y1, Z0 + h), (y, Z0 + h + rise)])
        K.prism_x('roofX', x0 - 0.35, x1 + 0.35, [(y0 - 0.45, Z0 + h - 0.12), (y1 + 0.45, Z0 + h - 0.12), (y, Z0 + h + rise + 0.25)])
        for gx in (x0 - 0.36, x1 + 0.36):
            for gy in (y0 - 0.45, y1 + 0.45):
                bar(f'verge{gx:.1f}{gy:.1f}', M['gsTrim'], PL.p(gx, gy, Z0 + h - 0.1), PL.p(gx, y, Z0 + h + rise + 0.27), 0.08 * S)
        fy = y1 if face > 0 else y0
        K.box('trim', x0 - 0.35, fy - 0.05 * face, x1 + 0.35, fy + 0.5 * face, Z0 + h - 0.32, Z0 + h - 0.12)
        K.window(x0 + w * 0.25, fy, Z0 + 1.15, 0.8, 1.0, 0.0, face, 'rect', frame='trim', sill=True, bars=True, depth=0.25)
        K.window(x0 + w * 0.5, fy, Z0 + 1.15, 0.8, 1.0, 0.0, face, 'rect', frame='trim', sill=True, bars=True, depth=0.25)
        for t in (0.3, 0.7):
            K.window(x0 + w * t, y0 + y1 - fy, Z0 + 1.15, 0.8, 1.0, 0.0, -face, 'rect', frame='trim', sill=True, bars=True, depth=0.25)
        K.opening('trim', x0 + w * 0.78, fy, Z0 + 0.35, 1.1, 2.1, 0.0, face, 'rect', 0.24)
        K.opening(door, x0 + w * 0.78, fy, Z0 + 0.35, 0.85, 1.9, 0.0, face, 'rect', 0.3)
        K.box('stone', x0 + w * 0.78 - 0.6, fy, x0 + w * 0.78 + 0.6, fy + 0.6 * face, Z0 - 0.2, Z0 + 0.3)
        for gx, gn in ((x0, -1.0), (x1, 1.0)):
            K.window(gx, y, Z0 + h + 0.35, 0.55, 0.6, gn, 0.0, 'rect', frame='trim', sill=False, bars=True, depth=0.25)
        K.chimney(x0 + w * 0.62, y, Z0 + h + rise - 0.6, 1.5, w=0.7, role='white', cap='roofX')
    else:
        K.prism_y('red', y0, y1, [(x0, Z0 + h), (x1, Z0 + h), (x, Z0 + h + rise)])
        K.prism_y('roofY', y0 - 0.35, y1 + 0.35, [(x0 - 0.45, Z0 + h - 0.12), (x1 + 0.45, Z0 + h - 0.12), (x, Z0 + h + rise + 0.25)])
        for gy in (y0 - 0.36, y1 + 0.36):
            for gx in (x0 - 0.45, x1 + 0.45):
                bar(f'verge{gx:.1f}{gy:.1f}', M['gsTrim'], PL.p(gx, gy, Z0 + h - 0.1), PL.p(x, gy, Z0 + h + rise + 0.27), 0.08 * S)
        fx = x1 if face > 0 else x0
        K.window(fx, y0 + w * 0.25, Z0 + 1.15, 0.8, 1.0, face, 0.0, 'rect', frame='trim', sill=True, bars=True, depth=0.25)
        K.window(fx, y0 + w * 0.5, Z0 + 1.15, 0.8, 1.0, face, 0.0, 'rect', frame='trim', sill=True, bars=True, depth=0.25)
        for t in (0.3, 0.7):
            K.window(x0 + x1 - fx, y0 + w * t, Z0 + 1.15, 0.8, 1.0, -face, 0.0, 'rect', frame='trim', sill=True, bars=True, depth=0.25)
        K.opening('trim', fx, y0 + w * 0.78, Z0 + 0.35, 1.1, 2.1, face, 0.0, 'rect', 0.24)
        K.opening(door, fx, y0 + w * 0.78, Z0 + 0.35, 0.85, 1.9, face, 0.0, 'rect', 0.3)
        for gy, gn in ((y0, -1.0), (y1, 1.0)):
            K.window(x, gy, Z0 + h + 0.35, 0.55, 0.6, 0.0, gn, 'rect', frame='trim', sill=False, bars=True, depth=0.25)
        K.chimney(x, y0 + w * 0.62, Z0 + h + rise - 0.6, 1.5, w=0.7, role='white', cap='roofY')


DOORS = ('door', 'doorG', 'doorB')
for j, (x0, w) in enumerate(((-16.2, 4.6), (-10.8, 4.4), (-1.4, 5.0), (4.6, 5.2))):     # the row south of the lane, the way to the gate left open
    cottage(x0 + w / 2, -16.9, w, 4.2, 2.6 + 0.1 * (j % 3), -1, DOORS[j % 3])
for j, y in enumerate((-5.6, 0.4, 6.4)):              # the row west of the churchyard, facing its lane
    cottage(-21.0, y, rng.uniform(4.6, 5.4), 4.2, 2.6, 1, DOORS[(j + 1) % 3], along_x=False)


# ------------------------------------------------------------------ birches, people
def birch(name, x, y, h, r):
    p = PL.p(x, y, Z0)
    tree(name, p.x, p.y, h=h, r=r, z=p.z, mat='gsBirch')
    cylinder(name + 'Bark', M['gsBark'], r * 0.16, h * 0.5, (p.x, p.y, p.z), segs=10, r2=r * 0.1)


for j, (x, y) in enumerate(((-14.8, 11.5), (12.0, 12.0), (-9.0, 12.2), (19.5, -3.0), (11.8, -16.5), (-19.5, -10.0))):
    birch(f'birch{j}', x, y, 0.52, 0.16)
K.people([(GATE - 0.4, -13.2, Z0), (GATE + 0.6, -9.2, Z0), (-1.0, -12.6, Z0), (6.5, -13.4, Z0), (-12.0, -12.8, Z0), (2.0, -7.6, Z0),
          (-18.0, -2.0, Z0), (15.0, -2.6, Z0)], PL.people_scale() * 0.8, seed=5505)
K.build({'white': M['gsWhite'], 'niche': M['gsNiche'], 'shingle': M['gsShingle'], 'tar': M['gsTar'], 'red': M['gsRed'], 'trim': M['gsTrim'],
         'roofX': M['gsRoofX'], 'roofY': M['gsRoofY'], 'stone': M['gsStone'], 'louvre': M['gsLouvre'], 'glass': M['gsGlass'], 'head': M['gsHead'],
         'door': M['door'], 'doorG': M['gsDoorG'], 'doorB': M['gsDoorB'], 'shade': M['shadow']})

# turned so the south side, its porch and the cottages' lane face the camera
R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('gammelstad')
