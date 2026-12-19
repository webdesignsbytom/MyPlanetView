# Zabid: Jami al-Asha’ir, the brick-and-limewashed mosque with courtyard, pointed prayer hall arcades, geometric brickwork parapets and an ornate octagonal minaret.
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
setup(top='sand')
# Local preview/render only: the repository normally retains its HQ denoiser.
if os.environ.get('MPV_LOCAL_NO_DENOISE') == '1':
    bpy.context.scene.cycles.use_denoising = False
    bpy.context.scene.render.threads_mode = 'FIXED'
    bpy.context.scene.render.threads = int(os.environ.get('MPV_RENDER_THREADS', '4'))
S = 0.068
PL = Plan(S, (0, 0))
K = Kit(PL)
def outline(x0,y0,x1,y1):
    return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]


def roles(extra):
    result={key:M[mat] for key,mat in {'stone':'limestone','trim':'whiteStone','shade':'travertineDark','roof':'slate','glass':'window','door':'door','dark':'shadow','iron':'iron','gold':'gold','white':'white','wood':'wood','palm':'leaf','lampGlass':'white','bronze':'bronze'}.items()}
    result.update(extra)
    return result


def ground(name,mat,poly,level=.025):
    return slab(name,mat,[PL.xy(x,y) for x,y in poly],G-.003,G+level*S,margin=.006,ground=False)


def ground_all(mat):
    bpy.data.objects['turf'].data.materials[0]=mat


def palm(name,x,y,h,r,z=0,seed=1):
    # Ringed tapered leaning trunk, curved feather fronds and narrow leaflets.
    rng=random.Random(seed)
    def pt(t):return PL.p(x+h*.10*t*t,y+h*.045*t,z+h*t)
    tube(name+' trunk',M['trunk'],[pt(j/16) for j in range(17)],h*.035*S,3)
    for j in range(1,max(10,int(h/.27))):
        t=j/max(10,int(h/.27));c=pt(t)
        cylinder(name+' trunk ring',M['trunk'],h*.038*S*(1-.20*t),h*.015*S,c,segs=20)
    top=pt(1)
    colors=[bmesh.new(),bmesh.new(),bmesh.new()]
    for j in range(11):
        a=j*math.tau/11+rng.uniform(-.14,.14);length=r*rng.uniform(.78,1.12)
        ux,uy=math.cos(a),math.sin(a);vx,vy=-uy,ux
        def rachis(t):
            return top+Vector((ux*length*t*S,uy*length*t*S,(r*(.40*math.sin(math.pi*t)-.43*t*t)+r*.035*(j%3))*S))
        tube(name+' curved frond stem',M['leafDark'],[rachis(i/18) for i in range(19)],r*.014*S,1)
        for k in range(2,17):
            t=k/18;c=rachis(t)
            L=length*.26*math.sin(math.pi*t)**.7
            for sg in (-1,1):
                # A curved leaflet, central ridge and tapered tip.
                b=colors[(j+k)%3]
                tip=c+Vector(((ux*.22+vx*sg)*L*S,(uy*.22+vy*sg)*L*S,-L*.38*S))
                mid=c+(tip-c)*.52+Vector((0,0,L*.13*S));wd=L*.12*S
                left=mid+Vector((ux*wd,uy*wd,0));right=mid-Vector((ux*wd,uy*wd,0))
                v=[b.verts.new(q) for q in (c,left,mid,right,tip)]
                b.faces.new((v[0],v[1],v[2]));b.faces.new((v[1],v[4],v[2]));b.faces.new((v[0],v[2],v[3]));b.faces.new((v[2],v[4],v[3]))
    for i,bm in enumerate(colors):
        ob=finish(name+' compound fronds',bm,M[('leaf','leafDark','leafLight')[i]],smooth_all=True)
        sol=ob.modifiers.new('Leaf thickness','SOLIDIFY');sol.thickness=.0009


def rotate_and_render(name,turn=0):
    if turn:
        mat=Matrix.Rotation(math.radians(turn),4,'Z')
        for ob in bpy.context.scene.objects:
            if ob.type in ('MESH','CURVE','FONT') and ob.name not in ('plinth','turf'):
                ob.matrix_world=mat@ob.matrix_world
    render(name)


