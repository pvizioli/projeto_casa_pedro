# F-10 a F-14: escada, esquadrias, lajes, telhado e radier
from base import *
from plantas import eixos, marca, moldura, cortes, EIXOX, EIXOZ, C, OX, OY, escada_planta, projecao, vidros_planta, bordas, convencoes
from cortes import corte, HLIVRE, telhas_corte
import pontos as PT
def f10():
    F=folha('F-10','Escada','Escada em L, planta, vistas e degrau','1:25 e 1:10'); e=25
    # planta
    V=Vista(F,40-3.4*40,64,e); 
    F.recorta(40,58,222,212)
    paredes_planta(V,('terreo',),1.2); vidros_planta(V,('terreo',),1.2); F.solta()
    escada_planta(V,9); projecao(V,[(3.59,C.EZ2),(C.EX1,C.EZ2),(C.EX1,C.ZAB),(7.225,C.ZAB)],'N',w=.4); projecao(V,[(3.59,C.FX),(7.225,C.FX)],'N',w=.4)
    b=C.TB['bc']; V.re(b[0],b[2],b[1],b[3],'L',.18); V.tx((b[0]+b[1])/2,(b[2]+b[3])/2,'banco com ar',2.2,'E','m',rot=-90)
    V.cadeia([C.XCH-C.RUN*0,C.EX1,C.EX2],C.EZ2,-.0+0) if False else None
    V.cota(C.XCH,C.EZ2,C.EX1,C.EZ2,6,t='9 pisos de 0,28 = #'); V.cota(C.EX1,C.EZ2+.0,C.EX1,C.ZPE,-6,t='7 pisos de 0,28 = #'); V.cota(C.EX1,C.ZPE,C.EX2,C.ZPE,6); V.cota(3.575,C.EZ2,C.XCH,C.EZ2,6); V.cota(C.EX1,C.EZ1+.45-.45+.12,C.EX2,C.EZ1+.12,0); V.cota(C.EX1+.12,C.EZ1,C.EX1+.12,C.EZ2,0)
    V.cota(4.6,C.EZ2,4.6,C.ZAB,0); V.cota(4.6,C.ZAB,4.6,C.FX,0); V.tx(5.35,2.75,'projeção da faixa do mezanino',2.4,'N','m',fundo=True); V.nivel(6.86,.62,'+1,40'); V.nivel(3.60,.40,'+3,15',lado=1); V.nivel(4.1,3.25,'±0,00')
    titulo(F,34,226,'Planta','sobe 8 espelhos até o patamar e 10 até o mezanino · 1:25',1)
    # vista do lance 2 (parede da frente)
    V=corte(F,228-3.42*40,300,e,'z',1.0,-1,mv=False,jan=(3.42,7.46,-.12,5.75))
    V.cadeia([0,C.YPAT,P2,P2+1.05],7.46,5,vert=True); V.cadeia([0,1.0,2.0,P2,5.0,5.60],7.46,12,vert=True); V.cadeia([3.575,C.XCH,C.EX1,C.EX2],-.12,6); V.tx(5.05,2.62,'10 espelhos de 17,5',2.4,'E','m',rot=32.0,fundo=True)
    titulo(F,228,320,'Lance 2, junto ao janelão','vista de dentro da sala para a frente · 1:25',2)
    # vista do lance 1 (corte x=6.2 olhando NE)
    V=corte(F,46+.12*40,418,e,'x',6.2,1,u=(-1.3,16.4),mv=False,jan=(-.12,3.78,-.12,4.4)); V.cadeia([0,C.YPAT,P2,P2+1.05],3.78,8,vert=True); V.cadeia([0,FC,3.0,P2],3.78,16,vert=True); V.cadeia([C.EZ1,C.EZ2,C.ZAB,C.ZPE,C.FX],-.12,6)
    zq=C.ZAB+.04; yq=FC-HLIVRE; V.cota(zq+.06,yq,zq+.06,FC,0,c='N')
    titulo(F,34,440,'Lance 1, junto à área de luz',f'olhando para NE · altura livre mínima de {f2(HLIVRE,3)} m sob a borda da faixa · 1:25',3)
    # degrau 1:10
    e=10; V=Vista(F,258,406,e,1,-1); sl=C.DH/C.RUN
    V.po([(-.02,-.09),(1.12,-.09+1.14*sl),(1.12,-.31+1.14*sl),(-.02,-.31)],'A',.3,'S'); 
    for i in range(4): x,y=i*C.RUN,i*C.DH; V.re(x-.015,y-.045,x+C.RUN+.02,y,'L',.3,'P'); V.hre(x-.015,y-.045,x+C.RUN+.02,y,'L',20,1.0,.08); V.re(x+.02,y-.065,x+C.RUN,y-.045,'A',.25,'F')
    V.cota(2*C.RUN,2*C.DH,3*C.RUN,2*C.DH,-9-0); V.cota(0,0,0,C.DH,-7); F.ln(*V.p(0,C.DH),*V.p(C.RUN,C.DH),'D',.07)
    F.ln(*V.p(1.0,.505),350,372,'T',.12) ; F.tx(351,373,'piso de madeira, 45 mm',2.4,'E'); F.ln(*V.p(1.0,.40),372,402,'T',.12) if False else F.tx(374,388,'longarina de aço, 2 por lance',2.3,'A','m',f='mm'); F.tx(374,392,'referência 12 × 220 mm',2.2,'A','m')
    titulo(F,238,444,'Degrau','piso vazado sobre duas longarinas, sem espelho cheio · 1:10',4)
    y=tabela(F,34,462,[('CONTA DA ESCADA',86,'s'),('VALOR',34,'e'),('REFERÊNCIA',66,'s')],[('Desnível entre pisos',f2(P2)+' m',''),('Espelhos','18 × 17,5 cm','até 18 cm'),('Piso',f2(C.RUN*100,0)+' cm','mínimo 25 cm'),('2 espelhos + 1 piso',f2(2*C.DH+C.RUN)+' m','0,60 a 0,65 (art. 37)'),('Largura','0,90 m','mínimo 0,90 (art. 66)'),('Patamar','0,90 × 0,90 m','igual à largura'),('Altura livre mínima',f2(HLIVRE,3)+' m','2,00 m ou mais'),('Guarda-corpo','1,05 m','a confirmar na norma')],fs=2.4,h=4.4)
    F.tx(34,y+4.5,'Artigos do Código Sanitário Estadual de SP (Decreto 12.342/78). Confirmar o código do município.',2.2,'E')
    notas(F,238,462,166,'Pontos em aberto',[('!','Longarinas, patamar e apoios: dimensionar. O patamar desce em três montantes no radier.'),('!','Degrau vazado com espelho aberto de 13 cm: confirmar limite para criança, 11 cm em guarda-corpo.'),('!','Escada encostada no janelão J1: vidro laminado e proteção na altura do patamar.'),('!','Fixação do lance 2 na laje da faixa: ligação com VM2 e com a borda.')],fs=2.45); return F
