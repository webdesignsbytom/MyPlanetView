# Wat Phou, Laos: the upper Khmer sanctuary, sandstone porch and brick cella, approached by worn stone terraces and a frangipani-lined stair.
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
S = 0.055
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
        p.extend([(y,z0+(z1-z0)*(i+1)/n+(.035*math.sin((i+1)*2.1) if i<n-1 else 0)),(y,z0+(z1-z0)*i/n+(.035*math.sin(i*2.1) if i else 0))])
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


M['ground2']=material('Dry green hillside','#739248',.90,vary='#8da35d',vary_scale=9,bump=.23,bump_scale=170)
ground_all(M['ground2'])
M['laterite']=cavity(ashlar('Weathered laterite retaining blocks','#8d795f','#e5dcce','#a89270',2.1,.80,S),.047,.63)
M['stone2']=cavity(ashlar('Ancient grey buff sandstone','#8c7774','#b8a69e','#ad9288',2.0,.80,S),.058,.59)
M['cut']=cavity(material('Carved Khmer sandstone','#b6a79d',.81,vary='#96877f',vary_scale=17,bump=.17,bump_scale=180),.049,.62)
M['brick2']=cavity(ashlar('Weathered reddish brick','#a86a50','#e8d9c5','#b37b5b',.72,.32,S),.047,.64)
M['gravel2']=material('Ancient dusty terrace gravel','#bcad87',.90,vary='#d0bd96',vary_scale=17,bump=.26,bump_scale=160)
M['leafLight']=material('Frangipani young leaves','#90b85d',.82,vary='#a3c878')
# Three compact terraces with rough low retaining fronts and broad flights.
# Every flight is a separate stepped solid ending before the next retaining wall.
for level,(x,y0,y1,z0,z1) in enumerate([(19.5,-5.4,16.3,-.10,2.38),(16.2,.55,16.45,2.28,4.75),(13.6,5.9,16.75,4.64,7.12)]):
    K.box('laterite',-x,y0,x,y1,z0,z1)
    K.band('trim',outline(-x,y0,x,y1),z1-.34,z1-.11,.19)
    # sandstone coping stones, deliberately irregular raised blocks on the flanks
    rng=random.Random(520+level)
    for sg in (-1,1):
        for j in range(7):
            u=4.0+(x-4.0)*(j+.5)/7
            if rng.random()<.83:
                w=(x-4)/7-.15;h=rng.uniform(.13,.33)
                K.box('laterite',sg*u-w/2,y0-.13,sg*u+w/2,y0+.51,z1-.14,z1+h)
stair('trim',-3.15,3.15,-13.3,-5.43,0,2.38,12)
stair('trim',-3.05,3.05,-5.39,.52,2.38,4.75,12)
stair('trim',-2.90,2.90,.62,5.88,4.75,7.12,12)
# Fractured side walls on either side of each flight; not a smooth ramp.
for sg in (-1,1):
    for y0,y1,z0,z1,w in [(-13.3,-5.43,0,2.38,3.45),(-5.39,.52,2.38,4.75,3.35),(.62,5.88,4.75,7.12,3.20)]:
        for j in range(6):
            a=j/6;b=(j+1)/6;ya=y0+(y1-y0)*a;yb=y0+(y1-y0)*b
            h=z0+(z1-z0)*b+.25
            K.box('laterite',sg*w-.26,ya,sg*w+.26,yb-.035,z0-.07,h)
# The rectangular sanctuary has ACTUAL door openings and an open ruined roof.
# The main hall is sandstone, rear cella is red brick. Three east door openings.
z=7.12
K.box('stone',-10.8,6.9,10.8,14.25,z-.08,z+.50)
K.band('trim',outline(-10.8,6.9,10.8,14.25),z+.14,z+.42,.23)
F=7.25; B=13.95; L=-10.35; R=10.35; floor=z+.48; top=14.32
# Sections across the east/front wall, open at each doorway.
doors=[(-7.05,2.05),(0,2.65),(7.05,2.05)]
ends=[L]+[v for x,w in doors for v in (x-w/2,x+w/2)]+[R]
for i in range(0,len(ends)-1,2):
    K.box('stone',ends[i],F,ends[i+1],F+.80,floor,top)
for x,w in doors:
    K.box('stone',x-w/2,F,x+w/2,F+.8,floor+4.25,top)
