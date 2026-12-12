# The Trinity Lavra of St Sergius at Sergiev Posad in the high-quality look (hq.py), laid out in metres
# (drawn closer together than they stand, the bell tower lower than its 88 metres): the white Assumption
# Cathedral, its arched gables round the roof, its apses, its great gilded dome and the four blue domes
# scattered with gold stars; the baroque bell tower beside it, tier on tier in turquoise and white with
# its bell arches and paired columns, up to its gilded crown; the little white Trinity Cathedral under
# its gold dome; the refectory, its walls painted in their chequer, and the church of St Sergius at its
# end; the red and white Chapel over the Well; the white walls with their covered walks and their
# towers under green tent roofs, and the red gate church of St John over the Holy Gates; paved squares,
# lawns, trees and people.
# Run: blender -b --factory-startup -P sergiev-posad.py -- sergiev-posad-1024.png 1024 sergiev-posad.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='lawn')
rng = random.Random(1337)
S = 0.018               # metres to the tile's units
RC = 1.48 / S

M['lvWhite'] = cavity(material('lvWhite', '#f4f1e9', 0.7, vary='#e9e5db', vary_scale=30, bump=0.1, bump_scale=300), 0.015, 0.45)
M['lvGold'] = material('lvGold', '#d9ab3f', 0.26, metallic=0.85, vary='#c99a33', vary_scale=20)
M['lvRoof'] = cavity(material('lvRoof', '#4f7d63', 0.5, vary='#46725a', vary_scale=20), 0.015, 0.6)
M['lvTurq'] = cavity(material('lvTurq', '#62b0a1', 0.6, vary='#58a395', vary_scale=30, bump=0.08, bump_scale=300), 0.015, 0.5)
M['lvRed'] = cavity(material('lvRed', '#b4493a', 0.75, vary='#a54134', vary_scale=40, bump=0.12, bump_scale=400), 0.015, 0.55)
M['lvPath'] = material('lvPath', '#d6cab0', 0.9, vary='#c9bc9f', vary_scale=40, bump=0.3, bump_scale=500)
M['lvSquare'] = cavity(ashlar('lvSquare', '#c9c2b4', '#a59e90', '#d2cbbd', 1.4, 1.0, S, rough=0.85), 0.02, 0.6)
M['lvChequer'] = cavity(chequer('lvChequer', '#bd4a3c', '#e2b350', scale=1.0 / (1.6 * S)), 0.015, 0.55)