# ---------------------------------------------------------------- esquadrias
def catalogo():
    D={}
    for w in casa.PAR:
        for v in w['vaos']:
            i=v.get('id')
            if not i or i=='BV' and False: continue
            top=w['yb'](min(w['x1'],w['x2'])+.1)
            if v['y0']>=top-.01 or v['y1']<=w['ya']+.05: continue
            k=(i,round(v['b']-v['a'],3)); amb_=(round((w['x1']+w['x2'])/2,1),round((w['z1']+w['z2'])/2,1)); D.setdefault(i,{}); chave=(round(v['b']-v['a'],3),round(v['y1']-v['y0'],3)); pos=(round(w['x1']+(w['x2']-w['x1'])/w['L']*v['a'],2),round(w['z1']+(w['z2']-w['z1'])/w['L']*v['a'],2),round(v['y0'],2)); D[i].setdefault(chave,dict(v=v,pos=set()))['pos'].add(pos)
    MU=P2+1.02; J=dict(v=1,h=[5.05],y0=MU,y1=GES)
    D['J13']={(2.36,round(GES-MU,3)):dict(v=dict(J,a=0,b=2.36,n=2,ab=((1,1),),id='J13'),pos={(0,13,MU),(7.3,13,MU)})}; D['J14']={(7.45,round(GES-MU,3)):dict(v=dict(J,a=0,b=7.45,n=5,ab=((0,1),(2,1),(4,1)),id='J14'),pos={(0,15.5,MU)})}
    return D
ONDE=dict(J1='Frente, sala e faixa',J2='Frente, mezanino',J3='NE, sob a faixa',J4='NE, faixa',J5='NE, vão duplo',J6='NE, vão duplo',J7='SO, quarto',J8='Banheiros e lavabo',J9='NE, cozinha',J10='NE, banho da suíte',J11='Lavabo do mezanino',J12='Lavanderia, fundo',J13='Sacada, lados SO e NE',J14='Sacada, fundo',J15='Banho da suíte',P1='Entrada',P2='Garagem para corredor',P3='Garagem para flex',P4='Lavabo do térreo',P5='Banho da varanda',P6='Lavanderia',P7='Lavabo do mezanino',P8='Quarto',P9='Suíte',P10='Banho do quarto',P11='Banho da suíte',PB1='Cozinha para varanda',BV='Sobre P8 e P9',V1='Vão da lavanderia',V2='Vão do closet',VZ='Área técnica, fundo')
TIPO=dict(J1='1 maxim-ar embaixo, 3 no alto, resto fixo',J2='4 folhas, 2 maxim-ar',J3='fixo laminado',J4='fixo, 1 maxim-ar no alto',J5='porta de abrir com fixo acima',J6='fixo, 1 maxim-ar no alto',J7='correr, 2 folhas',J8='maxim-ar, vidro fosco',J9='maxim-ar',J10='maxim-ar, vidro fosco',J11='fixo, vidro fosco',J12='maxim-ar',J13='fixo, 1 maxim-ar no alto',J14='fixo, 3 maxim-ar no alto',J15='fixo, 2 folhas',PB1='correr, 4 folhas',BV='aletas fixas, passa ar',V1='sem folha',V2='sem folha',VZ='veneziana de aletas')
def desenha_esq(F,x,y,v,i,esc=50):
    """y = linha do peitoril no papel"""
    e=1000/esc; w=(v['b']-v['a'])*e; h=(v['y1']-v['y0'])*e; F.re(x,y-h,x+w,y,'L',.3,'B' if v.get('v') else None); F.re(x+.8,y-h+.8,x+w-.8,y-.8,'L',.1)
    n=v.get('n') or (max(1,round((v['b']-v['a'])/1.15)) if v.get('v') else 1); L=[v['y0'],*sorted(v.get('h',[])),v['y1']]
    for k in range(1,n): F.ln(x+w*k/n,y-h,x+w*k/n,y,'L',.2)
    for q in L[1:-1]: F.ln(x,y-(q-v['y0'])*e,x+w,y-(q-v['y0'])*e,'L',.2)
    A={tuple(q) for q in v.get('ab',())}|{(k,0) for k in v.get('bas',())}
    if i in('J8','J9','J10','J12'): A={(0,0)}
    for k,j in A:
        a,b=x+w*k/n,x+w*(k+1)/n; t,s=y-(L[j+1]-v['y0'])*e,y-(L[j]-v['y0'])*e; F.po([(a,s),((a+b)/2,t),(b,s)],'N',.16,None,'1.2 .7',False)
    for k,j in v.get('giro',()): a,b=x+w*k/n,x+w*(k+1)/n; t,s=y-(L[j+1]-v['y0'])*e,y; F.po([(b,t),(a,(t+s)/2),(b,s)],'N',.16,None,'1.2 .7',False)
    if v.get('corr'):
        for k in range(n): a=x+w*(k+.5)/n; d=1 if k%2==0 else -1; F.ln(a-2,y-h/2,a+2,y-h/2,'N',.2); F.po([(a+d*2,y-h/2),(a+d*1,y-h/2-.6),(a+d*1,y-h/2+.6)],'N',.1,'N')
    if i[0]=='P' and i!='PB1': F.po([(x+w,y-h),(x,y-h/2),(x+w,y)],'A',.14,None,'1.2 .7',False)
    if i in('BV','VZ'):
        q=y-h+1.4
        while q<y-1: F.ln(x+.8,q,x+w-.8,q,'L',.1); q+=1.4