# Back wall, actual interior passage to brick shrine, side openings.
for xa,xb in [(L,-1.55),(1.55,R)]:
    K.box('stone',xa,B-.72,xb,B,floor,top-.35)
K.box('stone',-1.55,B-.72,1.55,B,floor+4.2,top-.35)
for x in (L,R):
    for ya,yb in [(F+.8,9.1),(11.2,B-.72)]:
        K.box('stone',x-.42,ya,x+.42,yb,floor,top-.4)
    K.box('stone',x-.42,9.1,x+.42,11.2,floor+4.07,top-.4)
# Unroofed brick cella, with disintegrated crown; smaller square behind hall.
for xa,ya,xb,yb in [(-5.7,14.01,-4.75,19.5),(4.75,14.01,5.7,19.5),(-4.75,18.6,4.75,19.5),(-4.75,14.01,-1.40,14.82),(1.40,14.01,4.75,14.82)]:
    K.box('brick2',xa,ya,xb,yb,z+.01,15.30)
    K.band('trim',outline(xa,ya,xb,yb),z+.15,z+.43,.06)
# Brick courses project on the ruined rear wall; open centre and uneven rim.
rng=random.Random(74)
for sg in (-1,1):
    for i in range(6):
        h=15.01+i*.41; x=sg*(5.25-i*.30);y0=14.0+i*.26;y1=19.38-i*.25
        K.box('brick2',x-.47,y0,x+.47,y1,h,h+.45)
    for i in range(8):
        xx=sg*(3.0+i*.31); yy=19.0-rng.uniform(0,.45)
        K.box('brick2',xx-.23,yy-.31,xx+.22,yy+.3,15.10,15.57+rng.random()*.36)
# Door and false-window carving in the Baphuon-period Khmer idiom.
def khmer_portal(x,y,nx,ny,w,h,b,pedh):
    def P(u,d,zz):return PL.p(x-ny*u+nx*d,y+nx*u+ny*d,zz)
    def prof(role,p,d0,d1):K.relief(role,x,y,nx,ny,d0,d1,p)
    # Layered jambs and continuous cornice, with engraved panels.
    for j in range(3):
        ww=w/2+.11+j*.20;hi=b+h+j*.13
        for sg in (-1,1):
            u=sg*ww
            prof('trim',[(u-.10,b),(u+.10,b),(u+.10,hi),(u-.10,hi)],-.08,.28+j*.11)
        prof('trim',[(-ww-.10,hi),(ww+.10,hi),(ww+.10,hi+.15),(-ww-.10,hi+.15)],-.08,.34+j*.11)
    for sg in (-1,1):
        u=sg*(w/2+.80)
        pos=P(u,.46,b)
        cylinder('Octagonal Khmer colonnette',M['cut'],.21*S,h*S,pos,segs=8,r2=.18*S)
        for k in range(13):
            cylinder('Ringed colonnette bands',M['cut'],(.25 if k in (0,12) else .218)*S,.13*S,P(u,.46,b+.07+k*(h-.14)/12),segs=8)
    # Deep carved lintel relief, leaf curls and beadwork, pointed NAGA fronton.
    hw=w/2+1.03; zz=b+h+.52
    prof('trim',[(-hw,zz),(hw,zz),(hw,zz+.64),(-hw,zz+.64)],-.05,.68)
    for j in range(11):
        u=-hw+.19+(2*hw-.38)*j/10
        pts=[P(u+.14*math.cos(a),.70,zz+.31+.19*math.sin(a)) for a in [k*math.tau/16 for k in range(17)]]
        tube('Lotus and foliage lintel relief',M['cut'],pts,.052*S,1)
    for j in range(3):
        a=zz+.61+j*.11
        prof('trim',[(-hw-.11,a),(hw+.11,a),(hw+.11,a+.08),(-hw-.11,a+.08)],-.06,.73-j*.025)
    base=zz+.98
    # Flame tip and steep ogee shoulder: rising serpentine edges terminate in multiheaded naga.
    rim=[(-hw,base+.26),(-hw*.80,base+.36),(-hw*.60,base+.67),(-hw*.39,base+pedh*.49),(-hw*.19,base+pedh*.70),(0,base+pedh),(hw*.19,base+pedh*.70),(hw*.39,base+pedh*.49),(hw*.60,base+.67),(hw*.80,base+.36),(hw,base+.26)]
    shape=[(-hw,base),(hw,base)]+list(reversed(rim))
    prof('trim',shape,-.06,.53)
    inner=[(u*.80,base+.10+(v-base)*.77) for u,v in shape]
    prof('shade',inner,.53,.57)
    for j in range(2):
        tube('Pointed flame-shaped naga arch',M['cut'],[P(u*(1-j*.10),.63+j*.045,base+.03+(v-base)*(1-j*.10)) for u,v in rim],(.15-j*.055)*S,2)
    for sg in (-1,1):
        # Five upright serpent hoods at each lower corner, fan-shaped guard.
        for k in range(5):
            u=sg*(hw+.10+(k-2)*.115);hh=.55+.12*(2-abs(k-2))
            pts=[P(sg*(hw-.08),.66,base+.12),P(u,.70,base+.28),P(u+sg*.035,.70,base+hh)]
            tube('Naga upturned neck',M['cut'],pts,.085*S,2)
            prof('trim',[(u-.10,base+hh-.10),(u+.10,base+hh-.10),(u+.13,base+hh+.08),(u,base+hh+.23),(u-.13,base+hh+.08)],.63,.84)
    # Pediment carved central figure and nested lotus motifs.
    prof('trim',[(-.31,base+.12),(.31,base+.12),(.19,base+.42),(.13,base+pedh*.57),(0,base+pedh*.71),(-.13,base+pedh*.57),(-.19,base+.42)],.59,.73)
    for sg in (-1,1):
        for j in range(3):
            u=sg*(.45+j*.31);v=base+.34+(2-j)*.14
            tube('Carved foliage on tympanum',M['cut'],[P(u+.12*math.cos(a),.67,v+.15*math.sin(a)) for a in [k*math.tau/16 for k in range(17)]],.044*S,1)
