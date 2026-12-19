# Wallblake House, Anguilla: raised timber plantation house, louvred veranda, coral masonry foundation and shingled colonial roofs in its tropical courtyard.
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
setup(top='grass')
# Local preview/render only: the repository normally retains its HQ denoiser.
if os.environ.get('MPV_LOCAL_NO_DENOISE') == '1':
    bpy.context.scene.cycles.use_denoising = False
    bpy.context.scene.render.threads_mode = 'FIXED'
    bpy.context.scene.render.threads = int(os.environ.get('MPV_RENDER_THREADS', '4'))
S = 0.105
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


def shrub_clusters(spots,seed=12,flowers=False):
    rng=random.Random(seed)
    clouds=[[],[],[]]
    for x,y,z,r in spots:
        for j in range(24):
            a=rng.uniform(0,math.tau);d=r*rng.uniform(.15,.76);rr=r*rng.uniform(.16,.29)
            clouds[j%3].append((PL.p(x+d*math.cos(a),y+d*math.sin(a),z+r*rng.uniform(.35,.65)),rr*S,rng.uniform(.68,1.03)))
    for i,c in enumerate(clouds):
        if c:blob_cloud('Detailed shrub foliage',M[('leaf','leafDark','blossom' if flowers else 'leaf')[i]],c,subdivisions=3)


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


def hip_detail(name,role,x0,y0,x1,y1,z,rise,over=.3,course=.35):
    # Closed hipped roof. Thin real shingle courses follow the slopes and a raised ridge.
    K.hip(role,x0,y0,x1,y1,z,rise,over)
    xa,xb=x0-over,x1+over;ya,yb=y0-over,y1+over
    cx,cy=(xa+xb)/2,(ya+yb)/2
    rx=max(0,((xb-xa)-(yb-ya))/2);ry=max(0,((yb-ya)-(xb-xa))/2)
    bottom=[(xa,ya),(xb,ya),(xb,yb),(xa,yb)]
    top=[(cx-rx,cy-ry),(cx+rx,cy-ry),(cx+rx,cy+ry),(cx-rx,cy+ry)]
    for k in range(4):
        j=(k+1)%4;A=Vector(bottom[k]);B=Vector(bottom[j]);C=Vector(top[k]);D=Vector(top[j])
        run=(C-A).length;n=max(3,int(run/course))
        for a in range(1,n):
            t=a/n;u=A.lerp(C,t);v=B.lerp(D,t)
            if (v-u).length>.10:bar(name+' laid course',M['roofEdge'],PL.p(*u,z+rise*t+.025),PL.p(*v,z+rise*t+.025),.055*S)
        bar(name+' hip cap',M['roofEdge'],PL.p(*A,z+.05),PL.p(*C,z+rise+.05),.15*S)
    if rx>0:bar(name+' ridge cap',M['roofEdge'],PL.p(cx-rx,cy,z+rise+.045),PL.p(cx+rx,cy,z+rise+.045),.16*S)
    if ry>0:bar(name+' ridge cap',M['roofEdge'],PL.p(cx,cy-ry,z+rise+.045),PL.p(cx,cy+ry,z+rise+.045),.16*S)


def rotate_and_render(name,turn=0):
    if turn:
        mat=Matrix.Rotation(math.radians(turn),4,'Z')
        for ob in bpy.context.scene.objects:
            if ob.type in ('MESH','CURVE','FONT') and ob.name not in ('plinth','turf'):
                ob.matrix_world=mat@ob.matrix_world
    render(name)


M['grass2']=material('Dry Caribbean lawn','#80ac55',.87,vary='#679246',vary_scale=10,bump=.21,bump_scale=160)
ground_all(M['grass2'])
M['plaster']=cavity(material('Pale blush clapboard','#e9bcb0',.66,vary='#f1d2c2',vary_scale=21,bump=.10),.045,.66)
M['basewall']=cavity(masonry('Coral limestone rubble','#ad9d82','#dcd4c1',scale=25,vary='#c7b699'),.04,.67)
M['roofShingle']=ashlar('Charcoal grey timber shingles','#54595f','#dedede','#697075',.47,.30,S,.82)
M['roofEdge']=material('Shingle course and ridge caps','#50575c',.78,vary='#6a7176',vary_scale=19)
M['shutter']=material('Painted sage window frames','#56816d',.60,vary='#719a83',vary_scale=20)
M['ivory']=cavity(material('Cream painted veranda joinery','#f3eedf',.67,vary='#e9ddc9'),.035,.66)
M['terrace']=ashlar('Terracotta stair treads','#aa6652','#dfc9b8','#c77b61',.53,.38,S)
M['path']=material('Compacted shell gravel','#c9bfaa',.90,vary='#e5d7be',vary_scale=18,bump=.33,bump_scale=280)
M['leafLight']=material('Sunlit tropical foliage','#7cbb4e',.83,vary='#93c663',vary_scale=20)
# Photo-documented upper wooden house and prominent veranda, masonry lower level.
K.box('base',-10,-3.9,10,4.9,-.11,2.45)
K.box('pink',-9.84,-3.76,9.84,4.74,2.36,6.48)
o=outline(-9.84,-3.76,9.84,4.74)
K.plinth('trim',outline(-10,-3.9,10,4.9),.38,.13)
K.string_course('trim',o,2.43,.17,.25)
K.cornice('ivory',o,6.55,.31,.52)
# Actual horizontal weatherboard boards with slightly projecting bottom edge.
for z in [2.56+j*.27 for j in range(14)]:
    K.band('pink',o,z,z+.045,.045)
