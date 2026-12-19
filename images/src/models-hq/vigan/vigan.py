# My Planet View HQ mini-diorama, metre-based original geometry.
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
def ellipsoid(name,mat,pl,x,y,z,rx,ry,rz,angle=0,subdivisions=2):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=subdivisions,radius=1,matrix=Matrix.Translation(pl.p(x,y,z))@Matrix.Rotation(angle,4,'Z')@Matrix.Diagonal((rx*pl.S,ry*pl.S,rz*pl.S,1)))
    return finish(name,bm,mat,smooth_all=True)

def ground(pl,name,mat,x0,y0,x1,y1,level=.035):
    return slab(name,mat,[pl.xy(x,y) for x,y in outline(x0,y0,x1,y1)],G-.004,G+level*pl.S,margin=.012,ground=False)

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

def outline(x0,y0,x1,y1):return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]

def role_materials(K,extra=None):
    out={'stone':M['limestone'],'trim':M['whiteStone'],'shade':M['travertineDark'],'roof':M['slate'],'glass':M['window'],'door':M['door'],'dark':M['shadow'],'recess':M['shadow'],'palm':M['leaf'],'iron':M['iron'],'lampGlass':M['white'],'brick':M['brick'],'white':M['white'],'wood':M['wood'],'gold':M['gold'],'green':M['leaf'],'steel':M['steel']}
    out.update(extra or {});return out

# Calle Crisologo: Ilocano/Spanish-Chinese bahay-na-bato, capiz windows, stone cobbles and kalesa.
setup('grass')
if os.environ.get('MPV_LOCAL_NO_DENOISE')=='1':
    bpy.context.scene.cycles.use_denoising=False
    bpy.context.scene.cycles.samples = min(bpy.context.scene.cycles.samples, 48)
    bpy.context.scene.render.threads_mode='FIXED'
    bpy.context.scene.render.threads=int(os.environ.get('MPV_RENDER_THREADS','4'))
S=.048; PL=Plan(S); K=Kit(PL)
def mat(key,color,vary,rough=.7,bump=.10,scale=90):
    M[key]=material(key,color,rough,vary=vary,vary_scale=12,bump=bump,bump_scale=scale)
mat('stone1','#d5c5ab','#ebddc0');mat('stone2','#b5a48b','#d4c7ac')
mat('brickBase','#ab8065','#cf9b7a');mat('plaster2','#eadac0','#c5bda9')
mat('plaster3','#e7c1a2','#d2ac8e');mat('plaster4','#d5c8b2','#bcb3a4')
mat('timber2','#483c32','#6b5141',.68);mat('timber3','#946b43','#b69562',.63)
mat('roof2','#9a5840','#b97b5e',.82);mat('roof3','#72463d','#85504a',.80)
mat('capiz','#d4ccb2','#eee4c7',.48);mat('cobble','#9b9386','#c7b9a6',.9,.24)
mat('path2','#c1b5a2','#d8cfba',.85)
M['stone2']=ashlar('Ground floor warm masonry blocks','#a69a8a','#d1c2ad','#d3c1a5',.93,.39,S)
M['stone1']=ashlar('Pale lime stone quoins','#d0c3ac','#e1d1b7','#e0d3ba',1.1,.55,S)
# Complete cobbled block on a round plinth with a central street.
bpy.data.objects['turf'].data.materials[0]=M['path2']
ground(PL,'Calle Crisologo cobble paving',masonry('Street cobbles','#ab9e8b','#7f776c',scale=33,rough=.9,vary='#c5b7a5'),-6.1,-30.8,6.1,30.8,.05)
for xx in (-6.7,6.7):
    ground(PL,'Stone pavement',M['stone1'],xx-.83,-25.5,xx+.83,25.5,.17)
    for j in range(32):
        y=-24+j*1.5
        if PL.r(xx,y)<30.1:K.box('stone2',xx-.16,y-.7,xx+.16,y+.7,.14,.28)
