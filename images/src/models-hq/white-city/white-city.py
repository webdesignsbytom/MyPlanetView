# White City, Tel Aviv: an idealised 1930s International Style block on a city street, curved ribbon balconies, pilotis, brise-soleil, vertical thermometer stair window and roof pergola.
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
setup(top='paving')
# Local preview/render only: the repository normally retains its HQ denoiser.
if os.environ.get('MPV_LOCAL_NO_DENOISE') == '1':
    bpy.context.scene.cycles.use_denoising = False
    bpy.context.scene.render.threads_mode = 'FIXED'
    bpy.context.scene.render.threads = int(os.environ.get('MPV_RENDER_THREADS', '4'))
S = 0.065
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


def stair(role,x0,x1,y0,y1,z0,z1,n):
    # Integral solid; roof profile consists of the actual treads and risers.
    p=[(y0,z0-.12),(y1,z0-.12),(y1,z1)]
    for i in range(n-1,-1,-1):
        y=y0+(y1-y0)*i/n
        p.extend([(y,z0+(z1-z0)*(i+1)/n),(y,z0+(z1-z0)*i/n)])
    K.prism_x(role,x0,x1,p)


def leafy_tree(name,x,y,h,r,z=0,seed=1,kind='leaf'):
    # Branched trunk, broad many-lobed crown, all blobs subdivision 3.
    rng=random.Random(seed)
    p=PL.p(x,y,z)
    tube(name+' trunk',M['trunk'],[p,PL.p(x+.07*h,y,z+h*.43),PL.p(x+.025*h,y+.06*h,z+h*.76)],h*.032*S,2)
    groups=[[],[],[]]
    for j in range(7):
        a=j*math.tau/7+rng.uniform(-.18,.18);d=r*rng.uniform(.40,.70)
        cx=x+d*math.cos(a);cy=y+d*math.sin(a);cz=z+h*rng.uniform(.65,.85)
        tube(name+' branch',M['trunk'],[PL.p(x+.07*h,y,z+h*.40),PL.p(cx*.5+x*.5,cy*.5+y*.5,z+h*.61),PL.p(cx,cy,cz)],h*.014*S,1)
        for k in range(10):
            b=rng.uniform(0,math.tau);dr=r*rng.uniform(.04,.32)
            groups[(j+k)%3].append((PL.p(cx+dr*math.cos(b),cy+dr*math.sin(b),cz+r*rng.uniform(-.15,.25)),r*rng.uniform(.19,.30)*S,rng.uniform(.79,1.13)))
    for j in range(10):
        a=rng.uniform(0,math.tau);d=rng.uniform(0,r*.3)
        groups[j%3].append((PL.p(x+d*math.cos(a),y+d*math.sin(a),z+h+rng.uniform(-.15,.12)*r),r*rng.uniform(.22,.31)*S,.85))
    for i,cl in enumerate(groups):
        key=kind if i==0 else ('leafDark' if i==1 else 'leafLight')
        blob_cloud(name+' foliage '+str(i),M.get(key,M['leaf']),cl,subdivisions=3)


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


M['stucco']=cavity(material('Ivory limewashed modernist concrete','#eee9dc',.68,vary='#f5f0e6',vary_scale=26,bump=.08,bump_scale=160),.055,.62)
M['trim2']=material('Sunlit white balcony ribbons','#f6f2e8',.64,vary='#e9e5d9',vary_scale=25)
M['glass2']=material('Blue-grey window glass','#526878',.42,vary='#7f9aa7',vary_scale=16)
M['rail2']=material('Painted bronze-grey rails','#6b7170',.58,metallic=.22)
M['road2']=material('Weathered asphalt','#66686a',.94,vary='#777b80',vary_scale=25,bump=.15,bump_scale=190)
M['pave2']=ashlar('Pale Tel Aviv pavement setts','#d6ccbb','#e9e2d4','#e2d8c7',1.2,.60,S)
ground_all(M['pave2'])
M['roof2']=material('Weathered flat roof','#c9c3b7',.85,vary='#d9d3c8',vary_scale=26,bump=.12)
M['leafLight']=material('Sunlit street foliage','#8bbd5f',.88,vary='#a0c96e')
# Rounded corner facing the camera, not hidden on the far side.
cx,cy=-7.6,-1.75
def rounded(r,xright,yback):
    curve=[(cx+r*math.cos(math.pi+math.pi/2*i/40),cy+r*math.sin(math.pi+math.pi/2*i/40)) for i in range(41)]
    return curve+[(xright,cy-r),(xright,yback),(cx-r,yback)]
