/* Residência Q22·L8 — modelo 3D navegável
   three.js r186 local (js/vendor/three-bundle.min.js), sem CDN.
   Desempenho: malhas estáticas fundidas por material, sombra recalculada só quando a cena muda,
   render sob demanda e resolução limitada em celular. */
(function(){
'use strict';
const THREE=window.THREE3D;
const MOVEL=matchMedia('(pointer: coarse)').matches || Math.min(innerWidth,innerHeight)<760;
var sujo=true, sombraSuja=true;
function pedir(sombra){ sujo=true; if(sombra) sombraSuja=true; }
/* =============== referência: metros · X SO(0)→NE(7,30) · Z fachada NO(0)→fundo SE(13) · Y altura =============== */
const PISO2=3.15, OLHO=1.62, FORRO_S=PISO2+2.6, FORRO_COZ=2.72;
const ySO=X=>6.40+0.22*X, yNE=X=>6.38-0.18*(X-4), topo=X=>X<4?ySO(X):yNE(X);
const LAJES=[[-1.5,0,0,5.5],[0,3.59,0,9.5],[3.59,7.3,7.74,9.5],[0,7.3,9.5,13],[0,7.3,13,15.5],[7.3,8.5,9,13]];
const PAREDES=[], PISOS=[];
var mapaPronto=false, olhos=false;

const palco=document.getElementById('palco');
const renderer=new THREE.WebGLRenderer({antialias:true,powerPreference:'high-performance'});
renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,MOVEL?1.5:2));
renderer.shadowMap.enabled=true; renderer.shadowMap.type=THREE.PCFShadowMap; renderer.shadowMap.autoUpdate=false;
renderer.toneMapping=THREE.ACESFilmicToneMapping; renderer.toneMappingExposure=1.05;
palco.appendChild(renderer.domElement);
const scene=new THREE.Scene();
const camera=new THREE.PerspectiveCamera(42,1,0.05,400);
camera.position.set(-13,13,-11);
const controls=new THREE.OrbitControls(camera,renderer.domElement);
controls.target.set(3.5,2.6,7); controls.enableDamping=true; controls.dampingFactor=0.08;
controls.maxPolarAngle=Math.PI*0.495; controls.minDistance=2; controls.maxDistance=90;

function corCeu(){
  const v=getComputedStyle(document.documentElement).getPropertyValue('--ceu').trim()||'#1E252C';
  scene.background=new THREE.Color(v); scene.fog=new THREE.Fog(v,60,160); pedir();
  if(mapaPronto) desenharMapa();
}
corCeu();
matchMedia('(prefers-color-scheme: dark)').addEventListener('change',corCeu);
new MutationObserver(corCeu).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});

{ const pm=new THREE.PMREMGenerator(renderer); scene.environment=pm.fromScene(new THREE.RoomEnvironment(),0.04).texture; scene.environmentIntensity=0.45; pm.dispose(); }
scene.add(new THREE.HemisphereLight(0xEEF2F6,0x55594E,1.35));
const sol=new THREE.DirectionalLight(0xFFF1DC,2.6);
sol.position.set(-16,24,-14); sol.target.position.set(3.5,0,9);
sol.castShadow=true; sol.shadow.mapSize.set(MOVEL?1024:2048,MOVEL?1024:2048);
Object.assign(sol.shadow.camera,{left:-22,right:22,top:22,bottom:-22,near:1,far:80}); sol.shadow.bias=-0.0004; sol.shadow.radius=3;
scene.add(sol,sol.target);

/* =============== materiais =============== */
const std=(c,o={})=>new THREE.MeshStandardMaterial(Object.assign({color:c,roughness:0.9,metalness:0},o));
function tex(w,h,f,rx=1,ry=1){
  const c=document.createElement('canvas'); c.width=w; c.height=h; const g=c.getContext('2d'); if(g) f(g,w,h);
  const t=new THREE.CanvasTexture(c); t.colorSpace=THREE.SRGBColorSpace; t.anisotropy=4; t.wrapS=t.wrapT=THREE.RepeatWrapping; t.repeat.set(rx,ry); return t;
}
let semente=7; const rnd=()=>{ semente=(semente*16807)%2147483647; return semente/2147483647; };
const pontilhado=(base,cores,n)=>(g,w,h)=>{ g.fillStyle=base; g.fillRect(0,0,w,h);
  for(let i=0;i<n;i++){ g.fillStyle=cores[i%cores.length]; g.beginPath(); g.arc(rnd()*w,rnd()*h,0.6+rnd()*1.8,0,6.283); g.fill(); } };
const ripado=(base,linha,passo,vertical)=>(g,w,h)=>{ g.fillStyle=base; g.fillRect(0,0,w,h); g.fillStyle=linha;
  for(let p=0;p<(vertical?w:h);p+=passo){ vertical?g.fillRect(p,0,2,h):g.fillRect(0,p,w,2); } };
const M={
  monolev:std(0xEDE9E1), lightwall:std(0xDCE2E4), laje:std(0xB9BEC2), concreto:std(0x9A9EA1),
  vidro:std(0x9CCBE6,{transparent:true,opacity:0.26,roughness:0.05,metalness:0.1,depthWrite:false,side:THREE.DoubleSide}),
  vidroFosco:std(0xDDE8EE,{transparent:true,opacity:0.72,roughness:0.6,depthWrite:false,side:THREE.DoubleSide}),
  esquadria:std(0x2B3136,{metalness:0.45,roughness:0.45}), aco:std(0x7D878F,{metalness:0.55,roughness:0.4}),
  inox:std(0xBCC2C6,{metalness:0.8,roughness:0.28}), preto:std(0x22262A,{roughness:0.5}),
  trelica:std(0xE5A23C,{metalness:0.35,roughness:0.45}),
  telhado:std(0x5C666E,{roughness:0.7,metalness:0.25,side:THREE.DoubleSide,transparent:true,opacity:1}),
  resina:std(0xDAD5CC,{roughness:0.5}), resinaSup:std(0xE2DED6,{roughness:0.5}),
  pedra:std(0xFFFFFF,{map:tex(256,256,pontilhado('#A0968A',['#7C7368','#BDB3A6','#8E8478','#C9C0B4','#6E665C'],3200),3,3)}),
  pedraExt:std(0xFFFFFF,{map:tex(256,256,pontilhado('#8E8B84',['#6F6C66','#A9A59D','#7E7A73'],2600),6,6)}),
  microcimento:std(0xCFCAC2,{roughness:0.75}),
  madeira:std(0xFFFFFF,{map:tex(256,256,ripado('#A97E52','rgba(70,45,25,.35)',18,false),2,2),roughness:0.65}),
  madeiraForro:std(0xFFFFFF,{map:tex(256,256,ripado('#B98D5E','rgba(80,52,28,.40)',14,true),8,8),roughness:0.7,side:THREE.DoubleSide}),
  freijo:std(0xB08A60,{roughness:0.6}), nogueira:std(0x6E4E36,{roughness:0.6}), carvalho:std(0xC6A27A,{roughness:0.6}),
  sinter:std(0xDDD9D2,{roughness:0.3}), sinterEsc:std(0x3A3E42,{roughness:0.35}),
  laca:std(0x5E676E,{roughness:0.55}), lacaClara:std(0xE4E1DA,{roughness:0.5}),
  louca:std(0xF5F5F2,{roughness:0.2}), espelho:std(0xC9DCE6,{metalness:0.9,roughness:0.06}),
  tecido:std(0x8C8F86), tecidoClaro:std(0xCFC8BA), linho:std(0xEEEAE2), tapete:std(0x8D7C68), tapeteClaro:std(0xBFB3A1),
  almofada:std(0xC28A3E), azulPetroleo:std(0x3E5C66), couro:std(0x7A5236,{roughness:0.55}),
  folha:std(0x4E7A45), folha2:std(0x5F8F4C), vaso:std(0x8F918E), terra:std(0x5C4A3A),
  grama:std(0x6B8A52), chao:std(0x7B7A6E), asfalto:std(0x3A3E42), brita:std(0xA8A49A),
  carro:std(0x40505C,{metalness:0.6,roughness:0.3}), pneu:std(0x1E2124),
  luz:new THREE.MeshBasicMaterial({color:0xFFE7B5}), gesso:std(0xF2F1EC,{roughness:0.92}),
  livros:[0x8A4B3B,0x3E5C66,0xC9A35B,0x5E676E,0xA4A39A,0x6E4E36].map(c=>std(c)),
};
M.cobogo=new THREE.MeshStandardMaterial({color:0xE6E0D4,roughness:0.85,transparent:true,alphaTest:0.5,side:THREE.DoubleSide,
  map:tex(128,128,(g,w,h)=>{ g.fillStyle='#fff'; g.fillRect(0,0,w,h); g.globalCompositeOperation='destination-out';
    const r=14,p=24; g.beginPath(); g.moveTo(p+r,p); g.lineTo(w-p-r,p); g.quadraticCurveTo(w-p,p,w-p,p+r); g.lineTo(w-p,h-p-r);
    g.quadraticCurveTo(w-p,h-p,w-p-r,h-p); g.lineTo(p+r,h-p); g.quadraticCurveTo(p,h-p,p,h-p-r); g.lineTo(p,p+r); g.quadraticCurveTo(p,p,p+r,p); g.fill(); })});
M.muro=std(0xFFFFFF,{map:tex(256,256,(g,w,h)=>{ g.fillStyle='#B9B6AE'; g.fillRect(0,0,w,h); g.fillStyle='rgba(0,0,0,.20)'; g.fillRect(0,0,w,3); g.fillRect(0,0,3,h); })});

/* =============== grupos =============== */
const G={};
['lote','terreo','superior','telhado','estrutura','forro','muro','cobogo','movT','movS','rotT','rotS','rotX','avatar']
  .forEach(k=>{ G[k]=new THREE.Group(); scene.add(G[k]); });

/* =============== utilitários =============== */
function caixa(g,x1,x2,y1,y2,z1,z2,mat,sombra=true){
  const m=new THREE.Mesh(new THREE.BoxGeometry(Math.max(Math.abs(x2-x1),0.001),Math.max(Math.abs(y2-y1),0.001),Math.max(Math.abs(z2-z1),0.001)),mat);
  m.position.set((x1+x2)/2,(y1+y2)/2,(z1+z2)/2); m.castShadow=sombra&&!mat.transparent; m.receiveShadow=true; g.add(m); return m;
}
function cil(g,x,y1,y2,z,r,mat,seg=20,r2){
  const m=new THREE.Mesh(new THREE.CylinderGeometry(r2===undefined?r:r2,r,Math.abs(y2-y1),seg),mat);
  m.position.set(x,(y1+y2)/2,z); m.castShadow=!mat.transparent; m.receiveShadow=true; g.add(m); return m;
}
function esfera(g,x,y,z,r,mat,sy=1){ const m=new THREE.Mesh(new THREE.SphereGeometry(r,14,10),mat); m.position.set(x,y,z); m.scale.y=sy; m.castShadow=true; g.add(m); return m; }
function barra(g,a,b,r,mat){
  const A=new THREE.Vector3(...a),B=new THREE.Vector3(...b),L=A.distanceTo(B); if(L<1e-3) return;
  const m=new THREE.Mesh(new THREE.BoxGeometry(r,r,L),mat); m.position.copy(A).add(B).multiplyScalar(0.5); m.lookAt(B); m.castShadow=true; g.add(m); return m;
}
/* sub-grupo local: posição + rotação em Y (rad); peças desenhadas em coordenadas locais */
function local(g,x,y,z,rot=0){ const s=new THREE.Group(); s.position.set(x,y,z); s.rotation.y=rot; g.add(s); return s; }

