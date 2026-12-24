# Eladio Dieste's Church of Christ the Worker (Iglesia de Cristo Obrero), Atlántida, Uruguay (1958-60), in
# the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: the nave all of bare brick, its
# side walls ruled surfaces running from a straight line at the ground to a waving line at the top, the
# roof of Gaussian vaults rising and falling in waves across it, deepest in the middle of the span; the
# flat brick front with its framed doorway and the great window of small amber onyx panes above it; the
# little windows high in the side walls; the free-standing bell tower beside it, a cylinder of open,
# pierced brickwork with its stair inside; the lawn, the path to the door, the street, the trees, people.
# Run: blender -b --factory-startup -P eladio-dieste-church.py -- eladio-dieste-church-1024.png 1024 eladio-dieste-church.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood

setup()
rng = random.Random(1958)
PL = Plan(0.058, origin=(1.5, -2.0))
S = PL.S
M['dcGrass'] = material('dcGrass', '#7aa34c', 0.9, vary='#6c9644', vary_scale=6, bump=0.3, bump_scale=400)
bpy.data.objects['turf'].data.materials[0] = M['dcGrass']   # hq.py paints the rim as the ground meeting it
M['dcBrick'] = cavity(material('dcBrick', '#b9603d', 0.85, vary='#a5553a', vary_scale=60, bump=0.3, bump_scale=900), 0.03, 0.5)
M['dcBrickDark'] = cavity(material('dcBrickDark', '#9c4f33', 0.85, vary='#8e472e', vary_scale=60, bump=0.3, bump_scale=900), 0.03, 0.5)
M['dcOnyx'] = material('dcOnyx', '#e0a85a', 0.35, vary='#c98d45', vary_scale=30)
M['dcDoor'] = material('dcDoor', '#4a3324', 0.7)
M['dcDark'] = material('dcDark', '#2a221c', 0.95)
M['dcPath'] = material('dcPath', '#cfc6b4', 0.9, vary='#beb4a1', vary_scale=60, bump=0.2, bump_scale=600)
M['dcStreet'] = material('dcStreet', '#7f7c76', 0.85, vary='#75726c', vary_scale=40, bump=0.2, bump_scale=500)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

HW, Y0, Y1 = 8.0, -16.0, 16.0                        # the nave's half-width at the ground, its front and back
LAM = 4.0                                            # a wave's length along the nave


def wave(y):
    return math.sin(2 * math.pi * (y - Y0) / LAM)


def half_w(y):
    """The walls' half-width at their top: waving in and out."""
    return HW + 0.45 * wave(y + LAM / 4)


def roof_z(u, y):
    """The vaults' top at u (-1 to 1 across the nave) and y: the waves deepest in mid-span."""
    a = 0.22 + 0.62 * (1 - u * u)
    return 7.0 + 0.45 * (1 - u * u) + a * wave(y)


# ------------------------------------------------------------------ the roof of Gaussian vaults
NU, NV, TH, OV = 24, 128, 0.2, 0.25
bm = K.bm('brick')
top, bot = [], []
for j in range(NV + 1):
    y = Y0 - OV + (Y1 - Y0 + 2 * OV) * j / NV
    hw = half_w(y) + OV
    top.append([bm.verts.new(PL.p(hw * (-1 + 2 * i / NU), y, roof_z(-1 + 2 * i / NU, y))) for i in range(NU + 1)])
    bot.append([bm.verts.new(PL.p(hw * (-1 + 2 * i / NU), y, roof_z(-1 + 2 * i / NU, y) - TH)) for i in range(NU + 1)])
for j in range(NV):
    for i in range(NU):
        bm.faces.new((top[j][i], top[j][i + 1], top[j + 1][i + 1], top[j + 1][i]))
        bm.faces.new((bot[j][i], bot[j + 1][i], bot[j + 1][i + 1], bot[j][i + 1]))
for j in range(NV):                                  # its long edges
    for i in (0, NU):
        bm.faces.new((top[j][i], top[j + 1][i], bot[j + 1][i], bot[j][i]))
for j in (0, NV):                                    # its ends
    for i in range(NU):
        bm.faces.new((top[j][i], bot[j][i], bot[j][i + 1], top[j][i + 1]))

# ------------------------------------------------------------------ the ruled side walls, the front and back walls
WT = 0.3
for s in (-1, 1):
    bm = K.bm('brick')
    rows = []
    for j in range(NV + 1):
        y = Y0 + (Y1 - Y0) * j / NV
        zt = roof_z(s * 1.0, y) - TH * 0.5
        xt = s * half_w(y)
        rows.append([bm.verts.new(PL.p(s * HW, y, -0.3)), bm.verts.new(PL.p(xt, y, zt)), bm.verts.new(PL.p(xt - s * WT, y, zt)), bm.verts.new(PL.p(s * (HW - WT), y, -0.3))])
    for j in range(NV):
        for k in range(4):
            q = (k + 1) % 4
            bm.faces.new((rows[j][k], rows[j][q], rows[j + 1][q], rows[j + 1][k]))
    bm.faces.new(rows[0])
    bm.faces.new(list(reversed(rows[-1])))
    for j in range(2, 16):                           # the little windows high in the wall
        y = Y0 + 2.0 * j - 1.0
        if Y0 + 1.5 < y < Y1 - 1.5:
            hz = HW + (half_w(y) - HW) * 5.0 / 7.0
            K.opening('onyx', s * hz, y, 4.6, 0.45, 0.6, float(s), 0.0, 'rect', 0.5)
