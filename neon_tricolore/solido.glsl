#version 300 es
// Neon Tricolore "solido" (PROVA): stesse forme di scena.glsl, senza pixel art. Segue i raggi di luce (path tracing).
precision highp float; precision highp int;
layout(location=0) out vec4 o0;   // luce (somma dei campioni)
layout(location=1) out vec4 o1;   // normale, id
layout(location=2) out vec4 o2;   // colore di base, distanza
uniform vec2 uRes; uniform int uS;
float best,bid,skipId=-1.,onlyId=-1.,gS=1.,gO=0.; bool noEm=false,gThin=false,gRaw=false;
const float RND=@RND@;   // spigoli appena smussati: prendono la luce
void add(float d,float id){id+=gO*100.;if(abs(id-skipId)<.5)return;if(onlyId>=0.&&abs(id-onlyId)>.5)return;if(noEm&&mod(id,10.)>7.5)return;
  d=d*gS-(gThin?0.:RND);if(gThin&&!gRaw)d=abs(d);if(d<best){best=d;bid=id;}}
bool far(vec3 p,vec3 c,float r){float d=length(p-c)-r;if(d>.12){d*=gS;if(d<best){best=d;bid=0.;}return true;}return false;}
@FORME@
int kind(float id){int i=int(id+.5);@MATERIALI@ return 0;}
float map(vec3 p){best=1e5;bid=0.;gS=1.;gO=0.;scene(p);return best;}
vec3 nrm(vec3 p){vec2 e=vec2(1,-1)*.0012;map(p);float s=onlyId;onlyId=bid;gRaw=true;vec3 n=normalize(e.xyy*map(p+e.xyy)+e.yyx*map(p+e.yyx)+e.yxy*map(p+e.yxy)+e.xxx*map(p+e.xxx));gRaw=false;onlyId=s;return n;}
float march(vec3 o,vec3 d,float t,float tm){for(int i=0;i<170;i++){float h=map(o+d*t);if(h<.0009)return t;t+=max(h*.9,.0012);if(t>tm)break;}return -1.;}
// --- caso e rumore
uint sd; float R(){sd=sd*747796405u+2891336453u;uint w=((sd>>((sd>>28)+4u))^sd)*277803737u;return float((w>>22)^w)/4294967296.;}
float h3(vec3 p){uvec3 q=uvec3(ivec3(p)+ivec3(4096));uint n=q.x*1597334677u^q.y*3812015801u^q.z*2798796415u;n=(n^(n>>15))*2246822519u;return float(n^(n>>13))/4294967296.;}
float ns(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){return .5*ns(p)+.27*ns(p*2.1+7.)+.15*ns(p*4.3+3.)+.08*ns(p*8.7);}
vec3 gauss(){float a=6.28318*R(),z=1.-2.*R(),r=sqrt(max(0.,1.-z*z));return vec3(r*cos(a),r*sin(a),z);}
// --- materiali. 1 alluminio 2 porcellana 3 lacca 4 terracotta 5 travertino 6 marmo 7 foglia 8 gelato 9 cialda 10 tela
//     11 vetro sottile 12 vetro pieno 13 liquido 14 ghisa 15 gomma 16 crosta 17 pomodoro 18 mozzarella 19 chioma 20 corteccia 99 pavimento
float rilievo(int k,vec3 p){
  if(k==1)return .0005*ns(vec3(atan(p.z,p.x)*3.,p.y*150.,1.))+.00025*ns(vec3(atan(p.z,p.x)*5.,p.y*420.,5.));
  if(k==3)return .0005*ns(p*22.);
  if(k==4)return .010*fbm(p*16.)+.0045*ns(p*75.);
  if(k==5){float b=fbm(vec3(p.x*3.,p.y*17.,p.z*3.));return -.030*smoothstep(.56,.70,b)+.006*fbm(p*32.);}
  if(k==6)return .0006*ns(p*18.);
  if(k==7)return -.010*smoothstep(.05,.0,abs(fbm(p*4.)-.48))+.004*fbm(p*22.);
  if(k==8)return .035*fbm(vec3(p.x*7.,p.y*13.,p.z*7.))+.008*ns(p*42.);
  if(k==9){float a=atan(p.z,p.x)*8.;float g=min(abs(fract((a+p.y*13.)/3.14159)-.5),abs(fract((a-p.y*13.)/3.14159)-.5));return -.024*smoothstep(.13,.0,g)+.004*fbm(p*40.);}
  if(k==10)return .0022*(sin(p.x*175.)*sin(p.y*175.))+.010*fbm(p*4.);
  if(k==14)return .008*fbm(p*24.);
  if(k==15)return .003*ns(p*70.);
  if(k==16)return .042*fbm(p*8.)+.010*ns(p*48.);
  if(k==17)return .022*fbm(p*15.);
  if(k==18)return .018*fbm(p*9.);
  if(k==19)return .075*fbm(p*8.)+.03*ns(p*25.);
  if(k==20)return .03*fbm(vec3(p.x*20.,p.y*5.,p.z*20.));
  if(k==99)return .0030*fbm(p*13.)+.0009*ns(p*95.);
  return 0.;}
