# F-01 a F-04: implantação, térreo, superior e cobertura
from base import *
C=casa; MOV=lambda c,m,modo:c=='moveis'
EIXOX=[('A',-1.5),('B',0),('C',3.5),('D',7.3),('E',8.44)]; EIXOZ=[('1',0),('2',5.5),('3',9.0),('4',13.0),('5',15.5)]
def eixos(V,xt=None,zl=None,X=EIXOX,Z=EIXOZ,xe=None,ze=None,r=3.1):
    """bolas de eixo: xt = v (papel, mm) da linha de bolas no alto; zl = u (papel, mm) à esquerda"""
    F=V.F
    if xt is not None:
        for n,x in X: u,_=V.p(x,0); F.ln(u,xt+r,u,xe if xe else xt+r+6,'D',.09,'4 1 .6 1'); F.ci(u,xt,r,'D',.2,'P'); F.tx(u,xt+1.1,n,3,'D','m',f='ab',livre=True)
    if zl is not None:
        for n,z in Z: _,v=V.p(0,z); F.ln(zl+r,v,ze if ze else zl+r+6,v,'D',.09,'4 1 .6 1'); F.ci(zl,v,r,'D',.2,'P'); F.tx(zl,v+1.1,n,3,'D','m',f='ab',livre=True)
def linhas_vista(V,R,c='L',f=1.0,cores=None):
    for k,w in(('fina',.07),('media',.10),('forte',.16)): V.lote(R[k],c,w*f)
def escada_planta(V,corte=1.2,numeros=True,c='L'):
    """todos os degraus: cheios abaixo do corte, tracejados acima; subida com seta"""
    d='1.3 .8'; n1,n2=C.N1,C.N2; F=V.F; w=.16
    for i in range(n1): z=C.ZPE-i*C.RUN; y=(i+1)*C.DH; V.ln(C.EX1,z,C.EX2,z,c,w,None if y<=corte+.05 else d)
    for i in range(n2): x=C.EX1-i*C.RUN; V.ln(x,C.EZ1,x,C.EZ2,c,w,None if corte>P2 else d)
    for a,b in(((C.EX1,C.EZ2),(C.EX1,C.ZPE)),((C.XCH,C.EZ2),(C.EX1,C.EZ2))): V.ln(*a,*b,c,.25,None if corte>P2 else d)
    mx=(C.EX1+C.EX2)/2; mz=(C.EZ1+C.EZ2)/2; F.po([V.p(mx,C.ZPE+.05),V.p(mx,mz),V.p(C.XCH+.05,mz)],'A',.22,None,None,False); x,y=V.p(C.XCH+.05,mz); F.po([(x,y),(x+2.4,y-1),(x+2.4,y+1)],'A',.1,'A'); F.ci(*V.p(mx,C.ZPE+.05),.7,'A',.2,'A')
    if numeros:
        for i in range(n1): V.tx(C.EX2-.09,C.ZPE-(i+.5)*C.RUN if i<n1-1 else C.EZ2-.10,str(i+1),1.7,'D','m',dy=.6)
        for i in range(n2-1): V.tx(C.EX1-(i+.5)*C.RUN,C.EZ2-.08,str(n1+i+1),1.7,'D','m',dy=.6)
def projecao(V,pts,c='D',d='2.2 1.1',w=.16):
    for a,b in zip(pts,pts[1:]): V.ln(*a,*b,c,w,d)
def vidros_planta(V,camadas,nivel):
    for w in casa.PAR:
        if w['c'] not in camadas: continue
        ux,uz=(w['x2']-w['x1'])/w['L'],(w['z2']-w['z1'])/w['L']
        for v in w['vaos']:
            if v.get('v') and v['y0']<nivel<v['y1']:
                for k in(-.022,.022): V.ln(w['x1']+ux*v['a']-uz*k,w['z1']+uz*v['a']+ux*k,w['x1']+ux*v['b']-uz*k,w['z1']+uz*v['b']+ux*k,'C',.22)
                for s in(v['a'],v['b']):
                    V.ln(w['x1']+ux*s-uz*w['t']/2,w['z1']+uz*s+ux*w['t']/2,w['x1']+ux*s+uz*w['t']/2,w['z1']+uz*s-ux*w['t']/2,'L',.12)
def bordas(camadas,eixo,pos,y0,y1,tol=.02):
    """bordas dos vãos numa fachada: eixo 'x' = parede em x=pos (devolve Z), eixo 'z' = parede em z=pos (devolve X)"""
    S=set()
    for w in casa.PAR:
        if w['c'] not in camadas: continue
        ux,uz=(w['x2']-w['x1'])/w['L'],(w['z2']-w['z1'])/w['L']
        if (eixo=='x' and abs(ux)<1e-6 and abs(w['x1']-pos)<tol) or (eixo=='z' and abs(uz)<1e-6 and abs(w['z1']-pos)<tol):
            for v in w['vaos']:
                if v['y0']<y1 and v['y1']>y0 and v['y0']<w['yb'](min(w['x1'],w['x2'])+.1) and v['y1']>w['ya']+.05:
                    for s in(v['a'],v['b']): S.add(round((w['z1']+uz*s) if eixo=='x' else (w['x1']+ux*s),4))
    return S
def marca_corte(V,eixo,pos,n,a,b,sent):
    """marcas nas pontas da linha de corte"""
    F=V.F
    for q in(a,b):
        x,y=V.p(pos,q) if eixo=='x' else V.p(q,pos); F.ci(x,y,3,'N',.3,'P'); F.tx(x,y+1.05,n,2.7,'N','m',f='mb',livre=True)
        if eixo=='z': F.po([(x-1.6,y+sent*3.2),(x+1.6,y+sent*3.2),(x,y+sent*5.6)],'N',.1,'N')
        else: F.po([(x+sent*3.2,y-1.6),(x+sent*3.2,y+1.6),(x+sent*5.6,y)],'N',.1,'N')
