# Lamu Old Town in the high-quality look (hq.py, parts.py), laid out in metres: the Swahili town on
# its channel. Along the stone quay and its steps down to the water, the waterfront row of coral-
# stone houses, lime-plastered white and cream or left in their grey-gold coral, with patches where
# the plaster has fallen and the coral shows, flat-roofed behind parapets with their coping over a
# moulded cornice, two and three storeys of differing heights; their famous carved doors, a thick
# frame with a carved band of bosses up and over it, a carved lintel band, and two leaves studded
# with brass, between the stone benches (barazas) where people sit; small windows in carved frames
# on stone sills, grilled with carved wood below and shuttered above; an upper loggia of arches
# looking out to sea, makuti-thatched shelters and a little room on the roof terraces, the narrow
# lanes running back between them; the square opening off the waterfront to the fort of 1813-21,
# its battlemented walls and corner towers with their string courses and arrow slits, the damp
# risen up the weathered foot of its walls, and its studded gate; behind, a white mosque and its
# minaret with a gallery and a pointed cap; palms over the rooftops; the wave edge along the quay;
# dhows in the channel, curved hulls of dark wood with a lighter top strake, the squared stern
# raised over its deck and the bow on its curved stem, the mast raked forward: one under its great
# lateen sail with its wake, one moored to bollards on the quay with its sail furled along the yard;
# rowing boats with their oars, tied to the quay and alongside the dhow; visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P lamu.py -- lamu-1024.png 1024 lamu.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.06, origin=(0.0, 2.0))
S = PL.S
QY = -11.0                                             # the quay's face; the channel before it
WATER = -1.3
FRONT = -7.0                                           # the waterfront houses' fronts
FX0, FX1, FY0, FY1, FH, TH = -4.5, 11.0, 0.5, 12.5, 9.6, 11.2   # the fort: its walls, their height, the towers'

M['lmWhite'] = cavity(material('lmWhite', '#f0ebe0', 0.9, vary='#e5dfd1', vary_scale=8, bump=0.15, bump_scale=200), 0.03, 0.55)
M['lmCream'] = cavity(material('lmCream', '#e9dcc0', 0.9, vary='#dccfb1', vary_scale=8, bump=0.15, bump_scale=200), 0.03, 0.55)
M['lmCoral'] = cavity(rubble('lmCoral', '#cbbd9d', '#a89a7c', 0.45, 0.3, S, vary='#d6c9aa'), 0.03, 0.5)
M['lmFort'] = cavity(material('lmFort', '#dcc28e', 0.9, vary='#d0b47f', vary_scale=8, bump=0.2, bump_scale=200), 0.03, 0.5)
M['lmTrim'] = cavity(material('lmTrim', '#f7f4ec', 0.75, vary='#efebe1', vary_scale=14), 0.02, 0.6)
M['lmDoor'] = cavity(material('lmDoor', '#5a3b24', 0.6, vary='#4d321e', vary_scale=30, bump=0.4, bump_scale=400), 0.02, 0.5)
M['lmCarve'] = cavity(material('lmCarve', '#7a5434', 0.6, vary='#8a6240', vary_scale=40, bump=0.6, bump_scale=500), 0.02, 0.5)
M['lmShutter'] = material('lmShutter', '#3f6e72', 0.6, vary='#4a7a7e', vary_scale=10)
M['lmShade'] = material('lmShade', '#2e2924', 0.9)
M['lmThatch'] = thatch('lmThatch', '#b59a64', '#8f7648')
M['lmPost'] = material('lmPost', '#6e5236', 0.7)
M['lmQuay'] = cavity(ashlar('lmQuay', '#a99f8c', '#cfc8ba', '#b5ab98', 0.7, 0.35, S), 0.03, 0.5)
M['lmPave'] = material('lmPave', '#cfc6b2', 0.9, vary='#c4bba6', vary_scale=40, bump=0.2, bump_scale=300)
M['lmSand'] = material('lmSand', '#ddcda6', 0.95, vary='#d2c196', vary_scale=30, bump=0.2, bump_scale=300)
M['lmDeep'] = material('lmDeep', '#2a5f86', 0.3)
M['lmHull'] = cavity(material('lmHull', '#5a3a21', 0.7, vary='#4f331d', vary_scale=20), 0.02, 0.6)
M['lmSail'] = material('lmSail', '#efe6d0', 0.8, vary='#e4d9bf', vary_scale=10)
M['lmCarveLight'] = cavity(material('lmCarveLight', '#a67d50', 0.6, vary='#b48a5b', vary_scale=40), 0.02, 0.5)
M['lmStud'] = material('lmStud', '#c9a862', 0.4, metallic=0.6)
M['lmFortFoot'] = cavity(material('lmFortFoot', '#b59b6c', 0.95, vary='#a58c5f', vary_scale=5, bump=0.3, bump_scale=200), 0.03, 0.5)
M['lmFortStain'] = material('lmFortStain', '#cbb07f', 0.95, vary='#c0a576', vary_scale=6, bump=0.2, bump_scale=200)
M['lmStrake'] = cavity(material('lmStrake', '#b08955', 0.7, vary='#a47d4b', vary_scale=20), 0.02, 0.6)
M['lmBoat'] = cavity(material('lmBoat', '#ebe6d8', 0.7, vary='#e1dccc', vary_scale=20), 0.02, 0.6)
M['lmRope'] = material('lmRope', '#9a8460', 0.9)
M['lmBollard'] = material('lmBollard', '#4a4641', 0.6)
M['lmFoam'] = material('lmFoam', '#f2f5f3', 0.6)
M['lmPalm'] = material('lmPalm', '#4f7f35', 0.7, vary='#5f8f3e', vary_scale=30)