# Narrow horizontal raised terracotta roof courses, ridge and eave trims.
def roof(x0,y0,x1,y1,e,rise,role):
    over=.55;a=x0-over;b=x1+over;c=y0-over;d=y1+over;cx=(a+b)/2
    hip=min((b-a)*.43,(d-c)*.32);r0=c+hip;r1=d-hip
    # Four true hipped slopes; one watertight roof, hipped all four ends.
    vv=[PL.p(a,c,e),PL.p(b,c,e),PL.p(b,d,e),PL.p(a,d,e),PL.p(cx,r0,e+rise),PL.p(cx,r1,e+rise)]
    bm=bmesh.new();v=[bm.verts.new(q) for q in vv]
    for f in [(0,3,2,1),(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)]:bm.faces.new([v[i] for i in f])
    finish('Hipped clay tile roof',bm,M[role],smooth_sides=False)
    # Tile rows follow all four plane slopes, alternating broken seams for individual pans.
    for j in range(1,19):
        t=j/19;z=e+rise*t+.032
        for x in (a+(cx-a)*t,b-(b-cx)*t):
            ya=c+hip*t;yb=d-hip*t
            tube('Clay barrel tile course',M[role],[PL.p(x,ya,z),PL.p(x,yb,z)],.076*S,1)
            for k in range(1,max(2,int((yb-ya)/.54))):
                yy=ya+(yb-ya)*k/max(2,int((yb-ya)/.54))
                tube('Individual staggered clay pan seam',M[role],[PL.p(x,yy,z),PL.p(x+(cx-x)/25,yy,z+rise/25)],.034*S,1)
        for y in (c+hip*t,d-hip*t):
            xa=a+(cx-a)*t;xb=b-(b-cx)*t
            tube('Hip tile course',M[role],[PL.p(xa,y,z),PL.p(xb,y,z)],.075*S,1)
    tube('Rounded clay ridge tiles',M[role],[PL.p(cx,r0,e+rise+.05),PL.p(cx,r1,e+rise+.05)],.18*S,2)
    for xx,yy,ry in [(a,c,r0),(b,c,r0),(a,d,r1),(b,d,r1)]:
        tube('Hip ridge clay caps',M[role],[PL.p(xx,yy,e+.04),PL.p(cx,ry,e+rise+.04)],.11*S,2)
    for P,Q in [((a,c),(b,c)),((b,c),(b,d)),((b,d),(a,d)),((a,d),(a,c))]:
        bar('Heavy timber eaves board',M['timber2'],PL.p(*P,e-.06),PL.p(*Q,e-.06),.16*S)
# Upper-storey translucent capiz panels with dense square wooden lattice in readable scale.
def capiz(x,y,z,w,h,nx,ny,frame):
    # Narrow individually spaced surrounds prevent neighbouring coplanar frame slabs.
    K.opening(frame,x,y,z-.085,w+.17,h+.17,nx,ny,depth=.18)
    K.opening('capiz',x,y,z,w,h,nx,ny,depth=.24)
    hw=w/2+.14
    K.relief(frame,x,y,nx,ny,-.075,.28,[(-hw,z-.12),(hw,z-.12),(hw,z-.032),(-hw,z-.032)])
    u=Vector((-ny,nx));p=Vector((x,y));normal=Vector((nx,ny))*.144
    for k in range(1,5):
        q=p+u*(w*(k/5-.5))+normal
        bar('Capiz vertical lattice',M[frame],PL.p(*q,z+.05),PL.p(*q,z+h-.05),.047*S)
    for k in range(1,4):
        a=p-u*(w/2-.06)+normal;b=p+u*(w/2-.06)+normal;zz=z+h*k/4
        bar('Capiz transverse lattice',M[frame],PL.p(*a,zz),PL.p(*b,zz),.047*S)