CORTES=(('z',1.55,'A',-1),('z',4.30,'B',-1),('z',11.0,'C',-1),('x',5.2,'D',1),('x',1.1,'E',1))
def marca(F,x,y,n,ex,s,r=3.1):
    F.ci(x,y,r,'N',.3,'P'); F.tx(x,y+1.05,n*2,2.5,'N','m',f='mb',livre=True)
    if ex=='z': F.po([(x-1.6,y+s*(r+.3)),(x+1.6,y+s*(r+.3)),(x,y+s*(r+2.8))],'N',.1,'N')
    else: F.po([(x+s*(r+.3),y-1.6),(x+s*(r+.3),y+1.6),(x+s*(r+2.8),y)],'N',.1,'N')
def cortes(V,xl,xr,yt,yb,sel='ABCDE'):
    """marcas das linhas de corte, fora das cadeias de cotas (posições no papel)"""
    for e,p,n,s in CORTES:
        if n not in sel: continue
        for q in((xl,xr) if e=='z' else (yt,yb)):
            x,y=(q,V.p(0,p)[1]) if e=='z' else (V.p(p,0)[0],q); marca(V.F,x,y,n,e,s)
            if e=='z': V.F.ln(x+(3.6 if q==xl else -3.6),y,x+(5.5 if q==xl else -5.5),y,'N',.3,'3 1 .6 1')
            else: V.F.ln(x,y+(3.6 if q==yt else -3.6),x,y+(6 if q==yt else -6),'N',.3,'3 1 .6 1')
def folhas_porta():
    """segmentos das folhas de porta do 3D, para não repetir na planta (a planta desenha o arco)"""
    O=[]
    for w in casa.PAR:
        ux,uz=(w['x2']-w['x1'])/w['L'],(w['z2']-w['z1'])/w['L']; nx,nz=uz,-ux
        for v in w['vaos']:
            if v.get('v') or v.get('lv') or v.get('p'): continue
            pv=v.get('piv',0); l=v.get('lado',1); a=math.radians(v.get('abre',82)); s0=v['b']-.037 if pv else v['a']+.037; du=-1 if pv else 1; k=l*(w['t']/2-.02)*(a>.1); hx,hz=w['x1']+ux*s0+nx*k,w['z1']+uz*s0+nz*k; r=v['b']-v['a']-.07
            O.append((hx,hz,hx+(ux*du*math.cos(a)+nx*l*math.sin(a))*r,hz+(uz*du*math.cos(a)+nz*l*math.sin(a))*r,max(v['y0'],w['ya'])))
    return O
FP=folhas_porta()
def sem_porta(p):
    for a,b,c,d,y in FP:
        if not(y-.01<p[1]<y+2.12): continue
        L=(c-a)**2+(d-b)**2; t=max(0,min(1,((p[0]-a)*(c-a)+(p[2]-b)*(d-b))/L))
        if math.hypot(p[0]-a-t*(c-a),p[2]-b-t*(d-b))<.085: return False
    return True
