# Residência Q22·L8 — geometria. Metros. X: SO(0)→NE(7,30) · Z: fachada NO(0)→fundo SE(13) · Y: altura
import math, json, numpy as np, random
P2=3.15; GES=5.85; GB=5.65; FC=2.72; AL=0.62
ySO=lambda X:6.55+0.22*X
yNE=lambda X:6.53-0.08*(X-4)
topo=lambda X: ySO(X) if X<4 else yNE(X)
wood=lambda X: topo(X)-AL
M={}          # (camada,material,modo) -> dict(v,f,uv,sm)
MAPA=dict(paredes=[],pisos=[])
LUZES=[]      # luminárias p/ a noite: (tipo,x,y,z,sx,sz,potencia)
def balde(c,m,modo):
    return M.setdefault((c,m,modo),dict(v=[],f=[],uv=[],sm=[]))
def uvde(p,n):
    a=[abs(n[0]),abs(n[1]),abs(n[2])]
    if a[1]>=max(a[0],a[2])-1e-6: return (p[0],p[2])
    return (p[2],p[1]) if a[0]>a[2] else (p[0],p[1])
def nrm(p):
    a=np.subtract(p[1],p[0]); b=np.subtract(p[2],p[0]); n=np.cross(a,b); l=np.linalg.norm(n)
    if l<1e-12 and len(p)>3: n=np.cross(b,np.subtract(p[3],p[0])); l=np.linalg.norm(n)
    return n/(l or 1)
def faces(c,m,verts,fs,modo='L',smooth=False,uv=None,giro=False):
    B=balde(c,m,modo); o=len(B['v']); B['v']+= [tuple(map(float,v)) for v in verts]
    for k,f in enumerate(fs):
        P=[verts[i] for i in f]; n=nrm(P)
        B['f'].append([o+i for i in f]); B['sm'].append(smooth)
        q=[uvde(p,n) for p in P] if uv is None else uv[k]
        if giro: q=[(b,a) for a,b in q]
        B['uv'].append(q)
def vira(verts,f,ref):
    n=nrm([verts[i] for i in f]); return f if np.dot(n,ref)>=0 else f[::-1]
def quadr(c,m,pts,ref,modo='L'): faces(c,m,list(pts),[vira(pts,[0,1,2,3],ref)],modo)
def quad(c,m,a,b,cc,d,modo='L',giro=False): faces(c,m,[a,b,cc,d],[[0,1,2,3]],modo,giro=giro)
def caixa(c,m,x1,x2,y1,y2,z1,z2,modo='L',sem='',giro=False):
    x1,x2=sorted((x1,x2)); y1,y2=sorted((y1,y2)); z1,z2=sorted((z1,z2))
    v=[(x1,y1,z1),(x2,y1,z1),(x2,y1,z2),(x1,y1,z2),(x1,y2,z1),(x2,y2,z1),(x2,y2,z2),(x1,y2,z2)]
    F=dict(b=[0,1,2,3],t=[4,7,6,5],f=[0,4,5,1],k=[2,6,7,3],e=[3,7,4,0],d=[1,5,6,2])   # b baixo t topo f z- k z+ e x- d x+
    faces(c,m,v,[f for k,f in F.items() if k not in sem],modo,giro=giro)
def plano(c,m,x1,x2,z1,z2,y,modo='L',baixo=False,giro=False):
    v=[(x1,y,z1),(x1,y,z2),(x2,y,z2),(x2,y,z1)]
    faces(c,m,v,[[3,2,1,0]] if baixo else [[0,1,2,3]],modo,giro=giro)
def barra(c,m,a,b,w,h=None,modo='V',seg=1,tampas=True):
    h=h or w; a=np.array(a,float); b=np.array(b,float); d=b-a; L=np.linalg.norm(d); d/=L
    up=np.array([0,1,0.]) if abs(d[1])<.95 else np.array([0,0,1.])
    s=np.cross(d,up); s/=np.linalg.norm(s); u=np.cross(s,d); v=[]; fs=[]
    for k in range(seg+1):
        p=a+d*L*k/seg
        v+=[p-s*w/2-u*h/2,p+s*w/2-u*h/2,p+s*w/2+u*h/2,p-s*w/2+u*h/2]
    for k in range(seg):
        o=4*k
        for i in range(4): j=(i+1)%4; fs.append([o+i,o+j,o+4+j,o+4+i])
    if tampas: fs+= [[3,2,1,0],[4*seg,4*seg+1,4*seg+2,4*seg+3]]
    fs2=[]
    for k,f in enumerate(fs):
        ct=np.mean([v[i] for i in f],0); r=ct-a; r=r-d*np.dot(r,d)
        if tampas and k>=len(fs)-2: r=-d if k==len(fs)-2 else d
        fs2.append(vira(v,f,r))
    faces(c,m,v,fs2,modo)
def tubo(c,m,a,b,r,n=12,modo='V',r2=None,tampas=True,seg=1):
    a=np.array(a,float); b=np.array(b,float); d=b-a; L=np.linalg.norm(d); d/=L; r2=r if r2 is None else r2
    up=np.array([0,1,0.]) if abs(d[1])<.95 else np.array([1.,0,0]); s=np.cross(up,d); s/=np.linalg.norm(s); u=np.cross(d,s)
    v=[]
    for k in range(seg+1):
        R=r+(r2-r)*k/seg; p=a+d*L*k/seg
        v+=[p+s*math.cos(2*math.pi*i/n)*R+u*math.sin(2*math.pi*i/n)*R for i in range(n)]
    fs=[[k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i] for k in range(seg) for i in range(n)]
    faces(c,m,v,fs,modo,True)
    if tampas:
        faces(c,m,v[:n],[list(range(n))[::-1]],modo); faces(c,m,v[-n:],[list(range(n))],modo)
def lathe(c,m,x,y,z,perfil,n=24,sx=1,sz=1,modo='V'):
    v=[(x+math.cos(2*math.pi*i/n)*r*sx,y+h,z+math.sin(2*math.pi*i/n)*r*sz) for r,h in perfil for i in range(n)]
    fs=[[k*n+i,(k+1)*n+i,(k+1)*n+(i+1)%n,k*n+(i+1)%n] for k in range(len(perfil)-1) for i in range(n)]
    faces(c,m,v,fs,modo,True)

# ---------- parede com vãos: faces contínuas, requadros e esquadrias ----------
def parede(c,x1,z1,x2,z2,ya,yb,vaos=(),t=.15,mat='pintura',mat2=None,e0=0,e1=0,cortes=(),mapa=True,folhas=True):
    """mat = lado esquerdo do sentido (normal n), mat2 = lado direito. yb pode ser função de X (perfil do telhado)."""
    mat2=mat2 or mat; L0=math.hypot(x2-x1,z2-z1); ux,uz=(x2-x1)/L0,(z2-z1)/L0; nx,nz=uz,-ux
    s0,s1=-e0,L0+e1; tf=yb if callable(yb) else (lambda X:yb)
    andar='s' if c=='superior' else 't'
    if mapa: MAPA['paredes'].append(dict(a=andar,x1=x1,z1=z1,x2=x2,z2=z2,t=t,vaos=[dict(a=v['a'],b=v['b'],y0=v['y0'],y1=v['y1'],v=bool(v.get('v')),l=v.get('lado',1),pv=v.get('piv',0),p=v.get('p',0),co=v.get('corr',0),ab=v.get('abre',82)) for v in vaos]))
    S=sorted({round(s,4) for s in [s0,s1,*cortes]+[q for v in vaos for q in(v['a'],v['b'])] if s0-1e-6<=s<=s1+1e-6})
    Xs=lambda s:x1+ux*s; tops=[(tf(Xs(S[i]+1e-4)),tf(Xs(S[i+1]-1e-4))) for i in range(len(S)-1)]
    mt=min(min(q) for q in tops)
    Y=sorted({round(y,4) for y in [ya]+[q for v in vaos for q in(v['y0'],v['y1'])] if ya-1e-6<=y<mt-1e-3})
    ny=len(Y); tem=lambda i,j: not(0<=i<len(S)-1 and 0<=j<ny) and False or (0<=i<len(S)-1 and 0<=j<ny and not any(v['a']-1e-4<=S[i] and S[i+1]<=v['b']+1e-4 and v['y0']-1e-3<=Y[j] and (Y[j+1] if j+1<ny else 1e9)<=max(v['y1'],0)+1e-3+(0 if j+1<ny else 0) or (v['a']-1e-4<=S[i] and S[i+1]<=v['b']+1e-4 and v['y0']-1e-3<=Y[j] and j+1==ny and v['y1']>=max(tops[i])-1e-3) for v in vaos))
    def yy(i,j,dir): return Y[j] if j<ny else tops[i][dir]
    P=lambda s,y,l:(x1+ux*s+nx*l*t/2,y,z1+uz*s+nz*l*t/2)
    for lado,m in((1,mat),(-1,mat2)):
        V={};vv=[];fs=[]
        def vi(s,y):
            k=(round(s,4),round(y,4))
            if k not in V: V[k]=len(vv); vv.append(P(s,y,lado))
            return V[k]
        for i in range(len(S)-1):
            for j in range(ny):
                if tem(i,j):
                    f=[vi(S[i],yy(i,j,0)),vi(S[i+1],yy(i,j,1)),vi(S[i+1],yy(i,j+1,1)),vi(S[i],yy(i,j+1,0))]
                    fs.append(f if lado<0 else f[::-1])
        if fs: faces(c,m,vv,fs)
    R=[]
    for i in range(len(S)-1):
        for j in range(ny):
            if not tem(i,j): continue
            a,b=S[i],S[i+1]; y0a,y0b,y1a,y1b=yy(i,j,0),yy(i,j,1),yy(i,j+1,0),yy(i,j+1,1)
            U=(ux,0,uz); M_=(-ux,0,-uz)
            if not tem(i-1,j): R.append(([P(a,y0a,1),P(a,y0a,-1),P(a,y1a,-1),P(a,y1a,1)],M_))
            if not tem(i+1,j): R.append(([P(b,y0b,1),P(b,y0b,-1),P(b,y1b,-1),P(b,y1b,1)],U))
            if j==0 or not tem(i,j-1): R.append(([P(a,y0a,1),P(b,y0b,1),P(b,y0b,-1),P(a,y0a,-1)],(0,-1,0)))
            if j==ny-1 or not tem(i,j+1): R.append(([P(a,y1a,1),P(b,y1b,1),P(b,y1b,-1),P(a,y1a,-1)],(0,1,0)))
            if j==ny-1 and tem(i+1,j) and abs(tops[i][1]-tops[i+1][0])>.01:
                q=sorted((tops[i][1],tops[i+1][0])); R.append(([P(b,q[0],1),P(b,q[0],-1),P(b,q[1],-1),P(b,q[1],1)],U if tops[i][1]>tops[i+1][0] else M_))
    for r,ref in R: quadr(c,mat,r,ref)
    if folhas:
        for v in vaos: esquadria(c,(x1,z1),(ux,uz),(nx,nz),v,t,ya,mt if callable(yb) else yb)
