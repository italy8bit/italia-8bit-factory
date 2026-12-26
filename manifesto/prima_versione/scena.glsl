#version 300 es
// Stile "Neon Tricolore" (PROVA): forme matematiche (SDF), luci vere, ombre nette, elementi traslucidi.
// id = oggetto*100 + famiglia*10 + parte. Famiglie: 1 verde, 2 bianco, 3 rosso. Parti 8-9 = emettono luce.
precision highp float;
precision highp int;
layout(location=0) out vec4 o0;   // rgb davanti, id
layout(location=1) out vec4 o1;   // rgb dietro (visto in trasparenza), id
layout(location=2) out vec4 o2;   // rgb pavimento, distanza davanti
layout(location=3) out vec4 o3;   // distanza dietro, distanza pavimento
uniform vec2 uRes;
uniform float uT;   // tempo 0..1 (clip)
float best, bid, skipId=-1., gS=1., gO=0.; bool noEm=false,onG=false;
void add(float d,float id){ id+=gO*100.; if(abs(id-skipId)<.5) return; if(noEm&&mod(id,10.)>7.5) return; d*=gS; if(d<best){best=d;bid=id;} }
// se il raggio e' lontano dall'oggetto basta la distanza dalla sfera che lo contiene
bool far(vec3 p,vec3 c,float r){ float d=length(p-c)-r; if(d>.5){ d*=gS; if(d<best){best=d;bid=0.;} return true;} return false; }
float sph(vec3 p,float r){return length(p)-r;}
float ell(vec3 p,vec3 r){float k0=length(p/r),k1=length(p/(r*r));return k0*(k0-1.)/k1;}
float box(vec3 p,vec3 b,float r){vec3 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r;}
float cyl(vec3 p,float r,float h){vec2 d=abs(vec2(length(p.xz),p.y))-vec2(r,h);return min(max(d.x,d.y),0.)+length(max(d,0.));}
float cone(vec3 p,float r0,float r1,float h){ // base y=0, cima y=h
  float t=clamp(p.y/h,0.,1.);float d=(length(p.xz)-mix(r0,r1,t))*h/length(vec2(h,r0-r1));vec2 q=vec2(d,abs(p.y-h*.5)-h*.5);return min(max(q.x,q.y),0.)+length(max(q,0.));}
float cap(vec3 p,vec3 a,vec3 b,float r){vec3 pa=p-a,ba=b-a;return length(pa-ba*clamp(dot(pa,ba)/dot(ba,ba),0.,1.))-r;}
float tor(vec3 p,float R,float r){return length(vec2(length(p.xz)-R,p.y))-r;}
float oct(vec3 p,float r0,float r1,float h){vec2 q=abs(p.xz);float a=max(max(q.x,q.y),(q.x+q.y)*.7071);float t=clamp(p.y/h,0.,1.);
  return max((a-mix(r0,r1,t))*h/length(vec2(h,r0-r1)),abs(p.y-h*.5)-h*.5);}
float tri(vec2 p,vec2 a,vec2 b,vec2 c){vec2 e0=b-a,e1=c-b,e2=a-c,v0=p-a,v1=p-b,v2=p-c;
  vec2 q0=v0-e0*clamp(dot(v0,e0)/dot(e0,e0),0.,1.),q1=v1-e1*clamp(dot(v1,e1)/dot(e1,e1),0.,1.),q2=v2-e2*clamp(dot(v2,e2)/dot(e2,e2),0.,1.);
  float s=sign(e0.x*e2.y-e0.y*e2.x);vec2 d=min(min(vec2(dot(q0,q0),s*(v0.x*e0.y-v0.y*e0.x)),vec2(dot(q1,q1),s*(v1.x*e1.y-v1.y*e1.x))),vec2(dot(q2,q2),s*(v2.x*e2.y-v2.y*e2.x)));
  return -sqrt(d.x)*sign(d.y);}
float slab(float d,float z,float h){vec2 w=vec2(d,abs(z)-h);return min(max(w.x,w.y),0.)+length(max(w,0.));}
vec3 ry(vec3 p,float a){float c=cos(a),s=sin(a);return vec3(c*p.x-s*p.z,p.y,s*p.x+c*p.z);}
vec3 rz(vec3 p,float a){float c=cos(a),s=sin(a);return vec3(c*p.x-s*p.y,s*p.x+c*p.y,p.z);}
vec3 rx(vec3 p,float a){float c=cos(a),s=sin(a);return vec3(p.x,c*p.y-s*p.z,s*p.y+c*p.z);}
float rep(float a,float n){float k=6.28318/n;return mod(a+k*.5,k)-k*.5;}