# ================================================================ F-01
def f01():
    F=folha('F-01','Implantação','Implantação e áreas','1:75'); V=Vista(F,86,111,75); LX=(-1.5,8.5); LZ=(-4,26)
    V.re(LX[0],LZ[0],LX[1],LZ[1],'L',.35); V.re(-1.72,-4,3.35,-.075,'D',.1,'F'); V.re(3.45,-4,8.5,-1.62,None,0,'Q'); V.re(-.35,15.68,8.5,26,None,0,'Q'); V.re(-1.5,18.8,-.35,26,None,0,'Q'); V.re(7.375,.875,8.5,4.83,None,0,'Q')
    # muros
    for x in(-1.66,8.60): V.re(x-.06,-4,x+.06,26,'L',.2,'L')
    V.re(-1.72,26.0,8.66,26.12,'L',.2,'L')
    # construção: contorno do térreo cheio claro; superior em linha grossa
    V.po([(-1.575,-.075),(7.375,-.075),(7.375,8.925),(8.5,8.925),(8.5,13.075),(7.375,13.075),(7.375,13.075),(-.075,13.075),(-.075,5.575),(-1.575,5.575)],'L',.35,'F')
    V.po([(-.075,13.075),(7.375,13.075),(7.375,15.575),(-.075,15.575)],'L',.3,'S'); V.hre(-1.575,-.075,3.5,5.575,'D',45,2.6)
    V.po([(3.59,C.FX),(7.225,C.FX),(7.225,7.695),(3.59,7.695)],'D',.15,'P','1.6 .9')
    V.re(3.5,-1.06,8.5,-.94,'L',.2,'L'); V.tx(6,-.94,'cobogó',2,'E','m',dy=3)                                   # cobogó
    V.re(7.42,14.30,8.42,15.30,'A',.25,'S'); V.ci(7.98,14.8,.15,'A',.25)
    # subsolo novo
    for c in C.CIRC_AR: F.po([V.p(*q) for q in c],'N',.45,None,None,False)
    for t in(C.TRON[0],): F.po([V.p(p[0],p[2]) for p in t],'N',.6,None,None,False)
    F.po([V.p(p[0],p[1]) for p in((2.2,24.0),(2.2,23.6),(-.6,23.6),(-.6,16.6))],'N',.6,None,None,False)
    for t in(C.T_NE,C.T_EN): F.po([V.p(p[0],p[2]) for p in t],'N',.4,None,'1.8 1',False)
    for n,(x1,x2,z1,z2,y) in C.CIS.items(): V.re(x1,z1,x2,z2,'C',.35,'B','2 1')
    x1,x2,z1,z2,_=C.CIS['chuva']; V.tx((x1+x2)/2,(z1+z2)/2,'CISTERNA',2.1,'C','m',dy=-1,f='mb'); V.tx((x1+x2)/2,(z1+z2)/2,'chuva 5.000 L',1.9,'C','m',dy=2)
    x1,x2,z1,z2,_=C.CIS['potavel']; V.tx((x1+x2)/2,(z1+z2)/2,'RESERVA',2.1,'C','m',dy=-1,f='mb'); V.tx((x1+x2)/2,(z1+z2)/2,'potável 3.000 L',1.9,'C','m',dy=2)
    V.re(1.85,23.65,2.55,24.35,'N',.35,'P'); V.tx(2.2,24.35,'captação de ar',2,'N','m',dy=3.2); V.ci(7.5,23.6,.3,'N',.3,'P'); V.tx(7.5,23.95,'dreno',2,'N','m',dy=2.4)
    V.tx(3.3,20.1,'TUBO CANADENSE',3,'N','m',f='ab',fundo=True); V.tx(3.3,20.1,f'3 circuitos Ø200 de {f2(C.L_AR[0],1)} m',2.1,'N','m',dy=3.4,fundo=True)
    for x,z,n in((1.0,2.6,'GARAGEM'),(3.6,9.6,'CASA'),(3.6,14.4,'VARANDA')): V.tx(x,z,n,3.2,'T','m',f='ab',fundo=True)
    V.tx(3.6,9.6,'térreo + superior',2.1,'E','m',dy=3.4,fundo=True); V.tx(4.65,5.8,'vão duplo',2.1,'E','m'); V.tx(5.4,2.0,'faixa do mezanino',2.1,'N','m',fundo=True)
    V.tx(7.93,2.9,'LUZ 1',2,'G','m',f='mb'); V.tx(7.93,7.0,'LUZ 2',2,'E','m',f='mb'); V.tx(7.93,10.9,'LAVAND.',2,'E','m',f='mb',dy=-1); V.tx(7.93,10.9,'+ TÉCN.',2,'E','m',f='mb',dy=2); V.tx(1.0,-2.2,'ACESSO SEM PORTÃO',2.4,'E','m',f='mb'); V.tx(4.75,-2.9,'JARDIM',2.4,'G','m',f='mb'); V.tx(1.5,25.2,'QUINTAL',2.8,'G','m',f='ab')
    V.tx(5.4,-4,'RUA DO CONDOMÍNIO',2.6,'E','m',dy=-2.5,f='mb'); x,y=V.p(-1.9,12); F.tx(x-1.5,y,'VIELA DO CONDOMÍNIO (sem vizinho)',2.4,'E','m',rot=-90); x,y=V.p(8.9,20); F.tx(x+1.5,y,'VIZINHO NE',2.4,'E','m',rot=90)
    # cotas
    x0=V.p(-1.5,0)[0]; V.cadeia([-4,-.075,5.575,13.075,15.575,26],-1.5,-14,vert=True); V.cadeia([-4,26],-1.5,-21,vert=True)
    V.cadeia([-1.575,-.075,7.375,8.5],26,12); V.cadeia([-1.5,8.5],26,19); V.cadeia([-4,-1.0,-.075,.8,4.9,9.0,13.075,14.3,15.3,26],8.5,13,vert=True)
    norte(F,386,60,10)
    # áreas
    y=tabela(F,240,84,[('ÁREA CONSTRUÍDA (faces externas)',112,'s'),('R01',26,'e'),('R02',26,'e'),('m²',0,'e')][:3],[
      ('Térreo fechado',f2(QA['terreo'],1),f2(QA['terreo'],1)),('Garagem coberta',f2(QA['garagem'],1),f2(QA['garagem'],1)),('Lavanderia',f2(QA['lavand'],1),f2(QA['lavand'],1)),
      ('Superior, sem o vão e sem a abertura da escada',f2(QA01['superior'],1),f2(QA['superior'],1)),('Sacada da suíte (sobre a varanda)',f2(QA['sacada'],1),f2(QA['sacada'],1)),
      ('Soma, em m²',f2(sum(QA[k] for k in('terreo','garagem','lavand','sacada'))+QA01['superior'],1),f2(sum(QA[k] for k in('terreo','garagem','lavand','superior','sacada')),1)),('Área técnica descoberta (fora da soma)',f2(QA['tecnica'],1),f2(QA['tecnica'],1))],tit='Quadro de áreas',cor=lambda i,l:'N' if l[0].startswith('Superior') else None)
    y=F.par(240,y+4.5,'O caderno anterior dizia cerca de 183 m². A soma dele usava medidas internas. Aqui tudo é face externa; o critério legal do município pode ser outro.',160,2.6,'E')
    y=tabela(F,240,y+3,[('TERRENO',112,'s'),('VALOR',52,'e')],[('Lote 10,00 × 30,00, pelo desenho','300,00 m²'),('Área anotada no material antigo','305,70 m²'),('Projeção coberta no solo',f2(PROJ,1)+' m²'),('Taxa de ocupação sobre 300 m²',f2(PROJ/3,1)+' %'),('Coeficiente sobre 300 m²',f2(sum(QA[k] for k in('terreo','garagem','lavand','superior','sacada'))/300,2))],tit='Lote')
    y=notas(F,240,y+9,164,'Notas da folha',['Acesso aberto, sem muro nem portão na frente. Cobogó de 3,00 m a 1,00 m da fachada.','Área de luz 1 com jardim de inverno. A folha de vidro J5 abre para ela, para cuidar da parede verde.','Telhado só cobre até a divisa sobre a lavanderia e a área técnica.','Tubo canadense no gramado, entre a varanda e o quintal. Detalhes na F-18.','Captação do ar à sombra das árvores, longe da churrasqueira e da caixa de gordura.','Reserva potável enterrada no jardim da frente, em câmara visitável. Forma final a definir com o engenheiro.',
       ('!','Conferir a matrícula: 300,00 ou 305,70 m². A taxa de ocupação depende disso.'),('!',f'A parede da garagem está centrada na linha da divisa: a face externa passa {f2(.075,3)} m do lote. Recuar a parede ou confirmar a linha com o levantamento.'),('!','Recuos laterais de 1,50 m e 1,125 m e faixa de luz estreita: confirmar com o código municipal e o condomínio.'),('!','Escavação do tubo a quase 2,00 m perto da varanda em balanço e do muro: definir escoramento e a ordem com a fundação.')])
    escala_grafica(F,240,524,75,5); F.tx(240,536,'Eixos A a E e 1 a 5 valem para todas as folhas.',2.3,'E')
    eixos(V,44,None,xe=V.p(0,-4)[1]-1); foto(F,240,268,164,190,'aereo.jpg','Vista aérea do modelo, de manhã.'); return F
