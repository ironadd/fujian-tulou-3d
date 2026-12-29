"""He'an Lou | independent architectural study | Blender 5.3 / metres."""
import bpy,sys,os,time,math,random,collections,json
from pathlib import Path
from mathutils import Vector as V, Matrix
from math import sin,cos,pi,sqrt,radians,atan2
from random import uniform as rr,choice
base=Path(__file__).resolve().parents[1]
dst=base/'Release'; work=base/'work'; tex=dst/'Textures'
sys.path.insert(0,str(work))
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
S.unit_settings.system='METRIC'
S.name='HEAN | Earth and Timber'
N=36; da=2*pi/N
M={}; cols={}; stats={}; lod=0; B=None; tick=time.time()
def say(*args):print('TULOU',int(time.time()-tick),*args,flush=True)
def material(key,c=None,rough=.69,metal=0,light=0):
    m=M[key]=bpy.data.materials.new(key)
    m.use_nodes=True;t=m.node_tree; b=t.nodes.get('Principled BSDF')
    b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if c:
        color=(*[(k/255)**2.2 for k in c],1)
        b.inputs['Base Color'].default_value=color;m.diffuse_color=color
        if light:
            b.inputs['Emission Color'].default_value=color;b.inputs['Emission Strength'].default_value=light
    else:
        uv=t.nodes.new('ShaderNodeTexCoord');uv.location=(-1010,160)
        for i,name in enumerate(['Color','Rough','Normal']):
            im=bpy.data.images.load(str(tex/f'{key}_{name}.png'),check_existing=True)
            if i:im.colorspace_settings.name='Non-Color'
            node=t.nodes.new('ShaderNodeTexImage');node.image=im;node.location=(-785,420-360*i)
            t.links.new(uv.outputs['UV'],node.inputs['Vector']);o=node.outputs['Color']
            if i==2:
                nm=t.nodes.new('ShaderNodeNormalMap');nm.location=(-360,-300)
                t.links.new(o,nm.inputs['Color']);o=nm.outputs[0]
            t.links.new(o,b.inputs[['Base Color','Roughness','Normal'][i]])
    return m
for k in 'Earth Cedar Walnut Chestnut Pantile Fieldstone Flagstone Granite Turf'.split():material(k)
for k,c in dict(Earth=(194,133,80),Cedar=(113,68,40),Walnut=(73,43,33),Chestnut=(159,92,49),Pantile=(65,70,74),Fieldstone=(118,107,93),Flagstone=(144,135,119),Granite=(145,138,128),Turf=(102,105,54)).items():
    M[k].diffuse_color=(*[(i/255)**2.2 for i in c],1)
for k,c in dict(Slate=(63,65,64),Ash=(85,84,79),Bone=(224,200,156),Plaster=(193,168,130),Ink=(28,25,22),Soot=(40,35,29),Seal=(144,32,17),Cinnabar=(181,43,22),Clay=(136,72,44),Jade=(57,82,67),Leaf=(85,111,47),Olive=(124,138,60),Pine=(45,70,32),Spring=(160,158,70),Sand=(166,145,102),Studio=(209,208,198)).items():material(k,c)
material('Silk',(228,39,14),.52,0,.34);material('Brass',(221,159,67),.37,.58)
material('Paper',(238,182,105),.69,0,.32);material('Water',(43,71,65),.13,.23)
def unit(v):
    return V(v).normalized()
def P(a,r,z=0,u=0):return V((sin(a)*r+cos(a)*u,-cos(a)*r+sin(a)*u,z))
def init(group,name,p=(0,0,0),bev=0,stage=False):
    global B
    finish()
    B=[group,name,V(p),[],[],[],[],[],bev,stage]
def finish():
    global B
    if not B:return
    group,name,p,vs,fs,mi,uv,smooth,bevel,stage=B;B=None
    if not fs:return
    if group not in cols:
        c=cols[group]=bpy.data.collections.new(group)
        S.collection.children.link(c)
    me=bpy.data.meshes.new(name)
    me.from_pydata(vs,[],fs);me.update()
    ob=bpy.data.objects.new(name,me);cols[group].objects.link(ob);ob.location=p
    kinds=list(dict.fromkeys(mi))
    for k in kinds:me.materials.append(M[k])
    from array import array
    me.polygons.foreach_set('material_index',array('i',(kinds.index(k) for k in mi)))
    me.polygons.foreach_set('use_smooth',array('b',smooth))
    me.uv_layers.new(name='UV0_Tiled',do_init=False).data.foreach_set('uv',array('f',uv))
    me.update()
    ob['layer']='STAGE' if stage else 'MODEL'
    if bevel and lod==0:
        md=ob.modifiers.new('Worn arris','BEVEL');md.width=bevel;md.segments=1;md.limit_method='ANGLE';md.angle_limit=.68
        md.use_clamp_overlap=False;md.harden_normals=False;md.width=.003
    return ob
