// Manifesto: disegna un fotogramma in pixel (di solito 360x640) a partire dal palco 3D.
// Passaggi: ombre -> 3 strati (davanti, dietro, dietro ancora) + riflesso -> luce -> distanze per il glow -> composizione a palette chiusa.
import { T, unisci } from './forme.js';

// ------------------------------------------------------------------ palette (7 toni per famiglia)
const hx = s => s.split(' ').map(c => [0, 2, 4].map(i => parseInt(c.slice(i, i + 2), 16)));
export const RAMPE = [
  hx('050818 0A1130 101C49 18296A 24409A 3A60CC 6A90F0'),          // 0 suolo e fondo
  hx('07301F 0B5236 0F7D4B 18AD62 3ADB86 96F8BD E4FFEE'),          // 1 verde
  hx('2B3668 46548A 6F7FB0 9AAAD0 C3CFEA E6ECFA FFFFFF'),          // 2 bianco
  hx('40091C 780D28 B4162F E62B40 FF6470 FFB5B8 FFE9E8'),          // 3 rosso
  hx('082544 0D4270 146CAE 1F9BE6 5CC6FA AEE7FF E8F8FF'),          // 4 azzurro
  hx('060A1F 0C1438 15225C 21358A 3656BE 6A90F0 B4C8FF'),          // 5 blu scuro (occhi, scarpe, dettagli)
];
export const BORDO = hx('0A1130 0B5236 44528A 780D28 0D4270 2A44A0');
const GLOW = hx('24409A 12804E 7288C4 A81C40 1E78BE 24409A'), GLOW2 = hx('18296A 0C4A44 32458A 521640 14427E 18296A');
const TINTE = hx('0A2740 0C4048 0F6A58 2A1040 541640 8C1C42 0C2C5C');   // pavimento toccato da luce colorata
const TINTE_MURO = hx('0A2740 0C4048 0F6A58 1C9A74 2A1040 541640 8C1C42 C4304E 0C2C5C 125089 1B7CC4 43AEEE');   // muri blu toccati da luce verde, rossa, azzurra (4 toni l'una)
// [PROPOSTA] pelle colorata: tre carnagioni di sette toni (chiara, mediterranea, scura). Sono chiavi come le altre: i colori veri stanno in colori.py
const PELLI = [hx('30203F 5E3D55 97646F CA8E83 E9B79F F4D0BB FBE5D7'), hx('31213E 5F3E54 98656E CB8F82 EAB89E F5D1BA FCE6D6'), hx('32223D 603F53 99666D CC9081 EBB99D F6D2B9 FDE7D5')];
// [PROPOSTA] il manto di Alex (carnagione 4): pelo blu e crema, il nero di naso, pupille e sopracciglia e il dentro della bocca, sette toni l'uno, poi il bordo del pelo e quello della crema. Vale solo per i pezzi segnati "pelle" di chi ha quella carnagione
const MANTO = [hx('0F132B 192142 25305E 34437B 485A97 6B7EBD A8B7E5'), hx('3B3241 6B5B63 998985 C3B1A3 DFCFBD EFE5D5 FBF3E5'), hx('070B17 0A0F1F 0E1429 141B35 1E2746 333F6A 8D9AC3'), hx('13070D 290B13 43111B 5D1925 73212D 8D2D37 AF4B4F'), hx('111839 594B55')];
// i colori del quadro (carnagione 5, APPROVATI da Giulio il 28/12/2026 solo per la Gioconda): dieci scale di sette toni prese dalla foto della Gioconda, poi i dieci contorni. Valgono solo per i pezzi segnati "pelle" del modello con quella carnagione (gioconda.js):
// la famiglia del pezzo (1-5) e "scuro" scelgono la scala: colli, veste | pelle, capelli | seta, terra | cielo, monti | labbra, oro. La luce si calcola come sul bianco, "luce" dice quanto e' chiaro il pezzo (.5 = normale)
const DIPINTO = [hx('1D1418 33251F 50402A 6B5B34 867443 A49258 C4B479'),
  hx('0B0718 161022 231B28 353029 4C4732 6D663C 978E54'),
  hx('3A2019 6A4526 966C38 BC9450 D8B768 EACD82 F7E6A6'),
  hx('0E0710 1C0F16 301A1C 4A281F 6B3C24 8E5B32 B98D52'),
  hx('1A0D1A 351B1E 56301F 7C4A24 A56C2E CB9745 E8C873'),
  hx('2D1A22 4C2A28 6E3C2E 8C5434 A8703F C49158 DDB882'),
  hx('4F5B41 68744F 7F8A5E 96A06C ACB47D C1C593 D8D6AE'),
  hx('1E2A2A 2E3F3B 41554D 566D60 6F8674 8DA08A AEBB9F'),
  hx('3A1818 5A2820 7C3C28 9C5636 B87348 D09463 E4B888'),
  hx('24130F 47270F 754713 A87321 D3A03C EFC96A FBEBB0')], DIPINTO_B = hx('33251F 0B0718 6A4526 0E0710 351B1E 4C2A28 68744F 2E3F3B 5A2820 47270F');
const vec = a => `vec3(${a.map(v => v.toFixed(1)).join(',')})`, arr = (n, l) => `const vec3 ${n}[${l.length}]=vec3[${l.length}](${l.map(vec).join(',')});`;

const COMUNE = `#version 300 es
precision highp float; precision highp int; precision highp sampler2D; precision highp usampler2D;
float bay4(ivec2 p){int x=p.x&3,y=p.y&3;int a=x^y;return (float(((a&1)<<3)|((y&1)<<2)|((a&2))|((y&2)>>1))+.5)/16.;}
float bay8(ivec2 p){int x=p.x&7,y=p.y&7;int a=x^y;return (float(((a&1)<<5)|((y&1)<<4)|((a&2)<<2)|((y&2)<<1)|((a&4)>>1)|((y&4)>>2))+.5)/64.;}
`;
const QUAD = `#version 300 es
void main(){vec2 v=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(v*2.-1.,0.,1.);}`;

const VERT = `#version 300 es
precision highp float; precision highp int; precision highp sampler2D;
layout(location=0) in vec3 aP; layout(location=1) in vec3 aN;
uniform sampler2D uT; uniform int uI; uniform mat4 uVP; uniform float uSp;
out vec3 vN; out vec3 vL; out vec3 vW; flat out int vI;
void main(){vec4 a=texelFetch(uT,ivec2(0,uI),0),b=texelFetch(uT,ivec2(1,uI),0),c=texelFetch(uT,ivec2(2,uI),0),p=vec4(aP,1.);
  vec3 w=vec3(dot(a,p),dot(b,p),dot(c,p)),x=vec3(a.x,b.x,c.x),y=vec3(a.y,b.y,c.y),z=vec3(a.z,b.z,c.z);
  vN=(aN.x*cross(y,z)+aN.y*cross(z,x)+aN.z*cross(x,y))*sign(dot(x,cross(y,z)));vL=aP;vW=w;vI=uI;w.y*=uSp;gl_Position=uVP*vec4(w,1.);}`;

