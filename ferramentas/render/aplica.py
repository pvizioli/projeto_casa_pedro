# Costura as pranchas geradas (pranchas.py) no caderno blueprints.html, a partir da versão anterior
import re,html,sys
import pranchas as P
SRC='/home/claude/render/blueprints_v1.html'; OUT='/home/claude/projeto_casa_pedro/blueprints.html'
L,D,A,G,C,V=P.L,P.D,P.A,P.G,P.C,P.V
s=open(SRC).read()
i=[m.start() for m in re.finditer(r'<section class="sheet"',s)]
fim=s.index('</section>',i[-1])+len('</section>'); F=[s[a:b] for a,b in zip(i,i[1:]+[fim])]; pre,pos=s[:i[0]],s[fim:]
num=lambda b:re.search(r'F·(\d\d)',b).group(1); ix={num(b):k for k,b in enumerate(F)}
def sub(n,*prs):
    b=F[ix[n]]
    for a,c in prs:
        assert a in b,(n,a[:70]); b=b.replace(a,c)
    F[ix[n]]=b
def desenho(n,sv): b=F[ix[n]]; a=b.index('<svg'); z=b.rindex('</svg>')+6; F[ix[n]]=b[:a]+sv+b[z:]
def carimbo(n,cont=None,esc=None,disc=None,h1=None):
    b=F[ix[n]]
    if cont: b=re.sub(r'(Conteúdo</span><span class="val">).*?(</span>)',lambda m:m.group(1)+cont+m.group(2),b,flags=re.S)
    if esc: b=re.sub(r'(Escala</span><span class="val">).*?(</span>)',lambda m:m.group(1)+esc+m.group(2),b,flags=re.S)
    if disc: b=re.sub(r'(<div class="disclaimer">).*?(</div>)',lambda m:m.group(1)+disc+m.group(2),b,flags=re.S)
    if h1: b=re.sub(r'<h1>.*?</h1>',f'<h1>{h1}</h1>',b)
    F[ix[n]]=b
desenho('02',P.planta('t','02')); desenho('03',P.planta('s','03')); desenho('04',P.cortes('04')); desenho('05',P.elev_no('05')); desenho('06',P.elev_se('06')); desenho('07',P.telhado('07')); desenho('10',P.notas())
carimbo('02','TÉRREO 7,30 × 13,00 + GARAGEM 4,85 × 5,35','1:75 (ref.)'); carimbo('03','SUPERIOR: MEZANINO, QUARTO, COPA, SUÍTE INTEGRADA'); carimbo('04','CORTES TRANSVERSAIS AA E BB',None,None,'Cortes AA e BB'); carimbo('05','ELEVAÇÃO NOROESTE (RUA)'); carimbo('06','ELEVAÇÃO SUDESTE (QUINTAL)'); carimbo('07','COBERTURA: TRELIÇAS, TERÇAS E CALHAS')
# F-01: churrasqueira na faixa NE
sub('01',('<rect x="316" y="409" width="22" height="22" fill="none" stroke="#FFD166" stroke-width="1.2"/>','<rect x="346.2" y="432.6" width="22" height="22" fill="none" stroke="#FFD166" stroke-width="1.2"/>'),
 ('<text x="327" y="447" font-size="6" text-anchor="middle" fill="#FFD166">churrasq. + chaminé</text>','<text x="341" y="452" font-size="6" text-anchor="end" fill="#FFD166">churrasq. + chaminé externa</text>'),
 ('305,70 m²</text>','305,70 m² *</text>'),('<text x="263" y="300" class="ttl"','<text x="263" y="322" class="ttl"'),('<text x="263" y="318" font-size="8.5"','<text x="263" y="340" font-size="8.5"'),('<text x="263" y="331" font-size="8.5"','<text x="263" y="353" font-size="8.5"'),
 ('<!-- cotas -->','<line x1="260" y1="140" x2="260" y2="159.8" stroke="#FFD166" stroke-width="3"/><text x="267" y="152" font-size="6" fill="#FFD166">entrada</text>\n      <text x="408" y="640" font-size="5.6" fill="#FFD166">* 10 × 30 = 300 m².</text><text x="408" y="649" font-size="5.6" fill="#FFD166">Conferir na matrícula.</text>\n      <!-- cotas -->'))