def verts(v):
    s=len(B[3]);B[3].extend([V(pt)-B[2] for pt in v]);return s
sc={'Earth':6.4,'Flagstone':5.4,'Fieldstone':5.5,'Granite':2.6,'Turf':4.5,'Cedar':3.3,'Walnut':2.5,'Chestnut':3.1,'Pantile':3.7}
def face(indices,k,uv=None,smooth=False):
    B[4].append(indices);B[5].append(k);B[7].append(smooth)
    if uv is None:
        vs=[B[3][i] for i in indices];ex=vs[1]-vs[0];ey=vs[-1]-vs[0]
        normal=ex.cross(ey).normalized()
        if abs(normal.z)>.92:U=V((1,0,0));W=V((0,1,0))
        else:
            U=V((-normal.y,normal.x,0)).normalized();W=normal.cross(U)
            if k in ('Cedar','Chestnut','Walnut') and max(v.z for v in vs)-min(v.z for v in vs)>max(abs(ex.dot(U)),abs(ey.dot(U))):U,W=W,-U
        scl=sc.get(k,3.0);uv=[(pt.dot(U)/scl,pt.dot(W)/scl) for pt in vs]
    B[6].extend(c for pair in uv for c in pair)
def loopfaces(bot,top,k,cap=True,smooth=False):
    n=len(bot);s=verts(list(bot)+list(top))
    if cap:face(tuple(reversed(range(s,s+n))),k);face(tuple(range(s+n,s+n*2)),k)
    for i in range(n):
        j=(i+1)%n
        face((s+i,s+j,s+n+j,s+n+i),k,None,smooth)
def block(k,p,d,a=0):
    x,y,z=[m*.5 for m in d];p=V(p)
    X=V((cos(a)*x,sin(a)*x,0));Y=V((-sin(a)*y,cos(a)*y,0));Z=V((0,0,z))
    q=[p-X-Y,p+X-Y,p+X+Y,p-X+Y]
    loopfaces([c-Z for c in q],[c+Z for c in q],k)
def bx(k,a,x,r,z,l,w,h):block(k,P(a,r,z,x),(l,w,h),a)
def beam(k,p,q,w,h=None):
    p=V(p);q=V(q);e=(q-p).normalized()
    u=e.cross(V((0,0,1)) if abs(e.z)<.998 else V((0,1,0))).normalized()
    v=e.cross(u)*((h or w)*.5);u*=w*.5
    D=[-u-v,u-v,u+v,-u+v]
    loopfaces([p+d for d in D],[q+d for d in D],k)
def rod(k,p,q,r,n=8,r2=None,smooth=True):
    p=V(p);q=V(q);e=(q-p).normalized()
    u=e.cross(V((0,0,1)) if abs(e.z)<.998 else V((0,1,0))).normalized();v=e.cross(u)
    D=[u*cos(t*2*pi/n)+v*sin(t*2*pi/n) for t in range(n)]
    loopfaces([p+d*r for d in D],[q+d*(r if r2 is None else r2) for d in D],k,True,smooth)
def drum(k,p,r,h,n=12,r2=None,smooth=True):
    x,y,z=p;rod(k,(x,y,z-h*.5),(x,y,z+h*.5),r,n,r2,smooth)
def wheel(k,p,profile,n=16):
    x,y,z=p
    for j,((r,b),(R,t)) in enumerate(zip(profile,profile[1:])):
        if t>b:drum(k,(x,y,z+(t+b)*.5),r,t-b,n,R)
def arc(k,a,b,r1,r2,z1,z2,n=1,continuous=False):
    # sector with square end caps and UV coordinates continuous round drum
    pts=[]
    for i in range(n+1):
        t=a+(b-a)*i/n
        pts.extend([P(t,r2,z1),P(t,r1,z1),P(t,r2,z2),P(t,r1,z2)])
    s=verts(pts)
    face((s,s+2,s+3,s+1),k)
    e=s+4*n
    face((e,e+1,e+3,e+2),k)
    for i in range(n):
        j=s+4*i;t=a+(b-a)*i/n;u=a+(b-a)*(i+1)/n
        scl=sc.get(k,4)
        uv=[(t*r2/scl,z1/scl),(u*r2/scl,z1/scl),(u*r2/scl,z2/scl),(t*r2/scl,z2/scl)]
        face((j,j+4,j+6,j+2),k,uv if continuous else None,continuous)
        face((j+1,j+3,j+7,j+5),k,None,continuous)
        face((j+2,j+6,j+7,j+3),k)
        face((j,j+1,j+5,j+4),k)