# ------------------------------------------------------------------ the ground: the channel, the quay's paving, the square, the lanes
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def height_m(X, Y):
    if Y < QY - 0.2:
        return WATER
    return 0.0


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y < QY - 0.2:
        return 3
    if Y < FRONT or (-5.5 < X < 11.5 and Y < FY0):
        return 1
    return 2


land = ground_tile(lambda x, y: height_m(*plan_of(x, y)) * S, [M['lmSand'], M['lmPave'], M['lmSand'], M['water'], M['lmDeep']], pick,
                   rings=320, segs=960, side=lambda z, x, y: 4 if pick(z, 1.0, x, y) == 3 else pick(z, 1.0, x, y))
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def clipped(poly):
    """A plan outline cut to the base's circle, so the quay runs out to the rim and no further."""
    cut = clip_to_plinth([((x - PL.ox) * S, (y - PL.oy) * S) for x, y in poly], margin=0.008)
    return [(x / S + PL.ox, y / S + PL.oy) for x, y in cut]


# ------------------------------------------------------------------ the quay wall standing in the water, its steps down
K.solid('quay', clipped([(-30.0, QY - 0.6), (30.0, QY - 0.6), (30.0, QY + 0.3), (-30.0, QY + 0.3)]), WATER - 0.7, 0.15)
for sx in (-13.0, 3.0):
    prof = [(QY - 0.3 - 0.4 * 7, WATER - 0.7)]
    for i in range(7):
        prof += [(QY - 0.3 - 0.4 * (7 - i), WATER + 0.2 * (i + 1)), (QY - 0.3 - 0.4 * (6 - i), WATER + 0.2 * (i + 1))]
    K.prism_x('quay', sx - 1.2, sx + 1.2, prof + [(QY - 0.3, 0.05), (QY + 0.1, 0.05), (QY + 0.1, WATER - 0.7)])
    for s in (-1, 1):
        xa, xb = sorted((sx + s * 1.15, sx + s * 1.6))
        K.prism_x('quay', xa, xb, [(QY - 3.4, WATER - 0.7), (QY - 3.4, WATER + 0.3), (QY - 0.5, 0.3), (QY + 0.1, 0.3), (QY + 0.1, WATER - 0.7)])


# ------------------------------------------------------------------ the Swahili houses
def lamu_window(x, y, z, w, h, nx, ny, grille):
    """A small window in a carved wooden frame on a stone sill: on the ground floor a lattice grille
    of carved wood across it, above its pair of shutters folded back against the wall."""
    ux, uy = -ny, nx
    K.opening('carve', x, y, z - 0.15, w + 0.36, h + 0.3, nx, ny, 'rect', 0.3)
    K.opening('shade', x, y, z, w, h, nx, ny, 'rect', 0.36)
    K.relief('trim', x, y, nx, ny, -0.1, 0.28, [(-w / 2 - 0.3, z - 0.32), (w / 2 + 0.3, z - 0.32), (w / 2 + 0.3, z - 0.15), (-w / 2 - 0.3, z - 0.15)])
    if grille:
        for k in (1, 2, 3):
            u = w * (k / 4 - 0.5)
            K.opening('carveLight', x + ux * u, y + uy * u, z, 0.07, h, nx, ny, 'rect', 0.44)
        for k in (1, 2):
            K.opening('carveLight', x, y, z + h * k / 3 - 0.035, w, 0.07, nx, ny, 'rect', 0.5)
    else:
        for sd in (-1, 1):
            u = sd * (w / 2 + 0.2 + w / 4)
            K.opening('shutter', x + ux * u, y + uy * u, z, w / 2, h, nx, ny, 'rect', 0.26)