/* parede reta com vãos. vão: {a,b ao longo da parede, y0,y1, v:vidro, f:fosco, p:passagem sem folha, lado:±1 abertura da folha} */
function parede(g,x1,z1,x2,z2,o){
  const ya=o.ya, yb=o.yb, t=o.t||0.15, mat=o.mat||M.monolev, vaos=(o.vaos||[]).slice().sort((p,q)=>p.a-q.a);
  const dx=x2-x1, dz=z2-z1, L=Math.hypot(dx,dz), ux=dx/L, uz=dz/L, ang=Math.atan2(dz,dx);
  const andar=o.andar||(g===G.superior?'s':'t'), nivel=andar==='s'?PISO2:0;
  if(o.mapa!==false) PAREDES.push({andar,x1,z1,x2,z2,t,vaos,vidro:mat===M.vidro||mat===M.vidroFosco,nivel});
  const peca=(s,e,y0,y1,m,tt)=>{
    y0=Math.max(y0,ya); y1=Math.min(y1,yb); if(e-s<0.004||y1-y0<0.004) return;
    const mesh=new THREE.Mesh(new THREE.BoxGeometry(e-s,y1-y0,tt),m); const c=(s+e)/2;
    mesh.position.set(x1+ux*c,(y0+y1)/2,z1+uz*c); mesh.rotation.y=-ang;
    mesh.castShadow=!m.transparent; mesh.receiveShadow=true; g.add(mesh);
  };
  let cur=0;
  for(const v of vaos){
    peca(cur,v.a,ya,yb,mat,t); peca(v.a,v.b,ya,v.y0,mat,t); peca(v.a,v.b,v.y1,yb,mat,t);
    const f=0.045, d=Math.min(t+0.01,0.09);
    if(v.v){
      peca(v.a,v.b,v.y0,v.y1,v.f?M.vidroFosco:M.vidro,0.02);
      peca(v.a,v.a+f,v.y0,v.y1,M.esquadria,d); peca(v.b-f,v.b,v.y0,v.y1,M.esquadria,d);
      peca(v.a,v.b,v.y0,v.y0+f,M.esquadria,d); peca(v.a,v.b,v.y1-f,v.y1,M.esquadria,d);
      const w=v.b-v.a, n=Math.max(1,Math.round(w/1.15));
      for(let i=1;i<n;i++){ const s=v.a+w*i/n; peca(s-f/2,s+f/2,v.y0,v.y1,M.esquadria,d); }
      if(v.y1-v.y0>3) peca(v.a,v.b,nivel+2.45,nivel+2.45+f,M.esquadria,d);
    } else if(!v.p && v.y0<=nivel+0.05 && v.y0>=ya-0.01 && v.y0<yb){
      peca(v.a,v.a+f,v.y0,v.y1,M.freijo,t+0.02); peca(v.b-f,v.b,v.y0,v.y1,M.freijo,t+0.02); peca(v.a,v.b,v.y1-f,v.y1,M.freijo,t+0.02);
      const w=v.b-v.a-2*f-0.01, hh=v.y1-v.y0-f-0.01, lado=v.lado||1, da=ang+lado*1.2;
      const hx=x1+ux*(v.a+f)+(-uz)*lado*0.03, hz=z1+uz*(v.a+f)+(ux)*lado*0.03, lx=Math.cos(da), lz=Math.sin(da);
      const folha=new THREE.Mesh(new THREE.BoxGeometry(w,hh,0.04),M.freijo);
      folha.position.set(hx+lx*w/2,v.y0+hh/2,hz+lz*w/2); folha.rotation.y=-da; folha.castShadow=true; g.add(folha);
      const pux=new THREE.Mesh(new THREE.BoxGeometry(0.03,0.30,0.06),M.inox);
      pux.position.set(hx+lx*(w-0.08),v.y0+1.05,hz+lz*(w-0.08)); pux.rotation.y=-da; g.add(pux);
    }
    cur=v.b;
  }
  peca(cur,L,ya,yb,mat,t);
}
/* oitão: parede no plano Z=z, de xa a xb, da cota ybase até o perfil do telhado */
function oitao(g,z,xa,xb,ybase,mat,furos=[],t=0.15,mapa=true){
  const pts=[[xb,topo(xb)]]; if(xa<4&&xb>4) pts.push([4,yNE(4)],[4,ySO(4)]); pts.push([xa,topo(xa)]);
  const s=new THREE.Shape(); s.moveTo(xa,ybase); s.lineTo(xb,ybase); pts.forEach(p=>s.lineTo(p[0],p[1])); s.closePath();
  furos.forEach(f=>{ const h=new THREE.Path(); h.moveTo(f[0],f[2]); h.lineTo(f[1],f[2]); h.lineTo(f[1],f[3]); h.lineTo(f[0],f[3]); h.closePath(); s.holes.push(h); });
  const m=new THREE.Mesh(new THREE.ExtrudeGeometry(s,{depth:t,bevelEnabled:false}),mat);
  m.position.z=z-t/2; m.castShadow=!mat.transparent; m.receiveShadow=true; g.add(m);
  furos.forEach(f=>{ if(!f[4]) return; const e=0.045, d=0.09;
    caixa(g,f[0],f[1],f[2],f[3],z-0.01,z+0.01,M.vidro);
    caixa(g,f[0],f[0]+e,f[2],f[3],z-d/2,z+d/2,M.esquadria); caixa(g,f[1]-e,f[1],f[2],f[3],z-d/2,z+d/2,M.esquadria);
    caixa(g,f[0],f[1],f[2],f[2]+e,z-d/2,z+d/2,M.esquadria); caixa(g,f[0],f[1],f[3]-e,f[3],z-d/2,z+d/2,M.esquadria);
    const n=Math.max(1,Math.round((f[1]-f[0])/1.15)); for(let i=1;i<n;i++){ const x=f[0]+(f[1]-f[0])*i/n; caixa(g,x-e/2,x+e/2,f[2],f[3],z-d/2,z+d/2,M.esquadria); }
  });
  if(mapa && ybase<=PISO2+0.01) PAREDES.push({andar:'s',x1:xa,z1:z,x2:xb,z2:z,t,vidro:mat===M.vidro,nivel:PISO2,
    vaos:furos.map(f=>({a:f[0]-xa,b:f[1]-xa,y0:f[2],y1:f[3],v:!!f[4]}))});
}
function perimetral(x1,z1,x2,z2,vaos,yTopo,t){
  parede(G.terreo,x1,z1,x2,z2,{ya:0,yb:PISO2,vaos,t});
  parede(G.superior,x1,z1,x2,z2,{ya:PISO2,yb:yTopo,vaos,t});
}
function divSup(x1,z1,x2,z2,vaos,mat){
  parede(G.superior,x1,z1,x2,z2,{ya:PISO2,yb:Math.min(FORRO_S,topo(Math.max(x1,x2))-0.05),vaos,t:0.09,mat:mat||M.lightwall});
}
function divTer(x1,z1,x2,z2,vaos,mat){ parede(G.terreo,x1,z1,x2,z2,{ya:0,yb:FORRO_COZ+0.02,vaos,t:0.09,mat:mat||M.lightwall}); }
function piso(g,x1,x2,z1,z2,y,mat,andar){
  caixa(g,x1,x2,y,y+0.012,z1,z2,mat,false);
  if(andar) PISOS.push({andar,x1,x2,z1,z2,cor:(mat.map?'A0968A':mat.color.getHexString())});
}

/* =============================== LOTE =============================== */
caixa(G.lote,-40,48,-0.14,-0.06,-30,50,M.chao,false);
caixa(G.lote,-1.5,8.5,-0.06,-0.05,-4,26,M.grama,false);
caixa(G.lote,-14,22,-0.06,-0.04,-12,-4.3,M.asfalto,false);
caixa(G.lote,-14,22,-0.05,0.08,-4.3,-4.0,M.concreto,false);                 // guia
caixa(G.lote,-1.5,3.5,-0.05,-0.035,-4,0,M.pedraExt,false);                   // acesso da garagem
caixa(G.lote,3.5,8.44,-0.05,-0.035,-1.6,-1.06,M.pedraExt,false);             // caminho atrás do cobogó
caixa(G.lote,-1.5,0,-0.05,-0.035,5.5,13,M.pedraExt,false);                   // corredor SO
caixa(G.lote,7.3,8.5,-0.05,-0.03,0.8,9,M.brita,false);                       // áreas de luz
for(let z=1.4;z<4.6;z+=0.7) caixa(G.lote,7.55,8.1,-0.03,-0.015,z,z+0.45,M.pedraExt,false);   // pisadas
for(let z=5.4;z<8.8;z+=0.7) caixa(G.lote,7.55,8.1,-0.03,-0.015,z,z+0.45,M.pedraExt,false);
PISOS.push({andar:'t',x1:-1.5,x2:3.5,z1:-2.4,z2:0,cor:'8E8B84'});
PISOS.push({andar:'t',x1:-1.5,x2:0,z1:5.5,z2:16.9,cor:'8E8B84'});
PISOS.push({andar:'t',x1:7.3,x2:8.5,z1:0.8,z2:9,cor:'A8A49A'});

/* radier e pisos do térreo */
[[-1.5,3.5,0,5.5],[0,7.3,5.5,13],[3.5,7.3,0,5.5],[7.3,8.5,9,13],[0,7.3,13,15.5]].forEach(r=>caixa(G.terreo,r[0],r[1],-0.12,0,r[2],r[3],M.laje));
piso(G.terreo,-1.5,3.5,0,5.5,0.001,M.concreto,'t');
piso(G.terreo,3.5,7.3,0,13,0.001,M.resina,'t');
piso(G.terreo,1.5,3.5,5.5,13,0.001,M.resina,'t');
piso(G.terreo,0,1.5,7,9.4,0.001,M.resina,'t');
piso(G.terreo,0,1.5,5.5,7,0.001,M.microcimento,'t');
piso(G.terreo,0,1.5,9.4,10.5,0.001,M.resina,'t');
piso(G.terreo,0,1.5,10.5,13,0.001,M.pedra,'t');
piso(G.terreo,0,7.3,13,15.5,0.001,M.pedraExt,'t');
piso(G.terreo,7.3,8.5,9,13,0.001,M.microcimento,'t');

/* =============================== PAREDES MONOLEV =============================== */
perimetral(-1.5,0,-1.5,5.5,[],ySO(-1.5));
parede(G.terreo,-1.5,5.5,3.5,5.5,{ya:0,yb:PISO2});
oitao(G.superior,5.5,-1.5,0,PISO2,M.monolev);
perimetral(0,5.5,0,13,[
  {a:0.50,b:1.10,y0:1.6,y1:2.2,v:true,f:true},          // lavabo → corredor
  {a:5.80,b:6.60,y0:1.5,y1:2.1,v:true,f:true},          // banheiro do fundo → corredor
  {a:0.95,b:2.15,y0:4.15,y1:5.35,v:true},               // quarto → viela, 1,20
],ySO(0));
perimetral(7.3,0,7.3,13,[
  {a:1.25,b:4.75,y0:0.15,y1:5.6,v:true},                // janelão 3,50 p/ o jardim de inverno
  {a:8.00,b:9.00,y0:1.25,y1:2.30,v:true},               // cozinha → luz 2
  {a:11.3,b:12.1,y0:0,y1:2.1,lado:-1},                  // porta da lavanderia
],yNE(7.3));
parede(G.terreo,0,13,7.3,13,{ya:0,yb:PISO2,vaos:[{a:0.35,b:1.15,y0:0,y1:2.1,lado:-1},{a:1.90,b:5.40,y0:0,y1:2.5,v:true}]});
parede(G.terreo,3.5,0,3.5,5.5,{ya:0,yb:3.0,vaos:[{a:3.0,b:3.9,y0:0,y1:2.1}]});
parede(G.terreo,3.5,0,7.3,0,{ya:0,yb:PISO2,vaos:[{a:0.3,b:3.5,y0:1.0,y1:5.7,v:true}]});
oitao(G.superior,0,3.5,7.3,PISO2,M.monolev,[[3.8,7.0,PISO2,5.7,true]]);
oitao(G.superior,0,-1.5,3.5,PISO2,M.monolev,[[-0.9,3.1,4.0,5.4,true]]);
caixa(G.terreo,-1.5,3.5,2.72,3.0,-0.08,0.1,M.aco);
/* faixa NE */
parede(G.terreo,7.3,0.8,8.5,0.8,{ya:0,yb:3.0});
parede(G.terreo,7.3,4.9,8.5,4.9,{ya:0,yb:3.0});
parede(G.terreo,7.3,9.0,8.5,9.0,{ya:0,yb:3.0,vaos:[{a:0.3,b:1.1,y0:0,y1:2.1}]});
parede(G.terreo,7.3,13,8.5,13,{ya:0,yb:3.0,vaos:[{a:0.3,b:0.9,y0:1.2,y1:2.0,v:true}]});
parede(G.terreo,8.44,9.0,8.44,13,{ya:0,yb:3.0,t:0.12});