def f11():
    F=folha('F-11','Esquadrias','Quadro de janelas, portas e vãos','1:50'); D=catalogo(); esc=50; nm=sorted([k for k in D if k[0]=='J'],key=lambda k:int(k[1:]))
    Lin=[]; tot=0
    x=34; y=150; hmax=0
    ordem=[['J1','J3','J4','J5','J6','J13'],['J14','J2','J7','PB1'],['J8','J9','J10','J11','J12','J15','BV','VZ','P1','P3','P4','P7','P9']]; base=[150,214,274]
    for lin,y in zip(ordem,base):
        x=34; itens=[(i,ch,d) for i in lin for ch,d in sorted(D[i].items(),reverse=True)]; W_=sum(ch[0]*20 for _,ch,_ in itens); gap=min(16,(366-W_)/max(1,len(itens)-1))
        for i,ch,d in itens:
            v=d['v']; w=ch[0]*20; desenha_esq(F,x,y,v,i); etq=i; F.tx(x+w/2,y+7.6,etq,2.8,'C' if i[0]=='J' else 'A','m',f='mb')
            F.ln(x,y+2,x+w,y+2,'D',.12); [F.ln(q-.6,y+2.6,q+.6,y+1.4,'D',.2) for q in(x,x+w)]; F.tx(x+w/2,y+4.6,fm(ch[0]),1.9,'D','m'); F.tx(x-1.1,y-ch[1]*10,fm(ch[1]),1.9,'D','m',rot=-90); x+=w+gap
    titulo(F,34,46,'Vistas por fora','triângulo tracejado: folha que abre, com as dobradiças no vértice do lado fixo · 1:50')
    LJ=[];LP=[]
    for i in [*nm,'PB1','P1','P2','P3','P4','P5','P6','P7','P8','P9','P10','P11','BV','V1','V2','VZ']:
        for ch,d in sorted(D[i].items(),reverse=True):
            y0=sorted(p[2] for p in d['pos']); pe=[q-(P2 if q>=P2-.01 else 0) for q in y0]; q=len(d['pos']); a=ch[0]*ch[1]*q
            l=(i,str(q),fm(ch[0]),fm(ch[1]),fm(pe[0]) if len({round(z,2) for z in pe})==1 else ' e '.join(sorted({fm(z) for z in pe})),f2(a),TIPO.get(i,'abrir, 1 folha'),ONDE.get(i,''))
            (LJ if d['v'].get('v') else LP).append(l)
    col=[('COD.',14,'s'),('QTD',11,'e'),('LARG.',16,'e'),('ALT.',16,'e'),('PEITORIL',21,'e'),('ÁREA m²',19,'e')]
    y1=tabela(F,34,296,[*col,('ABERTURA',72,'s'),('LOCAL',46,'s')],LJ,tit='Janelas e portas de vidro',fs=2.3,h=4.1); F.tx(34,y1+4.4,f'Vidro no total: {f2(sum(float(l[5].replace(",",".")) for l in LJ),1)} m². Peitoril contado do piso do pavimento.',2.3,'E')
    tabela(F,262,296,[('COD.',14,'s'),('QTD',11,'e'),('LARG.',15,'e'),('ALT.',14,'e'),('ABERTURA',40,'s'),('LOCAL',48,'s')],[(l[0],l[1],l[2],l[3],l[6],l[7]) for l in LP],tit='Portas e vãos',fs=2.3,h=4.1)
    # luz natural por ambiente
    ar=lambda i,n=None:sum(k[0]*k[1]*(n or len(d['pos'])) for k,d in D[i].items())
    j8=[k for k in D['J8']][0]; J8=j8[0]*j8[1]
    IL_=[('Estar, vão e faixa','J1, J3 a J6',ar('J1')+ar('J3')+ar('J4')+ar('J5')+ar('J6'),AREA['estar']+FAIXA_M2),('Cozinha e jantar','PB1, J9',ar('PB1')+ar('J9'),AREA['coz']),('Mezanino, parte antiga','J2',ar('J2'),AREA['mez']-FAIXA_M2),('Quarto','J7',ar('J7'),AREA['quarto']),('Suíte + sacada','J13, J14',ar('J13')+ar('J14'),AREA['suite']),('Banho do quarto','J8',J8,AREA['banq']),('Banho da suíte','J10',ar('J10'),AREA['bans']),('Banho da varanda','J8',J8,AREA['bant']),('Lavabo do térreo','J8',J8,AREA['lavt'])]
    y2=tabela(F,262,392,[('LUZ NATURAL',44,'s'),('VIDRO m²',22,'e'),('PISO m²',22,'e'),('RELAÇÃO',22,'e'),('REF. 1/8',32,'e')],[(a,f2(g),f2(p),f'{f2(g/p*100,0)} %','atende' if g/p>=.125 else 'abaixo') for a,b,g,p in IL_],tit='Vidro sobre área de piso',fs=2.3,h=4.1)
    notas(F,34,y1+16,215,'Notas',['Vidro laminado no J1, J3, J5, J13, J14 e em todo vidro até o piso ou junto da escada.','Película espelhada só no superior: parte alta do J1, J13 e J14.','Tela solar externa recolhida em caixa sobre o J1 e no lado SO da sacada.','P1, P2 e P3 com vedação. P7 precisa de folga embaixo para o exaustor puxar ar.'],fs=2.45)
    notas(F,262,y2+9,142,'Pontos em aberto',[('!','Medidas de vão de obra. O fabricante confirma folgas e contramarco.'),('!','J1 com 4,60 m de altura e J5 com 4,85 m: montantes, vento e transporte a calcular.'),('!','J2 soma 2,40 m² para o mezanino antigo. A faixa aberta ajuda com a luz do J1 e do J4.' ),('!','Banheiros: conferir a área mínima de abertura do município, e o afastamento de 1,50 m das janelas para a divisa.')],fs=2.45); return F