M['dirt']=material('Warm Tihama dusty ground','#ccaf83',.91,vary='#e1c9a0',vary_scale=17,bump=.23,bump_scale=220)
ground_all(M['dirt'])
M['brick2']=cavity(ashlar('Warm Tihama fired brick','#b99068','#e8dbca','#d2ab83',.82,.34,S),.055,.63)
M['plaster']=cavity(material('Carved warm lime plaster','#eae0c5',.76,vary='#d6c8a6',vary_scale=18,bump=.12,bump_scale=170),.056,.60)
M['roof2']=banded(material('Flat plastered timber roof','#b6a78d',.85,vary='#c8b79c',vary_scale=20,bump=.14),'X',13,.24)
M['court']=ashlar('Mosque courtyard flagstone','#c9b9a0','#e9dfd2','#d9cbbb',1.05,.72,S)
M['teal']=material('Shadowed carved brick and plaster','#a79170',.76,vary='#bba88a')
M['leafLight']=material('Tihama palm foliage','#92ad57',.87,vary='#aac467')
# Mosque quadrangle, paved inner court laid into the base.
ground('Paved mosque courtyard',M['court'],outline(-13.8,-10.8,13.8,12.4))
# Back sanctuary and shallow wings. Structural roofs and arcade faces are separated
# so the shaded loggias read as solid structures with genuine deep arch openings.
K.box('stone',-13.6,8.8,13.6,12.3,-.08,5.80)
K.box('stone',-13.6,-10.6,-10.6,8.72,-.08,4.05)
K.box('stone',10.6,-10.6,13.6,8.72,-.08,4.05)
K.box('roof',-13.88,3.4,13.88,12.55,5.56,5.99)
K.box('roof',-13.82,-10.87,-7.80,3.48,3.94,4.29)
K.box('roof',7.80,-10.87,13.82,3.48,3.94,4.29)
# Pointed palmette arches, actual open bays formed by an extruded solid spandrel.
def arcade(ax,ay,bx,by,n,top):
    dx,dy=bx-ax,by-ay;L=math.hypot(dx,dy);nx,ny=dy/L,-dx/L;bay=L/n;w=bay*.75;h=top-.68
    for j in range(n):
        x,y=ax+dx*(j+.5)/n,ay+dy*(j+.5)/n
        # Pointed arch inner curve, transition at springing.
        spring=h-w*.53
        curve=[(-w*.5,spring),(-w*.42,spring+w*.16),(-w*.26,spring+w*.34),(0,h),(w*.26,spring+w*.34),(w*.42,spring+w*.16),(w*.5,spring)]
        prof=[(-bay*.5+.012,-.045),(-w*.5,-.045)]+curve+[(w*.5,-.045),(bay*.5-.012,-.045),(bay*.5-.012,top),(-bay*.5+.012,top)]
        K.relief('trim',x,y,nx,ny,-.44,.075,prof)
        band=K.arch_band(w+.36,h+.19,w,h,'pointed')
        K.relief('stone',x,y,nx,ny,.052,.19,[(u,v+.015) for u,v in band])
        for sg in (-1,1):
            u=sg*(w*.5+.20);px=x-ny*u;py=y+nx*u
            K.relief('trim',px,py,nx,ny,-.035,.25,[(-.16,.03),(.16,.03),(.16,.45),(-.16,.45)])
            K.relief('trim',px,py,nx,ny,-.035,.24,[(-.20,spring-.13),(.20,spring-.13),(.20,spring+.13),(-.20,spring+.13)])
        # Small blind panel in the spandrel.
        K.relief('stone',x,y,nx,ny,.04,.16,[(-.17,top-.44),(0,top-.21),(.17,top-.44),(0,top-.63)])
arcade(-7.80,3.72,7.80,3.72,5,5.62)
arcade(-7.80,-10.64,-7.80,3.66,4,4.08)
arcade(7.80,3.66,7.80,-10.64,4,4.08)
# Carved rear wall prayer recesses, visible through real courtyard loggias.
for x in [-11.0,-7.4,-3.7,0,3.7,7.4,11]:
    K.portal(x,8.80,.30,1.68,3.30,0,-1,orders=2,shape='pointed',frame='trim',inner='shade',door='dark',step=.15)
