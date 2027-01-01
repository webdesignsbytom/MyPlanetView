# Naqsh-e Jahan Square in the high-quality look (hq.py, parts.py), laid out in metres (the square drawn much
# shorter, to fit) and seen from its north end: Isfahan's royal square ringed by its two-storey arcades, every bay
# a real pointed arch cut deep into the buff brick, a shop door with its lattice transom at the back of each arch
# below and a loggia with its parapet and lattice window above, each arch framed in turquoise faience with cobalt
# spandrels, string courses, a cornice and parapet, and a row of little brick domes along the roof. At the south end
# the Shah (Imam) Mosque: its great portal set back in a forecourt of angled arcades, the deep iwan with its
# stepped muqarnas semi-dome in turquoise, cobalt and yellow, the twisted cable moulding round its arch, the
# inscription band and tiled spandrels, the doorway at the back of the iwan; its two slender minarets with corbelled
# balconies and wooden galleries; behind it, turned towards Mecca, the sanctuary with its own tiled iwan between two
# taller minarets, and the great turquoise dome on its drum of latticed windows. On the east side the Sheikh
# Lotfollah Mosque, its portal and muqarnas iwan in the arcade and its cream dome with the net of blue tendrils on a
# drum of windows; on the west side the Ali Qapu palace, its gatehouse of arched bays and the high talar terrace on
# eighteen slim wooden columns under a flat coffered roof, the palace's storeys of deep windows behind it. In the
# square: the long pool with its stone rim and fountains, the lawns in their kerbs with clipped hedges, a few
# trees, people. Tile colour is faience (turquoise, cobalt, yellow); every arch, panel and muqarnas cell is real 3D.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P naqsh-e-jahan.py -- naqsh-e-jahan-1024.png 1024 naqsh-e-jahan.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
S = 0.024
PL = Plan(S)
K = Kit(PL)
ROT = math.radians(-10.0)                            # the square's axis turned a little off the camera's line
rng = random.Random(1602)
BEFORE = set(bpy.data.objects)


# ------------------------------------------------------------------ materials
def faience(name, ground, period, line=None, dots=None, ground2=None, width=0.014, dot_at=0.66, rough=0.28):
    """Glazed tile: its ground colour with a second shade drifting through it, the tendrils of an arabesque (the
    level lines of a smooth noise) in `line`, flowers or script in `dots`; `period` metres between the scrolls."""
    mat = material(name, ground, rough, vary=ground2 or ground, vary_scale=1.0 / (period * 3.0 * S), bump=0.04, bump_scale=1.0 / (0.3 * S))
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    col = bsdf.inputs['Base Color'].links[0].from_socket
    for colour, scale, kind in ((line, 1.0, 'line'), (dots, 2.4, 'dot')):
        if colour is None:
            continue
        tex = n.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = scale / (period * S)
        tex.inputs['Detail'].default_value = 1.0
        tex.inputs['Distortion'].default_value = 0.5
        l.new(coord.outputs['Object'], tex.inputs['Vector'])
        if kind == 'line':
            sub = n.new('ShaderNodeMath')
            sub.operation = 'SUBTRACT'
            sub.inputs[1].default_value = 0.5
            l.new(tex.outputs['Fac'], sub.inputs[0])
            ab = n.new('ShaderNodeMath')
            ab.operation = 'ABSOLUTE'
            l.new(sub.outputs[0], ab.inputs[0])
            mask = n.new('ShaderNodeMath')
            mask.operation = 'LESS_THAN'
            mask.inputs[1].default_value = width
            l.new(ab.outputs[0], mask.inputs[0])
        else:
            mask = n.new('ShaderNodeMath')
            mask.operation = 'GREATER_THAN'
            mask.inputs[1].default_value = dot_at
            l.new(tex.outputs['Fac'], mask.inputs[0])
        mix = n.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        mix.inputs[7].default_value = lin(colour)
        l.new(col, mix.inputs[6])
        l.new(mask.outputs[0], mix.inputs[0])
        col = mix.outputs[2]
    l.new(col, bsdf.inputs['Base Color'])
    return mat


def soften(mat):
    """Brick that reads smooth at the map's size: the courses' alternate tint near the first, the joints shallow."""
    for node in mat.node_tree.nodes:
        if node.bl_idname == 'ShaderNodeTexBrick':
            node.inputs['Color2'].default_value = (0.95, 0.95, 0.95, 1.0)
        elif node.bl_idname == 'ShaderNodeBump':
            node.inputs['Strength'].default_value = 0.25
    return mat


ROLES = {
    'brick': cavity(soften(ashlar('nqBrick', '#d2ad7e', '#e6d5b4', '#c8a373', 0.9, 0.3, S)), 0.02, 0.45),
    'domeBrick': cavity(soften(ashlar('nqDomeBrick', '#c99f70', '#dcc7a3', '#bf9566', 0.6, 0.25, S)), 0.02, 0.5),
    'stone': cavity(material('nqStone', '#ddd0b2', 0.7, vary='#d2c3a3', vary_scale=1.0 / (2.0 * S), bump=0.08, bump_scale=1.0 / (0.2 * S)), 0.02, 0.55),
    'marble': cavity(material('nqMarble', '#efe7d4', 0.42, vary='#e3d8c0', vary_scale=1.0 / (1.5 * S), bump=0.03, bump_scale=1.0 / (0.2 * S)), 0.02, 0.6),
    'tileT': cavity(faience('nqTurq', '#2b9fb6', 1.6, line='#1d4590', dots='#e8c44f', ground2='#3aa9bd'), 0.02, 0.55),
    'tileC': cavity(faience('nqCobalt', '#244c9e', 1.8, line='#3aa7bd', dots='#ead9ad', ground2='#1f4290'), 0.02, 0.55),
    'tileY': cavity(faience('nqYellow', '#dcac45', 1.2, line='#2a5fae', ground2='#d29e3a'), 0.02, 0.55),
    'inscr': cavity(faience('nqInscr', '#203f8e', 0.55, dots='#f1ead8', dot_at=0.6, ground2='#1d3a84'), 0.02, 0.55),
    'muqA': cavity(faience('nqMuqA', '#e8d39c', 0.9, line='#2a62b0', dots='#3aa7bd', ground2='#e0c68a'), 0.02, 0.5),
    'muqB': cavity(faience('nqMuqB', '#33a3bb', 0.9, line='#1d4590', dots='#efe2bb', ground2='#2b93b2'), 0.02, 0.5),
    'domeT': faience('nqShahDome', '#2fa4bd', 1.9, line='#eed16a', dots='#f3ecd8', ground2='#2a90b6', width=0.011, rough=0.25),
    'domeCream': faience('nqLotfDome', '#dbbd8b', 2.2, line='#b98f58', ground2='#d4b27e', width=0.01, rough=0.3),
    'wood': material('nqWood', '#8c6040', 0.6, vary='#764c30', vary_scale=1.0 / (0.6 * S), bump=0.1, bump_scale=1.0 / (0.1 * S)),
    'door': material('nqDoor', '#5f3f26', 0.55, vary='#4f3320', vary_scale=1.0 / (0.3 * S), bump=0.08, bump_scale=1.0 / (0.08 * S)),
    'lattice': material('nqLattice', '#a37c54', 0.6, vary='#916c47', vary_scale=1.0 / (0.3 * S)),
    'grille': material('nqGrille', '#eee6d3', 0.5),
    'shade': material('nqShade', '#4c4036', 0.9),
    'coach': material('nqCoach', '#2e4566', 0.45, vary='#283d5b', vary_scale=1.0 / (0.5 * S)),
    'coachTrim': material('nqCoachTrim', '#d9b862', 0.35, metallic=0.5),
    'horse': material('nqHorse', '#7a5233', 0.6, vary='#6a462b', vary_scale=1.0 / (0.4 * S)),
    'gilt': M['gold'],
    'lawn': material('nqLawn', '#66a947', 0.85, vary='#75b450', vary_scale=1.0 / (3.0 * S), bump=0.15, bump_scale=1.0 / (0.05 * S)),
    'shrub': material('nqShrub', '#3f7f35', 0.8, vary='#4b8d3d', vary_scale=1.0 / (1.0 * S), bump=0.3, bump_scale=1.0 / (0.12 * S)),
    'water': material('nqPool', '#3e98b9', 0.08, vary='#4aa6c4', vary_scale=1.0 / (4.0 * S), bump=0.03, bump_scale=1.0 / (0.6 * S), coat=0.6),
    'jet': material('nqJet', '#e6f3f8', 0.25, vary='#d3e9f2', vary_scale=1.0 / (0.3 * S)),
}
PAVE = soften(ashlar('nqPave', '#dccdae', '#c5b496', '#d3c3a2', 1.6, 1.2, S))
for mat in (ROLES['domeT'], ROLES['domeCream']):
    cavity(mat, 0.02, 0.6)