def stars(name, base, star, scale, size):
    """Blue domes scattered with gold stars."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')
    vor = n.new('ShaderNodeTexVoronoi')
    vor.inputs['Scale'].default_value = scale
    l.new(tc.outputs['Object'], vor.inputs['Vector'])
    lt = n.new('ShaderNodeMath')
    lt.operation = 'LESS_THAN'
    lt.inputs[1].default_value = size
    l.new(vor.outputs['Distance'], lt.inputs[0])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs[6].default_value = lin(base)
    mix.inputs[7].default_value = lin(star)
    l.new(lt.outputs[0], mix.inputs['Factor'])
    l.new(mix.outputs[2], bsdf.inputs['Base Color'])
    met = n.new('ShaderNodeMapRange')
    met.inputs['To Min'].default_value = 0.15
    met.inputs['To Max'].default_value = 0.9
    l.new(lt.outputs[0], met.inputs['Value'])
    l.new(met.outputs['Result'], bsdf.inputs['Metallic'])
    bsdf.inputs['Roughness'].default_value = 0.32
    return mat


M['lvBlue'] = stars('lvBlueStars', '#2a4f9c', '#e6bb4a', 34.0, 0.27)


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


BEFORE = set(bpy.data.objects)
WHITE, GREEN, TURQ, RED, CHQ, DARK, GLASS = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), [], []


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def seg(bm, a, b, thick, z0, z1, off=0.0, ext=0.0):
    """A wall slab from a to b, `thick` deep, centred `off` to its outer side, ext longer at each end."""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx, ny = dy, -dx                                    # the outer side (the walls run anticlockwise)
    a2 = (a[0] - dx * ext + nx * off, a[1] - dy * ext + ny * off)
    b2 = (b[0] + dx * ext + nx * off, b[1] + dy * ext + ny * off)
    quad = [(a2[0] - nx * thick / 2, a2[1] - ny * thick / 2), (b2[0] - nx * thick / 2, b2[1] - ny * thick / 2),
            (b2[0] + nx * thick / 2, b2[1] + ny * thick / 2), (a2[0] + nx * thick / 2, a2[1] + ny * thick / 2)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in quad], [bm.verts.new(P(x, y, z1)) for x, y in quad])


def onion(name, mat, x, y, z, r, cross=True):
    lathe(name, mat, [(rr * r * S, zz * r * S) for rr, zz in ((0.0, 0.0), (0.95, 0.0), (1.12, 0.25), (1.2, 0.55), (1.0, 0.88), (0.55, 1.2), (0.18, 1.5), (0.06, 1.72), (0.0, 1.78))], P(x, y, z), segs=24, smooth=True)
    cylinder(name + 'Neck', M['lvGold'], 0.12 * r * S, 0.5 * r * S, P(x, y, z + 1.74 * r), segs=8)
    if cross:
        box(name + 'CrossV', M['lvGold'], P(x, y, z + 1.74 * r + 1.5), (0.16 * S, 0.16 * S, 2.0 * S), bevel=0)
        box(name + 'CrossH', M['lvGold'], P(x, y, z + 1.74 * r + 1.85), (0.9 * S, 0.16 * S, 0.16 * S), bevel=0)


def church(cx, cy, w, d, zc, bays_w, bays_d, wall=None, rows=((3.6, 3.4), (9.6, 3.4)), win=1.0):
    """A white church's body: pilaster strips, an arched gable over each bay, windows, its roof."""
    wall = WHITE if wall is None else wall
    box3(wall, cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2, -0.3, zc)
    box3(WHITE, cx - w / 2 - 0.5, cy - d / 2 - 0.5, cx + w / 2 + 0.5, cy + d / 2 + 0.5, -0.3, 1.2)
    for face, (nx, ny) in ((0, (0.0, -1.0)), (1, (1.0, 0.0)), (2, (0.0, 1.0)), (3, (-1.0, 0.0))):
        L, nb = (w, bays_w) if face % 2 == 0 else (d, bays_d)
        for j in range(nb + 1):
            u = -L / 2 + L * j / nb
            if face % 2 == 0:
                yy = cy + ny * d / 2
                box3(WHITE, cx + u - 0.45, yy - 0.3, cx + u + 0.45, yy + 0.3, 1.2, zc)
            else:
                xx = cx + nx * w / 2
                box3(WHITE, xx - 0.3, cy + u - 0.45, xx + 0.3, cy + u + 0.45, 1.2, zc)
        if face % 2 == 0:
            yy = cy + ny * d / 2
            box3(WHITE, cx - w / 2 - 0.1, yy - 0.4, cx + w / 2 + 0.1, yy + 0.4, zc - 1.0, zc - 0.4)
        else:
            xx = cx + nx * w / 2
            box3(WHITE, xx - 0.4, cy - d / 2 - 0.1, xx + 0.4, cy + d / 2 + 0.1, zc - 1.0, zc - 0.4)
        for j in range(nb):
            u = -L / 2 + L * (j + 0.5) / nb
            rr = L / nb / 2
            arc = [(u + rr * math.cos(math.pi * t / 12), zc + rr * 0.85 * math.sin(math.pi * t / 12)) for t in range(13)]
            if face % 2 == 0:
                yy = cy + ny * d / 2
                add_prism(WHITE, [WHITE.verts.new(P(cx + a, yy - 0.35, z)) for a, z in arc], [WHITE.verts.new(P(cx + a, yy + 0.35, z)) for a, z in arc])
                for z, h in rows:
                    q = P(cx + u, yy + ny * 0.32, z)
                    GLASS.append((q.x, q.y, q.z, win * S, h * S, (nx, ny), 'round'))
            else:
                xx = cx + nx * w / 2
                add_prism(WHITE, [WHITE.verts.new(P(xx - 0.35, cy + a, z)) for a, z in arc], [WHITE.verts.new(P(xx + 0.35, cy + a, z)) for a, z in arc])
                for z, h in rows:
                    q = P(xx + nx * 0.32, cy + u, z)
                    GLASS.append((q.x, q.y, q.z, win * S, h * S, (nx, ny), 'round'))
    box3(GREEN, cx - w / 2 + 0.4, cy - d / 2 + 0.4, cx + w / 2 - 0.4, cy + d / 2 - 0.4, zc - 0.2, zc + 1.9)