def caixal(c,m,o,u,n,s0,s1,y0,y1,l0,l1,modo='V'):
    P=lambda s,y,l:(o[0]+u[0]*s+n[0]*l,y,o[1]+u[1]*s+n[1]*l)
    v=[P(s0,y0,l0),P(s1,y0,l0),P(s1,y0,l1),P(s0,y0,l1),P(s0,y1,l0),P(s1,y1,l0),P(s1,y1,l1),P(s0,y1,l1)]
    f=[[0,1,2,3],[4,7,6,5],[0,4,5,1],[2,6,7,3],[3,7,4,0],[1,5,6,2]]
    if np.dot(np.cross(np.subtract(v[1],v[0]),np.subtract(v[4],v[0])),np.subtract(v[3],v[0]))<0: f=[q[::-1] for q in f]
    faces(c,m,v,f,modo)
def esquadria(c,o,u,n,v,t,ya,yb):
    a,b,y0,y1=v['a'],v['b'],max(v['y0'],ya),min(v['y1'],yb); tipo=v.get('v')
    if y1-y0<.05 or v.get('p'): return
    if tipo:
        vid='vidroFosco' if v.get('f') else 'vidro'; e=.045; d=.07; full0=v['y0']>=ya-1e-4; full1=v['y1']<=yb+1e-4; r=v.get('rec',0)
        C=lambda s0,s1,q0,q1,l0=-d/2,l1=d/2,m='esquadria': caixal(c,m,o,u,n,s0,s1,q0,q1,l0+r,l1+r)
        C(a,a+e,y0,y1); C(b-e,b,y0,y1)
        if full0: C(a+e,b-e,y0,y0+e)
        if full1: C(a+e,b-e,y1-e,y1)
        N=v.get('n') or max(1,round((b-a)/1.15)); hs=[h for h in v.get('h',[]) if y0<h<y1]
        for h in hs: C(a+e,b-e,h-e/2,h+e/2)
        corr=v.get('corr')
        for i in range(N):
            p,q=a+(b-a)*i/N,a+(b-a)*(i+1)/N; off=(.018 if i%2 else -.018) if corr else 0
            if corr:   # folhas de correr com montantes próprios
                for (s0,s1) in((p+(.0 if i else e),p+.05),(q-.05,q-(0 if i<N-1 else e))): C(s0-(.0),s1,y0+e,y1-e,off-.016,off+.016)
                C(p+.05,q-.05,y0+e,y0+e+.07,off-.016,off+.016); C(p+.05,q-.05,y1-e-.05,y1-e,off-.016,off+.016)
            elif i: C(p-e/2,p+e/2,y0+(e if full0 else 0),y1-(e if full1 else 0))
            pl=lambda s,y:(o[0]+u[0]*s+n[0]*(off+r),y,o[1]+u[1]*s+n[1]*(off+r))
            if i in v.get('bas',()):      # folha maxim-ar aberta p/ fora
                gg=math.radians(24); hh=y1-e-(y0+e); pb=lambda s_,k:(o[0]+u[0]*s_+n[0]*math.sin(gg)*k*hh,y1-e-math.cos(gg)*k*hh,o[1]+u[1]*s_+n[1]*math.sin(gg)*k*hh); a1,b1=p+e*.6,q-e*.6
                quad(c,vid,pb(a1,1),pb(b1,1),pb(b1,0),pb(a1,0),'G')
                for (m1,m2) in((pb(a1,0),pb(a1,1)),(pb(b1,0),pb(b1,1)),(pb(a1,1),pb(b1,1))): barra(c,'esquadria',m1,m2,.032)
            else: quad(c,vid,pl(p,y0),pl(q,y0),pl(q,y1),pl(p,y1),'G')
        if v.get('peit') and full0:   # pingadeira
            C(a-.03,b+.03,y0-.025,y0,t/2-.05-r,t/2+.035-r,'pingadeira')
    elif y0<=ya+.05:
        m=v.get('m','porta'); tt=t/2+.012
        for s0,s1,q0,q1 in((a,a+.035,y0,y1),(b-.035,b,y0,y1),(a+.035,b-.035,y1-.035,y1)): caixal(c,m,o,u,n,s0,s1,q0,q1,-tt,tt)
        lado=v.get('lado',1); ang=math.radians(v.get('abre',82)); w=b-a-.075; piv=v.get('piv',0)
        s0=a+.037 if not piv else b-.037; du=1 if not piv else -1
        U=(u[0]*du*math.cos(ang)+n[0]*lado*math.sin(ang),u[1]*du*math.cos(ang)+n[1]*lado*math.sin(ang)); Nn=(-U[1],U[0])
        O=(o[0]+u[0]*s0+n[0]*lado*(t/2-.02)*(ang>.1),o[1]+u[1]*s0+n[1]*lado*(t/2-.02)*(ang>.1))
        caixal(c,m,O,U,Nn,0,w,y0+.008,y1-.04,-.02,.02)
        for sg in(1,-1):
            caixal(c,'inox',O,U,Nn,w-.11,w-.09,y0+1.0,y0+1.02,sg*.02,sg*.065); caixal(c,'inox',O,U,Nn,w-.21,w-.085,y0+1.0,y0+1.02,sg*.055,sg*.07)

def perim(x1,z1,x2,z2,vaos,ytop,ext=True,**k):
    T={q:k.pop(q) for q in list(k) if q in('mat','mat2')}
    a=dict(k); b=dict(k)
    for q in('e0','e1'):
        if isinstance(a.get(q),tuple): a[q],b[q]=k[q][0],k[q][1]
    parede('terreo',x1,z1,x2,z2,0,P2,vaos,**T,**a); parede('superior',x1,z1,x2,z2,P2,ytop,vaos,**T,**b)

H=.075; h=.045
# =============================== PAREDES MONOLEV ===============================
# sentido escolhido p/ que 'mat' (lado n=(uz,-ux)) seja a face externa
perim(-1.5,5.5,-1.5,0,[],lambda X:ySO(-1.5)+.13,e0=H,e1=H,mat='reboco',mat2='pintura')
parede('terreo',3.5,5.5,-1.5,5.5,0,P2,[dict(a=3.95,b=4.70,y0=0,y1=2.1,abre=0,lado=1)],e0=H,e1=-H,mat='pintura',mat2='pintura')
parede('superior',0,5.5,-1.5,5.5,P2,lambda X:ySO(X)+.02,[dict(a=.25,b=1.25,y0=4.80,y1=5.40,v=1,f=1,n=1,peit=0)],e0=-H,e1=-H,mat='pintura',mat2='reboco')
perim(0,13,0,5.5,[dict(a=6.15,b=7.15,y0=1.6,y1=2.2,v=1,f=1,n=1,peit=1),dict(a=.75,b=1.75,y0=1.6,y1=2.2,v=1,f=1,n=1,peit=1),
   dict(a=5.10,b=6.90,y0=4.15,y1=5.35,v=1,n=2,corr=1,peit=1)],lambda X:ySO(0)+.02,e0=(H,H),e1=(-H,H),mat='reboco',mat2='pintura')
perim(7.3,0,7.3,13,[dict(a=1.25,b=4.75,y0=.15,y1=5.0,v=1,n=3,h=[2.45],peit=1),dict(a=8,b=9,y0=1.25,y1=2.30,v=1,n=1,peit=1),
   dict(a=11.3,b=12.1,y0=0,y1=2.1,lado=-1,piv=1),dict(a=7.90,b=8.90,y0=4.70,y1=5.55,v=1,f=1,n=1,peit=1)],lambda X:yNE(7.3)+.02,e0=H,e1=H,mat='reboco',mat2='pintura')
