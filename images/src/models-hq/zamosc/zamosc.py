# Zamość town hall, the Renaissance attic and six-stage clock tower with its
# slender Baroque lantern and copper spire, fan-shaped double staircase and
# arcaded Great Market Square frontage. The town around the square is omitted.
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='paving')
# Preview-only escape hatch for a local Blender build without OIDN.
# The repository's normal Blender command keeps the HQ denoiser enabled.
if os.environ.get('MPV_LOCAL_NO_DENOISE') == '1':
    bpy.context.scene.cycles.use_denoising = False
    bpy.context.scene.render.threads_mode = 'FIXED'
    bpy.context.scene.render.threads = 8

S = .040
PL = Plan(S, (0, 0))
K = Kit(PL)
M['plaster'] = cavity(material('Warm rose lime plaster', '#dcb3a1', .72, vary='#ecd0bd', vary_scale=21, bump=.11, bump_scale=230), .055, .62)
M['ivory'] = cavity(material('Carved ivory limestone', '#f1e5d1', .65, vary='#dfd1b8', vary_scale=23, bump=.12, bump_scale=170), .045, .64)
M['rustication'] = cavity(ashlar('Rusticated limestone arcade', '#d2c3ac', '#e9e4d8', '#e6d6bb', 1.6, .75, S), .055, .65)
M['stepstone'] = cavity(material('Weathered broad limestone treads', '#d2c3ae', .76, vary='#e4d8c3', vary_scale=16, bump=.15, bump_scale=260), .045, .60)
M['roofMetal'] = material('Dark slate-grey sheet metal', '#596b7a', .58, vary='#687a89', vary_scale=22, metallic=.28, bump=.10, bump_scale=220)
M['roofSeam'] = material('Raised sheet-metal standing seam', '#455866', .52, metallic=.31)
M['patina'] = material('Weathered copper sheet', '#548576', .47, vary='#719b87', vary_scale=18, metallic=.28, bump=.08, bump_scale=150)
M['edgeCopper'] = material('Copper standing seams and crest', '#426c61', .52, vary='#719482', vary_scale=20, metallic=.28)
M['market'] = ashlar('Great Market square grey granite setts', '#a7a3a0', '#dedbd6', '#c3bbb2', 1.15, .72, S, .84)
M['recess'] = material('Deep shaded arcade interior', '#67574e', .79, vary='#8e7668', vary_scale=20)
M['clock'] = material('Clock dial', '#f0e6cf', .55)
M['windowDark'] = cavity(material('Slate blue recessed glass', '#40596a', .48, vary='#738b9b', vary_scale=14), .035, .63)
# The base's own top and rim are the Market Square, not a second inset slab.
bpy.data.objects['turf'].data.materials[0] = M['market']

def outline(x0,y0,x1,y1):
    return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]

# Main block: three levels. The structural arcade is recessed behind the
# upper façade and its bays really are open at ground level.
X = 22.4
Y0,Y1 = -1.9, 18.6
o = outline(-X,Y0,X,Y1)
K.box('rust', -X+1.65,Y0+2.15,X-1.65,Y1-1.65,-.10,5.73)
K.box('wall',-X,Y0,X,Y1,5.59,17.55)
K.plinth('trim',outline(-X+1.65,Y0+2.15,X-1.65,Y1-1.65),.6,.24)
for z in (5.75,11.32,16.94):
    K.string_course('trim',o,z,.36,.38)
K.cornice('trim',o,17.78,.72,.93)

