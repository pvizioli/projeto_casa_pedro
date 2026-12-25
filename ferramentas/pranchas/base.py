# Partes comuns das folhas: carimbo, vistas em cache, plantas, ambientes e quadros. Todas as medidas vêm de casa.py.
import sys, os, math, pickle, hashlib
sys.path.insert(0,os.path.dirname(__file__)); sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..','render'))
import linhas, casa, moveis, papel
from papel import Folha, Vista, larg, fm, W, H
P2,FC,GB,GES,AL=casa.P2,casa.FC,casa.GB,casa.GES,casa.AL; ySO,yNE,wood,topo=casa.ySO,casa.yNE,casa.wood,casa.topo
f2=lambda v,n=2:f'{v:.{n}f}'.replace('.',',')
REV,DATA='R02','25/12/2026'
CACHE=os.environ.get('CACHE','/home/claude/render/cache'); os.makedirs(CACHE,exist_ok=True)
_h=hashlib.md5(b''.join(open(os.path.join(os.path.dirname(__file__),q),'rb').read() for q in('linhas.py','../render/casa.py','../render/moveis.py'))).hexdigest()[:10]
def vista(nome,*a,**k):   # com args vazios, só lê o cache
    f=f'{CACHE}/{nome}-{_h}.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    r=linhas.projeta(*a,**k); pickle.dump(r,open(f,'wb')); return r
FOLHAS=[]; TOTAL=[0]
LOCAL=[' · '+os.environ['LOCAL_OBRA'] if os.environ.get('LOCAL_OBRA') else '']      # nome do condomínio só no caderno entregue; o site é público
def folha(cod,titulo,conteudo,escala):
    F=Folha(cod,titulo,conteudo,escala); F.re(20,8,412,586,'L',.5); F.re(21.4,9.4,410.6,584.6,'D',.1)
    F.tx(28,18.5,'RESIDÊNCIA Q22 · L8 — ESTUDO PRELIMINAR',3,'D',f='mm'); F.tx(28,27.5,titulo.upper(),7.4,'T',f='ab'); F.tx(404,26.5,cod.replace('-','·'),11,'D','e',f='ab'); FOLHAS.append(F); return F
def carimbo(F,aberto=None):
    y0,y1=557,584.6; F.re(21.4,y0,410.6,y1,None,0,'F'); F.ln(21.4,y0,410.6,y0,'L',.35); X=[21.4,121,236,281,331,371,410.6]
    for x in X[1:-1]: F.ln(x,y0,x,y1,'D',.13)
    def cel(i,l,*v,fs=3.0):
        F.tx(X[i]+2.5,y0+5,l,1.9,'D')
        for k,t in enumerate(v):
            q=fs if k==0 else 2.3
            while larg(t,q,'mb' if k==0 else 'm')>X[i+1]-X[i]-4.5: q-=.05
            F.tx(X[i]+2.5,y0+11+k*4.4,t,q,'T',f='mb' if k==0 else 'm')
    cel(0,'PROJETO','RESIDÊNCIA UNIFAMILIAR','Quadra 22 · Lote 8'+LOCAL[0],'Proprietário: a preencher no projeto legal'); cel(1,'CONTEÚDO',F.conteudo.upper(),'Desenho gerado a partir do modelo 3D (casa.py)','Cotas em metros. Níveis a partir do piso do térreo.')
    cel(2,'ESCALA',F.escala,'papel A2 (420 × 594)','em A4 sai na metade'); cel(3,'REVISÃO · DATA',f'{REV} · {DATA}','R00 jul/2026','R01 dez/2026'); cel(4,'RESP. TÉCNICO','a contratar','ART/RRT: a emitir',fs=2.8); cel(5,'FOLHA',F.cod,f'de {TOTAL[0]:02d} folhas',fs=5)
    F.tx(216,583,'ESTUDO PRELIMINAR · SEM VALOR EXECUTIVO · SUJEITO A CÁLCULO E PROJETO EXECUTIVO DE PROFISSIONAL HABILITADO',2.0,'E','m')
def titulo(F,x,y,t,sub='',n=None):
    if n: F.ci(x+4,y-1.6,4,'L',.25); F.tx(x+4,y-.1,n,4,'T','m',f='ab',livre=True); x+=10
    F.tx(x,y,t.upper(),3.6,'T',f='a'); w=larg(t.upper(),3.6,'a'); F.ln(x,y+1.6,x+max(w,60),y+1.6,'L',.25)
    if sub: F.tx(x,y+5.2,sub,2.3,'E')