def carved_door(x, y0):
    """The carved door on a front facing -y: the thick frame of jambs and head with a carved band of
    bosses running up and over it, the lintel band above with its own carved row, and the two
    studded leaves set back in it."""
    for xa, xb in ((x - 1.25, x - 0.78), (x + 0.78, x + 1.25)):              # the jambs
        K.box('carve', xa, y0 - 0.32, xb, y0 + 0.05, 0.0, 2.85)
    K.box('carve', x - 1.25, y0 - 0.32, x + 1.25, y0 + 0.05, 2.85, 3.4)          # the head
    K.box('carve', x - 1.5, y0 - 0.42, x + 1.5, y0 + 0.05, 3.4, 3.85)            # the lintel band
    for k in range(8):                                                     # the carved band up the jambs
        z = 0.3 + 0.33 * k
        for sd in (-1, 1):
            K.box('carveLight', x + sd * 1.015 - 0.09, y0 - 0.38, x + sd * 1.015 + 0.09, y0 - 0.28, z, z + 0.18)
    for k in range(7):                                                     # and across the head
        u = -0.96 + 0.32 * k
        K.box('carveLight', x + u - 0.09, y0 - 0.38, x + u + 0.09, y0 - 0.28, 3.04, 3.22)
    for k in range(9):                                                     # the lintel's carved row
        u = -1.28 + 0.32 * k
        K.box('carveLight', x + u - 0.1, y0 - 0.48, x + u + 0.1, y0 - 0.38, 3.52, 3.73)
    K.box('door', x - 0.78, y0 - 0.14, x + 0.78, y0 + 0.05, 0.02, 2.85)         # the two leaves
    K.box('shade', x - 0.035, y0 - 0.19, x + 0.035, y0 - 0.1, 0.06, 2.8)         # where they meet
    for sd in (-1, 1):                                                     # their brass studs
        for c in (0.22, 0.56):
            for k in range(6):
                z = 0.35 + 0.42 * k
                K.box('stud', x + sd * c - 0.06, y0 - 0.21, x + sd * c + 0.06, y0 - 0.11, z, z + 0.12)


def patch(x, y0, u, z, rx, rz, seed):
    """A patch where the lime plaster has fallen and the coral stone shows, on a front facing -y."""
    r = random.Random(seed)
    pts = []
    for k in range(8):
        t = 2 * math.pi * k / 8
        f = r.uniform(0.7, 1.15)
        pts.append((u + rx * f * math.cos(t), z + rz * f * math.sin(t)))
    K.relief('coral', x, y0, 0.0, -1.0, -0.02, 0.035, pts)