void moka(vec3 p){ if(far(p,vec3(0,1.1,0),1.5))return;
  add(oct(p,.66,.5,.88),21.);
  add(cyl(p-vec3(0,.94,0),.5,.08),30.);
  float u=oct(p-vec3(0,1.02,0),.46,.62,.74);
  u=min(u,slab(tri(p.xy,vec2(.45,1.76),vec2(.93,1.76),vec2(.45,1.25)),p.z,.13));
  add(u,22.);
  add(oct(p-vec3(0,1.78,0),.63,.18,.24),23.);
  add(sph(p-vec3(0,2.13,0),.13),30.);
  add(min(cap(p,vec3(-.6,1.66,0),vec3(-1.02,1.62,0),.09),cap(p,vec3(-1.02,1.62,0),vec3(-.92,.95,0),.1)),31.);
}
void tazzina(vec3 p){ if(far(p,vec3(0,.5,0),1.2))return;
  add(cone(p,.5,.98,.12)-.02,21.);
  vec3 q=p-vec3(0,.16,0);
  float c=max(cone(q,.34,.66,.74)-.02,-cone(q-vec3(0,.1,0),.27,.6,.8));
  c=min(c,max(length(vec2(length((p-vec3(.66,.56,0)).xy)-.2,p.z))-.065,-(length(p.xz)-.5)));
  add(c,22.);
  add(cyl(q-vec3(0,.56,0),.54,.04),30.);
}
void gelato(vec3 p){ if(far(p,vec3(0,1.3,0),1.7))return;
  vec3 q=p-vec3(0,.1,0); float w=abs(sin(atan(q.z,q.x)*5.+q.y*7.))*.5+abs(sin(atan(q.z,q.x)*5.-q.y*7.))*.5;
  add(cone(q,.06,.5,1.15)-.025*w,21.);
  add(cyl(p-vec3(0,1.25,0),.55,.07),22.);
  add(sph(p-vec3(-.24,1.6,.08),.4),10.);
  add(sph(p-vec3(.27,1.62,-.02),.39),23.);
  add(sph(p-vec3(.02,2.1,.02),.4),30.);
}
void pizza(vec3 p){ if(far(p,vec3(0,1.1,0),1.5))return; p=rx(p-vec3(0,.08,0),.12);
  add(slab(tri(p.xy,vec2(0,.05),vec2(-.86,1.75),vec2(.86,1.75))-.05,p.z,.09),30.);
  add(cap(p,vec3(-.86,1.83,0),vec3(.86,1.83,0),.17),20.);
  add(ell(p-vec3(-.36,1.4,.12),vec3(.21,.16,.08)),21.); add(ell(p-vec3(.34,1.22,.12),vec3(.2,.17,.08)),22.);
  add(ell(p-vec3(-.05,.72,.12),vec3(.17,.17,.08)),23.);
  add(ell(rz(p-vec3(.08,1.5,.14),.5),vec3(.2,.1,.07)),10.); add(ell(rz(p-vec3(-.2,1.03,.14),-.6),vec3(.19,.09,.07)),11.);
}
void calice(vec3 p){ if(far(p,vec3(0,1.1,0),1.4))return;
  float g=max(ell(p-vec3(0,1.6,0),vec3(.62,.75,.62)),p.y-2.1);
  g=min(g,cyl(p-vec3(0,.5,0),.055,.45)); g=min(g,cone(p,.52,.06,.12)-.01);
  add(g,27.);
  add(max(ell(p-vec3(0,1.6,0),vec3(.53,.66,.53)),p.y-1.68),30.);
}
void basilico(vec3 p){ if(far(p,vec3(0,1.1,0),1.5))return;
  add(cone(p,.42,.6,.72),30.); add(cyl(p-vec3(0,.78,0),.68,.11)-.01,31.);
  add(ell(rz(p-vec3(-.52,1.18,.12),.5),vec3(.4,.2,.3)),10.); add(ell(rz(p-vec3(.52,1.2,.1),-.5),vec3(.4,.2,.3)),11.);
  add(ell(p-vec3(0,1.2,.42),vec3(.33,.22,.3)),12.); add(ell(rz(p-vec3(-.3,1.58,0),.6),vec3(.36,.2,.3)),13.);
  add(ell(rz(p-vec3(.32,1.6,.02),-.6),vec3(.36,.2,.3)),14.); add(ell(p-vec3(.02,1.92,.05),vec3(.3,.24,.28)),15.);
}
void pino(vec3 p){ if(far(p,vec3(0,1.4,0),1.8))return;
  float t=cap(p,vec3(0,0,0),vec3(.08,.8,0),.11); t=min(t,cap(p,vec3(.08,.8,0),vec3(-.4,1.6,0),.075)); t=min(t,cap(p,vec3(.08,.8,0),vec3(.5,1.65,.05),.075));
  add(t,30.);
  add(ell(p-vec3(-.55,1.75,.05),vec3(.72,.3,.6)),10.); add(ell(p-vec3(.62,1.8,.0),vec3(.68,.3,.6)),11.); add(ell(p-vec3(.03,2.05,-.05),vec3(.75,.36,.62)),12.);
}
void lampione(vec3 p){ if(far(p,vec3(0,1.5,0),1.85))return;
  float d=cone(p,.3,.14,.3); d=min(d,cyl(p-vec3(0,1.1,0),.07,.95)); d=min(d,tor(p-vec3(0,1.6,0),.09,.05)); d=min(d,cone(p-vec3(0,2.05,0),.07,.13,.12));
  add(d,10.);
  add(cone(p-vec3(0,2.19,0),.16,.32,.5),28.);
  add(min(cone(p-vec3(0,2.7,0),.42,.06,.26),sph(p-vec3(0,3.0,0),.07)),11.);
}
void colosseo(vec3 p){ if(far(p,vec3(0,.7,0),2.))return;
  vec3 q=vec3(p.x,p.y,p.z*1.2); float a=atan(q.z,q.x),r=length(q.xz);
  float H=1.62-step(-.35,a)*step(a,1.75)*.54;   // il lato "rotto", piu' basso di un piano
  float ty=mod(q.y,.54); float arc=rep(a,22.)*r;
  float sh=max(max(r-1.5,1.24-r),q.y-H); sh=max(sh,-q.y);
  float hole=max(abs(arc)-.115,abs(ty-.17)-.13); hole=min(hole,length(vec2(arc,ty-.3))-.115);
  sh=max(sh,-hole);
  float rg=min(min(abs(q.y-.5),abs(q.y-1.04)),abs(q.y-1.6))-.035; rg=max(max(rg,abs(r-1.5)-.05),q.y-H);
  add(min(sh,rg)*.8,20.);
  add(max(cyl(q-vec3(0,.35,0),1.12,.35),-cone(q-vec3(0,.12,0),.45,1.08,.62))*.8,30.);
}
void pisa(vec3 p){ if(far(p,vec3(.2,1.5,0),1.9))return;
  add(cyl(p-vec3(0,.05,0),.8,.05),10.);
  vec3 q=rz(p-vec3(0,.08,0),.085); float a=atan(q.z,q.x),r=length(q.xz);
  add(min(cyl(q-vec3(0,1.2,0),.36,1.2),cyl(q-vec3(0,2.56,0),.27,.2)),21.);
  float ty=mod(q.y,.4)-.2; float d=max(max(r-.52,.34-r),max(abs(abs(ty)-.2)-.035,q.y-2.45));
  d=min(d,max(max(length(vec2(rep(a,12.)*.46,r-.46))-.045,q.y-2.4),-q.y));
  d=min(d,cyl(q-vec3(0,2.8,0),.33,.04));
  add(d*.85,20.);
  add(cap(q,vec3(0,2.84,0),vec3(0,3.2,0),.025),22.); add(box(q-vec3(.19,3.1,0),vec3(.17,.1,.02),.01),30.);
}
void barca(vec3 p){ if(far(p,vec3(0,1.2,0),1.9))return;
  float h=max(ell(p-vec3(0,.5,0),vec3(1.25,.55,.5)),p.y-.5); add(h,30.);
  add(max(ell(p-vec3(0,.56,0),vec3(1.29,.5,.54)),abs(p.y-.55)-.055),21.);
  add(cap(p,vec3(-.05,.5,0),vec3(-.05,2.5,0),.045),20.);
  add(slab(tri(p.xy,vec2(.06,.78),vec2(.06,2.4),vec2(1.02,.78))-.02,p.z+.1*sin(p.y*1.5),.035),22.);
  add(slab(tri(p.xy,vec2(-.18,.78),vec2(-.18,2.15),vec2(-.92,.78))-.02,p.z-.08*sin(p.y*1.5),.035),10.);
}
void scooter(vec3 p){ if(far(p,vec3(0,.9,0),1.6))return;
  vec3 a=p-vec3(-.78,.32,0),b=p-vec3(.85,.32,0);
  add(min(cyl(rx(a,1.5708),.32,.1),cyl(rx(b,1.5708),.32,.1))-.01,20.);
  add(min(cyl(rx(a,1.5708),.13,.14),cyl(rx(b,1.5708),.13,.14)),10.);
  float d=ell(p-vec3(-.68,.72,0),vec3(.56,.38,.3)); d=max(d,.34-p.y); add(d,30.);
  add(box(p-vec3(.08,.36,0),vec3(.5,.06,.27),.05),31.);
  add(box(rz(p-vec3(.62,.82,0),.28),vec3(.07,.52,.32),.06),32.);
  add(max(sph((b-vec3(0,.04,0))*vec3(1,1,1.6),.42)*.7,-(b.y-.1)),33.);
  add(box(rz(p-vec3(-.55,1.14,0),.04),vec3(.44,.07,.2),.07),21.);
  float s=cap(p,vec3(.52,1.25,0),vec3(.44,1.52,0),.07); s=min(s,cap(p,vec3(.4,1.56,-.4),vec3(.4,1.56,.4),.05)); add(s,22.);
  add(ell(p-vec3(.52,1.5,0),vec3(.18,.16,.17)),34.); add(sph(p-vec3(.66,1.5,0),.12),28.);
}
void vesuvio(vec3 p){
  float r=length(p.xz),a=atan(p.z,p.x); float n=.07*sin(a*7.)*smoothstep(0.,1.2,r)+.03*sin(a*17.);
  float d=max(cone(p,3.1,.55,2.3)+n,-cone(p-vec3(0,1.9,0),.1,.5,.45)); add(d*.75,10.);
  add(cyl(p-vec3(0,2.12,0),.46,.12),38.);
  float s=max(cone(p,3.13,.58,2.3)+n-.03,abs(p.x-.32-.18*sin(p.y*4.))-.11-.05*sin(p.y*6.)); s=max(s,max(-p.z,.75-p.y)); add(s*.6,39.);
}
void faro(vec3 p){ if(far(p,vec3(0,1.7,0),2.))return;
  add(cone(p,.5,.42,.7),20.); add(cone(p-vec3(0,.7,0),.42,.35,.6),30.); add(cone(p-vec3(0,1.3,0),.35,.28,.6),21.); add(cone(p-vec3(0,1.9,0),.28,.24,.4),31.);
  add(cyl(p-vec3(0,2.34,0),.38,.05),22.); add(cyl(p-vec3(0,2.6,0),.2,.21),28.); add(cone(p-vec3(0,2.81,0),.32,.04,.3),32.);
}
#define O(n,q,s,f) gS=s;gO=n;f((q)/s);
@MAP@