# Continuous arched spandrel over piers, for all elevations. The corner
# pilasters are separate once only so the adjoining arcades do not double.
def arcade(ax,ay,bx,by,n):
    dx,dy=bx-ax,by-ay
    length=math.hypot(dx,dy)
    ux,uy=dx/length,dy/length
    nx,ny=uy,-ux
    bay=length/n
    for j in range(n):
        x,y=ax+dx*(j+.5)/n,ay+dy*(j+.5)/n
        r=bay*.37
        spring=2.63
        # Extruded actual arch opening up to the soffit of the upper block.
        profile=[(-bay/2+.01,-.08),(-r,-.08),(-r,spring)]
        for i in range(1,25):
            a=math.pi-math.pi*i/24
            profile.append((r*math.cos(a),spring+r*math.sin(a)))
        profile.extend([(r,-.08),(bay/2-.01,-.08),(bay/2-.01,5.62),(-bay/2+.01,5.62)])
        K.relief('rust',x,y,nx,ny,-1.04,.03,profile)
        for i in range(11):
            a0=i*math.pi/11+.018;a1=(i+1)*math.pi/11-.018
            rr=r+.31+(.12 if i==5 else 0)
            poly=[(r*math.cos(a0),spring+r*math.sin(a0)),(rr*math.cos(a0),spring+rr*math.sin(a0)),
                  (rr*math.cos(a1),spring+rr*math.sin(a1)),(r*math.cos(a1),spring+r*math.sin(a1))]
            K.relief('trim',x,y,nx,ny,-.015,.16,poly)
        # Recessed shopfront at the back of the loggia.
        wx,wy=x-nx*2.16,y-ny*2.16
        K.window(wx,wy,.72,min(2.2,r*1.7),2.45,nx,ny,shape='round',frame='trim',glass='glass',hood=None,bars=False,depth=.24)
    for j in range(1,n):
        x,y=ax+dx*j/n,ay+dy*j/n
        K.relief('trim',x,y,nx,ny,-.08,.31,[(-.4,.05),(.4,.05),(.4,.55),(-.4,.55)])
        for z in (1.15,1.89,2.63):
            K.relief('trim',x,y,nx,ny,-.06,.13,[(-.37,z),(.37,z),(.37,z+.12),(-.37,z+.12)])

arcade(-X,Y0,-5.36,Y0,3)
arcade(5.36,Y0,X,Y0,3)
arcade(X,Y0+.06,X,Y1-.06,4)
arcade(-X,Y1-.06,-X,Y0+.06,4)
arcade(X-.05,Y1,-X+.05,Y1,8)
for x in (-X,X):
    for y in (Y0,Y1):
        K.box('rust',x-.47,y-.47,x+.47,y+.47,-.07,5.57)
        K.box('trim',x-.57,y-.57,x+.57,y+.57,-.08,.48)
        K.box('trim',x-.58,y-.58,x+.58,y+.58,2.48,2.79)

# Two upper levels of Renaissance windows and classical pilasters.
def upper_wall(ax,ay,bx,by,n):
    dx,dy=bx-ax,by-ay
    L=math.hypot(dx,dy);nx,ny=dy/L,-dx/L
    for j in range(n):
        x,y=ax+dx*(j+.5)/n,ay+dy*(j+.5)/n
        K.window(x,y,6.72,1.84,2.94,nx,ny,frame='trim',glass='glass',
                 hood='pediment' if j%2==0 else 'cornice',depth=.32)
        K.window(x,y,12.24,1.58,2.73,nx,ny,frame='trim',glass='glass',hood='cornice',depth=.28)
        # Framed panel below each tall window.
        K.relief('shade',x,y,nx,ny,-.04,.12,[(-.86,6.05),(.86,6.05),(.86,6.48),(-.86,6.48)])
        K.relief('trim',x,y,nx,ny,.10,.19,[(-.70,6.14),(.70,6.14),(.70,6.36),(-.70,6.36)])
    for j in range(1,n):
        x,y=ax+dx*j/n,ay+dy*j/n
        for z0,z1 in ((5.98,11.04),(11.56,16.70)):
            K.relief('trim',x,y,nx,ny,-.06,.25,[(-.28,z0),(.28,z0),(.28,z1),(-.28,z1)])
            K.relief('trim',x,y,nx,ny,-.05,.41,[(-.44,z1-.44),(.44,z1-.44),(.44,z1+.03),(-.44,z1+.03)])
            K.relief('trim',x,y,nx,ny,-.05,.36,[(-.42,z0),(.42,z0),(.42,z0+.30),(-.42,z0+.30)])