# ---------------------------------------------------------------- lajes e vigas da faixa
def f12():
    F=folha('F-12','Lajes e vigas','Forma do piso superior e estrutura da faixa','1:50'); V=Vista(F,OX,OY,50); paredes_planta(V,('terreo',),2.95); 
    Z=[('L1',-1.425,3.425,.075,5.425,'garagem',5.0,'x'),('L2',.075,3.59,5.575,7.70,'quarto e corredor',3.5,'x'),('L3',.075,7.225,7.70,12.925,'quarto, copa e suíte',7.30,'x'),('L5',.075,7.225,13.075,15.42,'sacada',2.50,'z'),('L6',7.375,8.38,9.075,12.925,'área técnica',1.14,'x')]
    V.po([(3.59,C.EZ2),(C.EX1,C.EZ2),(C.EX1,C.ZAB),(7.225,C.ZAB),(7.225,C.FX),(3.59,C.FX)],'N',.35); V.hach([(3.59,C.EZ2),(C.EX1,C.EZ2),(C.EX1,C.ZAB),(7.225,C.ZAB),(7.225,C.FX),(3.59,C.FX)],'N',45,3.2,.07); V.re(3.59,.075,C.XCH,C.EZ2,'N',.2)
    for n,a,b,c_,d,t,vao,s in Z:
        V.re(a,c_,b,d,'D',.15); mx,mz=(a+b)/2,(c_+d)/2; F.ln(*V.p(mx if s=='z' else a+.15,mz if s=='x' else c_+.15),*V.p(mx if s=='z' else b-.15,mz if s=='x' else d-.15),'D',.2); V.tx(mx,mz,n,3.6,'T','m',dy=-2.4,f='ab',fundo=True); V.tx(mx,mz,t,2.3,'E','m',dy=4,fundo=True)
    V.tx(4.9,1.9,'L4',3.6,'N','m',f='ab',fundo=True); V.tx(4.9,1.9,'faixa nova',2.3,'N','m',dy=3.6,fundo=True)
    V.po([(3.59,3.55),(7.225,3.55),(7.225,7.69),(3.59,7.69)],'D',.1); V.ln(3.59,3.55,7.225,7.69,'D',.1); V.ln(3.59,7.69,7.225,3.55,'D',.1); V.tx(5.4,5.6,'VÃO',3,'E','m',f='a',fundo=True)
    viga=lambda x1,z1,x2,z2,n,dx=0,dy=-1.4,rot=0:(V.ln(x1,z1,x2,z2,'A',.9),V.tx((x1+x2)/2,(z1+z2)/2,n,2.5,'A','m',rot=rot,dx=dx,dy=dy,f='mb',fundo=True))
    viga(3.5,C.VMZ[0],7.3,C.VMZ[0],'VM1',dy=4); viga(3.5,C.VMZ[1],7.3,C.VMZ[1],'VM2',dx=-18,dy=4); viga(C.EX1-.06,C.EZ2+.05,C.EX1-.06,C.VMZ[1],'VM3',dx=-1.6,rot=-90); viga(3.5,C.EZ2+.05,C.EX1-.06,C.EZ2+.05,'VM4',dy=4); viga(-1.42,0,3.42,0,'VM5 · frente da garagem',dy=4.4); viga(0,C.VBC[0],7.3,C.VBC[0],'VM6 · borda do quarto e da copa',dy=4.4); viga(C.VBC[1],5.5,C.VBC[1],C.VBC[0],'VM7',dx=-1.6,rot=-90) 
    for k,x in enumerate((.9,2.73,4.57,6.4)): V.ln(x,11.2,x,13.075,'A',.5,'2 1.2'); viga(x,13.075,x,15.42,f'VB{k+1}',dx=-1.6,rot=-90)
    V.re(7.3-.05,C.VMZ[1]-.05,7.3+.05,C.VMZ[1]+.05,'N',.3,'N'); V.tx(7.3,C.VMZ[1],'PM1',2.3,'N',dx=3,dy=1,f='mb')
    for i,q in enumerate(((1.25,2.03),(2.17,3.30),(3.70,4.75))): V.re(7.42,q[0],7.50,q[1],None,0,'C')
    V.tx(7.62,4.2,'vidros embaixo',2,'C',rot=90)
    xl=-1.575; xr=8.5; zt=-.075; zb=15.575; V.cadeia([zt,C.EZ2+.05,C.VMZ[1],C.VMZ[0],5.5,7.70,9.0,13.0,zb],xl,-8,vert=True); V.cadeia([zt,5.5,13.0,zb],xl,-15,vert=True); V.cadeia([-1.5,3.5,C.EX1-.06,7.3,8.44],zt,-10); V.cadeia([-1.5,0,3.5,7.3,8.44],zt,-17); V.cadeia([0,.9,2.73,4.57,6.4,7.3],zb,10)
    u0,u1=V.p(xl,0)[0],V.p(xr,0)[0]; t=V.p(0,zt)[1]; eixos(V,t-28,u0-25,xe=t-20,ze=u0-17)
    x=296; y=tabela(F,x,42,[('PEÇA',17,'s'),('ONDE',57,'s'),('VÃO m',20,'e')],[('L1','laje da garagem','5,00'),('L2','quarto e corredor','3,59'),('L3','sobre a cozinha',f2(7.3)),('L4','faixa nova','ver VM'),('L5','sacada em balanço','2,50'),('L6','área técnica','1,14'),('VM1','borda do vão','3,80'),('VM2','borda do recorte','3,80'),('VM3','lateral da abertura',f2(C.VMZ[1]-C.EZ2-.05,3)),('VM4','frente da faixa',f2(C.EX1-.06-3.5,3)),('VM5','frente da garagem','5,00'),('VM6','borda do quarto e da copa',f2(7.3)),('VM7','lateral do corredor',f2(C.VBC[0]-5.5)),('VB1 a 4','balanço, passo 1,83','2,50'),('PM1','apoio de VM2 no caixilho','')],tit='Vãos entre eixos')
    y=notas(F,x,y+8,108,'O que está proposto',['Paredes Monolev do perímetro e da garagem recebem as lajes.','VM1 e VM2 vão da parede da garagem até a parede NE, no espaço de 0,28 m entre laje e forro.','VM2 cai no montante entre os dois vidros J3. Por isso o apoio PM1, embutido no caixilho.','VM1 cai em trecho cheio de 0,40 m, entre J3 e J5.','VM3 e VM4 fecham a abertura da escada e apoiam em VM2.','VM6 atravessa a casa e segura as lajes L2 e L3 junto ao vão. VM7 liga a parede da garagem a VM6.','VM5, VM6 e VB1 a VB4 já existiam na Revisão 01.'])
    # diagrama de cargas
    q=2.3+1.0+1.5; tr=(C.VMZ[0]-C.VMZ[1])/2+(C.VMZ[1]-C.EZ2-.05); w=q*tr; Lv=3.8; M=w*Lv**2/8; R=w*Lv/2
    y=notas(F,x,y+7,108,'Pontos em aberto',[('!','Tudo nesta folha é posição e vão. Nenhum perfil, armadura ou ligação foi calculado.'),('!','L3 vence 7,30 m sem apoio no meio, carregando paredes leves, banheiro e boiler ao lado. É o ponto mais pesado da casa.'),('!','VM6 vence 7,30 m e recebe VM7 no meio: deve ser a viga mais carregada. Ver se cabe em 0,28 m ou se desce até o forro.'),('!','VB1 a VB4: definir quanto entram na laje para segurar o balanço, com telhado e vidro na ponta.'),('!','Resistência das paredes Monolev sob VM1, VM2, VM5 e TR1: pedir ao fabricante ou prever pilares.'),('!','Vibração da faixa e da laje L3 ao caminhar.')])
    y0=446; F.tx(34,y0,'CARGAS PARA CONVERSAR, NÃO PARA EXECUTAR',3.2,'T',f='a'); F.ln(34,y0+1.3,226,y0+1.3,'L',.2)
    tabela(F,34,y0+4,[('CARGA NA FAIXA',98,'s'),('kN/m²',22,'e'),('ORIGEM',72,'s')],[('Laje de vigota com EPS, 0,15 m','2,3','peso típico, a confirmar'),('Piso, regularização e forro','1,0','estimativa'),('Uso residencial','1,5','NBR 6120, a confirmar'),('Soma',f2(q,1),''),('Largura adotada para VM2',f2(tr)+' m','metade de um lado, tudo do outro'),('Carga por metro em VM2',f2(w,1)+' kN/m','conta simples'),('Momento no meio do vão',f'≈ {f2(M,0)} kN·m','viga biapoiada de 3,80 m'),('Reação em cada apoio',f'≈ {f2(R,0)} kN','por apoio')])
    notas(F,240,y0+0,164,'Leitura',['Ordem de grandeza sem coeficientes de segurança. Serve para escolher o tipo de solução e checar o espaço no forro.','VM2 foi contada com todo o trecho da frente, para cobrir o que chega por VM3 e VM4. Falta somar guarda-corpo, escada e carga horizontal.','A parede NE recebe TR1 em z = 3,25 e VM1 em z = 3,45, quase no mesmo ponto, ao lado dos vidros J3 e J4.','Sondagem do solo e lençol freático ainda não existem. A fundação depende deles.']); escala_grafica(F,250,536,50,5); return F