# Bahay-na-bato: ground masonry, timber-framed upper floors projected over street.
def house(x0,y0,x1,y1,h,plaster,wood,roofm,side):
    n=side;fx=x0 if n<0 else x1;nx=n
    K.box('stone2',x0,y0,x1,y1,-.14,.45)
    K.box(plaster,x0,y0,x1,y1,.40,3.55)
    ext=.45;u0=x0-ext if n<0 else x0;u1=x1+ext if n>0 else x1;uf=u0 if n<0 else u1
    K.box(wood,u0,y0,u1,y1,3.51,3.90)
    K.box(wood,u0,y0,u1,y1,3.87,h-.16)
    for z in (3.78,4.36,h-.38):
        K.box(wood,u0-.08,y0-.08,u1+.08,y1+.08,z,z+.18)
    for yy in (y0+.15,y1-.15):
        K.box(wood,uf-.11,yy-.13,uf+.11,yy+.13,3.82,h-.20)
    W=y1-y0
    for j in range(3):
        yy=y0+(j+.5)*W/3
        capiz(uf,yy,4.57,W/3-.43,h-5.15,n,0,wood)
        # ventanillas, short panels beneath projecting windows.
        K.opening(wood,uf,yy,3.99,W/3-.47,.43,n,0,depth=.24)
        for k in range(5):
            yp=yy+(k-2)*(W/3-.52)/5
            cylinder('Turned ventanilla wooden baluster',M[wood],.065*S,.32*S,PL.p(uf+n*.20,yp,4.04),segs=12,r2=.047*S)
        if j==1: K.portal(fx,yy,.42,2.1,2.65,n,0,orders=2,shape='round',frame='stone1',inner='stone2',door=wood,step=.12)
        else:K.window(fx,yy,1.22,1.37,1.64,n,0,shape='round',frame='stone1',glass='door',depth=.24)
    # Carved cantilever brackets beneath overhanging timber storey.
    for j in range(6):
        yy=y0+(j+.5)*W/6
        K.side_prism(wood,fx,yy,n,0,.20,[(0,3.08),(.13,3.25),(.21,3.47),(.55,3.70),(0,3.70)])
    for k in range(7):
        yy=y0+(k+.5)*W/7
        K.relief('stone2',fx,yy,n,0,-.02,.13,[(-.12,.48),(.12,.48),(.12,3.37),(-.12,3.37)])
    # Outer long walls remain detailed where the camera sees the west row.
    ox=x1 if n<0 else x0;oxn=-n
    for j in range(3):
        yy=y0+(j+.5)*W/3
        capiz(ox,yy,4.57,W/3-.62,h-5.15,oxn,0,wood)
        K.window(ox,yy,1.13,1.3,1.64,oxn,0,frame='stone1',glass='door',depth=.22)
    # Visible south end, stone corner quoins, Spanish-style timber window bays.
    for xx in (u0+.20,u1-.20):
        K.box(wood,xx-.14,y0-.13,xx+.14,y0+.11,3.85,h-.25)
        for k in range(6):
            K.box('stone1',xx-.26,y0-.07,xx+.26,y0+.22,.42+k*.49,.68+k*.49)
    for j in range(2):
        xx=u0+(j+.5)*(u1-u0)/2
        capiz(xx,y0,4.55,2.0,h-5.15,0,-1,wood)
        K.window(xx,y0,.97,1.28,1.92,0,-1,frame='stone1',glass='door',depth=.22)
    roof(u0,y0,u1,y1,h-.14,1.9+(h-7.3)*1.4,roofm)
    # Roof eave corbels on the front.
    for j in range(7):
        yy=y0+(j+.5)*W/7
        K.box(wood,uf+n*.03,yy-.09,uf+n*.40,yy+.09,h-.68,h-.19)