const FRAG_G = COMUNE + `
float caso2(ivec2 p){uint h=uint(p.x*374761393+p.y*668265263);h=(h^(h>>13))*1274126177u;return float((h^(h>>16))&65535u)/65535.;}
float rumore(vec2 p){ivec2 i=ivec2(floor(p));vec2 f=fract(p);f=f*f*(3.-2.*f);return mix(mix(caso2(i),caso2(i+ivec2(1,0)),f.x),mix(caso2(i+ivec2(0,1)),caso2(i+ivec2(1,1)),f.x),f.y);}
in vec3 vN; in vec3 vL; in vec3 vW; flat in int vI;
layout(location=0) out vec4 oN; layout(location=1) out uvec4 oI;
uniform sampler2D uT,uP0; uniform usampler2D uP1,uP2; uniform int uStrato; uniform vec3 uRo; uniform float uSp,uTerra;
uniform float uRicco;
// [PROPOSTA] Alex "ricco": rumore a ciocche lungo il verso del pelo (1 testa: dal naso all'indietro; 2 corpo: in giu'; 4 ciuffi delle guance: come la testa, crema davanti e blu dietro)
float ha(ivec3 p){uint h=uint(p.x)*73856093u^uint(p.y)*19349663u^uint(p.z)*83492791u;h^=h>>13;h*=1274126177u;h^=h>>16;return float(h&65535u)/65535.;}
float rum(vec3 p){ivec3 i=ivec3(floor(p));vec3 f=fract(p);f=f*f*(3.-2.*f);float r=0.;for(int k=0;k<8;k++){ivec3 o=ivec3(k&1,(k>>1)&1,k>>2);vec3 w=mix(1.-f,f,vec3(o));r+=ha(i+o)*w.x*w.y*w.z;}return r;}
vec3 fili(vec3 p,int v){vec3 a=v==1?p-vec3(0.,-.03,.52):p;return v==2?vec3(p.x*95.,p.y*42.,p.z*95.):vec3(normalize(a+1e-5)*(v==1?58.:15.))+length(a)*(v==1?34.:5.)*vec3(.6,.5,.62);}
void main(){
  vec4 m=texelFetch(uT,ivec2(3,vI),0),q=texelFetch(uT,ivec2(4,vI),0),s=texelFetch(uT,ivec2(5,vI),0),k=texelFetch(uT,ivec2(6,vI),0);
  if(vW.y>k.x||(uTerra>.5&&vW.y<-.004)||(uSp<0.&&vW.y<.004))discard;
  uint parte=uint(m.w+.5); vec3 w=vW;w.y*=uSp; float d=length(w-uRo); ivec2 px=ivec2(gl_FragCoord.xy);
  if(uStrato>0){float d0=texelFetch(uP0,px,0).w;if(d<=d0+.003)discard;if(texelFetch(uP1,px,0).x==parte)discard;if(uStrato>1&&texelFetch(uP2,px,0).x==parte)discard;}
  vec3 n=normalize(vN);if(gl_FrontFacing!=(uSp>0.))n=-n;
  int fam=int(m.x+.5),mo=int(q.y+.5);float pa=q.z;bool alt=false;
  if(mo==1)alt=fract(vL.x/pa)<.5; else if(mo==2)alt=fract(vL.y/pa)<.5;
  else if(mo==3){vec2 c=vec2(abs(n.x)>.7?vL.z:vL.x,abs(n.y)>.7?vL.z:vL.y)/pa;c.x+=.5*mod(floor(c.y),2.);alt=length(fract(c)-.5)<.27;}
  else if(mo==4)alt=mod(floor(vL.x/pa)+floor(vL.y/pa)+floor(vL.z/pa),2.)<.5;
  else if(mo==5){float r=vL.y/pa;alt=fract(r)<.22||(fract((abs(vN.x)>abs(vN.z)?vL.z:vL.x)/pa*.8+.5*mod(floor(r),2.))<.13);}
  else if(mo==6){vec2 c=vec2(abs(n.x)>.6?vL.z:vL.x,vL.y)/pa;c.x=c.x*.55+.5*mod(floor(c.y),2.);alt=fract(c.y)<.14||fract(c.x)<.08;}
  else if(mo==7)alt=fract((abs(n.x)>.6?vL.z:vL.x)/pa)<.14;
  else if(mo==8)alt=fract(vL.x/pa)<.14||fract(vL.y/pa)<.14;
  else if(mo==9)alt=fract(atan(vL.z,vL.x)/6.28318*pa)<.5;
  else if(mo==10)alt=smoothstep(-.05,.95,dot(vL,vec3(-.72,-.22,.66))/pa)>bay8(px);      // guancia: un lato sfuma a puntini nell'altro colore
  else if(mo==11||mo==12){vec2 g=mo==11?vL.xz/pa:vec2(vL.z/pa*.16,vL.x/pa),f=fwidth(g),c=g;float r=floor(c.y);c.x+=mo==11?.5*mod(r,2.):fract(r*.618);vec2 b=fract(c);alt=max(f.x,f.y)<.34&&(b.x<max(mo==11?.028:.008,f.x)||b.y<max(mo==11?.028:.05,f.y));}      // 11 lastre di pietra, 12 assi di legno lungo z: righe sempre di un pixel, spariscono da lontano
  float pen=1.;if(mo==13||mo==14){vec2 g=vL.xy/pa,f=fwidth(g);float a=0.,k=.5,o=max(f.x,f.y);for(int i=0;i<4;i++){a+=(rumore(g)-.5)*k*clamp(1.4-o*1.6,0.,1.);g=g*2.03+7.1;k*=.6;o*=2.03;}pen=1.+a*(mo==13?1.4:.45);}
  uint f2=uint(q.w+.5);vec4 u=texelFetch(uT,ivec2(7,vI),0);bool scuro=u.y>.5;if(alt){if(f2>0u)fam=int(f2);else scuro=true;}
  float lu=m.z*pen;if(k.y>0.&&vW.y>k.x-k.y)lu=1.;                           // riga accesa dove l'oggetto si sta "stampando"
  bool ricco=uRicco>.5&&k.z>.5;float mk=k.z;if(ricco&&k.w>.5){int v=int(k.w+.5);if(v==4){v=1;if(dot(n,vec3(texelFetch(uT,ivec2(0,vI),0).z,texelFetch(uT,ivec2(1,vI),0).z,texelFetch(uT,ivec2(2,vI),0).z))<-.22)mk=1.;}vec3 e=fili(vL,v),e2=fili(vL,2);float fw=length(fwidth(e)),fw2=length(fwidth(e2)),da=v==1?smoothstep(.12,-.10,vL.z):0.,am=uRicco*(v==2?.09:.15)*(1.-smoothstep(.45,1.3,mix(fw,fw2,da)));if(am>.003){vec3 r=da<1.?vec3(rum(e),rum(e*1.9+7.),rum(e+31.)):vec3(0.);if(da>0.)r=mix(r,vec3(rum(e2),rum(e2*1.9+7.),rum(e2+31.)),da);n=normalize(n+am*(r-.5));}}
  oN=vec4(n,d);
  oI=uvec4(parte,uint(q.x+.5),uint(fam)|(s.y>.5?8u:0u)|(scuro?16u:0u)|(uint(s.z+.5)<<5)|(ricco?0u:uint(clamp(s.w,0.,1.)*15.+.5)<<8)|(uint(clamp(s.x,0.,1.)*7.+.5)<<12)|(u.z>.5?32768u:0u)|(u.w>.5||ricco?128u:0u),(ricco?uint(mk+.5):uint(clamp(m.y,0.,1.)*255.+.5))|(uint(clamp(lu,0.,1.)*255.+.5)<<8));
}`;
const FRAG_O = COMUNE + `
in vec3 vW; flat in int vI; out vec2 o; uniform vec4 uL; uniform sampler2D uT;
void main(){if(vW.y>texelFetch(uT,ivec2(6,vI),0).x)discard;o=vec2(uL.w>.5?dot(vW,uL.xyz):length(vW-uL.xyz),float(vI)+1.);}`;