b=F[ix['01']]
b=re.sub(r'\s*<text[^>]*>FRENTE \(NO\) — sem muro[^<]*</text>','',b)
b=b.replace('<text x="260" y="696" font-size="8.5"','<text x="200" y="684" font-size="8.5"').replace('acesso à Luz 1 REMOVIDO (a incluir depois, se necessário)','sem acesso externo à Luz 1')
b=b.replace('<text x="313" y="90" font-size="5.6" text-anchor="middle" fill="#7FD4A6">COBOGÓ — parede flutuante h=3,00 · afastada 1,00 m do janelão · encostada no muro NE</text>','<text x="313" y="111" font-size="5.8" text-anchor="middle" fill="#7FD4A6">COBOGÓ h=3,00</text>')
b=b.replace('<text x="375" y="80" font-size="5" fill="#FFD166">encontro c/ o muro — travamento/arremate a detalhar</text>','<text x="408" y="112" font-size="5.6" fill="#FFD166">cobogó × muro: detalhar</text>')
F[ix['01']]=b
# F-08: vãos novos e água NE a 8%
sub('08',('VERIFICAÇÃO · vão 3,25 · M = 97 kgf·m → σ ≈ 61 MPa (24% de fy) · flecha 6,7 mm = L/483 (limite L/180) · vento (sucção) σ ≈ 83 MPa','MAIOR VÃO 3,50 · M = 112 kgf·m · σ ≈ 71 MPa (28% de fy) · flecha 9,0 mm = L/388'),
 ('      <!-- ============ 2. POSIÇÃO NO CORTE','      <text x="250" y="188" font-size="6.2" fill="#FFD166">limite L/180 · vento (sucção) σ ≈ 96 MPa</text>\n      <!-- ============ 2. POSIÇÃO NO CORTE'),
 ('<line x1="244" y1="251" x2="365" y2="280"','<line x1="244" y1="251" x2="365" y2="263"'),('<line x1="365" y1="280" x2="414" y2="292"','<line x1="365" y1="263" x2="414" y2="268"'),
 ('<line x1="365" y1="280" x2="365" y2="330"','<line x1="365" y1="263" x2="365" y2="330"'),('<line x1="414" y1="292" x2="414" y2="330"','<line x1="414" y1="268" x2="414" y2="330"'),
 ('<rect x="280" y="255"','<rect x="280" y="245"'),('<rect x="320" y="265"','<rect x="320" y="249"'),('<rect x="390" y="281"','<rect x="390" y="256"'),
 ('<text x="284" y="251">T3','<text x="284" y="241">T3'),('<text x="324" y="261">T4','<text x="324" y="245">T4'),('<text x="394" y="277">T5*','<text x="394" y="252">T5*'),
 ('água SO 4,00 — 3 vãos de 1,33','água SO 4,00 (22%) — 3 × 1,33'),('água NE 2,95 — 3 × 0,98','água NE 2,95 (8%) — 3 × 0,98'))