# Outside walls: deep hoods over pointed blind niches, pilasters and bands.
for x in (-13.60,13.60):
    nx=1 if x>0 else -1
    for y in [-8.9,-5.1,-1.3,2.5,6.3,10.0]:
        K.window(x,y,1.0,1.36,1.70,nx,0,shape='pointed',frame='trim',glass='shade',depth=.24,sill=True,bars=False,hood='cornice')
        K.relief('trim',x,y,nx,0,-.03,.26,[(-.55,3.05),(0,3.48),(.55,3.05),(0,2.70)])
    K.relief('trim',x,.65,nx,0,-.08,.26,[(-11.1,.34),(11.1,.34),(11.1,.56),(-11.1,.56)])
    K.relief('trim',x,.65,nx,0,-.08,.22,[(-11.1,3.63),(11.1,3.63),(11.1,3.81),(-11.1,3.81)])
# Entry, lowered front enclosure, gateway with dome and decorative brickwork.
for x0,x1 in [(-7.8,-2.42),(2.42,7.8)]:
    K.box('stone',x0,-10.85,x1,-9.66,-.07,2.50)
    K.cornice('trim',outline(x0,-10.85,x1,-9.66),2.67,.20,.38)
K.box('stone',-2.43,-11.31,2.43,-9.36,-.07,4.36)
K.portal(0,-11.31,.02,1.65,2.91,0,-1,orders=3,shape='pointed',frame='trim',inner='shade',door='door',step=.19)
K.cornice('trim',outline(-2.43,-11.31,2.43,-9.36),4.55,.30,.55)
lathe('Entrance melon dome',M['plaster'],[(r*S,z*S) for r,z in [(1.75,0),(1.78,.16),(1.60,.59),(1.15,1.04),(.60,1.43),(.18,1.61),(0,1.68)]],PL.p(0,-10.34,4.40),segs=48,smooth=True)
# Latticed brick parapet: diamond openings formed with alternating slant bars.
lattice_ends=[]
def lattice(ax,ay,bx,by,z,n):
    dx,dy=bx-ax,by-ay;L=math.hypot(dx,dy);nx,ny=dy/L,-dx/L
    cx,cy=(ax+bx)/2,(ay+by)/2
    # Each corner has one post, not two partially coincident boxes.
    join_a=any(math.hypot(ax-x,ay-y)<.25 and abs(z-zz)<.08 for x,y,zz in lattice_ends)
    join_b=any(math.hypot(bx-x,by-y)<.25 and abs(z-zz)<.08 for x,y,zz in lattice_ends)
    lo=-L/2+(.32 if join_a else 0)
    hi=L/2-(.32 if join_b else 0)
    K.relief('trim',cx,cy,nx,ny,-.20,.16,[(lo,z),(hi,z),(hi,z+.17),(lo,z+.17)])
    K.relief('trim',cx,cy,nx,ny,-.22,.19,[(lo,z+.89),(hi,z+.89),(hi,z+1.04),(lo,z+1.04)])
    for i in range(n):
        t=(i+.5)/n;x,y=ax+dx*t,ay+dy*t;w=L/n
        for sg in (-1,1):
            bar('Open geometric parapet',M['plaster'],PL.p(x+ny*sg*w*.40,y-nx*sg*w*.40,z+.14),PL.p(x-ny*sg*w*.36,y+nx*sg*w*.36,z+.90),.115*S)
    for i in range(n+1):
        if (i==0 and join_a) or (i==n and join_b):
            continue
        t=i/n;x,y=ax+dx*t,ay+dy*t
        if i in (0,n):
            lattice_ends.append((x,y,z))
        K.box('trim',x-.11,y-.11,x+.11,y+.11,z+.10,z+1.01)
lattice(-13.6,12.3,13.6,12.3,5.99,22)
lattice(13.6,3.75,13.6,12.15,5.95,8)
lattice(-13.6,12.15,-13.6,3.75,5.95,8)
lattice(-13.6,-10.65,-13.6,3.34,4.28,13)
lattice(13.6,3.34,13.6,-10.65,4.28,13)
lattice(-7.80,3.46,-13.43,3.46,4.28,6)
lattice(13.43,3.46,7.80,3.46,4.28,6)
lattice(-13.51,-10.65,-7.95,-10.65,4.28,6)
lattice(7.95,-10.65,13.51,-10.65,4.28,6)
lattice(-7.80,3.72,7.80,3.72,5.99,14)
lattice(-7.74,-10.68,-2.48,-10.68,2.66,6)
lattice(2.48,-10.68,7.74,-10.68,2.66,6)
# Minaret: octagonal brick shaft, raised white geometric decorative belt,
# corbelled balcony, arched lantern and stepped dome.
mx,my=-10.48,7.95
def stack(name,r,z,h,mat,r2=None,segs=8):
    return cylinder(name,mat,r*S,h*S,PL.p(mx,my,z),segs=segs,r2=r*S if r2 is None else r2*S)