upper_wall(-X,Y0,-5.36,Y0,3)
upper_wall(5.36,Y0,X,Y0,3)
upper_wall(X,Y0,X,Y1,4)
upper_wall(-X,Y1,-X,Y0,4)
upper_wall(X,Y1,-X,Y1,8)
# Alternating projecting quoin blocks at the four corners.
for sx in (-1,1):
    for sy in (-1,1):
        x=sx*X; y=Y1 if sy==1 else Y0
        for j in range(14):
            z=5.84+j*.79
            w=.95 if j%2 else 1.26
            K.box('trim',x-w/2,y-w/2,x+w/2,y+w/2,z,z+.60)

# Attic: low recessed hip roof hidden behind an ornate Polish Renaissance
# parapet. The crest is made of curved silhouette panels, not crenellations.
K.hip('roof',-X+.65,Y0+.65,X-.65,Y1-.65,17.46,3.44,.12)
def attic(ax,ay,bx,by,n):
    dx,dy=bx-ax,by-ay;L=math.hypot(dx,dy);nx,ny=dy/L,-dx/L
    K.relief('wall',(ax+bx)/2,(ay+by)/2,nx,ny,-.64,.02,[(-L/2,17.65),(L/2,17.65),(L/2,19.07),(-L/2,19.07)])
    for j in range(n):
        x,y=ax+dx*(j+.5)/n,ay+dy*(j+.5)/n
        w=L/n*.49
        # Ogee scrolls rising to a little rounded crest.
        pattern=[(-w,18.94),(-w,19.48),(-w*.76,19.51),(-w*.53,19.67),(-w*.38,20.22),(-w*.20,20.54),(0,20.71),
                 (w*.20,20.54),(w*.38,20.22),(w*.53,19.67),(w*.76,19.51),(w,19.48),(w,18.94)]
        K.relief('trim',x,y,nx,ny,-.48,.13,pattern)
        K.relief('wall',x,y,nx,ny,.10,.17,[(-w*.64,19.12),(w*.64,19.12),(w*.30,19.48),(w*.14,20.12),(0,20.31),(-w*.14,20.12),(-w*.30,19.48)])
        K.relief('trim',x,y,nx,ny,-.06,.25,[(-w,18.98),(w,18.98),(w,19.21),(-w,19.21)])
        for s in (-1,1):
            # Little volute disks at each scroll shoulder.
            q=PL.p(x-ny*s*w*.63+nx*.15,y+nx*s*w*.63+ny*.15,19.44)
            rotation=Vector((nx,ny,0)).to_track_quat('Z','Y').to_matrix().to_4x4()
            cylinder('Attic scroll',M['ivory'],.24*S,.13*S,(0,0,-.065*S),segs=24,matrix=Matrix.Translation(q)@rotation)
    # Dentilled lower cornice.
    for j in range(int(L/.59)):
        t=(j+.5)/int(L/.59)
        x,y=ax+dx*t,ay+dy*t
        K.relief('trim',x,y,nx,ny,-.03,.34,[(-.13,17.22),(.13,17.22),(.13,17.54),(-.13,17.54)])
attic(-X,Y0,-5.5,Y0,4)
attic(5.5,Y0,X,Y0,4)
attic(X,Y0+.08,X,Y1-.08,5)
attic(X-.08,Y1,-X+.08,Y1,10)
attic(-X,Y1-.08,-X,Y0+.08,5)
K.string_course('trim',o,18.80,.39,.26)
# Seams and ridge cap, visible above the Renaissance attic.
ridge_z=20.90; ridge_x=12.2
for x in [k*1.1 for k in range(-10,11)]:
    for y in (Y0+.53,Y1-.53):
        bar('Folded standing roof seam',M['roofSeam'],PL.p(x,y,17.55),PL.p(x,(Y0+Y1)/2,ridge_z+.035),.14*S)
bar('Folded ridge cap',M['roofSeam'],PL.p(-ridge_x,(Y0+Y1)/2,ridge_z+.04),PL.p(ridge_x,(Y0+Y1)/2,ridge_z+.04),.26*S)
# Each hip has the same raised folded metal sheets.
for sx in (-1,1):
    for j in range(1,11):
        yy=Y0+.53+(Y1-Y0-1.06)*j/11
        bar('Folded hip seam',M['roofSeam'],PL.p(sx*(X-.53),yy,17.55),
            PL.p(sx*ridge_x,(Y0+Y1)/2,ridge_z+.04),.12*S)
    for yy in (Y0+.53,Y1-.53):
        bar('Hip ridge cap',M['roofSeam'],PL.p(sx*(X-.53),yy,17.55),
            PL.p(sx*ridge_x,(Y0+Y1)/2,ridge_z+.04),.20*S)