# ---------------------------------------------------------------- telhado
def f13():
    F=folha('F-13','Estrutura do telhado','Treliças, terças e lanternim','1:25, 1:50 e 1:75'); e=25
    V=corte(F,60,376,e,'z',3.30,-1,mv=False,jan=(-.25,7.85,5.25,7.75)); x0,y0=V.p(0,0)
    # vãos da treliça
    for x,n in((1.33,'T1'),(2.66,'T2'),(3.93,'T3'),(5.0,'T4'),(6.0,'T5')): V.tx(x,topo(x) if x<4 else yNE(x),n,2.5,'A','m',dy=-6.5,f='mb',fundo=True)
    V.cadeia([0,1.33,2.66,3.93,5.0,6.0,7.3],5.25,6); V.cadeia([0,4.0,7.3],5.25,13); V.cadeia([ySO(0)-.145-.4,ySO(0)],-.25,-6,vert=True); V.cadeia([yNE(4),ySO(4)],7.85,5,vert=True); 
    V.tx(2.2,ySO(2.2)-.98,'água SO, 22%',2.4,'E','m',rot=-12.4,fundo=True); V.tx(5.7,yNE(5.7)-.72,'água NE, 8%',2.4,'E','m',rot=4.6,fundo=True); V.tx(4.55,7.2,'lanternim 0,90',2.4,'C')
    titulo(F,34,46,'Treliça TR1, corte perto de z = 3,25','altura 0,40 · TR1 a TR4 iguais · 1:25',1)
    # planta das terças
    V=Vista(F,60,206,75)
    V.re(-.075,-.075,7.375,15.575,'D',.15,None,'2 1')
    for z,n in((3.25,'TR1'),(6.5,'TR2'),(9.5,'TR3'),(13.0,'TR4')): V.ln(0,z,7.3,z,'A',.7); V.tx(7.3,z,n,2.6,'A',dx=2,dy=1,f='mb')
    V.ln(0,15.42,7.3,15.42,'A',.5,'3 1.2'); V.tx(7.3,15.42,'QT',2.6,'A',dx=2,dy=1,f='mb')
    for x,n in((1.33,'T1'),(2.66,'T2'),(3.93,'T3'),(5.0,'T4'),(6.0,'T5')): V.ln(x,.08,x,15.42,'L',.35); V.tx(x,.08,n,2.3,'L','m',dy=-3.6,f='mb')
    for a,b in((.1,3.2),(9.55,12.95)): V.ln(.2,a,3.8,b,'D',.2,'1.5 1'); V.ln(.2,b,3.8,a,'D',.2,'1.5 1')
    V.cadeia([0,3.25,6.5,9.5,13.0,15.42],0,-9,vert=True); V.cadeia([0,15.42],0,-16,vert=True); V.cadeia([0,1.33,2.66,3.93,5.0,6.0,7.3],15.575,7)
    titulo(F,34,432,'Terças em planta','5 linhas de Ue 100 · contraventamento em X nos dois vãos tracejados · 1:75',2)
    # seção 1:1 da terça
    e=1.5; x,y=200,212; h,b_,d,t=100/e,50/e,17/e,2/e; F.po([(x+b_,y+d),(x+b_,y),(x,y),(x,y+h),(x+b_,y+h),(x+b_,y+h-d),(x+b_-t,y+h-d),(x+b_-t,y+h-t),(x+t,y+h-t),(x+t,y+t),(x+b_-t,y+t),(x+b_-t,y+d)],'L',.3,'F')
    def ct(a,b,z,txt,ho=True):
        if ho: F.ln(a,z,b,z,'D',.13); [F.ln(q-.7,z+.7,q+.7,z-.7,'D',.25) for q in(a,b)]; F.tx((a+b)/2,z-1,txt,2.4,'D','m')
        else: F.ln(z,a,z,b,'D',.13); [F.ln(z-.7,q+.7,z+.7,q-.7,'D',.25) for q in(a,b)]; F.tx(z-1,(a+b)/2,txt,2.4,'D','m',rot=-90)
    ct(x,x+b_,y-4,'50 mm'); ct(y,y+h,x-4,'100 mm',False); ct(y+h-d,y+h,x+b_+6,'17',False); F.tx(x+b_/2+2,y+h/2,'chapa 2,00',2.4,'E','m')
    titulo(F,190,298,'Terça Ue 100 × 50 × 17 × 2,00','aço ZAR 250, zinco Z275 · escala 1:1,5',3)
    xx=262; y=tabela(F,xx,196,[('CONTA HERDADA DA REVISÃO 01',86,'s'),('VALOR',56,'s')],[('Carga da telha','15 kgf/m²'),('Estrutura','14 kgf/m²'),('Forro','12 kgf/m²'),('Sobrecarga','25 kgf/m²'),('Sucção de vento usada','até 90 kgf/m²'),('Influência máxima da treliça','3,25 m'),('Carga na treliça','≈ 179 kgf/m'),('Momento na treliça','≈ 1.192 kgf·m'),('Força no banzo','≈ 3,0 tf'),('Arrancamento por apoio','≈ 720 kgf'),('Terça no vão de 3,50','flecha 9 mm, L/388')],tit='Números para conferir')
    F.par(xx,y+4.6,'Contas preliminares da Revisão 01, sem responsável técnico. A geometria do telhado não mudou, mas o engenheiro precisa refazer tudo com o vento do local.',142,2.35,'A')
    y=notas(F,xx,y+16,142,'Como está desenhado',['Treliças de tubo: banzos 50 × 50 × 2 e diagonais 30 × 30 × 2, soldadas na fábrica e galvanizadas inteiras.','Apoio nas paredes por cinta de coroamento, chapa 200 × 200 × 8 e dois chumbadores M16.','Ligações na obra só com parafuso. Solda queima o zinco.','Terças contínuas de 15,42 m, emenda sempre sobre treliça.','TR4 segura o trecho onde a parede saiu. QT é o quadro de topo sobre o vidro da sacada.','Montantes do lanternim a cada 1,30 m.','Forro de madeira pendurado nas terças: passar a fiação antes de fechar.'])
    notas(F,190,428,214,'Pontos em aberto',[('!','Dimensionar treliças, terças e apoios pelas NBR 8800, 14762 e 6123.'),('!','QT apoia na ponta do balanço de 2,50 m: a deformação da laje chega no vidro.'),('!','O degrau do lanternim muda o caminho da força na treliça. Conferir o nó entre as duas águas.'),('!','A telha com núcleo isolante, as básculas motorizadas e as telas externas mudam o peso. Atualizar.'),('!','TR1 chega à parede NE sobre a ponta do vidro J4, a 5 cm do trecho cheio. Prever verga ou pilar.')])
    escala_grafica(F,110,430,75,5)
    # corte longitudinal do telhado: posição das treliças
    V=corte(F,66,528+106,50,'x',6.6,1,u=(-1.3,16.4),mv=False,jan=(-.5,16.0,5.3,6.75)); V.cadeia([-.35,0,3.25,6.5,9.5,13.0,15.42,15.85],5.3,7)
    for z,n in((3.25,'TR1'),(6.5,'TR2'),(9.5,'TR3'),(13.0,'TR4'),(15.42,'QT')): V.tx(z,6.75,n,2.5,'A','m',dy=-1.5,f='mb')
    titulo(F,34,546,'Corte do telhado pela água NE','x = 6,60 · 1:50',4); return F