sub('08',('<circle cx="150" cy="198"','<circle cx="60" cy="226"'),('<text x="150" y="201"','<text x="60" y="229"'),('prever os pendurais e a fiação de luminárias/ventilador ANTES de fechar.','fiação de luminárias/ventilador ANTES de fechar.'),('<rect x="-14" y="-14" width="468"','<rect x="-14" y="-14" width="484"'))
# F-09: parte 1 com a água NE a 8% e textos dentro da folha
b=F[ix['09']]; a=b.index('<!-- paredes -->'); z=b.index('<!-- cotas -->'); t=b[a:z]; k=8.4/132
def gira(m):
    o=m.group(0); g=lambda n:re.search(rf'\b{n}="([\d.]+)"',o)
    for X,Y in(('x1','y1'),('x2','y2'),('cx','cy'),('x','y')):
        x,y=g(X),g(Y)
        if x and y and float(x.group(1))>=260 and not(X=='cx' and float(y.group(1))<130) and '="288"' not in o: o=re.sub(rf'\b{Y}="[\d.]+"',f'{Y}="{float(y.group(1))-(min(float(x.group(1)),392)-260)*k:.1f}"',o)
    if 'height="67"' in o: o=o.replace('height="67"','height="75.4"')
    return o
t=re.sub(r'<(line|rect|circle|text)[^>]*>',gira,t).replace('rotate(-90 401 236)','rotate(-90 401 227.6)')
F[ix['09']]=b[:a]+t+b[z:]
sub('09',('1 · TRELIÇA TRANSVERSAL TIPO (TR1–TR3) — BANZOS PARALELOS h=0,40 · VÃO 7,30 · SO À ESQUERDA','1 · TRELIÇA TIPO (TR1–TR4) · h=0,40 · VÃO 7,30 · SO À ESQUERDA'),('água NE 2,95 (i ≈ 18%)','água NE 2,95 (i ≈ 8%)'),
 ('font-size="6.2" fill="#FFD166">VERIFICAÇÃO (b_infl 3,25) · q ≈ 179 kgf/m · M ≈ 1.192 kgf·m → banzos N ≈ 3,0 tf (h=0,40) · tubo 50×50×2,00: Nc,Rd ≈ 6,4 tf (λ=69, travado pelas terças @1,33) — folga 2,1×</text>','font-size="6.2" fill="#FFD166">INFLUÊNCIA MÁX. 3,25 (TR1 e TR3) · q ≈ 179 kgf/m · M ≈ 1.192 kgf·m · banzos N ≈ 3,0 tf</text>\n      <text x="40" y="279" font-size="6.2" fill="#FFD166">tubo 50×50×2,00: Nc,Rd ≈ 6,4 tf (λ=69, travado pelas terças @1,33) · folga 2,1×</text>'))
b=F[ix['09']]; F[ix['09']]=re.sub(r'\s*<text[^>]*>[^<]*é rígida só[^<]*</text>','',b)
# F-11/F-12
sub('11',('BANHEIRO DO QUARTO</text>','BANHEIRO DO QUARTO (4,5 m²)</text>'),('COPA (bebedouro)','COPA (na parede do banho da suíte)'))
sub('12',('ESQUEMA VERTICAL — 50 UHC','ESQUEMA VERTICAL — 51 UHC'),('SUPERIOR — 20 UHC','SUPERIOR — 21 UHC'),('50 UHC</text>','51 UHC</text>'),('banh. suíte: vaso 6 · lav. 1 · ralo 2','banh. suíte: vaso 6 · 2 lav. · ralo 2'),('copa: 2','copa: 2 (desce na queda 2)'))
b=F[ix['12']]
for t in('sifão da ilha','pia de ilha desifona'): 
    b=re.sub(r'<text x="([\d.]+)"([^>]*)>(\s*'+t+')',lambda m:f'<text x="{float(m.group(1))+150:.0f}"{m.group(2)}>{m.group(3)}',b)