core=rounded(4.3,13.3,9.1)
K.solid('stone',core,2.85,14.12)
# Setback ground floor and exposed round pilotis.
K.box('shade',-10.28,-3.4,11.85,7.6,-.12,2.81)
for x,y in [(-11.1,-1.85),(-10.0,-4.45),(-7.15,-5.62),(-3.65,-5.62),(0,-5.62),(3.65,-5.62),(7.30,-5.62),(10.9,-5.62),(-11.1,2.2),(-11.1,6.1)]:
    column('Round concrete pilotis',M['stucco'],*PL.xy(x,y),PL.p(0,0,0).z,2.92*S,.32*S,segs=24)
for x in [-7.95,-4.7,-1.45,1.8,5.05,8.3]:
    K.window(x,-3.4,.45,2.10,1.95,0,-1,frame='trim',glass='glass',sill=False,depth=.20)
# Deep wraparound balconies: true curved ribbon parapets on a curved cantilever.
r=4.3;outer=6.0
def strip_curve(ri,ro,z0,z1):
    a=[(cx+ro*math.cos(math.pi+math.pi/2*j/48),cy+ro*math.sin(math.pi+math.pi/2*j/48)) for j in range(49)]
    b=[(cx+ri*math.cos(math.pi+math.pi/2*j/48),cy+ri*math.sin(math.pi+math.pi/2*j/48)) for j in range(48,-1,-1)]
    K.solid('trim',a+b,z0,z1)
def balcony_loop(r,z,mat):
    pts=[PL.p(cx+r*math.cos(math.pi+math.pi/2*j/40),cy+r*math.sin(math.pi+math.pi/2*j/40),z) for j in range(41)]
    pts=[PL.p(cx-r,5.7,z)]+pts+[PL.p(10.45,cy-r,z)]
    tube('Rounded continuous metal balcony railing',mat,pts,.065*S,2)
for f in range(3):
    z=3.03+f*3.62
    strip_curve(4.16,6.0,z-.24,z+.14)
    K.box('trim',cx-.02,cy-6.0,13.32,cy-4.19,z-.24,z+.14)
    K.box('trim',cx-6,cy-.02,cx-4.19,5.8,z-.24,z+.14)
    strip_curve(5.68,6.05,z+.10,z+.83)
    K.box('trim',cx-.045,cy-6.05,10.62,cy-5.68,z+.11,z+.83)
    K.box('trim',cx-6.05,cy-.045,cx-5.68,5.8,z+.11,z+.83)
    balcony_loop(5.84,z+1.17,M['rail2'])
    for j in range(13):
        a=math.pi+j*math.pi/24
        x,y=cx+5.84*math.cos(a),cy+5.84*math.sin(a)
        K.box('iron',x-.035,y-.035,x+.035,y+.035,z+.79,z+1.19)
    for x in [cx+.35+j*1.12 for j in range(16)]:K.box('iron',x-.034,cy-5.875,x+.034,cy-5.805,z+.80,z+1.18)
    for y in [-.8,.5,1.8,3.1,4.4,5.65]:K.box('iron',cx-5.875,y-.035,cx-5.805,y+.035,z+.79,z+1.18)
    for j in range(4):
        a=math.pi+(j+.5)*math.pi/8
        nx,ny=math.cos(a),math.sin(a)
        K.window(cx+(r+.02)*nx,cy+(r+.02)*ny,z+.34,1.30,2.24,nx,ny,frame='trim',glass='glass',sill=False,depth=.30)
    for x in [-5.75,-2.15,1.45,5.05,8.65]:
        K.window(x,cy-r,z+.32,2.61,2.25,0,-1,frame='trim',glass='glass',sill=False,depth=.22)
    for y in [0,3.45,6.75]:
        K.window(cx-r,y,z+.45,2.08,2.07,-1,0,frame='trim',glass='glass',sill=True,depth=.25,hood='cornice')
    for y in [-2.3,1.7,5.75]:
        K.window(13.3,y,z+.59,2.3,1.78,1,0,frame='trim',glass='glass',depth=.27,hood='cornice')
    # Projecting eyebrow sunshade above the glazing on the straight side walls.
    K.relief('trim',cx-r,7.0,-1,0,-.04,.72,[(-1.38,z+2.71),(1.38,z+2.71),(1.38,z+2.94),(-1.38,z+2.94)])
