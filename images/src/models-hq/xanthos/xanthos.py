# Xanthos, ancient Lycia: the Harpy pillar monument and adjacent tall Lycian sarcophagus, set beside the Roman theatre with its concentric stone seating, ruined stage and Mediterranean olive trees.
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
S = 0.118
PL = Plan(S, (1.6, 3.0))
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


def dry_scrub(spots,seed=7):
    rr=random.Random(seed);bl=[]
    for x,y,r in spots:
        for j in range(9):
            a=rr.uniform(0,math.tau);d=rr.uniform(0,r*.55)
            bl.append((PL.p(x+d*math.cos(a),y+d*math.sin(a),r*.24),r*rr.uniform(.13,.23)*S,rr.uniform(.8,1.7)))
    if bl:blob_cloud('Low dry grasses and scrub',M['drygrass'],bl,subdivisions=3)


def rotate_and_render(name,turn=0):
    if turn:
        mat=Matrix.Rotation(math.radians(turn),4,'Z')
        for ob in bpy.context.scene.objects:
            if ob.type in ('MESH','CURVE','FONT') and ob.name not in ('plinth','turf'):
                ob.matrix_world=mat@ob.matrix_world
    render(name)


M['dirt']=material('Dry archaeological ground','#ad9671',.91,vary='#c5ad82',vary_scale=13,bump=.26,bump_scale=200)
ground_all(M['dirt'])
M['stone2']=cavity(ashlar('Weathered pale limestone ashlar','#c9bda3','#ede6d4','#d1c5ad',1.32,.66,S),.055,.61)
M['cut']=cavity(material('Carved limestone','#e1d4bb',.76,vary='#bfb299',vary_scale=17,bump=.15,bump_scale=170),.043,.62)
M['shaft']=cavity(material('Weathered monolithic limestone','#a69c84',.86,vary='#bfb198',vary_scale=19,bump=.31,bump_scale=115),.035,.65)
M['relief']=cavity(material('Marble panel shadow','#baad96',.80,vary='#d4c6b0',vary_scale=16,bump=.14),.036,.64)
M['drygrass']=material('Dry olive steppe plants','#9e985a',.90,vary='#b4aa6e')
M['leafLight']=material('Silvery olive leaf highlights','#a7b383',.90,vary='#8d9f6b')
M['leaf']=material('Olive green foliage','#82946c',.90,vary='#9eaa7d')
M['leafDark']=material('Shadowed olive leaves','#60784a',.88,vary='#84916a')
# Roman theatre. Each ring is a continuous step sector, with radial stairs and worn nosings.
cx,cy=1.6,3.10
def sector(r1,r2,a,b):
    n=max(5,int((b-a)*30))
    return [(cx+r2*math.cos(a+(b-a)*i/n),cy+r2*math.sin(a+(b-a)*i/n)) for i in range(n+1)]+[(cx+r1*math.cos(a+(b-a)*i/n),cy+r1*math.sin(a+(b-a)*i/n)) for i in range(n,-1,-1)]
# Orchestra is a circular worn surface, not an inset square.
cylinder('Pale orchestra floor',M['cut'],3.2*S,.07*S,PL.p(cx,cy,-.025),segs=96)
N=10; step=.59
for j in range(N):
    r1=3.25+j*step;r2=r1+step-.012;z=.36+j*.42
    for k in range(6):
        a=k*math.pi/6+.024;b=(k+1)*math.pi/6-.024
        if j>=9 and k==5: b-=.10*(j-8)
        if j==10 and k==0: a+=.11
        K.solid('stone',sector(r1,r2,a,b),-.09,z)
        K.solid('trim',sector(r1+.019,r1+.21,a+.003,b-.003),z-.09,z+.075)
    # real intermediary stair steps running radially in the aisles
    for k in range(1,6):
        a=k*math.pi/6
        K.solid('shaft',sector(r1+.015,r1+.33,a-.020,a+.020),-.075,z-.09)
        K.solid('shaft',sector(r1+.35,r2-.02,a-.020,a+.020),-.075,z+.12)
# Rear circulation wall and a few broken upper masonry bays.
for k in range(9):
    a=k*math.pi/9+.018;b=(k+1)*math.pi/9-.018
    K.solid('stone',sector(9.17,9.57,a,b),-.10,4.33+(k%3)*.24)
# Low Roman stage façade fragments, projecting bases and plinths.
K.box('stone',-5.8,-.40,10.4,.65,-.10,1.05)
for x in [-5.1,-1.9,1.3,4.5,7.7,9.2]:
    K.box('shaft',x-.41,-.50,x+.41,.73,1.01,1.37)
    K.box('trim',x-.48,-.56,x+.48,.78,.32,.56)
for x,y,h in [(-4.0,-1.32,1.4),(1.8,-1.25,1.9),(10.1,-1.4,1.2),(9.7,-1.35,1.3)]:
    K.box('stone',x-.53,y-.53,x+.53,y+.53,-.08,.32)
    cylinder('Broken fluted column',M['cut'],.36*S,h*S,PL.p(x,y,.29),segs=24)
    for j in range(12):
        a=j*math.tau/12
        tube('Column flute ridge',M['shaft'],[PL.p(x+.34*math.cos(a),y+.34*math.sin(a),.32),PL.p(x+.34*math.cos(a),y+.34*math.sin(a),.27+h)],.023*S,1)