parede('terreo',7.3,13,0,13,0,P2,[dict(a=6.15,b=6.95,y0=0,y1=2.1,lado=1,piv=1),dict(a=1.90,b=5.40,y0=0,y1=2.5,v=1,n=4,corr=1)],e0=-H,e1=-H,mat='pintura',mat2='reboco')
parede('terreo',3.5,0,3.5,5.5,0,3.0,[dict(a=1.0,b=1.9,y0=0,y1=2.1,abre=0)],e0=H,e1=-H,mat='pintura',mat2='pintura')
JAN=dict(y0=1.0,y1=5.7,v=1,n=3,h=[P2],peit=1)
parede('terreo',3.5,0,7.3,0,0,P2,[dict(a=.3,b=3.5,**JAN)],e0=-H,e1=-H,mat='reboco',mat2='pintura')
parede('superior',-1.5,0,3.425,0,3.0,P2,e0=-H,e1=.15,mat='reboco',mat2='pintura',mapa=False)
parede('superior',-1.5,0,7.3,0,P2,lambda X:topo(X)+.02,[dict(a=5.3,b=8.5,**JAN),dict(a=.5,b=4.5,y0=5.00,y1=5.60,v=1,n=4,bas=(1,3),peit=1)],e0=-H,e1=-H,cortes=[5.5],mat='reboco',mat2='pintura')
quad('superior','pelicula',(3.8,P2,-.012),(7.0,P2,-.012),(7.0,5.7,-.012),(3.8,5.7,-.012),'G')
# faixa NE: jardim de inverno, varal, lavanderia
parede('terreo',7.3,.8,8.5,.8,0,3.0,e0=-H,e1=0,mat='reboco',mat2='reboco')
parede('terreo',7.3,4.9,8.5,4.9,0,3.0,e0=-H,e1=0,mat='reboco',mat2='reboco')
parede('terreo',7.3,9.0,8.44,9.0,0,3.0,[dict(a=.18,b=.98,y0=0,y1=2.1,p=1)],e0=-H,e1=-.06,mat='reboco',mat2='pintura')
parede('terreo',8.44,13,7.3,13,0,3.0,[dict(a=.24,b=.84,y0=1.2,y1=2.0,v=1,n=1,peit=0)],e0=.06,e1=-H,mat='pintura',mat2='reboco')
parede('terreo',8.44,9.0,8.44,13,0,3.0,t=.12,e0=H,e1=-H,mat='reboco',mat2='pintura')
parede('superior',8.44,9.0,8.44,13,3.0,lambda X:yNE(8.44)+.02,t=.12,e0=H,e1=H,mat='reboco',mat2='reboco')
parede('superior',8.44,13,7.3,13,3.0,lambda X:yNE(X)+.02,[dict(a=.12,b=1.02,y0=4.0,y1=5.0,p=1)],e0=-.06,e1=-H,mat='reboco',mat2='reboco')
for i in range(11): barra('superior','esquadria',(7.42,4.05+i*.09,13.0),(8.32,4.05+i*.09,13.0),.09,.012)

# =============================== LAJES, RADIER E PISOS ===============================
for r in [(-1.575,3.5,-.075,5.575),(3.5,7.375,-.075,5.575),(-.075,7.375,5.575,13.075),(7.375,8.5,9,13.075),(-.075,7.375,13.075,15.6)]: caixa('terreo','concreto',r[0],r[1],-.16,-.002,r[2],r[3],sem='tb')
def piso(c,m,x1,x2,z1,z2,y,andar=None):
    plano(c,m,x1,x2,z1,z2,y); 
    if andar: MAPA['pisos'].append(dict(a=andar,x1=x1,x2=x2,z1=z1,z2=z2,m=m))
piso('terreo','pisoGaragem',-1.5,3.5,-.075,5.5,0,'t')
for r in [(3.5,7.3,0,13),(1.5,3.5,5.5,13),(0,1.5,5.5,10.5)]: piso('terreo','resina',*r,0,'t')
piso('terreo','pedra',0,1.5,10.5,13,0,'t'); piso('terreo','pedraExt',-.075,7.375,13,15.6,0,'t'); piso('terreo','resina',7.3,8.44,9,13,0,'t')
for r in [(-1.5,0,0,5.5),(0,3.59,0,9.5),(3.59,7.3,7.74,9.5),(0,7.3,9.5,13)]: caixa('superior','gesso',r[0],r[1],3.0,3.14,r[2],r[3],sem='t')
caixa('superior','concreto',7.3,8.44,3.0,3.14,9.0,13)
quadr('superior','pintura',[(3.592,3.0,.075),(3.592,3.0,5.425),(3.592,3.152,5.425),(3.592,3.152,.075)],(1,0,0))
for r in [(-1.5,3.59,0,2.1),(0,3.59,2.1,3.5),(0,3.59,3.5,9.5),(3.59,5.9,7.74,9.5),(0,5.9,9.5,13),(0,7.3,13,15.5)]: piso('superior','resina',*r,P2+.004,'s')
piso('superior','pedra',-1.5,0,2.1,5.5,P2+.004,'s'); piso('superior','pedra',5.9,7.3,7.74,13,P2+.004,'s')
piso('superior','concreto',7.3,8.44,9,13,P2+.004,'s')

# =============================== DIVISÓRIAS LIGHTWALL (90 mm) ===============================
def T(x1,z1,x2,z2,vaos=(),mat='pintura',mat2=None,e0=0,e1=0,yb=FC+.02): parede('terreo',x1,z1,x2,z2,0,yb,vaos,t=.09,mat=mat,mat2=mat2,e0=e0,e1=e1)
def D(x1,z1,x2,z2,vaos=(),mat='pintura',mat2=None,e0=0,e1=0,yb=GES+.02,cortes=()): parede('superior',x1,z1,x2,z2,P2,yb,vaos,t=.09,mat=mat,mat2=mat2,e0=e0,e1=e1,cortes=cortes)
T(1.5,5.5,1.5,7.0,[dict(a=.5,b=1.3,y0=0,y1=2.1,lado=1)],mat='pintura',mat2='microcimento',e0=-H,e1=h)
T(0,7.0,1.5,7.0,mat='microcimento',mat2='pintura',e0=-H,e1=-h)
T(1.5,10.5,1.5,13,mat='pintura',mat2='microcimento',e0=h,e1=-H)
T(0,10.5,1.5,10.5,mat='pintura',mat2='microcimento',e0=-H,e1=-h)
wt=lambda X:max(GES+.02,wood(X)+.012)
# banheiro do quarto 1,50 x 3,40 (absorveu o lavabo do mezanino) e quarto 2,50 x 6,00 (absorveu a copa)
D(-1.5,2.1,0,2.1,yb=lambda X:wood(X)+.012,mat='pintura',mat2='microcimento',e0=-H,e1=h)
D(0,2.1,0,3.5,yb=lambda X:wood(0)+.012,mat='pintura',mat2='microcimento',e0=-h,e1=0)
D(0,3.5,0,5.5,[dict(a=.15,b=.85,y0=P2,y1=P2+2.1,lado=1)],mat='pintura',mat2='microcimento',e0=0,e1=-H)
D(0,3.5,2.5,3.5,yb=wt,e0=-h,e1=h)
parede('superior',2.5,3.5,3.59,3.5,GB,lambda X:(wood(X)+.012 if X<3.05 else ySO(X)-.01),t=.09,e0=-h,e1=h,cortes=[.55],mapa=False)
parede('superior',-1.5,3.5,0,3.5,GB,wt,t=.09,e0=-H,e1=-h,mapa=False)
D(2.5,3.5,2.5,9.5,[dict(a=.5,b=1.3,y0=P2,y1=P2+2.1,lado=-1)],e0=-h,e1=-h)
D(0,9.5,5.9,9.5,[dict(a=2.6,b=3.4,y0=P2,y1=P2+2.1,lado=-1)],e0=-H,e1=-h)
# copa 2,31 x 1,76 aberta p/ o corredor; closet 1,40 x 3,50 aberto p/ a sacada; banheiro 1,40 x 5,26 com parede de vidro
D(4.5,9.5,4.5,13,[dict(a=.15,b=1.0,y0=P2,y1=P2+2.3,p=1)],e0=-h,e1=0)
D(5.9,7.74,5.9,13,[dict(a=2.0,b=2.75,y0=P2,y1=P2+2.1,lado=-1)],mat='microcimento',mat2='pintura',e0=-h,e1=0)
D(3.59,7.74,7.3,7.74,yb=lambda X:ySO(X)-.01 if X<4 else (yNE(4) if X<4.1 else GES+.02),cortes=[.41,.51],e0=-h,e1=-H)
parede('superior',3.59,3.5,3.59,7.74,GB,lambda X:ySO(3.59)-.01,t=.09,e0=h,e1=h,mapa=False)
parede('superior',3.59,7.74,3.59,9.5,GB,GES+.02,t=.09,e0=-h,e1=-h,mapa=False)
parede('superior',5.945,9.5,7.225,9.5,GB-.02,GES+.02,t=.09,mapa=False)
# linha da TR4: verga sobre a parede de vidro do banheiro e sobre a abertura do closet
parede('superior',7.225,13,4.455,13,GB,GES+.02,t=.09,mapa=False)
parede('superior',7.3,13,5.9,13,P2,GB,[dict(a=.075,b=1.355,y0=P2,y1=GB,v=1,n=2)],t=.09,e0=-H,e1=-h)

# =============================== TERRAÇO EM BALANÇO: mureta 1,00 + vidro até o forro + oitão ===============================
MU=P2+1.0
for (x1,z1,x2,z2,e0,e1,n) in((0,15.5,0,13,H,-H,2),(7.3,13,7.3,15.5,-H,H,2),(7.3,15.5,0,15.5,-H,-H,5)):
    parede('superior',x1,z1,x2,z2,2.98,MU,e0=e0,e1=e1,mat='reboco',mat2='pintura')
    L=math.hypot(x2-x1,z2-z1); yt=GES
    cut=[7.3-4] if x1!=x2 else []
    parede('superior',x1,z1,x2,z2,yt,(lambda X:topo(X)+.02),e0=e0,e1=e1,mat='reboco',mat2='pintura',cortes=cut,mapa=False) if yt<topo(max(x1,x2))-.03 or x1==0 else None
    ux,uz=(x2-x1)/L,(z2-z1)/L; o=(x1,z1); nn=(uz,-ux)
    esquadria('superior',o,(ux,uz),nn,dict(a=(-.0 if x1!=x2 else (0 if x1==0 else .06)),b=L-(0 if x1!=x2 else (.06 if x1==0 else 0)),y0=MU+.02,y1=yt,v=1,n=n),.15,MU,yt+.001)
    caixal('superior','pingadeira',o,(ux,uz),nn,-e0*(-1) if False else (-H if e0>0 else H),L+(H if e1>0 else -H),MU,MU+.02,-.095,.095)
plano('superior','gesso',0,7.3,13,15.5,3.0,baixo=True)
# película espelhada em todo o envidraçamento da suíte
quad('superior','peliculaClara',(7.3,MU+.02,15.514),(0,MU+.02,15.514),(0,GES,15.514),(7.3,GES,15.514),'G')
quad('superior','peliculaClara',(-.014,MU+.02,13.08),(-.014,MU+.02,15.5),(-.014,GES,15.5),(-.014,GES,13.08),'G')
quad('superior','peliculaClara',(7.314,MU+.02,15.5),(7.314,MU+.02,13.08),(7.314,GES,13.08),(7.314,GES,15.5),'G')
for x in(.9,2.73,4.57,6.4):
    for (a,b,c1,c2) in((-.05,.05,2.76,2.775),(-.005,.005,2.775,2.985),(-.05,.05,2.985,3.0)): caixa('superior','acoPreto',x+a,x+b,c1,c2,13.075,15.42,'V')