for x,w in doors:
    khmer_portal(x,F,0,-1,w,4.22,floor,3.45 if x==0 else 2.85)
for x,nx in [(L,-1),(R,1)]:
    khmer_portal(x+nx*.42,10.15,nx,0,2.10,4.04,floor,2.6)
# Blind stone windows with turned balusters and carved frames, dark inner panel.
for x in (-3.55,3.55):
    K.window(x,F,floor+.63,1.62,2.7,0,-1,frame='trim',glass='shade',bars=False,hood='cornice',depth=.20)
    for j in range(5):
        xx=x-.62+j*.31
        cylinder('Turned false window baluster',M['cut'],.10*S,2.64*S,PL.p(xx,F-.28,floor+.70),segs=12,r2=.085*S)
        for k in range(5):
            cylinder('Turned baluster rings',M['cut'],.13*S,.13*S,PL.p(xx,F-.28,floor+.81+k*.51),segs=12)
# Low relief standing devata panels between temple door and blind windows.
for xx in (-9.35,-5.0,5.0,9.35):
    zz=floor+.72;hh=2.30
    K.relief('shade',xx,F,0,-1,.02,.065,[(-.46,zz),(.46,zz),(.46,zz+hh),(0,zz+hh+.36),(-.46,zz+hh)])
    K.relief('trim',xx,F,0,-1,.065,.18,[(-.24,zz+.16),(.24,zz+.16),(.15,zz+1.18),(.35,zz+1.50),(.18,zz+1.72),(0,zz+2.13),(-.18,zz+1.72),(-.35,zz+1.50),(-.15,zz+1.18)])
    for k in range(3):
        u=(k-1)*.10
        tube('Devata skirt engraved fold',M['cut'],[PL.p(xx+u,F-.19,zz+.24),PL.p(xx+u*.75,F-.19,zz+1.10)],.027*S,1)
# Partial surviving eaves and toppled vault fragments, NOT a full roof.
for xa,xb in [(-10.3,-5.0),(5.0,10.3)]:
    K.box('stone',xa,F+.62,xb,F+1.72,top-.19,top+.25)
    K.box('trim',xa,F+.45,xb,F+.82,top+.02,top+.34)
for x in (L,R):
    K.box('stone',x-.39,11.25,x+.39,13.65,top-.41,top+.10)