# Harpy monument: stacked low masonry footing, monolithic weathered shaft,
# marble relief register within projecting cornices and massive capstone.
def pillar(x,y,w,d,h,harpy):
    o=outline(x-w/2,y-d/2,x+w/2,y+d/2)
    K.box('stone',x-w*.73,y-d*.73,x+w*.73,y+d*.73,-.11,.42)
    K.box('stone',x-w*.60,y-d*.60,x+w*.60,y+d*.60,.32,.73)
    K.box('shaft',x-w/2,y-d/2,x+w/2,y+d/2,.66,h)
    K.band('trim',o,.67,.90,.17)
    K.cornice('trim',o,h+.16,.24,.51)
    if harpy:
        K.box('trim',x-w*.53,y-d*.53,x+w*.53,y+d*.53,h+.08,h+1.58)
        for nx,ny in [(0,-1),(-1,0),(0,1),(1,0)]:
            xx=x+nx*w*.53;yy=y+ny*d*.53;ww=d if nx else w
            K.relief('relief',xx,yy,nx,ny,-.05,.10,[(-ww*.46,h+.30),(ww*.46,h+.30),(ww*.46,h+1.38),(-ww*.46,h+1.38)])
            # Carved marble figures: seated deities and upright attendants, shallow rather than freestanding.
            for k in range(5):
                u=(k-2)*ww*.175; px=xx-ny*u; py=yy+nx*u
                base=h+.39; ht=.73 if k in (0,4) else .82
                if k in (0,4):
                    prof=[(-.09,base),(.10,base),(.13,base+.22),(.24,base+.24),(.15,base+.39),(.02,base+.43),(.04,base+ht-.13),(-.10,base+ht-.17),(-.18,base+.32)]
                else:
                    prof=[(-.115,base),(.115,base),(.08,base+.42),(.15,base+.53),(.045,base+ht-.12),(-.055,base+ht-.12),(-.12,base+.49)]
                K.relief('trim',px,py,nx,ny,.09,.18,prof)
                q=PL.p(px+nx*.19,py+ny*.19,base+ht-.035)
                blob_cloud('Carved marble figure head',M['cut'],[(q,.077*S,1.15)],subdivisions=2)
                for j in range(2):
                    u2=(j-.5)*.075
                    pts=[PL.p(px-ny*u2+nx*.19,py+nx*u2+ny*.19,base+.04),PL.p(px-ny*u2+nx*.19,py+nx*u2+ny*.19,base+.29)]
                    tube('Relief drapery fold',M['cut'],pts,.014*S,1)
            for z in (h+.25,h+1.38):
                K.relief('trim',xx,yy,nx,ny,-.03,.20,[(-ww*.48,z),(ww*.48,z),(ww*.48,z+.11),(-ww*.48,z+.11)])
        K.box('shaft',x-w*.69,y-d*.69,x+w*.69,y+d*.69,h+1.52,h+1.96)
        K.box('trim',x-w*.63,y-d*.63,x+w*.63,y+d*.63,h+1.91,h+2.04)
    else:
        K.box('trim',x-w*.59,y-d*.78,x+w*.59,y+d*.78,h+.09,h+1.12)
        K.band('shaft',outline(x-w*.59,y-d*.78,x+w*.59,y+d*.78),h+.92,h+1.10,.12)
        # Pointed curved Lycian ogive, modelled as a continuous roof prism.
        ww=w*.65
        # Round-sided pointed ogive: each half is a circular arc, rising to the ridge.
        H=1.52
        c=(H*H-ww*ww)/(2*ww); R=c+ww
        profile=[(x-ww,h+1.06),(x+ww,h+1.06)]
        for j in range(1,25):
            u=ww*(1-j/24);v=math.sqrt(max(0,R*R-(u+c)**2))
            profile.append((x+u,h+1.06+v))
        for j in range(1,24):
            u=ww*j/24;v=math.sqrt(max(0,R*R-(u+c)**2))
            profile.append((x-u,h+1.06+v))
        K.prism_y('trim',y-d*.85,y+d*.85,profile)
        bar('Lycian raised ridge',M['cut'],PL.p(x,y-d*.88,h+2.58),PL.p(x,y+d*.88,h+2.58),.18*S)
        for sg in (-1,1):
            # Raised lid ends and edge eyebrows
            yy=y+sg*d*.85
            K.relief('shaft',x,yy,0,sg,-.05,.08,[(-.12,h+1.10),(.12,h+1.10),(.12,h+2.43),(-.12,h+2.43)])
pillar(-3.8,-5.5,2.06,2.03,6.86,True)
pillar(2.55,-4.75,1.95,2.1,5.93,False)
# Only a few fallen blocks at the perimeter, not another tomb or a connecting wall.
rng=random.Random(42)
for i in range(21):
    x,y=rng.uniform(-9.0,12.0),rng.uniform(-8.6,-7.0)
    if PL.r(x,y)<11.6:
        w=rng.uniform(.25,.69);K.turned_box('shaft',x,y,w,w*.76,-.065,w*.32,rng.uniform(0,math.pi))
for i,(x,y) in enumerate([(-6.9,-4.2),(10.4,-3.4)]):
    leafy_tree('Mediterranean olive',x,y,2.65,1.12,seed=10+i,kind='leaf')
dry_scrub([(-7.8,-2.0,.62),(7.6,-6.8,.54),(-2.0,-8.0,.45)])
K.build(roles({'stone':M['stone2'],'trim':M['cut'],'shaft':M['shaft'],'relief':M['relief']}))
rotate_and_render('xanthos')