def lantern(p,size=1):
    x,y,z=p;S=size
    def L(k,d,r,h,n=12,rt=None):drum(k,(x,y,z+d*S),r*S,h*S,n,rt*S if rt is not None else None)
    L('Walnut',.425,.014,.47,6);L('Brass',.295,.139,.072);L('Brass',-.295,.132,.073)
    if lod==0:
        if S>1.15:
            for j in range(14):
                a=2*pi*j/14
                t=.034*S
                rod('Cinnabar',(x+t*cos(a),y+t*sin(a),z-.383*S),(x+t*1.55*cos(a),y+t*1.55*sin(a),z-rr(.61,.67)*S),.009*S,4)
        pr=[(.123,-.285),(.215,-.211),(.26,-.105),(.27,0),(.26,.105),(.215,.211),(.123,.285)]
        wheel('Silk',(x,y,z),[(u*S,v*S) for u,v in pr],12)
        L('Cinnabar',-.46,.049,.25,8,.027);L('Brass',-.361,.042,.05)
        for d in (-.214,.214):L('Brass',d,.218,.014)
        if S>1.1:
            for j in range(12):
                a=2*pi*j/12
                for (u,v),(w,t) in zip(pr,pr[1:]):
                    rod('Cinnabar',(x+cos(a)*u*S,y+sin(a)*u*S,z+v*S),(x+cos(a)*w*S,y+sin(a)*w*S,z+t*S),.006,4)
            for v in [-.25,.25]:L('Brass',v,.18,.021)
    else:
        L('Silk',-.14,.128,.28,8,.269);L('Silk',.14,.269,.28,8,.128)
def tile(k,a1,a2,coords,nu,cnt=1):
    # coords ordered exterior eave to interior; UV0 V increases upslope
    n=len(coords);pv=[]
    for j in range(nu+1):
        a=a1+(a2-a1)*j/nu
        for r,z,d in coords:pv.append(P(a,r,z))
    s=verts(pv)
    for j in range(nu):
        for i in range(n-1):
            a=s+j*n+i
            t=coords[i][2];v=coords[i+1][2];u=j*cnt/nu/16;w=(j+1)*cnt/nu/16
            face((a,a+n,a+n+1,a+1),k,[(u,t),(w,t),(w,v),(u,v)],True)
def windows(a,z,r=22):
    # actual recessed opening, splayed shutters
    bx('Ink',a,0,21.38,z,.86,.07,1.18)
    for v in (-1,1):
        bx('Walnut',a,v*.374,21.86,z,.074,.36,1.20)
        bx('Chestnut',a,0,22.04,z+v*.556,.95,.2,.096)
    if lod<2:
        for x in (-.216,0,.216):bx('Cedar',a,x,21.89,z,.043,.065,1.06)
        bx('Cedar',a,0,21.87,z-.08,.76,.06,.052)
        if random.random()<.65:
            for v in (-1,1):
                b=a-v*rr(.23,1.65)
                q=P(a,22.07,z,v*.42);e=q+P(b,0,0,.375*v)
                block('Cedar',(q+e)/2,(.388,.062,1.03),b)
                if not lod:
                    for h in [-.34,.34]:block('Walnut',(q+e)/2+P(b,.046,h),(.395,.033,.064),b)
        else:
            bx('Cedar',a,0,21.81,z,.72,.05,1.02)
def shell():
    for i in range(N):
        a=i*da;l=a-da/2;h=a+da/2
        init('01 | Rammed earth',f'Wall.{i+1:02}',P(a,21.4))
        for (z,Z,k) in [(-.12,1.19,'Fieldstone'),(1.19,1.32,'Granite'),(1.32,4.1,'Earth'),(4.1,7.26,'Earth'),(7.26,8.36,'Earth'),(8.36,10.42,'Earth'),(10.42,11.52,'Earth'),(11.52,12.66,'Earth')]:
            gate=i==0 and z<4.1
            r=22.108 if k=='Granite' else 22.06 if k=='Fieldstone' else 22
            hole=z in (7.26,10.42)
            if hole or gate:
                angle=math.asin((1.55 if gate else .398)/r)
                for f,g in [(l,a-angle),(a+angle,h)]:arc(k,f,g,20.76,r,z,Z,1 if gate else 2,True)
            else:arc(k,l,h,20.76,r,z,Z,4 if lod<2 else 2,True)
        if i==0:
            arc('Granite',l,h,20.71,22.09,3.74,4.1,4,True)
        init('02 | Casements',f'Shutters.{i+1:02}',P(a,22,7.26))
        for z in (7.81,10.97):windows(a,z)