# ------------------------------------------------------------------ the Assumption Cathedral
CX, CY = 2.0, 8.0
CW, CD, ZC = 30.0, 26.0, 18.0
church(CX, CY, CW, CD, ZC, 4, 4, rows=((3.8, 4.0), (10.6, 4.0)), win=1.2)
for j in range(3):                                      # the apses on the east end
    ay = CY - 7.6 + 7.6 * j
    lathe(f'apse{j}', M['lvWhite'], [(3.7 * S, 0.0), (3.7 * S, 13.0 * S), (0.0, 13.0 * S)], P(CX + CW / 2, ay, -0.3), segs=24)
    lathe(f'apseRoof{j}', M['lvRoof'], [(0.0, 0.0), (4.0 * S, 0.0), (3.2 * S, 1.4 * S), (0.0, 2.2 * S)], P(CX + CW / 2, ay, 12.7), segs=24, smooth=True)
    q = P(CX + CW / 2 + 3.7, ay, 5.0)
    GLASS.append((q.x, q.y, q.z, 1.0 * S, 3.6 * S, (1.0, 0.0), 'round'))
cylinder('mainDrum', M['lvWhite'], 4.4 * S, 9.0 * S, P(CX, CY, ZC + 1.6), segs=24)
cylinder('mainDrumBand', M['lvWhite'], 4.75 * S, 0.6 * S, P(CX, CY, ZC + 10.0), segs=24)
for k in range(10):
    a = 2 * math.pi * (k + 0.5) / 10
    q = P(CX + 4.4 * math.cos(a), CY + 4.4 * math.sin(a), ZC + 3.4)
    GLASS.append((q.x, q.y, q.z, 0.9 * S, 4.2 * S, (math.cos(a), math.sin(a)), 'round'))
onion('mainDome', M['lvGold'], CX, CY, ZC + 10.5, 4.8)
for sx in (-1, 1):
    for sy in (-1, 1):
        dx, dy = CX + sx * 9.2, CY + sy * 7.8
        cylinder(f'drum{sx}{sy}', M['lvWhite'], 2.6 * S, 7.0 * S, P(dx, dy, ZC + 1.6), segs=20)
        cylinder(f'drumBand{sx}{sy}', M['lvWhite'], 2.9 * S, 0.5 * S, P(dx, dy, ZC + 8.2), segs=20)
        for k in range(6):
            a = 2 * math.pi * (k + 0.5) / 6
            q = P(dx + 2.6 * math.cos(a), dy + 2.6 * math.sin(a), ZC + 3.4)
            GLASS.append((q.x, q.y, q.z, 0.7 * S, 3.0 * S, (math.cos(a), math.sin(a)), 'round'))
        onion(f'dome{sx}{sy}', M['lvBlue'], dx, dy, ZC + 8.6, 3.0)

# ------------------------------------------------------------------ the bell tower, tier on tier, up to its gilded crown
BX, BY = -36.0, 0.0
TIERS = [(7.2, -0.3, 16.0), (6.1, 15.7, 10.6), (5.2, 26.3, 9.4), (4.4, 35.7, 8.4), (3.6, 44.1, 7.4)]
for k, (h_, z0, h) in enumerate(TIERS):
    box3(TURQ, BX - h_, BY - h_, BX + h_, BY + h_, z0, z0 + h)
    box3(WHITE, BX - h_ - 0.35, BY - h_ - 0.35, BX + h_ + 0.35, BY + h_ + 0.35, z0 + h - 0.9, z0 + h)
    box3(WHITE, BX - h_ - 0.6, BY - h_ - 0.6, BX + h_ + 0.6, BY + h_ + 0.6, z0 + h - 0.45, z0 + h + 0.25)
    box3(WHITE, BX - h_ - 0.2, BY - h_ - 0.2, BX + h_ + 0.2, BY + h_ + 0.2, z0 + 0.3, z0 + 1.0)
    for sx in (-1, 1):                                  # paired white columns at every corner
        for sy in (-1, 1):
            for j, (ux, uy) in enumerate(((h_ - 1.0, h_ + 0.35), (h_ + 0.35, h_ - 1.0))):
                q = P(BX + sx * ux, BY + sy * uy, z0 + 1.0)
                column(f'bellCol{k}{sx}{sy}{j}', M['lvWhite'], q.x, q.y, q.z, (h - 1.9) * S, 0.38 * S, segs=10)
    for nx, ny in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
        q = P(BX + nx * (h_ + 0.02), BY + ny * (h_ + 0.02), 0)
        if k == 0:
            for u in (-3.2, 3.2):
                qq = P(BX + nx * (h_ + 0.02) - ny * u, BY + ny * (h_ + 0.02) + nx * u, 0)
                GLASS.append((qq.x, qq.y, G + 4.5 * S, 1.5 * S, 3.4 * S, (nx, ny), 'round'))
                GLASS.append((qq.x, qq.y, G + 10.0 * S, 1.5 * S, 3.0 * S, (nx, ny), 'round'))
            box3(WHITE, BX + nx * h_ - abs(ny) * 2.0 - 0.2 * abs(nx), BY + ny * h_ - abs(nx) * 2.0 - 0.2 * abs(ny),
                 BX + nx * h_ + abs(ny) * 2.0 + 0.2 * abs(nx), BY + ny * h_ + abs(nx) * 2.0 + 0.2 * abs(ny), 7.6, 14.2)
            q2 = P(BX + nx * (h_ + 0.25), BY + ny * (h_ + 0.25), 0)
            GLASS.append((q2.x, q2.y, G + 8.2 * S, 1.8 * S, 4.8 * S, (nx, ny), 'round'))
        else:
            DARK.append((q.x, q.y, G + (z0 + 1.4) * S, h_ * 0.62 * S, (h - 3.3) * S, (nx, ny), 'round'))