land = ground_tile(lambda x, y: 0.0, [PAVE], lambda z, nz, x, y: 0, rings=200, segs=800)   # the square's paving and the rim one piece


# ------------------------------------------------------------------ outlines
def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def pointed(uc, w, zs, n=8):
    """A Persian pointed arch's curve, w wide, from its left springing at zs over the apex (0.742 w higher) to its
    right springing."""
    rho, top = 0.8 * w, math.acos(-0.375)
    left = [(uc + 0.3 * w + rho * math.cos(math.pi + (top - math.pi) * k / n), zs + rho * math.sin(math.pi + (top - math.pi) * k / n))
            for k in range(n + 1)]
    return left + [(2 * uc - u, z) for u, z in reversed(left[:-1])]


def arch_z(w, zs, u):
    """The height of that arch's curve at u from its middle."""
    return zs + math.sqrt(max(0.0, 0.64 * w * w - (abs(u) + 0.3 * w) ** 2))


def arch_hw(w, zs, z):
    """The arch's half-width at height z."""
    if z <= zs:
        return w / 2
    return max(0.0, math.sqrt(max(0.0, 0.64 * w * w - (z - zs) ** 2)) - 0.3 * w)


def arch_frame(curve, z0, left, right, ztop):
    """The face round an opening from left to right and z0 to ztop: up the jambs from z0, round `curve`, to the top."""
    return [(left, z0), (curve[0][0], z0)] + curve + [(curve[-1][0], z0), (right, z0), (right, ztop), (left, ztop)]


def opening(w, z0, zs):
    """A pointed opening's outline from its sill at z0."""
    return [(-w / 2, z0)] + pointed(0.0, w, zs) + [(w / 2, z0)]


def spandrel(curve, left, right, ztop):
    zs = curve[0][1]
    return [(left, zs)] + curve + [(right, zs), (right, ztop), (left, ztop)]


def hoop(w_out, w_in, zs, n=8):
    """A band round a pointed arch from springing to springing."""
    return pointed(0.0, w_out, zs, n) + list(reversed(pointed(0.0, w_in, zs, n)))


def ring(x, y, r, n, rot=0.0):
    return [(x + r * math.cos(rot + 2 * math.pi * k / n), y + r * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]


def star(x, y, r_out, r_in, n, rot=0.0):
    return [(x + (r_out if k % 2 == 0 else r_in) * math.cos(rot + math.pi * k / n), y + (r_out if k % 2 == 0 else r_in) * math.sin(rot + math.pi * k / n))
            for k in range(2 * n)]


def revolve(role, x, y, z, prof, segs):
    """A solid of revolution in a role's mesh: (radius, height) pairs from the bottom up; a zero radius is a point."""
    bm = K.bm(role)
    rings = []
    for r, zz in prof:
        if r < 1e-6:
            rings.append([bm.verts.new(PL.p(x, y, z + zz))])
        else:
            rings.append([bm.verts.new(PL.p(x + r * math.cos(2 * math.pi * k / segs), y + r * math.sin(2 * math.pi * k / segs), z + zz)) for k in range(segs)])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1:
            for k in range(segs):
                bm.faces.new((a[0], b[(k + 1) % segs], b[k]))
        elif len(b) == 1:
            for k in range(segs):
                bm.faces.new((a[k], a[(k + 1) % segs], b[0]))
        else:
            for k in range(segs):
                bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))


# ------------------------------------------------------------------ doors, lattices and arches in real depth
def door(x, y, nx, ny, d, dw, z0, dt, leaf='door'):
    """A door leaf set in its opening on the face at d: two leaves with raised panels, a lattice transom over them."""
    lt = z0 + (dt - z0) * 0.68
    K.relief(leaf, x, y, nx, ny, d - 0.05, d + 0.07, quad(-dw / 2, z0, dw / 2, lt))
    for s in (-1, 1):
        K.relief(leaf, x, y, nx, ny, d + 0.07, d + 0.13, quad(min(s * 0.1, s * (dw / 2 - 0.16)), z0 + 0.35, max(s * 0.1, s * (dw / 2 - 0.16)), lt - 0.3))
    K.relief('shade', x, y, nx, ny, d - 0.05, d + 0.02, quad(-dw / 2, lt, dw / 2, dt))
    for u in (-dw / 4, 0.0, dw / 4):
        K.relief('lattice', x, y, nx, ny, d, d + 0.14, quad(u - 0.05, lt, u + 0.05, dt))
    K.relief('lattice', x, y, nx, ny, d, d + 0.11, quad(-dw / 2, (lt + dt) / 2 - 0.05, dw / 2, (lt + dt) / 2 + 0.05))
    K.relief('lattice', x, y, nx, ny, d, d + 0.16, quad(-dw / 2, lt - 0.06, dw / 2, lt + 0.06))


def lattice(x, y, nx, ny, d, w, z0, zs, bars='lattice', step=0.42):
    """A pointed window's lattice (a shabak): the dark behind, the wooden bars crossing it standing proud."""
    K.relief('shade', x, y, nx, ny, d - 0.05, d + 0.02, opening(w, z0, zs))
    n = max(1, int(w / step))
    for j in range(1, n + 1):
        u = -w / 2 + w * j / (n + 1)
        K.relief(bars, x, y, nx, ny, d, d + 0.14, quad(u - 0.04, z0, u + 0.04, arch_z(w, zs, u) - 0.02))
    z = z0 + step
    while z < zs + 0.55 * w * 0.742:
        hw = arch_hw(w, zs, z + 0.04) - 0.02
        if hw > 0.1:
            K.relief(bars, x, y, nx, ny, d, d + 0.11, quad(-hw, z - 0.04, hw, z + 0.04))
        z += step