# ================================================================ planta genérica
OX,OY=100,88
def planta(cod,tit,cont,camadas,nivel,R,Rm):
    F=folha(cod,tit,cont,'1:50'); V=Vista(F,OX,OY,50); V.lote(R['fina'],'M',.06); V.lote(Rm['fina']+Rm['media']+Rm['forte'],'M',.09); V.lote(R['media'],'M',.10); V.lote(R['forte'],'L',.13)
    paredes_planta(V,camadas,nivel); vidros_planta(V,camadas,nivel); portas_arco(V,camadas,nivel); return F,V
def moldura(V,zt,zb,xl=-1.575,xr=8.5):
    """eixos e marcas de corte por fora das cadeias"""
    u0,u1=V.p(xl,0)[0],V.p(xr,0)[0]; t,b=V.p(0,zt)[1],V.p(0,zb)[1]; eixos(V,t-28,u0-32,xe=t-20,ze=u0-24); cortes(V,u0-32,u1+22,t-28,b+25)
def convencoes(F,x,y,w=102,extra=()):
    F.tx(x,y,'CONVENÇÕES',3.2,'T',f='a'); F.ln(x,y+1.3,x+w,y+1.3,'L',.2); y+=6
    for d,t in(('L','parede Monolev 150 mm'),('V','divisória Lightwall 90 mm'),('C','vidro'),('N','novo ou projeção da Revisão 02'),*extra): F.re(x,y-2.1,x+9,y-.2,None,0,d); F.tx(x+12,y,t,2.6); y+=5
    return y