def swahili(x0, x1, y0, y1, floors, storey, plaster, door=None, loggia=False, pavilion=False, room=False, seed=1):
    """A coral-stone house: flat roof behind a parapet with its coping over a moulded cornice; its
    carved door between two stone barazas; small windows, grilled below and shuttered above; with
    `loggia` a row of arches on its top floor; with `pavilion` a makuti-thatched shelter on its roof
    terrace; with `room` a small room built on the roof at the back; patches of bare coral stone
    where the plaster has weathered."""
    H = 0.2 + storey * floors
    outline = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box(plaster, x0, y0, x1, y1, -0.3, H)
    K.band(plaster, outline, H, H + 0.9, -0.3)                                # the parapet
    K.band('trim', [(x0 - 0.08, y0 - 0.08), (x1 + 0.08, y0 - 0.08), (x1 + 0.08, y1 + 0.08), (x0 - 0.08, y1 + 0.08)],
           H + 0.85, H + 1.02, -0.44)                                     # its coping
    K.band('trim', outline, H - 0.35, H - 0.05, 0.17)                         # the cornice
    if door is not None:
        carved_door(door, y0)
        for sd in (-1, 1):                                                 # the barazas
            xa, xb = sorted((door + sd * 1.3, door + sd * 2.9))
            xa, xb = max(xa, x0 + 0.15), min(xb, x1 - 0.15)
            K.box(plaster, xa, y0 - 0.6, xb, y0 + 0.05, -0.3, 0.5)
            K.box('trim', xa - 0.04, y0 - 0.68, xb + 0.04, y0 + 0.05, 0.45, 0.58)
    n = max(1, int((x1 - x0) / 2.2))
    for f in range(floors - (1 if loggia else 0)):                         # the windows on the front
        for k in range(n):
            x = x0 + (x1 - x0) * (k + 0.5) / n
            if f == 0 and door is not None and abs(x - door) < 2.3:
                continue
            if f == 0:
                lamu_window(x, y0, 1.5, 0.8, 0.9, 0.0, -1.0, True)
            else:
                lamu_window(x, y0, storey * f + 1.1, 0.8, 1.3, 0.0, -1.0, False)
    for f in range(floors):                                                # and on the side
        lamu_window(x0, (y0 + y1) / 2, storey * f + (1.5 if f == 0 else 1.1), 0.8, 0.9 if f == 0 else 1.3, -1.0, 0.0, f == 0)
    if loggia:
        m = max(2, int((x1 - x0) / 1.8))
        for k in range(m):
            x = x0 + (x1 - x0) * (k + 0.5) / m
            K.opening('trim', x, y0, storey * (floors - 1) + 0.5, 1.5, 2.6, 0.0, -1.0, 'round', 0.28)
            K.opening('shade', x, y0, storey * (floors - 1) + 0.5, 1.15, 2.4, 0.0, -1.0, 'round', 0.34)
    if plaster != 'coral':
        patch(x0, y0, 0.65, 0.95, 0.45, 0.28, seed)
        patch(x0, y0, (x1 - x0) * 0.5, H - 0.8, 0.5, 0.22, seed + 1)
    if pavilion:
        px0, px1, py0, py1 = x0 + 0.8, x1 - 0.8, y0 + 0.8, min(y1 - 0.8, y0 + 4.5)
        for px, py in ((px0, py0), (px1, py0), (px1, py1), (px0, py1)):
            K.box('post', px - 0.1, py - 0.1, px + 0.1, py + 0.1, H - 0.1, H + 2.55)
        K.hip('thatch', px0, py0, px1, py1, H + 2.5, 1.5, over=0.5)
    if room:
        rx0, rx1, ry0 = x0 + 0.4, x0 + 3.0, y0 + 3.0
        K.box(plaster, rx0, ry0, rx1, y1 - 0.5, H - 0.1, H + 2.6)
        K.band('trim', [(rx0, ry0), (rx1, ry0), (rx1, y1 - 0.5), (rx0, y1 - 0.5)], H + 2.35, H + 2.6, 0.12)
        lamu_window((rx0 + rx1) / 2, ry0, H + 1.0, 0.7, 0.9, 0.0, -1.0, False)


swahili(-21.5, -16.0, FRONT, -0.5, 3, 3.45, 'white', door=-18.8, pavilion=True, seed=11)
swahili(-14.6, -9.8, FRONT, -0.5, 3, 3.15, 'coral', door=-12.2, loggia=True, seed=21)
swahili(-9.8, -5.5, FRONT, -0.5, 2, 3.4, 'cream', door=-7.6, room=True, seed=31)
swahili(11.5, 16.5, FRONT, -0.5, 2, 3.05, 'white', door=13.6, loggia=True, seed=41)
swahili(17.7, 22.0, FRONT, -0.5, 3, 3.6, 'cream', door=19.8, pavilion=True, seed=51)
swahili(-20.0, -14.0, 1.0, 7.0, 3, 3.3, 'cream', door=-17.0, seed=61)
swahili(-13.5, -6.0, 1.0, 7.5, 2, 3.55, 'white', door=-9.5, pavilion=True, seed=71)

# ------------------------------------------------------------------ the fort: battlemented walls, corner towers, the arched gate
rim = [(FX0, FY0), (FX1, FY0), (FX1, FY1), (FX0, FY1)]
K.box('fort', FX0, FY0, FX1, FY1, -0.3, FH)
K.band('fortFoot', rim, -0.3, 1.2, 0.15)                                    # the weathered foot of the walls
K.band('trim', rim, 4.6, 4.8, 0.1)                                         # the string course
K.band('trim', rim, FH - 0.6, FH - 0.35, 0.12)                             # and the course under the battlements
for tx, ty in rim:                                                         # the towers, standing out at the corners
    xa, xb = sorted((tx - math.copysign(3.0, tx - 3.25), tx + math.copysign(0.4, tx - 3.25)))
    ya, yb = sorted((ty - math.copysign(3.0, ty - 6.5), ty + math.copysign(0.4, ty - 6.5)))
    K.box('fort', xa, ya, xb, yb, -0.3, TH)
    square = [(xa, ya), (xb, ya), (xb, yb), (xa, yb)]
    K.band('fortFoot', square, -0.3, 1.45, 0.12)
    K.band('trim', square, 4.55, 4.85, 0.1)
    K.band('trim', square, TH - 0.6, TH - 0.35, 0.12)
    for (ax, ay), (bx, by) in (((xa, ya), (xb, ya)), ((xb, ya), (xb, yb)), ((xb, yb), (xa, yb)), ((xa, yb), (xa, ya))):
        for k in range(3):
            mx, my = ax + (bx - ax) * (k * 2 + 1) / 6, ay + (by - ay) * (k * 2 + 1) / 6
            K.box('fort', mx - 0.3, my - 0.3, mx + 0.3, my + 0.3, TH - 0.1, TH + 0.75)
