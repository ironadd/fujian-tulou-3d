from make import *
# Scenic elements live only in the optional set dressing collection.
def deco(name,p=(0,0,0),bev=0):init('90 | Garden • display only',name,p,bev,True)
def rock(p,w,h=None):
    n=random.randrange(5,9);h=h or w*rr(.56,1.18);x,y,b=p
    az=rr(-2,2);rx=rr(.53,.88)*w
    def ring(d,z,ph):
        return [V((x+w*d*rr(.84,1.13)*cos(az+ph+j*2*pi/n),y+rx*d*rr(.83,1.18)*sin(az+ph+j*2*pi/n),b+(z+rr(-.096,.096))*h)) for j in range(n)]
    v=[ring(1,-.13,0),ring(.92,.37,.06),ring(.56,.772,.24)]
    k=choice(('Granite','Granite','Ash','Slate'))
    for j in range(2):
        for i in range(n):
            a,b,c,d=v[j][i-1],v[j][i],v[j+1][i],v[j+1][i-1]
            t=verts([a,b,c,d]);face((t,t+1,t+2),k);face((t,t+2,t+3),k)
    t=verts(v[-1]);face(tuple(range(t,t+n)),k)
def leaf(p,d,w,k):
    side=V((d.y,-d.x,.04)).normalized()*w
    mid=p+.42*d+V((0,0,w*.52))
    s=verts((p,mid+side,p+d,mid-side))
    face((s,s+1,s+2,s+3),k)
def cluster(p,size,green):
    for j in range(9):
        a=rr(0,6.28)
        base=p+P(a,rr(.06,.344)*size,rr(-.15,.21)*size)
        for i in range(9):
            t=a+i*2.40
            tip=P(t,rr(.13,.365)*size,rr(-.09,.29)*size)
            leaf(base,tip,rr(.046,.104)*size,choice(green))
def tree(p,h,seed):
    random.seed(seed)
    deco('Camphor / '+str(seed),p)
    greens=[['Leaf','Olive','Olive','Pine','Spring'],['Olive','Spring','Spring','Leaf','Leaf'],['Pine','Leaf','Leaf','Olive']][seed%3]
    def branch(pt,l,th,az,alt,level):
        vec=P(az,l*cos(alt),l*sin(alt))
        K=pt+vec*.49+P(az+1.6,l*rr(-.169,.162),l*rr(-.11,.12))
        Q=pt+vec
        rod('Walnut',pt,K,th,7,th*.81);rod('Walnut',K,Q,th*.843,7,th*.61)
        if level:
            cnt=3 if level>1 else 4
            for k in range(cnt):
                up=rr(.18,1.25) if k else rr(.81,1.55)
                a=az+k*2.29+rr(-.568,.568)
                start=Q if k<2 else K.lerp(Q,rr(.09,.72))
                branch(start,l*rr(.595,.843),th*rr(.48,.677),a,up,level-1)
        else:
            cluster(Q,h*rr(.099,.169),greens)
            cluster(K,h*rr(.067,.119),greens)
    branch(V(p),h*.341,h*.037,rr(0,6.2),1.352,4)
def grass(p,sz):
    for t in range(10):
        a=rr(0,6.283)
        b=V(p)+P(a,rr(.002,.124)*sz)
        d=P(a,rr(.06,.236)*sz,rr(.071,.336)*sz)
        leaf(b,d,rr(.008,.031)*sz,choice(('Pine','Leaf','Olive','Spring')))
def bamboo(p,n,h):
    for i in range(n):
        a=rr(0,6.29)
        v=V(p)+P(a,rr(.24,.98))
        ht=h*rr(.52,1.176)
        d=P(a,rr(.28,1.625),ht)
        rod('Leaf',v,v+d,.041,6,.015)
        for j in range(10):
            q=v+d*(j+1)/11
            if j<3:continue
            u=a+2.39*j
            b=P(u,rr(.24,.84),rr(.16,.7))
            rod('Olive',q,q+b,.017,5,.008)
            for l in range(27):
                pt=q+b*rr(.21,1)
                off=P(u+rr(-1.6,1.6),rr(.17,.63),rr(-.27,.34))
                leaf(pt,off,.034,choice(('Leaf','Leaf','Olive','Spring','Pine')))
def garden():
    random.seed(317)
    deco('Basalt / plinth',(0,0,-.6),.032)
    drum('Slate',(0,0,-.57),26.72,.283,240)
    drum('Walnut',(0,0,-.402),26.79,.106,240)
    drum('Granite',(0,0,-.249),26.932,.243,240)
    drum('Turf',(0,0,-.116),26.86,.138,240)
    deco('Threshold / old stone')
    for j in range(5):
        for i in range(-3,4):
            x=i*.692+rr(-.023,.023);y=-24.042-.559*j
            block('Granite',(x,y,-.016+rr(-.013,.013)),(.665,.533,.104),rr(-.027,.027))
    for side in (-1,1):
        for j in range(5):
            block('Granite',(side*2.571,-24.027-.545*j,.019),(.182,.551,.196))
    deco('Edge / moss and rough stone')
    for i in range(421):
        a=rr(.129,6.133)
        r=rr(22.84,26.03)
        rock(P(a,r,-.065),rr(.09,.494))
    for i in range(55):
        a=rr(.18,6.073)
        p=P(a,rr(23.13,25.53),-.065)
        rock(p,rr(.318,.973))
    for j in range(4):
        deco('Bank / clump '+str(j+1))
        for i in range(580):
            a=rr(.109,6.16)
            r=rr(22.319,26.614)
            grass(P(a,r,-.068),rr(.52,2.353))
        for i in range(5):bamboo(P(rr(.212,6.1),rr(23.96,25.309),-.069),7,rr(1.89,5.61))
    for j,(x,y) in enumerate(((-7.18,-2.741),(6.618,5.34))):
        deco('Garden island '+str(j+1))
        drum('Granite',(x,y,.228),1.869,.231,12,None,False)
        drum('Turf',(x,y,.352),1.667,.136,12,None,False)
        for t in range(14):rock(V((x,y,.388))+P(t*.457,1.278),rr(.11,.484))
        for t in range(104):grass(V((x,y,.393))+P(rr(0,6.28),rr(.14,1.53)),rr(.46,1.8))
        tree((x,y,.384),7.1-j*.812,3+j)
    for j,a in enumerate([.466,1.688,2.013,2.444,3.65,4.378,5.244,5.979]):
        tree(P(a,24.38,-.106),[5.86,6,8.95,7.841,8.461,6.718,6.656,4.368][j],8+j)
    finish()
    say('finished garden')