# Corner pavilions capped by small copper cupolas.
def lathe_m(name,mat,x,y,z,profile,segs=48):
    return lathe(name,mat,[(r*S,h*S) for r,h in profile],PL.p(x,y,z),segs=segs,smooth=True)
for sx in (-1,1):
    for y in (Y0+.45,Y1-.45):
        x=sx*(X-.56)
        K.box('wall',x-1.05,y-1.05,x+1.05,y+1.05,17.65,21.22)
        K.cornice('trim',outline(x-1.05,y-1.05,x+1.05,y+1.05),21.36,.25,.44)
        for nx,ny in ((0,-1),(-1,0),(0,1),(1,0)):
            K.window(x+nx*1.055,y+ny*1.055,19.04,.65,1.46,nx,ny,shape='round',frame='trim',glass='dark',sill=False,bars=False,depth=.16)
        lathe_m('Corner pavilion copper helmet',M['patina'],x,y,21.20,[(1.18,0),(1.37,.2),(1.28,.45),(.98,.75),(.73,1.10),(.62,1.45),(.7,1.82),(.53,2.17),(.25,2.41),(.08,2.58)],32)
        lathe_m('Corner finial',M['gold'],x,y,23.72,[(.10,0),(.22,.13),(.22,.32),(.07,.48),(0,.74)],16)

# Central six-storey tower; square lower stage, octagonal belvedere,
# open lantern, pronounced curved helmets and a tall tapering spire.
tx,ty=0,1.15
def sq(w):return outline(-w/2,ty-w/2,w/2,ty+w/2)
def stage(w,z0,z1,role='wall'):
    K.solid(role,sq(w),z0,z1)
def faces(w):
    r=w/2
    return [(0,ty-r,0,-1),(-r,ty,-1,0),(0,ty+r,0,1),(r,ty,1,0)]
stage(10.50,-.09,17.91)
stage(9.2,17.85,27.72)
stage(7.45,27.66,34.42)
for w,z,h,proj in ((10.5,5.65,.52,.40),(10.5,11.34,.43,.46),(10.5,17.86,.90,.66),(9.2,22.62,.42,.40),(9.2,27.72,.98,.74),(7.45,34.43,.85,.68)):
    K.cornice('trim',sq(w),z,proj,h)
# Long corner pilasters and bases on the square stages.
for w,z0,z1 in ((10.5,6.0,17.03),(9.2,18.1,26.75),(7.45,28.05,33.55)):
    for x,y,nx,ny in faces(w):
        for sign in (-1,1):
            u=sign*(w*.5-.52)
            Xp,Yp=x-ny*u,y+nx*u
            K.relief('trim',Xp,Yp,nx,ny,-.04,.26,[(-.30,z0),(.30,z0),(.30,z1),(-.30,z1)])
            K.relief('trim',Xp,Yp,nx,ny,-.05,.46,[(-.45,z1-.49),(.45,z1-.49),(.45,z1),(-.45,z1)])
            K.relief('trim',Xp,Yp,nx,ny,-.05,.41,[(-.42,z0),(.42,z0),(.42,z0+.36),(-.42,z0+.36)])
for w,z,ht,ww,hood in ((10.5,12.18,2.95,2.4,'pediment'),(9.2,18.92,2.8,2.3,'cornice'),(9.2,23.28,2.75,2.16,'pediment')):
    for x,y,nx,ny in faces(w):
        K.window(x,y,z,ww,ht,nx,ny,frame='trim',glass='glass',hood=hood,depth=.33)