for (ax, ay), (bx, by) in (((FX0 + 2.6, FY0), (FX1 - 2.6, FY0)), ((FX1, FY0 + 2.6), (FX1, FY1 - 2.6)),
                           ((FX1 - 2.6, FY1), (FX0 + 2.6, FY1)), ((FX0, FY1 - 2.6), (FX0, FY0 + 2.6))):   # the merlons between them
    n = round(math.hypot(bx - ax, by - ay) / 1.3)
    for k in range(n):
        mx, my = ax + (bx - ax) * (k + 0.5) / n, ay + (by - ay) * (k + 0.5) / n
        K.box('fort', mx - 0.32, my - 0.32, mx + 0.32, my + 0.32, FH - 0.1, FH + 0.8)
K.opening('trim', 3.25, FY0, 0.0, 3.8, 5.3, 0.0, -1.0, 'round', 0.5)
K.opening('door', 3.25, FY0, 0.0, 2.6, 4.5, 0.0, -1.0, 'round', 0.62)
for k in range(6):                                                         # the gate's studs and the meeting of its leaves
    for c in (-0.95, -0.4, 0.4, 0.95):
        K.box('stud', 3.25 + c - 0.07, FY0 - 0.39, 3.25 + c + 0.07, FY0 - 0.28, 0.5 + 0.55 * k, 0.64 + 0.55 * k)
K.box('shade', 3.21, FY0 - 0.36, 3.29, FY0 - 0.28, 0.1, 4.35)
for x, y, nx, ny, z in ((FX0 + 1.3, FY0 - 0.4, 0.0, -1.0, 3.0), (FX0 + 1.3, FY0 - 0.4, 0.0, -1.0, 7.2),
                        (FX1 - 1.3, FY0 - 0.4, 0.0, -1.0, 3.0), (FX1 - 1.3, FY0 - 0.4, 0.0, -1.0, 7.2),
                        (FX0 - 0.4, FY0 + 1.3, -1.0, 0.0, 3.0), (FX0 - 0.4, FY0 + 1.3, -1.0, 0.0, 7.2),
                        (FX0 - 0.4, FY1 - 1.3, -1.0, 0.0, 3.0), (FX0 - 0.4, FY1 - 1.3, -1.0, 0.0, 7.2),
                        (0.75, FY0, 0.0, -1.0, 7.6), (3.25, FY0, 0.0, -1.0, 7.6), (5.75, FY0, 0.0, -1.0, 7.6),
                        (FX0, 6.5, -1.0, 0.0, 7.6)):            # the arrow slits
    K.opening('trim', x, y, z - 0.12, 0.5, 1.35, nx, ny, 'rect', 0.12)
    K.opening('shade', x, y, z, 0.2, 1.1, nx, ny, 'rect', 0.16)


def stain(x, y, nx, ny, u0, u1, seed):
    """The damp risen up a wall from its foot, its top edge ragged, on the face from u0 to u1."""
    r = random.Random(seed)
    m = max(2, int((u1 - u0) / 0.7))
    top = [(u0 + (u1 - u0) * k / m, 1.75 + 0.3 * math.sin(k * 1.7 + seed) + r.uniform(-0.15, 0.15)) for k in range(m + 1)]
    K.relief('fortStain', x, y, nx, ny, -0.02, 0.05, [(u0, 0.6)] + top + [(u1, 0.6)])


stain(FX0 - 0.4, FY0 - 0.4, 0.0, -1.0, 0.05, 3.35, 3)                       # the south-west tower's two faces
stain(FX0 - 0.4, FY0 - 0.4, -1.0, 0.0, -3.35, -0.05, 4)
stain(FX0 + 3.0, FY0, 0.0, -1.0, 0.05, 1.25 - FX0 - 3.0, 5)                 # the front wall, either side of the gate
stain(5.25, FY0, 0.0, -1.0, 0.0, FX1 - 3.0 - 5.3, 6)
stain(FX1 - 3.0, FY0 - 0.4, 0.0, -1.0, 0.05, 3.35, 7)                       # the south-east tower
stain(FX0, FY0 + 3.0, -1.0, 0.0, -(FY1 - FY0 - 6.0) + 0.05, -0.05, 8)        # the west wall
stain(FX0 - 0.4, FY1 - 3.0, -1.0, 0.0, -3.35, -0.05, 9)                     # the north-west tower
for s in (-1, 1):                                                          # the benches by the gate
    xa, xb = sorted((3.25 + s * 2.1, 3.25 + s * 4.2))
    K.box('trim', xa, FY0 - 0.65, xb, FY0 + 0.05, -0.3, 0.5)
