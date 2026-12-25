# Mobília da casa (camada 'moveis', ligada e desligada no 3D). Metros, mesmos eixos de casa.py.
# Tudo vai para casa.MV, separado de casa.M: a luz da casa vazia não muda quando os móveis aparecem.
import math, numpy as np, random
import casa as K
P2=K.P2; _M=K.M; K.M=K.MV={}; _box=K.BOX; K.BOX=[]; PEG=[]       # PEG: contorno dos móveis em planta (andar,x1,x2,z1,z2,nome)
C='moveis'; cx=lambda m,*a:K.caixa(C,m,*a,modo='V')
def pega(a,x1,x2,z1,z2,n=''): PEG.append((a,min(x1,x2),max(x1,x2),min(z1,z2),max(z1,z2),n))
def fofo(m,x1,x2,y1,y2,z1,z2,r=.05,n=4):
    """caixa de cantos arredondados (estofado)"""
    x1,x2=sorted((x1,x2)); z1,z2=sorted((z1,z2)); r=min(r,(x2-x1)/2.01,(y2-y1)/2.01,(z2-z1)/2.01); c=np.array([(x1+x2)/2,(y1+y2)/2,(z1+z2)/2]); h=np.array([x2-x1,y2-y1,z2-z1])/2-r
    A=2*n+2; B=4*(n+1); v=[]; f=[]
    for i in range(A):
        ph=-math.pi/2+math.pi*(i if i<=n else i-1)/(2*n) if False else (-math.pi/2+math.pi/2*(i/n) if i<=n else math.pi/2*((i-n-1)/n)); sy=-1 if i<=n else 1
        for q in range(4):
            for k in range(n+1):
                a=math.pi/2*(q+k/n); sx=1 if q in(0,3) else -1; sz=1 if q in(0,1) else -1
                v.append(tuple(c+np.array([sx*h[0],sy*h[1],sz*h[2]])+r*np.array([math.cos(ph)*math.cos(a),math.sin(ph),math.cos(ph)*math.sin(a)])))
    for i in range(A-1):
        for j in range(B): j2=(j+1)%B; f.append([i*B+j,(i+1)*B+j,(i+1)*B+j2,i*B+j2])
    f.append(list(range(B))); f.append(list(range((A-1)*B,A*B))[::-1])
    ok=[]
    for q in f:
        u=[]; [u.append(i) for i in q if not any(np.allclose(v[i],v[j],atol=1e-6) for j in u)]
        if len(u)>=3: ok.append(u)
    f2=[K.vira(v,q,np.mean([v[i] for i in q],0)-c) for q in ok]; K.faces(C,m,v,f2,'V',True)
cil=lambda m,x,z,y1,y2,r,n=16,r2=None: K.tubo(C,m,(x,y1,z),(x,y2,z),r,n,r2=r2)
def pes(m,x1,x2,z1,z2,y,h,e=.035,r=.02):
    for x in(x1+e,x2-e):
        for z in(z1+e,z2-e): cil(m,x,z,y,y+h,r,8)
def mesa(m,x1,x2,z1,z2,y=0,h=.75,e=.035,mp='preto',n='mesa'): cx(m,x1,x2,y+h-e,y+h,z1,z2); pes(mp,x1,x2,z1,z2,y,h-e,.07); pega('s' if y else 't',x1,x2,z1,z2,n)
def gira(x,z,a): c,s=math.cos(a),math.sin(a); return lambda u,w:(x+u*c+w*s,z-u*s+w*c)
def cadeira(x,z,a,y=0,m='tecido',mp='preto'):
    """a=0: encosto em +z"""
    G=gira(x,z,a); P=lambda u,h,w:(G(u,w)[0],y+h,G(u,w)[1]); K.barra(C,m,P(0,.455,-.22),P(0,.455,.22),.45,.05)
    K.barra(C,m,P(0,.60,.215),P(0,.84,.255),.42,.035)
    for u in(-.19,.19):
        for w in(-.19,.19): K.tubo(C,mp,P(u,0,w*1.12),P(u,.44,w),.012,8)
        K.tubo(C,mp,P(u,.44,.20),P(u,.80,.262),.012,8)
    pega('s' if y else 't',x-.23,x+.23,z-.23,z+.23,'cad')