const NL = 12, NV = 40;
const FRAG_L = COMUNE + `
layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; layout(location=2) out vec4 o2; layout(location=3) out vec4 o3; layout(location=4) out vec4 o4;
uniform sampler2D uN0,uN1,uN2,uNR,uOm,uT; uniform usampler2D uI0,uI1,uI2,uIR; uniform vec2 uRes; uniform vec3 uRo,uF,uR,uU; uniform float uTan,uAmb,uAcqua,uTempo,uSuolo;
uniform int uNL; uniform vec4 uLP[${NL}],uLC[${NL}],uLD[${NL}],uLE[${NL}]; uniform mat4 uSV[${NV}]; uniform vec4 uST[${NV}];
const vec3 ALB[6]=vec3[6](vec3(.26,.34,1.),vec3(.10,.80,.42),vec3(.86,.91,1.),vec3(1.,.15,.22),vec3(.12,.60,1.),vec3(.075,.115,.40));
const vec3 OP[6]=vec3[6](vec3(.05),vec3(.05,.42,.13),vec3(.16,.16,.20),vec3(.85,.04,.10),vec3(.03,.30,.46),vec3(.07,.07,.10));   // ombra colorata sul pavimento
const vec3 OE[6]=vec3[6](vec3(.05),vec3(.05,.19,.11),vec3(.13,.15,.22),vec3(.23,.07,.10),vec3(.06,.15,.24),vec3(.07,.08,.13));   // e sugli elementi
vec3 ombra(int i,vec3 p,vec3 n,float parte,bool pav,bool retro,bool viso){
  int v=int(uLE[i].z);if(v<0)return vec3(1);bool dir=uLP[i].w>.5&&uLP[i].w<2.5;float tx=uLE[i].w;vec3 d=p-uLP[i].xyz;float di=length(d);
  float off=dir?tx*1.6+.004:tx*di*1.6+.005;vec3 q=p+n*off;if(uLP[i].w<.5){vec3 e=q-uLP[i].xyz,a=abs(e);v+=a.x>=a.y&&a.x>=a.z?(e.x>0.?0:1):a.y>=a.z?(e.y>0.?2:3):(e.z>0.?4:5);}   // la faccia si sceglie dal punto spostato: niente fessure
  vec4 c=uSV[v]*vec4(q,1.);if(c.w<=0.)return vec3(1);vec2 u=c.xy/c.w*.5+.5;if(u.x<=0.||u.y<=0.||u.x>=1.||u.y>=1.)return vec3(1);
  ivec2 pb=ivec2(gl_FragCoord.xy);vec2 w=pav?vec2(0):vec2(bay8(pb),bay8(pb.yx+ivec2(3,5)))-.5;                              // sugli elementi il bordo dell'ombra sfuma a puntini: niente denti di sega
  vec2 s=texelFetch(uOm,ivec2(uST[v].xy+clamp(u*uST[v].zw+w*2.4,vec2(0),uST[v].zw-1.)),0).xy;if(s.y<.5)return vec3(1);
  float z=dir?dot(q,-normalize(uLP[i].xyz)):length(q-uLP[i].xyz);if(s.x>z-(dir?tx*1.2+.004:tx*di*1.2+.006)-(viso?.42:0.))return vec3(1);   // il viso ignora l'ombra dei suoi capelli
  vec4 m=texelFetch(uT,ivec2(3,int(s.y-.5)),0);if(retro&&abs(m.w-parte)<.5)return vec3(1);int f=int(m.x+.5);return pav?OP[f]:OE[f];}
vec3 luce(vec3 p,vec3 n,vec3 rd,int fam,float parte,bool scuro,float lu,float lucido,bool pav,bool viso){
  vec3 a=ALB[fam];if(scuro)a*=.52;vec3 acceso=a*1.5+.12;if(lu>=.99)return acceso;
  vec3 c=pav?vec3(0):a*uAmb;vec3 wn=n;if(pav&&uAcqua>.5)wn=normalize(vec3(.05*sin(p.x*2.3+p.z*1.1+uTempo),1.,.16*sin(p.z*5.+.8*sin(p.x*1.7+uTempo)-uTempo*2.)));
  for(int i=0;i<uNL;i++){float k=uLP[i].w;vec3 l;float at=1.;
    if(k<.5||k>2.5){vec3 v=uLP[i].xyz-p;float ds=length(v);l=v/ds;float x=clamp(1.-ds/uLC[i].w,0.,1.);at=x*x*(1.+.6/(ds*ds+.3));if(k>2.5){float co=dot(-l,uLD[i].xyz);at*=smoothstep(uLD[i].w,uLE[i].x,co);}}
    else{l=normalize(uLP[i].xyz);if(k>1.5){vec3 u=normalize(cross(vec3(0,1,0),l)),w=cross(l,u);vec2 q=vec2(dot(p-uLD[i].xyz,u),dot(p-uLD[i].xyz,w)),b=abs(q);at=step(b.x,uLE[i].x)*step(b.y,uLE[i].x*1.1)*step(.05*uLE[i].x,b.x)*step(.05*uLE[i].x,b.y);}
      if(pav&&uLC[i].w>0.)at*=clamp(1.35-length(p.xz-uLD[i].xz)/uLC[i].w,0.,1.);}
    if(at<=.002)continue;float nl=dot(n,l);
    if(nl>0.){vec3 s=ombra(i,p,n,parte,pav,false,viso);c+=a*uLC[i].rgb*nl*at*s;vec3 h=normalize(l-rd);
      if(!pav)c+=uLC[i].rgb*min(at,1.)*s*smoothstep(0.,.5,pow(max(dot(n,h),0.),60.)-.35)*.8*lucido;
      else if(uAcqua>.5)c+=uLC[i].rgb*s*at*2.2*smoothstep(.45,.55,pow(max(dot(wn,h),0.),110.));}
    else if(!pav){vec3 q=uLC[i].rgb*at;q*=min(1.,1.35/max(max(q.r,q.g),max(q.b,1e-4)));c+=a*q*(-nl)*ombra(i,p,-n,parte,false,true,viso)*.45;}}   // luce che attraversa: mai cosi' forte da cancellare il lato in ombra
  if(!pav)c+=a*pow(1.-max(dot(n,-rd),0.),3.)*.16;
  return mix(c,acceso,lu);}
bool dip(uvec4 q){return (q.z&128u)>0u&&(q.y>>13)==5u;}
uniform float uRicco;
// Alex "ricco": luce morbida (gira attorno alle forme), ombre sfumate senza puntini. Colore neutro: la tinta la mette colori.py
const vec2 GIRO[8]=vec2[8](vec2(-.33,-.72),vec2(.72,-.33),vec2(.33,.72),vec2(-.72,.33),vec2(-1.3,-.3),vec2(.3,-1.3),vec2(1.3,.3),vec2(-.3,1.3));
uniform float uVi;
float ombraR(int i,vec3 p,vec3 n,bool viso){int v=int(uLE[i].z);if(v<0)return 1.;bool dir=uLP[i].w>.5&&uLP[i].w<2.5;float tx=uLE[i].w;float di=length(p-uLP[i].xyz);float off=dir?tx*2.+.006:tx*di*2.+.006;vec3 q=p+n*off;if(uLP[i].w<.5){vec3 e=q-uLP[i].xyz,a=abs(e);v+=a.x>=a.y&&a.x>=a.z?(e.x>0.?0:1):a.y>=a.z?(e.y>0.?2:3):(e.z>0.?4:5);}
  vec4 c=uSV[v]*vec4(q,1.);if(c.w<=0.)return 1.;vec2 u=c.xy/c.w*.5+.5;if(u.x<=0.||u.y<=0.||u.x>=1.||u.y>=1.)return 1.;float z=dir?dot(q,-normalize(uLP[i].xyz)):length(q-uLP[i].xyz),b=(dir?tx*2.5+.010:tx*di*2.5+.010)+(viso?uVi:0.),r=(dir?.016/tx:.016/(tx*di)),s=0.;
  for(int k=0;k<8;k++){vec2 m=texelFetch(uOm,ivec2(uST[v].xy+clamp(u*uST[v].zw+GIRO[k]*r,vec2(0),uST[v].zw-1.)),0).xy;s+=m.y<.5||m.x>z-b?1.:0.;}return mix(.16,1.,s/8.);}
vec3 luceR(vec3 p,vec3 n,vec3 rd,bool scuro,float lu,float lucido,bool viso){float a=scuro?.40:.62;vec3 c=vec3(a*uAmb)*(.80+.35*n.y);
  for(int i=0;i<uNL;i++){float k=uLP[i].w;vec3 l;float at=1.;if(k<.5||k>2.5){vec3 v=uLP[i].xyz-p;float ds=length(v);l=v/ds;float x=clamp(1.-ds/uLC[i].w,0.,1.);at=x*x*(1.+.6/(ds*ds+.3));if(k>2.5)at*=smoothstep(uLD[i].w,uLE[i].x,dot(-l,uLD[i].xyz));}else l=normalize(uLP[i].xyz);
    if(at<=.002)continue;float nl=dot(n,l),w=clamp((nl+.38)/1.38,0.,1.);w*=w;if(w<=0.)continue;float s=ombraR(i,p,n,viso);c+=a*uLC[i].rgb*at*w*mix(1.,s,smoothstep(-.3,.25,nl));vec3 h=normalize(l-rd);c+=uLC[i].rgb*min(at,1.)*s*pow(max(dot(n,h),0.),42.)*.55*lucido;}
  c+=a*pow(1.-max(dot(n,-rd),0.),3.)*(.30+.35*max(n.y,0.));return mix(c,vec3(.62*1.55),lu);}
vec4 strato(sampler2D N,usampler2D I,ivec2 px,vec3 rd,bool sp){vec4 g=texelFetch(N,px,0);uvec4 q=texelFetch(I,px,0);if(q.x==0u)return vec4(0,0,0,0);
  vec3 p=uRo+rd*g.w,n=g.xyz,v=rd;if(sp){p.y=-p.y;v.y=-v.y;}int f=int(q.z&7u);bool pav=f==0;
  if(dip(q)){float lu=float(q.w>>8)/255.;vec3 c=luce(p,n,v,2,float(q.x),false,0.,float((q.z>>12)&7u)/7.,false,(q.z&32768u)>0u);return vec4(1.45*c/(1.+.4*max(c.r,max(c.g,c.b)))*(lu>0.?lu*2.:1.),1.);}
  vec3 c=luce(p,n,v,f,float(q.x),(q.z&16u)>0u,float(q.w>>8)/255.,float((q.z>>12)&7u)/7.,pav,(q.z&32768u)>0u);return vec4(c,1.);}
void main(){ivec2 px=ivec2(gl_FragCoord.xy);vec2 q=(gl_FragCoord.xy-.5*uRes)/uRes.y*2.;vec3 rd=normalize(uF+(q.x*uR+q.y*uU)*uTan);
  {uvec4 a=texelFetch(uI0,px,0);if(uRicco>.5&&(a.y>>13)==4u&&(a.z&128u)>0u){vec4 g=texelFetch(uN0,px,0);o0=vec4(luceR(uRo+rd*g.w,g.xyz,rd,(a.z&16u)>0u,float(a.w>>8)/255.,float((a.z>>12)&7u)/7.,(a.z&32768u)>0u),1.);}else o0=strato(uN0,uI0,px,rd,false);}o1=strato(uN1,uI1,px,rd,false);o2=strato(uN2,uI2,px,rd,false);o4=strato(uNR,uIR,px,rd,true);
  o3=vec4(0);if(uSuolo>.5&&rd.y<-.001){float t=-uRo.y/rd.y;float d0=texelFetch(uN0,px,0).w;vec3 p=uRo+rd*t;o3=vec4(luce(p,vec3(0,1,0),rd,0,-1.,false,0.,0.,true,false),t);}}`;