for y, ny in ((Y0, -1.0), (Y1, 1.0)):                # the end walls, their tops following the vaults
    prof = [(-HW, -0.3), (HW, -0.3)] + [(half_w(y) * (1 - 2 * i / NU), roof_z(1 - 2 * i / NU, y) - 0.05) for i in range(NU + 1)]
    K.relief('brick', 0.0, y, 0.0, ny, -WT, 0.0, prof)
K.relief('brickDark', 0.0, Y0, 0.0, -1.0, 0.0, 0.25, [(-2.3, -0.3), (2.3, -0.3), (2.3, 4.0), (-2.3, 4.0)])          # the doorway's brick frame
K.opening('door', 0.0, Y0, 0.0, 3.2, 3.5, 0.0, -1.0, 'rect', 0.6)
K.relief('brickDark', 0.0, Y0, 0.0, -1.0, 0.0, 0.2, [(-3.4, 4.5), (3.4, 4.5), (3.4, 7.0), (-3.4, 7.0)])            # the great window's frame
for i in range(10):
    for j in range(4):
        K.opening('onyx', -2.85 + 0.633 * i, Y0, 4.75 + 0.56 * j, 0.5, 0.44, 0.0, -1.0, 'rect', 0.5)
K.box('path', -3.0, Y0 - 2.2, 3.0, Y0 - 0.05, -0.2, 0.18)                                                         # the step at the door

# ------------------------------------------------------------------ the bell tower of pierced brickwork
TX, TY, TR, NC, NB = -11.5, -19.5, 1.7, 30, 14
K.box('brickDark', TX - 2.0, TY - 2.0, TX + 2.0, TY + 2.0, -0.2, 0.25)
lathe('dcTowerFoot', M['dcBrick'], [(TR * S, 0.0), (TR * S, 1.2 * S), ((TR - 0.3) * S, 1.2 * S), ((TR - 0.3) * S, 0.0)], PL.p(TX, TY, 0.2), segs=40)
for c in range(NC):
    z = 1.4 + 0.46 * c
    for b in range(NB):
        a = 2 * math.pi * (b + 0.5 * (c % 2)) / NB
        K.turned_box('brick', TX + (TR - 0.12) * math.cos(a), TY + (TR - 0.12) * math.sin(a), 0.5, 0.26, z, z + 0.36, a + math.pi / 2)
ZTT = 1.4 + 0.46 * NC
lathe('dcTowerTop', M['dcBrick'], [(TR * S, 0.0), (TR * S, 0.5 * S), ((TR - 0.3) * S, 0.5 * S), ((TR - 0.3) * S, 0.0)], PL.p(TX, TY, ZTT - 0.1), segs=40)
for k in range(28):                                  # the stair winding up inside
    a = 2 * math.pi * k / 9
    z = 0.4 + (ZTT - 1.4) * k / 28
    K.turned_box('brickDark', TX + 0.7 * math.cos(a), TY + 0.7 * math.sin(a), 1.1, 0.5, z, z + 0.15, a + math.pi / 2)
tube('dcStairPost', M['dcBrickDark'], [PL.p(TX, TY, 0.2), PL.p(TX, TY, ZTT)], 0.18 * S)
K.blob('bell', TX, TY, ZTT - 1.6, 0.45, 1.2)

# ------------------------------------------------------------------ the lawn, the path, the street, trees, people
slab('dcPath', M['dcPath'], [PL.xy(x, y) for x, y in ((-1.6, -23.0), (1.6, -23.0), (1.6, Y0 - 2.2), (-1.6, Y0 - 2.2))], G - 0.002, G + 0.0015, margin=0.006, ground=False)
slab('dcPath2', M['dcPath'], [PL.xy(x, y) for x, y in ((TX + 1.8, -22.0), (-1.4, -22.0), (-1.4, -20.6), (TX + 1.8, -20.6))], G - 0.002, G + 0.0015, margin=0.006, ground=False)
slab('dcStreet', M['dcStreet'], [PL.xy(x, y) for x, y in ((-60.0, -27.4), (60.0, -27.4), (60.0, -23.0), (-60.0, -23.0))], G - 0.003, G, margin=0.006, ground=False)


def keep_clear(x, y, r):
    xm, ym = x / S + PL.ox, y / S + PL.oy
    m = r / S + 1.2
    return (-HW - 1.0 - m < xm < HW + 1.0 + m and Y0 - 3.0 - m < ym < Y1 + 1.0 + m) or ym < -22.5 + m or math.hypot(xm - TX, ym - TY) < 3.0 + m or (abs(xm) < 2.5 + m and ym < Y0)


wood(area=[(-1.5, -0.2), (1.5, -0.2), (1.5, 1.5), (-1.5, 1.5)], kind='broadleaf', size=0.13, cap=40, seed=19, avoid=keep_clear, gaps=0.3)
wood(area=(1.15, -0.55, 0.35), kind='broadleaf', size=0.12, cap=8, seed=20, avoid=keep_clear)
K.people([(0.6, -20.0), (-0.8, -22.5), (1.0, -21.4), (-8.5, -21.0), (4.5, -19.0), (-3.0, -18.5), (7.0, -25.2)], PL.people_scale(exaggerate=1.5), seed=1958)

K.build({'brick': M['dcBrick'], 'brickDark': M['dcBrickDark'], 'onyx': M['dcOnyx'], 'door': M['dcDoor'], 'path': M['dcPath'], 'bell': M['bronze']})

R = Matrix.Rotation(math.radians(12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('eladio-dieste-church')