vec3 bump(int k,vec3 p,vec3 n){if(k==0||k==2||k>10&&k<14||k==21)return n;float e=k==1?.0015:.004,h=rilievo(k,p);
  vec3 g=(vec3(rilievo(k,p+vec3(e,0,0)),rilievo(k,p+vec3(0,e,0)),rilievo(k,p+vec3(0,0,e)))-h)/e;return normalize(n-(g-n*dot(g,n)));}
vec3 famc(float id){float f=floor(mod(id,100.)/10.);return f<1.5?vec3(.018,.40,.125):f<2.5?vec3(.80,.83,.88):vec3(.70,.014,.030);}
vec3 base(int k,vec3 p,float id){vec3 c=famc(id);
  if(k==1)return vec3(.80,.83,.88)*(.94+.10*ns(vec3(atan(p.z,p.x)*3.,p.y*60.,2.)));
  if(k==4)return c*(.55+.75*fbm(p*9.))+vec3(.10,.02,.02)*ns(p*60.);
  if(k==5){float b=fbm(vec3(p.x*3.,p.y*17.,p.z*3.));return c*(.93-.48*smoothstep(.54,.70,b)-.22*fbm(p*5.));}
  if(k==6){float v=abs(fbm(p*2.6+1.3*fbm(p*4.))-.5);return mix(vec3(.16,.20,.36),c,smoothstep(.0,.055,v)*.75+.25);}
  if(k==7)return c*(.60+.7*fbm(p*6.))*(1.+.9*smoothstep(.035,.0,abs(fbm(p*4.)-.48)));
  if(k==8)return c*(.86+.28*ns(p*11.));
  if(k==9)return c*(.80+.25*fbm(p*9.));
  if(k==16)return mix(c,vec3(.42,.36,.42),.75*smoothstep(.47,.68,fbm(p*4.5)));
  if(k==17)return c*(.55+.8*fbm(p*8.));
  if(k==19)return c*(.35+1.05*fbm(p*8.));
  if(k==20)return c*(.35+1.*fbm(vec3(p.x*20.,p.y*5.,p.z*20.)));
  if(k==99)return vec3(.010,.020,.105)*(.62+.76*fbm(p*5.));
  return c;}
float ruv(int k){return k==1?.17:k==2?.015:k==3?.02:k==6?.05:k==7?.22:k==8?.30:k==14?.16:k==15?.42:k==17?.16:k==18?.14:k==99?.10:.55;}
float coat(int k){return k==4||k==5||k==9||k==10||k==16||k==19||k==20?.012:k==99?.05:.045;}
float trasl(int k){return k==7?.55:k==10?.6:k==8?.22:k==18?.2:k==19?.25:0.;}
// --- luci: due pannelli da studio (chiave e controluce) + luce puntiforme facoltativa
const vec3 K=normalize(vec3(@CHIAVE@)),B=normalize(vec3(@RETRO@));
const vec3 KC=vec3(@KC@),BC=vec3(@BC@);const vec4 PL=vec4(@PL@);const vec3 PC=vec3(@PC@);const float POOL=@POOL@;
float panno(vec3 d,vec3 c,vec2 s){vec3 u=normalize(cross(vec3(0,1,0),c)),v=cross(c,u);float z=dot(d,c);if(z<=0.)return 0.;vec2 q=abs(vec2(dot(d,u),dot(d,v))/z)-s;return smoothstep(.05,-.03,max(q.x,q.y));}
vec3 env(vec3 d,bool sp){vec3 c=mix(vec3(.020,.035,.12),vec3(.07,.10,.24),smoothstep(-.3,1.,d.y));if(!sp)return c*1.1;
  c+=vec3(1.,1.,1.04)*5.5*panno(d,K,vec2(.34,.46));c+=vec3(.75,.85,1.1)*4.*panno(d,B,vec2(.13,.75));
  c+=vec3(.7,.8,1.1)*1.5*panno(d,normalize(vec3(-1.,.35,-.35)),vec2(.10,.8));return c+vec3(.5,.6,.9)*.55*panno(d,vec3(.0,.96,.28),vec2(.9,.25));}