# viga aparente da garagem
for (a,b,y1,y2) in((-.075,.075,2.70,2.72),(-.006,.006,2.72,2.98),(-.075,.075,2.98,3.0)): caixa('superior','acoPreto',-1.42,3.42,y1,y2,a,b,'V')

# =============================== FORROS ===============================
def forroMad(x1,x2,z1,z2,f):
    v=[(x1,f(x1),z1),(x2,f(x2),z1),(x2,f(x2),z2),(x1,f(x1),z2)]; faces('forro','lambril',v,[[0,1,2,3]])
forroMad(-1.5,3.05,0,3.5,wood); forroMad(4.1,7.3,0,7.74,wood)
# poço do lanternim: o forro para antes e a luz desce entre as treliças aparentes
quadr('forro','pintura',[(3.05,wood(3.05),0),(3.05,wood(3.05),3.5),(3.05,ySO(3.05)-.01,3.5),(3.05,ySO(3.05)-.01,0)],(1,0,0))
quadr('forro','pintura',[(4.1,wood(4.1),7.74),(4.1,wood(4.1),0),(4.1,yNE(4.1)-.005,0),(4.1,yNE(4.1)-.005,7.74)],(-1,0,0))
faces('forro','pintura',[(3.05,ySO(3.05)-.012,0),(4,ySO(4)-.012,0),(4,ySO(4)-.012,7.74),(3.05,ySO(3.05)-.012,7.74)],[[0,1,2,3]])
plano('forro','gesso',-1.5,0,2.1,3.5,GB,baixo=True)
for r,y in(((0,2.5,3.5,9.5),GES),((-1.5,0,3.5,5.5),GB),((2.5,3.59,3.5,9.5),GB),((3.59,5.9,7.74,9.5),GB),((5.9,7.3,7.74,13),GB),((4.5,5.9,9.5,13),GB),((0,4.5,9.5,13),GES),((0,7.3,13,15.5),GES)): plano('forro','gesso',*r,y,baixo=True)
# térreo: gesso com o plenum da exaustão — 2 frestas de 30 mm e luz linear entre elas (IT152)
for r in [(0,3.64,5.5,7.7),(0,7.3,7.7,10.03),(0,7.3,11.27,13),(0,2.1,10.03,11.27),(4.7,7.3,10.03,11.27),(2.1,4.7,10.06,10.60),(2.1,4.7,10.70,11.24)]: plano('terreo','gesso',*r,FC,baixo=True)
for z in((10.03,10.06),(11.24,11.27)): caixa('terreo','preto',2.1,4.7,FC+.05,FC+.06,*z,'V')
plano('terreo','luz',2.1,4.7,10.60,10.70,FC,'V',baixo=True); LUZES.append(('area',3.4,FC-.01,10.65,2.6,.08,38))
caixa('terreo','pintura',3.60,3.64,FC,P2,5.575,7.70); caixa('terreo','pintura',3.60,7.3,FC,P2,7.66,7.70)
def spot(x,z,y,w=9):
    lathe('forro' if y>4 else 'terreo','luz',x,y-.004,z,[(.0001,0),(.042,0)],12); lathe('forro' if y>4 else 'terreo','inoxFosco',x,y-.006,z,[(.042,0),(.055,0),(.055,.006)],16)
    LUZES.append(('area',x,y-.02,z,.09,.09,w))
for x,z in((2.3,8.7),(5.4,8.7),(5.9,11.9),(2.6,12.1),(.75,6.3),(.75,11.1),(.75,12.3),(2.5,6.4),(.75,9.95),(5.9,10.4)): spot(x,z,FC)
for x,z in((1.25,4.9),(1.25,6.6),(1.25,8.4),(1.2,10.7),(3.4,10.7),(1.2,12.3),(3.4,12.3),(1.4,14.25),(3.65,14.25),(5.6,14.25)): spot(x,z,GES,7)
for x,z in((3.05,5.0),(3.05,7.0),(3.05,8.8),(4.7,8.6),(5.2,10.4),(5.2,12.1),(6.6,8.4),(6.6,10.6),(6.6,12.1),(-.75,2.9),(-.75,4.6)): spot(x,z,GB,7)
for x,z in((.2,1.7),(1.8,1.7),(.2,4.0),(1.8,4.0)): spot(x,z,3.0,8)              # garagem
for x,z in((1.8,14.4),(3.65,14.4),(5.4,14.4)): spot(x,z,3.0,8)                    # gourmet
# iluminação externa: balizadores entre o cobogó e o janelão, jardim e quintal
for x,z in((4.4,-.62),(5.6,-.62),(6.8,-.62),(4.6,-1.9),(7.3,-1.9),(1.2,18.0),(4.4,18.0),(7.4,18.0),(7.6,24.0),(-.6,24.0)):
    tubo('lote','preto',(x,-.06,z),(x,.03,z),.05,14); LUZES.append(('sobe',x,.05,z,.07,.07,9))
for z in(6.6,9.2,11.8): caixa('terreo','preto',-.13,-.075,2.35,2.52,z-.05,z+.05,'V'); LUZES.append(('area',-.16,2.33,z,.05,.05,7))
for z in(1.6,3.9): LUZES.append(('sobe',7.65,.05,z,.07,.07,12))
# pendentes do vão duplo e arandelas do mezanino
for x,z,y in((5.45,1.7,3.0),(6.15,2.6,3.55),(5.6,6.6,2.7)):
    tubo('forro','preto',(x,y+.17,z),(x,wood(x),z),.004,6); lathe('forro','luzOpala',x,y,z,[(.001,-.16)]+[(.16*math.sin(math.pi*k/14),-.16*math.cos(math.pi*k/14)) for k in range(1,14)]+[(.02,.159)],28); lathe('forro','preto',x,y+.155,z,[(.035,0),(.035,.03),(.005,.035)],12)
    LUZES.append(('esfera',x,y,z,.16,0,40))
for x in(-.6,1.6): spot(x,1.3,wood(x),8)

# =============================== ESCADA METÁLICA ABERTA ===============================
n=18; dh=P2/n; run=.28; XA,XB=3.62,4.52; ZT,ZL=1.90,1.00; ZP=ZT+17*run     # 18 espelhos de 17,5 cm, 17 pisos de 28 cm, 2e+p=63
for i in range(17):
    z=ZP-(i+.5)*run; y=(i+1)*dh; caixa('terreo','madeira',XA+.05,XB-.05,y-.045,y,z-run/2-.02,z+run/2+.015)
    for x in(XA+.05,XB-.05): barra('terreo','acoPreto',(x,y-.055,z-run/2),(x,y-.055,z+run/2),.03,.02)
    for k in(.047,.14,.233): zz=ZP-i*run-k; tubo('terreo','acoPreto',(XB,y-.08,zz),(XB,y+.92+(k-.14)/run*dh,zz),.005,6)
for x in(XA+.02,XB-.02): barra('terreo','acoPreto',(x,0,ZP+.02),(x,P2-.12,ZT),.012,.22,seg=8)
barra('terreo','acoPreto',(XB,dh+.93-.09,ZP),(XB,P2+.93,ZT),.045,.02,seg=6)
caixa('terreo','madeira',3.59,XB,P2-.045,P2,ZL,ZT)                                                       # patamar de chegada
for a,b in(((XB-.006,ZL),(XB+.006,ZT)),((3.60,ZL-.006),(XB,ZL+.006)),((3.60,ZT-.006),(XB,ZT+.006))): caixa('terreo','acoPreto',a[0],b[0],P2-.25,P2-.045,a[1],b[1],'V')
k=ZL
while k<=ZT+.001: tubo('terreo','acoPreto',(XB,P2-.05,k),(XB,P2+1.05,k),.005,6); k+=.10
k=3.72
while k<XB: tubo('terreo','acoPreto',(k,P2-.05,ZL),(k,P2+1.05,ZL),.005,6); k+=.10
barra('terreo','acoPreto',(XB,P2+1.06,ZL),(XB,P2+1.06,ZT),.045,.02); barra('terreo','acoPreto',(3.62,P2+1.06,ZL),(XB,P2+1.06,ZL),.045,.02)
for q in((XB,ZL,XB,ZT),(3.62,ZL,XB,ZL)): MAPA['paredes'].append(dict(a='s',x1=q[0],z1=q[1],x2=q[2],z2=q[3],t=.03,vidro=True,vaos=[]))
MAPA['escada']=dict(x0=XA,x1=XB,z0=ZP,z1=ZT)
# guarda-corpo do mezanino/corredor: vidro laminado + corrimão de inox
def guarda(x1,z1,x2,z2):
    L=math.hypot(x2-x1,z2-z1); u=((x2-x1)/L,(z2-z1)/L); N=max(1,round(L/1.35))
    MAPA['paredes'].append(dict(a='s',x1=x1,z1=z1,x2=x2,z2=z2,t=.03,vidro=True,vaos=[]))
    for i in range(N):
        a,b=L*i/N+.01,L*(i+1)/N-.01; p=lambda s,y:(x1+u[0]*s,y,z1+u[1]*s)
        quad('superior','vidro',p(a,3.02),p(b,3.02),p(b,P2+1.05),p(a,P2+1.05),'G')
        for s in(a+.18,b-.18):
            for y in(3.05,3.12): tubo('superior','inox',(x1+.0-.03,y,z1+u[1]*s),(x1+.015,y,z1+u[1]*s),.02,12)
    tubo('superior','inox',(x1,P2+1.07,z1),(x2,P2+1.07,z2),.021,14,seg=10)
guarda(3.63,.09,3.63,ZL-.02); guarda(3.63,ZT+.02,3.63,7.68)