def bay(x, y, nx, ny, bw, D, z0, z1, w, zs, deep, back='door', tile=True, rail=False, dw=None):
    """One arched bay of a wall whose face is at (x, y): the arch cut `deep` metres into it, its back wall with a
    door or a latticed window cut in again down to D; the arch framed in faience (an alfiz of turquoise round cobalt
    spandrels) or in a raised brick hoop; with `rail` a loggia's parapet across the arch."""
    if back == 'band':
        K.relief('brick', x, y, nx, ny, -D, 0.0, quad(-bw / 2, z0, bw / 2, z1))
        return
    K.relief('brick', x, y, nx, ny, -deep, 0.0, arch_frame(pointed(0.0, w, zs), z0, -bw / 2, bw / 2, z1))
    if back == 'door':
        dw = dw or min(2.0, 0.6 * w)
        dt = min(zs + 0.2, z0 + 3.7)
        K.relief('brick', x, y, nx, ny, -D, -deep, arch_frame([(-dw / 2, dt), (dw / 2, dt)], z0, -bw / 2, bw / 2, z1))
        door(x, y, nx, ny, -D, dw, z0, dt)
    elif back == 'gate':
        dw = dw or 0.62 * w
        gzs = zs - 0.3 * w
        K.relief('brick', x, y, nx, ny, -D, -deep, arch_frame(pointed(0.0, dw, gzs), z0, -bw / 2, bw / 2, z1))
        K.relief('door', x, y, nx, ny, -D - 0.05, -D + 0.08, opening(dw, z0, gzs))
        for s in (-1, 1):
            K.relief('door', x, y, nx, ny, -D + 0.08, -D + 0.14, quad(min(s * 0.12, s * (dw / 2 - 0.2)), z0 + 0.4, max(s * 0.12, s * (dw / 2 - 0.2)), gzs - 0.2))
    else:
        ww = 0.48 * w
        zw = z0 + 1.0
        wzs = zw + max(0.8, (zs - z0) * 0.45)
        K.relief('brick', x, y, nx, ny, -D, -deep, quad(-bw / 2, z0, bw / 2, zw))
        K.relief('brick', x, y, nx, ny, -D, -deep, arch_frame(pointed(0.0, ww, wzs), zw, -bw / 2, bw / 2, z1))
        lattice(x, y, nx, ny, -D, ww, zw, wzs)
    if rail:
        K.relief('brick', x, y, nx, ny, -0.6, -0.3, quad(-w / 2, z0, w / 2, z0 + 0.95))
        K.relief('tileT', x, y, nx, ny, -0.66, -0.24, quad(-w / 2, z0 + 0.95, w / 2, z0 + 1.08))
    top = zs + 0.742 * w
    t = 0.2
    a = min(w / 2 + 0.55, bw / 2 - t - 0.15)
    if tile and a > w / 2 + 0.2:
        zb = z0 + 0.6 if back != 'window' or not rail else z0 + 1.1
        zt = min(top + 0.45, z1 - t - 0.12)
        K.relief('tileT', x, y, nx, ny, -0.05, 0.1, [(-a - t, zb), (-a, zb), (-a, zt), (a, zt), (a, zb), (a + t, zb), (a + t, zt + t), (-a - t, zt + t)])
        K.relief('tileC', x, y, nx, ny, -0.05, 0.05, spandrel(pointed(0.0, w + 0.36, zs), -a, a, zt))
    else:
        K.relief('brick', x, y, nx, ny, -0.05, 0.12, hoop(w + 0.6, w + 0.12, zs))


def run(ax, ay, bx, by, n, D, storeys, top, dz=0.0, tile=True, domes=True, dome_d=2.6, parapet=True):
    """A straight run of arcade on the face from a to b, its face to the right of that line, n bays: storeys(k)
    gives each bay's storeys; a plinth step, string courses between the storeys, the cornice and parapet at `top`
    (raised dz so runs meeting at a corner never share a face), and a little brick dome over each bay."""
    L = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L, (by - ay) / L
    nx, ny = uy, -ux
    bw = L / n
    lines = set()
    for k in range(n):
        cx, cy = ax + ux * bw * (k + 0.5), ay + uy * bw * (k + 0.5)
        for st in storeys(k):
            st = dict(st)
            if abs(st['z1'] - top) < 1e-6:
                st['z1'] = top + dz
            else:
                lines.add(round(st['z1'], 3))
            bay(cx, cy, nx, ny, bw, D, tile=tile, **st)
        if domes:
            revolve('domeBrick', cx - nx * (D + dome_d), cy - ny * (D + dome_d), top + dz - 0.05,
                    [(1.6, 0.0), (1.6, 0.35), (1.45, 0.8), (1.05, 1.25), (0.5, 1.55), (0.0, 1.65)], 16)
            K.blob('domeBrick', cx - nx * (D + dome_d), cy - ny * (D + dome_d), top + dz + 1.7, 0.32, 1.2)
    mx, my = (ax + bx) / 2, (ay + by) / 2
    K.relief('stone', mx, my, nx, ny, -0.05, 0.28, quad(-L / 2, -0.2, L / 2, 0.42 + dz))
    for z in sorted(lines):
        K.relief('tileY', mx, my, nx, ny, -0.05, 0.2, quad(-L / 2, z - 0.13 + dz, L / 2, z + 0.13 + dz))
    if parapet:
        K.relief('stone', mx, my, nx, ny, -0.05, 0.42, quad(-L / 2, top - 0.4 + dz, L / 2, top + 0.08 + dz))
        K.relief('brick', mx, my, nx, ny, -0.35, 0.18, quad(-L / 2, top + dz, L / 2, top + 0.85 + dz))
        K.relief('tileT', mx, my, nx, ny, -0.4, 0.24, quad(-L / 2, top + 0.85 + dz, L / 2, top + 1.0 + dz))
    return nx, ny


ARC = 12.2                                          # the arcades' cornice
S1, S2 = 6.8, ARC                                   # the tops of their two storeys


def arcade(k):
    """The square's arcade bays: a shop door at the back of each arch below, a loggia with a latticed window above."""
    return [dict(z0=0.0, z1=S1, w=3.2, zs=3.5, deep=2.4, back='door'),
            dict(z0=S1, z1=S2, w=3.0, zs=9.1, deep=2.0, back='window', rail=True)]


def outer(k):
    """The arcades' backs, on the lanes behind: plain brick, doors below and small windows above."""
    return [dict(z0=0.0, z1=S1, w=2.4, zs=3.2, deep=0.8, back='door'),
            dict(z0=S1, z1=S2, w=1.6, zs=9.4, deep=0.6, back='window')]


# ------------------------------------------------------------------ the arcades round the square
XI, XO = 32.0, 40.0                                  # the side arcades' faces on the square and behind
YF, YS, YB = -45.0, 14.0, 22.0                       # their front ends, the south arcade's face and back
DI, DO = 2.9, 1.4                                    # how deep the bays go on the square and on the lanes
QY, LY = -6.5, -3.5                                  # the middles of Ali Qapu and the Lotfollah Mosque
AQ0, AQ1 = QY - 10.5, QY + 10.5                      # Ali Qapu's gatehouse along the square
LT0, LT1 = LY - 7.0, LY + 7.0                        # the Lotfollah portal along the square

# the west (right) side: its face on the square, broken by Ali Qapu
run(XI, YS, XI, AQ1, 2, DI, arcade, ARC, dz=0.01)
run(XI, AQ0, XI, YF, 5, DI, arcade, ARC, dz=0.01)
for y0, y1 in ((YF, AQ0), (AQ1, YB)):
    K.box('brick', XI + DI, y0, XO, y1, -0.2, ARC)
K.box('brick', XI, YS, XI + DI, YS + DI, -0.2, ARC)                                   # the corner
# the east (left) side: its face on the square broken by the Lotfollah portal, and its back on the lane, seen
run(-XI, YF, -XI, LT0, 7, DI, arcade, ARC, dz=0.01)
run(-XI, LT1, -XI, YS, 2, DI, arcade, ARC, dz=0.01)
run(-XO, YB - 0.02, -XO, LT1, 3, DO, outer, ARC, dz=0.02, tile=False, domes=False)
run(-XO, LT0, -XO, YF + 0.02, 9, DO, outer, ARC, dz=0.02, tile=False, domes=False)
for y0, y1 in ((YF + 0.02, LT0), (LT1, YB - 0.02)):
    K.box('brick', -XO + DO, y0, -XI - DI, y1, -0.2, ARC)
K.box('brick', -XI - DI, YS, -XI, YS + DI, -0.2, ARC)
# the ends of the side arcades towards the viewer: a blind arch on each
for s in (-1, 1):
    xm, hw = s * (XI + XO) / 2, (XO - XI) / 2
    K.relief('brick', xm, YF, 0.0, -1.0, -0.05, 0.3, arch_frame(pointed(0.0, 3.6, 4.0), 0.6, -hw + 0.5, hw - 0.5, 8.4))
    K.relief('tileT', xm, YF, 0.0, -1.0, -0.05, 0.04, opening(3.6, 0.6, 4.0))
    K.relief('stone', xm, YF, 0.0, -1.0, -0.05, 0.28, quad(-hw - 0.3, -0.2, hw + 0.3, 0.44))
    K.relief('stone', xm, YF, 0.0, -1.0, -0.05, 0.42, quad(-hw - 0.3, ARC - 0.37, hw + 0.3, ARC + 0.11))
    K.relief('brick', xm, YF, 0.0, -1.0, -0.35, 0.18, quad(-hw - 0.2, ARC + 0.03, hw + 0.2, ARC + 0.88))
    K.relief('tileT', xm, YF, 0.0, -1.0, -0.4, 0.24, quad(-hw - 0.25, ARC + 0.88, hw + 0.25, ARC + 1.03))