/* =============================== DIVISÓRIAS LIGHTWALL =============================== */
divTer(1.5,5.5,1.5,7.0,[{a:0.5,b:1.3,y0:0,y1:2.1,lado:-1}]);
divTer(0,7.0,1.5,7.0,[]);
divTer(0,9.4,1.5,9.4,[]);
divTer(1.5,9.4,1.5,10.5,[{a:0.15,b:0.95,y0:0,y1:2.1,lado:-1}]);
divTer(0,10.5,1.5,10.5,[],M.microcimento);
divTer(1.5,10.5,1.5,13,[]);

divSup(-1.5,3.5,2.5,3.5,[]);
divSup(-1.5,2.1,0,2.1,[]);                                                 // lavabo do mezanino 1,50 × 1,40 (exaustão mecânica)
divSup(0,2.1,0,3.5,[{a:0.37,b:1.02,y0:PISO2,y1:PISO2+2.1,lado:1}]);
divSup(0,3.5,0,5.5,[{a:0.8,b:1.5,y0:PISO2,y1:PISO2+2.1,lado:-1}]);
divSup(2.5,3.5,2.5,8.2,[{a:0.5,b:1.3,y0:PISO2,y1:PISO2+2.1,lado:-1}]);
divSup(0,8.2,2.5,8.2,[]);
divSup(0,9.5,3.59,9.5,[{a:2.6,b:3.4,y0:PISO2,y1:PISO2+2.1,lado:1}]);         // porta da suíte, de frente p/ o corredor
divSup(3.59,7.74,3.59,9.5,[]);                                                // corredor | suíte (antiga galeria)
/* SUÍTE REVISADA */
divSup(4.5,7.74,4.5,13,[{a:0.1,b:0.9,y0:PISO2,y1:PISO2+2.3,p:true}]);        // closet × quarto (cabeceira da cama)
divSup(5.9,7.74,5.9,13,[{a:0.4,b:1.2,y0:PISO2,y1:PISO2+2.1,lado:-1}]);        // banheiro da suíte
parede(G.superior,0,13,7.3,13,{ya:PISO2,yb:FORRO_S,t:0.12,mat:M.lightwall,vaos:[
  {a:0.80,b:3.20,y0:PISO2,y1:PISO2+2.35,v:true},                             // porta-balcão quarto → terraço
  {a:6.10,b:7.10,y0:PISO2+1.45,y1:PISO2+2.15,v:true,f:true},                  // janela do banheiro → terraço
]});
oitao(G.superior,13,0,7.3,FORRO_S,M.lightwall,[],0.12,false);

/* =============================== LAJES DO SUPERIOR =============================== */
LAJES.forEach(r=>caixa(G.superior,r[0],r[1],3.0,PISO2,r[2],r[3],M.laje));
piso(G.superior,-1.5,3.59,0,3.5,PISO2,M.madeira,'s');
piso(G.superior,0,2.5,3.5,9.5,PISO2,M.resinaSup,'s');
piso(G.superior,2.5,3.59,3.5,9.5,PISO2,M.madeira,'s');
piso(G.superior,3.59,5.9,7.74,9.5,PISO2,M.resinaSup,'s');
piso(G.superior,0,5.9,9.5,13,PISO2,M.resinaSup,'s');
piso(G.superior,-1.5,0,3.5,5.5,PISO2,M.pedra,'s');
piso(G.superior,5.9,7.3,7.74,13,PISO2,M.pedra,'s');
piso(G.superior,0,7.3,13,15.5,PISO2,M.pedraExt,'s');
piso(G.superior,7.3,8.5,9,13,PISO2,M.concreto,'s');

/* guarda-corpo do vão duplo */
function guarda(x1,z1,x2,z2){
  parede(G.superior,x1,z1,x2,z2,{ya:PISO2,yb:PISO2+1.1,t:0.02,mat:M.vidro});
  barra(G.superior,[x1,PISO2+1.12,z1],[x2,PISO2+1.12,z2],0.05,M.inox);
}
guarda(3.62,1.15,3.62,7.74);
divSup(3.59,7.74,7.3,7.74,[]);                                                // suíte fechada para o vão duplo
/* terraço em balanço: mureta 1,00 + vidro até o telhado */
parede(G.superior,0,15.5,7.3,15.5,{ya:PISO2,yb:PISO2+1.0});
parede(G.superior,0,13,0,15.5,{ya:PISO2,yb:PISO2+1.0});
parede(G.superior,7.3,13,7.3,15.5,{ya:PISO2,yb:PISO2+1.0});
oitao(G.superior,15.5,0,7.3,PISO2+1.0,M.vidro,[],0.02,false);
parede(G.superior,0,13,0,15.5,{ya:PISO2+1.0,yb:ySO(0),t:0.02,mat:M.vidro,mapa:false});
parede(G.superior,7.3,13,7.3,15.5,{ya:PISO2+1.0,yb:yNE(7.3),t:0.02,mat:M.vidro,mapa:false});
for(let x=0;x<=7.3;x+=1.46) caixa(G.superior,x-0.025,x+0.025,PISO2+1.0,topo(x),15.47,15.53,M.esquadria);
caixa(G.superior,0,7.3,PISO2+0.98,PISO2+1.06,15.44,15.56,M.esquadria);
[0.1,3.65,7.2].forEach(x=>caixa(G.superior,x-0.07,x+0.07,2.72,3.0,13,15.5,M.aco));
caixa(G.superior,0,7.3,2.72,3.0,15.36,15.5,M.aco);

/* área técnica aberta + escada marinheiro */
for(let x=7.35;x<8.5;x+=0.12) barra(G.superior,[x,PISO2,9.02],[x,PISO2+1.0,9.02],0.02,M.aco);
barra(G.superior,[7.3,PISO2+1.0,9.02],[8.5,PISO2+1.0,9.02],0.04,M.aco);
barra(G.terreo,[7.82,0,8.92],[7.82,PISO2+1.0,8.92],0.04,M.aco);
barra(G.terreo,[8.22,0,8.92],[8.22,PISO2+1.0,8.92],0.04,M.aco);
for(let y=0.3;y<PISO2+0.9;y+=0.3) barra(G.terreo,[7.82,y,8.9],[8.22,y,8.9],0.025,M.aco);

/* =============================== ESCADA ABERTA =============================== */
(function(){
  const n=18,h=PISO2/n,x0=7.05,x1=3.62,run=(x0-x1)/(n-1);
  for(let i=0;i<n-1;i++){ const x=x0-(i+0.5)*run, y=(i+1)*h; caixa(G.terreo,x-run/2-0.02,x+run/2+0.02,y-0.045,y,0.22,1.12,M.carvalho); }
  barra(G.terreo,[x0+0.1,0,0.2],[x1,PISO2-0.05,0.2],0.08,M.preto);
  barra(G.terreo,[x0+0.1,0,1.14],[x1,PISO2-0.05,1.14],0.08,M.preto);
  for(let i=0;i<n-1;i+=3){ const x=x0-(i+0.5)*run, y=(i+1)*h; barra(G.terreo,[x,y,1.16],[x,y+0.95,1.16],0.02,M.preto); }
  barra(G.terreo,[x0+0.1,0.95,1.16],[x1,PISO2+0.95,1.16],0.04,M.carvalho);
})();

/* =============================== COBERTURA =============================== */
function agua(g,xa,xb,za,zb,f,mat,esp=0.1,off=0){
  const ya=f(xa)+off, yb=f(xb)+off, L=Math.hypot(xb-xa,yb-ya);
  const m=new THREE.Mesh(new THREE.BoxGeometry(L,esp,zb-za),mat);
  m.position.set((xa+xb)/2,(ya+yb)/2+esp/2,(za+zb)/2); m.rotation.z=Math.atan2(yb-ya,xb-xa);
  m.castShadow=!mat.transparent||mat===M.telhado; m.receiveShadow=true; g.add(m); return m;
}
agua(G.telhado,-1.9,4,-0.35,5.5,ySO,M.telhado); agua(G.telhado,-0.45,4,5.5,15.85,ySO,M.telhado);
agua(G.telhado,4,7.7,-0.35,15.85,yNE,M.telhado); agua(G.telhado,7.7,8.55,9,13.3,yNE,M.telhado);
caixa(G.telhado,3.985,4.015,yNE(4),ySO(4),-0.35,15.85,M.vidro);
for(let z=0;z<=15.6;z+=1.3) caixa(G.telhado,3.97,4.03,yNE(4),ySO(4),z-0.03,z+0.03,M.esquadria);
caixa(G.telhado,-2.05,-1.9,ySO(-1.9)-0.15,ySO(-1.9)+0.02,-0.35,5.5,M.aco);
caixa(G.telhado,-0.6,-0.45,ySO(-0.45)-0.15,ySO(-0.45)+0.02,5.5,15.85,M.aco);
caixa(G.telhado,7.7,7.85,yNE(7.7)-0.15,yNE(7.7)+0.02,-0.35,15.85,M.aco);
barra(G.telhado,[-0.52,ySO(-0.45)-0.15,15.8],[-0.52,0,15.8],0.1,M.aco);
barra(G.telhado,[7.77,yNE(7.7)-0.15,15.8],[7.77,0,15.8],0.1,M.aco);
cil(G.telhado,6.9,yNE(6.9),yNE(6.9)+1.1,13.45,0.16,M.inox);                  // chaminé da churrasqueira

/* =============================== ESTRUTURA =============================== */
function trelica(z){
  const h=0.40,r=0.05,rd=0.03,sub=0.13;
  const lado=(xa,xb,f,n)=>{ const P=i=>xa+(xb-xa)*i/n;
    barra(G.estrutura,[xa,f(xa)-sub,z],[xb,f(xb)-sub,z],r,M.trelica); barra(G.estrutura,[xa,f(xa)-sub-h,z],[xb,f(xb)-sub-h,z],r,M.trelica);
    for(let i=0;i<=n;i++) barra(G.estrutura,[P(i),f(P(i))-sub,z],[P(i),f(P(i))-sub-h,z],rd,M.trelica);
    for(let i=0;i<n;i++){ const a=P(i),b=P(i+1);
      if(i%2===0) barra(G.estrutura,[a,f(a)-sub-h,z],[b,f(b)-sub,z],rd,M.trelica); else barra(G.estrutura,[a,f(a)-sub,z],[b,f(b)-sub-h,z],rd,M.trelica); } };
  lado(0.1,3.95,ySO,5); lado(4.05,7.2,yNE,4);
  barra(G.estrutura,[3.95,ySO(3.95)-sub,z],[4.05,yNE(4.05)-sub,z],r,M.trelica);
  barra(G.estrutura,[3.95,ySO(3.95)-sub-h,z],[4.05,yNE(4.05)-sub,z],rd,M.trelica);
  barra(G.estrutura,[3.95,ySO(3.95)-sub-h,z],[4.05,yNE(4.05)-sub-h,z],r,M.trelica);
}
[3.25,6.5,9.75,13.0].forEach(trelica);
[[1.33,ySO],[2.66,ySO],[5.0,yNE],[6.0,yNE]].forEach(([x,f])=>caixa(G.estrutura,x-0.05,x+0.05,f(x)-0.12,f(x)-0.02,-0.3,15.8,M.trelica));
[[0,3.25],[9.75,13.0]].forEach(([a,b])=>{
  barra(G.estrutura,[0.3,ySO(0.3)-0.14,a],[3.7,ySO(3.7)-0.14,b],0.02,M.aco); barra(G.estrutura,[0.3,ySO(0.3)-0.14,b],[3.7,ySO(3.7)-0.14,a],0.02,M.aco); });
caixa(G.estrutura,-1.5,3.59,2.65,3.0,3.42,3.58,M.aco);
caixa(G.estrutura,3.52,3.66,2.65,3.0,1.71,9.5,M.aco);
caixa(G.estrutura,0,7.3,2.64,3.0,9.42,9.58,M.aco);