const RG = 16, RE = 30;   // raggio massimo del glow normale e di quello delle luci
const FRAG_D = COMUNE + `
layout(location=0) out vec4 oa; layout(location=1) out vec4 ob; uniform usampler2D uI0; uniform sampler2D uA,uB; uniform int uV;
void main(){ivec2 p=ivec2(gl_FragCoord.xy),z=textureSize(uI0,0);vec4 a=vec4(1),b=vec4(1);
  if(uV==0){for(int i=-${RE};i<=${RE};i++){int x=p.x+i;if(x<0||x>=z.x)continue;uvec4 q=texelFetch(uI0,ivec2(x,p.y),0);int f=int(q.z&7u);if(q.x==0u||f<1||f>4||((q.z&128u)>0u&&(q.y>>13)==5u))continue;float g=float((q.z>>8)&15u)/15.;if(g<=0.)continue;
      float d=abs(float(i))/64.;if(abs(i)<=${RG})a[f-1]=min(a[f-1],d+(1.-g)*.12);if((q.w>>8)>120u)b[f-1]=min(b[f-1],d);}}
  else{for(int i=-${RE};i<=${RE};i++){int y=p.y+i;if(y<0||y>=z.y)continue;float d=float(i)/64.;vec4 e=texelFetch(uB,ivec2(p.x,y),0);b=min(b,mix(sqrt(e*e+d*d),vec4(1),step(.99,e)));if(abs(i)<=${RG}){vec4 c=texelFetch(uA,ivec2(p.x,y),0);a=min(a,mix(sqrt(c*c+d*d),vec4(1),step(.99,c)));}}}
  oa=a;ob=b;}`;