# the south side: straight runs, then the forecourt's angled wings to the Shah Mosque's portal
PF, PB, PW, PH = 20.0, 30.0, 22.0, 27.0              # the portal's face, back, width and height
WX = 21.0                                            # where the wings leave the south arcade
run(-XI, YS, -WX, YS, 2, DI, arcade, ARC, dz=0.0)
run(WX, YS, XI, YS, 2, DI, arcade, ARC, dz=0.0)
K.box('brick', -XI - DI, YS + DI, -WX + 0.4, YB, -0.2, ARC)
K.box('brick', WX - 0.4, YS + DI, XI + DI, YB, -0.2, ARC)
for s in (-1, 1):
    a, b = ((-WX, YS), (-PW / 2, PF)) if s < 0 else ((PW / 2, PF), (WX, YS))
    nx, ny = run(*a, *b, 2, DI, arcade, ARC, dz=0.03)
    p, q = (a, b) if s < 0 else (b, a)                # p on the arcade, q at the portal
    pb = (p[0] - nx * DI, p[1] - ny * DI)
    qb = (q[0] - nx * DI, q[1] - ny * DI)
    K.solid('brick', [pb, qb, (qb[0], YB + 1.0), (pb[0], YB + 1.0)], -0.2, ARC + 0.05)
    K.box('brick', s * 12.9, PF, s * PW / 2, YB + 1.0, -0.2, ARC + 0.07)              # closing the wing against the portal


# ------------------------------------------------------------------ iwans: the deep arch, its muqarnas semi-dome
def zigzag(base, cell, push, parity):
    """Points along a polyline, every other one pushed in towards the iwan's middle: the muqarnas cells' facets."""
    lens = [math.dist(p, q) for p, q in zip(base, base[1:])]
    total = sum(lens)
    m = 2 * max(2, round(total / cell)) + 1
    out = []
    for j in range(m):
        t = total * j / (m - 1)
        k = 0
        while k < len(lens) - 1 and t > lens[k]:
            t -= lens[k]
            k += 1
        f = t / lens[k] if lens[k] else 0.0
        u = base[k][0] + (base[k + 1][0] - base[k][0]) * f
        v = base[k][1] + (base[k + 1][1] - base[k][1]) * f
        if 0 < j < m - 1 and (j + parity) % 2 == 1:
            du, dv = -u, base[0][1] - v
            dl = math.hypot(du, dv) or 1.0
            u, v = u + du / dl * push, v + dv / dl * push
        out.append((u, v))
    return out


def iwan(x, y, nx, ny, PWd, PHt, W, ZS, ID, w2, tiers, face='tileC', vf=0.6, door_w=3.0, dado=2.4):
    """A pishtaq: its tiled face round a deep iwan W wide and ID deep, half an octagon in plan, the walls below its
    springing with a marble dado, tile panels and blind niches, a doorway at the back in its marble surround; over
    them the muqarnas semi-dome in `tiers` stepped tiers of faceted cells, closing towards the arch's apex."""
    tx, ty = -ny, nx
    ix, iy = -nx, -ny

    def P(u, v):
        return (x + tx * u + ix * v, y + ty * u + iy * v)

    apex = ZS + 0.742 * W
    K.relief(face, x, y, nx, ny, -ID, 0.0, arch_frame(pointed(0.0, W, ZS, 16), 0.0, -PWd / 2, PWd / 2, PHt))
    v1 = ID - (W - w2) / 2
    for s in (-1, 1):
        K.solid(face, [P(s * W / 2, v1), P(s * w2 / 2, ID), P(s * W / 2, ID)], -0.2, ZS + 0.3)
    outer_ = [(W / 2 + 0.6, vf), (W / 2 + 0.6, v1 + 0.3), (w2 / 2 + 0.3, ID + 0.6), (-w2 / 2 - 0.3, ID + 0.6), (-W / 2 - 0.6, v1 + 0.3), (-W / 2 - 0.6, vf)]
    for k in range(tiers):
        za, zb = ZS + (apex - ZS) * k / tiers, ZS + (apex - ZS) * (k + 1) / tiers
        s = max(0.07, arch_hw(W, ZS, zb) / (W / 2) * 0.97)
        base = [(-s * W / 2, vf), (-s * W / 2, vf + s * (v1 - vf)), (-s * w2 / 2, vf + s * (ID - vf)), (s * w2 / 2, vf + s * (ID - vf)),
                (s * W / 2, vf + s * (v1 - vf)), (s * W / 2, vf)]
        poly = [P(u, v) for u, v in zigzag(base, max(0.7, W * 0.09), 0.18 + 0.4 * s * W / 13.0, k % 2) + outer_]
        K.solid('muqA' if k % 2 == 0 else 'muqB', poly, za, zb)
        if k:
            K.solid('tileY', poly, za - 0.12, za)                                       # the yellow lip under each tier
    # the walls below: dado, panels and blind niches on the jambs and the canted sides
    walls = [((-W / 2, v1 / 2), (1.0, 0.0), v1), ((W / 2, v1 / 2), (-1.0, 0.0), v1)]
    dl = math.hypot((W - w2) / 2, ID - v1)
    for s in (-1, 1):
        cu, cv = s * (W + w2) / 4, (v1 + ID) / 2
        walls.append(((cu, cv), (-s * (ID - v1) / dl, -(W - w2) / 2 / dl), dl))
    for (cu, cv), (pu, pv), wl in walls:
        wx, wy = P(cu, cv)
        wnx, wny = tx * pu + ix * pv, ty * pu + iy * pv
        K.relief('marble', wx, wy, wnx, wny, -0.05, 0.12, quad(-wl / 2, 0.0, wl / 2, dado + (0.06 if abs(pv) < 1e-6 else 0.12)))
        nw = min(wl - 1.2, W * 0.24)
        if nw > 0.6:
            nzs = dado + (ZS - dado) * 0.55
            K.relief('tileY', wx, wy, wnx, wny, -0.05, 0.32, arch_frame(pointed(0.0, nw, nzs), dado + 0.5, -nw / 2 - 0.3, nw / 2 + 0.3, min(ZS - 0.3, nzs + 0.742 * nw + 0.5)))
            K.relief('tileT', wx, wy, wnx, wny, -0.05, 0.05, opening(nw, dado + 0.5, nzs))
    bx_, by_ = P(0.0, ID)
    dzs = min(ZS - 0.8 - 0.742 * door_w, dado + 2.2)
    K.relief('marble', bx_, by_, nx, ny, -0.05, 0.8, arch_frame(pointed(0.0, door_w, dzs), 0.0, -w2 / 2 + 0.2, w2 / 2 - 0.2, min(ZS - 0.2, dzs + 0.742 * door_w + 0.7)))
    K.relief('door', bx_, by_, nx, ny, -0.05, 0.1, opening(door_w, 0.0, dzs))
    for s in (-1, 1):
        K.relief('door', bx_, by_, nx, ny, 0.1, 0.16, quad(min(s * 0.12, s * (door_w / 2 - 0.25)), 0.4, max(s * 0.12, s * (door_w / 2 - 0.25)), dzs - 0.2))
        for zz in (0.9, 1.9, 2.9):
            if zz < dzs - 0.3:
                K.blob('gilt', bx_ + tx * s * door_w / 4 + nx * 0.2, by_ + ty * s * door_w / 4 + ny * 0.2, zz, 0.13)
    return P