def banqueta(x,z,y=0):
    cil('tecido',x,z,y+.63,y+.69,.185,22); cil('preto',x,z,y,y+.015,.19,22); cil('preto',x,z,y+.01,y+.63,.022,10); K.lathe(C,'preto',x,y+.24,z,[(.14,0),(.152,0),(.152,.014),(.14,.014),(.14,0)],22); pega('t',x-.18,x+.18,z-.18,z+.18,'banq')
def sofa(x1,x2,z1,z2,cost,m='tecido',n=3):
    ax=cost[0]; s=1 if cost[1]=='+' else -1; cx('preto',x1+.06,x2-.06,.02,.08,z1+.06,z2-.06); fofo(m,x1,x2,.08,.30,z1,z2,.03)
    if ax=='z':
        zb=z2 if s>0 else z1; fofo(m,x1,x2,.26,.78,zb,zb-s*.20,.06); [fofo(m,a,b,.26,.60,z1,z2,.06) for a,b in((x1,x1+.16),(x2-.16,x2))]; L=(x2-x1-.32)/n
        for i in range(n): a=x1+.16+i*L; fofo(m,a+.004,a+L-.004,.29,.45,zb-s*.20,zb-s*(z2-z1)+s*.01,.05); fofo('almofada' if i%2 else m,a+.03,a+L-.03,.44,.80,zb-s*.20,zb-s*.36,.07)
    else:
        xb=x2 if s>0 else x1; fofo(m,xb,xb-s*.20,.26,.78,z1,z2,.06); [fofo(m,x1,x2,.26,.60,a,b,.06) for a,b in((z1,z1+.16),(z2-.16,z2))]; L=(z2-z1-.32)/n
        for i in range(n): a=z1+.16+i*L; fofo(m,xb-s*.20,xb-s*(x2-x1)+s*.01,.29,.45,a+.004,a+L-.004,.05); fofo('almofada' if i%2 else m,xb-s*.20,xb-s*.36,.44,.80,a+.03,a+L-.03,.07)
    pega('t',x1,x2,z1,z2,'sofá')
def poltrona(x,z,a,y=0,m='couro'):
    G=gira(x,z,a); P=lambda u,h,w:(G(u,w)[0],y+h,G(u,w)[1])
    K.barra(C,m,P(0,.36,-.34),P(0,.36,.30),.60,.16); K.barra(C,m,P(0,.38,.28),P(0,.88,.42),.60,.13)
    for u in(-.34,.34): K.barra(C,'madeiraMov',P(u,.56,-.34),P(u,.56,.36),.05,.03); [K.tubo(C,'madeiraMov',P(u,0,w),P(u,.55,w*.95),.016,8) for w in(-.32,.32)]
    pega('s' if y else 't',x-.38,x+.38,z-.38,z+.40,'poltr.')
def tapete(m,x1,x2,z1,z2,y=0): cx(m,x1,x2,y+.006,y+.018,z1,z2)
def cama(x1,x2,z1,z2,cab,nome):
    y=P2; s=1 if cab[1]=='+' else -1; ax=cab[0]; fofo('madeiraMov',x1,x2,y+.10,y+.28,z1,z2,.02); cx('preto',x1+.1,x2-.1,y,y+.10,z1+.1,z2-.1); fofo('linho',x1+.02,x2-.02,y+.27,y+.52,z1+.02,z2-.02,.06)
    if ax=='x':
        xb=x2 if s>0 else x1; fofo('tecido',xb,xb+s*.07,y+.05,y+1.12,z1-.06,z2+.06,.03); L=x2-x1; fofo('manta',xb-s*L*.40,xb-s*(L+.02),y+.36,y+.56,z1-.02,z2+.02,.05); w=(z2-z1)/2
        for i in(0,1): fofo('linho',xb-s*.08,xb-s*.46,y+.50,y+.66,z1+i*w+.05,z1+(i+1)*w-.05,.07)
    else:
        zb=z2 if s>0 else z1; fofo('tecido',x1-.06,x2+.06,y+.05,y+1.12,zb,zb+s*.07,.03); L=z2-z1; fofo('manta',x1-.02,x2+.02,y+.36,y+.56,zb-s*L*.40,zb-s*(L+.02),.05); q=2 if x2-x1>1.3 else 1; w=(x2-x1)/q
        for i in range(q): fofo('linho',x1+i*w+.05,x1+(i+1)*w-.05,y+.50,y+.66,zb-s*.08,zb-s*.46,.07)
    pega('s',x1,x2,z1,z2,nome)