# ---------------------------------------------------------------- radier
def furos():
    """tudo que atravessa ou fica dentro do radier: (código, nome, x, z, diâmetro)"""
    cxp=PT.cxp; O=[('R1','Vaso do lavabo do térreo',.95,5.85,'Ø100'),('R2','Vaso do banheiro da varanda',1.18,12.55,'Ø100'),('R3','Ralo linear do banheiro da varanda',.76,11.24,'Ø50'),('R4','Lavatório do lavabo do térreo',.12,6.50,'Ø40'),('R5','Lavatório do banheiro da varanda',.12,11.90,'Ø40'),('R6','Esgoto da pia da ilha',cxp,10.65,'Ø50'),('R7','Ventilação do sifão da ilha',cxp+.20,10.65,'Ø40'),('R8','Água fria e quente da ilha',cxp-.20,10.65,'2 × 20'),('R9','Elétrica do cooktop',PT.cxc,10.65,'Ø32'),('R10','Tomadas da ilha',4.80,10.65,'Ø25'),('R11','Lavanderia, máquina e tanque',8.25,11.30,'Ø50'),('R12','Lava-louças',7.10,10.60,'Ø50'),('R13','Queda TQ1, canto da garagem',*PT.TQ1,'Ø100'),('R14','Queda TQ2',*PT.TQ2,'Ø100'),('R15','Ar, subida no banco',3.77,2.50,'Ø200'),('R16','Dreno do jardim de inverno',7.90,3.60,'Ø50'),('R17','Pia da varanda',5.97,13.30,'Ø50')]
    return O