IMG=os.environ.get('IMG','/home/claude/render/img')
FT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../modelo/fotos'))
def foto(F,x,y,w,h,arq,leg=''):
    p=arq if arq.startswith('/') else f'{IMG}/{arq}'
    if os.path.exists(p): F.img(x,y,w,h,p); F.re(x,y,x+w,y+h,'L',.25)
    else: F.re(x,y,x+w,y+h,'D',.15,'F')
    if leg: F.tx(x,y+h+4,leg,2.4,'E')
def notas(F,x,y,w,tit,L,fs=2.65,num=True):
    """lista numerada; ('!',texto) marca ponto em aberto"""
    F.tx(x,y,tit.upper(),3.2,'T',f='a'); F.ln(x,y+1.3,x+w,y+1.3,'L',.2); y+=5.4
    for i,t in enumerate(L,1):
        ab=isinstance(t,tuple); q=t[1] if ab else t
        if ab: F.re(x-.6,y-2.6,x+5.4,y+.9,'A',.2,'S'); F.tx(x+2.4,y,str(i),2.5,'A','m',f='mb',livre=True)
        elif num: F.tx(x+2.4,y,str(i),2.5,'D','m',f='mb')
        y=F.par(x+7,y,q,w-7,fs,'A' if ab else 'T')+1.0
    return y
def tabela(F,x,y,cols,lin,cab=True,fs=2.55,h=4.7,tit=None,cor=None):
    """cols: (nome,largura,alinhamento)"""
    if tit: F.tx(x,y,tit.upper(),3.2,'T',f='a'); y+=2.2
    wt=sum(c[1] for c in cols)
    if cab: F.re(x,y,x+wt,y+h+.6,None,0,'F'); xx=x; [None for _ in ()]; 
    if cab:
        for n,w,a in cols: F.tx(xx+(1.2 if a=='s' else w-1.2 if a=='e' else w/2),y+h-1.0,n,fs-.2,'D',a,f='mb'); xx+=w
        y+=h+.6
    F.ln(x,y,x+wt,y,'L',.2)
    for i,l in enumerate(lin):
        xx=x; ql=[]
        for (n,w,a),t in zip(cols,l):
            L=[];cur=''
            for p in str(t).split(' '):
                q=(cur+' '+p).strip()
                if larg(q,fs)>w-2.2 and cur: L.append(cur); cur=p
                else: cur=q
            ql.append(L+[cur])
        nl=max(map(len,ql)); c=(cor(i,l) if cor else None) or 'T'
        for (n,w,a),L in zip(cols,ql):
            for k,t in enumerate(L): F.tx(xx+(1.2 if a=='s' else w-1.2 if a=='e' else w/2),y+h-1.15+k*fs*1.35,t,fs,c,a)
            xx+=w
        y+=h+(nl-1)*fs*1.35; F.ln(x,y,x+wt,y,'D',.08)
    return y
def escala_grafica(F,x,y,esc,n=5):
    e=1000/esc
    for i in range(n): F.re(x+i*e,y,x+(i+1)*e,y+1.4,'L',.15,'L' if i%2==0 else 'P')
    for i in range(n+1): F.tx(x+i*e,y+4.3,str(i),2.1,'T','m')
    F.tx(x+n*e+4,y+1.6,'m',2.1)
def norte(F,x,y,r=8):
    """frente = noroeste, no alto da folha; o norte fica 45 graus para a direita"""
    F.ci(x,y,r,'L',.25); a=math.radians(45); dx,dy=math.sin(a),-math.cos(a); F.po([(x+dx*r,y+dy*r),(x-dx*r*.55+dy*r*.33,y-dy*r*.55-dx*r*.33),(x-dx*r*.2,y-dy*r*.2),(x-dx*r*.55-dy*r*.33,y-dy*r*.55+dx*r*.33)],'L',.2,'L'); F.tx(x+dx*(r+3),y+dy*(r+3)+1,'N',3.6,'T','m',f='ab')
# ------------------------------------------------------------ paredes em planta
def solidos(w,nivel):
    """trechos cheios da parede no nível do corte, em coordenadas ao longo da parede"""
    c=[(w['s0'],w['s1'])]
    for v in w['vaos']:
        if v['y0']<nivel<v['y1']:
            n=[]
            for a,b in c:
                if v['b']<=a or v['a']>=b: n.append((a,b)); continue
                if v['a']>a: n.append((a,v['a']))
                if v['b']<b: n.append((v['b'],b))
            c=n
    return c