def pishtaq_face(x, y, nx, ny, PWd, PHt, W, ZS, band=1.5):
    """The pishtaq's face round its iwan: the marble dado, the turquoise cable moulding round the arch and down its
    jambs, tiled spandrels in a yellow alfiz, the inscription band up the sides and over the top, the cornice."""
    tx, ty = -ny, nx
    apex = ZS + 0.742 * W
    for s in (-1, 1):
        K.relief('marble', x, y, nx, ny, -0.05, 0.16, quad(min(s * W / 2, s * PWd / 2), 0.0, max(s * W / 2, s * PWd / 2), 2.4))
    a = W / 2 + 1.0
    zt = apex + 1.3
    K.relief('tileT', x, y, nx, ny, -0.05, 0.07, spandrel(pointed(0.0, W + 0.9, ZS), -a, a, zt))
    K.relief('tileY', x, y, nx, ny, -0.05, 0.16, [(-a - 0.3, 2.4), (-a, 2.4), (-a, zt), (a, zt), (a, 2.4), (a + 0.3, 2.4), (a + 0.3, zt + 0.3), (-a - 0.3, zt + 0.3)])
    ai, ao = PWd / 2 - 0.4 - band, PWd / 2 - 0.4
    if ai > a + 0.4:
        K.relief('inscr', x, y, nx, ny, -0.05, 0.3, [(-ao, 2.4), (-ai, 2.4), (-ai, PHt - 0.7 - band), (ai, PHt - 0.7 - band), (ai, 2.4), (ao, 2.4), (ao, PHt - 0.7),
                                                     (-ao, PHt - 0.7)])
    K.relief('tileY', x, y, nx, ny, -0.1, 0.5, quad(-PWd / 2 - 0.25, PHt - 0.45, PWd / 2 + 0.25, PHt))
    K.relief('tileT', x, y, nx, ny, -0.1, 0.35, quad(-PWd / 2 - 0.1, PHt - 0.75, PWd / 2 + 0.1, PHt - 0.45))
    cur = pointed(0.0, W + 0.35, ZS, 24)
    pts = [(-(W + 0.35) / 2, z) for z in [2.4 + (ZS - 2.4) * k / 12 for k in range(12)]] + cur + [((W + 0.35) / 2, z) for z in [ZS - (ZS - 2.4) * k / 12 for k in range(1, 13)]]
    acc, last = 0.0, pts[0]
    beads = [pts[0]]
    for p in pts[1:]:
        acc += math.dist(p, last)
        last = p
        if acc >= 0.45:
            beads.append(p)
            acc = 0.0
    for j, (u, z) in enumerate(beads):
        K.blob('tileT', x + tx * u + nx * 0.12, y + ty * u + ny * 0.12, z, 0.3 if j % 2 else 0.36, 1.15)


def side_niches(x, y, nx, ny, length, PHt, cols, tiers, role='tileY', field='tileT', z_lo=1.5):
    """Tiers of blind arches on a pishtaq's side: each a raised frame round a field set back in it."""
    for i in range(cols):
        u = -length / 2 + length * (i + 0.5) / cols
        cx, cy = x - ny * u, y + nx * u
        h = (PHt - 1.5 - z_lo) / tiers
        nw = min(length / cols - 1.0, h * 0.4)
        for j in range(tiers):
            z0 = z_lo + h * j
            nzs = z0 + h - 0.742 * nw - 0.8
            K.relief(role, cx, cy, nx, ny, -0.05, 0.35, arch_frame(pointed(0.0, nw, nzs), z0, -nw / 2 - 0.35, nw / 2 + 0.35, z0 + h - 0.3))
            K.relief(field, cx, cy, nx, ny, -0.05, 0.05, opening(nw, z0, nzs))


def minaret(x, y, r, h, bz, name):
    """A minaret: its shaft in faience with inscription rings, the muqarnas corbel stepping out under the balcony,
    the wooden gallery with its posts, rails and eave, the slimmer shaft above and its tiled cap with a gilt finial."""
    lathe(name + 'Shaft', ROLES['tileT'], [(r * S, 0.0), (r * 0.9 * S, (bz - 2.4) * S), (r * 0.9 * S, bz * S)], PL.p(x, y, -0.2), segs=28, smooth=True)
    for z in (bz * 0.32, bz * 0.62, bz - 5.0):
        rr = r * (1.0 - 0.1 * z / bz) + 0.12
        lathe(name + f'Ring{z:.0f}', ROLES['inscr'], [(rr * S, 0.0), (rr * S, 1.6 * S)], PL.p(x, y, z), segs=28, smooth=True)
        lathe(name + f'RingEdge{z:.0f}', ROLES['tileY'], [((rr + 0.08) * S, 0.0), ((rr + 0.08) * S, 0.2 * S)], PL.p(x, y, z + 1.6), segs=28)
    for k in range(4):
        ro = r * 0.9 + 0.3 + 0.28 * k
        K.solid('muqA' if k % 2 else 'muqB', star(x, y, ro, ro - 0.32, 12, rot=k * math.pi / 12), bz - 2.4 + 0.6 * k, bz - 1.8 + 0.6 * k)
    K.solid('stone', ring(x, y, r * 0.9 + 1.5, 24), bz, bz + 0.25)
    for k in range(16):
        a = 2 * math.pi * k / 16
        K.turned_box('wood', x + (r * 0.9 + 1.3) * math.cos(a), y + (r * 0.9 + 1.3) * math.sin(a), 0.16, 0.16, bz + 0.25, bz + 2.3, a)
    for z0, z1 in ((bz + 0.25, bz + 0.4), (bz + 1.0, bz + 1.12)):
        annulus(name + f'Rail{z0:.1f}', ROLES['wood'], (r * 0.9 + 1.4) * S, (r * 0.9 + 1.22) * S, PL.p(0, 0, z0).z, PL.p(0, 0, z1).z, segs=32, center=PL.xy(x, y))
    re_ = r * 0.9 + 1.7
    lathe(name + 'Eave', ROLES['wood'], [(a * S, b * S) for a, b in ((re_, 0.0), (re_, 0.2), (re_ - 0.45, 0.24), (re_ - 0.5, 0.46), (re_ - 1.0, 0.5), (re_ - 1.05, 0.72),
                                                                    (0.0, 0.72))], PL.p(x, y, bz + 2.3), segs=32)
    lathe(name + 'Upper', ROLES['tileT'], [(r * 0.72 * S, 0.0), (r * 0.68 * S, (h - bz - 4.2) * S)], PL.p(x, y, bz + 2.9), segs=24, smooth=True)
    lathe(name + 'UpperRing', ROLES['tileY'], [((r * 0.68 + 0.15) * S, 0.0), ((r * 0.68 + 0.15) * S, 0.5 * S)], PL.p(x, y, h - 1.9), segs=24)
    lathe(name + 'Cap', ROLES['domeT'], [(r * 0.75 * S, 0.0), (r * 0.82 * S, 0.5 * S), (r * 0.7 * S, 1.1 * S), (r * 0.4 * S, 1.6 * S), (r * 0.12 * S, 1.9 * S), (0.0, 2.0 * S)],
          PL.p(x, y, h - 1.4), segs=24, smooth=True)
    lathe(name + 'Finial', ROLES['gilt'], [(0.14 * S, 0.0), (0.3 * S, 0.3 * S), (0.1 * S, 0.6 * S), (0.24 * S, 0.9 * S), (0.06 * S, 1.2 * S), (0.06 * S, 1.8 * S), (0.0, 1.9 * S)],
          PL.p(x, y, h + 0.5), segs=12, smooth=True)