CAM=lambda c,m,modo:c=='moveis' and m!='folhaMov'
_X=('lote','muro','subsolo','telhado','forro','estrutura','moveis','cobogo')
def V_TER(): return vista('ter2','y',1.2,-1,lambda c,m,o:c not in _X and c!='superior' and m not in('acoPreto','resina','pisoGaragem'),ate=1.25,pred=sem_porta)
def V_TERM(): return vista('termov2','y',1.2,-1,CAM,mv=True,ate=1.15)
def V_SUP(): return vista('sup2','y',P2+1.2,-1,lambda c,m,o:c not in _X and m not in('resina','acoPreto','pelicula','peliculaClara'),ate=4.4,pred=lambda p:p[1]>P2-.05 and sem_porta(p))
def V_SUPM(): return vista('supmov2','y',P2+1.2,-1,CAM,mv=True,ate=1.25)
def f02():
    CT=1.2; R=V_TER(); Rm=V_TERM()
    F,V=planta('F-02','Planta do térreo','Térreo, corte a 1,20 m',('terreo',),CT,R,Rm); V.re(3.5,-1.06,8.5,-.94,'L',.2); V.hre(3.5,-1.06,8.5,-.94,'L',60,.9); V.tx(6.2,-.94,'COBOGÓ h 3,00',2.3,'E','m',dy=3.4)
    escada_planta(V,CT)
    projecao(V,[(3.59,C.FX),(7.225,C.FX)],'N',w=.25); projecao(V,[(3.59,7.70),(7.225,7.70)],'N',w=.25); projecao(V,[(C.EX1,C.EZ2),(C.EX1,C.ZAB),(7.225,C.ZAB)],'N',w=.25); V.tx(5.0,C.FX,'projeção da faixa do mezanino',2.1,'N','m',dy=-1.2,fundo=True); V.tx(5.4,7.70,'projeção da laje da copa',2.1,'N','m',dy=-1.2,fundo=True)
    projecao(V,[(-.075,15.575),(7.375,15.575)],'D'); projecao(V,[(-1.425,0),(3.425,0)],'D'); V.tx(1.0,0,'viga metálica acima, vão livre 4,85',2.1,'E','m',dy=3.4)
    for x in(-1.66,8.60): V.re(x-.03,-1.4,x+.06,15.9,None,0,'K')
    for i,x,z,dx,dy in etiquetas(V,('terreo',),{('J3',7.3,1.6):(8,0),('J3',7.3,2.7):(8,6),'J5':(8,-2),'J9':(8,0),'J1':(0,-6),'PB1':(0,6),'P5':(0,6),'P6':(8,0),('J8',0.0,6.3):(-8,4),'J8':(-8,0),'P1':(-7,0),'P2':(0,-6),'P3':(0,-6),'P4':(-7,0),'V1':(-2,-6),'J12':(0,6)}): etiqueta(V,x,z,i,'C' if i[0]in'J' else 'A',dx,dy)
    amb(V,-.2,2.6,'GARAGEM',f2(AREA['garagem'])+' m²','4,85 × 5,43'); amb(V,4.95,5.05,'ESTAR',f2(AREA['estar'])+' m²','vão duplo e sob a faixa'); amb(V,2.62,6.9,'FLEX',f2(AREA['flex'])+' m²',fs=3); amb(V,.95,6.62,'LAVABO',f2(AREA['lavt'])+' m²',fs=2.5); amb(V,3.3,8.75,'COZINHA E JANTAR',f2(AREA['coz'])+' m²'); amb(V,.86,12.05,'BANHO',f2(AREA['bant'])+' m²',fs=2.7); amb(V,1.7,14.95,'VARANDA GOURMET','balanço de 2,50 acima'); amb(V,7.92,12.35,'LAVAND.',f2(AREA['lavan'])+' m²',fs=2.6); amb(V,7.95,2.05,'LUZ 1','jardim',fs=2.6,c='G'); amb(V,7.93,7.3,'LUZ 2','varal',fs=2.6)
    IL=C.IL; V.cota(1.5+.045,11.30,IL['x0'],11.30,4.5,c='N'); V.cota(IL['x0'],11.30,IL['x1'],11.30,4.5); V.cota(IL['x1'],11.30,6.62,11.30,4.5); V.cota(IL['x1']+.12,IL['z0'],IL['x1']+.12,IL['z1'],0)
    V.cota(3.575,4.30,7.225,4.30,0); V.cota(C.EX1,3.15,7.225,3.15,0); V.cota(-1.425,4.9,3.425,4.9,0); V.cota(2.75,.075,2.75,5.425,0); V.cota(.075,10.9,1.455,10.9,0); V.cota(1.3,10.545,1.3,12.925,0); V.cota(3.0,C.ZAB,3.0,C.ZAB+1e-3,0) if False else None
    xl=-1.575; xr=8.5; zt=-1.06; zb=15.575
    V.cadeia([-.075,5.575,*sorted(bordas(('terreo',),'x',0,0,3)),13.075,zb],xl,-8,vert=True); V.cadeia([-.075,5.5,7.0,10.5,13.075,zb],xl,-15,vert=True); V.cadeia([-.075,zb],xl,-22,vert=True)
    V.cadeia([-.075,*sorted(bordas(('terreo',),'x',7.3,0,3)),13.075,zb],xr,9,vert=True); V.cadeia([-.075,.8,4.9,9.0,13.0,14.3,15.3,zb],xr,16,vert=True)
    V.cadeia([xl,3.5,*sorted(bordas(('terreo',),'z',0,0,3)),7.375],zt,-10); V.cadeia([xl,-.075,3.5,7.375,xr],zt,-17)
    V.cadeia(sorted({-.075,7.375}|{x for x in bordas(('terreo',),'z',13,0,2.6) if x<7.3}),zb,10); V.cadeia([-.075,1.5,5.55,7.375,xr],zb,17); moldura(V,zt,zb)
    V.nivel(1.3,1.2,'±0,00'); V.nivel(3.6,13.55,'±0,00'); V.nivel(-1.05,8.5,'−0,02')
    for u,v,n in((3.95,.35,1),(5.9,1.22,2),(6.02,2.8,3),(3.77,2.55,4),(7.02,5.15,5),(2.3,10.35,6),(4.35,10.65,7),(2.95,5.95,8),(7.53,9.95,9),(7.05,4.0,10),(.42,8.9,11)): V.no(u,v,n)
    x=302; y=notas(F,x,40,102,'Chamadas',['Janelão J1, 3,20 × 4,60, de 1,00 a 5,60 do piso. A escada passa por dentro dele.','ESCADA em L, 18 espelhos de 17,5 cm e pisos de 28 cm. Oito até o patamar a 1,40 e dez até o mezanino. Largura 0,90. Ver F-10.','Pé da escada livre, de frente para o estar.','Banco com saída do ar do tubo canadense, ao lado da porta de entrada P1.','Saída baixa do ar na parede NE, logo depois da área de luz 1.',
       f'Passagem de {fm(IL["x0"]-1.545)} m entre a ilha e o banheiro da varanda. Antes eram 0,435 m.','Ilha de 2,40 × 1,30 (era 2,80). O centro do cooktop anda 0,22 m para NE: confirmar o ponto no radier.','Porta P3 nova entre a garagem e o flex.','Chegada do duto de roupa suja que desce do banheiro da suíte.','Folha J5 de abrir para o jardim de inverno.','Despensa em marcenaria, 3,40 × 0,60, com duas gavetas resfriadas.'])
    y=convencoes(F,x,y+7); norte(F,x+92,y-10,7); escala_grafica(F,x,y+4,50,5)
    y=notas(F,x,y+20,102,'Observações',['Banheiro da varanda só abre para fora, por decisão do proprietário.','Banheiros sem box, com ralo linear e piso todo impermeabilizado.','Portas de acesso 0,90 (P1) e 0,80. Banheiros 0,80 no térreo.','Peitoril das janelas altas: 1,60 m. Quadro completo na F-11.'])
    y=440+12; tabela(F,30,y,[('AMBIENTE DO TÉRREO',62,'s'),('ÁREA m²',22,'e'),('FORRO m',26,'e')],[(AMB[k][0],f2(AREA[k]),'2,72 e vão' if k=='estar' else f2(AMB[k][3]) ) for k in('garagem','estar','flex','lavt','coz','bant','lavan')]+[('Soma das áreas internas',f2(sum(round(AREA[k],2) for k in('garagem','estar','flex','lavt','coz','bant','lavan'))),'')])
    notas(F,152,y,252,'Pontos em aberto desta folha',[('!','Viga da frente da garagem, vão livre de 4,85 m: perfil a calcular. O desenho reserva 0,30 m de altura.'),('!','Água, esgoto e elétrica da ilha entram no radier e não voltam. Travar a F-14 antes de concretar.'),('!','Garagem com 4,85 m livres para dois carros: justo para abrir as portas. O modelo mostra um carro.'),('!','P3 liga a garagem ao interior: confirmar se o município ou o condomínio exige vedação, soleira ou ventilação extra.'),('!','Laje da faixa apoia na parede da garagem e na parede NE, que tem quatro vidros embaixo. Ver F-12 e F-23.')])
    foto(F,302,232,102,168,'maq-t.jpg','Térreo aberto, com móveis, no mesmo sentido da planta.'); return F