float map(vec3 p){best=1e5;bid=0.;gS=1.;gO=0.;scene(p);return best;}
vec3 nrm(vec3 p){vec2 e=vec2(1,-1)*.004;return normalize(e.xyy*map(p+e.xyy)+e.yyx*map(p+e.yyx)+e.yxy*map(p+e.yxy)+e.xxx*map(p+e.xxx));}
float march(vec3 o,vec3 d,float t,float tm,int n){for(int i=0;i<200;i++){if(i>=n)break;float h=map(o+d*t);if(h<.0025)return t;t+=max(h*.85,.003);if(t>tm)break;}return -1.;}
float fam(float id){return floor(mod(id,100.)/10.);}
vec3 alb(float id){float f=fam(id);return f<1.5?vec3(.10,.80,.42):f<2.5?vec3(.86,.91,1.):vec3(1.,.15,.22);}

struct L{vec3 p;vec3 c;float r;int k;};   // k: 0 punto, 1 sole/luna (direzione), 2 luce da una finestra
const int NL=@NL@;
L ls[NL];
void luci(){ @LUCI@ }
// quanta luce arriva: 1 libera, colore scuro se passa dentro un elemento traslucido (ombra colorata e netta)
vec3 vis(vec3 o,vec3 l,float dist){noEm=true;float t=march(o,l,.02,dist,90);float id=bid;noEm=false;if(t<0.)return vec3(1);if(onG){float g=fam(id);return g<1.5?vec3(.05,.42,.13):g<2.5?vec3(.16,.16,.20):vec3(.85,.04,.10);}
  float f=fam(id);return f<1.5?vec3(.05,.19,.11):f<2.5?vec3(.13,.15,.22):vec3(.23,.07,.10);}