const FRAG_C = COMUNE + `
out vec4 o; uniform sampler2D uL0,uL1,uL2,uLS,uLR,uN0,uN1,uN2,uNR,uA,uB,uFa; uniform usampler2D uI0,uI1,uI2,uIR;
uniform float uGlow,uGlowR,uRifl,uAcqua,uTempo,uNebDa,uNebA,uPasso,uPelle,uVetri; uniform vec2 uRes; uniform vec3 uRo,uF,uR,uU,uOriz; uniform float uTan; uniform int uGiorno; uniform vec2 uCS[9];   // uGiorno = quante fasce ha il cielo di giorno (0 = notte); uCS = altezza, tono
${arr('PAL', RAMPE.flat())} ${arr('PEL', PELLI.flat())} ${arr('MAN', MANTO.flat())} ${arr('DIP', DIPINTO.flat())} ${arr('DIB', DIPINTO_B)} ${arr('BOR', BORDO)} ${arr('GL', GLOW)} ${arr('GF', GLOW2)} ${arr('TIN', TINTE)} ${arr('TMU', TINTE_MURO)}
const vec3 TINTA[6]=vec3[6](vec3(1),vec3(.16,.95,.52),vec3(.80,.87,1.),vec3(1.,.20,.27),vec3(.20,.72,1.),vec3(.25,.35,.9));
const vec3 W=vec3(.35,.5,.3);
vec3 tono(vec3 c){return 255.*pow(1.-exp(-max(c,0.)*1.5),vec3(.8));}
// cielo di giorno: fasce di toni della tavolozza, dall'orizzonte in su; b < 0 = sfumato (serve dietro ai vetri), altrimenti a puntini
vec3 cieloG(float y,float b){int i=0;while(i<uGiorno-2&&y>uCS[i+1].x)i++;float u=clamp((y-uCS[i].x)/(uCS[i+1].x-uCS[i].x),0.,1.);vec3 a=PAL[int(uCS[i].y+.5)],c=PAL[int(uCS[i+1].y+.5)];return b<0.?mix(a,c,u):(u>b?c:a);}
vec3 b0,b1;float e0,e1;void prova(vec3 c,vec3 p){float e=dot((c-p)*(c-p),W);if(e<e0){e1=e0;b1=b0;e0=e;b0=p;}else if(e<e1){e1=e;b1=p;}}
void inizio(){e0=e1=1e12;b0=b1=vec3(0);}
void rampa(vec3 c,int f,int da,int a){for(int i=da;i<=a;i++)prova(c,PAL[f*7+i]);}
vec3 scegli(vec3 c,ivec2 p){vec3 e=b1-b0;float t=dot((c-b0)*e,W)/max(dot(e*e,W),1e-6);t=(clamp(t,0.,.5)-.5)*2.4+.5;return t>bay4(p)?b1:b0;}
// pelle: 0 = bianca come nei film gia' fatti; fra 0 e 1 = solo ombre calde; 1, 2, 3 = la carnagione di tutti (chi ha la sua, opzione "carnagione" del volto, la tiene).
// pelle calda: le ombre della pelle bianca usano i toni piu' chiari del rosso al posto dei grigi (solo se stato.pelle > 0)
vec3 pelle(vec3 c,ivec2 p,uint chi){if(uPelle>.99){int k=int(chi>>13);k=k==0?int(uPelle+.5)-1:k-1;for(int i=0;i<7;i++)if(all(lessThan(abs(c-PAL[14+i]),vec3(.5))))return PEL[clamp(k,0,2)*7+i];return c;}for(int i=0;i<5;i++)if(all(lessThan(abs(c-PAL[14+i]),vec3(.5))))return i==4?PAL[27]:i==3?(bay4(p)<uPelle?PAL[26]:PAL[27]):i==2?PAL[26]:PAL[25];return c;}
// f = famiglia del pezzo, fam = famiglia dopo le luci colorate: se una luce forte ha gia' cambiato colore al pezzo resta quel colore
bool alex(uvec4 q){return (q.z&128u)>0u&&(q.y>>13)==4u;}
uniform float uRicco; bool ricco(uvec4 q){return uRicco>.5&&alex(q);}
// quanto un punto e' infossato rispetto a cio' che ha attorno (sotto il mento, fra le dita): dalle sole distanze gia' calcolate
float conca(ivec2 p,float z,vec3 n){float k=uRes.y/(z*uTan*2.),s=0.;for(int i=0;i<12;i++){float a=float(i)*2.399+.4,r=(.020+.075*float(i)/12.)*k;ivec2 q=clamp(p+ivec2(round(r*vec2(cos(a),sin(a)))),ivec2(0),ivec2(uRes)-1);float d=z-texelFetch(uN0,q,0).w;s+=smoothstep(.008,.05,d)*(1.-smoothstep(.16,.42,d));}float g=0.;for(int i=0;i<24;i++){float a=float(i)*2.399+1.1,r=(.05+.15*float(i)/24.)*k;ivec2 q=clamp(p+ivec2(round(r*vec2(cos(a),sin(a)))),ivec2(0),ivec2(uRes)-1);float d=z-texelFetch(uN0,q,0).w;g+=smoothstep(.02,.24,d)*(1.-smoothstep(.40,.85,d));}return s/12.+.85*g/24.;}
vec4 riccoC(ivec2 p,uvec4 q,float z){vec3 l=texelFetch(uL0,p,0).rgb,n=texelFetch(uN0,p,0).xyz;float g=dot(l,vec3(.32,.46,.22)),t=pow(1.-exp(-g*1.25),.85),ca=(l.r-l.b)/(l.r+l.b+1e-4);if((q.w>>8)<40u)t*=1.-.55*conca(p,z,n);return vec4(float(q.w&255u)/255.,clamp(t,0.,1.),clamp(.5+ca*.5,0.,1.),128./255.);}
vec3 manto(vec3 c,int f,int fam){if(f!=fam)return c;for(int i=0;i<7;i++)if(all(lessThan(abs(c-PAL[f*7+i]),vec3(.5))))return MAN[(f==4?0:f==2?7:f==5?14:21)+i];return c;}
bool dip(uvec4 q){return (q.z&128u)>0u&&(q.y>>13)==5u;}
int scala(uvec4 q){return (int(q.z&7u)-1)*2+((q.z&16u)>0u?1:0);}
vec3 dipinto(vec3 c,int k){for(int i=0;i<7;i++)if(all(lessThan(abs(c-PAL[14+i]),vec3(.5))))return DIP[k*7+i];return c;}
float neb(float d){return uNebA>uNebDa?smoothstep(uNebDa,uNebA,d):0.;}
// uno strato sopra cio' che sta dietro; fam torna la famiglia di colore del risultato
vec3 sopra(vec3 dietro,inout int fam,vec4 lit,uvec4 q){bool dp=dip(q);int f=dp?2:int(q.z&7u);float lu=dp?0.:float(q.w>>8)/255.;float a=uPasso<1.5||ricco(q)?1.:mix(float(q.w&255u)/255.,.97,smoothstep(.5,1.,lu));   // fino a meta' luce resta trasparente (vetro luminoso)
  vec3 c=uPasso<3.5?PAL[f*7+(f==2?5:3)]:tono(lit.rgb);
  if((q.z&8u)>0u&&uPasso>1.5){bool pieno=fam>0;vec3 r=dietro*(pieno?.80:.9)+max(c-30.,0.)*(pieno?.24:.34);if(!pieno)fam=8+f;return r;}
  float l=dot(dietro,vec3(.3,.5,.2));vec3 t=f==2?vec3(l)*TINTA[2]*1.2:(l*.55+dietro*.45)*TINTA[f]*1.1;c=c*a+t*(1.-a)*1.15;
  // il bianco prende il colore della luce: il passaggio e' a puntini, cosi' sembra luce e non una macchia
  fam=f;if(f==2&&uPasso>3.5&&!dp){vec3 r=lit.rgb+1e-6;float b=bay8(ivec2(gl_FragCoord.xy))+(alex(q)?.75:0.),kv=r.g/(2.4*max(r.r,r.b)),kr=r.r/(2.4*max(r.g,r.b)),ka=min(r.b/(2.2*r.r),r.g/(1.5*r.r));if(smoothstep(.70,1.35,kv)>b)fam=1;else if(smoothstep(.70,1.35,kr)>b)fam=3;else if(smoothstep(.70,1.35,ka)>b)fam=4;}
  else if(f==5&&uPasso>3.5&&(q.z&32784u)==0u){vec3 r=lit.rgb/vec3(.075,.115,.40)+1e-6;float b=bay8(ivec2(gl_FragCoord.xy)),kv=r.g/(1.9*max(r.r,r.b)),kr=r.r/(1.9*max(r.g,r.b)),ka=min(r.b/(1.9*r.r),r.g/(1.4*r.r));if(smoothstep(.70,1.35,kv)>b)fam=16;else if(smoothstep(.85,1.40,kr)>b)fam=17;else if(smoothstep(.70,1.35,ka)>b)fam=18;}   // e i muri blu si tingono
  if(f==0)fam=0;return c;}
vec3 linea(vec3 c,usampler2D I,sampler2D N,ivec2 p,uint id0,bool primo){uvec4 q=texelFetch(I,p,0);float z=texelFetch(N,p,0).w;ivec2 D[4]=ivec2[4](ivec2(1,0),ivec2(-1,0),ivec2(0,1),ivec2(0,-1));
  for(int i=0;i<4;i++){ivec2 k=p+D[i];uvec4 n=texelFetch(I,k,0);if(n.x==0u||n.x==q.x||(n.z&7u)==0u)continue;if(texelFetch(uI0,k,0).x!=id0)continue;if(texelFetch(N,k,0).w<z-.02)return BOR[int(n.z&7u)]*.8;}return c;}
void main(){ivec2 p=ivec2(gl_FragCoord.xy),R=ivec2(uRes);vec2 qv=(gl_FragCoord.xy-.5*uRes)/uRes.y*2.;vec3 rd=normalize(uF+(qv.x*uR+qv.y*uU)*uTan);
  uvec4 i0=texelFetch(uI0,p,0),i1=texelFetch(uI1,p,0),i2=texelFetch(uI2,p,0);vec4 S=texelFetch(uLS,p,0),fa=texelFetch(uFa,p,0);
  float z0=i0.x>0u?texelFetch(uN0,p,0).w:1e6;bool cielo=i0.x==0u&&S.w<=0.;
  // fondo: blu notte + chiarore all'orizzonte + pavimento illuminato
  vec3 base=PAL[1]+uOriz*exp(-abs(rd.y)*9.)*(S.w>0.?exp(-60./max(S.w,1.)):1.),lucp=S.rgb;if(uGiorno>0)base=cieloG(rd.y,-1.);vec3 fondo=base;bool tinto=false;
  if(uPasso>3.5&&S.w>0.){float n=neb(S.w);fondo=mix(base+tono(S.rgb*.30)*vec3(.62,.62,.74),base,n);float rap=lucp.r/max(lucp.g,1e-6);tinto=(rap>1.1||rap<.5)&&max(lucp.r,max(lucp.g,lucp.b))>1e-4;}
  int fr=0;                                                                        // riflesso sul pavimento lucido o sull'acqua
  if(uRifl>0.&&uPasso>3.5&&S.w>0.){ivec2 k=p;if(uAcqua>.5){vec3 w=uRo+rd*S.w;float am=clamp(26./S.w,.6,3.2);k.x+=int(round(am*sin(w.z*4.2+uTempo*2.+1.7*sin(w.x*.8+uTempo))));k.y+=int(round(am*.5*sin(w.z*7.-uTempo*3.)));}
    k=clamp(k,ivec2(0),R-1);uvec4 r=texelFetch(uIR,k,0);if(r.x>0u&&(r.z&7u)>0u){float d=texelFetch(uNR,k,0).w;float h=-(uRo.y+rd.y*d);float fz=uRifl*exp(-max(h,0.)*.55)*mix(1.,.45,clamp(-rd.y,0.,1.));if(uAcqua>.5)fz*=1.25;
      fr=int(r.z&7u);vec3 c=tono(texelFetch(uLR,k,0).rgb);fondo=mix(fondo,fondo*.45+c*.62,clamp(fz,0.,1.)*(1.-neb(d)));if(fz<.05)fr=0;}}
  vec3 em=vec3(0);vec4 db=texelFetch(uB,p,0)*64.;for(int f=0;f<4;f++)if(db[f]<${RE}.)em+=GL[f+1]*pow(1.-db[f]/${RE + 1}.,2.)*.55;em*=uPasso>4.5?1.:0.;   // le luci schiariscono cio' che hanno vicino
  int fam=0;vec3 c=fondo;
  if(i2.x>0u&&uPasso>1.5){float d=texelFetch(uN2,p,0).w;c=mix(sopra(c,fam,texelFetch(uL2,p,0),i2),base,neb(d));if(uPasso>2.5)c=linea(c,uI2,uN2,p,i0.x,false);}
  bool vp=uVetri>0.&&uPelle>0.&&uPasso>3.5&&i0.x>0u&&(i0.z&8u)>0u&&i1.x>0u&&(i1.z&128u)>0u&&(i1.z&7u)==2u&&(i1.z&8u)==0u&&!alex(i1)&&!dip(i1);      // la pelle dietro a un vetro resta pelle (solo nei luoghi nuovi: stato.vetri)
  if(i1.x>0u&&uPasso>1.5){float d=texelFetch(uN1,p,0).w;c=mix(sopra(c,fam,texelFetch(uL1,p,0),i1),base,neb(d));vec3 c1=c;if(uPasso>2.5)c=linea(c,uI1,uN1,p,i0.x,false);vp=vp&&fam==2&&c1==c;}
  vec3 dv=c;if(i0.x>0u){float n=neb(z0);c=mix(sopra(c,fam,texelFetch(uL0,p,0),i0),base,n);c+=em*.8*(1.-float(i0.w>>8)/255.)+fa.rgb*90.;inizio();if(fam>=16){rampa(c,5,0,1);for(int i=0;i<4;i++)prova(c,TMU[(fam-16)*4+i]);}else if(fam>=8){rampa(c,0,0,6);rampa(c,fam-8,0,6);if(uGiorno>0)rampa(c,4,2,6);}else if(fam==0){rampa(c,0,0,6);if(tinto||fa.w>0.)for(int i=0;i<7;i++)prova(c,TIN[i]);}else{rampa(c,fam,0,6);if(n>.04){if(uGiorno>0){rampa(c,4,3,6);rampa(c,2,4,6);}else rampa(c,0,1,3);}}c=scegli(c,p);if(vp){c=dv;inizio();rampa(c,2,0,6);c=pelle(scegli(c,p),p,i1.y);}if(dip(i0))c=dipinto(c,scala(i0));else if(alex(i0))c=manto(c,int(i0.z&7u),fam);else if(uPelle>0.&&fam==2&&(i0.z&128u)>0u)c=pelle(c,p,i0.y);}
  else if(uGiorno>0&&S.w<=0.)c=cieloG(rd.y,bay8(p));
  else{c=fondo+fa.rgb*110.;inizio();rampa(c,0,0,6);if(fr>0){rampa(c,fr,0,4);}if(tinto||fa.w>.5||dot(uOriz,uOriz)>0.)for(int i=0;i<7;i++)prova(c,TIN[i]);c=scegli(c,p);}
  // contorni: 1 px tra le parti, 2 px attorno a ogni elemento (1 px se l'elemento e' lontano)
  int bo=-1,bd=-1;bool bm=false;float zb=z0;bool ri0=ricco(i0),rib=false;uint rm=0u;float dz=0.;
  if(uPasso>2.5){ivec2 D[4]=ivec2[4](ivec2(1,0),ivec2(-1,0),ivec2(0,1),ivec2(0,-1));
    for(int i=0;i<4;i++){ivec2 k=p+D[i];if(k.x<0||k.y<0||k.x>=R.x||k.y>=R.y)continue;uvec4 n=texelFetch(uI0,k,0);if(n.x==0u||i0.x==0u||n.y!=i0.y||n.x==i0.x||(n.z&7u)==0u)continue;if(texelFetch(uN0,k,0).w<z0){bo=int(n.z&7u);bm=alex(n);bd=dip(n)?scala(n):-1;rib=ricco(n);rm=n.w&255u;dz=max(dz,z0-texelFetch(uN0,k,0).w);}}
    for(int y=-2;y<=2;y++)for(int x=-2;x<=2;x++){int r=x*x+y*y;if(r==0||r>5)continue;ivec2 k=p+ivec2(x,y);if(k.x<0||k.y<0||k.x>=R.x||k.y>=R.y)continue;uvec4 n=texelFetch(uI0,k,0);if(n.x==0u||(n.z&7u)==0u||n.y==0u||(i0.x>0u&&n.y==i0.y))continue;
      int bp=int((n.z>>5)&3u);if(bp==0||((bp==1||ricco(n))&&r>1))continue;float z=texelFetch(uN0,k,0).w;if(z<zb-.02){zb=z;bo=int(n.z&7u);bm=alex(n);bd=dip(n)?scala(n):-1;rib=ricco(n);rm=n.w&255u;if(rib&&!ri0)dz=9.;}}}
  if(uRicco>.5&&(ri0||rib)&&(bo<0||rib)&&uPasso>4.5){if(bo<0||(ri0&&dz<9.)){vec4 e=riccoC(p,i0,z0);if(bo>=0)e.g*=1.-.45*smoothstep(.004,.05,dz);o=e;}else o=vec4(float(rm)/255.,.055,.5,128./255.);return;}
  if(bo>=0){vec3 b=bd>=0?DIB[bd]:bm&&(bo==4||bo==2)?MAN[bo==4?28:29]:BOR[bo];float n=neb(zb);if(n>.04){b=mix(b,base,n);inizio();if(uGiorno>0)rampa(b,4,1,6);else rampa(b,0,1,4);rampa(b,bo,0,1);b=scegli(b,p);}c=b;}
  else if(uPasso>4.5&&(i0.x==0u||(i0.z&7u)==0u)){vec4 da=texelFetch(uA,p,0)*64.;int O[4]=int[4](2,1,4,3);float b=bay8(p);
    for(int j=0;j<4;j++){int f=O[j];float d=da[f-1]-1.5;if(d<uGlowR){float i=uGlow*pow(clamp(1.-d/(uGlowR+1.),0.,1.),1.35);if(i>b)c=uGiorno>0?PAL[f*7+5]:GF[f];if(i-.38>b*.75)c=uGiorno>0?PAL[f*7+6]:GL[f];}}
    for(int j=0;j<4;j++){int f=O[j];float d=db[f-1]-1.5;float RR=uGlowR*2.;if(d<RR){float i=1.05*min(uGlow/.62,1.)*pow(clamp(1.-d/(RR+1.),0.,1.),1.35);if(i>b)c=uGiorno>0?PAL[f*7+5]:GF[f];if(i-.38>b*.75)c=uGiorno>0?PAL[f*7+6]:GL[f];}}}
  o=vec4(c/255.,cielo&&bo<0?0.:1.);}`;