for z in (2.2, 6.4):
    for x in (-0.2, 6.7) if z < 4 else (-0.2, 1.7, 4.8, 6.7):
        K.window(x, FY0, z, 0.7, 1.0, 0.0, -1.0, frame='trim', glass='shade', sill=False)
    for y in (5.0, 8.0):
        K.window(FX0, y, z, 0.7, 1.0, -1.0, 0.0, frame='trim', glass='shade', sill=False)

# ------------------------------------------------------------------ the mosque and its minaret
MX0, MX1, MY0, MY1 = 13.0, 20.0, 3.5, 10.0
K.box('white', MX0, MY0, MX1, MY1, -0.3, 6.0)
K.band('white', [(MX0, MY0), (MX1, MY0), (MX1, MY1), (MX0, MY1)], 6.0, 6.6, -0.25)
for y in (5.5, 8.0):
    K.opening('trim', MX0, y, 1.0, 1.3, 2.8, -1.0, 0.0, 'pointed', 0.26)
    K.opening('shade', MX0, y, 1.1, 1.0, 2.6, -1.0, 0.0, 'pointed', 0.32)
lathe('lmMinaret', M['lmWhite'], [(r * S, z * S) for r, z in ((1.4, -0.3), (1.4, 5.0), (1.2, 5.3), (1.12, 13.0), (1.7, 13.2), (1.7, 13.75), (1.0, 13.85),
                                                             (0.95, 16.0), (1.15, 16.2), (1.15, 16.45), (1.0, 16.55), (0.9, 17.0), (0.6, 18.0),
                                                             (0.15, 18.8), (0.05, 19.6))], PL.p(14.2, 4.8, 0.0), segs=32)

# ------------------------------------------------------------------ palms over the roofs, the dhows, visitors
for k, (x, y, h) in enumerate(((-17.5, 9.5, 12.5), (-3.5, 15.5, 11.0), (12.5, 13.5, 11.5), (21.0, 2.8, 12.0))):
    K.palm(x, y, h, name=f'coconut{k}')