def drum(cx, cy, z0, h, R, n, ww, role, name):
    """A dome's drum, n-sided: on each face a pointed window cut in, its white lattice grille set back; an
    inscription band round its head and a cornice stepping out to carry the dome."""
    side = 2 * R * math.tan(math.pi / n)
    dd = 0.9
    wsill = z0 + h * 0.16
    wzs = z0 + h - 2.4 - 0.742 * ww
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        c, s_ = math.cos(a), math.sin(a)
        fx, fy = cx + R * c, cy + R * s_
        K.relief(role, fx, fy, c, s_, -dd, 0.0, quad(-side / 2, z0, side / 2, wsill))
        K.relief(role, fx, fy, c, s_, -dd, 0.0, arch_frame(pointed(0.0, ww, wzs), wsill, -side / 2, side / 2, z0 + h))
        K.relief('tileY', fx, fy, c, s_, -0.05, 0.12, hoop(ww + 0.55, ww + 0.1, wzs))
        lattice(fx - c * dd, fy - s_ * dd, c, s_, 0.0, ww, wsill, wzs, bars='grille', step=0.38)
    K.solid(role, ring(cx, cy, (R - dd) / math.cos(math.pi / n), n), z0, z0 + h)
    rc = R / math.cos(math.pi / n)
    lathe(name + 'Band', ROLES['inscr'], [((rc + 0.12) * S, 0.0), ((rc + 0.12) * S, 1.9 * S)], PL.p(cx, cy, z0 + h - 2.05), segs=64, smooth=True)
    lathe(name + 'Cornice', ROLES['tileY'], [((rc + 0.1) * S, 0.0), ((rc + 0.5) * S, 0.35 * S), ((rc + 0.8) * S, 0.7 * S), ((rc + 0.8) * S, 0.95 * S), (0.0, 0.95 * S)],
          PL.p(cx, cy, z0 + h - 0.15), segs=64, smooth=True)
    return z0 + h + 0.8, rc


def chamber(cx, cy, r, h, rot, face_role, faces, bays_h=None, name='chamber'):
    """The square chamber under a dome, drawn as an octagon (faces only where the eye reaches): tall arched
    recesses with latticed windows on its faces, a cornice and an inscription band round its head."""
    pts = ring(cx, cy, r, 8, rot + math.pi / 8)
    ap = r * math.cos(math.pi / 8)
    side = 2 * ap * math.tan(math.pi / 8)
    K.solid('brick', ring(cx, cy, r - 1.2 / math.cos(math.pi / 8), 8, rot + math.pi / 8), -0.2, h)
    for k in range(8):
        a = rot + 2 * math.pi * k / 8
        c, s_ = math.cos(a), math.sin(a)
        fx, fy = cx + ap * c, cy + ap * s_
        if k in faces:
            for z0, z1 in ((0.0, h * 0.5), (h * 0.5, h - 2.2)):
                w = side * 0.34
                bay(fx, fy, c, s_, side, 1.2, z0, z1, w, z1 - 0.742 * w - 1.1, 0.8, back='window', tile=True)
            K.relief('inscr', fx, fy, c, s_, -1.2, 0.0, quad(-side / 2, h - 2.2, side / 2, h))
        else:
            K.relief('brick', fx, fy, c, s_, -1.2, 0.0, quad(-side / 2, -0.2, side / 2, h))
    K.band('tileY', pts, h - 0.35, h, 0.35)
    K.band('tileT', pts, h - 2.5, h - 2.2, 0.2)
    K.solid('brick', pts, h, h + 0.3)


# ------------------------------------------------------------------ the Shah Mosque: the portal on the square
iwan(0.0, PF, 0.0, -1.0, PW, PH, 13.0, 11.0, 7.5, 5.6, 7, face='tileC', door_w=3.4)
pishtaq_face(0.0, PF, 0.0, -1.0, PW, PH, 13.0, 11.0, band=1.6)
K.box('tileC', -PW / 2, PF + 7.5, PW / 2, PB, -0.2, PH)
for s in (-1, 1):
    side_niches(s * PW / 2, 25.2, s * 1.0, 0.0, 4.4, PH, 1, 2, z_lo=12.6)
    K.relief('tileY', s * PW / 2, (PF + PB) / 2, s * 1.0, 0.0, -0.1, 0.5, quad(-(PB - PF) / 2 - 0.25, PH - 0.45, (PB - PF) / 2 + 0.25, PH + 0.02))
K.box('brick', -9.0, PB, 9.0, 37.0, -0.2, 18.0)                                       # the vestibule behind
K.band('tileY', [(-9.0, PB), (9.0, PB), (9.0, 37.0), (-9.0, 37.0)], 17.6, 18.0, 0.3)
revolve('domeBrick', 0.0, 33.5, 17.95, [(4.2, 0.0), (4.2, 1.2), (3.9, 2.8), (3.0, 4.2), (1.6, 5.2), (0.0, 5.5)], 32)
for s in (-1, 1):
    minaret(s * 9.6, PB - 0.6, 1.7, 42.0, 34.5, f'portalMinaret{s}')

# the sanctuary, turned towards Mecca: its pishtaq and iwan, two taller minarets, the great dome
DX, DY = 24.0, 38.0
NA = math.radians(225.0)                              # its iwan faces the courtyard, north-east
snx, sny = math.cos(NA), math.sin(NA)
chamber(DX, DY, 13.0, 22.0, NA - math.pi, 'brick', faces=(3, 5, 6))
SFX, SFY = DX + 13.5 * snx, DY + 13.5 * sny
iwan(SFX, SFY, snx, sny, 20.0, 32.0, 9.0, 15.0, 5.0, 4.0, 5, face='tileC', door_w=2.6)
pishtaq_face(SFX, SFY, snx, sny, 20.0, 32.0, 9.0, 15.0, band=1.4)
stx, sty = -sny, snx
K.solid('tileC', [(SFX - snx * d + stx * u, SFY - sny * d + sty * u) for d, u in ((5.0, -10.0), (5.0, 10.0), (9.0, 10.0), (9.0, -10.0))], -0.2, 32.0)
for s in (-1, 1):
    minaret(SFX + stx * s * 10.0 - snx * 1.6, SFY + sty * s * 10.0 - sny * 1.6, 2.0, 48.0, 40.5, f'sanctuaryMinaret{s}')
zt, rc = drum(DX, DY, 22.0, 9.0, 11.0, 16, 2.2, 'tileT', 'shahDrum')
RD = rc + 0.4
lathe('shahDome', ROLES['domeT'], [(a * S, b * S) for a, b in ((RD, 0.0), (RD * 1.06, RD * 0.2), (RD * 1.08, RD * 0.4), (RD * 1.0, RD * 0.64), (RD * 0.82, RD * 0.9),
                                                                 (RD * 0.55, RD * 1.13), (RD * 0.28, RD * 1.32), (RD * 0.1, RD * 1.44), (0.0, RD * 1.48))],
      PL.p(DX, DY, zt), segs=72, smooth=True)
lathe('shahDomeFinial', ROLES['gilt'], [(a * S, b * S) for a, b in ((0.7, 0.0), (0.7, 0.4), (0.3, 0.7), (0.6, 1.1), (0.25, 1.5), (0.45, 1.9), (0.12, 2.3), (0.12, 3.4), (0.0, 3.7))],
      PL.p(DX, DY, zt + RD * 1.46), segs=16, smooth=True)


# ------------------------------------------------------------------ the Sheikh Lotfollah Mosque on the east side
LX = -XI + 0.6
iwan(LX, LY, 1.0, 0.0, 14.0, 20.0, 6.6, 8.4, 4.0, 2.8, 4, face='tileC', door_w=2.0)
pishtaq_face(LX, LY, 1.0, 0.0, 14.0, 20.0, 6.6, 8.4, band=1.2)
K.box('tileC', -41.0, LT0, LX - 4.0, LT1, -0.2, 20.0)
for s in (-1, 1):
    side_niches((LX - 41.0) / 2, LY + s * 7.0, 0.0, s * 1.0, 41.0 + LX - 0.4, 20.0, 2, 1, z_lo=13.6)
    K.relief('tileY', (LX - 41.0) / 2, LY + s * 7.0, 0.0, s * 1.0, -0.1, 0.5, quad(-(41.0 + LX) / 2 - 0.25, 19.55, (41.0 + LX) / 2 + 0.25, 20.02))