# Central elevated entrance.
K.portal(0,ty-5.25,5.56,2.80,3.84,0,-1,orders=3,shape='round',frame='trim',inner='shade',door='door',step=.30)
K.pediment(-2.65,ty-5.25,2.65,ty-5.25,10.02,1.13,out=.68,fill='wall')
for x,y,nx,ny in faces(7.45):
    # Circular clock set against moulded stone on each side.
    center=PL.p(x+nx*.27,y+ny*.27,30.70)
    normal=Vector((nx,ny,0));tangent=Vector((-ny,nx,0))
    rot=normal.to_track_quat('Z','Y').to_matrix().to_4x4()
    for label,mat,r,depth,off in [('Clock surround',M['ivory'],1.64,.30,0),('Dark dial rim',M['iron'],1.44,.16,.19),('Ivory clock face',M['clock'],1.31,.13,.30)]:
        cylinder(label,mat,r*S,depth*S,(0,0,0),segs=64,matrix=Matrix.Translation(center+normal*off*S)@rot)
    face=center+normal*.48*S
    for i in range(60):
        a=i*math.tau/60;d=tangent*math.sin(a)+Vector((0,0,math.cos(a)))
        r1=1.01 if i%5==0 else 1.16
        bar('Clock dial markings',M['iron'],face+d*r1*S,face+d*1.24*S,(.072 if i%5==0 else .036)*S)
    for a,r,t in ((-math.pi/3,.77,.115),(math.pi/6,1.03,.079)):
        d=tangent*math.sin(a)+Vector((0,0,math.cos(a)))
        bar('Clock hands',M['iron'],face-d*.13*S,face+d*r*S,t*S)
    cylinder('Clock boss',M['iron'],.13*S,.10*S,(0,0,0),segs=16,matrix=Matrix.Translation(face)@rot)
# Octagonal lookout above the clock, narrower than the square stage.
def octagon(r):
    return [(tx+r*math.cos(math.pi/8+j*math.tau/8),ty+r*math.sin(math.pi/8+j*math.tau/8)) for j in range(8)]
octo=octagon(3.31)
K.solid('wall',octo,34.31,39.35)
K.cornice('trim',octo,39.53,.43,.75)
K.string_course('trim',octo,35.04,.27,.32)
gallery=octagon(4.20)
K.solid('trim',gallery,34.32,34.83)
K.parapet(gallery,34.82,True,1.04,.65,'trim')
for a,b in zip(octo,octo[1:]+octo[:1]):
    x,y=(a[0]+b[0])/2,(a[1]+b[1])/2
    nx,ny=Vector((x-tx,y-ty)).normalized()
    K.portal(x,y,35.54,1.17,2.80,nx,ny,orders=2,shape='round',frame='trim',inner='shade',door='dark',step=.18)

# Standing seam copper profile: broad lower skirt then neck, open-looking
# lantern, small ogee hood, and a narrow needle; the height totals 51.7 m.
def helmet(name,x,y,z,profile):
    lathe_m(name,M['patina'],x,y,z,profile,64)
    for j in range(12):
        a=j*math.tau/12
        pts=[PL.p(x+(r+.018)*math.cos(a),y+(r+.018)*math.sin(a),z+h) for r,h in profile]
        tube(name+' folded seam',M['edgeCopper'],pts,.035*S,1)
helmet('Lower Baroque copper helmet',tx,ty,39.36,[(3.64,0),(3.73,.23),(3.55,.46),(2.92,.79),(2.42,1.25),(1.98,1.87),(1.7,2.56),(1.47,3.25),(1.31,3.78)])
# True open lantern, slender columns instead of a solid bulb.
lathe_m('Lantern sill',M['edgeCopper'],tx,ty,43.04,[(1.38,0),(1.45,.15),(1.39,.33)],48)
for j in range(8):
    a=math.tau*j/8+math.pi/8
    x,y=tx+1.06*math.cos(a),ty+1.06*math.sin(a)
    column('Copper lantern posts',M['patina'],*PL.xy(x,y),PL.p(0,0,43.29).z,2.36*S,.13*S,cap_mat=M['edgeCopper'],segs=12)