ZT = TIERS[-1][1] + TIERS[-1][2]
lathe('bellDrum', M['lvTurq'], [(2.9 * S, 0.0), (2.9 * S, 3.2 * S), (0.0, 3.2 * S)], P(BX, BY, ZT + 0.25), segs=8)
lathe('bellDrumCornice', M['lvWhite'], [(3.3 * S, 0.0), (3.3 * S, 0.5 * S), (0.0, 0.5 * S)], P(BX, BY, ZT + 3.2), segs=8)
lathe('bellCup', M['lvGold'], [(3.2 * S, 0.0), (3.5 * S, 0.9 * S), (2.8 * S, 2.3 * S), (1.7 * S, 3.3 * S), (1.9 * S, 4.3 * S), (2.7 * S, 5.0 * S), (2.5 * S, 5.6 * S), (1.1 * S, 6.2 * S), (0.6 * S, 7.0 * S), (0.0, 7.2 * S)], P(BX, BY, ZT + 3.7), segs=16, smooth=True)
for j in range(8):                                      # its crown
    a = 2 * math.pi * j / 8
    cylinder(f'crownPt{j}', M['lvGold'], 0.25 * S, 1.6 * S, P(BX + 1.0 * math.cos(a), BY + 1.0 * math.sin(a), ZT + 10.6), segs=6, r2=0.0)
lathe('crownBand', M['lvGold'], [(1.2 * S, 0.0), (1.2 * S, 0.6 * S), (0.0, 0.6 * S)], P(BX, BY, ZT + 10.4), segs=12)
box('crownCrossV', M['lvGold'], P(BX, BY, ZT + 13.0), (0.2 * S, 0.2 * S, 2.6 * S), bevel=0)
box('crownCrossH', M['lvGold'], P(BX, BY, ZT + 13.5), (1.2 * S, 0.2 * S, 0.2 * S), bevel=0)

# ------------------------------------------------------------------ the Trinity Cathedral, small and white under its gold dome
TCX, TCY = 26.0, -16.0
church(TCX, TCY, 13.0, 11.0, 12.0, 3, 3, rows=((4.0, 3.4),), win=0.9)
lathe('tApse', M['lvWhite'], [(3.4 * S, 0.0), (3.4 * S, 9.0 * S), (0.0, 9.0 * S)], P(TCX + 6.5, TCY, -0.3), segs=24)
lathe('tApseRoof', M['lvRoof'], [(0.0, 0.0), (3.7 * S, 0.0), (3.0 * S, 1.2 * S), (0.0, 2.0 * S)], P(TCX + 6.5, TCY, 8.7), segs=24, smooth=True)
cylinder('tDrum', M['lvWhite'], 2.6 * S, 5.4 * S, P(TCX, TCY, 13.6), segs=20)
onion('tDome', M['lvGold'], TCX, TCY, 19.0, 2.9)