/* =============================== FORROS (vistos de dentro) =============================== */
const OFF=-0.62;   // forro de madeira pendurado no banzo inferior das treliças
[[-1.5,3.9,0,3.5],[2.5,3.59,3.5,9.5],[3.59,3.9,3.5,7.74],[0,3.9,13,15.5]].forEach(r=>agua(G.forro,r[0],r[1],r[2],r[3],ySO,M.madeiraForro,0.025,OFF));
[[4.1,7.3,0,7.74],[4.1,7.3,13,15.5]].forEach(r=>agua(G.forro,r[0],r[1],r[2],r[3],yNE,M.madeiraForro,0.025,OFF));
[[-1.5,2.5,3.5,9.5],[0,7.3,9.5,13],[3.59,7.3,7.74,9.5]].forEach(r=>caixa(G.forro,r[0],r[1],FORRO_S,FORRO_S+0.03,r[2],r[3],M.gesso,false));
/* cozinha: forro rebaixado com o plenum da exaustão — 2 frestas de 30 mm + luz linear entre elas */
caixa(G.forro,0,7.3,FORRO_COZ,FORRO_COZ+0.03,8.0,10.03,M.gesso,false);
caixa(G.forro,0,7.3,FORRO_COZ,FORRO_COZ+0.03,11.27,13,M.gesso,false);
caixa(G.forro,0,2.1,FORRO_COZ,FORRO_COZ+0.03,10.03,11.27,M.gesso,false);
caixa(G.forro,4.7,7.3,FORRO_COZ,FORRO_COZ+0.03,10.03,11.27,M.gesso,false);
caixa(G.forro,2.1,4.7,FORRO_COZ,FORRO_COZ+0.03,10.06,11.24,M.gesso,false);
caixa(G.forro,2.1,4.7,FORRO_COZ-0.005,FORRO_COZ+0.06,10.03,10.06,M.preto,false);   // fresta 1
caixa(G.forro,2.1,4.7,FORRO_COZ-0.005,FORRO_COZ+0.06,11.24,11.27,M.preto,false);   // fresta 2
caixa(G.forro,2.15,4.65,FORRO_COZ-0.01,FORRO_COZ,10.62,10.68,M.luz,false);          // luz linear

/* =============================== COBOGÓ E MURO =============================== */
(function(){
  const x1=3.5,x2=8.44,z=-1.0,h=3.0;
  const mat=M.cobogo.clone(); mat.map=M.cobogo.map.clone(); mat.map.needsUpdate=true; mat.map.repeat.set((x2-x1)/0.30,h/0.30);
  const m=new THREE.Mesh(new THREE.BoxGeometry(x2-x1,h,0.10),mat); m.position.set((x1+x2)/2,h/2,z); m.castShadow=true; G.cobogo.add(m);
  [3.62,5.6,7.5].forEach(x=>caixa(G.cobogo,x-0.08,x+0.08,0,h,z-0.08,z+0.08,M.monolev));
  caixa(G.cobogo,x1,x2,h,h+0.08,z-0.09,z+0.09,M.monolev);
})();
function muro(x1,z1,x2,z2){
  const L=Math.hypot(x2-x1,z2-z1), vert=Math.abs(x2-x1)<1e-6;
  const mat=M.muro.clone(); mat.map=M.muro.map.clone(); mat.map.needsUpdate=true; mat.map.repeat.set(L/1.62,3/0.5);
  const m=new THREE.Mesh(new THREE.BoxGeometry(vert?0.10:L,3.0,vert?L:0.10),mat); m.position.set((x1+x2)/2,1.5,(z1+z2)/2);
  m.castShadow=true; m.receiveShadow=true; G.muro.add(m);
}
muro(-1.58,-4,-1.58,26); muro(8.56,-4,8.56,26); muro(-1.58,26.05,8.56,26.05);

/* =============================== MOBILIÁRIO — peças =============================== */
function cadeira(g,x,y,z,rot,mat=M.freijo,assento=M.tecidoClaro){
  const s=local(g,x,y,z,rot);
  caixa(s,-0.22,0.22,0.42,0.47,-0.22,0.22,assento); caixa(s,-0.22,0.22,0.47,0.92,0.18,0.22,mat);
  [[-0.19,-0.19],[0.19,-0.19],[-0.19,0.19],[0.19,0.19]].forEach(([a,b])=>caixa(s,a-0.018,a+0.018,0,0.42,b-0.018,b+0.018,mat));
}
function banqueta(g,x,y,z){
  cil(g,x,y+0.7,y+0.76,z,0.19,M.couro); cil(g,x,y+0.02,y+0.7,z,0.025,M.preto); cil(g,x,y,y+0.02,z,0.2,M.preto);
  const a=new THREE.Mesh(new THREE.TorusGeometry(0.15,0.01,6,20),M.preto); a.rotation.x=Math.PI/2; a.position.set(x,y+0.3,z); g.add(a);
}
function mesa(g,x1,x2,z1,z2,y,tampo=M.freijo,pe=M.preto,h=0.75){
  caixa(g,x1,x2,y+h-0.04,y+h,z1,z2,tampo);
  [[x1+0.08,z1+0.08],[x2-0.08,z1+0.08],[x1+0.08,z2-0.08],[x2-0.08,z2-0.08]].forEach(([a,b])=>caixa(g,a-0.025,a+0.025,y,y+h-0.04,b-0.025,b+0.025,pe));
}
function pendente(g,x,yTeto,yLamp,z,r=0.16,mat=M.preto){
  barra(g,[x,yTeto,z],[x,yLamp+0.18,z],0.008,M.preto);
  cil(g,x,yLamp,yLamp+0.18,z,r,mat,20,r*0.35); cil(g,x,yLamp-0.005,yLamp+0.003,z,r*0.92,M.luz);
}
function planta(g,x,y,z,esc=1){
  cil(g,x,y,y+0.42*esc,z,0.2*esc,M.vaso,16,0.24*esc);
  esfera(g,x,y+0.75*esc,z,0.38*esc,M.folha,1.2); esfera(g,x+0.15*esc,y+1.0*esc,z-0.1*esc,0.25*esc,M.folha2);
}
function livros(g,x1,x2,y,z1,z2,eixoX=true){
  let p=eixoX?x1:z1; const fim=eixoX?x2:z2; let i=0;
  while(p<fim-0.03){ const w=0.025+rnd()*0.035, h=0.18+rnd()*0.1, m=M.livros[i++%M.livros.length];
    if(eixoX) caixa(g,p,p+w,y,y+h,z1,z2,m,false); else caixa(g,x1,x2,y,y+h,p,p+w,m,false);
    p+=w+0.004; if(rnd()<0.08) p+=0.12; }
}
function estante(g,x1,x2,z1,z2,y,h,eixoX=true){
  const m=M.nogueira, n=5;
  caixa(g,x1,x2,y,y+0.04,z1,z2,m); caixa(g,x1,x2,y+h-0.03,y+h,z1,z2,m);
  if(eixoX){ caixa(g,x1,x1+0.03,y,y+h,z1,z2,m); caixa(g,x2-0.03,x2,y,y+h,z1,z2,m); }
  else { caixa(g,x1,x2,y,y+h,z1,z1+0.03,m); caixa(g,x1,x2,y,y+h,z2-0.03,z2,m); }
  for(let i=1;i<n;i++){ const yy=y+h*i/n; caixa(g,x1,x2,yy,yy+0.025,z1,z2,m); livros(g,eixoX?x1+0.05:x1+0.02,eixoX?x2-0.05:x2-0.02,yy+0.025,eixoX?z1+0.02:z1+0.05,eixoX?z2-0.02:z2-0.05,eixoX); }
}
/* armário: frente para a face indicada ('x+','x-','z+','z-'), com portas marcadas */
function armario(g,x1,x2,y1,y2,z1,z2,mat,frente,porta=0.5,puxador=true){
  caixa(g,x1,x2,y1,y2,z1,z2,mat);
  const ao=frente[0]==='x'; const a0=ao?z1:x1, a1=ao?z2:x2; const n=Math.max(1,Math.round((a1-a0)/porta));
  const f=frente[1]==='+'?(ao?x2:z2)+0.002:(ao?x1:z1)-0.002;
  for(let i=1;i<n;i++){ const p=a0+(a1-a0)*i/n; if(ao) caixa(g,f-0.002,f+0.002,y1+0.02,y2-0.02,p-0.003,p+0.003,M.preto,false); else caixa(g,p-0.003,p+0.003,y1+0.02,y2-0.02,f-0.002,f+0.002,M.preto,false); }
  if(puxador) for(let i=0;i<n;i++){ const p=a0+(a1-a0)*(i+(i%2?0.12:0.88))/n, yy=Math.min(y2-0.15,(y1+y2)/2+0.1);
    if(ao) caixa(g,f,f+(frente[1]==='+'?0.02:-0.02),yy-0.12,yy+0.12,p-0.01,p+0.01,M.inox,false); else caixa(g,p-0.01,p+0.01,yy-0.12,yy+0.12,f,f+(frente[1]==='+'?0.02:-0.02),M.inox,false); }
}
function gavetas(g,x1,x2,y1,y2,z1,z2,frente,n){
  const ao=frente[0]==='x', f=frente[1]==='+'?(ao?x2:z2)+0.002:(ao?x1:z1)-0.002;
  for(let i=1;i<n;i++){ const yy=y1+(y2-y1)*i/n; if(ao) caixa(g,f-0.002,f+0.002,yy-0.003,yy+0.003,z1+0.02,z2-0.02,M.preto,false); else caixa(g,x1+0.02,x2-0.02,yy-0.003,yy+0.003,f-0.002,f+0.002,M.preto,false); }
}
function vasoSanitario(g,x,y,z,rot){
  const s=local(g,x,y,z,rot);
  caixa(s,-0.18,0.18,0,0.36,-0.05,0.12,M.louca); esfera(s,0,0.36,-0.12,0.2,M.louca,0.55); caixa(s,-0.19,0.19,0.4,0.43,-0.32,0.12,M.louca);
  caixa(s,-0.11,0.11,0.95,1.1,0.17,0.19,M.inox);                                   // placa de acionamento (caixa embutida)
}
function cuba(g,x,y,z,r=0.21){ cil(g,x,y-0.12,y+0.005,z,r,M.louca,24); cil(g,x,y-0.115,y+0.006,z,r-0.02,M.preto,24); }
function torneira(g,x,y,z,rot=0){ const s=local(g,x,y,z,rot); cil(s,0,0,0.28,0,0.018,M.inox,10); caixa(s,-0.015,0.015,0.25,0.28,0,0.16,M.inox); }
function chuveiro(g,x,yPiso,z,rot,ralo){
  const s=local(g,x,yPiso,z,rot);
  cil(s,0,2.12,2.14,0.25,0.15,M.inox,24); barra(s,[0,2.13,0],[0,2.13,0.25],0.02,M.inox); caixa(s,-0.06,0.06,1.05,1.2,0,0.03,M.inox);
  if(ralo) caixa(g,ralo[0],ralo[1],yPiso+0.012,yPiso+0.016,ralo[2],ralo[3],M.inox,false);
}
function espelho(g,x1,x2,y1,y2,z1,z2){ caixa(g,x1,x2,y1,y2,z1,z2,M.espelho,false); }
function cama(g,x1,x2,z1,z2,y,cab){                 // cab: lado da cabeceira 'x+','x-','z+','z-'
  caixa(g,x1,x2,y+0.06,y+0.32,z1,z2,M.freijo); caixa(g,x1+0.03,x2-0.03,y+0.32,y+0.52,z1+0.03,z2-0.03,M.linho);
  const ao=cab[0]==='x', pos=cab[1]==='+';
  // edredom cobrindo 2/3 a partir dos pés
  if(ao){ const c=pos?x1:x2, L=(x2-x1)*0.66; caixa(g,pos?c:c-L,pos?c+L:c,y+0.52,y+0.56,z1,z2,M.azulPetroleo); }
  else { const c=pos?z1:z2, L=(z2-z1)*0.66; caixa(g,x1,x2,y+0.52,y+0.56,pos?c:c-L,pos?c+L:c,M.azulPetroleo); }
  // travesseiros + cabeceira
  if(ao){ const xc=pos?x2:x1, d=pos?-1:1, n=(z2-z1)>1.3?2:1;
    for(let i=0;i<n;i++){ const zc=z1+(z2-z1)*(i+0.5)/n; caixa(g,Math.min(xc+d*0.08,xc+d*0.42),Math.max(xc+d*0.08,xc+d*0.42),y+0.52,y+0.64,zc-0.32,zc+0.32,M.louca); }
    caixa(g,pos?x2:x1-0.06,pos?x2+0.06:x1,y,y+1.15,z1-0.05,z2+0.05,M.tecido);
  } else { const zc=pos?z2:z1, d=pos?-1:1, n=(x2-x1)>1.3?2:1;
    for(let i=0;i<n;i++){ const xc=x1+(x2-x1)*(i+0.5)/n; caixa(g,xc-0.32,xc+0.32,y+0.52,y+0.64,Math.min(zc+d*0.08,zc+d*0.42),Math.max(zc+d*0.08,zc+d*0.42),M.louca); }
    caixa(g,x1-0.05,x2+0.05,y,y+1.15,pos?z2:z1-0.06,pos?z2+0.06:z1,M.tecido);
  }
}
function criado(g,x1,x2,z1,z2,y,lampada=true){
  caixa(g,x1,x2,y,y+0.5,z1,z2,M.nogueira);
  if(lampada){ const x=(x1+x2)/2, z=(z1+z2)/2; cil(g,x,y+0.5,y+0.82,z,0.03,M.preto); cil(g,x,y+0.78,y+0.95,z,0.13,M.linho,18,0.1); }
}
function sofa(g,x1,x2,z1,z2,y,costas){       // costas: 'x+','x-','z+','z-'
  caixa(g,x1,x2,y,y+0.42,z1,z2,M.tecido);
  const ao=costas[0]==='x', pos=costas[1]==='+';
  if(ao){ caixa(g,pos?x2-0.22:x1,pos?x2:x1+0.22,y+0.42,y+0.85,z1,z2,M.tecido); caixa(g,x1,x2,y+0.42,y+0.66,z1,z1+0.18,M.tecido); caixa(g,x1,x2,y+0.42,y+0.66,z2-0.18,z2,M.tecido);
    for(let z=z1+0.45;z<z2-0.3;z+=0.55) caixa(g,pos?x2-0.36:x1+0.22,pos?x2-0.22:x1+0.36,y+0.42,y+0.78,z-0.2,z+0.2,M.almofada);
  } else { caixa(g,x1,x2,y+0.42,y+0.85,pos?z2-0.22:z1,pos?z2:z1+0.22,M.tecido); caixa(g,x1,x1+0.18,y+0.42,y+0.66,z1,z2,M.tecido); caixa(g,x2-0.18,x2,y+0.42,y+0.66,z1,z2,M.tecido);
    for(let x=x1+0.45;x<x2-0.3;x+=0.55) caixa(g,x-0.2,x+0.2,y+0.42,y+0.78,pos?z2-0.36:z1+0.22,pos?z2-0.22:z1+0.36,M.almofada); }
}
function poltrona(g,x,y,z,rot){ const s=local(g,x,y,z,rot);
  caixa(s,-0.4,0.4,0,0.4,-0.4,0.4,M.couro); caixa(s,-0.4,0.4,0.4,0.85,0.22,0.4,M.couro); caixa(s,-0.4,-0.3,0.4,0.6,-0.4,0.4,M.couro); caixa(s,0.3,0.4,0.4,0.6,-0.4,0.4,M.couro); }