# Distinct vertical stair tower / thermometer ribbon, visible at the right front.
K.box('stone',10.68,-6.88,13.39,-3.35,.02,15.73)
K.cornice('trim',outline(10.68,-6.88,13.39,-3.35),15.75,.25,.36)
K.relief('shade',12.035,-6.88,0,-1,-.04,.12,[(-.85,.58),(.85,.58),(.85,14.89),(-.85,14.89)])
for j in range(18):
    z=.73+j*.77
    K.opening('glass',12.035,-7.005,z,1.48,.64,0,-1,'rect',.19)
    K.relief('trim',12.035,-7.005,0,-1,.09,.20,[(-.76,z+.61),(.76,z+.61),(.76,z+.71),(-.76,z+.71)])
K.relief('trim',12.035,-7.01,0,-1,.14,.25,[(-.045,.70),(.045,.70),(.045,14.82),(-.045,14.82)])
# Flat roof, continuous parapet and shaded roof terrace pergola.
K.solid('roof',offset_outline(core,-.15),14.07,14.24)
K.band('trim',core,14.10,14.84,.20)
K.band('trim',offset_outline(core,.18),14.78,14.98,.09)
for x in [-7.4,-3.4,.6,4.6,8.6]:
    for y in (1.1,5.45):
        K.box('trim',x-.135,y-.135,x+.135,y+.135,14.23,16.45)
    K.box('trim',x-.17,.89,x+.17,5.68,16.38,16.64)
for y in (1.1,5.45):K.box('trim',-8.1,y-.15,9.25,y+.15,16.39,16.59)
for x in [-6.35,-5.35,-2.35,-1.35,1.65,2.65,5.65,6.65,7.65]:K.box('trim',x-.08,.90,x+.08,5.65,16.54,16.71)
# Period street at the edge; all kerbs, road and markings clipped to the same circle.
K.road(-40,-16.0,40,-16.0,4.75,M['road2'],dash=3.0,gap=2.8)
for y in (-18.53,-13.47):
    K.clipped('trim',outline(-40,y-.105,40,y+.105),-.005,.16)
# little square planted beds, slim trees and street lamps, not competing with the building
for i,(x,y) in enumerate([(-16,4.9),(15.4,7.1),(-15.8,-6.1),(15.7,-9.1)]):
    K.box('shade',x-1.25,y-1.20,x+1.25,y+1.20,0,.12)
    leafy_tree('Street tree',x,y,4.25,1.65,seed=31+i)
for x in [-10,0,10]:K.lamp(x,-11.8,3.4,'iron')
K.people([(-10,-10.45),(-5,-10.8),(0,-10.9),(5,-11.1),(10,-10.6),(13,-12)],PL.people_scale(1.10))
K.build(roles({'stone':M['stucco'],'shade':M['stucco'],'trim':M['trim2'],'glass':M['glass2'],'iron':M['rail2'],'roof':M['roof2']}))
rotate_and_render('white-city')