# ------------------------------------------------------------------ the refectory in its chequer, the church of St Sergius at its end
RX0, RX1, RY0, RY1 = 34.0, 46.0, -2.0, 32.0
box3(CHQ, RX0, RY0, RX1, RY1, -0.3, 11.0)
box3(WHITE, RX0 - 0.3, RY0 - 0.3, RX1 + 0.3, RY1 + 0.3, -0.3, 1.6)
box3(WHITE, RX0 - 0.45, RY0 - 0.45, RX1 + 0.45, RY1 + 0.45, 10.2, 11.2)
for j in range(7):
    y = RY0 + (RY1 - RY0) * j / 6
    for xx in (RX0 - 0.25, RX1 + 0.25):
        box3(WHITE, xx - 0.3, y - 0.5, xx + 0.3, y + 0.5, 1.6, 10.2)
    if j < 6:
        yc = y + (RY1 - RY0) / 12
        for xx, nx in ((RX0, -1.0), (RX1, 1.0)):
            q = P(xx + nx * 0.05, yc, 3.8)
            GLASS.append((q.x, q.y, q.z, 2.2 * S, 5.0 * S, (nx, 0.0), 'round'))
hip_roof('refectoryRoof', M['lvRoof'], (RX0 + RX1) / 2 * S, (RY0 + RY1) / 2 * S, G + 11.15 * S, (RX1 - RX0 + 1.4) * S, (RY1 - RY0 + 1.4) * S, 3.2 * S, over=0.0)
SX0, SY0, SY1 = RX0, RY0 - 11.0, RY0                       # the church at its end
box3(CHQ, SX0, SY0, RX1, SY1, -0.3, 15.0)
box3(WHITE, SX0 - 0.45, SY0 - 0.45, RX1 + 0.45, SY1 + 0.45, 14.2, 15.2)
box3(WHITE, SX0 - 0.3, SY0 - 0.3, RX1 + 0.3, SY1 + 0.3, -0.3, 1.6)
for xx, yy in ((SX0, SY0), (RX1, SY0), (SX0, SY1), (RX1, SY1)):
    box3(WHITE, xx - 0.5, yy - 0.5, xx + 0.5, yy + 0.5, 1.6, 14.2)
for nx, ny, cx_, cy_ in ((0.0, -1.0, (SX0 + RX1) / 2, SY0), (-1.0, 0.0, SX0, (SY0 + SY1) / 2)):
    for u in (-2.6, 2.6):
        q = P(cx_ + nx * 0.05 - ny * u, cy_ + ny * 0.05 + nx * u, 0)
        GLASS.append((q.x, q.y, G + 3.8 * S, 1.6 * S, 3.6 * S, (nx, ny), 'round'))
        GLASS.append((q.x, q.y, G + 9.0 * S, 1.6 * S, 3.6 * S, (nx, ny), 'round'))
hip_roof('sergiusRoof', M['lvRoof'], (SX0 + RX1) / 2 * S, (SY0 + SY1) / 2 * S, G + 15.15 * S, (RX1 - SX0 + 1.4) * S, (SY1 - SY0 + 1.4) * S, 2.0 * S, over=0.0)
cylinder('sDrum', M['lvWhite'], 2.4 * S, 5.0 * S, P((SX0 + RX1) / 2, (SY0 + SY1) / 2, 16.2), segs=20)
onion('sDome', M['lvGold'], (SX0 + RX1) / 2, (SY0 + SY1) / 2, 21.2, 2.6)

# ------------------------------------------------------------------ the Chapel over the Well
WX, WY = -22.0, -21.0
lathe('wellChapel', M['lvRed'], [(3.6 * S, 0.0), (3.6 * S, 9.3 * S), (0.0, 9.3 * S)], P(WX, WY, -0.3), segs=8)
lathe('wellCornice', M['lvWhite'], [(4.0 * S, 0.0), (4.0 * S, 0.6 * S), (0.0, 0.6 * S)], P(WX, WY, 8.6), segs=8)
lathe('wellRoof', M['lvRoof'], [(4.0 * S, 0.0), (2.2 * S, 1.6 * S), (0.0, 1.8 * S)], P(WX, WY, 9.2), segs=8)
for k in range(8):
    a = 2 * math.pi * k / 8
    q = P(WX + 3.62 * math.cos(a), WY + 3.62 * math.sin(a), 0.4)
    column(f'wellCol{k}', M['lvWhite'], q.x, q.y, q.z, 8.0 * S, 0.3 * S, segs=8)
    a2 = a + math.pi / 8
    q = P(WX + 3.4 * math.cos(a2), WY + 3.4 * math.sin(a2), 0)
    GLASS.append((q.x, q.y, G + 2.6 * S, 1.1 * S, 3.6 * S, (math.cos(a2), math.sin(a2)), 'round'))