vec3 shade(vec3 p,vec3 n,vec3 rd,vec3 a,float id){
  bool g=id<.5;onG=g; if(mod(id,10.)>7.5)return a*1.5+.12;
  vec3 c=g?vec3(0):a*@AMB@;
  vec3 wn=normalize(vec3(.05*sin(p.x*2.3+p.z*1.1),1.,.16*sin(p.z*5.+.8*sin(p.x*1.7))));
  for(int i=0;i<NL;i++){vec3 l;float at=1.,ds=30.;
    if(ls[i].k==0){vec3 v=ls[i].p-p;ds=length(v);l=v/ds;float x=clamp(1.-ds/ls[i].r,0.,1.);at=x*x*(1.+.6/(ds*ds+.3));}
    else{l=normalize(ls[i].p);
      if(ls[i].k==2){vec3 u=normalize(cross(vec3(0,1,0),l)),w=cross(l,u);vec2 q=vec2(dot(p,u),dot(p,w))-vec2(@FIN@);vec2 b=abs(q);
        at=step(b.x,1.75)*step(b.y,1.9)*step(.09,b.x)*step(.09,abs(b.y-.0));}
      if(g){float R=ls[i].r;at*=clamp(1.35-length(p.xz-vec2(0,0))/R,0.,1.);}}
    if(at<=.001)continue;
    float nl=dot(n,l);
    if(nl>0.){vec3 s=vis(p+n*.02,l,ds-.05);c+=a*ls[i].c*nl*at*s;
      if(g&&@ACQUA@>.5)c+=ls[i].c*s*at*2.2*smoothstep(.45,.55,pow(max(dot(wn,normalize(l-rd)),0.),110.));
      if(!g){float h=max(dot(n,normalize(l-rd)),0.);c+=ls[i].c*min(at,1.)*s*smoothstep(.0,.5,pow(h,60.)-.35)*.8;}}
    else if(!g){float o=skipId;skipId=id;vec3 s=vis(p-n*.02,l,ds-.05);skipId=o;c+=a*ls[i].c*(-nl)*at*s*.45;} // luce che attraversa
  }
  if(!g)c+=a*pow(1.-max(dot(n,-rd),0.),3.)*.16;
  return c;}