def skin(role, rings):
    """Joins outline rings (x, y, z points in metres) into one solid, its two end rings capped."""
    bm = K.bm(role)
    vs = [[bm.verts.new(PL.p(*q)) for q in ring] for ring in rings]
    n = len(rings[0])
    for a, b in zip(vs, vs[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(vs[0][::-1])
    bm.faces.new(vs[-1])


def sheer(t):
    """The height of the gunwale along a hull, stern (0) to bow (1), in hull depths: the raised
    stern, the low waist, the bow rising again."""
    if t < 0.3:
        return 1.0 + 0.55 * ((0.3 - t) / 0.3) ** 2
    return 1.0 + 0.35 * ((t - 0.3) / 0.7) ** 2


def keel(t):
    """How far the bottom rises off the keel line: a little under the square stern, and up the
    curved stem to the bow."""
    if t < 0.2:
        return 0.25 * ((0.2 - t) / 0.2) ** 2
    return 0.85 * max(0.0, (t - 0.6) / 0.4) ** 2


def breadth(t):
    """The half-beam along a hull, as a share of the widest: broad at the transom, narrowing to the
    pointed bow."""
    if t < 0.4:
        return 1.0 - 0.2 * ((0.4 - t) / 0.4) ** 2
    return max(0.04, 1.0 - ((t - 0.4) / 0.6) ** 2)


def hull(x, y, length, beam, depth, heading, z0, dark, light):
    """A wooden hull, stern to bow along `heading`: the planking up to the light top strake, open
    inside to its floor, and the transom board across the squared stern. Returns the function that
    places a point given along the hull, across it and up."""
    ca, sa = math.cos(heading), math.sin(heading)

    def at(a, c, z):
        return (x + a * ca - c * sa, y + a * sa + c * ca, z)

    floor_z = z0 + 0.45 * depth
    low, left, right, top_l, top_r = [], [], [], [], []
    for k in range(17):
        t = k / 16
        a = (t - 0.5) * length
        b = beam / 2 * breadth(t)
        top = z0 + depth * sheer(t)
        bot = z0 + depth * keel(t)
        st = top - 0.22 * depth
        fl = max(floor_z, bot + 0.12 * depth)                              # the floor, rising up the stem
        h = fl - bot
        low.append([at(a, c, z) for c, z in ((-b, fl), (-0.97 * b, bot + 0.55 * h), (-0.75 * b, bot + 0.15 * h), (0.0, bot),
                                              (0.75 * b, bot + 0.15 * h), (0.97 * b, bot + 0.55 * h), (b, fl))])
        for ring, sd in ((left, -1), (right, 1)):
            ring.append([at(a, sd * c, z) for c, z in ((b, fl), (b, st), (0.86 * b, st), (0.86 * b, fl))])
        for ring, sd in ((top_l, -1), (top_r, 1)):
            ring.append([at(a, sd * c, z) for c, z in ((1.03 * b, st - 0.04), (1.03 * b, top), (0.84 * b, top), (0.84 * b, st - 0.04))])
    skin(dark, low)
    skin(dark, left)
    skin(dark, right)
    skin(light, top_l)
    skin(light, top_r)
    b0, a0 = 0.84 * beam / 2 * breadth(0.0), -0.5 * length
    skin(light, [[at(a0 + 0.02, c, z) for c, z in ((-b0, floor_z), (-b0, z0 + depth * sheer(0.0) - 0.03), (b0, z0 + depth * sheer(0.0) - 0.03), (b0, floor_z))],
                 [at(a0 + 0.16, c, z) for c, z in ((-b0, floor_z), (-b0, z0 + depth * sheer(0.0) - 0.03), (b0, z0 + depth * sheer(0.0) - 0.03), (b0, floor_z))]])
    return at


def rope(p0, p1, sag):
    """A mooring line between two points, sagging in the middle."""
    mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2 - sag)
    bar('lmRope', M['lmRope'], PL.p(*p0), PL.p(*mid), 0.07 * S)
    bar('lmRope', M['lmRope'], PL.p(*mid), PL.p(*p1), 0.07 * S)


def bollard(x, y):
    lathe('lmBollard', M['lmBollard'], [(r * S, z * S) for r, z in ((0.22, 0.0), (0.2, 0.42), (0.3, 0.5), (0.3, 0.6), (0.02, 0.64))],
          PL.p(x, y, 0.15), segs=16)


def dhow(x, y, length, heading, sailing):
    """A dhow: its curved hull with the raised squared stern and its deck, the pointed bow on its
    raked stem; the mast raked forward; the long lateen yard with its great sail set from it, or
    furled along it."""
    depth, beam = 0.115 * length, 0.27 * length
    z0 = WATER - 0.35 * depth
    at = hull(x, y, length, beam, depth, heading, z0, 'hull', 'strake')
    deck = z0 + depth
    a0, a1 = -0.5 * length + 0.1, -0.35 * length                           # the deck over the raised stern
    w = 0.82 * beam / 2 * breadth(0.0)
    skin('strake', [[at(a0, c, z) for c, z in ((-w, z0 + 0.45 * depth), (-w, deck + 0.08 * depth), (w, deck + 0.08 * depth), (w, z0 + 0.45 * depth))],
                    [at(a1, c, z) for c, z in ((-w, z0 + 0.45 * depth), (-w, deck + 0.08 * depth), (w, deck + 0.08 * depth), (w, z0 + 0.45 * depth))]])
    m0, m1 = at(0.12 * length, 0.0, z0 + 0.5 * depth), at(0.19 * length, 0.0, deck + 0.32 * length)
    bar('lmMast', M['lmPost'], PL.p(*m0), PL.p(*m1), 0.2 * S)
    if sailing:
        bar('lmYard', M['lmPost'], PL.p(*at(0.53 * length, 0.3, deck + 0.07 * length)), PL.p(*at(-0.5 * length, 0.3, deck + 0.62 * length)), 0.13 * S)
        sail = [(0.47 * length, deck + 0.1 * length), (-0.45 * length, deck + 0.585 * length), (-0.36 * length, deck + 0.1 * length), (0.05 * length, deck + 0.06 * length)]
        skin('sail', [[at(a, 0.42, z) for a, z in sail], [at(a, 0.48, z) for a, z in sail]])
        for a, z in sail[2:]:                                              # its sheets down to the hull
            bar('lmSheet', M['lmRope'], PL.p(*at(a, 0.45, z)), PL.p(*at(a * 0.95, 0.6 * beam / 2, z0 + depth * sheer(a / length + 0.5))), 0.05 * S)
    else:
        bar('lmYard', M['lmPost'], PL.p(*at(0.45 * length, 0.0, deck + 0.12 * length)), PL.p(*at(-0.45 * length, 0.0, deck + 0.3 * length)), 0.13 * S)
        bar('lmFurled', M['lmSail'], PL.p(*at(0.32 * length, 0.0, deck + 0.13 * length)), PL.p(*at(-0.32 * length, 0.0, deck + 0.27 * length)), 0.42 * S)
    return at


def rowboat(x, y, length, heading, bow_to):
    """A small rowing boat, open, with its thwarts and a pair of oars laid along it, its painter
    tied to the quay or to a dhow."""
    depth = 0.17 * length
    z0 = WATER - 0.3 * depth
    at = hull(x, y, length, 0.36 * length, depth, heading, z0, 'boat', 'shutter')
    for a in (-0.15 * length, 0.18 * length):
        b = 0.86 * 0.18 * length * breadth(a / length + 0.5)
        skin('strake', [[at(a - 0.15, c, z) for c, z in ((-b, z0 + 0.75 * depth), (-b, z0 + 0.86 * depth), (b, z0 + 0.86 * depth), (b, z0 + 0.75 * depth))],
                        [at(a + 0.15, c, z) for c, z in ((-b, z0 + 0.75 * depth), (-b, z0 + 0.86 * depth), (b, z0 + 0.86 * depth), (b, z0 + 0.75 * depth))]])
    for c in (-0.2, 0.2):
        bar('lmOar', M['lmPost'], PL.p(*at(-0.38 * length, c, z0 + 0.92 * depth)), PL.p(*at(0.36 * length, c * 0.6, z0 + 0.92 * depth)), 0.07 * S)
    rope(at(0.5 * length, 0.0, z0 + depth * sheer(1.0)), bow_to, 0.35)


# ------------------------------------------------------------------ the water: the wave edge along the quay, the dhows, the rowing boats
wave = [(-30.0, QY - 0.45)] + [(X, QY - 1.05 - 0.22 * math.sin(X * 1.3) - 0.1 * math.sin(X * 3.1)) for X in [x * 0.5 for x in range(-60, 61)]] + [(30.0, QY - 0.45)]
K.solid('foam', clipped(wave[::-1]), WATER - 0.04, WATER + 0.04)
for sx in (-13.0, 3.0):
    K.box('foam', sx - 1.75, QY - 3.85, sx + 1.75, QY - 3.3, WATER - 0.04, WATER + 0.04)
sail_at = dhow(-5.0, -18.0, 13.5, math.radians(172.0), True)
for sd in (-1, 1):                                                         # its wake
    K.solid('foam', [sail_at(-6.6, sd * 1.0, 0)[:2], sail_at(-8.8, sd * 1.8, 0)[:2], sail_at(-8.6, sd * 1.45, 0)[:2]], WATER - 0.04, WATER + 0.03)
moor_at = dhow(11.0, -13.9, 10.5, 0.0, False)
bollard(5.4, QY - 0.25)
bollard(16.6, QY - 0.25)
rope(moor_at(-5.0, 0.0, WATER + 0.9), (5.4, QY - 0.25, 0.7), 0.5)
rope(moor_at(5.2, 0.0, WATER + 0.9), (16.6, QY - 0.25, 0.7), 0.5)
rowboat(-17.0, -12.9, 3.8, 0.0, (-15.4, QY - 0.55, 0.1))
rowboat(-8.8, -12.9, 4.2, math.radians(6.0), (-7.0, QY - 0.55, 0.1))
rowboat(12.6, -16.7, 3.6, 0.0, moor_at(3.8, -1.2, WATER + 1.0))                # tied alongside the moored dhow
K.people([(-17.0, -8.6), (-8.0, -9.8), (-1.5, -8.2), (6.0, -9.0), (15.0, -8.4), (0.5, -3.0), (6.8, -1.2), (-12.6, -7.8)], PL.people_scale(), seed=51100199)
K.build({'white': M['lmWhite'], 'cream': M['lmCream'], 'coral': M['lmCoral'], 'fort': M['lmFort'], 'trim': M['lmTrim'], 'door': M['lmDoor'],
         'carve': M['lmCarve'], 'shutter': M['lmShutter'], 'shade': M['lmShade'], 'thatch': M['lmThatch'], 'post': M['lmPost'],
         'quay': M['lmQuay'], 'sail': M['lmSail'], 'palm': M['lmPalm'], 'glass': M['lmShade'], 'carveLight': M['lmCarveLight'],
         'stud': M['lmStud'], 'fortFoot': M['lmFortFoot'], 'fortStain': M['lmFortStain'], 'hull': M['lmHull'], 'strake': M['lmStrake'],
         'boat': M['lmBoat'], 'foam': M['lmFoam']})

R = Matrix.Rotation(math.radians(-15.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('lamu')