# =============================== COBERTURA: telha sanduíche EPS trapezoidal ===============================
def agua(xa,xb,za,zb,f,sobe):
    esp=.055; ns=max(2,int(abs(xb-xa)/.8)); passo=.25; prof=[(0,0),(.09,0),(.115,.038),(.155,.038),(.18,0)]
    zs=[]; z=za
    while z<zb:
        zs+=[(min(z+p,zb),y) for p,y in prof if z+p<zb]; z+=passo
    zs.append((zb,0)); v=[];fs=[]
    for i in range(ns+1):
        x=xa+(xb-xa)*i/ns
        for zz,yy in zs: v.append((x,f(x)+esp+yy,zz))
    k=len(zs)
    for i in range(ns):
        for j in range(k-1): fs.append([i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j])
    faces('telhado','telha',v,fs,'V')
    # face inferior e bordas
    faces('telhado','telhaBranca',[(xa,f(xa),za),(xb,f(xb),za),(xb,f(xb),zb),(xa,f(xa),zb)],[[0,1,2,3]])
    for z,s in((za,1),(zb,-1)):
        q=[(xa,f(xa),z),(xa,f(xa)+esp+.045,z),(xb,f(xb)+esp+.045,z),(xb,f(xb),z)]; quad('telhado','rufo',*(q if s>0 else q[::-1]),'V')
        # rufo-pingadeira do oitão
        caixa_incl(xa,xb,f,esp+.045,z-.05 if s>0 else z-.10,z+.10 if s>0 else z+.05)
    for x,s in((xa,-1),(xb,1)):
        q=[(x,f(x),za),(x,f(x)+esp,za),(x,f(x)+esp,zb),(x,f(x),zb)]; quad('telhado','rufo',*(q[::-1] if s<0 else q),'V')
def caixa_incl(xa,xb,f,dy,z1,z2):
    v=[]; ns=6
    for i in range(ns+1):
        x=xa+(xb-xa)*i/ns
        for (z,y) in((z1,dy),(z2,dy),(z2,dy+.008),(z1,dy+.008)): v.append((x,f(x)+y,z))
    fs=[[4*i+a,4*i+4+a,4*i+4+(a+1)%4,4*i+(a+1)%4] for i in range(ns) for a in range(4)]
    faces('telhado','rufo',v,[g[::-1] for g in fs],'V')
agua(-1.20,4.14,-.35,5.55,ySO,1); agua(-.45,4.14,5.55,15.85,ySO,1); agua(4.0,7.72,-.35,15.85,yNE,-1); agua(7.72,8.62,9-.08,13.35,yNE,-1)
# calhas 150×100 com suportes e condutores Ø100 no fundo
def calha(x,z1,z2,y,lado):
    e=.004; xa,xb=(x-.15,x) if lado<0 else (x,x+.15)
    caixa('telhado','rufo',xa,xb,y-.10,y-.096,z1,z2,'V'); caixa('telhado','rufo',xa,xa+e,y-.10,y,z1,z2,'V'); caixa('telhado','rufo',xb-e,xb,y-.10,y,z1,z2,'V')
    for z in(z1,z2-e): caixa('telhado','rufo',xa,xb,y-.10,y,z,z+e,'V')
    z=z1+.4
    while z<z2: caixa('telhado','rufo',xa-.003,xb+.003,y-.106,y-.10,z,z+.025,'V'); z+=.8
yc=ySO(-1.2)
caixa('telhado','rufo',-1.425,-1.20,yc-.17,yc-.166,-.075,5.42,'V'); caixa('telhado','rufo',-1.204,-1.20,yc-.17,yc+.0,-.075,5.42,'V'); caixa('telhado','rufo',-1.429,-1.425,yc-.17,ySO(-1.5)+.13,-.075,5.42,'V')
caixa('telhado','rufo',-1.60,-1.40,ySO(-1.5)+.13,ySO(-1.5)+.142,-.10,5.60,'V')                             # rufo-chapéu da parede da viela
caixa('telhado','rufo',-1.575,-1.19,ySO(-1.5)+.03,ySO(-1.5)+.142,-.35,-.076,'V'); caixa('telhado','rufo',-1.425,-1.19,yc-.17,yc+.05,5.42,5.43,'V')
calha(-.43,5.55,15.85,ySO(-.45)+.03,-1); calha(7.70,-.35,8.9,yNE(7.72)+.03,1); calha(8.60,8.92,13.35,yNE(8.62)+.03,1); calha(7.70,13.35,15.85,yNE(7.72)+.03,1)
tubo('telhado','rufo',(-.505,ySO(-.45)-.06,15.72),(-.17,ySO(-.45)-.55,15.64),.05,14); tubo('telhado','rufo',(-.17,ySO(-.45)-.53,15.64),(-.17,.0,15.64),.05,14,seg=5)
tubo('telhado','rufo',(7.775,yNE(7.7)-.06,15.72),(7.47,yNE(7.7)-.5,15.64),.05,14); tubo('telhado','rufo',(7.47,yNE(7.7)-.48,15.64),(7.47,0,15.64),.05,14,seg=5)
tubo('telhado','rufo',(-1.31,yc-.14,5.45),(-1.31,yc-.22,5.66),.05,14); tubo('telhado','rufo',(-1.31,yc-.20,5.66),(-1.31,0,5.66),.05,14,seg=5)
# lanternim: vidro laminado 0,90, montantes a cada 1,30 e básculas motorizadas
lb,lt=yNE(4)+.10,ySO(4)-.005; zz=[-.30+i*1.3 for i in range(13)]; zz=[z for z in zz if z<15.7]+[15.8]
caixa('telhado','esquadria',3.965,4.035,lb-.05,lb,-.33,15.83,'V'); caixa('telhado','esquadria',3.965,4.035,lt-.05,lt,-.33,15.83,'V')
for i,z in enumerate(zz):
    caixa('telhado','esquadria',3.965,4.035,lb,lt-.05,z-.025,z+.025,'V')
    if i<len(zz)-1:
        a,b=z+.03,zz[i+1]-.03
        if i in(2,4,6,9):   # báscula aberta (efeito chaminé)
            g=math.radians(28); H0=lt-.05-lb; P=lambda q,zq:(4.0+math.sin(g)*q*H0,lt-.05-math.cos(g)*q*H0,zq)
            quad('telhado','vidro',P(0,a),P(0,b),P(1,b),P(1,a),'G')
            for (p,q) in((P(0,a),P(1,a)),(P(0,b),P(1,b)),(P(1,a),P(1,b)),(P(0,a),P(0,b))): barra('telhado','esquadria',p,q,.04)
            tubo('telhado','inox',(4.0,lb+.05,(a+b)/2),P(.75,(a+b)/2),.012,8)
        else: quad('telhado','vidro',(4,lb,a),(4,lb,b),(4,lt-.05,b),(4,lt-.05,a),'G')
quad('telhado','rufo',(4.02,lb-.01,-.35),(4.02,lb-.01,15.85),(4.28,yNE(4.28)+.10,15.85),(4.28,yNE(4.28)+.10,-.35),'V')
# chaminé externa, na faixa NE descoberta: não fura laje, terraço nem telhado
cx,cz=7.98,14.80; tubo('telhado','inox',(cx,2.85,cz),(cx,7.75,cz),.15,28,seg=8); lathe('telhado','inox',cx,7.75,cz,[(.15,0),(.15,.06)],24); lathe('telhado','inox',cx,7.86,cz,[(.24,0),(.24,.02),(.001,.12)],28)
for k in range(4): a=k*math.pi/2+.4; barra('telhado','inox',(cx+.14*math.cos(a),7.72,cz+.14*math.sin(a)),(cx+.2*math.cos(a),7.87,cz+.2*math.sin(a)),.015,.004)
for y in(3.6,5.6): barra('telhado','galv',(7.375,y,cz),(cx-.14,y,cz),.03)

# =============================== ESTRUTURA: 3 treliças galvanizadas @3,25 + terças ===============================
def trelica(z):
    hh,r,rd,sub=.40,.05,.03,.145
    def lado(xa,xb,f,n):
        P=lambda i:xa+(xb-xa)*i/n
        for o in(0,-hh): barra('estrutura','galv',(xa,f(xa)-sub+o,z),(xb,f(xb)-sub+o,z),r,seg=6)
        for i in range(n+1): barra('estrutura','galv',(P(i),f(P(i))-sub,z),(P(i),f(P(i))-sub-hh,z),rd)
        for i in range(n):
            a,b=P(i),P(i+1); q=(0,-hh) if i%2 else (-hh,0); barra('estrutura','galv',(a,f(a)-sub+q[0],z),(b,f(b)-sub+q[1],z),rd)
    lado(.09,3.93,ySO,5); lado(4.12,7.21,yNE,4)
    for a,b in((0,0),(-hh,-hh),(-hh,0)): barra('estrutura','galv',(3.93,ySO(3.93)-sub+a,z),(4.12,yNE(4.12)-sub+b,z),r)
for z in(3.25,6.5,9.5,13.0): trelica(z)
for x,f in((1.33,ySO),(2.66,ySO),(3.93,ySO),(5.0,yNE),(6.0,yNE)): barra('estrutura','galv',(x,f(x)-.07,.08),(x,f(x)-.07,15.42),.05,.10,seg=12)
for x in(.03,1.46,2.92,4.38,5.84,7.27): barra('estrutura','esquadria',(x,P2+1.0,15.44),(x,GES+.05,15.44),.05,.09,seg=4)
barra('estrutura','galv',(.05,GES+.13,15.42),(7.25,GES+.13,15.42),.08,.16,seg=12)
for a,b in((.1,3.2),(9.55,12.95)):
    for (p,q) in((a,b),(b,a)): tubo('estrutura','galv',(.2,ySO(.2)-.13,p),(3.8,ySO(3.8)-.13,q),.006,6)