CX, CY = -49.6, LY + 2.0
chamber(CX, CY, 9.4, 15.0, 0.0, 'brick', faces=(4, 5, 6, 7))
zt, rc = drum(CX, CY, 15.0, 6.5, 7.6, 16, 1.6, 'tileT', 'lotfDrum')
RL = rc + 0.3
LPROF = [(RL, 0.0), (RL * 1.03, RL * 0.22), (RL * 0.98, RL * 0.48), (RL * 0.82, RL * 0.74), (RL * 0.56, RL * 0.95), (RL * 0.26, RL * 1.08), (0.0, RL * 1.13)]
lathe('lotfDome', ROLES['domeCream'], [(a * S, b * S) for a, b in LPROF], PL.p(CX, CY, zt), segs=72, smooth=True)


def on_profile(prof, t):
    """A point along a dome's profile, t from its foot (0) to its top (1)."""
    f = t * (len(prof) - 1)
    k = min(int(f), len(prof) - 2)
    g = f - k
    return prof[k][0] + (prof[k + 1][0] - prof[k][0]) * g, prof[k][1] + (prof[k + 1][1] - prof[k][1]) * g


for j in range(16):                                   # the net of blue tendrils over the cream dome, standing proud of it
    for sgn in (-1, 1):
        pts = []
        for i in range(25):
            t = 0.03 + 0.85 * i / 24
            r, z = on_profile(LPROF, t)
            a = 2 * math.pi * j / 16 + sgn * (t / 0.88) * (2 * math.pi / 16) * 2.0
            pts.append(PL.p(CX + (r + 0.1) * math.cos(a), CY + (r + 0.1) * math.sin(a), zt + z))
        tube(f'lotfTendril{j}{sgn}', ROLES['tileC'], pts, 0.13 * S)
lathe('lotfDomeFoot', ROLES['tileC'], [((RL + 0.15) * S, 0.0), ((RL + 0.15) * S, 0.7 * S), (0.0, 0.7 * S)], PL.p(CX, CY, zt - 0.05), segs=64)
lathe('lotfDomeFinial', ROLES['gilt'], [(a * S, b * S) for a, b in ((0.5, 0.0), (0.5, 0.3), (0.2, 0.5), (0.42, 0.85), (0.15, 1.2), (0.09, 2.4), (0.0, 2.6))],
      PL.p(CX, CY, zt + RL * 1.11), segs=16, smooth=True)


# ------------------------------------------------------------------ Ali Qapu on the west side
GX = XI - 2.5                                        # the gatehouse's face, standing out from the arcade
TF, TB = 38.0, 52.0                                  # the palace block's front and back
TY0, TY1 = QY - 11.0, QY + 11.0
DG, DT, DS = 2.2, 1.4, 0.9
GT = 13.0                                            # the talar's floor


def gatehouse(k):
    if k == 2:
        return [dict(z0=0.0, z1=GT, w=2.8, zs=GT - 2.4 - 0.742 * 2.8, deep=1.4, back='gate', dw=1.9)]
    return [dict(z0=0.0, z1=6.6, w=2.6, zs=3.6, deep=1.4, back='door'), dict(z0=6.6, z1=GT, w=2.4, zs=9.7, deep=1.4, back='window', rail=True)]


def talar_back(k):
    w = 3.2 if k == 2 else 2.2
    return [dict(z0=GT, z1=25.4, w=w, zs=25.4 - 1.6 - 0.742 * w, deep=1.0 if k == 2 else 0.8, back='gate' if k == 2 else 'window', dw=1.8),
            dict(z0=25.4, z1=26.6, w=0.0, zs=0.0, deep=0.0, back='band'), dict(z0=26.6, z1=34.02, w=1.8, zs=31.0, deep=0.8, back='window')]


def tower_side(k):
    return [dict(z0=z, z1=z + 6.8 if z < 27.0 else 34.0, w=2.0, zs=z + 6.8 - 1.4 - 0.742 * 2.0, deep=0.6, back='window') for z in (0.0, 6.8, 13.6, 20.4, 27.2)]


run(GX, AQ1 - 0.02, GX, AQ0 + 0.02, 5, DG, gatehouse, GT, domes=False, parapet=False)
run(GX + 0.02, AQ0, XI, AQ0, 1, DS, lambda k: [dict(z0=0.0, z1=6.6, w=1.2, zs=4.0, deep=0.5, back='window'),
                                                  dict(z0=6.6, z1=GT - 0.02, w=1.2, zs=10.4, deep=0.5, back='window')], GT - 0.02, domes=False, parapet=False)
K.box('brick', GX + DG, AQ0 + DS, TF + DT, AQ1, -0.2, GT)
K.box('brick', XI, AQ0, TF + DT, AQ0 + DS, -0.2, GT)
K.relief('stone', GX, QY, -1.0, 0.0, -0.05, 0.42, quad(-10.5, GT - 0.4, 10.5, GT - 0.02))
run(TF, TY1 - 0.02, TF, TY0 + 0.02, 5, DT, talar_back, 34.02, domes=False, tile=False)
run(XO + 0.02, TY0, TB, TY0, 3, DS, tower_side, 34.0, domes=False, tile=False)
K.box('brick', TF + DT, TY0 + DS, TB, TY1, -0.2, 34.0)
K.box('brick', TF + 0.02, TY0, XO + 0.02, TY0 + DS, -0.2, 34.0)
for x in (GX + 0.9, GX + 4.1, GX + 7.3):                                             # the talar's eighteen wooden columns
    for j in range(6):
        y = QY - 8.75 + 3.5 * j
        K.solid('wood', ring(x, y, 0.62, 8, math.pi / 8), GT, GT + 0.55)
        K.solid('wood', ring(x, y, 0.3, 8, math.pi / 8), GT + 0.5, 24.55)
        K.solid('wood', ring(x, y, 0.42, 8, math.pi / 8), 24.4, 24.75)
        K.solid('wood', ring(x, y, 0.55, 8, math.pi / 8), 24.7, 24.95)
K.box('wood', GX - 0.6, QY - 10.6, TF, QY + 10.6, 25.4, 26.5)                         # the flat roof on its coffered ceiling
K.box('wood', GX - 0.9, QY - 10.9, GX - 0.6, QY + 10.9, 25.25, 26.65)
for s in (-1, 1):
    K.box('wood', GX - 0.6, QY + s * 10.6, TF, QY + s * 10.9, 25.25, 26.64)
for x in (GX + 0.9, GX + 4.1, GX + 7.3):
    K.box('wood', x - 0.25, QY - 10.4, x + 0.25, QY + 10.4, 24.95, 25.4)
for j in range(6):
    y = QY - 8.75 + 3.5 * j
    K.box('wood', GX - 0.4, y - 0.22, TF - 0.02, y + 0.22, 25.0, 25.38)
K.parapet([(GX + 0.2, QY - 10.2), (GX + 0.2, QY + 10.2)], GT, h=1.05, spacing=0.9, role='wood')
for s in (-1, 1):
    K.parapet([(GX + 0.35, QY + s * 10.2), (TF - 0.3, QY + s * 10.2)], GT, h=1.0, spacing=0.9, role='wood')


# ------------------------------------------------------------------ the bazaar's domed roofs behind the west arcade
for y0, y1 in ((-37.0, TY0 - 1.0), (TY1 + 1.0, YB)):
    n = max(1, int((y1 - y0) / 5.0))
    K.box('brick', XO - 0.2, y0, XO + 6.5, y1, -0.2, 8.0)
    K.band('stone', [(XO - 0.2, y0), (XO + 6.5, y0), (XO + 6.5, y1), (XO - 0.2, y1)], 7.6, 8.0, 0.25)
    for k in range(n):
        yy = y0 + (y1 - y0) * (k + 0.5) / n
        if PL.r(XO + 3.15, yy) < PL.reach - 4.0:
            revolve('domeBrick', XO + 3.15, yy, 7.95, [(2.3, 0.0), (2.3, 0.4), (2.05, 1.1), (1.5, 1.8), (0.7, 2.2), (0.0, 2.3)], 20)
            K.blob('domeBrick', XO + 3.15, yy, 10.3, 0.4, 1.2)