void main(){
  luci();
  vec3 ro=vec3(@RO@),ta=vec3(@TA@);float fov=@FOV@;
  vec2 q=(gl_FragCoord.xy-.5*uRes)/uRes.y*2.;
  vec3 f=normalize(ta-ro),r=normalize(cross(f,vec3(0,1,0))),u=cross(r,f);vec3 rd=normalize(f+(q.x*r+q.y*u)*tan(fov*.5));
  float tg=rd.y<-.001?-ro.y/rd.y:-1.; float TM=tg>0.?tg:60.;
  o0=vec4(0);o1=vec4(0);o2=vec4(0,0,0,-1);o3=vec4(-1,tg,0,1);
  if(tg>0.){vec3 p=ro+rd*tg;o2.rgb=shade(p,vec3(0,1,0),rd,vec3(.26,.34,1.),0.);}
  skipId=-1.;float t=march(ro,rd,.5,TM,200);
  if(t>0.){float id=bid;vec3 p=ro+rd*t;vec3 n=nrm(p);o0=vec4(shade(p,n,rd,alb(id),id),id);o2.a=t;
    skipId=id;float t2=march(ro,rd,t+.01,TM,120);
    if(t2>0.){float i2=bid;vec3 p2=ro+rd*t2;vec3 n2=nrm(p2);o1=vec4(shade(p2,n2,rd,alb(i2),i2),i2);o3.x=t2;}
    skipId=-1.;}
}