def roof():
    for i in range(N):
        a=i*da;l=a-da/2;h=a+da/2
        init('03 | Great roof',f'Roof.{i+1:02}',P(a,19,12.25))
        profile=[(23.55,12.37),(22.76,12.49),(21.6,12.83),(20.4,13.31),(19,14.01),(17.9,13.45),(16.5,12.84),(15.2,12.43),(14.36,12.32)]
        for side,arr,cnt in [(1,profile[:5],16),(-1,profile[4:][::-1],12)]:
            if lod==2:arr=arr[::2]
            eave=arr[0][0]
            co=[(r,z,abs(r-eave)/2.85) for r,z in arr]
            if side<0:co=co[::-1]
            tile('Pantile',l,h,co,8 if not lod else 4,cnt)
            tile('Walnut',l,h,[(r,z-.175,t) for r,z,t in co[::-1]],4,cnt)
            z=arr[0][1]
            arc('Walnut',l,h,eave-.062,eave+.062,z-.215,z-.008,4)
            arc('Slate',l,h,eave-.09,eave+.09,z-.057,z+.016,6)
            if not lod:
                for j in range(cnt):
                    t=l+da*j/cnt
                    rod('Ash',P(t,eave-side*.145,z+.009),P(t,eave+side*.118,z-.002),.071,7)
                    if not j%2:
                        beam('Cedar',P(t,eave-side*.09,z-.229),P(t,eave-side*1.8,z+.19),.127,.128)
        arc('Slate',l,h,18.78,19.22,13.88,14.185,5)
        if lod<2:
            arc('Ash',l,h,18.858,19.142,14.177,14.294,5)
            arc('Cedar',l,h,22.04,22.38,12.24,12.49,4)
            for j in range(3):
                t=l+da*j/3
                beam('Cedar',P(t,21.93,11.98),P(t,23,12.23),.168,.16)
        # lower inner awning
        co=[(15.383,3.183,.624),(14.8,3.047,.4),(13.85,2.94,0)]
        tile('Pantile',l,h,co,5,11)
        tile('Walnut',l,h,[(r,z-.12,t) for r,z,t in co[::-1]],4)
        arc('Walnut',l,h,13.81,13.93,2.74,2.947,5)
        if not lod:
            for j in range(11):
                t=l+da*j/11
                rod('Ash',P(t,13.77,2.94),P(t,14,2.96),.057,6)
    finish()