def f14():
    F=folha('F-14','Radier e pontos sem retorno','Fundação, furos e passagens','1:50'); V=Vista(F,OX,OY,50); 
    RD=[(-1.575,-.075),(7.375,-.075),(7.375,8.925),(8.5,8.925),(8.5,13.075),(7.375,13.075),(7.375,15.6),(-.075,15.6),(-.075,5.575),(-1.575,5.575)]; V.po(RD,'L',.5,'F')
    paredes_planta(V,('terreo',),.05,modo='leve'); V.re(7.42,14.30,8.42,15.30,'A',.25,'S'); V.tx(7.92,14.85,'base da',2,'A','m',dy=-1); V.tx(7.92,14.85,'churrasq.',2,'A','m',dy=2)
    for x,z in((C.EX1+.04,C.EZ2-.04),(C.EX1+.04,C.EZ1+.04),(C.EX2-.04,C.EZ1+.04)): V.re(x-.05,z-.05,x+.05,z+.05,'A',.2,'A')
    V.re(C.EX1,C.ZPE-.12,C.EX2,C.ZPE+.02,'A',.25,'S'); V.tx(6.75,3.2,'apoio da escada',2.1,'A','m',fundo=True)
    for t in(C.T_NE,C.T_EN):
        P=[V.p(p[0],p[2]) for p in t if p[2]<16.1]; F.po(P,'N',4.0,None,None,False,.25); F.po(P,'N',.3,None,'3 1.2',False)
    V.tx(5.65,7.2,'2 tubos Ø200 sob o radier',2.4,'N','m',rot=-90,fundo=True,dx=.9)
    for r in PT.HID:
        if r['q']=='ESG':
            for q in r['rts']:
                if q['f']=='t': F.po([V.p(p[0],max(p[1],-.5)) for p in q['p']],'R',.4,None,None if r['id']!='H05' else '2 1',False)
        if r['id']=='H04': F.po([V.p(*p) for p in r['rts'][0]['p']],'C',.35,None,None,False)
    for r in PT.ELE:
        if r['id'] in('C06','C13'): F.po([V.p(*p) for p in r['rts'][0]['p']],'A',.35,None,'1.5 .8',False)
    of={'R6':(0,-4.5),'R7':(4.5,4.5),'R8':(-5.5,4),'R9':(-1,-5),'R10':(5,-3),'R1':(5,1),'R4':(-5,-2),'R5':(-6,0),'R3':(5,-3),'R2':(5,3),'R13':(5,-3),'R15':(-6,-3),'R14':(-6,-2),'R12':(-6,2),'R11':(6.5,2),'R16':(5,3),'R17':(5,4)}
    for c_,n,x,z,d in furos(): X,Y=V.p(x,z); r_=2 if '200' in d else 1.2; F.ci(X,Y,r_,'R' if c_ in('R1','R2','R3','R4','R5','R6','R7','R11','R12','R13','R14','R16','R17') else 'N' if c_=='R15' else 'C' if c_=='R8' else 'A',.35,'P'); dx,dy=of.get(c_,(5,0)); F.ln(X,Y,X+dx*.7,Y+dy*.7,'T',.1); F.tx(X+dx,Y+dy+.8,c_,2.3,'T','m',f='mb',fundo=True)
    for a in ('CI1','CI2','CI3','CG','CIN'):
        x,z=getattr(PT,a); V.re(x-.25,z-.25,x+.25,z+.25,'R',.3,'P'); V.tx(x,z,{'CIN':'CI NE'}.get(a,a),2,'R','m',dy=.7,f='mb',livre=True)
    xl=-1.575; xr=8.5; zt=-.075; zb=15.6; V.cadeia([zt,5.575,13.075,zb],xl,-8,vert=True); V.cadeia([zt,zb],xl,-15,vert=True); V.cadeia([zt,8.925,13.075,zb],xr,9,vert=True); V.cadeia([xl,-.075,7.375,xr],zt,-10); V.cadeia([xl,xr],zt,-17); u0=V.p(xl,0)[0]; t=V.p(0,zt)[1]; eixos(V,t-28,u0-25,xe=t-20,ze=u0-17)
    x=296; y=tabela(F,x,42,[('FURO',12,'s'),('O QUE É',48,'s'),('x',15,'e'),('z',15,'e'),('BITOLA',18,'e')],[(a,b,f2(p),f2(q),d) for a,b,p,q,d in furos()],tit='Pontos sem retorno, dos eixos B e 1',fs=2.25)
    y=F.par(x,y+4.6,'x conta do eixo B para NE. z conta do eixo 1 para o fundo. Valores em metros, tirados do modelo.',108,2.3,'E')
    y=notas(F,x,y+5,108,'Ordem de obra proposta',['Sondagem e projeto da fundação.','Escavar tubo canadense, cisterna e reserva. Drenar se houver água.','Assentar tubos do ar com queda contínua para o dreno e reaterrar compactando.','Esgoto, água e eletrodutos do radier. Teste de estanqueidade.','Lona, armadura e conferência dos 17 pontos com trena.','Concretar.'])
    A=uniao([(-1.575,7.375,-.075,5.575),(-.075,7.375,5.575,15.6),(7.375,8.5,8.925,13.075)])
    tabela(F,34,440,[('RADIER',76,'s'),('VALOR',34,'e')],[('Área em planta',f2(A,1)+' m²'),('Espessura desenhada','0,16 m'),('Volume nessa espessura',f2(A*.158,1)+' m³'),('Peso próprio, 25 kN/m³',f2(.158*25,1)+' kN/m²'),('Eixo dos tubos do ar, sob a casa',f'{f2(-C.T_EN[3][1])} a {f2(-C.T_NE[0][1])} m')],tit='Medidas')
    F.par(34,482,'Espessura de 0,16 m é hipótese de desenho. O volume muda com o cálculo.',110,2.35,'A')
    notas(F,156,440,248,'Pontos em aberto',[('!','Sem sondagem não há fundação. Pedir SPT com nível de água antes de fechar o tipo.'),('!','Tubo Ø200 em vala sob o radier: definir reaterro, compactação e reforço de armadura na faixa x 5,3 a 6,0.'),('!','A escavação de quase 2,00 m no gramado começa a 1,0 m do radier da varanda. Fazer antes de concretar ou escorar.'),('!','Paredes, treliças e vigas chegam concentradas em poucos pontos da parede NE. Conferir punção e reforço de borda.'),('!','Rede do condomínio: confirmar cota e lado da ligação. O traçado supõe saída para a frente, por baixo da garagem.'),('!','Rebaixo dos banheiros sem box e do ralo da varanda: definir antes da forma.')]); escala_grafica(F,34,536,50,5); return F
if __name__=='__main__':
    import sys; from plantas import roda; roda([globals()[n]() for n in sys.argv[1:]])