def criado(x1,x2,z1,z2,luz=True):
    y=P2; cx('madeiraMov',x1,x2,y+.12,y+.48,z1,z2); pes('preto',x1,x2,z1,z2,y,.12); x,z=(x1+x2)/2,(z1+z2)/2; pega('s',x1,x2,z1,z2)
    if luz: cil('preto',x,z,y+.48,y+.50,.07); cil('preto',x,z,y+.49,y+.72,.008,8); cil('linho',x,z,y+.68,y+.86,.11,20,.08)
def armario(x1,x2,z1,z2,y,h,face,n,m='madeiraMov'):
    cx('preto',x1,x2,y,y+.08,z1,z2); cx(m,x1,x2,y+.08,y+h,z1,z2); ax,s=face[0],1 if face[1]=='+' else -1
    for i in range(1,n):
        if ax=='z': x=x1+(x2-x1)*i/n; zf=z2 if s>0 else z1; cx('preto',x-.0015,x+.0015,y+.1,y+h-.02,zf-s*.001,zf+s*.0012)
        else: z=z1+(z2-z1)*i/n; xf=x2 if s>0 else x1; cx('preto',xf-s*.001,xf+s*.0012,y+.1,y+h-.02,z-.0015,z+.0015)
    pega('s' if y>1 else 't',x1,x2,z1,z2,'armário')
def livros(x1,x2,z1,z2,y,ax,sem=1,ch=.8):
    r=random.Random(sem); p=x1 if ax=='x' else z1; f=x2 if ax=='x' else z2
    while p<f-.03:
        w=r.uniform(.018,.045); h=r.uniform(.17,.25)
        if r.random()<ch:
            m=r.choice(('livro1','livro2','livro3','linho','almofada'))
            cx(m,p,p+w-.002,y,y+h,z1,z2) if ax=='x' else cx(m,x1,x2,y,y+h,p,p+w-.002)
        p+=w
def estante(x1,x2,z1,z2,y,h,ax,n=5,sem=1):
    for q in((x1,x1+.025) if ax=='x' else (z1,z1+.025),(x2-.025,x2) if ax=='x' else (z2-.025,z2)): cx('preto',*((q[0],q[1],y,y+h,z1,z2) if ax=='x' else (x1,x2,y,y+h,q[0],q[1])))
    for i in range(n+1):
        yy=y+.06+i*(h-.08)/n; cx('madeiraMov',x1,x2,yy,yy+.025,z1,z2)
        if i<n: livros(*((x1+.05,x2-.05-(.3 if i%2 else 0),z1+.04,z2-.04) if ax=='x' else (x1+.04,x2-.04,z1+.05,z2-.05-(.3 if i%2 else 0))),yy+.025,ax,sem+i)
    pega('s' if y>1 else 't',x1,x2,z1,z2,'estante')
def planta(x,z,y,h,sem=1,vaso=.17):
    K.lathe(C,'ceramica',x,y,z,[(.001,0),(vaso*.72,0),(vaso,.32),(vaso*.9,.33),(vaso*.88,.28),(.001,.28)],20); r=random.Random(sem); V=[];F=[]; old=K.rd if hasattr(K,'rd') else None
    for i in range(int(90*h)):
        a=r.uniform(0,6.283); e=r.uniform(.25,1.35); b=np.array([x,y+.28+r.uniform(0,.35)*h,z]); d=np.array([math.cos(a)*math.cos(e),math.sin(e),math.sin(a)*math.cos(e)]); L=h*r.uniform(.35,.75); p=b+d*L*.55
        dd=d+np.array([0,-.55,0]); K.folha(V,F,p,dd,np.array([0,1.,0]),L*.55,L*.17); K.tubo(C,'folhaMov',b,p,.004,4)
    V=[tuple(v) for v in V]; K.faces(C,'folhaMov',V,F,'V'); K.faces(C,'folhaMov',V,[f[::-1] for f in F],'V'); pega('s' if y>1 else 't',x-vaso,x+vaso,z-vaso,z+vaso)
