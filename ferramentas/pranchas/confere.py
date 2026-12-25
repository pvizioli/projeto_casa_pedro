# Conferência automática: pranchas, 3D do site, instalações e planilha contra as medidas de casa.py. Sai com erro se algo divergir.
import sys,os,gzip,json,re,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, base, papel, casa as c, gera, pontos as PT, quantitativos as QT
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..')); OK=[]; ERR=[]
def t(n,ok,d=''): (OK if ok else ERR).append(n); print(('ok   ' if ok else 'ERRO ')+n,d)
# 1. toda cadeia de cotas: a soma dos números IMPRESSOS fecha com a distância total
cad=[]; o=papel.Vista.cadeia; v=lambda x:float(papel.fm(x).replace('.','').replace(',','.')) if False else float(papel.fm(x).replace(',','.'))
def esp(s,us,vv,off=0,vert=False,**k): cad.append((s.F.cod,sum(v(abs(b-a)) for a,b in zip(us,us[1:])),abs(us[-1]-us[0]))); return o(s,us,vv,off,vert,**k)
papel.Vista.cadeia=esp; Q=gera.folhas()
ruim=[(a,round(b,3),round(d,3)) for a,b,d in cad if abs(b-d)>.0021]; t(f'cotas impressas somam ({len(cad)} cadeias)',not ruim,ruim[:6])
t('textos sem sobreposição (24 folhas)',sum(len(F.confere()) for F in Q)==0)
TX={F.cod:' | '.join(e[3] for e in F.o if e[0]=='t') for F in Q}; tudo=' '.join(TX.values())
t('quadro do índice bate com as folhas',all(f'{F.cod}' in TX['F-00'] for F in Q)); t('carimbo R02 em todas',all('R02 · 25/12/2026' in x for x in TX.values()))
# 2. 3D do site
b=gzip.open(R+'/modelo/casa.bin.gz').read(); n=int(np.frombuffer(b[:4],np.uint32)[0]); H=json.loads(b[4:4+n]); B=b[4+n:]; pos=lambda d:np.frombuffer(B,np.float32,d['p'][1],d['p'][0]).reshape(-1,3)
def V(cam,mat): L=[pos(d) for d in H['malhas'] if d['c']==cam and d['m']==mat]; return np.concatenate(L) if L else np.zeros((0,3))
P=lambda w:[round(w[k],3) for k in('x1','z1','x2','z2','t')]; t('paredes e vãos do mapa 3D = casa.py',json.loads(json.dumps(H['mapa'],default=float))==json.loads(json.dumps({k:x for k,x in c.MAPA.items() if k!='luzes'},default=float)))
e=H['geo']['esc']; t('escada do passeio = casa.py',[e[k] for k in('x0','x1','z0','z1','pe','ch','yp')]==[c.EX1,c.EX2,c.EZ1,c.EZ2,c.ZPE,c.XCH,c.YPAT])
m=V('terreo','madeira'); T=[(i+1)*c.DH for i in range(c.N1+c.N2-1)]; falta=[round(y,3) for y in T if not (np.abs(m[:,1]-y)<.002).any()]; t('17 pisos da escada na altura certa no 3D',not falta,falta)
g=np.concatenate([V('superior','vidro'),V('terreo','vidro')]); f=g[np.abs(g[:,2])<.05]; j=f[(f[:,0]>3.7)&(f[:,0]<7.1)]; t('vidro J1 no 3D: 1,00 a 5,60',len(j) and abs(j[:,1].min()-c.JNO['y0'])<.06 and abs(j[:,1].max()-c.JNO['y1'])<.06,(round(float(j[:,1].min()),2),round(float(j[:,1].max()),2)) if len(j) else '')
s=V('terreo','sinter'); s=s[(s[:,0]>2)&(s[:,0]<5.5)&(s[:,2]>9.5)&(s[:,2]<11.8)]; t('ilha no 3D: 2,40 × 1,30',len(s) and abs(np.ptp(s[:,0])-2.4)<.03 and abs(np.ptp(s[:,2])-1.3)<.03,(round(float(np.ptp(s[:,0])),3),round(float(np.ptp(s[:,2])),3)) if len(s) else '')
a=V('subsolo','tuboAr'); t('tubo canadense no 3D: fundo e extensão',len(a) and abs(a[:,1].min()-(c.TB['yc']-.15))<.35 and a[:,2].max()>23,(round(float(a[:,1].min()),2),round(float(a[:,2].max()),2)) if len(a) else '')
# 3. instalações
S=open(R+'/circuitos.html').read(); L=[json.loads(x.strip().rstrip(',')) for x in re.search(r'const CIRC = \[\n(.*?)\n\];',S,re.S)[1].split('\n')]
t('circuitos.html = pontos.py',[(x['id'],len(x['pts'])) for x in L]==[(q['id'],len([p for p in q['pts'] if p['s']!='qd'])) for q in PT.ELE]); t('F-21 lista todos os circuitos',all(q['id'] in TX['F-21'] and q['nome'] in TX['F-21'] for q in PT.ELE))
t('F-19 e F-20 mostram cada circuito com ponto',all(q['id'] in TX['F-19']+TX['F-20'] for q in PT.ELE if q['pts']),[q['id'] for q in PT.ELE if q['pts'] and q['id'] not in TX['F-19']+TX['F-20']])
# 4. planilha
I={i['id']:i['quantidade'] for i in json.load(open(R+'/dados/itens.json'))['itens']}; q=QT.medir(); soma=sum(base.QA.values())-base.QA['tecnica']
t('planilha: Monolev, Lightwall, tubo e vidros medidos',I['IT001']==round(q['monolev']) and I['IT119']==round(q['lightwall']) and I['IT170']==round(sum(c.L_AR),1) and abs(I['IT121']-sum(q['vaos'][k][1] for k in('J3','J4','J5','J6')))<.06)
t('área construída igual no caderno e na planilha',base.f2(soma,1) in TX['F-01'] and f'{soma:.1f}' in open(R+'/scripts/build_planilha.py').read(),base.f2(soma,1))
t('lâmpadas e disjuntores contados',I['IT084']==sum(p['s']=='luz' for e in PT.ELE for p in e['pts']) and I['IT067']==sum(bool(e['disj']) for e in PT.ELE))
# 5. sobras da versão antiga
vel=[(k,w) for k,x in TX.items() if k not in('F-00','F-01','F-22') for w in('F-24','R01 ·','2,80 ×','3,20 × 4,70','183 m²','poço de luz da','4,10 × ') if w in x]; t('sem medida antiga esquecida',not vel,vel)
print(len(OK),'conferências certas,',len(ERR),'erros'); sys.exit(bool(ERR))