def f03():
    CT=P2+1.2; R=V_SUP(); Rm=V_SUPM()
    F,V=planta('F-03','Planta do superior','Superior, corte a 1,20 m do piso (4,35)',('superior',),CT,R,Rm); escada_planta(V,CT)
    # vazio da sala
    V.ln(3.63,C.FX,7.225,7.69,'D',.1); V.ln(3.63,7.69,7.225,C.FX,'D',.1);
    FXP=[(3.59,C.EZ2),(C.EX1,C.EZ2),(C.EX1,C.ZAB),(7.225,C.ZAB),(7.225,C.FX),(3.59,C.FX)]; V.po(FXP,'N',.35); V.hach(FXP,'N',45,3.2,.07)
    yn=yNE(7.3); z0=9.0
    for i,x,z,dx,dy in etiquetas(V,('superior',),{'J1':(0,-6),'J2':(0,-6),'J4':(8,0),'J5':(8,0),'J6':(8,0),'J7':(-8,0),('J8',-.8,5.5):(0,6),'J10':(8,4),'P7':(5,6),'P8':(7,3),'P9':(0,-6),'P10':(-7,-1),'P11':(7,0),'V2':(-8,0),'VZ':(0,6),'J15':(0,-5)}):
        if i=='J3': continue
        etiqueta(V,x,z,i,'C' if i[0]in'J' else 'A',dx,dy)
    etiqueta(V,3.65,15.5,'J14','C',0,6); etiqueta(V,0,14.25,'J13','C',-8,0); etiqueta(V,7.3,14.25,'J13','C',8,0)
    V.cota(3.59,2.75,7.225,2.75,0); V.cota(4.55,C.EZ2,4.55,C.FX,0); V.cota(C.EX1,1.55,7.225,1.55,0) ; V.cota(C.LV['x']+.045,2.6,3.59,2.6,0) if False else None
    V.cota(.045,2.24,1.555,2.24,0); V.cota(.70,2.145,.70,3.455,0); V.cota(.075,5.3,2.455,5.3,0); V.cota(1.9,3.545,1.9,9.455,0); V.cota(2.545,7.3,3.59,7.3,0); V.cota(-1.425,4.9,-.045,4.9,0); V.cota(.075,11.6,4.455,11.6,0); V.cota(4.545,11.9,5.855,11.9,0); V.cota(5.945,10.3,7.225,10.3,0); V.cota(3.3,9.545,3.3,15.425,0); V.cota(3.65,5.0,7.225,5.0,0); V.cota(5.6,C.FX,5.6,7.695,0); V.cota(3.59,9.2,5.225,9.2,0)
    amb(V,.55,1.0,'MEZANINO',f2(AREA['mez'])+' m²'); amb(V,5.75,3.05,'FAIXA NOVA',f2(FAIXA_M2)+' m² a mais',fs=2.8,c='N'); amb(V,1.12,2.9,'LAVABO',f2(AREA['lavm'])+' m²',fs=2.2); amb(V,-.62,3.55,'BANHO',f2(AREA['banq'])+' m²',fs=2.6); amb(V,1.1,8.6,'QUARTO',f2(AREA['quarto'])+' m²'); amb(V,3.06,6.1,'CORREDOR',f2(AREA['corr'])+' m²',rot=-90,fs=2.8); amb(V,4.7,8.35,'COPA',f2(AREA['copa'])+' m²',fs=2.8); amb(V,1.6,12.55,'SUÍTE + SACADA',f2(AREA['suite'])+' m²'); amb(V,5.2,11.2,'CLOSET',f2(AREA['closet'])+' m²',fs=2.6); amb(V,6.45,9.75,'BANHO',f2(AREA['bans'])+' m²',fs=2.6); amb(V,7.93,11.35,'TÉCNICA','aberta',fs=2.4); amb(V,5.5,6.4,'VÃO DUPLO','lanternim acima')
    xl=-1.575; xr=8.5; zt=-.075; zb=15.575
    sup=lambda e,p:sorted(z for z in bordas(('superior',),e,p,P2+.3,9))
    V.cadeia([-.075,5.575,*[z for z in sup('x',0) if 5.6<z<13],13.075,zb],xl,-8,vert=True); V.cadeia([-.075,2.1,3.5,5.5,9.5,13.0,zb],xl,-15,vert=True); V.cadeia([-.075,zb],xl,-22,vert=True)
    V.cadeia([-.075,*sorted(z for z in sup('x',7.3)),13.075,zb],xr,9,vert=True); V.cadeia([-.075,C.EZ2,C.ZAB,C.FX,7.74,9.0,13.0,zb],xr,16,vert=True)
    V.cadeia([xl,*sup('z',0),7.375],zt,-22); V.cadeia([xl,-.075,1.6,3.59,C.EX1,7.375,xr],zt,-29)
    V.cadeia([-.075,1.46,2.92,4.38,5.84,7.375],zb,10); V.cadeia([-.075,4.5,5.9,7.375,xr],zb,17)
    u0,u1=V.p(xl,0)[0],V.p(xr,0)[0]; t=V.p(0,zt)[1]; b=V.p(0,zb)[1]; eixos(V,t-40,u0-32,xe=t-32,ze=u0-24); cortes(V,u0-32,u1+22,t-40,b+25)
    V.nivel(1.9,.62,'+3,15'); V.nivel(1.0,14.6,'+3,15')
    for u,v,n in((4.2,.30,1),(3.25,.62,2),(4.0,3.72,3),(.30,1.85,4),(3.35,2.3,5),(5.75,5.75,6),(2.30,4.85,7),(7.05,9.95,8),(5.9,13.35,9),(7.55,12.7,10),(.35,14.6,11)): V.no(u,v,n)
    x=302; y=notas(F,x,40,102,'Chamadas',['Trecho de cima do janelão J1. Película espelhada só acima do piso do mezanino.','Chegada da escada no meio do mezanino, antes da porta de entrada que fica embaixo.',f'FAIXA NOVA de {f2(C.FX)} m até a parede NE. Guarda-corpo de vidro de 1,05 m na borda do vão e em volta da escada.','LAVABO NOVO encostado no banheiro do quarto, porta P7 para o mezanino. Esgoto pelo teto da garagem.','Livre para circular entre o lavabo e a faixa.','Vão duplo de 3,65 × 4,20. Ar quente sobe e sai pelas básculas do lanternim.','Bandeiras ventiladas sobre P8 e P9, para o ar correr com a porta fechada.','Porta do duto de roupa suja, que cai na lavanderia.','Sacada aberta para a suíte. No alto do vidro, folhas maxim-ar.','Condensadora sobre a bomba de calor, soprando pela veneziana dos fundos, fora do poço de luz.','Tela solar externa no vidro da suíte, lado SO.'])
    y=convencoes(F,x,y+7); norte(F,x+92,y-10,7); escala_grafica(F,x,y+4,50,5)
    y=440+12; K=('mez','lavm','banq','quarto','corr','copa','suite','closet','bans'); tabela(F,30,y-6,[('AMBIENTE DO SUPERIOR',62,'s'),('ÁREA m²',22,'e'),('FORRO m',26,'e')],[(AMB[k][0],f2(AREA[k]),'inclinado' if k=='mez' else f2(AMB[k][3])) for k in K]+[('Soma das áreas internas',f2(sum(round(AREA[k],2) for k in K)),'')])
    notas(F,152,y,252,'Pontos em aberto desta folha',[('!','Laje da faixa, vigas e apoio na parede NE: a calcular. Posição proposta na F-12.'),('!','Guarda-corpo de vidro: definir laminado e fixação para a carga horizontal de norma.'),('!','Lavabo do mezanino sem janela: prever exaustor com duto e porta com veneziana ou folga.'),('!','Suíte com cerca de 32 m² e muito vidro: refazer a carga térmica antes de comprar o ar-condicionado.'),('!','Película espelhada inverte à noite, com luz acesa. Prever cortina.')])
    foto(F,302,190,102,168,'maq-s.jpg','Superior aberto, com móveis, no mesmo sentido da planta.'); return F