cylinder('Lantern central bell',M['bronze'],.52*S,1.45*S,PL.p(tx,ty,43.67),segs=24,r2=.31*S)
helmet('Upper Baroque hood',tx,ty,45.56,[(1.49,0),(1.58,.16),(1.42,.35),(1.06,.64),(.83,.96),(.65,1.37),(.48,1.91),(.29,2.62),(.13,3.54),(.045,4.72)])
lathe_m('Gilt spire ball',M['gold'],tx,ty,50.10,[(.12,0),(.28,.17),(.31,.39),(.19,.59),(.06,.65)],24)
bar('Weather vane mast',M['gold'],PL.p(tx,ty,50.64),PL.p(tx,ty,51.70),.075*S)
bar('Weather vane arrow',M['gold'],PL.p(-.74,ty,51.44),PL.p(.80,ty,51.44),.095*S)
K.prism_y('gold',ty-.04,ty+.04,[(.75,51.44),(.32,51.70),(.32,51.20)])

# Fan-shaped monumental double stair. A broad central arch and two
# sweeping flights each with two arched openings give five archways.
# The stairs are meshed in single continuous skins; no coplanar stacked cubes.
LAND_Z=5.55
K.box('step',-5.35,-10.32,5.35,-4.03,5.15,LAND_Z)
# Wide central arch below the landing; the wing arches complete the five.
for cx,half,r,spring in ((0,5.32,2.30,1.68),):
    prof=[(-half,-.08),(-r,-.08),(-r,spring)]
    for k in range(1,25):
        a=math.pi-math.pi*k/24
        prof.append((r*math.cos(a),spring+r*math.sin(a)))
    prof += [(r,-.08),(half,-.08),(half,5.22),(-half,5.22)]
    K.relief('rust',cx,-10.30,0,-1,-.83,.02,prof)
    for k in range(13):
        a=k*math.pi/13+.012;b=(k+1)*math.pi/13-.012;rr=r+.35
        K.relief('trim',cx,-10.32,0,-1,-.01,.18,
                 [(r*math.cos(a),spring+r*math.sin(a)),(rr*math.cos(a),spring+rr*math.sin(a)),(rr*math.cos(b),spring+rr*math.sin(b)),(r*math.cos(b),spring+r*math.sin(b))])
# Shadowed rear partition inside the vaulted stair.
K.box('recess',-5.18,-5.60,5.18,-4.12,-.07,5.13)
K.string_course('trim',outline(-5.35,-10.32,5.35,-4.03),5.24,.23,.39)
K.parapet([(-5.12,-10.30),(5.12,-10.30)],5.55,False,1.04,.53,'trim')