K.box('stone',-9.9,13.15,-4.7,13.96,top-.35,top+.22)
# Discoloured lichen patches naturally vary over sandstone surfaces, integrated into material.
for mat in (M['stone2'],M['cut']):
    nt=mat.node_tree;n,l=nt.nodes,nt.links; bs=n['Principled BSDF']; src=bs.inputs['Base Color'].links[0].from_socket
    co=next(q for q in n if q.bl_idname=='ShaderNodeTexCoord'); no=n.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=34;no.inputs['Detail'].default_value=3;l.new(co.outputs['Object'],no.inputs['Vector'])
    ra=n.new('ShaderNodeValToRGB');ra.color_ramp.elements[0].position=.59;ra.color_ramp.elements[1].position=.73;l.new(no.outputs['Fac'],ra.inputs['Fac'])
    mix=n.new('ShaderNodeMixRGB');l.new(ra.outputs['Color'],mix.inputs[0]);l.new(src,mix.inputs[1]);mix.inputs[2].default_value=lin('#64675a');l.new(mix.outputs[0],bs.inputs['Base Color'])
# Exposed ruined masonry along the terrace shoulders.
rng=random.Random(55)
for xlim,ylo,yhi,z in [(19.1,-4.9,.3,2.38),(15.6,1.1,5.6,4.75),(13.1,6.3,7.6,7.12)]:
    for sg in (-1,1):
        for j in range(11):
            x=sg*rng.uniform(5.3,xlim-.4);y=rng.uniform(ylo,yhi)
            w=rng.uniform(.42,1.0);K.turned_box('stone',x,y,w,w*.75,z-.065,z+rng.uniform(.10,.29),rng.uniform(0,math.pi))
# Sparse grey-trunked frangipani, branching into each crown with clusters of pale flowers.
M['barkGrey']=material('Frangipani grey bark','#8a8174',.87,vary='#b0a396',bump=.18)
M['leafLight']=material('Frangipani young leaves','#91a963',.82,vary='#b0bd78')
def frangipani(x,y,z,h,r,seed):
    rr=random.Random(seed);bend=rr.uniform(-.55,.55)
    tube('Crooked grey frangipani trunk',M['barkGrey'],[PL.p(x,y,z),PL.p(x+bend*.35,y+.15,z+h*.37),PL.p(x+bend,y-.25,z+h*.68)],.14*S,2)
    clusters=[[],[],[]];flowers=[]
    for j in range(5):
        a=j*math.tau/5+rr.uniform(-.20,.20);cx=x+r*.72*math.cos(a);cy=y+r*.72*math.sin(a);cz=z+h*rr.uniform(.77,1.02)
        tube('Forked frangipani branch',M['barkGrey'],[PL.p(x+bend*.6,y,z+h*.51),PL.p((x+cx)/2,(y+cy)/2,cz-.45),PL.p(cx,cy,cz)],.07*S,2)
        for k in range(9):
            a2=rr.uniform(0,math.tau);d=rr.uniform(.05,r*.30)
            clusters[k%3].append((PL.p(cx+d*math.cos(a2),cy+d*math.sin(a2),cz+rr.uniform(-.04,.23)),rr.uniform(.16,.24)*S,.62))
        for k in range(5):
            flowers.append((PL.p(cx+rr.uniform(-.20,.20),cy+rr.uniform(-.20,.20),cz+.26),.092*S,.66))
    for k,g in enumerate(clusters):blob_cloud('Sparse frangipani leaf clusters',M[('leaf','leafDark','leafLight')[k]],g,subdivisions=2)
    blob_cloud('White frangipani blossoms',M['white'],flowers,subdivisions=2)
for i,(x,y,z,h,r) in enumerate([(-7.0,-11,0,3.9,1.65),(7,-10.5,0,4.1,1.7),(-7.2,-2.9,2.38,4.2,1.45),(7.4,-2.5,2.38,4.1,1.5),(-7.5,3.6,4.75,4.4,1.55),(7.6,3.1,4.75,4.3,1.5)]):
    frangipani(x,y,z,h,r,78+i)
ground('Worn lower approach',M['gravel2'],[(-7,-18),(7,-18),(5,-13.35),(-5,-13.35)])
for i,(x,y) in enumerate([(-13,-9),(-10,-11),(12,-8),(15,-5),(-16,-5),(11,-4)]):
    K.turned_box('stone',x,y,1.25,.92,-.08,.40,(i%4)*.53)
K.people([(-2,-15),(2,-15),(-5,-17),(6,-11),(-4.7,-3.5,2.38),(0,4.4,6.45),(-5.2,6.9,7.12),(6,7.0,7.12)],PL.people_scale(1.12))
K.build(roles({'stone':M['stone2'],'trim':M['cut'],'shade':M['laterite'],'laterite':M['laterite'],'brick2':M['brick2']}))
rotate_and_render('wat-phou')