# the bazaar's lane behind the east arcade, its shopfronts and its row of domes, seen past the arcade's end
BZ = -XO - 6.5


def bazaar(k):
    return [dict(z0=0.0, z1=8.0, w=2.2, zs=4.0, deep=0.5, back='door')]


run(BZ, -12.5, BZ, -37.0, 5, 1.0, bazaar, 8.0, tile=False, dome_d=2.6)
K.box('brick', BZ + 1.0, -37.0, -XO, -12.5, -0.2, 8.0)
K.box('brick', BZ, 9.5, -XO, YB - 0.02, -0.2, 8.0)
K.band('stone', [(BZ, 9.5), (-XO, 9.5), (-XO, YB - 0.02), (BZ, YB - 0.02)], 7.6, 8.0, 0.25)
K.relief('brick', (BZ - XO) / 2, -37.0, 0.0, -1.0, -0.05, 0.25, arch_frame(pointed(0.0, 2.4, 3.6), 0.4, -2.6, 2.6, 6.4))
K.relief('tileT', (BZ - XO) / 2, -37.0, 0.0, -1.0, -0.05, 0.04, opening(2.4, 0.4, 3.6))
K.relief('stone', (BZ - XO) / 2, -37.0, 0.0, -1.0, -0.05, 0.42, quad(-3.5, 7.6, 3.5, 8.08))
K.relief('brick', (BZ - XO) / 2, -37.0, 0.0, -1.0, -0.35, 0.18, quad(-3.4, 8.02, 3.4, 8.84))
K.relief('tileT', (BZ - XO) / 2, -37.0, 0.0, -1.0, -0.4, 0.24, quad(-3.45, 8.84, 3.45, 8.99))
for k in range(3):
    revolve('domeBrick', BZ + 3.25, 9.5 + (YB - 9.5) * (k + 0.5) / 3, 7.95, [(2.1, 0.0), (2.1, 0.4), (1.9, 1.0), (1.4, 1.7), (0.6, 2.1), (0.0, 2.2)], 20)


# ------------------------------------------------------------------ the square: the pool, its fountains, the lawns
PX, PY0, PY1 = 4.5, -42.0, 6.0
K.box('water', -PX, PY0, PX, PY1, -0.2, 0.32)
K.band('stone', [(-PX, PY0), (PX, PY0), (PX, PY1), (-PX, PY1)], -0.2, 0.55, 0.7)
K.band('marble', [(-PX - 0.7, PY0 - 0.7), (PX + 0.7, PY0 - 0.7), (PX + 0.7, PY1 + 0.7), (-PX - 0.7, PY1 + 0.7)], -0.2, 0.2, 0.9)
for k in range(6):
    y = PY0 + 4.0 + (PY1 - PY0 - 8.0) * k / 5
    revolve('stone', 0.0, y, 0.3, [(0.9, 0.0), (0.9, 0.35), (0.5, 0.45), (0.3, 0.6), (0.0, 0.62)], 16)
    revolve('jet', 0.0, y, 0.6, [(0.16, 0.0), (0.1, 1.6), (0.06, 2.6), (0.0, 2.8)], 10)
    K.blob('jet', 0.0, y, 3.35, 0.45, 1.0)
for s in (-1, 1):
    for y0, y1 in ((-54.0, -31.0), (-28.0, -9.0), (-6.0, 6.0)):
        x0, x1 = sorted((s * 8.5, s * 21.0))
        K.box('lawn', x0, y0, x1, y1, -0.2, 0.18)
        K.band('stone', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], -0.2, 0.32, 0.35)
        for y in [y0 + 0.9 + 1.15 * i for i in range(int((y1 - y0 - 1.6) / 1.15) + 1)]:
            for x in (x0 + 0.8, x1 - 0.8):
                K.blob('shrub', x, y, 0.55, 0.55, 0.85)
TREES = [(-14.8, -46.0), (14.8, -46.0), (-14.8, -36.0), (14.8, -36.0), (-14.8, -18.5), (14.8, -18.5), (-26.0, -51.0), (26.0, -51.0),
         (-44.0, 18.5), (-30.0, 30.0), (-22.0, 34.0), (-26.0, 40.0), (40.0, 30.0), (44.0, 25.0)]
for k, (x, y) in enumerate(TREES):
    if PL.r(x, y) < PL.reach - 4.0:
        big = y > 15.0
        tree(f'tree{k}', *PL.xy(x, y), h=(8.5 if big else 6.0) * S, r=(3.4 if big else 2.4) * S, mat='leaf')
SPOTS = [(rng.choice((-1, 1)) * rng.uniform(0.0, 30.0), rng.uniform(-60.0, -55.5)) for _ in range(7)] + [(rng.uniform(-7.0, 7.0), rng.uniform(-56.0, -44.0)) for _ in range(6)]
SPOTS += [(rng.choice((-1, 1)) * rng.uniform(23.0, 28.6), rng.uniform(-40.0, 10.0)) for _ in range(12)] + [(rng.uniform(-6.0, 6.0), rng.uniform(8.5, 18.5)) for _ in range(6)]
SPOTS += [(rng.choice((-1, 1)) * rng.uniform(6.4, 7.9), rng.uniform(-36.0, 4.0)) for _ in range(6)] + [(rng.uniform(-18.0, 18.0), rng.uniform(9.0, 12.5)) for _ in range(5)]


def carriage(x, y, a, name):
    """One of the square's horse carriages: its coach with a folded hood and the driver's box, four spoked-looking
    wheels, the shafts, and the horse."""
    c, s_ = math.cos(a), math.sin(a)

    def at(f, l):
        return x + c * f - s_ * l, y + s_ * f + c * l
    K.turned_box('coach', *at(-0.6, 0.0), 2.2, 1.4, 0.95, 1.85, a)
    K.turned_box('coachTrim', *at(-0.6, 0.0), 2.32, 1.52, 1.85, 1.97, a)
    K.turned_box('coach', *at(-1.45, 0.0), 0.5, 1.4, 1.97, 2.75, a)
    K.turned_box('coachTrim', *at(-1.45, 0.0), 0.62, 1.5, 2.75, 2.85, a)
    K.turned_box('coach', *at(0.75, 0.0), 0.6, 1.2, 1.1, 1.75, a)
    for f, r in ((-1.15, 0.78), (0.55, 0.55)):
        for side in (-1, 1):
            px, py = at(f, side * 0.82)
            m = Matrix.Translation(PL.p(px, py, r)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
            annulus(f'{name}Wheel{f}{side}', ROLES['wood'], r * S, (r - 0.12) * S, -0.06 * S, 0.06 * S, segs=20, matrix=m)
            cylinder(f'{name}Hub{f}{side}', ROLES['wood'], 0.12 * S, 0.2 * S, (0.0, 0.0, -0.1 * S), segs=10, matrix=m)
    for side in (-1, 1):
        bar(f'{name}Shaft{side}', ROLES['wood'], PL.p(*at(1.0, side * 0.45), 1.15), PL.p(*at(3.3, side * 0.45), 1.35), 0.08 * S)
    for f in (2.0, 2.55, 3.1):
        K.blob('horse', *at(f, 0.0), 1.5, 0.46, 0.95)
    K.blob('horse', *at(3.45, 0.0), 1.95, 0.27)
    K.blob('horse', *at(3.75, 0.0), 2.25, 0.24, 1.1)
    for f in (2.0, 3.05):
        for side in (-1, 1):
            K.turned_box('horse', *at(f, side * 0.2), 0.14, 0.14, 0.0, 1.25, a)


carriage(-21.0, -55.0, 0.25, 'carriageA')
carriage(26.0, -30.0, math.pi / 2, 'carriageB')
K.people([p for p in SPOTS if PL.r(*p) < PL.reach - 3.0], PL.people_scale(1.5), seed=1602)

K.build(ROLES)
TURN = Matrix.Rotation(ROT, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = TURN @ ob.matrix_world
render('naqsh-e-jahan')