cylinder('wellDrum', M['lvRed'], 1.4 * S, 2.6 * S, P(WX, WY, 10.6), segs=12)
onion('wellDome', M['lvGold'], WX, WY, 13.2, 1.6)

# ------------------------------------------------------------------ the walls, their towers, and the gate church
WALL = [(-58.0, -44.0), (36.0, -50.0), (64.0, -8.0), (48.0, 40.0), (-8.0, 60.0), (-60.0, 30.0)]
ZW = 11.0
for a, b in zip(WALL, WALL[1:] + WALL[:1]):
    seg(WHITE, a, b, 4.0, -0.3, ZW)
    seg(WHITE, a, b, 4.6, ZW - 3.0, ZW - 2.3)
    seg(GREEN, a, b, 4.8, ZW, ZW + 0.5)
    seg(GREEN, a, b, 2.6, ZW + 0.5, ZW + 1.4)
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx, ny = dy, -dx
    n = int(L / 5.0)
    for k in range(1, n):
        t = k / n
        cx, cy = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        q = P(cx + nx * 2.05, cy + ny * 2.05, 0)
        DARK.append((q.x, q.y, G + 4.0 * S, 0.8 * S, 1.6 * S, (nx, ny), 'rect'))
        DARK.append((q.x, q.y, G + (ZW - 2.0) * S, 0.7 * S, 1.2 * S, (nx, ny), 'round'))


def tower(k, x, y, r, h):
    lathe(f'tower{k}', M['lvWhite'], [(r * S, 0.0), (r * S, (h + 0.3) * S), (0.0, (h + 0.3) * S)], P(x, y, -0.3), segs=8)
    for z in (h * 0.35, h - 1.0):
        lathe(f'towerBand{k}_{z:.0f}', M['lvWhite'], [((r + 0.35) * S, 0.0), ((r + 0.35) * S, 0.6 * S), (0.0, 0.6 * S)], P(x, y, z), segs=8)
    lathe(f'towerRoof{k}', M['lvRoof'], [((r + 0.8) * S, 0.0), ((r + 0.8) * S, 0.3 * S), (r * 0.45 * S, h * 0.42 * S), (0.0, h * 0.55 * S)], P(x, y, h - 0.1), segs=8)
    lathe(f'towerTop{k}', M['lvGold'], [(0.0, 0.0), (0.5 * S, 0.4 * S), (0.0, 1.2 * S)], P(x, y, h + h * 0.55 - 0.2), segs=10, smooth=True)
    cylinder(f'towerSpike{k}', M['lvGold'], 0.12 * S, 2.0 * S, P(x, y, h + h * 0.55 + 0.9), segs=6, r2=0.0)
    for j in range(8):
        a = 2 * math.pi * (j + 0.5) / 8
        q = P(x + r * C8 * math.cos(a), y + r * C8 * math.sin(a), 0)
        for z in (5.0, h - 5.0):
            DARK.append((q.x, q.y, G + z * S, 0.8 * S, 1.6 * S, (math.cos(a), math.sin(a)), 'round'))


C8 = math.cos(math.pi / 8)
for k, (x, y) in enumerate(WALL):
    tower(k, x, y, 5.6, 18.0)
GX, GY = 22.0, -47.4                                    # the gate church of St John over the Holy Gates
box3(RED, GX - 7.0, GY - 4.6, GX + 7.0, GY + 4.6, -0.3, 17.0)
for z in (0.6, 9.0, 16.4):
    box3(WHITE, GX - 7.25, GY - 4.85, GX + 7.25, GY + 4.85, z, z + 0.5)
for qx in (GX - 7.0, GX - 2.4, GX + 2.4, GX + 7.0):
    box3(WHITE, qx - 0.45, GY - 4.95, qx + 0.45, GY - 4.5, 1.1, 16.4)
q = P(GX, GY - 4.62, 0.0)
DARK.append((q.x, q.y, q.z, 3.8 * S, 6.4 * S, (0.0, -1.0), 'round'))
for x in (GX - 4.7, GX + 4.7):
    q = P(x, GY - 4.62, 10.6)
    GLASS.append((q.x, q.y, q.z, 1.2 * S, 3.2 * S, (0.0, -1.0), 'round'))