def paredes_planta(V,camadas,nivel,cor=None,pred=lambda w:True,modo='cheio'):
    for w in casa.PAR:
        if w['c'] not in camadas or not(w['ya']-1e-6<=nivel) or not pred(w): continue
        X=min(w['x1'],w['x2'])+.05
        if w['yb'](X)<nivel: continue
        ux,uz=(w['x2']-w['x1'])/w['L'],(w['z2']-w['z1'])/w['L']; t=w['t']/2; leve=abs(w['t']-.09)<.001
        for a,b in solidos(w,nivel):
            q=[(w['x1']+ux*s-uz*k,w['z1']+uz*s+ux*k) for s,k in((a,-t),(b,-t),(b,t),(a,t))]
            if modo=='cheio': V.po(q,None,0,cor or('V' if leve else 'L'))
            elif modo=='leve': V.po(q,'K',.1,'K')
        # janelas altas: tracejadas sobre a parede cheia
        if modo=='cheio':
            for v in w['vaos']:
                if v.get('v') and v['y0']>=nivel and v['y0']<nivel+1.6 and v['y1']<=w['yb'](X)+.01:
                    for k in(-t*.45,t*.45): V.ln(w['x1']+ux*v['a']-uz*k,w['z1']+uz*v['a']+ux*k,w['x1']+ux*v['b']-uz*k,w['z1']+uz*v['b']+ux*k,'P',.3,'1.4 .9')
def portas_arco(V,camadas,nivel,c='A'):
    for w in casa.PAR:
        if w['c'] not in camadas: continue
        for v in w['vaos']:
            if v.get('v') or v.get('lv') or v.get('p') or not(v['y0']<nivel<v['y1']): continue
            ux,uz=(w['x2']-w['x1'])/w['L'],(w['z2']-w['z1'])/w['L']; nx,nz=uz,-ux; l=v.get('lado',1); piv=v.get('piv',0); r=v['b']-v['a']
            s0,du=(v['b'],-1) if piv else (v['a'],1); hx,hz=w['x1']+ux*s0,w['z1']+uz*s0
            if v['id']=='P1': l=-1 if (nx*1)<0 else 1             # entrada abre para a sala
            e=(hx+nx*l*r,hz+nz*l*r); f=(hx+ux*du*r,hz+uz*du*r); V.ln(hx,hz,*e,c,.3); x,y=V.p(hx,hz); a0=math.degrees(math.atan2(e[1]-hz,e[0]-hx)); a1=math.degrees(math.atan2(f[1]-hz,f[0]-hx)); d=(a1-a0+180)%360-180; V.F.arco(x,y,r*V.e,a0,a0+d,c,.13)
def etiqueta(V,x,z,t,c='C',dx=0,dy=0):
    X,Y=V.p(x,z); X+=dx; Y+=dy; w=larg(t,2.2,'mb')+2; V.F.re(X-w/2,Y-1.9,X+w/2,Y+1.5,c,.18,'P'); V.F.tx(X,Y+.62,t,2.2,c,'m',f='mb',livre=True)
def etiquetas(V,camadas,desl={}):
    for w in casa.PAR:
        if w['c'] not in camadas: continue
        for v in w['vaos']:
            i=v.get('id','')
            if not i or v['y1']<=w['ya']+.05 or v['y0']>=w['yb'](min(w['x1'],w['x2'])+.1): continue
            if i in('BV','J11'): continue
            ux,uz=(w['x2']-w['x1'])/w['L'],(w['z2']-w['z1'])/w['L']; s=(v['a']+v['b'])/2; x,z=w['x1']+ux*s,w['z1']+uz*s; dx,dy=desl.get((i,round(x,1),round(z,1)),desl.get(i,(0,0))); yield i,x,z,dx,dy
def amb(V,x,z,nome,*L,fs=3.4,c='T',rot=0,leg='E'):
    X,Y=V.p(x,z); F=V.F
    if rot: F.tx(X,Y,nome,fs,c,'m',rot=rot,f='a',fundo=True); [F.tx(X+3.4*(i+1),Y,t,2.2,leg,'m',rot=rot,fundo=True) for i,t in enumerate(L)]
    else: F.tx(X,Y,nome,fs,c,'m',f='a',fundo=True); [F.tx(X,Y+3.4*(i+1),t,2.2,leg,'m',fundo=True) for i,t in enumerate(L)]