# =============================== COBOGÓ: parede flutuante 3,00, peças 30×30, pilaretes e cinta ===============================
def cobogo():
    x1,x2,z,e=3.50,8.50,-1.0,.10; pil=[3.58,6.02,8.42]; yb,yt=.15,2.85
    caixa('cobogo','concretoClaro',x1,x2,0,yb,z-.06,z+.06); caixa('cobogo','concretoClaro',x1,x2,yt,3.0,z-.06,z+.06)
    for p in pil: caixa('cobogo','concretoClaro',p-.08,p+.08,yb,yt,z-.07,z+.07)
    ne=5; 
    for i in range(len(pil)-1):
        a,b=pil[i]+.08,pil[i+1]-.08; nc=round((b-a)/.30); w=(b-a)/nc; nl=9; hb=(yt-yb)/nl
        for c in range(nc):
            for l in range(nl):
                cx,cy=a+(c+.5)*w,yb+(l+.5)*hb; ex=[];inn=[]
                R=.055; hw,hh=w/2-.034,hb/2-.034
                for q,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
                    for k in range(ne):
                        an=math.pi/2*(q+k/(ne-1)); inn.append((cx+sx*(hw-R)+math.cos(an)*R,cy+sy*(hh-R)+math.sin(an)*R))
                        m=max(abs(math.cos(an)),abs(math.sin(an))); 
                        tq=k/(ne-1); g=.003
                        pts={0:((1,2*tq if tq<=.5 else 1),(1-2*(tq-.5) if tq>.5 else 1,1))}
                        # cantos do quadrado externo
                        u=(1,1); ex.append((cx+sx*(w/2-g),cy+sy*(hb/2-g)))
                n4=4*ne; v=[];fs=[]
                chf=.006
                for zz_,ring,s in((z-e/2,ex,0),(z-e/2,inn,chf),(z-e/2+chf,inn,0),(z+e/2-chf,inn,0),(z+e/2,inn,chf),(z+e/2,ex,0)):
                    for (px,py) in ring:
                        if s: d=math.hypot(px-cx,py-cy); px+= (px-cx)/d*s; py+=(py-cy)/d*s
                        v.append((px,py,zz_))
                for r in range(5):
                    for k in range(n4):
                        k2=(k+1)%n4; f=[r*n4+k,r*n4+k2,(r+1)*n4+k2,(r+1)*n4+k]
                        if len({tuple(np.round(v[i_],5)) for i_ in f})<4:
                            u=[];s_=set()
                            for i_ in f:
                                t_=tuple(np.round(v[i_],5))
                                if t_ not in s_: s_.add(t_); u.append(i_)
                            f=u
                        if len(f)>=3: fs.append(f)
                gs=[]
                for f in fs:
                    ct=np.mean([v[i_] for i_ in f],0); n_=nrm([v[i_] for i_ in f])
                    ref=(0,0,np.sign(ct[2]-z)) if abs(n_[2])>.35 else (cx-ct[0],cy-ct[1],0)
                    if abs(n_[2])<=.35 and False: pass
                    gs.append(vira(v,f,ref))
                faces('cobogo','cobogo',v,gs,'V')
        caixa('cobogo','concretoClaro',a,b,yb,yt,z-.012,z-.011,'X') if False else None
cobogo()
# =============================== MURO PRÉ-MOLDADO: mourões H a cada 1,64 + 6 placas de 0,50 ===============================
def muro(x1,z1,x2,z2,sent):
    L=math.hypot(x2-x1,z2-z1); u=((x2-x1)/L,(z2-z1)/L); nn=(-u[1],u[0]); N=round(L/1.64); w=L/N; o=(x1,z1)
    MAPA['paredes'].append(dict(a='x',x1=x1,z1=z1,x2=x2,z2=z2,t=.1,vaos=[]))
    for i in range(N):
        for k in range(6): caixal('muro','muro',o,u,nn,i*w+.05,(i+1)*w-.05,k*.485+.003,(k+1)*.485-.003,-.0175,.0175,'L')
    caixal('muro','muro',o,u,nn,0,L,-.10,2.91,-.012,.012,'V')
    for i in range(N+1): caixal('muro','muro',o,u,nn,i*w-.07,i*w+.07,-.05,2.91,-.06,.06,'L')
    caixal('muro','muro',o,u,nn,-.06,L+.06,2.91,2.97,-.09,.09,'L')
muro(-1.66,-4,-1.66,26,1); muro(8.60,-4,8.60,26,1); muro(-1.66,26.06,8.60,26.06,1)

# =============================== FIXOS DECIDIDOS ===============================
# ilha 2,80×1,30: sinterizado com laterais em cascata, pia grande e Invisacook sob a pedra
caixa('terreo','laca',2.02,4.78,.08,.905,10.03,11.27); caixa('terreo','preto',2.05,4.75,0,.08,10.10,11.20,'V')
for x in(2.94,3.86): caixa('terreo','preto',x-.0015,x+.0015,.10,.89,11.2702,11.2712,'V')
for y in(.36,.63): caixa('terreo','preto',2.04,4.76,y-.0015,y+.0015,11.2702,11.2712,'V')
pi=(2.35,3.15,10.38,10.88)                                             # cuba
for r in((1.98,pi[0],10.0,11.30),(pi[1],4.82,10.0,11.30),(pi[0],pi[1],10.0,pi[2]),(pi[0],pi[1],pi[3],11.30)): caixa('terreo','sinter',r[0],r[1],.905,.93,r[2],r[3])
for x in(1.98,4.78): caixa('terreo','sinter',x,x+.04 if x>3 else x+.04,0,.905,10.0,11.30)
caixa('terreo','inoxFosco',*pi[:2],.69,.70,*pi[2:],'V'); 
for a in((pi[0]-.004,pi[0],pi[2],pi[3]),(pi[1],pi[1]+.004,pi[2],pi[3]),(pi[0],pi[1],pi[2]-.004,pi[2]),(pi[0],pi[1],pi[3],pi[3]+.004)): caixa('terreo','inoxFosco',a[0],a[1],.69,.915,a[2],a[3],'V')
for x in(3.75,4.33):
    for z in(10.43,10.87):   # marcação discreta das 4 zonas
        for a in range(4):
            q=math.pi/2*a; barra('terreo','inox',(x+.09*math.cos(q),.9306,z+.09*math.sin(q)),(x+.12*math.cos(q),.9306,z+.12*math.sin(q)),.003,.001)
def torneira(c,x,y,z,dx,dz,hh=.36,al=.2):
    tubo(c,'inox',(x,y,z),(x,y+hh,z),.013,12); N=8; R=al/2
    pts=[(x+dx*R*(1-math.cos(math.pi*k/N)),y+hh+R*math.sin(math.pi*k/N),z+dz*R*(1-math.cos(math.pi*k/N))) for k in range(N+1)]
    for k in range(N): tubo(c,'inox',pts[k],pts[k+1],.012,10,tampas=False)
    tubo(c,'inox',pts[-1],(pts[-1][0],pts[-1][1]-.06,pts[-1][2]),.013,10); tubo(c,'inox',(x,y+.05,z),(x-dz*.07,y+.07,z+dx*.07),.006,8)
torneira('terreo',2.75,.93,11.0,0,-1,.30,.24)
# bancada NE 3,10
caixa('terreo','laca',6.66,7.225,.10,.905,8.03,11.13); caixa('terreo','preto',6.72,7.2,0,.10,8.03,11.13,'V'); caixa('terreo','sinter',6.62,7.225,.905,.93,8.0,11.15); caixa('terreo','sinter',7.205,7.225,.93,1.25,8.0,11.15)
for z in(8.8,9.57,10.35): caixa('terreo','preto',6.6592,6.6602,.12,.89,z-.0015,z+.0015,'V')
for y in(.38,.64): caixa('terreo','preto',6.6592,6.6602,y-.0015,y+.0015,8.05,10.35,'V')
# churrasqueira na faixa NE (fora da laje), bancada do gourmet na parede da cozinha
qx1,qx2,qz1,qz2=7.42,8.42,14.30,15.30
caixa('terreo','reboco',qx1,qx2,0,.92,qz1,qz2); caixa('terreo','sinterEsc',qx1-.06,qx2,.92,.95,qz1-.03,qz2+.03)
for q in((qx1,qx2,.95,1.75,qz1,qz1+.1),(qx1,qx2,.95,1.75,qz2-.1,qz2),(qx2-.1,qx2,.95,1.75,qz1+.1,qz2-.1)): caixa('terreo','tijolo',*q)
caixa('terreo','reboco',qx1,qx2,1.75,2.18,qz1,qz2)
v=[(qx1,2.18,qz1),(qx2,2.18,qz1),(qx2,2.18,qz2),(qx1,2.18,qz2),(7.78,2.95,14.60),(8.18,2.95,14.60),(8.18,2.95,15.0),(7.78,2.95,15.0)]
faces('terreo','reboco',v,[[0,4,5,1],[2,6,7,3],[3,7,4,0],[1,5,6,2],[4,7,6,5]])
caixa('terreo','preto',qx1+.02,qx2-.1,.95,1.0,qz1+.11,qz2-.11,'V')
for i in range(13): tubo('terreo','inox',(qx1+.06+i*.06,1.22,qz1+.1),(qx1+.06+i*.06,1.22,qz2-.1),.005,6)
caixa('terreo','laca',5.55,7.20,.08,.92,13.08,13.66); caixa('terreo','sinterEsc',5.52,7.22,.92,.95,13.075,13.70)
caixa('terreo','inoxFosco',5.75,6.2,.951,.953,13.2,13.55,'V'); torneira('terreo',5.97,.95,13.13,0,1,.24,.18)
caixa('terreo','preto',6.55,7.05,.95,.958,13.17,13.59,'V')
for x in(6.68,6.92):
    for z in(13.28,13.48): lathe('terreo','preto',x,.958,z,[(.045,0),(.045,.012),(.001,.014)],14)