function tapete(g,x1,x2,z1,z2,y,mat=M.tapete){ caixa(g,x1,x2,y+0.012,y+0.022,z1,z2,mat,false); }
function quadro(g,x1,x2,y1,y2,z1,z2,cor){ caixa(g,x1,x2,y1,y2,z1,z2,M.preto,false);
  const dx=x2-x1, dz=z2-z1; caixa(g,x1+(dx>0.05?0.04:-0.002),x2-(dx>0.05?0.04:-0.002),y1+0.04,y2-0.04,z1+(dz>0.05?0.04:-0.002),z2-(dz>0.05?0.04:-0.002),std(cor),false); }
function carro(g,x,y,z){
  const s=local(g,x,y,z,0);
  caixa(s,-0.9,0.9,0.3,0.85,-2.3,2.3,M.carro); caixa(s,-0.78,0.78,0.85,1.38,-1.2,1.0,M.carro);
  caixa(s,-0.79,0.79,0.9,1.33,-1.15,-0.6,M.vidro); caixa(s,-0.79,0.79,0.9,1.33,0.55,0.95,M.vidro);
  caixa(s,-0.8,0.8,0.92,1.3,-0.55,0.5,M.preto);
  [[-0.82,-1.45],[0.82,-1.45],[-0.82,1.45],[0.82,1.45]].forEach(([a,b])=>{ const r=new THREE.Mesh(new THREE.CylinderGeometry(0.33,0.33,0.22,20),M.pneu); r.rotation.z=Math.PI/2; r.position.set(a,0.33,b); r.castShadow=true; s.add(r); });
  caixa(s,-0.7,-0.4,0.6,0.72,-2.31,-2.29,M.luz,false); caixa(s,0.4,0.7,0.6,0.72,-2.31,-2.29,M.luz,false);
}
function espreguicadeira(g,x,y,z,rot){ const s=local(g,x,y,z,rot);
  caixa(s,-0.32,0.32,0.18,0.3,-0.9,0.5,M.freijo); caixa(s,-0.3,0.3,0.3,0.36,-0.88,0.48,M.linho);
  const enc=new THREE.Mesh(new THREE.BoxGeometry(0.6,0.06,0.6),M.linho); enc.position.set(0,0.55,0.72); enc.rotation.x=-0.9; s.add(enc);
  [[-0.28,-0.85],[0.28,-0.85],[-0.28,0.45],[0.28,0.45]].forEach(([a,b])=>caixa(s,a-0.02,a+0.02,0,0.18,b-0.02,b+0.02,M.freijo)); }

/* =============================== MOBILIÁRIO — térreo =============================== */
const T=G.movT, S=G.movS, P2=PISO2;
/* garagem */
carro(T,1.0,0,2.75);
estante(T,-1.42,-0.2,4.95,5.42,0,2.0);
caixa(T,2.4,3.4,0,0.9,4.9,5.42,M.laca); gavetas(T,2.4,3.4,0,0.9,4.9,5.42,'z-',3);
/* sala */
tapete(T,4.05,6.95,1.45,4.65,0,M.tapeteClaro);
sofa(T,4.2,6.6,3.65,4.55,0,'z+');
mesa(T,4.9,5.9,2.35,3.05,0,M.nogueira,M.nogueira,0.36);
poltrona(T,6.45,0,2.1,-2.3); poltrona(T,4.35,0,2.0,2.3);
planta(T,6.95,0,4.55,1.3); planta(T,3.95,0,4.9,0.9);
caixa(T,3.55,3.95,0,0.5,1.3,2.8,M.nogueira); livros(T,3.6,3.9,0.5,1.4,2.7,false);   // aparador sob a escada
pendente(T,5.4,5.95,2.6,2.7,0.32,M.lacaClara);                                      // luminária do vão duplo
/* jantar */
mesa(T,4.4,6.4,5.9,6.9,0,M.freijo,M.preto);
[4.75,5.4,6.05].forEach(x=>{ cadeira(T,x,0,5.55,0); cadeira(T,x,0,7.25,Math.PI); });
cadeira(T,4.05,0,6.4,-Math.PI/2); cadeira(T,6.75,0,6.4,Math.PI/2);
[4.9,5.9].forEach(x=>pendente(T,x,5.95,1.75,6.4,0.15));
/* cozinha: ilha 2,80 × 1,30 em sinterizada (pia grande + Invisacook) */
caixa(T,2.0,4.8,0.08,0.88,10.05,11.25,M.laca); caixa(T,2.0,4.8,0,0.08,10.1,11.2,M.preto);
gavetas(T,2.0,4.8,0.08,0.88,10.05,11.25,'z+',3);
for(let x=2.0+0.7;x<4.8;x+=0.7){ caixa(T,x-0.003,x+0.003,0.1,0.86,11.252,11.256,M.preto,false); }
caixa(T,1.98,4.82,0.88,0.93,10.0,11.3,M.sinter);
caixa(T,1.98,2.0,0.08,0.93,10.0,11.3,M.sinter); caixa(T,4.8,4.82,0.08,0.93,10.0,11.3,M.sinter);    // laterais em cascata
caixa(T,2.3,3.2,0.905,0.931,10.3,10.9,M.preto,false);                                              // cuba de embutir
torneira(T,2.75,0.93,11.0,Math.PI);
caixa(T,3.55,4.55,0.931,0.933,10.25,11.05,std(0xCBC6BE,{roughness:0.35}),false);                  // zona do Invisacook (só textura)
[2.7,3.4,4.1].forEach(x=>banqueta(T,x,0,9.65));
/* bancada NE */
caixa(T,6.65,7.25,0.1,0.88,8.05,11.15,M.laca); caixa(T,6.6,7.25,0.88,0.93,8.0,11.2,M.sinter);
gavetas(T,6.65,7.25,0.1,0.88,8.05,10.25,'x-',3);
caixa(T,6.645,6.65,0.12,0.86,10.3,10.9,M.inox,false);                                              // lava-louças
caixa(T,6.7,7.2,0.93,1.33,9.0,9.6,M.inox); caixa(T,6.695,6.7,0.98,1.28,9.05,9.55,M.preto,false);  // forno
caixa(T,6.75,7.2,0.93,1.24,9.75,10.27,M.inox); caixa(T,6.745,6.75,0.97,1.2,9.8,10.1,M.preto,false); // micro-ondas
caixa(T,6.8,7.15,0.93,1.43,10.45,10.76,M.preto); cil(T,6.98,1.06,1.16,10.6,0.06,M.vidro);         // b.blend
/* geladeira side-by-side */
caixa(T,6.5,7.25,0.02,1.79,12.15,12.95,M.inox); caixa(T,6.495,6.5,0.04,1.77,12.548,12.552,M.preto,false);
caixa(T,6.47,6.5,0.7,1.4,12.5,12.52,M.preto); caixa(T,6.47,6.5,0.7,1.4,12.58,12.6,M.preto);
/* faixa SO: torre de louças + despensa */
caixa(T,0.05,0.65,0.1,0.9,8.15,9.35,M.laca); gavetas(T,0.05,0.65,0.1,0.9,8.15,9.35,'x+',3);
caixa(T,0.05,0.65,0.9,2.3,8.15,9.35,M.laca);
caixa(T,0.652,0.656,0.95,2.25,8.2,9.3,M.vidro,false);
for(let y=1.3;y<2.2;y+=0.4) caixa(T,0.1,0.6,y,y+0.02,8.2,9.3,M.vidro,false);
caixa(T,0.66,0.69,0.95,2.25,8.74,8.76,M.esquadria,false);
caixa(T,0.05,0.62,0.1,0.92,9.5,10.4,M.inox); gavetas(T,0.05,0.62,0.1,0.92,9.5,10.4,'x+',2);       // 2 gavetas resfriadas
for(let y=1.2;y<2.5;y+=0.38){ caixa(T,0.05,0.45,y,y+0.025,9.45,10.45,M.carvalho); for(let z=9.55;z<10.4;z+=0.16) caixa(T,0.1,0.38,y+0.025,y+0.2,z,z+0.11,M.livros[Math.floor(rnd()*6)],false); }
/* lavabo */
vasoSanitario(T,0.95,0,5.62,Math.PI);
caixa(T,0.05,0.5,0.82,0.86,6.1,6.9,M.sinterEsc); cuba(T,0.28,0.86,6.5,0.17); torneira(T,0.07,0.86,6.5,Math.PI/2);
espelho(T,0.02,0.04,1.0,1.55,6.15,6.85);
/* banheiro do fundo (sem box) */
chuveiro(T,0.03,0,10.85,-Math.PI/2,[0.05,1.45,11.15,11.2]);
caixa(T,0.05,0.55,0.82,0.86,11.45,12.35,M.sinterEsc); cuba(T,0.3,0.86,11.9,0.18); torneira(T,0.07,0.86,11.9,Math.PI/2);
vasoSanitario(T,1.3,0,12.3,Math.PI/2);
/* lavanderia + varal */
caixa(T,7.62,8.22,0,0.85,12.3,12.92,M.louca); cil(T,7.92,0.3,0.6,12.29,0.2,M.vidro,24).rotation.x=Math.PI/2;
caixa(T,7.85,8.4,0.6,0.9,10.6,11.2,M.louca); caixa(T,7.85,8.4,0,0.6,10.6,11.2,M.laca); torneira(T,8.38,0.9,10.9,-Math.PI/2);
armario(T,7.85,8.4,0,2.1,9.1,10.45,M.lacaClara,'x-',0.45);
[7.55,7.75,7.95,8.15].forEach(x=>barra(T,[x,1.95,5.0],[x,1.95,8.85],0.01,M.inox));
[[7.75,6.0,0x3E5C66],[7.95,6.6,0xE4E1DA],[7.55,7.3,0xC28A3E],[8.15,7.9,0x8C8F86]].forEach(([x,z,c])=>caixa(T,x-0.01,x+0.01,1.35,1.94,z,z+0.5,std(c),false));
/* jardim de inverno: parede verde, vasos */
caixa(T,8.36,8.42,0.05,3.0,0.85,4.85,M.folha);
for(let z=1.0;z<4.8;z+=0.32) for(let y=0.3;y<2.9;y+=0.42) esfera(T,8.32,y+rnd()*0.15,z+rnd()*0.1,0.13+rnd()*0.06,rnd()<0.5?M.folha:M.folha2);
planta(T,7.6,0,1.15,1.1); planta(T,7.65,0,4.5,0.8);
/* varanda gourmet */
caixa(T,6.5,7.25,0,0.9,13.1,14.0,M.monolev); caixa(T,6.48,7.27,0.9,0.95,13.08,14.02,M.sinterEsc);
caixa(T,6.55,7.2,0.95,1.75,13.15,13.95,M.preto); caixa(T,6.54,6.56,1.0,1.55,13.25,13.85,std(0x1A1A1A),false);
caixa(T,6.6,7.15,1.75,2.95,13.2,13.7,M.inox);                                                     // coifa/chaminé
caixa(T,6.65,7.25,0,0.9,14.0,15.4,M.laca); caixa(T,6.63,7.27,0.9,0.95,13.98,15.42,M.sinterEsc);
cuba(T,6.95,0.95,14.8,0.2); torneira(T,7.2,0.95,14.8,-Math.PI/2);
mesa(T,2.0,4.6,14.0,15.0,0,M.freijo,M.preto);
[2.5,3.3,4.1].forEach(x=>{ cadeira(T,x,0,13.65,0,M.preto,M.tecido); cadeira(T,x,0,15.35,Math.PI,M.preto,M.tecido); });
cadeira(T,1.65,0,14.5,-Math.PI/2,M.preto,M.tecido); cadeira(T,4.95,0,14.5,Math.PI/2,M.preto,M.tecido);
[2.6,3.3,4.0].forEach(x=>pendente(T,x,3.0,2.2,14.5,0.12,M.lacaClara));
planta(T,0.4,0,15.1,1.0);
/* quintal e frente */
[[1.5,20],[6,22.5],[3.8,24.5]].forEach(([x,z])=>{ cil(G.lote,x,0,2.2,z,0.13,M.nogueira,8,0.09); esfera(G.lote,x,2.9,z,1.4,M.folha); esfera(G.lote,x+0.6,3.3,z-0.3,0.9,M.folha2); });
caixa(G.lote,2.0,6.0,-0.05,0.02,17.5,20.5,M.madeira);                                             // deck
for(let x=3.9;x<7.2;x+=0.55) planta(G.lote,x,0,-0.55,0.7);
caixa(G.lote,-1.42,-0.55,0,1.75,13.3,16.2,std(0x3F4A52));                                         // cisterna 5.000 L
cil(G.lote,-0.98,1.75,1.85,14.5,0.2,M.aco);