b=re.sub(r'(<circle cx=")([\d.]+)("[^>]*stroke="#FFD166")',lambda m:m.group(1)+f'{float(m.group(2))+150:.0f}'+m.group(3),b,count=1)
F[ix['12']]=b
# F-13: área real, três calhas, água NE a 8%
sub('13',('T = 5 ANOS) · A = 108 m²','T = 5 ANOS) · A = 141 m²'),('ÁGUA SO — 59 m² → 169 L/min','ÁGUA SO — 77 m² → 219 L/min'),('ÁGUA NE — 49 m² → 141 L/min','ÁGUA NE — 64 m² → 184 L/min'),
 ('<line x1="250" y1="118" x2="392" y2="140"','<line x1="250" y1="118" x2="392" y2="129"'),('<line x1="392" y1="140" x2="446" y2="150"','<line x1="392" y1="129" x2="446" y2="133"'),('transform="rotate(8 318 130)"','transform="rotate(4.4 318 130)" dy="-11"'),
 ('M438,150 L438,164 L454,164 L454,152','M438,133 L438,147 L454,147 L454,135'),('<text x="446" y="178"','<text x="446" y="161"'),('<line x1="446" y1="164" x2="446" y2="300"','<line x1="446" y1="147" x2="446" y2="300"'),
 ('capacidade 443 L/min → folga de 2,6×','443 L/min · maior trecho 184 L/min · folga 2,4×'),('216 L (2 mm)','282 L (2 mm)'),('potencial de captação: 121 m³/ano','potencial de captação: 158 m³/ano'),('(216 L = 2 mm)','(282 L = 2 mm)'),
 ('1 · Calhas nas duas bordas longas (13,00 m), caindo 0,5% para o FUNDO (SE) — as duas descidas','1 · Três calhas (32 m): NE 16,2 m e SO dos fundos 10,3 m, ambas caindo 0,5% para o fundo, e a EMBUTIDA'),('chegam juntas na cisterna, sem coletor atravessando o quintal.','da garagem (5,4 m), com descida no corredor. A embutida leva extravasor de transbordo para a viela. Dimensionar com T=25 anos.'))