# despensa em marcenaria corrida no lugar da parede: 3,40 x 0,60, 7 módulos, 2 gavetas resfriadas
mz1,mz2=7.05,10.45; caixa('terreo','preto',.08,.62,0,.08,mz1,mz2,'V'); caixa('terreo','porta',.077,.677,.08,2.66,mz1,mz2)
w=(mz2-mz1)/7
for i in range(1,7): caixa('terreo','preto',.6772,.6782,.09,2.65,mz1+i*w-.0015,mz1+i*w+.0015,'V')
for i in range(7):
    zz=mz1+(i+(.86 if i%2==0 else .14))*w
    if i in(4,5):
        for y0,y1 in((.10,.50),(.52,.92)): caixa('terreo','inoxFosco',.677,.684,y0,y1,mz1+i*w+.006,mz1+(i+1)*w-.006,'V'); barra('terreo','inox',(.71,y1-.05,mz1+i*w+.06),(.71,y1-.05,mz1+(i+1)*w-.06),.012)
        caixa('terreo','preto',.6772,.6782,.932,.936,mz1+i*w,mz1+(i+1)*w,'V'); barra('terreo','inox',(.70,1.1,zz),(.70,1.5,zz),.012)
    else: barra('terreo','inox',(.70,.95,zz),(.70,1.35,zz),.012)
# louças e metais
def vaso(c,x,y,z,dx,dz):
    R=lambda a,b:(x+dx*a-dz*b,z+dz*a+dx*b)
    N=22; perf=[(.13,.10,.16),(.17,.14,.22),(.205,.175,.33),(.215,.18,.385),(.20,.17,.40)]
    vv=[];fs=[]
    for (rl,rw,hh) in perf:
        for i in range(N):
            a=2*math.pi*i/N; l=.27+rl*1.25*math.cos(a); b=rw*math.sin(a); l=max(l,.01); q=R(l,b); vv.append((q[0],y+hh,q[1]))
    for k in range(len(perf)-1):
        for i in range(N): j=(i+1)%N; f=[k*N+i,(k+1)*N+i,(k+1)*N+j,k*N+j]; fs.append(f)
    fs+=[list(range((len(perf)-1)*N,len(perf)*N))[::-1],list(range(N))]
    faces(c,'louca',vv,[f if True else f for f in fs],'V',True)
    q=[R(.005,-.12),R(.012,.12)]; caixa(c,'inox',min(q[0][0],q[1][0]),max(q[0][0],q[1][0]),y+.95,y+1.12,min(q[0][1],q[1][1]),max(q[0][1],q[1][1]),'V')
def bancadaBanho(c,x1,x2,z1,z2,y,cubas,parede_,esp=True):
    caixa(c,'sinterEsc',x1,x2,y+.80,y+.86,z1,z2)
    for (cx,cz) in cubas:
        lathe(c,'louca',cx,y+.86,cz,[(.14,0),(.185,.05),(.195,.12),(.185,.12),(.165,.05),(.02,.02),(.001,.02)],26)
        d={'x-':(1,0),'x+':(-1,0),'z-':(0,1)}[parede_]; k=.235 if d[0] else .2
        torneira(c,cx-d[0]*.20,y+.86,cz-d[1]*.20,d[0],d[1],.20,.13)
    e=.012
    if esp:
        if parede_=='x-': caixa(c,'espelho',x1,x1+e,y+1.1,y+2.0,z1+.03,z2-.03,'V')
        if parede_=='x+': caixa(c,'espelho',x2-e,x2,y+1.1,y+2.0,z1+.03,z2-.03,'V')
        if parede_=='z-': caixa(c,'espelho',x1+.03,x2-.03,y+1.1,y+1.9,z1,z1+e,'V')
def ducha(c,x,y,z,dx,dz,ralo):
    tubo(c,'inox',(x,y+2.13,z),(x+dx*.36,y+2.13,z+dz*.36),.011,10); lathe(c,'inox',x+dx*.36,y+2.085,z+dz*.36,[(.001,0),(.125,0),(.125,.012),(.02,.02),(.012,.045)],28)
    for hh in(1.12,1.28): lathe_h(c,x,y+hh,z,dx,dz)
    caixa(c,'inoxFosco',ralo[0],ralo[1],y+.001,y+.004,ralo[2],ralo[3],'V')
def lathe_h(c,x,y,z,dx,dz): tubo(c,'inox',(x,y,z),(x+dx*.045,y,z+dz*.045),.028,16)
vaso('terreo',.95,0,5.575,0,1); bancadaBanho('terreo',.075,.50,6.02,6.92,0,[(.29,6.5)],'x-')
bancadaBanho('terreo',.075,.55,11.45,12.35,0,[(.31,11.9)],'x-',True); vaso('terreo',1.455,0,12.55,-1,0); ducha('terreo',.60,0,10.545,0,1,(.1,1.42,11.22,11.27))
bancadaBanho('superior',-1.425,-.95,3.10,4.35,P2,[(-1.19,3.72)],'x-'); vaso('superior',-1.425,P2,2.58,1,0); ducha('superior',-.75,P2,5.425,0,-1,(-1.42,-.06,4.55,4.60))
bancadaBanho('superior',6.80,7.225,10.95,12.75,P2,[(7.0,11.40),(7.0,12.30)],'x+'); vaso('superior',7.225,P2,9.10,-1,0); ducha('superior',6.60,P2,7.785,0,1,(5.96,7.22,8.74,8.79))
# copa: bancada com cuba, bebedouro e frigobar na parede hidráulica do banheiro
caixa('superior','laca',5.255,5.855,P2+.08,P2+.88,7.80,9.44); caixa('superior','preto',5.30,5.85,P2,P2+.08,7.80,9.44,'V'); caixa('superior','sinter',5.225,5.855,P2+.88,P2+.905,7.785,9.455)
for z in(8.35,8.90): caixa('superior','preto',5.2542,5.2552,P2+.10,P2+.86,z-.0015,z+.0015,'V')
caixa('superior','inoxFosco',5.247,5.254,P2+.10,P2+.86,8.905,9.435,'V'); lathe('superior','inoxFosco',5.55,P2+.905,8.55,[(.14,0),(.14,.002),(.13,.002),(.12,-.0),(.001,-.0)],24); torneira('superior',5.76,P2+.905,8.55,-1,0,.24,.16)
caixa('superior','laca',5.50,5.855,P2+1.45,P2+2.15,7.80,9.44)
# climatização e exaustão: evaporadoras hi-wall e ventilador destratificador (IT109–IT111)
def hiwall(c,x,y,z,ex,dx,dz,w=.82):
    a=[x-(w/2 if ex=='x' else 0),x+(w/2 if ex=='x' else dx*.2)]; b=[z-(w/2 if ex=='z' else 0),z+(w/2 if ex=='z' else dz*.2)]
    if ex=='x': b=[z,z+dz*.2]
    else: a=[x,x+dx*.2]
    caixa(c,'plastico',*a,y,y+.29,*b,'V'); 
    if ex=='x': caixa(c,'preto',a[0]+.03,a[1]-.03,y+.02,y+.05,z+dz*.201,z+dz*.203,'V')
    else: caixa(c,'preto',x+dx*.201,x+dx*.203,y+.02,y+.05,b[0]+.03,b[1]-.03,'V')
hiwall('superior',5.9,3.62,7.695,'x',0,-1,1.0); hiwall('superior',1.9,P2+2.2,9.545,'x',0,1); hiwall('superior',1.25,P2+2.2,3.545,'x',0,1)
fx,fz,fy=5.75,4.6,4.75; tubo('forro','inoxFosco',(fx,fy,fz),(fx,wood(fx),fz),.014,10); lathe('forro','inoxFosco',fx,fy-.12,fz,[(.001,0),(.10,.01),(.12,.06),(.10,.12),(.02,.15)],24)
for k in range(3):
    a=k*2*math.pi/3+.3; d=(math.cos(a),math.sin(a)); s=(-d[1],d[0]); q=lambda r,w,y:(fx+d[0]*r+s[0]*w,fy-.05+y,fz+d[1]*r+s[1]*w)
    vv=[q(.10,-.05,.0),q(.72,-.07,-.0),q(.72,.05,.02),q(.10,.05,.02)]; faces('forro','porta',vv+[(p[0],p[1]-.012,p[2]) for p in vv],[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],'V')
# área técnica aberta: gradil, escada marinheiro, bomba de calor, boiler 400 L, motor da exaustão
for i in range(12): tubo('superior','galv',(7.42+i*.088,P2,9.0),(7.42+i*.088,P2+1.98,9.0),.007,6)
for y in(P2+.05,P2+1.0,P2+1.98): barra('superior','galv',(7.38,y,9.0),(8.38,y,9.0),.04,.03)
for x in(8.0,8.36): tubo('terreo','galv',(x,.0,8.76),(x,P2+1.0,8.76),.019,10,seg=4)
for i in range(10): tubo('terreo','galv',(8.0,.3+i*.3,8.76),(8.36,.3+i*.3,8.76),.012,8)
caixa('superior','plastico',7.45,8.32,P2+.06,P2+.86,11.95,12.75,'V'); lathe('superior','inoxFosco',7.95,P2+.02,10.55,[(.30,0),(.30,1.45),(.26,1.58),(.001,1.64)],30)
tubo('superior','galv',(7.55,P2+2.0,9.4),(7.55,P2+2.0,11.2),.125,18)
caixa('superior','plastico',7.38,7.70,4.0,4.65,6.4,7.25,'V'); lathe_x=None                                   # condensadora no alto da luz 2
tubo('superior','preto',(7.70,4.33,6.75),(7.706,4.33,6.75),.25,28)
for y in(3.98,): 
    for z in(6.5,7.15): barra('superior','galv',(7.375,y,z),(7.75,y,z),.03)
for x in(7.62,7.84,8.06): tubo('terreo','inoxFosco',(x,2.1,4.98),(x,2.1,8.6),.003,6)
caixa('terreo','laca',7.86,8.37,.08,.86,10.5,11.3); caixa('terreo','sinter',7.84,8.38,.86,.89,10.48,11.32)
# quintal: cisterna de chuva 5.000 L, reserva potável 3.000 L e pressurizador
for (z,d,hh,m) in((14.75,.42,1.75,'polietileno'),(16.9,.42,1.62,'polietileno')):
    for dz in((-.62,.62) if z<16 else (-.45,.45)):
        lathe('lote',m,-1.05,-.05,z+dz,[(d,0),(d,.3),(d-.015,.32),(d-.015,.36),(d,.38),(d,.8),(d-.015,.82),(d-.015,.86),(d,.88),(d,hh-.2),(d*.6,hh-.04),(.16,hh),(.16,hh+.05),(.001,hh+.06)],30)