/* =============================== MOBILIÁRIO — superior =============================== */
/* mezanino: escritório + leitura */
tapete(S,-1.2,3.3,0.6,3.2,P2,M.tapete);
mesa(S,-0.7,1.1,0.2,0.85,P2,M.freijo,M.preto);
caixa(S,-0.05,0.55,P2+0.79,P2+1.15,0.3,0.33,M.preto); caixa(S,0.15,0.35,P2+0.75,P2+0.79,0.35,0.5,M.preto);
cadeira(S,0.2,P2,1.25,Math.PI,M.preto,M.preto);
estante(S,0.1,1.9,3.0,3.42,P2,2.3);
/* lavabo do mezanino */
caixa(S,-0.95,-0.25,P2+0.82,P2+0.86,2.15,2.55,M.sinterEsc); cuba(S,-0.6,P2+0.86,2.35,0.15); torneira(S,-0.6,P2+0.86,2.17,0);
espelho(S,-0.9,-0.3,P2+1.0,P2+1.6,2.11,2.13); vasoSanitario(S,-1.25,P2,3.05,-Math.PI/2);
poltrona(S,2.6,P2,2.4,-2.6);
cil(S,3.15,P2,P2+1.55,2.9,0.015,M.preto); cil(S,3.15,P2+1.5,P2+1.72,2.9,0.16,M.linho,18,0.11);
/* banheiro do quarto */
caixa(S,-1.45,-1.0,P2+0.82,P2+0.86,3.65,4.5,M.sinterEsc); cuba(S,-1.22,P2+0.86,4.08,0.17); torneira(S,-1.43,P2+0.86,4.08,Math.PI/2);
espelho(S,-1.47,-1.45,P2+1.0,P2+1.7,3.7,4.45);
vasoSanitario(S,-1.25,P2,4.95,-Math.PI/2);
chuveiro(S,-0.25,P2,5.43,0,[-1.45,-0.05,5.05,5.1]);
/* quarto */
cama(S,0.45,1.65,6.15,8.15,P2,'z+'); criado(S,1.7,2.15,7.7,8.15,P2);
mesa(S,1.95,2.45,5.0,6.2,P2,M.carvalho,M.carvalho);
cadeira(S,1.65,P2,5.6,-Math.PI/2,M.preto,M.azulPetroleo);
armario(S,0.55,2.35,P2,P2+2.4,3.55,4.15,M.lacaClara,'z+',0.6);
tapete(S,0.2,2.0,4.6,6.0,P2,M.tapeteClaro);
/* copa (bebedouro + frigobar) */
caixa(S,0.05,0.65,P2+0.1,P2+0.88,8.3,9.4,M.laca); caixa(S,0.03,0.67,P2+0.88,P2+0.92,8.28,9.42,M.sinter);
caixa(S,0.66,0.67,P2+0.12,P2+0.84,8.35,8.85,M.inox,false);
caixa(S,0.1,0.42,P2+0.92,P2+1.32,9.0,9.32,M.inox);
/* corredor: quadros */
[4.4,5.6].forEach((z,i)=>quadro(S,2.55,2.57,P2+1.2,P2+1.9,z-0.4,z+0.4,i?0x3E5C66:0xC28A3E));
/* suíte: quarto 4,50 m de largura + recanto onde era a galeria */
tapete(S,1.6,4.2,10.0,12.9,P2,M.tapete);
cama(S,2.4,4.45,10.6,12.2,P2,'x+');                                                                 // cabeceira na parede do closet
criado(S,3.98,4.45,10.08,10.54,P2); criado(S,3.98,4.45,12.26,12.72,P2);
caixa(S,1.95,2.33,P2,P2+0.45,10.65,12.15,M.tecido);                                                 // recamier
poltrona(S,0.75,P2,10.2,0.6); planta(S,0.35,P2,12.65,0.9);
caixa(S,3.64,4.1,P2,P2+0.75,8.75,9.45,M.nogueira); espelho(S,3.62,3.64,P2+0.95,P2+1.75,8.8,9.4);    // penteadeira no recanto
cil(S,3.95,P2,P2+0.45,8.45,0.18,M.couro);
quadro(S,1.0,2.4,P2+1.2,P2+2.0,9.55,9.57,0x8C7A66);
/* closet 1,40 × 5,26: armário corrido atrás da cama, sapateira no fundo, espelho */
armario(S,4.55,5.15,P2,P2+2.55,8.8,12.98,M.nogueira,'x+',0.5);
armario(S,5.2,5.85,P2,P2+1.0,12.6,12.98,M.nogueira,'z-',0.33);
espelho(S,5.86,5.88,P2+0.3,P2+2.0,9.6,10.4);
caixa(S,5.2,5.5,P2+2.55,P2+2.57,8.0,12.9,M.luz,false);
/* banheiro da suíte 1,40 × 5,26 (sem box): bancada dupla na frente, vaso no meio, banho no fundo junto à janela */
caixa(S,6.8,7.25,P2+0.82,P2+0.86,8.0,9.6,M.sinterEsc); caixa(S,6.85,7.25,P2+0.2,P2+0.82,8.0,9.6,M.nogueira);
cuba(S,7.0,P2+0.86,8.4,0.18); cuba(S,7.0,P2+0.86,9.2,0.18);
torneira(S,7.23,P2+0.86,8.4,-Math.PI/2); torneira(S,7.23,P2+0.86,9.2,-Math.PI/2);
espelho(S,7.23,7.25,P2+1.0,P2+1.85,8.05,9.55);
vasoSanitario(S,7.05,P2,10.4,Math.PI/2);
caixa(S,5.95,6.4,P2,P2+0.45,12.2,12.95,M.microcimento);                                             // banco do banho
chuveiro(S,7.27,P2,12.4,Math.PI/2,[5.95,7.25,11.82,11.87]);
/* terraço */
espreguicadeira(S,4.6,P2,14.3,0); espreguicadeira(S,5.6,P2,14.3,0);
mesa(S,5.0,5.25,15.0,15.25,P2,M.freijo,M.freijo,0.45);
mesa(S,1.0,1.7,14.3,15.0,P2,M.preto,M.preto,0.72); cadeira(S,1.35,P2,13.95,0,M.preto,M.tecido); cadeira(S,1.35,P2,15.3,Math.PI,M.preto,M.tecido);
planta(S,0.35,P2,15.15,1.0); planta(S,6.95,P2,15.15,1.1); planta(S,6.95,P2,13.35,0.8);
/* área técnica */
caixa(S,7.45,8.35,P2,P2+0.85,11.9,12.85,M.louca); cil(S,7.9,P2+0.4,P2+0.8,12.86,0.22,M.preto,24).rotation.x=Math.PI/2;
cil(S,7.95,P2,P2+1.6,10.55,0.32,M.louca,24);
caixa(S,8.38,8.44,P2+0.9,P2+1.6,9.4,9.9,M.laca);                                                   // QDCA IP65
cil(S,7.8,P2+0.6,P2+0.95,9.6,0.16,M.inox,20);                                                      // motor inline da exaustão

/* =============================== DETALHES DE PROJETO RECENTES =============================== */
M.pelicula=std(0x2E3A44,{transparent:true,opacity:0.42,metalness:0.6,roughness:0.15,depthWrite:false,side:THREE.DoubleSide});
caixa(G.superior,3.8,7.0,PISO2,5.7,-0.035,-0.025,M.pelicula);                        // película só no trecho do superior
const pvc=std(0xE8E8E4,{roughness:0.5});
cil(G.lote,-1.0,0,1.2,12.9,0.1,pvc);                                                  // descarte de primeira chuva (216 L)
caixa(G.lote,-1.42,-0.62,0,1.9,16.4,18.4,std(0x5A6B78));                              // reserva potável 3.000 L no solo
caixa(G.lote,-1.35,-0.95,0,0.42,18.6,18.95,M.aco);                                     // pressurizador com inversor
barra(G.lote,[-1.15,0.3,18.6],[-1.15,0.3,18.4],0.04,M.aco);

/* =============================== FUSÃO DE MALHAS (desempenho) ===============================
   ~1.500 peças viram algumas dezenas de malhas: uma por grupo e material. */