K.box('stone',mx-2.21,my-2.21,mx+2.21,my+2.21,-.08,2.51)
K.cornice('trim',outline(mx-2.21,my-2.21,mx+2.21,my+2.21),2.62,.29,.52)
stack('Octagonal lime-plastered minaret shaft',1.91,2.48,13.2,M['plaster'],1.66)
for z,r in [(2.60,2.04),(5.7,1.98),(9.55,1.89),(13.23,1.82),(15.58,1.91)]:
    stack('Minaret plaster string band',r,z,.26,M['plaster'])
    stack('Minaret narrow brick ledge',r+.035,z+.22,.13,M['brick2'])
# Eight flat shaft faces have framed elongated niches and carved diamond bands.
for j in range(8):
    a=(j+.5)*math.tau/8;nx,ny=math.cos(a),math.sin(a)
    for z in (6.39,10.17,13.72):
        r=(1.91-(z-2.48)*.25/13.2)*math.cos(math.pi/8)
        x,y=mx+nx*r,my+ny*r
        K.window(x,y,z,.46,1.32,nx,ny,shape='pointed',frame='trim',glass='shade',bars=False,sill=False,depth=.27)
        K.relief('trim',x,y,nx,ny,-.04,.28,[(-.28,z-.36),(0,z-.10),(.28,z-.36),(0,z-.60)])
    for z in (3.12,5.18,9.02,12.71,15.04):
        r=(1.91-(z-2.48)*.25/13.2)*math.cos(math.pi/8)
        x,y=mx+nx*r,my+ny*r
        for u in (-.39,0,.39):
            K.relief('trim',x-ny*u,y+nx*u,nx,ny,-.06,.19,[(-.14,z),(0,z+.18),(.14,z),(0,z-.18)])
for i,(z,r) in enumerate([(15.70,1.83),(15.97,1.96),(16.23,2.14),(16.46,2.25)]):stack('Corbelled minaret balcony',r,z,.29,M['plaster'])
stack('Octagonal upper lantern',1.61,16.66,2.80,M['plaster'])
for j in range(8):
    a=(j+.5)*math.tau/8;nx,ny=math.cos(a),math.sin(a);r=1.61*math.cos(math.pi/8)
    K.portal(mx+nx*r,my+ny*r,17.01,.69,1.79,nx,ny,orders=2,shape='pointed',frame='trim',inner='shade',door='dark',step=.13)
stack('Lantern crown cornice',1.83,19.27,.32,M['plaster'])
lathe('Minaret stepped plaster cupola',M['plaster'],[(r*S,z*S) for r,z in [(1.75,0),(1.77,.23),(1.52,.40),(1.49,.70),(1.19,.92),(1.14,1.30),(.76,1.78),(.34,2.30),(0,2.65)]],PL.p(mx,my,19.48),segs=48,smooth=True)
stack('Minaret gold finial',.10,22.04,.90,M['gold'],segs=16)
# Ablution pool within the open courtyard; no coplanar surfaces.
cylinder('Cistern stone base',M['plaster'],1.79*S,.45*S,PL.p(0,-2.23,.04),segs=64)
annulus('Cistern scalloped masonry rim',M['plaster'],1.80*S,1.50*S,PL.p(0,-2.23,.44).z,PL.p(0,-2.23,.73).z,segs=64,center=PL.xy(0,-2.23))
cylinder('Cistern blue water',M['water'],1.51*S,.045*S,PL.p(0,-2.23,.48),segs=64)
ground('Mosque entrance path',M['court'],outline(-3,-19,3,-11.31))
palm('Date palm by wall',15.9,3.5,5.8,2.2,seed=12)
palm('Date palm by entry',-15,-6.0,5.0,1.8,seed=13)
palm('Rear date palm',12.9,12.0,6.35,2.1,seed=14)
K.people([(-2.7,-15),(2.1,-15.9),(4,-13.1),(-4,-5),(3.9,-6),(4.6,.5),(-5.0,1.6)],PL.people_scale(1.17))
K.build(roles({'stone':M['brick2'],'trim':M['plaster'],'roof':M['roof2'],'shade':M['teal']}))
rotate_and_render('zabid')