def galleries():
    for i in range(N):
        a=i*da;l=a-da/2;h=a+da/2;stair=i in (4,13,23,32)
        for f in range(4):
            z=.12+3.1*f
            init(f'04.{f+1} | Galleries',f'Bay.{i+1:02}.L{f+1}',P(a,16,z))
            if f:
                if stair:
                    arc('Cedar',l,h,15.32,16.38,z-.19,z,2)
                    arc('Cedar',l,h,19.88,20.79,z-.19,z,2)
                    for ax,bx0 in [(l,a-.037),(a+.037,h)]:arc('Cedar',ax,bx0,16.38,19.88,z-.19,z)
                else:arc('Cedar',l,h,15.32,20.77,z-.19,z,2)
                arc('Walnut',l,h,15.24,15.61,z-.32,z+.034,2)
                if lod<2:
                    arc('Chestnut',l,h,15.212,15.28,z-.205,z-.143,2)
                    for v in (-1,1):bx('Walnut',a,v*.66,16.52,z-.255,.114,2.62,.17)
                for off,w in [(.19,.089),(.934,.122)]:
                    beam('Chestnut' if off>.5 else 'Cedar',P(l,15.53,z+off),P(h,15.53,z+off),w,.107)
                if lod<2:
                    for n in range(-5,6):
                        x=n*.223
                        bx('Cedar',a,x,15.47,z+.56,.049 if n%3 else .082,.070,.713)
                    if not lod:
                        bx('Walnut',a,0,15.46,z+.726,2.60,.077,.048)
                        for n in (-1,1):bx('Cedar',a,n*.667,15.47,z+.945,.112,.128,.199)
                else:bx('Cedar',a,0,15.47,z+.54,2.64,.052,.7)
            if not f:
                drum('Granite',P(l,15.53,z+.196),.227,.393,8,.164,False)
                drum('Granite',P(l,15.53,z+.1),.27,.178,8,.254,False)
            top=12.36 if f==3 else z+3.1
            rod('Cedar',P(l,15.53,z),P(l,15.53,top),.142,10 if not lod else 7)
            bx('Walnut',l,0,16.61,top-.34,.21,3.45,.202)
            if lod<2:
                for j in (-1,1):
                    beam('Cedar',P(l,15.53,top-.92),P(l,15.53,top-.33,j*.649),.119,.138)
                bx('Chestnut',l,0,15.53,top-.438,.43,.36,.124)
                bx('Walnut',l,0,15.53,top-.563,.32,.309,.112)
                if f==0:beam('Walnut',P(l,15.53,2.17),P(l,14,2.788),.151,.152)
            if not (i==0 and f==0 or stair):
                bw='Plaster' if f==0 else choice(['Chestnut','Cedar','Cedar'])
                bx(bw,a,0,17.58,z+1.54,3.11,.176,3.1)
                bx('Walnut',a,0,17.461,z+.129,3.08,.109,.258)
                bx('Walnut',a,0,17.46,z+2.516,3.08,.099,.19)
                for x in (-1.51,-.26,1.51):bx('Walnut',a,x,17.46,z+1.52,.13,.162,3.04)
                bx('Walnut',a,-.87,17.448,z+1.196,.948,.121,2.39)
                bx('Ink',a,.637,17.45,z+1.499,1.173,.106,1.227)
                if lod<2:
                    bx('Chestnut',a,.637,17.35,z+.862,1.306,.26,.099)
                    bx('Cedar',a,.637,17.385,z+2.13,1.245,.127,.091)
                    bx('Paper' if rr(0,1)<.19 else 'Soot',a,.637,17.394,z+1.5,1.06,.044,1.12)
                    for j in range(-3,4):bx('Cedar',a,.637+j*.179,17.33,z+1.5,.038,.057,1.235)
                    for d in (-.28,.28):bx('Cedar',a,.637,17.331,z+1.5+d,1.105,.06,.044)
                    bx('Cedar',a,-.876,17.365,z+1.14,.852,.072,2.28)
                    bx('Walnut',a,-.876,17.307,z+1.14,.047,.077,2.28)
                    if not lod:
                        for dz in (.237,1.05,2.11):bx('Walnut',a,-.876,17.316,z+dz,.865,.061,.071)
                        for x in (-.983,-.772):drum('Brass',P(a,17.25,z+1.075,x),.034,.12,6)
                        if f==0 and not i%2:
                            for x in (-1.419,-.335):bx('Seal',a,x,17.372,z+1.535,.113,.038,1.794)
            if i==0 and f==0:
                for x in (-1.55,1.55):bx('Walnut',a,x,19.13,1.59,.123,3.65,3.051)
                for r in (18.2,19.3,20.42):bx('Walnut',a,0,r,2.801,3.13,.218,.25)
            if stair and f<3:
                init('05 | Stairs',f'Stair.{i+1:02}.L{f+1}',P(a,16,z))
                d=1 if not f%2 else -1;start=16.165 if d==1 else 20.093
                for j in range(17):
                    bx('Cedar',a,0,start+d*(j+.5)*.23,z+3.1*(j+1)/17-.065,1.27,.249,.122)
                for v in (-1,1):
                    beam('Walnut',P(a,start,z-.13,.61*v),P(a,start+3.91*d,z+2.97,.61*v),.15,.21)
                    beam('Chestnut',P(a,start,z+.994,.647*v),P(a,start+3.91*d,z+4.08,.647*v),.103,.094)
                    for j in range(5):
                        bx('Walnut',a,v*.646,start+d*.977*j,z+.445+j*.775,.094,.09,1.135)
        if i%2==0 or i in [1,35]:
            init('06 | Festival silk',f'Lantern chain.{i+1:02}',P(a,15.1))
            for z in (5.46,8.56,11.65):
                if z>6 and i%4:continue
                bx('Walnut',a,0,15.33,z+.659,.082,.94,.086)
                lantern(P(a,15.003,z),.91)
            if i%4==0:lantern(P(a,14.4,2.221),.94)
    finish()
def pave():
    init('07 | Courtyard','Court / apron')
    drum('Flagstone',(0,0,-.081),21,.402,144,None,False)
    for r,w in [(12.92,.16),(13.6,.17),(7.45,.29),(6.907,.12)]:
        arc('Granite',0,2*pi,r,r+w,.119,.149,128)
    for j in range(16):
        a=j*pi/8;bx('Granite',a,0,10.277,.13,.136,5.036,.026)
    for j in (-1,1):block('Granite',(1.62*j,-10,.159),(.21,12.2,.072))
    # low sanctuary steps
    for j in range(3):
        block('Granite',(0,1.45,.186+.16*j),(9.3-.29*j,7.6-.27*j,.1599))
    for j in [-1,1]:
        block('Granite',(j*3.076,-2.608,.344),(2.29,1.28,.441))
    for j in range(4):
        block('Granite',(0,-3.707+j*.393,.08+(j+1)*.061),(3.94,.397,.122*(j+1)))
    # gate: exterior threshold down to ground
    for i in range(3):
        block('Granite',(0,-22.59-.416*i,.0-.039*i),(4.71+.16*i,1.51-i*.101,.251))
    block('Flagstone',(0,-21.59,-.05),(3.095,2.113,.336))