b=F[ix['13']]
b=b.replace('<text x="70" y="160" font-size="5" text-anchor="middle"','<text x="58" y="142" font-size="5" text-anchor="end"').replace('<text x="446" y="161" font-size="5" text-anchor="middle"','<text x="459" y="143" font-size="5" text-anchor="start"')
b=b.replace('<g transform="translate(330,214)">','<g transform="translate(318,214)">').replace('<text x="46" y="4"','<text x="32" y="4"').replace('<text x="46" y="12"','<text x="32" y="12"').replace('<text x="46" y="22"','<text x="32" y="22"').replace('<text x="46" y="30"','<text x="32" y="30"').replace('>443 L/min · maior trecho 184 L/min · folga 2,4×','>443 L/min × 184 L/min · folga 2,4×').replace('y="230" font-size="5" fill="#7FD4FF" transform="rotate(-90 454 230)"','y="230" font-size="5" fill="#7FD4FF" transform="rotate(-90 454 230)" dy="4"')
F[ix['13']]=b
# folha F-15
R=[('P0','F-02','Escada chegava cega na parede: 17 cm de saída no pé e pisos de 20 cm. A parede da frente tem 3,80 m e o lance confortável pede 4,76 m.','Escada na parede da garagem, piso 28 cm, patamar em cima e pé livre. Entrada passou para baixo do patamar.','CORRIGIDO'),
('P0','F-04 F-09','Banzo da treliça passava a 2,08 m do piso no banheiro, abaixo do forro desenhado. Forro de dormitório em 2,60 (mínimo 2,70).','Telhado +15 cm e água NE de 18% para 8%. Forro 2,70 na suíte e no quarto e 2,50 nos demais.','CORRIGIDO'),
('P0','F-07 F-08','Terças paravam em 13,00 m, mas a cobertura vai a 15,85. O fundo não tinha apoio e a parede retirada levava o apoio de 13,00.','TR4 em 13,00, terças de 15,50 e quadro de topo no fim do balanço, que agora carrega telhado e vidro.','ESTRUTURAL VALIDA'),
('P1','F-03','Banheiro do quarto com 2,6 m² e quarto com 11,1 m².','Banheiro 4,5 m² e quarto 14,2 m². Copa foi para o outro lado e o lavabo do mezanino saiu.','CORRIGIDO'),
('P1','F-02 F-03','Janelas abaixo de 1/8 da área do piso ou de 0,60 m²: quarto, dois banheiros, lavabo.','Quarto 1,80 × 1,20; banheiros e lavabo 1,00 × 0,60; banho da suíte 1,00 × 0,85.','CORRIGIDO'),
('P1','F-06','Chaminé atravessava a laje da suíte e ficaria na frente do novo vidro do banheiro.','Churrasqueira na faixa NE descoberta, chaminé por fora. Checar regra do condomínio para a divisa.','CONFIRMAR'),
('P1','F-02 F-03','Faixa de luz NE (1,20) e corredor SO (1,50) abaixo dos 2,00 m que o art. 41 pede para iluminar e ventilar.','Depende do código municipal e do aceite da prefeitura. Pode mudar janelas.','ARQUITETO DECIDE'),
('P1','F-13 planilha','Telha em 100 m² e captação em 108 m². A geometria dá 145 m² de telha e 141 m² em planta.','Planilha, calhas e primeira chuva recalculadas.','CORRIGIDO'),
('P1','F-03','Película espelhada inverte à noite: com luz acesa, quem está fora vê dentro.','Prever cortina rolô no banheiro, no closet e na suíte.','A PREVER'),
('P1','F-05','Beiral e calha passavam sobre a viela.','Calha embutida atrás da parede, rufo-chapéu e extravasor.','CORRIGIDO'),
('P1','A3 circuitos','Suíte passou a 32 m² com cerca de 17 m² de vidro. A evaporadora de 9.000 BTU foi pensada para 17 m².','Refazer a carga térmica antes de comprar.','A CALCULAR'),
('P1','Circuitos H01 H12','Caixa de 1.000 L e descidas na frente, já descartadas nas F-11 e F-13.','Circuitos alinhados às pranchas.','CORRIGIDO'),
('P2','F-04 F-05','Corte desenhava parede onde há guarda-corpo, textos sobrepostos, janelas ausentes.','Folhas redesenhadas a partir da mesma geometria do 3D.','CORRIGIDO'),
('P2','F-01','Terreno anotado com 305,70 m². O desenho 10 × 30 dá 300 m².','Conferir a matrícula do lote.','CONFIRMAR'),
('P2','F-02','O jardim de inverno só tem acesso pelo janelão de 3,50 da sala, desenhado como vidro.','Uma das folhas precisa abrir, para manutenção da parede verde e da irrigação.','A PREVER'),
('P2','F-02','Garagem com 4,85 m livres para dois carros: justo para abrir portas.','Manter ciente. Alargar tira da sala.','CIENTE')]
def quebra(t,n):
    w=[];c=''
    for p in t.split():
        if len(c)+len(p)+1>n: w.append(c); c=p
        else: c=(c+' '+p).strip()
    return w+[c]
o=[f'<text x="280" y="22" font-size="7.6" text-anchor="middle" letter-spacing="1.6" fill="{C}">REVISÃO 01 · DEZ/2026 · O QUE ESTAVA ERRADO E O QUE FOI FEITO</text>']; y=46
for x,t in((14,'GRAU'),(40,'FOLHA'),(92,'ERRO ENCONTRADO'),(292,'CORREÇÃO'),(484,'SITUAÇÃO')): o.append(f'<text x="{x}" y="{y}" font-size="6" font-weight="600" fill="{D}" letter-spacing="0.8">{t}</text>')
y+=6
cs={'P0':A,'P1':C,'P2':D}
for g,f,e,c,st in R:
    e,c,f,st_=quebra(e,51),quebra(c,49),quebra(f,11),quebra(st,16); n=max(map(len,(e,c,f,st_))); o.append(f'<line x1="10" y1="{y}" x2="550" y2="{y}" stroke="{D}" stroke-width="0.4"/>'); y+=10
    o.append(f'<text x="14" y="{y}" font-size="7" font-weight="600" fill="{cs[g]}">{g}</text>')
    for x,w,cor in((40,f,D),(92,e,L),(292,c,V),(484,st_,G if st=='CORRIGIDO' else A)):
        for q,l in enumerate(w): o.append(f'<text x="{x}" y="{y+q*7.6:.1f}" font-size="6" fill="{cor}">{html.escape(l)}</text>')
    y+=n*7.6-2