function fundir(g){
  g.updateMatrixWorld(true);
  const lotes=new Map(), velhos=[];
  g.traverse(o=>{
    if(!o.isMesh) return;
    let geo=o.geometry.clone(); geo.applyMatrix4(o.matrixWorld); if(geo.index) geo=geo.toNonIndexed();
    Object.keys(geo.attributes).forEach(n=>{ if(n!=='position'&&n!=='normal'&&n!=='uv') geo.deleteAttribute(n); });
    if(!geo.attributes.uv) geo.setAttribute('uv',new THREE.BufferAttribute(new Float32Array(geo.attributes.position.count*2),2));
    geo.clearGroups();
    const k=o.material.uuid+(o.castShadow?'|s':'|n');
    if(!lotes.has(k)) lotes.set(k,{mat:o.material,cast:o.castShadow,geos:[]});
    lotes.get(k).geos.push(geo); velhos.push(o);
  });
  velhos.forEach(o=>o.geometry.dispose());
  g.clear();
  for(const {mat,cast,geos} of lotes.values()){
    const m=new THREE.Mesh(THREE.BufferGeometryUtils.mergeGeometries(geos,false),mat);
    m.castShadow=cast; m.receiveShadow=true; m.matrixAutoUpdate=false; g.add(m); geos.forEach(x=>x.dispose());
  }
}
const MALHAS_ANTES=(()=>{ let n=0; scene.traverse(o=>{ if(o.isMesh) n++; }); return n; })();
['lote','terreo','superior','telhado','estrutura','forro','muro','cobogo','movT','movS'].forEach(k=>fundir(G[k]));
const MALHAS_DEPOIS=(()=>{ let n=0; scene.traverse(o=>{ if(o.isMesh) n++; }); return n; })();

/* =============================== RÓTULOS 3D =============================== */
const ROT_T=[['Garagem',1,1.6,2.8],['Sala, pé-direito duplo',5.4,1.6,3.0],['Jantar',5.4,1.4,6.4],['Escada aberta',5.3,1.9,0.7],
  ['Lavabo',0.75,1.5,6.25],['Cozinha',5.6,1.6,9.0],['Ilha com Invisacook',3.4,1.4,10.65],['Despensa',0.75,2.6,9.95],
  ['Banheiro',0.75,1.5,11.75],['Lavanderia',7.9,2.3,11.1],['Jardim de inverno',7.9,2.3,2.85],['Varal',7.9,2.3,6.95],
  ['Varanda gourmet',3.3,1.4,14.5],['Churrasqueira',6.9,2.3,13.55]];
const ROT_S=[['Mezanino',1,P2+1.6,1.4],['Lavabo',-0.75,P2+1.6,2.8],['Banho do quarto',-0.75,P2+1.6,4.5],['Quarto',1.25,P2+1.6,5.3],['Corredor',3.05,P2+1.6,6.0],
  ['Copa',1.25,P2+1.6,8.85],['Suíte',1.2,P2+1.6,11.2],['Closet',5.35,P2+1.7,11.0],['Banho da suíte',6.45,P2+1.6,10.9],
  ['Terraço',3.6,P2+1.4,14.3],['Área técnica aberta',7.9,P2+1.6,11.0]];
const ROT_X=[['Cobogó, 3,00 m',6.0,3.5,-1.0],['Rua do condomínio',3.5,0.4,-7],['Quintal',3.5,0.5,19],['Cisterna 5.000 L',-1,2.2,14.7],
  ['Lanternim',4,7.75,7],['Reserva potável 3.000 L',-1,2.4,17.4],['Muro de divisa, 3,00 m',-1.6,3.4,21],['Frente noroeste',3.5,0.4,-3.2]];
function rotulo(g,txt,x,y,z,tam=1){
  const c=document.createElement('canvas'), ctx=c.getContext('2d'); if(!ctx) return; const fs=42;
  ctx.font=`600 ${fs}px Archivo, system-ui, sans-serif`;
  const w=Math.ceil(ctx.measureText(txt).width)+40, h=70; c.width=w; c.height=h;
  ctx.font=`600 ${fs}px Archivo, system-ui, sans-serif`; const r=12; ctx.fillStyle='rgba(26,31,36,.82)';
  ctx.beginPath(); ctx.moveTo(r,0); ctx.lineTo(w-r,0); ctx.quadraticCurveTo(w,0,w,r); ctx.lineTo(w,h-r); ctx.quadraticCurveTo(w,h,w-r,h);
  ctx.lineTo(r,h); ctx.quadraticCurveTo(0,h,0,h-r); ctx.lineTo(0,r); ctx.quadraticCurveTo(0,0,r,0); ctx.fill();
  ctx.fillStyle='#E7EAEC'; ctx.textBaseline='middle'; ctx.fillText(txt,20,h/2+2);
  const t=new THREE.CanvasTexture(c); t.colorSpace=THREE.SRGBColorSpace; t.minFilter=THREE.LinearFilter;
  const s=new THREE.Sprite(new THREE.SpriteMaterial({map:t,depthTest:false,transparent:true,sizeAttenuation:false}));
  const hh=(MOVEL?0.026:0.019)*tam;   /* tamanho constante na tela: legível de perto e de longe */
  s.scale.set(hh*w/h,hh,1); s.position.set(x,y,z); s.renderOrder=999; g.add(s);
}
/* fonte pronta ou, no máximo, 1,5 s: rede lenta ou bloqueio de fontes não pode sumir com os nomes */
Promise.race([document.fonts&&document.fonts.ready?document.fonts.ready:Promise.resolve(), new Promise(r=>setTimeout(r,1500))]).then(()=>{
  ROT_T.forEach(r=>rotulo(G.rotT,...r)); ROT_S.forEach(r=>rotulo(G.rotS,...r)); ROT_X.forEach(r=>rotulo(G.rotX,...r)); aplicar(); desenharMapa();
});

/* =============================== AVATAR =============================== */
const av={x:5.4,y:0,z:7.3,andar:'t'}; let yaw=0, pitch=-0.05;   // yaw 0 = olhando para a fachada (−Z)
const MA=std(0xE5A23C,{roughness:0.5});
cil(G.avatar,0,0.02,1.05,0,0.17,MA,16,0.2); esfera(G.avatar,0,1.4,0,0.13,MA); cil(G.avatar,0,1.05,1.28,0,0.21,MA,16,0.17);
const seta=new THREE.Mesh(new THREE.ConeGeometry(0.16,0.42,3),MA); seta.rotation.x=-Math.PI/2; seta.position.set(0,0.04,-0.45); G.avatar.add(seta);
function frente(){ return {fx:-Math.sin(yaw), fz:-Math.cos(yaw)}; }
function atualizarAvatar(){ pedir(!olhos);
  G.avatar.position.set(av.x,av.y,av.z); G.avatar.rotation.y=yaw;
  if(olhos){ camera.position.set(av.x,av.y+OLHO,av.z); camera.rotation.order='YXZ'; camera.rotation.set(pitch,yaw,0); }
  marcarMapa();
}
const naLaje=(x,z)=>LAJES.some(r=>x>=r[0]&&x<=r[1]&&z>=r[2]&&z<=r[3]);
function colocar(x,z,andarPedido){
  let andar=andarPedido;
  if(andar==='s' && !naLaje(x,z)){ andar='t'; aviso(x>3.59&&x<7.3&&z<7.74?'Ali é o vão duplo: a pessoa foi para o térreo':'Fora do piso superior: a pessoa foi para o térreo'); trocarAndarMapa('t'); }
  if(andar!==andarMapa) trocarAndarMapa(andar);
  av.x=x; av.z=z; av.andar=andar; av.y=andar==='s'?PISO2:0; atualizarAvatar();
}
let tAviso; function aviso(t){ const e=document.getElementById('toast'); e.textContent=t; e.classList.add('on'); clearTimeout(tAviso); tAviso=setTimeout(()=>e.classList.remove('on'),2200); }

/* =============================== MAPA =============================== */
const NS='http://www.w3.org/2000/svg', svg=document.getElementById('mapa');
const U0=-2.6, U1=16.9, V0=-8.9, V1=1.95;
svg.setAttribute('viewBox',`${U0} ${V0} ${U1-U0} ${V1-V0}`); svg.setAttribute('preserveAspectRatio','xMidYMid meet');
let andarMapa='t', marcador=null;
const cssv=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim();
function el(tag,at,pai){ const e=document.createElementNS(NS,tag); for(const k in at) e.setAttribute(k,at[k]); (pai||svg).appendChild(e); return e; }
const R=(x1,x2,z1,z2)=>({x:Math.min(z1,z2),y:-Math.max(x1,x2),width:Math.abs(z2-z1),height:Math.abs(x2-x1)});
function desenharMapa(){
  if(!svg) return; while(svg.firstChild) svg.removeChild(svg.firstChild);
  const parede=cssv('--m-parede')||'#E7EAEC', vidro=cssv('--m-vidro')||'#79B8DE', casa=cssv('--m-casa')||'#39424A', lote=cssv('--m-lote')||'#2B3A2C';
  el('rect',Object.assign(R(-1.5,8.5,-2.6,16.9),{fill:lote}));
  if(andarMapa==='t'){
    el('rect',Object.assign(R(-1.5,8.5,-2.6,0),{fill:lote}));
    PISOS.filter(p=>p.andar==='t').forEach(p=>el('rect',Object.assign(R(p.x1,p.x2,p.z1,p.z2),{fill:'#'+p.cor,opacity:0.55})));
    el('line',{x1:-1.0,y1:-3.5,x2:-1.0,y2:-8.44,stroke:parede,'stroke-width':0.1,'stroke-dasharray':'0.12 0.1'});   // cobogó
  } else {
    LAJES.forEach(r=>el('rect',Object.assign(R(r[0],r[1],r[2],r[3]),{fill:casa})));
    PISOS.filter(p=>p.andar==='s').forEach(p=>el('rect',Object.assign(R(p.x1,p.x2,p.z1,p.z2),{fill:'#'+p.cor,opacity:0.5})));
    el('rect',Object.assign(R(3.59,7.3,0,7.74),{fill:'none',stroke:parede,'stroke-width':0.03,'stroke-dasharray':'0.15 0.12',opacity:0.6}));
  }
  [[-1.58,-2.6,-1.58,16.9],[8.56,-2.6,8.56,16.9]].forEach(m=>el('line',{x1:m[1],y1:-m[0],x2:m[3],y2:-m[2],stroke:parede,'stroke-width':0.1,opacity:0.45}));
  PAREDES.filter(w=>w.andar===andarMapa).forEach(w=>{
    const L=Math.hypot(w.x2-w.x1,w.z2-w.z1), ux=(w.x2-w.x1)/L, uz=(w.z2-w.z1)/L;
    const P=s=>[w.z1+uz*s,-(w.x1+ux*s)];
    const seg=(s,e,cor,lw)=>{ if(e-s<0.01) return; const a=P(s),b=P(e); el('line',{x1:a[0],y1:a[1],x2:b[0],y2:b[1],stroke:cor,'stroke-width':lw,'stroke-linecap':'butt'}); };
    if(w.vidro){ seg(0,L,vidro,0.06); return; }
    const lw=Math.max(w.t,0.1); let cur=0;
    (w.vaos||[]).slice().sort((p,q)=>p.a-q.a).forEach(v=>{
      const relevante=v.y1>w.nivel+0.3 && v.y0<w.nivel+2.4;
      if(!relevante) return;
      seg(cur,v.a,parede,lw);
      if(v.v) seg(v.a,v.b,vidro,0.06);
      cur=v.b;
    });
    seg(cur,L,parede,lw);
  });
  (andarMapa==='t'?ROT_T:ROT_S).forEach(([t,x,,z])=>{
    const e=el('text',{x:z,y:-x,'font-size':0.32,'text-anchor':'middle','dominant-baseline':'middle',fill:parede,opacity:0.8,'font-family':'Archivo, sans-serif','font-weight':600});
    e.textContent=({'Ilha com Invisacook':'Ilha','Escada aberta':'Escada','Despensa':'Desp.','Churrasqueira':'Churrasq.','Área técnica aberta':'Área técnica','Banho do quarto':'Banho','Banho da suíte':'Banho'})[t]||t.split(',')[0];
  });
  el('text',{x:-2.45,y:-3.6,'font-size':0.38,fill:parede,opacity:0.7,'font-family':'Archivo, sans-serif',transform:'rotate(-90 -2.45 -3.6)','text-anchor':'middle'}).textContent='Fachada';
  marcador=el('g',{});
  el('path',{d:'',fill:cssv('--ambar')||'#E5A23C',opacity:0.28,id:'cone'},marcador);
  el('circle',{r:0.24,fill:cssv('--ambar')||'#E5A23C',stroke:parede,'stroke-width':0.05,id:'ponto'},marcador);
  marcarMapa();
}
function marcarMapa(){
  if(!marcador) return;
  const cone=marcador.querySelector('#cone'), ponto=marcador.querySelector('#ponto');
  const visivel=av.andar===andarMapa || av.andar==='t'; marcador.setAttribute('opacity',av.andar===andarMapa?1:0.35);
  const u=av.z, v=-av.x, {fx,fz}=frente(), L=2.6, ab=0.55;
  const dir=(a)=>{ const c=Math.cos(a), s=Math.sin(a); const dx=fx*c-fz*s, dz=fx*s+fz*c; return [u+dz*L, v-dx*L]; };
  const a=dir(ab), b=dir(-ab);
  cone.setAttribute('d',`M${u} ${v} L${a[0]} ${a[1]} L${b[0]} ${b[1]} Z`);
  ponto.setAttribute('cx',u); ponto.setAttribute('cy',v);
  if(!visivel) marcador.setAttribute('opacity',0.35);
}
function ptMapa(ev){ const p=svg.createSVGPoint(); p.x=ev.clientX; p.y=ev.clientY; const q=p.matrixTransform(svg.getScreenCTM().inverse()); return {x:-q.y, z:q.x}; }
let arrastando=false;
svg.addEventListener('pointerdown',ev=>{ ev.preventDefault(); svg.setPointerCapture(ev.pointerId); arrastando=true; const p=ptMapa(ev); colocar(p.x,p.z,andarMapa); });
svg.addEventListener('pointermove',ev=>{ if(!arrastando) return; const p=ptMapa(ev), dx=p.x-av.x, dz=p.z-av.z;
  if(Math.hypot(dx,dz)>0.3){ yaw=Math.atan2(-dx,-dz); pitch=-0.05; atualizarAvatar(); } });