caixa('lote','plastico',-1.35,-.95,-.05,.42,18.1,18.5,'V')
# =============================== LOTE E ENTORNO ===============================
G='lote'
plano(G,'pisoGaragem',-1.72,3.35,-4.0,-.075,-.02)                                       # rampa de acesso
plano(G,'pedraExt',3.35,8.66,-.94,-.075,-.02)                                           # caminho entre o cobogó e o janelão
plano(G,'terra',3.6,8.66,-1.62,-1.06,-.03); plano(G,'gramaChao',3.45,8.66,-4.0,-1.62,-.04); caixa(G,'concretoClaro',3.35,3.45,-.1,-.01,-4,-1.0); caixa(G,'concretoClaro',3.45,8.66,-.1,-.01,-1.68,-1.62)
plano(G,'pedraExt',-1.72,-.075,5.575,15.6,-.02); plano(G,'brita',7.375,8.66,.875,9.0,-.03); plano(G,'brita',7.375,8.66,13.075,15.6,-.03)
plano(G,'brita',-1.72,-.35,15.6,18.8,-.03); plano(G,'gramaChao',-.35,8.66,15.6,18.8,-.04); plano(G,'gramaChao',-1.72,8.66,18.8,26,-.04); caixa(G,'concretoClaro',-.35,8.66,-.1,-.01,15.6,15.68)
plano(G,'brita',7.375,8.66,-.94,.725,-.025)
for i in range(6): z=1.25+i*.6; caixa(G,'concretoClaro',7.62,8.10,-.04,.01,z,z+.42)
for i in range(5): z=5.3+i*.7; caixa(G,'concretoClaro',7.62,8.10,-.04,.01,z,z+.45)
caixa(G,'concretoClaro',-30,40,-.18,-.0,-4.18,-4.0)                                     # guia
caixa(G,'asfalto',-60,70,-.2,-.12,-11.2,-4.18,sem='b'); caixa(G,'concretoClaro',-30,40,-.18,0,-11.38,-11.2)
plano(G,'asfalto',-6.6,-1.66,-4.0,128,-.06)                                             # viela SO
MAPA['luzes']=LUZES
# campo gramado ao redor (com recorte do lote, rua e viela)
for r in((-128,-6.6,-4,128),(8.60,128,-4,128),(-1.66,8.7,26.15,128),(-128,128,-128,-11.38),(-128,-60,-11.38,-4),(70,128,-11.38,-4)): plano(G,'gramaLonge',r[0],r[1],r[2],r[3],-.05)

V=[];F=[];n=120
for i in range(n):
    a=2*math.pi*i/n
    for r,k in((92,0),(104,.55),(125,1),(150,.8)):
        hh=(7+4*math.sin(a*3+1)+2.5*math.sin(a*7)+1.5*math.sin(a*17+2)+1.0*math.sin(a*41))*k; V.append((3.5+r*math.cos(a),hh-.3,8+r*math.sin(a)))
for i in range(n):
    for k in range(3): F.append([i*4+k,i*4+k+1,((i+1)%n)*4+k+1,((i+1)%n)*4+k])
F=[vira(V,f,(0,1,0)) for f in F]; faces('lote','mata',V,F,'V',True)
# =============================== VEGETAÇÃO ===============================
rd=random.Random(5)
def folha(V,F,p,d,up,L,W):
    d=np.array(d,float); d/=np.linalg.norm(d)+1e-9; s=np.cross(d,up); s/=np.linalg.norm(s)+1e-9; nn=np.cross(s,d); o=len(V); p=np.array(p,float)
    V+=[p,p+d*L*.45+s*W/2+nn*W*.12,p+d*L-nn*L*.12,p+d*L*.45-s*W/2+nn*W*.12]; F+=[[o,o+1,o+2],[o,o+2,o+3]]
def rv(): 
    while True:
        v=np.array([rd.uniform(-1,1) for _ in range(3)]); l=np.linalg.norm(v)
        if .1<l<1: return v/l
VEG={}
def arvore(nome,seed,H_,R,nf,Lf):
    global rd; rd=random.Random(seed); V=[];F=[]; TR=[]
    def galho(p,d,L,r,nv):
        q=p+d*L; TR.append((p,q,r,r*.68))
        if nv==0: pontas.append((q,d)); return
        for k in range(rd.choice((2,3,3))):
            nd=d+rv()*.75; nd[1]=abs(nd[1])*.7+.12; nd/=np.linalg.norm(nd); galho(q,nd,L*rd.uniform(.62,.82),r*.62,nv-1)
    pontas=[]; galho(np.array([0,0,0.]),np.array([rd.uniform(-.06,.06),1,rd.uniform(-.06,.06)]),H_*.36,H_*.0125,4)
    for i in range(nf):
        q,d=pontas[rd.randrange(len(pontas))]; o=rv()*R*rd.uniform(.05,1)**.6; o[1]*=.65; p=q+o; dd=rv(); dd[1]-=.35; folha(V,F,p,dd,(0,1,0),Lf*rd.uniform(.7,1.25),Lf*rd.uniform(.38,.55))
    VEG[nome]=dict(v=np.array(V),f=F,tr=TR)
arvore('arv1',3,6.2,1.0,9000,.15); arvore('arv2',11,5.4,.9,8000,.14); arvore('longe',21,8.5,1.75,5200,.30)
def moita(nome,seed,n,rx,ry,Lf,W=.5,arq=False):
    global rd; rd=random.Random(seed); V=[];F=[]
    for i in range(n):
        if arq:   # capim/agapanto: lâminas arqueadas em 3 segmentos
            a=rd.uniform(0,6.283); inc=rd.uniform(.25,1.1); L=Lf*rd.uniform(.6,1.1); w=W*rd.uniform(.7,1.2); b=np.array([math.cos(a),0,math.sin(a)]); s=np.array([-b[2],0,b[0]]); p=b*rd.uniform(0,.05); o=len(V)
            for k in range(4):
                t=k/3; q=p+b*L*t*math.sin(inc)*(.5+.6*t)+np.array([0,1,0])*L*(t*math.cos(inc*.5)-t*t*.42*inc); ww=w*(1-t)**.7*.5+.0005; V+=[q-s*ww,q+s*ww]
            for k in range(3): F+=[[o+2*k,o+2*k+1,o+2*k+3],[o+2*k,o+2*k+3,o+2*k+2]]
        else:
            u=rv(); u[1]=abs(u[1]); p=u*np.array([rx,ry,rx])*rd.uniform(.55,1); dd=u+rv()*.6; folha(V,F,p,dd,(0,1,0),Lf*rd.uniform(.7,1.2),Lf*W)
    VEG[nome]=dict(v=np.array(V),f=F,tr=[])
moita('buxo',31,900,.36,.62,.075); moita('capim',32,170,0,0,.75,.016,True); moita('forra',33,260,.30,.20,.10,.6)
INST=[]   # (nome,x,y,z,rot,esc)
rd=random.Random(77)
INST+=[('arv1',7.2,-.04,24.4,0.4,.92),('arv2',-.3,-.04,24.6,2.1,.95)]
x=3.85
while x<8.35: INST.append(('capim' if rd.random()<.55 else 'forra',x,-.03,-1.34+rd.uniform(-.08,.08),rd.uniform(0,6.28),rd.uniform(.8,1.15))); x+=rd.uniform(.20,.30)
for i in range(9): INST.append(('buxo',.2+i*.92,-.04,25.55,rd.uniform(0,6),rd.uniform(1.0,1.25)))
for z in(1.05,1.6,3.0,4.4,4.65): INST.append(('forra',7.55 if z<2 else 8.3,-.03,z,rd.uniform(0,6),rd.uniform(.8,1.1)))
LONGE=[]
for i in range(330):
    a=rd.uniform(0,6.283); r=rd.uniform(26,60) if i<90 else rd.uniform(60,92); x,z=3.5+r*math.cos(a),8+r*math.sin(a)
    if (-15<z<-3 and True) or (-8.5<x<-.5 and z<50 and z>-4) or (-4<x<11 and -4<z<32): continue
    if z<-3 and z>-48 and abs(x-3.5)<20: continue
    if z>25 and z<44 and abs(x-3.5)<12: continue
    LONGE.append(('longe',x,-.05,z,rd.uniform(0,6.28),rd.uniform(.7,1.25)))
# parede verde do jardim de inverno (12 m²) — folhas de verdade, malha única com luz própria
V=[];F=[]; rd=random.Random(9)
caixa('muro','terra',8.46,8.53,.10,2.88,.92,4.80,'V')
for i in range(6400):
    y=rd.uniform(.08,2.95); z=rd.uniform(.9,4.82); prof=.05+.15*(.5+.5*math.sin(z*3.1+1.3*math.sin(y*2.3))*math.cos(y*2.6+z))
    big=(math.sin(z*2.2+y*1.7)>.35); d=np.array([-1.0,-.55,0])+rv()*.75; folha(V,F,(8.48-prof*rd.uniform(.2,1),y,z),d,(0,1,0),rd.uniform(.11,.19) if big else rd.uniform(.06,.11),rd.uniform(.05,.085) if big else rd.uniform(.028,.05))
PV=dict(v=np.array(V),f=F)
# lâminas de grama: base (instâncias geradas no Blender e no navegador com a mesma regra)
GRAMA=[(3.47,8.5,-3.98,-1.7),(-.33,8.5,15.72,18.8),(-1.55,8.5,18.8,25.95)]
if __name__=='__main__':
    nt=sum(len(f)-2 for b in M.values() for f in b['f']); print('baldes',len(M),'tri',nt,'verts',sum(len(b['v']) for b in M.values()))
    for k,b in sorted(M.items()): print(k,len(b['f']))
