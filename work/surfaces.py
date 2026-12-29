# Procedural seamless material authoring. No photographic sources.
from pathlib import Path
import numpy as np
from PIL import Image
out=Path(__file__).resolve().parents[1]/'Release'/'Textures'
rng=np.random.default_rng(1072)
def grid(n,m=None):
    global w,h,x,y
    w=n;h=m or n
    y,x=np.indices((h,w),dtype=np.float32)
    x=(x+.5)/w;y=(y+.5)/h
def noise(a,b=None):
    b=b or a
    tex=rng.standard_normal((b,a),dtype=np.float32)
    return np.array(Image.fromarray(np.tile(tex,(3,3))).resize((w,h),Image.Resampling.BICUBIC,box=(a,b,a*2,b*2)),np.float32)
def fb(a,b=None,n=6,p=.63):
    return sum(noise(int(a*2**i),int((b or a)*2**i))*p**i for i in range(n))
def grain():
    return rng.standard_normal((h,w),dtype=np.float32)
def ramp(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def mat(name,col,v,z,rough,scale,nuance=None):
    # z is height expressed in image texels; tangent normal +Y
    du=(np.roll(z,1,1)-np.roll(z,-1,1))*.5
    dv=(np.roll(z,-1,0)-np.roll(z,1,0))*.5
    norm=np.dstack([du,dv,np.ones_like(z)])
    norm/=np.linalg.norm(norm,axis=2,keepdims=True)
    c=np.array(col,np.float32)*np.maximum(0.15,1+v)[:,:,None]
    if nuance is not None:c+=nuance
    for k,pix in [('Color',c),('Normal',127.5+127.5*norm),('Rough',255*np.broadcast_to(rough,(h,w)))]:
        im=Image.fromarray(np.clip(pix+.5,0,255).astype('uint8'))
        if scale!=1:im=im.resize((int(w*scale),int(h*scale)),Image.Resampling.LANCZOS)
        im.save(out/f'{name}_{k}.png',compress_level=3)
    print(name,flush=True)
grid(2048)
# 6.4 m compacted loam with layered lifts, ochre and milky inclusions, tie holes
d=fb(5,9,6);g=fb(72,96,4);q=grain()
Y=y+.0023*fb(3,8,6)+.0009*g
seam=np.abs((Y*16+.5)%1-.5)
strata=noise(6,16)[(np.floor(Y*16).astype(int)*128+64)%2048,np.arange(w)]
line=(1-ramp(seam/.08))*ramp(.91+d*.42)
mottle=fb(12,20,5)
salt=ramp((fb(42,58,4)-1.18)*.7)
streak=ramp((fb(63,5,4)-1.35)*.45)*ramp(.5-d*.4)
pits=ramp((g+q*.42-1.8)*1.7)
holes=np.hypot(((x*6+.5+(np.floor(Y*4)%2)*.5)%1-.5)*.95,((Y*4+.5)%1-.5)*1.4)
holes=1-ramp((holes-.012)/.008)
v=.043*d+.037*mottle+.028*g+.032*q+.046*strata-.058*line+.106*salt-.14*streak-.18*pits-.35*holes+.023*fb(7,200,3)
z=1.34*mottle+.61*g+.22*q-1.52*line-1.18*pits-6*holes+1.8*d
mat('Earth',(190,133,80),v,z,.84+.033*d,1,np.dstack([d*1.4,salt*11+d*2,salt*22+d*3]))
grid(1024)
# Longitudinal grain runs along U
q=grain();warp=fb(3,7,5)
u=y*190+.88*warp+.28*fb(12,22,4)
f=fb(5,122,3);dry=fb(5,12,6)
check=ramp((noise(11,315)-1.15)*1.33)
grainlines=np.cos(u*np.pi*2)
v=.12*dry+.075*f+.03*q+.042*grainlines-.31*check
for name,c in [('Cedar',(118,65,36)),('Walnut',(73,43,31)),('Chestnut',(153,92,49))]:
    mat(name,c,v, .65*f+.2*grainlines+.1*q-.78*check,.57+.04*f,1 if name=='Cedar' else .5)
# slate pan tiles, 16 across 16 high; align UV to eaves
grid(2048)
g=fb(10,9,6); fine=grain(); speck=fb(56,56,4)
def tiles(u,v,a,b):
    return rng.standard_normal((b,a),dtype=np.float32)[np.floor(v*b).astype(int)%b,np.floor(u*a).astype(int)%a]
tx=x*16
ty=y*16+.024*speck+.022*g
dx=(tx+.5)%1-.5
r=ty%1
lip=(1-ramp((r-.882)/.105))
valley=1-ramp(np.abs(dx)/.26)
cap=np.sqrt(np.maximum(0,1-(dx/.207)**2))
t=tiles(x+.5/16,ty/16,16,16)
tpan=tiles(x,ty/16,16,16)
cv=ramp((.206-np.abs(dx))/.035)
z=18*cap+6*(1-np.cos(tx*6.283+np.pi))*.5+lip*6+(speck*.14+fine*.08)
v=.075*g+.04*speck+.03*fine+.095*(t*cv+tpan*(1-cv))+.17*cap-.37*(1-lip)-.28*valley*(1-cv)
mat('Pantile',(65,68,70),v,z,.68+.038*speck,1)
# coursed local stone and staggered paving
for name,a,b,base in [('Fieldstone',9,15,(112,102,90)),('Flagstone',7,12,(148,137,118))]:
    wall=name=='Fieldstone';k=1 if wall else .26
    d=fb(6,7,6);g=fb(60,70,4);q=grain()
    yy=y*b+k*(.026*d+.016*g)
    row=np.floor(yy).astype(int)%b
    xx=x*a+rng.random(b,dtype=np.float32)[row]+k*(.022*g+.032*d)
    jitter=rng.uniform(-.22,.22,(b,a)).astype(np.float32)
    ix=np.floor(xx).astype(int)
    edge=ix+jitter[row,ix%a]
    ix-= (xx<edge).astype(int)
    ix+= (xx>=ix+1+jitter[row,(ix+1)%a]).astype(int)
    dist=np.minimum(xx-ix-jitter[row,ix%a],ix+1+jitter[row,(ix+1)%a]-xx)*b/a
    dy=np.minimum(yy%1,1-yy%1)
    dist=np.minimum(np.minimum(dy,dist),(dist+dy)*.65-.027*k)
    sel=rng.standard_normal((b,a),dtype=np.float32)[row,ix%a]
    bevel=ramp((dist-.008*k)/(.09*k+.014))
    crack=1-ramp((dist-.004*k)/(.025*k+.009))
    grayscale=fb(27,30,4)
    v=(.146 if wall else .075)*sel+.057*d+.045*g+.04*q+.035*grayscale-.14*(1-bevel)
    v=v*(1-crack)-(.36 if wall else .62)*crack
    z=bevel*((10 if wall else 4)+sel*1.1)+g*.44+q*.16+grayscale*(1.04 if wall else .45)
    mat(name,base,v,z,.79+.045*sel,1,np.dstack([4*sel,sel,-3*sel]))
grid(1024)
d=fb(5,5,6);q=grain();g=fb(82,82,4)
mat('Granite',(145,137,124),.063*d+.054*g+.057*q,g*.69+q*.26+d*1.5,.81+.04*d,1)
mat('Turf',(101,106,53),.126*d+.082*g+.083*q,g*1.2+.31*q+d*2,.94,1,np.dstack([d*4,-d*5,-d*4]))

