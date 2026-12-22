# Texturas procedurais ladrilháveis (albedo + normal), 1024 px
import numpy as np, cv2
rng=np.random.default_rng(8)
N=1024
def ruido(n=N,fx=4,fy=4,oct=5,p=.5,seed=0):
    r=np.random.default_rng(seed); out=np.zeros((n,n),np.float32); a=1; s=0
    for o in range(oct):
        gx,gy=int(fx*2**o),int(fy*2**o)
        if max(gx,gy)>n//2: break
        g=r.random((gy,gx)).astype(np.float32)
        g=np.pad(g,2,mode='wrap')
        X=(np.arange(n)+.5)/n*gx+1.5; Y=(np.arange(n)+.5)/n*gy+1.5
        mx,my=np.meshgrid(X.astype(np.float32),Y.astype(np.float32))
        out+=a*cv2.remap(g,mx,my,cv2.INTER_CUBIC); s+=a; a*=p
    out/=s; return (out-out.min())/(out.max()-out.min())
def normal(h,f):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*f; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*f
    n=np.dstack([-dx,dy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    return (n*.5+.5)
def salva(nome,rgb,h=None,f=6,q=88,n=1024):
    a=(np.clip(rgb,0,1)*255).astype(np.uint8)[:,:,::-1]
    if n!=N: a=cv2.resize(a,(n,n),interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'tex/{nome}.jpg',a,[cv2.IMWRITE_JPEG_QUALITY,q])
    if h is not None:
        nn=(normal(h.astype(np.float32),f)*255).astype(np.uint8)[:,:,::-1]
        if n!=N: nn=cv2.resize(nn,(n,n),interpolation=cv2.INTER_AREA)
        cv2.imwrite(f'tex/{nome}_n.jpg',nn,[cv2.IMWRITE_JPEG_QUALITY,q])
def cor(c): return np.array([int(c[i:i+2],16)/255 for i in (0,2,4)],np.float32)
def mix(a,b,t): return a[None,None]*(1-t[...,None])+b[None,None]*t[...,None]

# reboco fino pintado (2 m)
h=ruido(fx=60,fy=60,oct=4,seed=1)*.6+ruido(fx=8,fy=8,oct=3,seed=2)*.4
salva('reboco',np.ones((N,N,3))*(.965+.035*ruido(fx=3,fy=3,oct=5,seed=3))[...,None],h,5,n=512)
# microcimento / resina (3 m): nuvens suaves da desempenadeira
c=ruido(fx=3,fy=3,oct=6,p=.55,seed=4); d=ruido(fx=9,fy=4,oct=5,seed=5)
t=np.clip((c*.65+d*.35-.5)*1.5+.5,0,1)
salva('cimento',.86+.14*np.dstack([t,t,t*.98+.01]),d*.5+ruido(fx=40,fy=40,oct=3,seed=6)*.3,3)
# carpete de pedra (0,5 m): pedrisco resinado, células de Voronoi
def pedra(nome,cores,n=2600,seed=9):
    r=np.random.default_rng(seed); P=r.random((n,2))*N
    # relaxa
    Q=np.concatenate([P+[dx*N,dy*N] for dx in(-1,0,1) for dy in(-1,0,1)]).astype(np.float32); ids=np.tile(np.arange(n),9)
    from scipy.spatial import cKDTree
    yy,xx=np.mgrid[0:N,0:N]; pts=np.stack([xx.ravel(),yy.ravel()],1).astype(np.float32)
    D,I=cKDTree(Q).query(pts,k=2); e=((D[:,1]-D[:,0])/14).reshape(N,N); I=ids[I[:,0]].reshape(N,N)
    alt=np.clip(e,0,1)**.5; pal=np.array([cor(x) for x in cores]); pc=pal[r.integers(0,len(pal),n)]*(.85+.3*r.random((n,1)))
    rgb=pc[I]*(.28+.72*np.clip(e*1.8,0,1))[...,None]*(.92+.16*ruido(fx=90,fy=90,oct=2,seed=seed))[...,None]
    salva(nome,rgb,cv2.GaussianBlur(alt*(.7+.3*r.random(n)[I]).astype(np.float32),(0,0),1.2),4)
pedra('pedra',['B9AE9D','A79A88','CFC6B7','8F8576','DAD3C7','9E958A'])
pedra('brita',['A9A7A2','8F8D88','C2C0BA','77756F','B5B1A8'],700,11)
# madeira do forro: lambril 10 cm, 10 réguas por metro (1 m x 3 m)
def lambril(nome,claro,escuro,reguas,seed,junta=5,sat=.5):
    r=np.random.default_rng(seed); w=N/reguas; x=np.arange(N); k=(x//w).astype(int)
    veio=ruido(fx=70,fy=2,oct=4,p=.6,seed=seed); onda=ruido(fx=10,fy=2,oct=3,seed=seed+1)
    out=np.zeros((N,N,3),np.float32); hh=np.zeros((N,N),np.float32); A,B=cor(claro),cor(escuro)
    for i in range(reguas):
        sl=np.where(k==i)[0]; off=r.integers(0,N); v=np.roll(veio,(off,r.integers(0,N)),(0,1))[:,sl]; o=np.roll(onda,(off,r.integers(0,N)),(0,1))[:,sl]
        aneis=.5+.5*np.sin((o*18+v*5)); t=np.clip(v*.45+aneis*.28+r.uniform(-.12,.30),0,1)
        b=mix(A,B,t); 
        for _ in range(r.integers(0,3)):   # nós
            cx,cy,s=r.integers(int(w*.25),int(w*.75)),r.integers(60,N-60),r.uniform(3,7); yy,xx=np.mgrid[0:N,0:len(sl)]
            g=np.exp(-(((xx-cx)/s)**2+((yy-cy)/(s*1.6))**2)); b=b*(1-.55*g[...,None])
        out[:,sl]=b*r.uniform(.90,1.06); hh[:,sl]=.75+.08*v
    pos=np.minimum(x%w,w-(x%w)); j=np.clip(pos/junta,0,1)
    out*= (.22+.78*j)[None,:,None]; hh*=(j**.6)[None]
    salva(nome,out,hh,7)
lambril('lambril','C99E6C','8A5A34',10,21)
lambril('porta','B88F62','8C6340',5,33,junta=1.2)
# concreto pré-moldado (2 m)
c=ruido(fx=4,fy=4,oct=6,p=.6,seed=41); poros=np.ones((N,N),np.float32)
for _ in range(900):
    cv2.circle(poros,(int(rng.integers(0,N)),int(rng.integers(0,N))),int(rng.integers(1,3)),float(rng.uniform(.45,.85)),-1,cv2.LINE_AA)
t=(.80+.13*(c-.5))*(.7+.3*poros)
salva('concreto',np.dstack([t,t*.99,t*.965]),poros*.6+c*.4,4)
# asfalto (2 m)
g=ruido(fx=200,fy=200,oct=2,seed=51); t=.8+.35*(g-.5)+.18*(ruido(fx=3,fy=3,oct=4,seed=52)-.5)
salva('asfalto',np.dstack([t,t,t]),g,5,n=512)
# grama vista de cima (2 m)
b=np.zeros((N,N,3),np.float32); b[:]=cor('3D4A22'); r=np.random.default_rng(61); hb=np.zeros((N,N),np.float32)
pal=[cor(x) for x in('5C7330','6C8438','4C6328','7D8F45','55702C','8B9455')]
for i in range(26000):
    x,y=r.random(2)*N; a=r.uniform(0,6.283); L=r.uniform(8,22); q=pal[r.integers(0,6)]*r.uniform(.75,1.15)
    for ox in(0,-N,N):
        for oy in(0,-N,N):
            if -30<x+ox<N+30 and -30<y+oy<N+30:
                p=(int((x+ox)*8),int((y+oy)*8)); e=(int((x+ox+np.cos(a)*L)*8),int((y+oy+np.sin(a)*L)*8))
                cv2.line(b,p,e,tuple(float(v) for v in q),2,cv2.LINE_AA,3); cv2.line(hb,p,e,float(r.uniform(.3,1)),2,cv2.LINE_AA,3)
b*=(.86+.28*ruido(fx=3,fy=3,oct=4,seed=62))[...,None]
salva('grama',b,hb,2)
t=ruido(fx=30,fy=30,oct=5,seed=71); salva('terra',mix(cor('2F2419'),cor('5E4A35'),t),t,8,n=512)