q = P(GX, GY - 4.62, 10.6)
GLASS.append((q.x, q.y, q.z, 1.4 * S, 3.6 * S, (0.0, -1.0), 'round'))
box3(GREEN, GX - 6.6, GY - 4.2, GX + 6.6, GY + 4.2, 16.8, 18.0)
for j, (dx, dy, rr) in enumerate(((0.0, 0.0, 1.9), (-4.4, -2.6, 1.3), (4.4, -2.6, 1.3), (-4.4, 2.6, 1.3), (4.4, 2.6, 1.3))):
    cylinder(f'gateDrum{j}', M['lvRed'], rr * 0.75 * S, (3.2 if j else 4.0) * S, P(GX + dx, GY + dy, 17.8), segs=12)
    cylinder(f'gateDrumBand{j}', M['lvWhite'], rr * 0.85 * S, 0.35 * S, P(GX + dx, GY + dy, 17.8 + (3.0 if j else 3.8)), segs=12)
    onion(f'gateDome{j}', M['lvGold'] if j == 0 else M['lvRoof'], GX + dx, GY + dy, 17.8 + (3.2 if j else 4.0), rr)

# ------------------------------------------------------------------ squares, paths, trees, people
slab('cathedralSquare', M['lvSquare'], [(x * S, y * S) for x, y in ((-48.0, -32.0), (32.0, -32.0), (32.0, 28.0), (-48.0, 28.0))], G - 0.002, G + 0.003, margin=0.05)
slab('gatePath', M['lvPath'], [(x * S, y * S) for x, y in ((GX - 3.0, -46.0), (GX + 3.0, -46.0), (GX + 3.0, -31.0), (GX - 3.0, -31.0))], G - 0.002, G + 0.0025, margin=0.05)
slab('gateApproach', M['lvPath'], [(x * S, y * S) for x, y in ((GX - 3.5, -90.0), (GX + 3.5, -90.0), (GX + 3.5, -51.5), (GX - 3.5, -51.5))], G - 0.002, G + 0.0025, margin=0.05)
for k, (x, y) in enumerate(((-53.0, 20.0), (-34.0, 40.0), (-16.0, 46.0), (14.0, 44.0), (30.0, 38.0), (54.0, 2.0), (4.0, -40.0), (34.0, -34.0), (-40.0, -34.0))):
    q = P(x, y, 0.0)
    tree(f'inTree{k}', q.x, q.y, h=rng.uniform(9.0, 11.0) * S, r=rng.uniform(4.0, 4.8) * S, mat='leaf' if k % 2 else 'leafDark')
for k, (x, y) in enumerate(((-70.0, -40.0), (-62.0, -58.0), (30.0, -66.0), (48.0, -56.0), (70.0, -30.0), (-74.0, 0.0))):
    if math.hypot(x, y) > RC - 5.0:
        continue
    q = P(x, y, 0.0)
    tree(f'outTree{k}', q.x, q.y, h=rng.uniform(9.0, 11.0) * S, r=rng.uniform(4.0, 4.8) * S, mat='leafDark')
for k in range(30):
    zone = rng.random()
    if zone < 0.6:
        x, y = rng.uniform(-46.0, 30.0), rng.uniform(-30.0, 26.0)
        if abs(x - CX) < CW / 2 + 5.0 and abs(y - CY) < CD / 2 + 1.0:
            continue
        if abs(x - BX) < 9.0 and abs(y - BY) < 9.0:
            continue
        if abs(x - TCX) < 11.0 and abs(y - TCY) < 7.0:
            continue
        if math.hypot(x - WX, y - WY) < 5.0:
            continue
    else:
        x, y = GX + rng.uniform(-2.5, 2.5), rng.uniform(-76.0, -53.0)
    if math.hypot(x, y) > RC - 3.0:
        continue
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), z=q.z + 0.001)

finish('white', WHITE, M['lvWhite'], smooth_sides=False)
finish('roofs', GREEN, M['lvRoof'], smooth_sides=False)
finish('turquoise', TURQ, M['lvTurq'], smooth_sides=False)
finish('red', RED, M['lvRed'], smooth_sides=False)
finish('chequer', CHQ, M['lvChequer'], smooth_sides=False)
glazed('windows', GLASS, M['lvWhite'], depth=0.35 * S, bars=False)
windows('openings', M['shadow'], DARK, depth=0.5 * S)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('sergiev-posad')