def hall():
    init('08 | Ancestral hall','Hall / screens',(0,1.45,.59),.012)
    for k in (-1,1):
        block('Plaster',(3.58*k,1.56,2.156),(.208,4.3,3.147))
        block('Fieldstone',(3.59*k,1.56,.99),(.241,4.31,.805))
        block('Walnut',(0,1.47+k*2.85,3.903),(8.85,.316,.359))
        block('Chestnut',(0,1.47+k*2.85,3.669),(8.58,.288,.118))
        block('Walnut',(k*3.954,1.47,3.914),(.332,6.233,.389))
    block('Cedar',(0,3.67,2.163),(7.219,.191,3.16))
    for j in (-3,-2,-1,1,2,3):
        x=(abs(j)*.944+.209)*(1 if j>0 else -1)
        block('Walnut',(x,-.517,2.192),(.968,.19,3.202))
        block('Cedar',(x,-.63,1.111),(.744,.067,.78))
        block('Paper' if j%3 else 'Soot',(x,-.636,2.501),(.771,.042,1.687))
        if lod<2:
            for n in range(-2,3):block('Cedar',(x+.135*n,-.691,2.491),(.042,.052,1.745))
            for n in [1.91,2.092,2.91,3.093]:block('Cedar',(x,-.696,n),(.827,.054,.035))
    block('Seal',(0,3.547,2.05),(2.933,.058,2.73))
    block('Walnut',(0,1.923,1.509),(3.47,1,.178))
    for j in (-1,1):
        block('Cedar',(j*1.282,1.92,1.03),(.156,.782,.969))
        drum('Brass',(.852*j,1.864,1.875),.097,.556)
        drum('Cinnabar',(.852*j,1.864,2.281),.075,.289)
    for x in (-3.974,-1.757,1.757,3.974):
        for y in (-1.379,4.298):
            drum('Granite',(x,y,.779),.291,.41,8,.233,False)
            drum('Seal',(x,y,2.369),.182,2.927,18)
            for z in [1.02,3.28,3.52]:drum('Brass',(x,y,z),.189,.061)
            for k in (-1,1):
                beam('Cedar',(x,y,3.092),(x+k*.69,y,3.723),.185,.213)
            if abs(x)<2 and y<0:
                lantern((x*1.331,y-.4,2.968),1.287)
            for j in range(3):block(['Walnut','Cedar','Walnut'][j],(x,y,3.56+j*.243),(.61+j*.292,.53+j*.211,.152))
    for side in (-1,1):
        for x in [-1.53,0,1.53]:
            beam('Cedar',(x,1.47,5.294),(x,1.47+3.17*side,3.899),.228,.204)
    init('08 | Ancestral hall','Hall / sweeping tiled roof',(0,1.47,4))
    # prominent curved hip roof, swept corners and ridge ornaments
    corners=[]
    def hp(t,x,y):
        u=x*(5.22-3.57*t);v=y*(3.85*(1-t))
        return V((u,1.47+v,4.123+1.103*t+.76*t*t+.568*abs(x)**5*abs(y)**4*(1-t)**3+.113*abs(x)**3))
    for ix in range(4):
        a,b,c,d=[(-1,-1,1,-1),(1,-1,1,1),(1,1,-1,1),(-1,1,-1,-1)][ix]
        def H(t,u):return hp(t,a+(c-a)*u,b+(d-b)*u)
        n=44 if not lod else 16;m=8 if not lod else 4
        for j in range(n):
            u=j/n;v=(j+1)/n
            for k in range(m):
                t=k/m;T=(k+1)/m
                quad=[H(t,u),H(t,v),H(T,v),H(T,u)]
                if k==m-1 and ix%2:quad=quad[:3]
                uv=[(u*2.48,t*1.45),(v*2.48,t*1.45),(v*2.48,T*1.45),(u*2.48,T*1.45)]
                s=verts(quad);face(tuple(range(s,s+len(quad))),'Pantile',uv[:len(quad)],True)
                s=verts([p-V((0,0,.158)) for p in quad]);face(tuple(reversed(range(s,s+len(quad)))),'Cedar')
            p,q=H(0,u),H(0,v)
            beam('Walnut',p-V((0,0,.11)),q-V((0,0,.11)),.126,.211)
            if not lod:rod('Ash',p,p+unit(p-H(.04,u))*.127,.072,8)
        for j in range(m):
            p,q=H(j/m,0),H((j+1)/m,0)
            rod('Slate',p,q,.113,9)
        p=H(0,0)
        rod('Ash',p,p+V((.19*a,.19*b,.19)),.137,8,.093)
        rod('Slate',p+V((.19*a,.19*b,.19)),p+V((.269*a,.269*b,.584)),.094,8,.007)
    block('Slate',(0,1.47,6.158),(3.581,.317,.363))
    block('Ash',(0,1.47,6.336),(3.711,.377,.101))
    for j in range(-6,7):
        rod('Granite',(j*.252,1.293,6.168),(j*.252,1.331,6.168),.069,8)
    for a in range(-10,11):
        q=a*.4
        block('Chestnut',(q,-1.837,3.928),(.154,1.227,.132))
    for t in [-1,1]:
        for j in range(2):
            block('Seal',(t*(1.78+1.32*j),-.785,2.21),(.141,.069,2.53))
    for s in [-1,1]:
        rod('Ash',(1.654*s,1.47,6.23),(1.996*s,1.47,6.457),.193,10,.147)
        rod('Slate',(1.996*s,1.47,6.457),(2.128*s,1.47,6.897),.145,10,.033)
    finish()