# Flight center line from outer feet to central landing (cubic Bézier).
def trace(t,s):
    p=[Vector((17.1,-15.6)),Vector((17.1,-8.2)),Vector((10.6,-7.60)),Vector((5.25,-7.79))]
    v=(1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t*t*p[2]+t**3*p[3]
    d=3*(1-t)**2*(p[1]-p[0])+6*(1-t)*t*(p[2]-p[1])+3*t*t*(p[3]-p[2])
    d.normalize();normal=Vector((-d.y,d.x))
    return Vector((s*v.x,v.y)),Vector((s*normal.x,normal.y))

def flight(s):
    N=24; width=3.90
    # Each segment is a single tread; its two riser edges are welded.
    bm=bmesh.new()
    def z_under(t):
        for a,b,h in ((.28,.56,1.38),(.64,.94,2.96)):
            if a<t<b:return h*math.sin(math.pi*(t-a)/(b-a))**.59
        return -.075
    def coord(t,side,z):
        p,n=trace(t,s);q=p+n*(side*width*.5)
        return PL.p(q.x,q.y,z)
    for j in range(N):
        t0,t1=j/N,(j+1)/N
        z=LAND_Z*(j+1)/N
        za,zb=min(z-.22,z_under(t0)),min(z-.22,z_under(t1))
        a=[bm.verts.new(coord(t0,q,zz)) for q,zz in ((-1,za),(1,za),(1,z),(-1,z))]
        b=[bm.verts.new(coord(t1,q,zz)) for q,zz in ((-1,zb),(1,zb),(1,z),(-1,z))]
        # Underside, sides and tread. Interior cross-sections are not faces.
        for k in range(4):
            l=(k+1)%4
            bm.faces.new((a[k],b[k],b[l],a[l]))
        if j==0:bm.faces.new(list(reversed(a)))
        if j==N-1:bm.faces.new(b)
        if j>0:
            old=[bm.verts.new(coord(t0,q,LAND_Z*j/N)) for q in (-1,1)]
            bm.faces.new((old[0],old[1],a[2],a[3]))
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6)
    finish('Continuous curved limestone steps',bm,M['stepstone'],smooth_sides=False)
    for side in (-1,1):
        rail=[];base=[]
        for j in range(41):
            t=j/40;p,n=trace(t,s);q=p+n*(side*(width/2-.09))
            z=LAND_Z*t+.16
            rail.append(PL.p(q.x,q.y,z+1.02));base.append(PL.p(q.x,q.y,z+.05))
        tube('Curved moulded stair rail',M['ivory'],rail,.145*S,2)
        tube('Curved stair curb',M['stepstone'],base,.16*S,2)
        for j in range(23):
            t=(j+.5)/23;p,n=trace(t,s);q=p+n*(side*(width/2-.09))
            z=LAND_Z*math.ceil(t*N)/N
            lathe_m('Turned limestone baluster',M['ivory'],q.x,q.y,z-.05,
                    [(.13,0),(.17,.12),(.10,.25),(.07,.39),(.12,.53),(.14,.66),(.09,.79),(.15,.90),(.15,.98)],12)
        for t in (0,1):
            p,n=trace(t,s);q=p+n*(side*(width/2-.1))
            z=LAND_Z*t
            K.box('trim',q.x-.26,q.y-.26,q.x+.26,q.y+.26,z-.03,z+1.18)
            K.box('trim',q.x-.34,q.y-.34,q.x+.34,q.y+.34,z+1.15,z+1.31)
    # Arch voussoirs trace the under-stair openings at the front edge.
    for a,b,h in ((.28,.56,1.38),(.64,.94,2.96)):
        for j in range(20):
            t=a+(b-a)*j/20;u=a+(b-a)*(j+1)/20
            pts=[]
            for v,off in ((t,0),(u,0),(u,.20),(t,.20)):
                p,n=trace(v,s);q=p+n*(-width/2-.04)
                pts.append(PL.p(q.x,q.y,max(.01,z_under(v))+off))
            bm=K.bm('trim')
            inner=[bm.verts.new(p) for p in pts]
            outer=[]
            for i,v in enumerate((t,u,u,t)):
                p,n=trace(v,s)
                outer.append(bm.verts.new(pts[i]+Vector((-n.x,-n.y,0))*.09*S))
            add_prism(bm,inner,outer)
for s in (-1,1):flight(s)

# A few people and lamps provide scale; the square stays open.
K.people([(-23,-10),(-20,-18),(-10,-20),(-5,-16),(1,-19),(6,-21),(12,-17),(21,-11),(-4,-8,5.55),(2,-7,5.55),(-24,5),(-25,13)],PL.people_scale(1.24),seed=19)
for x,y in [(-26,-8.0),(26,-8.0)]:
    cylinder('Market lamppost base',M['iron'],.25*S,.35*S,PL.p(x,y,0),segs=16)
    cylinder('Market lamppost',M['iron'],.08*S,3.65*S,PL.p(x,y,.35),segs=16,r2=.045*S)
    K.box('iron',x-.25,y-.25,x+.25,y+.25,3.76,3.91)
    K.box('lamp',x-.20,y-.20,x+.20,y+.20,3.89,4.42)
    K.box('iron',x-.26,y-.26,x+.26,y+.26,4.40,4.55)
    pyramid('Lamp bonnet',M['iron'],*PL.xy(x,y),PL.p(0,0,4.52).z,.62*S,.24*S)
K.build({'wall':M['plaster'],'trim':M['ivory'],'rust':M['rustication'],'shade':M['stepstone'],'step':M['stepstone'],'recess':M['recess'],'roof':M['roofMetal'],'glass':M['windowDark'],'dark':M['shadow'],'door':M['door'],'gold':M['gold'],'iron':M['iron'],'lamp':M['white']})
TURN=0
for ob in bpy.context.scene.objects:
    if ob.type in ('MESH','CURVE','META') and ob.name not in ('plinth','turf'):
        ob.matrix_world = Matrix.Rotation(math.radians(TURN),4,'Z') @ ob.matrix_world
render('zamosc')