vec3 ombra(vec3 o,vec3 l,float dm){vec3 T=vec3(1);noEm=true;float s=skipId,t=.004;
  for(int i=0;i<7;i++){float h=march(o,l,t,dm);if(h<0.)break;int k=kind(bid);
    if(k==11){T*=.90;t=h+.006;for(int q=0;q<30;q++){if(map(o+l*t)>.0025)break;t+=.006;}}
    else if(k==12||k==13||k==21){T*=k==13?vec3(.55,.02,.04):sqrt(famc(bid))*.85;skipId=bid;t=h;}
    else{T=vec3(0);break;}}
  noEm=false;skipId=s;return T;}
float pool(vec3 p){return smoothstep(POOL,POOL*.25,length(p.xz*vec2(@PX@,1.)));}
vec3 diretta(vec3 p,vec3 n,vec3 ng,float tr){vec3 c=vec3(0);
  for(int i=0;i<3;i++){vec3 l,e;float dm=12.;
    if(i==0){l=normalize(K+gauss()*.045*sqrt(R()));e=KC*(.25+.75*pool(p));}else if(i==1){l=normalize(B+gauss()*.06);e=BC*pool(p);}
    else{if(PL.w<=0.)break;vec3 v=PL.xyz+gauss()*.07-p;dm=length(v);l=v/dm;e=PC/(dm*dm+.05)*smoothstep(PL.w,PL.w*.3,dm);}
    float nl=dot(n,l),w=nl>0.?nl*(1.-tr*.5):-nl*tr;if(nl>0.&&dot(ng,l)<=0.)continue;if(w<=.002||max(e.r,max(e.g,e.b))<.003)continue;
    c+=e*w*ombra(p+ng*(nl>0.?.004:-.03),l,dm);}
  return c;}