# ------------------------------------------------------------ ambientes (faces internas acabadas)
m,l=.075,.045
AMB=dict(
 garagem=('Garagem','t',[(-1.5+m,3.5-m,0,5.5-m)],3.0,(1,2)), estar=('Estar (vão + sob a faixa)','t',[(3.5+m,7.3-m,m,5.5),(3.5+m,7.3-m,5.5,7.74)],None,(5,4)),
 flex=('Flex','t',[(1.5+l,3.5+m,5.5+m,7.74)],FC,(2.4,6.4)), lavt=('Lavabo do térreo','t',[(m,1.5-l,5.5+m,7.0-l)],FC,(.7,6.3)),
 coz=('Cozinha e jantar','t',[(m,7.3-m,7.74,10.5-l),(1.5+l,7.3-m,10.5-l,13-m),(m,1.5+l,7.0+l,7.74)],FC,(5,9)), bant=('Banheiro da varanda','t',[(m,1.5-l,10.5+l,13-m)],FC,(.7,12)),
 lavan=('Lavanderia','t',[(7.3+m,8.44-.06,9+m,13-m)],3.0,(7.9,11.5)),
 mez=('Mezanino','s',[(-1.5+m,3.59,m,2.1-l),(casa.LV['x']+l,3.59,2.1-l,3.5-l),(3.59,casa.EX1,casa.EZ2,casa.ZAB),(3.59,7.3-m,casa.ZAB,casa.FX),(3.59,casa.XCH,m,casa.EZ2)],None,(1,1)),
 lavm=('Lavabo do mezanino','s',[(l,casa.LV['x']-l,2.1+l,3.5-l)],GB-P2,(.5,2.6)), banq=('Banheiro do quarto','s',[(-1.5+m,-l,2.1+l,5.5-m)],GB-P2,(-.7,3.4)),
 quarto=('Quarto','s',[(m,2.5-l,3.5+l,9.5-l)],GES-P2,(1.2,6)), corr=('Corredor','s',[(2.5+l,3.59,3.5-l,9.5-l)],GB-P2,(3,6)), copa=('Copa','s',[(3.59,5.9-l,7.74+l,9.5-l)],GB-P2,(4.4,8.6)),
 suite=('Suíte + sacada','s',[(m,4.5-l,9.5+l,13),(m,7.3-m,13+l,15.5-m)],GES-P2,(2,11)), closet=('Closet','s',[(4.5+l,5.9-l,9.5+l,13)],GB-P2,(5.2,11)), bans=('Banheiro da suíte','s',[(5.9+l,7.3-m,7.74+l,13-l)],GB-P2,(6.6,10)),
 tec=('Área técnica (aberta)','s',[(7.3+m,8.44-.06,9+.0,13-m)],None,(7.9,10)))
area=lambda k:sum((b-a)*(d-c) for a,b,c,d in AMB[k][2])
AREA={k:area(k) for k in AMB}
# áreas construídas pelas faces externas das paredes (união de retângulos, sem contar nada duas vezes)
def uniao(R,menos=()):
    xs=sorted({q for r in [*R,*menos] for q in r[:2]}); zs=sorted({q for r in [*R,*menos] for q in r[2:]}); A=0
    for a,b in zip(xs,xs[1:]):
        for c,d in zip(zs,zs[1:]):
            x,z=(a+b)/2,(c+d)/2; dentro=lambda L:any(r[0]<x<r[1] and r[2]<z<r[3] for r in L)
            if dentro(R) and not dentro(menos): A+=(b-a)*(d-c)
    return A
_casa=(-.075,7.375,-.075,13.075); _gar=(-1.575,3.5,-.075,5.575); _lav=(7.375,8.5,8.925,13.075); _sac=(-.075,7.375,13.075,15.575); _vao=(3.59,7.225,casa.FX,7.695); _esc=[(casa.XCH,casa.EX2,casa.EZ1,casa.EZ2),(casa.EX1,casa.EX2,casa.EZ2,casa.ZAB)]
QA=dict(terreo=uniao([_casa],[_gar]),garagem=uniao([_gar]),lavand=uniao([_lav]),superior=uniao([_casa,(-1.575,0,-.075,5.575)],[_vao,*_esc]),sacada=uniao([_sac]),tecnica=uniao([_lav]))
QA01=dict(superior=uniao([_casa,(-1.575,0,-.075,5.575)],[(3.59,7.225,.075,7.695)])); PROJ=uniao([_casa,_gar,_lav,_sac]); FAIXA_M2=QA['superior']-QA01['superior']