for x in (-9.84,9.84):
    for y in (-3.76,4.74):
        K.box('trim',x-.13,y-.13,x+.13,y+.13,2.51,6.36)
# Main hip roof and low rear service wing roof, junction below the main eave.
hip_detail('Main cedar shingle roof','roof',-9.84,-3.76,9.84,4.74,6.48,3.25,.50,.34)
K.box('base',1.25,4.80,7.95,8.05,-.10,2.39)
K.box('pink',1.42,4.76,7.78,7.89,2.31,5.25)
o2=outline(1.42,4.76,7.78,7.89)
for z in [2.48+j*.27 for j in range(10)]:K.band('pink',o2,z,z+.045,.04)
K.string_course('ivory',o2,5.18,.22,.22)
hip_detail('Service wing shingle roof','roof',1.36,4.90,7.84,7.95,5.25,1.08,.27,.27)
# Shaded white louvre screens, each with muntins and deep individual slats.
for x in [-8.65,-6.40,-4.15,-1.90,1.90,4.15,6.40,8.65]:
    K.window(x,-3.76,3.04,1.65,2.51,0,-1,frame='shutter',glass='dark',bars=False,depth=.31,sill=False)
    for j in range(14):
        z=3.11+j*.165
        K.prism_x('ivory',x-.76,x+.76,[(-3.97,z),(-4.09,z+.057),(-4.09,z+.105),(-3.97,z+.046)])
    K.relief('shutter',x,-3.76,0,-1,.18,.34,[(-.068,3.04),(.068,3.04),(.068,5.57),(-.068,5.57)])
    K.relief('ivory',x,-3.76,0,-1,-.03,.38,[(-.96,2.87),(.96,2.87),(.96,3.00),(-.96,3.00)])
K.window(0,-3.76,2.51,1.6,3.14,0,-1,frame='shutter',glass='door',bars=False,sill=False,depth=.35,hood='cornice')
for y in (-2.43,.37,3.15):
    K.window(-9.84,y,3.31,1.25,1.87,-1,0,frame='shutter',glass='glass',depth=.27,hood='cornice')
    for sg in (-1,1):
        yy=y+sg*.96
        K.turned_box('shutter',-10.02,yy,.72,.11,3.25,5.24,math.pi/2+sg*.21)
        for j in range(10):
            z=3.34+j*.17
            K.relief('ivory',-10.04,yy,-1,0,.06,.12,[(-.29,z),(.29,z),(.29,z+.066),(-.29,z+.066)])
for y in (-2.3,.9,3.55):
    K.window(9.84,y,3.3,1.33,1.94,1,0,frame='shutter',glass='ivory',sill=True,bars=False,depth=.24)
for x in (-7.1,-3.3,4.5,7.8):
    K.window(x,-3.9,.24,1.27,1.8,0,-1,frame='trim',glass='ivory',bars=False,sill=False,depth=.23)
for y in (-1.8,2.4):
    K.window(-10,y,.38,1.12,1.48,-1,0,frame='trim',glass='door',sill=True,bars=False,depth=.23)
for x in (3.1,6.1):K.window(x,7.89,3.0,1.22,1.70,0,1,frame='shutter',glass='ivory',depth=.28,bars=False)
# Red tile staircase, sloping white masonry cheeks and coping.
stair('terrace',-1.15,1.15,-7.52,-3.87,0,2.44,14)
for x in (-1.39,1.39):
    K.prism_x('ivory',x-.20,x+.20,[(-7.67,-.08),(-3.85,-.08),(-3.85,3.05),(-7.67,.56)])
    K.prism_x('trim',x-.275,x+.275,[(-7.68,.52),(-3.85,3.00),(-3.85,3.14),(-7.68,.67)])
ground('Gravel courtyard',M['path'],[(-10.1,-10.9),(10.0,-10.9),(11.4,-5.1),(9.2,-4.0),(-9.5,-4.0),(-11.5,-6.2)])
# Picket boundary side, kept open toward the staircase.
for x in (-11.0,11.0):
    K.box('base',x-.19,-.5,x+.19,5.7,-.08,.42)
    for j in range(13):
        y=-.33+j*.47
        K.box('ivory',x-.08,y-.065,x+.08,y+.065,.40,1.20)
        K.prism_x('ivory',x-.079,x+.079,[(y-.07,1.19),(y+.07,1.19),(y,1.36)])
    for z in (.61,1.02):K.box('ivory',x-.065,-.54,x+.065,5.72,z,z+.10)
# Tropical vegetation away from the hero facade.
palm('Rear coconut palm',-8.4,7.2,5.7,2.4,seed=7)
palm('West garden coconut palm',-11.65,1.65,4.7,1.65,seed=29)
palm('Right coconut palm',10.1,3.8,5.3,2.2,seed=8)
palm('Garden coconut palm',9.8,-1.1,4.5,1.9,seed=5)
shrub_clusters([(-10.3,-5.7,0,.78),(-7.5,-4.9,0,.71),(-5,-4.75,0,.66),(5.4,-4.75,0,.79),(8,-5.05,0,.85),(10.2,-5,0,.75)],flowers=True)
K.people([(-6,-7.8),(-3.3,-9),(4.8,-7.5),(7.4,-8.7),(2.5,-10)],PL.people_scale(1.00))
K.build(roles({'base':M['basewall'],'pink':M['plaster'],'trim':M['ivory'],'roof':M['roofShingle'],'shutter':M['shutter'],'ivory':M['ivory'],'terrace':M['terrace']}))
rotate_and_render('wallblake-house')