vec3 cosd(vec3 n){return normalize(n+gauss()*.999);}
vec3 lobo(vec3 r,float a){return normalize(r+gauss()*a*sqrt(-log(max(R(),1e-4)))*.75);}
vec3 BG(){vec2 q=(gl_FragCoord.xy/uRes-.5)*2.;return vec3(.0024,.0044,.0235);}
vec3 trace(vec3 o,vec3 d,out vec4 g1,out vec4 g2){
  vec3 T=vec3(1),L=vec3(0);bool sp=true,cam=true;g1=vec4(0);g2=vec4(0,0,0,60);float t0=@T0@;skipId=-1.;
  for(int b=0;b<12;b++){
    float tg=d.y<-.0005?-o.y/d.y:-1.;if(tg<t0)tg=-1.;float tm=tg>0.?min(tg,90.):90.;
    float t=march(o,d,t0,tm);t0=.003;
    if(t<0.&&tg<0.){L+=T*(cam?BG():env(d,sp));break;}
    bool gr=t<0.;float id=gr?0.:bid;if(gr)t=tg;vec3 p=o+d*t;int k=gr?99:kind(id);
    float sf=gr?smoothstep(POOL*.55,POOL*1.02,length(p.xz*vec2(@PX@,1.))):0.;
    if(gr&&R()<sf){L+=T*BG();break;}
    if(!gr&&mod(id,10.)>7.5){if(b==0){g1.w=id;g2=vec4(1,1,1,t);}if(sp)L+=T*famc(id)*mix(@EMI@,@EMI@*.35,pow(1.-abs(dot(d,nrm(p))),2.));break;}
    vec3 ng=gr?vec3(0,1,0):nrm(p);if(dot(ng,d)>0.)ng=-ng;
    vec3 n=bump(k,p,ng);if(dot(n,d)>-.02)n=normalize(n-d*(dot(n,d)+.04));vec3 c=base(k,p,id);
    if(b==0){g1=vec4(n,id);g2=vec4(c,t);}
    float cs=clamp(-dot(n,d),0.,1.),F=.04+.96*pow(1.-cs,5.);
    if(k==11){float P=clamp(F*1.6,cam?.35:.06,.9);if(R()<P){T*=F*1.6/P;d=reflect(d,n);o=p+ng*.004;cam=false;}else{T*=vec3(.95,.965,.985)*(1.-F*.6)/(1.-P);o=p+d*.006;for(int q=0;q<30;q++){if(map(o)>.0025)break;o+=d*.006;}if(max(T.r,T.b)<.02)break;}sp=true;continue;}
    if(k==12||k==13||k==21){sp=true;cam=false;float P=b<2?max(F,.35):F;if(R()<P){T*=F/P;d=reflect(d,n);o=p+ng*.004;continue;}T*=(1.-F)/(1.-P);
      vec3 ab=k==13?vec3(1.1,9.,7.5):vec3(1.7)*(1.-pow(famc(id)/max(famc(id).r,famc(id).g),vec3(.45)))*(k==21?13.:1.5)+.05;float io=k==13?1.34:1.5;
      d=refract(d,n,1./io);o=p-ng*.006;
      for(int j=0;j<5;j++){onlyId=id;float s=.0;for(int q=0;q<90;q++){float h=-map(o+d*s);if(h<.0012&&s>.004)break;s+=max(h*.95,.003);if(s>4.)break;}
        vec3 pe=o+d*s;vec3 m=-nrm(pe);onlyId=-1.;{vec3 e=exp(-ab*s);L+=T*famc(id)*(1.-e.b)*KC.r*(k==13?.05:.10);T*=e;}float ci=clamp(-dot(m,d),0.,1.);vec3 r=refract(d,m,io);float Fi=dot(r,r)<.01?1.:.04+.96*pow(1.-ci,5.);
        if(R()<Fi&&j<4){d=reflect(d,m);o=pe+m*.006;}else{if(dot(r,r)>.01)d=r;o=pe-m*.006;break;}}
      o.y=max(o.y,.001);continue;}
    if(k==1&&b==0){vec3 po=p+ng*.004,m=vec3(0);   // metallo in primo piano: media di 4 riflessi
      for(int q=0;q<4;q++){vec3 rr=lobo(reflect(d,n),.19);if(dot(rr,ng)<0.)rr=reflect(rr,ng);float gg=rr.y<-.0005?-po.y/rr.y:-1.;float hh=march(po,rr,.003,gg>0.?gg:12.);
        m+=hh>0.?famc(bid)*.20*KC.r:gg>0.?vec3(.010,.020,.105)*1.3*pool(po+rr*gg)+BG():env(rr,true);}
      L+=T*c*(m*.25+.14*diretta(p,n,ng,0.));break;}
    if(k==1){T*=c;vec3 r=lobo(reflect(d,n),ruv(k));if(dot(r,ng)<0.)r=reflect(r,ng);L+=T*.10*diretta(p,n,ng,0.);d=r;o=p+ng*.004;sp=true;cam=false;continue;}
    float co=coat(k);F=co+(k==4||k==5||k==16||k==19||k==20||k==9||k==10?.12:.75)*pow(1.-cs,5.);float P=clamp(F,b==0?.42:.10,.9);
    cam=false;
    if(b==0&&!gr){   // riflesso lucido della prima superficie: calcolato sempre, senza sorteggio (niente grana)
      vec3 rr=lobo(reflect(d,n),ruv(k));if(dot(rr,ng)<0.)rr=reflect(rr,ng);vec3 po=p+ng*.004;float gg=rr.y<-.0005?-po.y/rr.y:-1.;float hh=march(po,rr,.003,gg>0.?gg:12.);
      vec3 e=hh>0.?famc(bid)*.22*KC.r:gg>0.?vec3(.010,.020,.105)*1.2*pool(po+rr*gg)+BG():env(rr,true);L+=T*F*e;P=0.;F=0.;}
    if(R()<P){T*=F/P;d=lobo(reflect(d,n),ruv(k));if(dot(d,ng)<0.)d=reflect(d,ng);o=p+ng*.004;sp=true;continue;}
    T*=c*(1.-F)/(1.-P);float tr=trasl(k);L+=T*diretta(p,n,ng,tr);
    if(b>3)break;if(R()<tr*.4){d=cosd(-n);o=p-ng*.05;}else{d=cosd(n);if(dot(d,ng)<0.)d=reflect(d,ng);o=p+ng*.004;}sp=false;
    float q=max(T.r,max(T.g,T.b));if(q<.03)break;}
  return min(L,vec3(5.));}
void main(){
  vec3 ro=vec3(@RO@),ta=vec3(@TA@);vec3 f=normalize(ta-ro),r=normalize(cross(f,vec3(0,1,0))),u=cross(r,f);
  o0=o1=o2=vec4(0);
  for(int s=0;s<@SPP@;s++){sd=uint(gl_FragCoord.x)*1973u+uint(gl_FragCoord.y)*9277u+uint(uS*@SPP@+s)*26699u;sd=(sd^(sd>>13))*1274126177u;R();R();
    vec2 q=(gl_FragCoord.xy-.5+vec2(R(),R())-.5*uRes)/uRes.y*2.;vec4 a,b;
    vec3 c=trace(ro,normalize(f+(q.x*r+q.y*u)*tan(radians(@FOV@)*.5)),a,b);if(any(isnan(c)))c=vec3(0);o0+=vec4(c,1);o1+=a;o2+=b;}
}