# Original carved lettering, written right to left
glyph={
'禾':['8,1 5,2 1.7,2.5','0.6,4.4 9.4,4.2','5.1,2 5,9.5','4.7,4.4 3.4,6.3 1.9,7.8 .4,8.5','5.3,4.4 7,6.6 9.5,8.2'],
'安':['4.5,.5 5.4,1.5','1.5,1.7 .8,3.4','1.5,2 9.3,1.9 8.6,3.2','5.1,2.7 3,6.6 6.7,7.7 9,9.2','.45,4.9 9.4,4.7','7.3,4.9 6.3,6.9 4.5,8.4 1,9.5'],
'樓':['.4,3.2 3.6,3.1','2,.6 2,9.6','2,3.3 .2,6.8','2,4.3 3.35,5.5','4.2,1.35 4.2,3.7','4.2,1.4 8.65,1.34 8.65,3.62 4.2,3.62','3.5,2.5 9.5,2.5','6.3,.48 6.4,5.57','4.24,4.5 8.6,4.46 8.6,5.63 4.24,5.63 4.24,4.5','5.75,5.98 4.7,7.76 7.58,8.59 9,9.48','3.25,6.78 9.7,6.68','8,6.73 6.5,8.52 3.32,9.46'],
'堂':['5,.55 5,2.35','2,.83 2.95,2.13','7.9,.7 7,2.22','1.36,2 .95,4.21','1.43,2.47 9,2.38 8.65,3.95','3,3.61 7,3.61 7,5.35 3,5.35 3,3.61','5,5.44 5,9','1.9,7 8.14,6.88','.66,9.2 9.47,9.05']}
def plaque(name,y,z,sz):
    w=sz*3.9;h=sz*1.462
    block('Walnut',(0,y,z),(w,.214,h))
    block('Ink',(0,y-.107,z),(w*.941,.05,h*.863))
    for v in [-1,1]:
        block('Brass',(0,y-.145,z+v*h*.412),(w*.936,.027,.021))
        block('Brass',(v*w*.466,y-.145,z),(.024,.027,h*.866))
    for n,letter in enumerate(name):
        for line in glyph[letter]:
            pts=[V(((1-n)*sz*1.098+(x-5)*sz/10,y-.152,z+(5-r)*sz/10)) for x,r in [map(float,p.split(',')) for p in line.split()]]
            for f,g in zip(pts,pts[1:]):beam('Brass',f,g,.055*sz,.049*sz)