def f04():
    R=vista('cob2','y',12,-1,lambda c,m,o:c in('telhado','superior','terreo') and m not in('pelicula',),ate=14,pred=lambda p:p[1]>4.5 or p[0]>7.3)
    F=folha('F-04','Planta da cobertura','Cobertura, calhas e lanternim','1:50'); V=Vista(F,OX,OY,50)
    V.re(-1.20,-.35,4.0,5.55,None,0,'F'); V.re(-.45,5.55,4.0,15.85,None,0,'F'); V.re(4.0,-.35,7.72,15.85,None,0,'F'); V.re(7.72,8.92,8.62,13.35,None,0,'F'); V.re(4.0,-.33,4.28,15.83,None,0,'B')
    V.lote(R['fina']+R['media'],'M',.06); V.lote(R['forte'],'L',.18)
    projecao(V,[(-1.575,-.075),(7.375,-.075),(7.375,8.925),(8.5,8.925),(8.5,13.075),(7.375,13.075),(7.375,15.575),(-.075,15.575),(-.075,5.575),(-1.575,5.575),(-1.575,-.075)],'D')
    for z,n in((3.25,'TR1'),(6.5,'TR2'),(9.5,'TR3'),(13.0,'TR4')): V.ln(-.1,z,7.4,z,'A',.35,'5 1.4 1 1.4'); V.tx(.35,z,n,2.6,'A',dy=-1.2,f='mb',fundo=True)
    for q,xs,tx,t in((1.6,(3.6,.3),2.6,'ÁGUA SO · 22%'),(1.6,(4.7,7.2),5.9,'ÁGUA NE · 8%')):
        for z in(q,11.2): x0,y0=V.p(xs[0],z); x1,y1=V.p(xs[1],z); F.ln(x0,y0,x1,y1,'C',.3); k=1 if x1>x0 else -1; F.po([(x1,y1),(x1-k*3,y1-1.3),(x1-k*3,y1+1.3)],'C',.1,'C'); V.tx(tx,z,t,2.8,'C','m',dy=-2,f='mb',fundo=True)
    V.tx(4.14,10.1,'LANTERNIM 0,90 · abre para NE',2.6,'C','m',rot=-90,dx=1,f='mb',fundo=True)
    for x,z,t,dx,dy,a in((-.25,10.5,'CALHA 150 × 100',-6,0,-90),(7.85,4.5,'CALHA 150 × 100',5,0,-90),(-1.31,2.6,'CALHA EMBUTIDA',5.5,0,-90)): V.tx(x,z,t,2.3,'C','m',rot=a,dx=dx,dy=dy,fundo=True)
    for x,z,t,an in((-.17,15.64,'AP1','s'),(7.47,15.64,'AP2','s'),(-1.31,5.66,'AP3','s')): V.ci(x,z,.06,'C',.3,'B'); V.tx(x,z,t+' Ø100',2.2,'C',an,dx=2,dy=5.2,f='mb',fundo=True)
    V.ci(7.98,14.8,.15,'A',.3); V.tx(7.98,14.8,'chaminé',2.1,'A','m',dy=-5)
    # abertura: básculas motorizadas
    for i in(2,4,6,9): z=-.30+i*1.3+.65; V.no(4.0,z,'B',c='C')
    xl=-1.60; xr=8.62; zt=-.35; zb=15.85
    V.cadeia([zt,5.55,zb],xl,-8,vert=True); V.cadeia([zt,3.25,6.5,9.5,13.0,zb],xl,-15,vert=True); V.cadeia([zt,zb],xl,-22,vert=True); V.cadeia([zt,8.92,13.35,zb],xr,9,vert=True); V.cadeia([zt,zb],xr,16,vert=True)
    V.cadeia([-1.20,4.0,4.28,7.72,8.62],zt,-9); V.cadeia([-1.20,8.62],zt,-16); V.cadeia([-.45,4.0,7.72],zb,9); V.cadeia([-.45,7.72],zb,16)
    u0,u1=V.p(xl,0)[0],V.p(xr,0)[0]; t=V.p(0,zt)[1]; b=V.p(0,zb)[1]; eixos(V,t-27,u0-32,xe=t-19,ze=u0-24); cortes(V,u0-32,u1+22,t-27,b+24)
    # áreas de telha
    inc=lambda f:math.hypot(1,f(1)-f(0)); a1=(4.14+1.2)*5.9*math.hypot(1,.22); a2=(4.14+.45)*10.3*math.hypot(1,.22); a3=3.72*16.2*math.hypot(1,.08); a4=.90*4.43*math.hypot(1,.08); p1,p2,p3=5.34*5.9,4.59*10.3,3.72*16.2+.90*4.43
    x=302; y=notas(F,x,40,102,'Notas da cobertura',['Telha sanduíche BRANCA, com núcleo isolante de 50 mm. O branco e o núcleo cortam o calor antes do forro.','Água SO sobe até o lanternim, com 22%. Água NE tem 8%. Fabricantes de telha trapezoidal costumam pedir mínimo de 5%.','Lanternim de vidro laminado com 4 básculas motorizadas (B), para tirar o ar quente do vão.','Duas calhas aparentes caem 0,5% para o fundo. A calha da garagem fica embutida atrás da parede da viela e tem extravasor.','O telhado cobre a parede da frente com 0,28 m de beiral e o fundo com 0,28 m.','Argila expandida sobre a telha não entrou: pesa, segura água e não supera o núcleo isolante.','Chaminé externa na faixa NE: não fura laje nem telhado.'])
    y=tabela(F,x,y+6,[('ÁREA DE TELHA',46,"s"),("INCLINADA",28,"e"),("EM PLANTA",28,'e')],[('Água SO, sobre a garagem',f2(a1,1),f2(p1,1)),('Água SO, resto',f2(a2,1),f2(p2,1)),('Água NE',f2(a3+a4,1),f2(p3,1)),('Soma, em m²',f2(a1+a2+a3+a4,1),f2(p1+p2+p3,1))])
    y=notas(F,x,y+10,102,'Pontos em aberto',[('!','Sucção de vento nas bordas e no lanternim: calcular pela NBR 6123.'),('!','Calhas com chuva de projeto a confirmar. A embutida precisa de folga maior, porque transborda para dentro.'),('!','Altura da chaminé e distância da divisa: ver regra do condomínio.')]); norte(F,x+92,y+30,7); escala_grafica(F,x,y+12,50,5)
    # níveis
    tabela(F,30,452,[('NÍVEL',78,'s'),('ALTURA m',26,'e')],[('Cumeeira, face de baixo da telha SO',f2(ySO(4))),('Pé do lanternim, telha NE',f2(yNE(4))),('Telha na parede SO (eixo B)',f2(ySO(0))),('Telha na parede NE (eixo D)',f2(yNE(7.3))),('Topo da parede da viela',f2(ySO(-1.5)+.13)),('Topo da chaminé',f2(7.98))],tit='Níveis da cobertura, do piso do térreo')
    notas(F,152,452,252,'Escoamento',[f'Descidas pluviais: AP1 no canto oeste do fundo, AP2 no canto leste do fundo e AP3 no corredor lateral, atrás da garagem. Todas Ø100.','As três seguem enterradas até o filtro, o descarte da primeira chuva e a cisterna do fundo. Ver F-17.','O reforço de fixação da telha vai nas bordas, na cumeeira e nos dois lados do lanternim.'])
    return F
def roda(q,res=90):
    import subprocess; from reportlab.pdfgen import canvas
    TOTAL[0]=24; cv=canvas.Canvas('/tmp/t.pdf')
    for F in q: carimbo(F); E=F.confere(); print(F.cod,len(E)); [print('  ',e) for e in E[:40]]; F.pdf(cv)
    cv.save(); subprocess.run(f'rm -f /tmp/t-*.png; pdftoppm -r {res} -png /tmp/t.pdf /tmp/t; ls /tmp/t-*',shell=True)
if __name__=='__main__':
    import sys; roda([globals()[n]() for n in sys.argv[1:]])