o.append(f'<line x1="10" y1="{y}" x2="550" y2="{y}" stroke="{D}" stroke-width="0.4"/>')
for t in('Mínimos conferidos no Código Sanitário Estadual de SP (Decreto 12.342/78, arts. 37 a 46, 66 e 67). O código de obras do município pode ser diferente.','Não verificado: fundação e balanço, regras do condomínio, recuos municipais e vazão de chuva com T=25 anos.'): y+=11; o.append(f'<text x="14" y="{y}" font-size="5.9" fill="{D}">{t}</text>')
tab=P.svg(o,int(y+10))
def nova(n,tit,cont,esc,sv,disc): return f'''<!-- ===================== FOLHA {n} ===================== -->
<section class="sheet">
  <div class="frame"></div>
  <header class="head">
    <div><div class="kicker">Residência Q22 · L8 — Estudo Preliminar</div><h1>{tit}</h1></div>
    <div class="folha-tag">F·{n}</div>
  </header>
  <div class="drawing">
    {sv}
  </div>
  <footer class="carimbo">
    <div><span class="lbl">Projeto</span><span class="val">RESIDÊNCIA UNIFAMILIAR — QUADRA 22 · LOTE 8</span></div>
    <div><span class="lbl">Conteúdo</span><span class="val">{cont}</span></div>
    <div><span class="lbl">Escala</span><span class="val">{esc}</span></div>
    <div><span class="lbl">Data</span><span class="val">DEZ/2026</span></div>
    <div><span class="lbl">Folha</span><span class="val">F-{n} / 15</span></div>
  </footer>
  <div class="disclaimer">{disc}</div>
</section>
'''
F=[re.sub(r'JUL/2026','DEZ/2026 · R01',re.sub(r'(F-\d\d) / 13',r'\1 / 15',b)) for b in F]
F+=['\n\n'+nova('14','Corte CC — Escada','CORTE LONGITUDINAL PELA ESCADA','1:100 (ref.)',P.corte_long('14'),'Estudo preliminar · escada e estrutura a validar em projeto executivo'),'\n'+nova('15','Revisão 01','ERROS ENCONTRADOS E CORREÇÕES','s/ esc.',tab,'Conferência sobre estudo preliminar · não substitui o arquiteto nem o engenheiro responsável')]
pos=pos.replace('title="F-04 · Corte AA"','title="F-04 · Cortes AA e BB"').replace('<a href="#f06" data-f="06" title="F-06 · Elev. SE">F·06</a>','<a href="#f06" data-f="06" title="F-06 · Elev. SE">F·06</a>\n    <a href="#f14" data-f="14" title="F-14 · Corte CC, escada">F·14</a>').replace('<a href="#f10" data-f="10" title="F-10 · Notas">F·10</a>','<a href="#f10" data-f="10" title="F-10 · Notas">F·10</a>\n    <a href="#f15" data-f="15" title="F-15 · Revisão 01">F·15</a>')
t=pre+''.join(F)+pos; open(OUT,'w').write(t)
print('folhas',t.count('<section class="sheet"'),'cores estranhas',sorted(set(re.findall(r'(?:fill|stroke)="(#[0-9A-Fa-f]{6})"',''.join(F)))-{L,D,A,G,C,V,P.B}),'restam /13:',len(re.findall(r'/ 13<',t)))