def gate():
    init('09 | South gate','South gate / portal',(0,-22,0),.018)
    for v in [-1,1]:
        x=v*1.762
        block('Granite',(x,-22.102,1.929),(.592,.698,3.876))
        block('Granite',(x,-22.234,.472),(.79,.883,.805))
        block('Granite',(x,-22.244,.877),(.825,.917,.123))
        block('Granite',(x,-22.22,3.456),(.722,.794,.277))
        block('Walnut',(x,-22.484,2.121),(.361,.147,2.363))
        block('Seal',(x,-22.57,2.121),(.319,.035,2.228))
        block('Walnut',(v*1.482,-21.527,1.934),(.152,1.448,3.723))
        block('Walnut',(v*2.156,-22.235,4.146),(.25,.548,1.579))
        beam('Cedar',(v*2.156,-22.276,3.499),(v*2.156,-23.343,4.708),.19,.186)
        for z in (1.13,1.54,1.95,2.36,2.77,3.11):
            for j in (-1,1):
                beam('Brass',(x,-22.604,z+j*.102),(x-.099,-22.604,z),.02,.021)
                beam('Brass',(x,-22.604,z+j*.102),(x+.099,-22.604,z),.02,.021)
            block('Brass',(x,-22.605,z),(.051,.025,.051))
    block('Walnut',(0,-22.17,3.229),(2.955,.438,.569))
    block('Granite',(0,-22.136,3.776),(4.687,.902,.354))
    block('Cedar',(0,-22.109,4.285),(4.734,.682,.765))
    block('Walnut',(0,-22.779,4.711),(5.92,1.791,.211))
    for j in range(-5,6):block('Chestnut',(j*.493,-22.873,4.569),(.126,1.974,.179))
    init('09 | South gate','Entry / clay tiles',(0,-22,4.5))
    for j in range(30):
        def pt(u,v):return V(((u-.5)*6.42,-24.054+2.42*v,4.839+.698*v+.285*v*v+.409*(2*u-1)**6))
        u=j/30;w=(j+1)/30
        for v in (0,.25,.5,.75):
            p=[pt(u,v),pt(w,v),pt(w,v+.25),pt(u,v+.25)]
            s=verts(p);face((s,s+1,s+2,s+3),'Pantile',[(u*1.875,v),(w*1.875,v),(w*1.875,v+.25),(u*1.875,v+.25)])
            if j in (0,29):
                x=0 if j==0 else 1
                beam('Walnut',pt(x,v)-V((0,0,.083)),pt(x,v+.25)-V((0,0,.083)),.187,.217)
                rod('Slate',pt(x,v),pt(x,v+.25),.153,8)
        beam('Walnut',pt(u,0)-V((0,0,.102)),pt(w,0)-V((0,0,.102)),.168,.213)
        rod('Ash',pt(u,0),pt(u,0)+V((0,-.109,-.015)),.083,9)
    for v in (-1,1):
        lantern((v*2.443,-23.515,3.693),1.59)
    # Finish both stationary lanterns before opening a hinge mesh.
    for v in (-1,1):
        # leaves open into passage; hinge as local pivot
        init('09 | South gate',f'Door / {v:+d}',(v*1.268,-21.99,.134),.01)
        for j in range(6):block('Cedar',(v*1.268,-21.885+.210*j,1.551),(.149,.207,2.812))
        for j in [0,1,2]:
            block('Walnut',(v*1.177,-21.361,.469+1.079*j),(.083,1.258,.148))
            for t in range(4):rod('Brass',(v*1.16,-21.824+t*.314,.469+1.079*j),(v*1.108,-21.824+t*.314,.469+1.079*j),.043,8)
    init('09 | South gate','Gilded names')
    plaque('禾安樓',-22.691,4.056,.701)
    plaque('禾安堂',-1.744,3.545,.488)
    finish()
def props():
    init('10 | Daily life','Well / curb',(4.91,-4.33,.12),.015)
    x=4.91;y=-4.33
    drum('Granite',(x,y,.206),1.146,.171,12,None,False)
    for s in (-1,1):
        block('Walnut',(x+s*.812,y,1.558),(.112,.142,1.892))
        beam('Cedar',(x+.812*s,y,2.134),(x+.437*s,y,2.503),.067,.079)
    block('Cedar',(x,y,2.54),(2.114,.168,.163))
    rod('Walnut',(x-.965,y,1.853),(x+.965,y,1.853),.081,10)
    for n in range(9):rod('Sand',(x-.187+.043*n,y,1.853),(x-.146+.043*n,y,1.853),.094,10)
    rod('Sand',(x,y-.087,.412),(x,y-.087,1.835),.014,6)
    block('Cedar',(x+.975,y,1.667),(.073,.071,.425))
    rod('Walnut',(x+.975,y,1.488),(x+1.275,y,1.488),.038,7)
    drum('Water',(x,y,.419),.687,.031,20)
    for n in range(12):
        a=n*pi/6
        for k,r,z,w,b,h in [('Granite',.786,.911,.467,.286,.144),('Fieldstone',.762,.57,.403,.244,.559)]:
            block(k,V((x,y,0))+P(a,r,z),(w,b,h),a)
    for t in range(N):
        if t not in (2,5,6,10,11,14,16,17,21,24,27,28,31,34):continue
        a=t*da
        init('10 | Daily life',f'Vessels.{t+1:02}',P(a,14,.12))
        for j in range(choice((1,2,3))):
            p=P(a,rr(13.98,14.8),.119,-.93+j*.693)
            sz=rr(.55,.965)
            profile=[(.201,0),(.322,.467),(.287,.61),(.155,.705),(.164,.764),(.19,.808)]
            wheel(choice(('Cedar','Clay','Jade','Walnut')),p,[(r*sz,z*sz) for r,z in profile],12 if lod==0 else 8)
            drum('Soot',p+V((0,0,.813*sz)),.142*sz,.014,12)
        if t in (5,10,16,21,28,34) and not lod:
            bx('Chestnut',a,0,12.316,.577,1.864,.359,.089)
            for n in [-1,1]:bx('Cedar',a,.652*n,12.315,.333,.121,.321,.437)
    finish()
def build(level):
    global lod,cols
    lod=level;random.seed(202612)
    shell();say('walls');roof();say('tiles');galleries();say('galleries')
    pave();hall();gate()
    if level<2:props()
    finish()
    say('structure',len(bpy.data.objects))