const FRAG_F = COMUNE + `
in vec3 vN; in vec3 vL; in vec3 vW; flat in int vI; out vec4 o; uniform sampler2D uT,uN0; uniform vec3 uRo;
void main(){float d=length(vW-uRo);float z=texelFetch(uN0,ivec2(gl_FragCoord.xy),0).w;if(d>z)discard;vec4 m=texelFetch(uT,ivec2(3,vI),0),k=texelFetch(uT,ivec2(7,vI),0);
  vec3 v=normalize(vW-uRo);float e=pow(abs(dot(normalize(vN),v)),1.6);float l=clamp(1.-abs(vL.y)/k.x,0.,1.);int f=int(m.x+.5);
  vec3 a=f==1?vec3(.10,.80,.42):f==3?vec3(1.,.12,.2):f==4?vec3(.12,.6,1.):vec3(.55,.68,1.);float i=e*l*l*m.z*min(1.,(z-d)*3.);o=vec4(a*i,f==2?0.:step(.01,i));}`;

// ------------------------------------------------------------------ disegnatore
export class Disegno {
  /** base = un disegnatore gia' pronto di un'altra misura: si usano i suoi shader, che sono la parte lenta. */
  constructor(w, h, base = null) {
    this.w = w; this.h = h; const gl = this.gl = base ? base.gl : document.createElement('canvas').getContext('webgl2', { antialias: false });
    if (!gl || !gl.getExtension('EXT_color_buffer_float')) throw new Error('WebGL2 con texture float non disponibile'); gl.getExtension('EXT_float_blend');
    const prog = (v, f) => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(x)); gl.attachShader(p, x); } gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); const u = {}; const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(p, i), nome = a.name.replace('[0]', ''); u[nome] = gl.getUniformLocation(p, a.name); } return { p, u }; };
    if (base) for (const k of ['pG', 'pO', 'pF', 'pL', 'pD', 'pC']) this[k] = base[k]; else { this.pG = prog(VERT, FRAG_G); this.pO = prog(VERT, FRAG_O); this.pF = prog(VERT, FRAG_F); this.pL = prog(QUAD, FRAG_L); this.pD = prog(QUAD, FRAG_D); this.pC = prog(QUAD, FRAG_C); }
    const tex = this.tex = (f, W = w, H = h) => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, f, W, H); for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, gl.NEAREST); for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE); return t; };
    const fbo = this.fbo = (ts, prof, W = w, H = h) => { const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); ts.forEach((t, i) => gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0 + i, gl.TEXTURE_2D, t, 0)); gl.drawBuffers(ts.map((_, i) => gl.COLOR_ATTACHMENT0 + i)); if (prof) { const r = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, r); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT32F, W, H); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, r); } const s = gl.checkFramebufferStatus(gl.FRAMEBUFFER); if (s !== gl.FRAMEBUFFER_COMPLETE) throw new Error('fbo ' + s); return { f, ts }; };
    this.G = [0, 1, 2, 3].map(() => fbo([tex(gl.RGBA32F), tex(gl.RGBA16UI)], true)); this.L = fbo([0, 1, 2, 3, 4].map(() => tex(gl.RGBA32F))); this.DH = fbo([tex(gl.RGBA8), tex(gl.RGBA8)]); this.DV = fbo([tex(gl.RGBA8), tex(gl.RGBA8)]); this.FA = fbo([tex(gl.RGBA16F)]); this.U = fbo([tex(gl.RGBA8)]);
    this.vuoto = gl.createVertexArray(); this.buf = new Uint8Array(w * h * 4);
  }
  /** Prende i modelli del palco e li trasforma in un unico blocco di triangoli. */
  carica(modelli) {
    const gl = this.gl, M = this.M = []; let parte = 0; const P = [], N = []; let conta = 0;
    let vv = 0; const visita = (m, ogg, est) => {
      const gr = new Map(), parti = new Map(); m.mesh = [];
      for (const q of m.pezzi) { const k = [q.su, q.parte, q.fam, q.alfa, q.vetro, q.luce, q.motivo, q.passo, q.fam2, q.lucido, q.ombra, q.scuro, q.viso, q.solo || '', q.mat || '', q.verso || '', q.vivo ? 'v' + (vv++) : ''].join('|'); (gr.get(k) || gr.set(k, []).get(k)).push(q); }
      for (const [, l] of gr) { const q = l[0], g = unisci(l.map(x => x.g)); if (!parti.has(q.parte)) parti.set(q.parte, ++parte); const n = g.attributes.position.count; g.computeBoundingSphere();
        const r = { nodo: m.nodi[q.su], da: conta, n, c: g.boundingSphere.center.clone(), r: g.boundingSphere.radius, fam: q.fam, alfa: q.alfa, vetro: q.vetro, luce: q.luce, motivo: q.motivo, passo: q.passo, fam2: q.fam2, scuro: q.scuro, viso: q.viso, pelle: !!q.pelle, mat: q.mat || 0, verso: q.verso || 0, lucido: q.lucido, ombra: q.ombra && !q.vetro, parte: parti.get(q.parte), nomeParte: q.parte, nome: q.solo || q.parte, ogg: q.fam === 0 ? 0 : ogg, est, fascio: q.parte === 'fascio', lung: g.boundingSphere.radius * 2, vivo: q.vivo };
        if (r.fascio) { g.computeBoundingBox(); r.lung = Math.max(Math.abs(g.boundingBox.min.y), Math.abs(g.boundingBox.max.y)); r.ombra = false; }
        P.push(g.attributes.position.array); N.push(g.attributes.normal.array); conta += n; M.push(r); m.mesh.push(r); }
      for (const f of m.figli) visita(f, f.separato ? ++this.nOgg : ogg, f.separato ? f : est);
    };
    this.nOgg = 0; for (const m of modelli) visita(m, ++this.nOgg + 8192 * (m.carnagione || 0), m);      // nei bit alti: la carnagione di chi ne ha una sua (1, 2, 3)
    const uno = l => { const a = new Float32Array(conta * 3); let k = 0; for (const x of l) { a.set(x, k); k += x.length; } return a; };
    if (this.vao) { gl.deleteVertexArray(this.vao); this.vb.forEach(b => gl.deleteBuffer(b)); gl.deleteTexture(this.tT); }
    this.vao = gl.createVertexArray(); gl.bindVertexArray(this.vao); this.vb = [uno(P), uno(N)].map((a, i) => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, a, gl.STATIC_DRAW); gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 3, gl.FLOAT, false, 0, 0); return b; });
    if (M.length > 8000) throw new Error('troppi pezzi: ' + M.length); this.tT = this.tex(gl.RGBA32F, 8, Math.max(1, M.length)); this.D = new Float32Array(M.length * 32); this.triangoli = conta / 3; return this;
  }
  /** Pezzi "vivi" (bandiere, tende, onde): la geometria si ricalcola a ogni fotogramma, stesso numero di vertici. */
  _vivi(t) { const gl = this.gl; for (const m of this.M) { if (!m.vivo) continue; const g = m.vivo(t); if (g.attributes.position.count !== m.n) throw new Error('pezzo vivo ' + m.nome + ': vertici diversi'); g.computeBoundingSphere(); m.c.copy(g.boundingSphere.center); m.r = g.boundingSphere.radius; ['position', 'normal'].forEach((k, i) => { gl.bindBuffer(gl.ARRAY_BUFFER, this.vb[i]); gl.bufferSubData(gl.ARRAY_BUFFER, m.da * 12, g.attributes[k].array); }); } }
  _dati() {
    const D = this.D, v = new T.Vector3(); this.M.forEach((m, i) => { const e = m.nodo.matrixWorld.elements, o = i * 32, E = m.est; let vis = true; for (let n = m.nodo; n; n = n.parent) if (!n.visible) { vis = false; break; }
      m.vis = vis && !(m.nascosto); if (!m.vis) return; const s = Math.max(Math.hypot(e[0], e[1], e[2]), Math.hypot(e[4], e[5], e[6]), Math.hypot(e[8], e[9], e[10])); if (s < 1e-4) { m.vis = false; return; }
      v.copy(m.c).applyMatrix4(m.nodo.matrixWorld); m.x = v.x; m.y = v.y; m.z = v.z; m.R = m.r * s;
      D.set([e[0], e[4], e[8], e[12], e[1], e[5], e[9], e[13], e[2], e[6], e[10], e[14], m.fam, m.alfa ?? [1, .62, .74, .64, .62, .92][m.fam], m.luce, m.parte, m.ogg, m.motivo, m.passo, m.fam2, m.lucido, m.vetro ? 1 : 0, E.bordo ?? 2, m.glow ?? E.glow ?? 1, E.taglio ?? 1e6, E.riga ?? 0, m.mat, m.verso, m.lung, m.scuro ? 1 : 0, m.viso ? 1 : 0, m.pelle ? 1 : 0], o); });
    const gl = this.gl; gl.bindTexture(gl.TEXTURE_2D, this.tT); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 8, this.M.length, gl.RGBA, gl.FLOAT, D);
  }
  _lega(p, l) { const gl = this.gl; l.forEach(([n, t], i) => { if (p.u[n] === undefined) return; gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); gl.uniform1i(p.u[n], i); }); }
  _tutti(p, vp, filtro, sp = 1) {
    const gl = this.gl, fr = new T.Frustum(), m = vp.clone(); fr.setFromProjectionMatrix(m); const s = new T.Sphere(); gl.uniformMatrix4fv(p.u.uVP, false, vp.elements); gl.uniform1f(p.u.uSp, sp);
    this.M.forEach((q, i) => { if (!q.vis || !filtro(q)) return; s.center.set(q.x, q.y * sp, q.z); s.radius = q.R; if (!fr.intersectsSphere(s)) return; gl.uniform1i(p.u.uI, i); gl.drawArrays(gl.TRIANGLES, q.da, q.n); this.chiamate++; });
  }
  /** stato: {camera:{pos,guarda,fov,rullio}, luci:[], amb, glow, glowR, riflesso, acqua, tempo, nebbia:[da,a], orizzonte:[r,g,b], cielo:[[altezza, famiglia, tono], ...] (di giorno, da 2 a 9 fasce), suolo, passo, pelle (0 = ombre grigie; da .01 a 1 = ombre calde sulla pelle)} */
  fotogramma(S) {
    const gl = this.gl, w = this.w, h = this.h; this.chiamate = 0; this._vivi(S.tempo || 0); this._dati(); const C = S.camera, ro = new T.Vector3(...C.pos), ta = new T.Vector3(...C.guarda), f = ta.clone().sub(ro).normalize(), su = Math.abs(f.y) > .999 ? new T.Vector3(0, 0, -1) : new T.Vector3(0, 1, 0);
    let r = f.clone().cross(su).normalize(), u = r.clone().cross(f); if (C.rullio) { const c = Math.cos(C.rullio), s = Math.sin(C.rullio), r2 = r.clone().multiplyScalar(c).addScaledVector(u, s); u = u.clone().multiplyScalar(c).addScaledVector(r, -s); r = r2; }
    const tan = Math.tan(C.fov * Math.PI / 360), vista = new T.Matrix4().set(r.x, r.y, r.z, -r.dot(ro), u.x, u.y, u.z, -u.dot(ro), -f.x, -f.y, -f.z, f.dot(ro), 0, 0, 0, 1), near = Math.min(.08, .02 + 0 * tan) + .03, far = 500, a = w / h;
    const pro = new T.Matrix4().set(1 / (tan * a), 0, 0, 0, 0, 1 / tan, 0, 0, 0, 0, -(far + near) / (far - near), -2 * far * near / (far - near), 0, 0, -1, 0), VP = this.VP = pro.clone().multiply(vista); this.vista = { ro, f, r, u, tan };
    gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LESS); gl.bindVertexArray(this.vao);
    const pr = this.profilo; let tp = performance.now(); const segna = n => { if (!pr) return; gl.bindFramebuffer(gl.FRAMEBUFFER, this.U.f); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4)); const x = performance.now(); pr[n] = (pr[n] || 0) + x - tp; tp = x; };
    // --- ombre
    const L = S.luci.slice(0, NL), LP = new Float32Array(NL * 4), LC = new Float32Array(NL * 4), LD = new Float32Array(NL * 4), LE = new Float32Array(NL * 4), SV = new Float32Array(NV * 16), ST = new Float32Array(NV * 4), viste = [];
    L.forEach((l, i) => { const tipo = { punto: 0, sole: 1, finestra: 2, faro: 3 }[l.tipo || 'punto']; LP.set([...l.pos, tipo], i * 4); LC.set([...l.col, l.suolo === false ? 1e-3 : l.raggio || 0], i * 4); LE.set([0, 0, -1, 0], i * 4); const omb = l.ombra ?? true;
      if (tipo === 1 || tipo === 2) { const d = new T.Vector3(...l.pos).normalize().negate(), c = new T.Vector3(...(l.centro || [0, 0, 0])), A = l.ampiezza || 7, lato = l.mappa || 2048; LD.set([c.x, c.y, c.z, 0], i * 4); LE[i * 4] = l.finestra || 1.75;
        if (omb) { const up = Math.abs(d.y) > .99 ? new T.Vector3(1, 0, 0) : new T.Vector3(0, 1, 0), z = d.clone().negate(), x = up.cross(z).normalize(), y = z.clone().cross(x), D = 60, e = c.clone().addScaledVector(d, -D / 2);
          const m = new T.Matrix4().set(1 / A, 0, 0, 0, 0, 1 / A, 0, 0, 0, 0, -2 / D, -1, 0, 0, 0, 1).multiply(new T.Matrix4().set(x.x, x.y, x.z, -x.dot(e), y.x, y.y, y.z, -y.dot(e), z.x, z.y, z.z, -z.dot(e), 0, 0, 0, 1)); LE[i * 4 + 2] = viste.length; LE[i * 4 + 3] = 2 * A / lato; viste.push({ m, lato, l: [d.x, d.y, d.z, 1] }); } }
      else if (tipo === 3) { const d = new T.Vector3(...(l.verso || [0, -1, 0])); if (l.guarda) d.set(...l.guarda).sub(new T.Vector3(...l.pos)); d.normalize(); const co = Math.cos((l.apertura || 25) * Math.PI / 180); LD.set([d.x, d.y, d.z, co], i * 4); LE[i * 4] = co + (1 - co) * (l.sfuma ?? .12);
        if (omb) { LE[i * 4 + 2] = viste.length; const F = Math.min(160, (l.apertura || 25) * 2 + 4), lato = l.mappa || 1024, t = Math.tan(F * Math.PI / 360); LE[i * 4 + 3] = 2 * t / lato; viste.push({ m: persp(t, .03, l.raggio + .5).multiply(guarda(l.pos, d)), lato, l: [...l.pos, 0] }); } }
      else if (omb) { const lato = l.mappa || 768; LE[i * 4 + 2] = viste.length; LE[i * 4 + 3] = 2 / lato; for (const d of [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]) viste.push({ m: persp(1.004, .03, l.raggio + .5).multiply(guarda(l.pos, new T.Vector3(...d))), lato, l: [...l.pos, 0] }); } });
    if (viste.length > NV) throw new Error('troppe ombre: ' + viste.length);
    { let W = 4096, x = 0, y = 0, riga = 0; for (const v of [...viste].sort((a, b) => b.lato - a.lato)) { if (x + v.lato > W) { x = 0; y += riga; riga = 0; } v.x = x; v.y = y; x += v.lato; riga = Math.max(riga, v.lato); } const H = Math.max(64, y + riga);
      if (!this.O || this.O.H < H) { if (this.O) { gl.deleteTexture(this.O.ts[0]); gl.deleteFramebuffer(this.O.f); } this.O = this.fbo([this.tex(gl.RG32F, W, H)], true, W, H); this.O.H = H; }
      gl.bindFramebuffer(gl.FRAMEBUFFER, this.O.f); gl.useProgram(this.pO.p); this._lega(this.pO, [['uT', this.tT]]); gl.enable(gl.SCISSOR_TEST);
      viste.forEach((v, i) => { gl.viewport(v.x, v.y, v.lato, v.lato); gl.scissor(v.x, v.y, v.lato, v.lato); gl.clearBufferfv(gl.COLOR, 0, [0, 0, 0, 0]); gl.clearBufferfv(gl.DEPTH, 0, [1]); gl.uniform4fv(this.pO.u.uL, v.l); this._tutti(this.pO, v.m, q => q.ombra && q.luce < .5); SV.set(v.m.elements, i * 16); ST.set([v.x, v.y, v.lato, v.lato], i * 4); }); gl.disable(gl.SCISSOR_TEST); }
    segna('ombre');
    // --- strati
    gl.viewport(0, 0, w, h); gl.useProgram(this.pG.p); gl.uniform3f(this.pG.u.uRo, ro.x, ro.y, ro.z); gl.uniform1f(this.pG.u.uTerra, S.suolo === false ? 0 : 1); gl.uniform1f(this.pG.u.uRicco, S.ricco || 0); const G = this.G;
    for (let k = 0; k < 4; k++) { gl.bindFramebuffer(gl.FRAMEBUFFER, G[k].f); gl.clearBufferfv(gl.COLOR, 0, [0, 0, 0, 1e6]); gl.clearBufferuiv(gl.COLOR, 1, [0, 0, 0, 0]); gl.clearBufferfv(gl.DEPTH, 0, [1]); if (k === 3 && !(S.riflesso > 0)) break;
      gl.uniform1i(this.pG.u.uStrato, k < 3 ? k : 0); this._lega(this.pG, [['uT', this.tT], ['uP0', G[k > 0 && k < 3 ? k - 1 : 3].ts[0]], ['uP1', G[k > 0 && k < 3 ? k - 1 : 3].ts[1]], ['uP2', G[k === 2 ? 0 : 3].ts[1]]].map(x => k === 3 && x[0] !== 'uT' ? [x[0], G[0].ts[x[0] === 'uP0' ? 0 : 1]] : x)); this._tutti(this.pG, VP, q => !q.fascio, k === 3 ? -1 : 1); }
    segna('strati');
    // --- fasci di luce visibili
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.FA.f); gl.clearBufferfv(gl.COLOR, 0, [0, 0, 0, 0]);
    if (this.M.some(q => q.fascio && q.vis)) { gl.useProgram(this.pF.p); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.disable(gl.DEPTH_TEST); gl.uniform3f(this.pF.u.uRo, ro.x, ro.y, ro.z); this._lega(this.pF, [['uT', this.tT], ['uN0', G[0].ts[0]]]); this._tutti(this.pF, VP, q => q.fascio); gl.disable(gl.BLEND); }
    gl.disable(gl.DEPTH_TEST); gl.bindVertexArray(this.vuoto);
    const cam = p => { gl.uniform3f(p.u.uRo, ro.x, ro.y, ro.z); gl.uniform3f(p.u.uF, f.x, f.y, f.z); gl.uniform3f(p.u.uR, r.x, r.y, r.z); gl.uniform3f(p.u.uU, u.x, u.y, u.z); gl.uniform1f(p.u.uTan, tan); gl.uniform2f(p.u.uRes, w, h); gl.uniform1f(p.u.uAcqua, S.acqua ? 1 : 0); gl.uniform1f(p.u.uTempo, S.tempo || 0); };
    const quad = (fb, p) => { gl.bindFramebuffer(gl.FRAMEBUFFER, fb.f); gl.drawArrays(gl.TRIANGLES, 0, 3); };
    { const p = this.pL; gl.useProgram(p.p); cam(p); gl.uniform1f(p.u.uAmb, S.amb ?? .16); gl.uniform1f(p.u.uRicco, S.ricco || 0); gl.uniform1f(p.u.uVi, S.vi ?? .04); gl.uniform1f(p.u.uSuolo, S.suolo === false ? 0 : 1); gl.uniform1i(p.u.uNL, L.length); gl.uniform4fv(p.u.uLP, LP); gl.uniform4fv(p.u.uLC, LC); gl.uniform4fv(p.u.uLD, LD); gl.uniform4fv(p.u.uLE, LE); gl.uniformMatrix4fv(p.u.uSV, false, SV); gl.uniform4fv(p.u.uST, ST);
      this._lega(p, [['uN0', G[0].ts[0]], ['uN1', G[1].ts[0]], ['uN2', G[2].ts[0]], ['uNR', G[3].ts[0]], ['uI0', G[0].ts[1]], ['uI1', G[1].ts[1]], ['uI2', G[2].ts[1]], ['uIR', G[3].ts[1]], ['uOm', this.O.ts[0]], ['uT', this.tT]]); quad(this.L, p); segna('luce'); }
    { const p = this.pD; gl.useProgram(p.p); gl.uniform1i(p.u.uV, 0); this._lega(p, [['uI0', G[0].ts[1]], ['uA', this.DV.ts[0]], ['uB', this.DV.ts[1]]]); quad(this.DH, p); gl.uniform1i(p.u.uV, 1); this._lega(p, [['uI0', G[0].ts[1]], ['uA', this.DH.ts[0]], ['uB', this.DH.ts[1]]]); quad(this.DV, p); segna('distanze'); }
    { const p = this.pC; gl.useProgram(p.p); cam(p); gl.uniform1f(p.u.uGlow, S.glow ?? .62); gl.uniform1f(p.u.uGlowR, S.glowR ?? 13); gl.uniform1f(p.u.uRifl, S.riflesso || 0); gl.uniform1f(p.u.uNebDa, S.nebbia ? S.nebbia[0] : 0); gl.uniform1f(p.u.uNebA, S.nebbia ? S.nebbia[1] : 0); gl.uniform1f(p.u.uPasso, S.passo || 5); gl.uniform1f(p.u.uPelle, S.pelle || 0); gl.uniform1f(p.u.uVetri, S.vetri || 0); gl.uniform1f(p.u.uRicco, S.ricco || 0); gl.uniform3fv(p.u.uOriz, S.orizzonte || [0, 0, 0]); { const c = S.cielo || []; gl.uniform1i(p.u.uGiorno, c.length); if (c.length) gl.uniform2fv(p.u.uCS, new Float32Array(c.flatMap(([y, fam, tono]) => [y, fam * 7 + tono]))); }
      this._lega(p, [['uL0', this.L.ts[0]], ['uL1', this.L.ts[1]], ['uL2', this.L.ts[2]], ['uLS', this.L.ts[3]], ['uLR', this.L.ts[4]], ['uN0', G[0].ts[0]], ['uN1', G[1].ts[0]], ['uN2', G[2].ts[0]], ['uNR', G[3].ts[0]], ['uA', this.DV.ts[0]], ['uB', this.DV.ts[1]], ['uFa', this.FA.ts[0]], ['uI0', G[0].ts[1]], ['uI1', G[1].ts[1]], ['uI2', G[2].ts[1]], ['uIR', G[3].ts[1]]]); quad(this.U, p); segna('composizione'); }
    gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, this.buf); const e = gl.getError(); if (e) throw new Error('errore gl ' + e);
    const out = new Uint8Array(w * h * 4); for (let y = 0; y < h; y++) out.set(this.buf.subarray((h - 1 - y) * w * 4, (h - y) * w * 4), y * w * 4);
    if (S.stelle) this._stelle(out, S.stelle); return out;
  }
  /** Stelle: sempre 1 pixel (qualcuna 2), ancorate al cielo: girano con la camera senza tremare. */
  _stelle(b, l) { for (const s of l) { const p = this.proietta(s.d, true); if (!p) continue; const x = Math.round(p[0]), y = Math.round(p[1]); if (x < 1 || y < 1 || x >= this.w - 1 || y >= this.h - 1) continue; const i = (y * this.w + x) * 4; let ok = true; for (const [a, c] of [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]]) if (b[i + (a + c * this.w) * 4 + 3]) ok = false; if (!ok) continue; const c = RAMPE[2][s.t]; b[i] = c[0]; b[i + 1] = c[1]; b[i + 2] = c[2]; } }
  /** Punto 3D (o direzione) -> pixel [x, y, distanza]; null se dietro la camera. */
  proietta(q, dir = false) { const V = this.vista, d = new T.Vector3(...q); if (!dir) d.sub(V.ro); const z = d.dot(V.f); if (z <= .01) return null; const k = this.h / 2 / V.tan; return [this.w / 2 + d.dot(V.r) / z * k, this.h / 2 - d.dot(V.u) / z * k, z]; }
}
const persp = (t, n, f) => new T.Matrix4().set(1 / t, 0, 0, 0, 0, 1 / t, 0, 0, 0, 0, -(f + n) / (f - n), -2 * f * n / (f - n), 0, 0, -1, 0);
function guarda(pos, d) { const z = d.clone().normalize().negate(), up = Math.abs(z.y) > .99 ? new T.Vector3(0, 0, 1) : new T.Vector3(0, 1, 0), x = up.cross(z).normalize(), y = z.clone().cross(x), e = new T.Vector3(...pos); return new T.Matrix4().set(x.x, x.y, x.z, -x.dot(e), y.x, y.y, y.z, -y.dot(e), z.x, z.y, z.z, -z.dot(e), 0, 0, 0, 1); }