def quadro(x1,x2,y1,y2,z1,z2,m): cx('preto',x1,x2,y1,y2,z1,z2); dx,dz=x2-x1,z2-z1; e=.025; cx(m,x1+(e if dx>.05 else -.002),x2-(e if dx>.05 else -.002),y1+e,y2-e,z1+(e if dz>.05 else -.002),z2-(e if dz>.05 else -.002))
# ================= TÉRREO =================
def carro(x,z):
    """hatch genérico, 4,00 x 1,72 (só para dar escala)"""
    pr=[(-2.0,.32),(-2.0,.62),(-1.92,.72),(-1.15,.86),(-.55,1.36),(.95,1.42),(1.62,1.02),(1.96,.92),(2.0,.40),(1.9,.28),(-1.9,.26)]; w=.86
    def fatia(m,P,wa,inc=0):
        n=len(P); v=[(x+s*(wa-inc*max(0,(y-.88)/.5)),y,z+q) for s in(-1,1) for q,y in P]; ce=np.mean(v,0)
        K.faces(C,m,v,[K.vira(v,f,np.mean([v[i] for i in f],0)-ce) for f in [list(range(n)),list(range(n,2*n))]+[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]],'V')
    fatia('carro',pr,w,.10); fatia('preto',[(-1.02,.90),(-.52,1.31),(.92,1.36),(1.45,1.0)],w+.004,.10)
    fatia('preto',[(-1.12,.885),(-.58,1.335),(-.56,1.325),(-1.08,.875)],w-.09); fatia('preto',[(1.0,1.385),(1.58,1.03),(1.55,1.01),(.97,1.36)],w-.09)
    for q in(-1.25,1.22):
        for s in(-1,1): K.tubo(C,'preto',(x+s*(w-.17),.32,z+q),(x+s*(w+.012),.32,z+q),.32,24); K.tubo(C,'inoxFosco',(x+s*(w+.010),.32,z+q),(x+s*(w+.018),.32,z+q),.19,20)
    for s in(-1,1): fofo('linho',x+s*.80,x+s*.50,.58,.70,z-2.01,z-1.90,.03); fofo('livro1',x+s*.82,x+s*.55,.74,.88,z+1.9,z+2.0,.03)
    pega('t',x-w,x+w,z-2,z+2,'carro 4,00')