['pointerup','pointercancel'].forEach(t=>svg.addEventListener(t,()=>{ arrastando=false; }));
function trocarAndarMapa(a){ andarMapa=a; document.querySelectorAll('[data-andar]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.andar===a))); desenharMapa(); }
document.querySelectorAll('[data-andar]').forEach(b=>b.addEventListener('click',()=>trocarAndarMapa(b.dataset.andar)));

/* =============================== MAQUETE × PELOS OLHOS =============================== */
const estado={modo:'casa',telhado:2,cobogo:true,muro:true,moveis:true,rotulos:true};
let salvo=null;
function aplicar(){ pedir(true);
  const m=estado.modo, sup=olhos||m!=='terreo';
  G.superior.visible=sup; G.movS.visible=estado.moveis&&sup; G.movT.visible=estado.moveis;
  let tel=olhos?2:(m==='casa'||m==='estrutura'?estado.telhado:0); if(!olhos&&m==='estrutura'&&tel===2) tel=1;
  G.telhado.visible=tel>0; M.telhado.opacity=tel===1?0.22:1; M.telhado.depthWrite=tel!==1;
  G.estrutura.visible=!olhos&&(m==='estrutura'||(m==='casa'&&estado.telhado!==2));
  G.forro.visible=olhos;
  G.cobogo.visible=estado.cobogo; G.muro.visible=estado.muro;
  const rot=estado.rotulos&&!olhos, fechado=G.telhado.visible&&tel===2&&m==='casa';
  G.rotT.visible=rot&&!fechado; G.rotS.visible=rot&&sup&&!fechado; G.rotX.visible=rot;
  G.avatar.visible=!olhos;
  const chip=document.querySelector('[data-camada="telhado"]');
  chip.textContent=['Telhado oculto','Telhado translúcido','Telhado'][estado.telhado]; chip.setAttribute('aria-pressed',String(estado.telhado>0));
}
function entrarOlhos(){
  if(olhos) return; olhos=true; salvo={p:camera.position.clone(),t:controls.target.clone()};
  controls.enabled=false; camera.fov=fovOlhos(); camera.updateProjectionMatrix(); renderer.clippingPlanes=[];
  document.body.classList.add('olhos'); if(av.andar!==andarMapa) trocarAndarMapa(av.andar); aplicar(); atualizarAvatar(); ajusta();
}
function sairOlhos(){
  if(!olhos) return; olhos=false; controls.enabled=true; camera.fov=fovBase(); camera.updateProjectionMatrix();
  if(salvo){ camera.position.copy(salvo.p); controls.target.copy(salvo.t); }
  camera.up.set(0,1,0); document.body.classList.remove('olhos'); aplicar(); onCorte();
}
document.querySelectorAll('[data-visao]').forEach(b=>b.addEventListener('click',()=>{
  document.querySelectorAll('[data-visao]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
  b.dataset.visao==='olhos'?entrarOlhos():sairOlhos();
}));
/* olhar em volta arrastando a tela */
let olhar=null;
renderer.domElement.addEventListener('pointerdown',e=>{ if(!olhos) return; olhar={x:e.clientX,y:e.clientY}; renderer.domElement.setPointerCapture(e.pointerId); });
renderer.domElement.addEventListener('pointermove',e=>{ if(!olhos||!olhar) return;
  yaw+=(e.clientX-olhar.x)*0.0045; pitch=Math.max(-1.25,Math.min(1.25,pitch+(e.clientY-olhar.y)*0.0045));
  olhar={x:e.clientX,y:e.clientY}; atualizarAvatar(); });
['pointerup','pointercancel'].forEach(t=>renderer.domElement.addEventListener(t,()=>{ olhar=null; }));
/* caminhar */
function passo(d){ const {fx,fz}=frente(); av.x+=fx*d; av.z+=fz*d; atualizarAvatar(); }
let repete=null;
[['ir',0.07],['voltar',-0.07]].forEach(([id,d])=>{ const b=document.getElementById(id);
  const parar=()=>{ clearInterval(repete); repete=null; };
  b.addEventListener('pointerdown',e=>{ e.preventDefault(); passo(d); parar(); repete=setInterval(()=>passo(d),40); });
  ['pointerup','pointerleave','pointercancel'].forEach(t=>b.addEventListener(t,parar)); });
const teclas={};
addEventListener('keydown',e=>{ teclas[e.key.toLowerCase()]=true; }); addEventListener('keyup',e=>{ teclas[e.key.toLowerCase()]=false; });
function teclado(){
  if(!olhos) return; let m=false;
  if(teclas['w']||teclas['arrowup']){ passo(0.06); m=true; } if(teclas['s']||teclas['arrowdown']){ passo(-0.06); m=true; }
  if(teclas['a']||teclas['arrowleft']){ yaw+=0.035; m=true; } if(teclas['d']||teclas['arrowright']){ yaw-=0.035; m=true; }
  if(m) atualizarAvatar();
}

/* =============================== CAMADAS, CORTE E VISTAS =============================== */
const painelCamadas=document.getElementById('camadas'), btnCam=document.getElementById('btn-camadas');
function posCamadas(){ const f=document.getElementById('folha').getBoundingClientRect(); painelCamadas.style.bottom=(innerHeight-f.top+8)+'px'; }
btnCam.addEventListener('click',()=>{ const abrir=painelCamadas.hidden; painelCamadas.hidden=!abrir; btnCam.setAttribute('aria-expanded',String(abrir)); btnCam.setAttribute('aria-pressed',String(abrir)); posCamadas(); });
document.querySelectorAll('[data-modo]').forEach(b=>b.addEventListener('click',()=>{
  estado.modo=b.dataset.modo; document.querySelectorAll('[data-modo]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
  if(!olhos){ if(estado.modo==='terreo') voar([-6,17,-4],[3.5,0.5,7.5]); if(estado.modo==='superior') voar([-6,20,-3],[3.5,3,7.5]); if(estado.modo==='estrutura') voar([-11,15,-9],[3.5,5.5,7]); }
  aplicar(); }));
document.querySelectorAll('[data-camada]').forEach(b=>b.addEventListener('click',()=>{ const k=b.dataset.camada;
  if(k==='telhado') estado.telhado=(estado.telhado+2)%3; else { estado[k]=!estado[k]; b.setAttribute('aria-pressed',String(estado[k])); } aplicar(); }));
const plano=new THREE.Plane(new THREE.Vector3(0,0,1),5), corte=document.getElementById('corte'), corteVal=document.getElementById('corte-val');
function onCorte(){ pedir(true); if(olhos) return; const z=parseFloat(corte.value);
  if(z<=-4.9){ renderer.clippingPlanes=[]; corteVal.textContent='casa inteira'; return; }
  plano.constant=-z; renderer.clippingPlanes=[plano]; corteVal.textContent=z<0?'antes da fachada':`a ${z.toFixed(2).replace('.',',')} m da fachada`; }
corte.addEventListener('input',onCorte);
const VISTAS={persp:[[-13,13,-11],[3.5,2.6,7]],frente:[[3.5,4.5,-21],[3.5,3.2,5]],fundo:[[5,7,33],[3.5,3,10]],topo:[[3.5,36,7.6],[3.5,0,7.5]]};
function voar(p,t){ const p0=camera.position.clone(),t0=controls.target.clone(),P=new THREE.Vector3(...p),Tt=new THREE.Vector3(...t);
  const ini=performance.now(), dur=matchMedia('(prefers-reduced-motion: reduce)').matches?1:850;
  (function pas(agora){ const k=Math.min(1,(agora-ini)/dur), e=k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2;
    camera.position.lerpVectors(p0,P,e); controls.target.lerpVectors(t0,Tt,e); pedir(); if(k<1) requestAnimationFrame(pas); })(ini); }
document.querySelectorAll('[data-vista]').forEach(b=>b.addEventListener('click',()=>voar(...encaixar(...VISTAS[b.dataset.vista]))));

/* =============================== RENDER =============================== */
const retrato=()=>(palco.clientWidth||innerWidth)/(palco.clientHeight||innerHeight)<0.8;
const fovBase=()=>retrato()?55:42, fovOlhos=()=>retrato()?90:72;
function areaLivre(){ const h=palco.clientHeight||innerHeight, f=document.getElementById('folha').getBoundingClientRect();
  return Math.max(160, Math.min(h, f.top)); }
function encaixar(p,t){
  const w=palco.clientWidth||innerWidth, h=palco.clientHeight||innerHeight, livre=areaLivre();
  const tv=Math.tan(THREE.MathUtils.degToRad(fovBase()/2)), raio=9.5;
  const meiaH=Math.atan(tv*w/h), meiaV=Math.atan(tv*livre/h);
  const precisa=raio/Math.sin(Math.min(meiaH,meiaV));
  const P=new THREE.Vector3(...p), T=new THREE.Vector3(...t), d=P.clone().sub(T), L=d.length();
  return [T.clone().add(d.multiplyScalar(Math.max(L,precisa*0.95)/L)).toArray(), t];
}
function ajusta(){ pedir(); const w=palco.clientWidth||innerWidth, h=palco.clientHeight||innerHeight;
  renderer.setSize(w,h,false); camera.aspect=w/h; camera.fov=olhos?fovOlhos():fovBase();
  const livre=areaLivre(); camera.setViewOffset(w,h,0,(h-livre)/2,w,h); camera.updateProjectionMatrix();
  const f=document.getElementById('folha').getBoundingClientRect(); document.getElementById('passos').style.bottom=(innerHeight-f.top+10)+'px';
  if(!painelCamadas.hidden) posCamadas(); }
addEventListener('resize',ajusta);

controls.addEventListener('change',()=>pedir());
document.addEventListener('visibilitychange',()=>{ if(!document.hidden) pedir(); });
mapaPronto=true; desenharMapa(); aplicar(); atualizarAvatar(); ajusta();
{ const [p,t0]=encaixar(...VISTAS.persp); camera.position.set(...p); controls.target.set(...t0); controls.update(); }
window.__q22={G,colocar,entrarOlhos,sairOlhos,passo,desenharMapa,PAREDES,PISOS,info:()=>({malhasAntes:MALHAS_ANTES,malhasDepois:MALHAS_DEPOIS,drawCalls:renderer.info.render.calls,triangulos:renderer.info.render.triangles,pixelRatio:renderer.getPixelRatio(),movel:MOVEL})};
let primeiro=true;
(function loop(){
  requestAnimationFrame(loop);
  if(document.hidden) return;
  teclado();
  if(!olhos && controls.update()) sujo=true;
  if(!sujo) return;
  if(sombraSuja){ renderer.shadowMap.needsUpdate=true; sombraSuja=false; }
  renderer.render(scene,camera); sujo=false;
  if(primeiro){ primeiro=false; const c=document.getElementById('carregando'); if(c) c.hidden=true; }
})();
})();