house(7.7,-18.4,16.9,-9.6,7.19,'plaster2','timber3','roof2',-1)
house(7.9,-9.0,17.8,2.6,9.20,'plaster3','timber2','roof3',-1)
house(7.6,3.2,18.8,14.6,8.12,'stone1','timber2','roof2',-1)
house(7.6,15.0,15.6,23,7.40,'plaster4','timber3','roof3',-1)
house(-17.0,1.0,-7.65,10.8,7.85,'plaster4','timber2','roof3',1)
house(-16.0,11.2,-7.7,21.1,7.45,'plaster2','timber3','roof2',1)
# Decorative small iron street lamps along edge of pedestrian way.
for x,y in [(-6.35,-17),(6.38,-12),(-6.38,4),(6.38,10),(-6.38,17)]:K.lamp(x,y,3.5)
# A miniature kalesa; wooden spoked wheels, canopy, seating and horse.
M['horse']=material('Bay horse','#845235',.83,vary='#ae7852')
M['mane']=material('Horse dark mane','#3c3027',.87)
M['canopy']=material('Kalesa canopy','#274c3a',.84,vary='#466954')
def horse(cx,cy):
    ellipsoid('Horse barrel',M['horse'],PL,cx,cy,1.54,.41,.89,.53,subdivisions=3)
    ellipsoid('Horse hindquarters',M['horse'],PL,cx,cy+.62,1.57,.45,.52,.55,subdivisions=3)
    ellipsoid('Horse chest',M['horse'],PL,cx,cy-.51,1.65,.38,.44,.58,subdivisions=3)
    tube('Horse neck',M['horse'],[PL.p(cx,cy-.52,1.8),PL.p(cx,cy-.76,2.27),PL.p(cx,cy-1.0,2.54)],.25*S,3)
    ellipsoid('Horse head',M['horse'],PL,cx,cy-1.18,2.5,.24,.40,.29,subdivisions=3)
    ellipsoid('Horse muzzle',M['mane'],PL,cx,cy-1.39,2.40,.17,.23,.16,subdivisions=2)
    for s in (-1,1):
        for v in (-.48,.52):
            tube('Horse legs',M['horse'],[PL.p(cx+s*.24,cy+v,1.42),PL.p(cx+s*.22,cy+v+.13*math.sin(v*5),.7),PL.p(cx+s*.22,cy+v-.08,.15)],.11*S,2)
            ellipsoid('Hoof',M['mane'],PL,cx+s*.22,cy+v-.08,.13,.13,.16,.14,subdivisions=2)
        tube('Upright ears',M['horse'],[PL.p(cx+s*.14,cy-1.05,2.71),PL.p(cx+s*.18,cy-1.02,3.04)],.078*S,2)
    tube('Horse tail',M['mane'],[PL.p(cx,cy+1.0,1.85),PL.p(cx,cy+1.34,1.47),PL.p(cx,cy+1.40,.72)],.12*S,3)
cx=-.7;cy=-8.5;horse(cx,cy)
K.box('timber3',cx-.66,cy+2.38,cx+.66,cy+4.25,.67,1.35)
K.box('timber2',cx-.63,cy+3.25,cx+.63,cy+3.98,1.32,1.66)
for s in (-1,1):
    xx=cx+s*.80
    tube('Carriage shaft',M['timber2'],[PL.p(xx,cy+.14,1.44),PL.p(xx,cy+2.62,.99)],.065*S,1)
    # wheels lie in yz plane.
    points=[PL.p(xx,cy+3.31+.72*math.cos(i*math.tau/48),.80+.72*math.sin(i*math.tau/48)) for i in range(49)]
    tube('Kalesa wheel rim',M['timber2'],points,.07*S,2)
    for i in range(10):
        a=i*math.tau/10;bar('Wheel spoke',M['timber3'],PL.p(xx,cy+3.31,.8),PL.p(xx,cy+3.31+.67*math.cos(a),.8+.67*math.sin(a)),.04*S)
    for yy in (cy+2.44,cy+4.17):
        bar('Canopy post',M['timber2'],PL.p(cx+s*.63,yy,1.33),PL.p(cx+s*.65,yy,2.30),.08*S)
K.prism_y('canopy',cy+2.28,cy+4.32,[(cx-.78,2.28),(cx+.78,2.28),(cx,2.59)])
# A few laid flower beds and low planted square courtyards occupy the open side.
M['garden']=material('Small courtyard lawn','#8ea455',.9,vary='#a4b767')
for x,y,w,d in [(-14,-11,8,9),(-20,-1,5,8),(-11,-22,5,3),(21,1,3,14)]:
    poly=rect(*PL.xy(x,y),w*S,d*S)
    slab('Courtyard planted lawn',M['garden'],poly,G-.002,G+.011,margin=.02,ground=False)
    for xx in (x-w/2,x+w/2):
        K.box('stone1',xx-.11,y-d/2,xx+.11,y+d/2,.20,.47)
for i,(x,y) in enumerate([(-12,-8),(-17,-3),(-22,3),(20,3),(20,-7),(-10,-21),(-19,13)]):
    leafy_tree('Street garden tree',x,y,4.5,1.7,seed=i+2)
K.people([(-4.9,-11),(4.6,-6),(-3.6,6),(4.6,13),(.1,19),(-4.5,-21)],PL.people_scale(1.45))
K.build(role_materials(K,{k:M[k] for k in ['stone1','stone2','plaster2','plaster3','plaster4','timber2','timber3','roof2','roof3','capiz','canopy']}))
render('vigan')