carro(.75,2.95)
tapete('tapete',4.15,6.75,4.05,6.0); sofa(3.66,4.56,3.75,6.15,'x-'); mesa('madeiraMov',5.05,5.65,4.55,5.55,0,.34,n='centro')      # estar no vão, de costas para a garagem
cx('laca',6.86,7.215,.52,.92,6.1,7.55); pega('t',6.86,7.215,6.1,7.55,'rack')
poltrona(6.35,3.75,math.pi*.88)
mesa('madeiraMov',4.35,6.25,8.02,8.92,0,.75,n='jantar 1,90')
for x in(4.75,5.3,5.85): cadeira(x,7.83,math.pi); cadeira(x,9.12,0)
for x in(3.05,3.74,4.43): banqueta(x,9.72)
planta(4.75,.50,0,1.05,3); planta(5.55,.62,0,.8,8)                                    # sob a escada
cx('inoxFosco',6.50,7.215,.02,1.79,12.14,12.94); cx('preto',6.496,6.5,.06,1.77,12.536,12.544); pega('t',6.5,7.215,12.14,12.94,'gelad.')
for z in(12.50,12.58): cx('preto',6.46,6.475,.7,1.45,z-.01,z+.01)
cx('inoxFosco',6.74,7.18,.93,1.27,9.0,9.6); cx('preto',6.734,6.74,.98,1.22,9.05,9.48); cx('preto',6.80,7.18,.93,1.22,9.75,10.25); fofo('almofada',6.86,7.10,.93,1.30,10.52,10.74,.04)
for i in range(3): K.lathe(C,'ceramica',4.55+i*.11,.93,10.18,[(.001,0),(.035,0),(.045,.10-.02*i),(.04,.10-.02*i),(.03,.02),(.001,.02)],16)
K.lathe(C,'ceramica',5.3,.75,8.47,[(.001,0),(.07,0),(.17,.07),(.16,.075),(.06,.015),(.001,.015)],24)
cx('linho',7.55,8.16,.02,.85,12.30,12.90); K.tubo(C,'preto',(7.86,.45,12.29),(7.86,.45,12.31),.19,26); pega('t',7.55,8.16,12.30,12.90,'lava e seca')
mesa('madeiraMov',2.05,4.25,13.95,14.85,0,.75,n='mesa 2,20')
for x in(2.5,3.15,3.8): cadeira(x,13.72,math.pi); cadeira(x,15.08,0)
# ================= SUPERIOR =================
mesa('madeiraMov',-1.36,.24,.12,.72,P2,.74,n='escrivaninha'); cadeira(-.56,.98,0,P2,'couro'); cx('preto',-.85,-.27,P2+.80,P2+1.14,.24,.26); cil('preto',-.56,.27,P2+.74,P2+.82,.015,8); cx('preto',-.70,-.42,P2+.74,P2+.748,.20,.34)
cil('preto',-1.2,.30,P2+.74,P2+.75,.06); cil('preto',-1.2,.30,P2+.74,P2+1.10,.006,6); cil('linho',-1.2,.32,P2+1.06,P2+1.16,.07,16,.05)
estante(1.70,3.40,3.17,3.45,P2,2.05,'x',5,11)                                             # encostada na parede do quarto
tapete('tapete2',4.35,6.15,1.35,3.15,P2); poltrona(5.75,2.75,.5,P2); poltrona(4.55,2.75,-.5,P2); cil('madeiraMov',5.15,2.35,P2+.40,P2+.43,.22,24); cil('preto',5.15,2.35,P2,P2+.40,.02,8); pega('s',4.93,5.37,2.13,2.57)
cil('preto',6.95,3.2,P2,P2+.02,.14); cil('preto',6.95,3.2,P2,P2+1.55,.01,8); cil('linho',6.95,3.2,P2+1.42,P2+1.66,.17,22,.12)
cama(.48,1.86,7.35,9.35,'z+','cama 1,38'); criado(1.94,2.38,8.98,9.40); criado(.085,.42,8.98,9.40,False)
armario(.10,1.60,3.60,4.18,P2,2.45,'z+',3,'laca'); mesa('madeiraMov',1.95,2.42,5.15,6.45,P2,.74,n='estudo'); cadeira(1.70,5.80,-math.pi/2,P2); tapete('tapete2',.35,1.95,5.7,7.1,P2)
cama(2.42,4.40,10.72,12.30,'x+','cama 1,58'); criado(3.98,4.42,10.22,10.62); criado(3.98,4.42,12.40,12.80); tapete('tapete',1.55,3.9,10.2,12.8,P2)
armario(4.57,5.13,10.62,12.95,P2,2.42,'x+',5); pega('s',4.57,5.13,10.62,12.95)
sofa_=dict(); poltrona(5.55,14.55,math.pi*.75,P2,'tecido'); poltrona(6.45,14.45,-math.pi*.8,P2,'tecido'); mesa('madeiraMov',.55,1.95,14.75,15.30,P2,.74,n='mesa'); cadeira(1.25,14.45,math.pi,P2)
planta(.40,13.45,P2,1.1,5); planta(6.95,15.15,P2,1.0,6)
quadro(2.549,2.565,P2+1.15,P2+1.85,5.6,6.5,'tapete2'); quadro(1.2,2.3,P2+1.25,P2+1.95,9.548,9.565,'livro2')
K.M=_M; K.BOX=_box
MATS={'tecido':('9C9A92',None,(1,1),.95,0,0),'almofada':('B0713A',None,(1,1),.95,0,0),'couro':('7A5236',None,(1,1),.55,0,0),'linho':('E9E4DA',None,(1,1),.95,0,0),'manta':('5F6F73',None,(1,1),.95,0,0),'madeiraMov':('A87B4F',None,(1,1),.5,0,0),
 'tapete':('CFC7B8',None,(1,1),1,0,0),'tapete2':('8A8F88',None,(1,1),1,0,0),'livro1':('8C3F2E',None,(1,1),.8,0,0),'livro2':('2F4A54',None,(1,1),.8,0,0),'livro3':('C9A24B',None,(1,1),.8,0,0),'ceramica':('DAD3C6',None,(1,1),.5,0,0),'carro':('5C6A73',None,(1,1),.3,.4,0),'folhaMov':('4E7030',None,(1,1),.5,0,0)}
