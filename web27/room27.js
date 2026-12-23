/* ================================================================
   GÓC DẠY HỌC 3D — máy vẽ WebGL2 viết riêng cho TEdu 2027 (không thư viện)
   Phòng được dựng và "nướng" ánh sáng bằng Blender Cycles (thư mục web27/room).
   Ở đây chỉ trộn các lớp ánh sáng theo giờ thật, vẽ số liệu thật lên đồ vật,
   và cho đồ vật phản hồi khi rê, chạm. Hệ trục: x phải, y lên, z ra phía người xem.
   ================================================================ */
/* mỗi lần nướng lại, đuôi phiên bản đổi theo, để lưới và ảnh cũ mới không bao giờ lẫn vào nhau */
const VER27='?v=@@ver';
const Room27=(function(){
const RAD=Math.PI/180, clamp=(v,a,b)=>v<a?a:v>b?b:v, mixv=(a,b,t)=>a+(b-a)*t, ss=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t);};
const hexl=h=>{const n=parseInt(String(h).replace('#',''),16);return [n>>16&255,n>>8&255,n&255].map(v=>{v/=255;return v<=.04045?v/12.92:Math.pow((v+.055)/1.055,2.4);});};
/* ---- ma trận tối thiểu ---- */
const mul=(a,b)=>{const o=new Float32Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++)o[c*4+r]=a[r]*b[c*4]+a[4+r]*b[c*4+1]+a[8+r]*b[c*4+2]+a[12+r]*b[c*4+3];return o;};
const persp=(f,a,n,z)=>{const t=1/Math.tan(f/2),d=1/(n-z);return new Float32Array([t/a,0,0,0,0,t,0,0,0,0,(z+n)*d,-1,0,0,2*z*n*d,0]);};
const norm=v=>{const l=Math.hypot(v[0],v[1],v[2])||1;return [v[0]/l,v[1]/l,v[2]/l];}, cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]], dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const lookAt=(e,t)=>{const z=norm([e[0]-t[0],e[1]-t[1],e[2]-t[2]]),x=norm(cross([0,1,0],z)),y=cross(z,x);return new Float32Array([x[0],y[0],z[0],0,x[1],y[1],z[1],0,x[2],y[2],z[2],0,-dot(x,e),-dot(y,e),-dot(z,e),1]);};
/* ---- shader ---- */
const TONE=`vec3 toneK(vec3 c,float dk){c=max(c,0.);float x=min(c.r,min(c.g,c.b)),o=x<.08?x-6.25*x*x:.04;c-=o;float p=max(c.r,max(c.g,c.b));const float s=.76;
 if(p>=s){float d=1.-s,n=1.-d*d/(p+d-s);c*=n/p;float g=1.-1./(dk*(p-n)+1.);c=mix(c,vec3(n),g);}
 return mix(c*12.92,1.055*pow(max(c,1e-5),vec3(1./2.4))-.055,step(.0031308,c));}
 vec3 tone(vec3 c){return toneK(c,.15);}`;
const VS=`#version 300 es
layout(location=0) in vec3 aP;layout(location=1) in vec2 aU;layout(location=2) in vec3 aN;layout(location=3) in vec2 aC;layout(location=4) in float aD;
uniform mat4 uVP,uM;uniform float uT,uS;uniform vec4 uSw;out vec3 vP,vW,vN,vC;centroid out vec2 vU;
void main(){vec3 p=aP*uS;vP=p;vU=aU;vN=mat3(uM)*aN;vC=vec3(aC,aD);vC*=vC;
 if(uSw.x>0.){float k=clamp((p.y-uSw.y)*uSw.z,0.,1.);k*=k;p.x+=sin(uT*1.15+p.y*1.7+uSw.w)*uSw.x*k;p.z+=cos(uT*.9+p.x*6.+uSw.w)*uSw.x*.8*k;}
 vec4 w=uM*vec4(p,1.);vW=w.xyz;gl_Position=uVP*w;}`;
const FS=`#version 300 es
precision highp float;precision highp sampler2D;precision highp sampler2DShadow;
in vec3 vP,vW,vN,vC;centroid in vec2 vU;out vec4 o;
uniform sampler2D tA,tS,tN,tL,tF,tD0,tD1,tO,tC;uniform sampler2DShadow tZ;uniform vec3 cA,cS,cN,cL,cF,uTint,uEye,uKey,uE0,uE1,uEw,uMetal,uAt;uniform float uHot,uGloss,uExp,uT,uPen,uOk;
uniform int uND,uKind;uniform float uRev,uDk;uniform vec3 dO[2],dU[2],dV[2];uniform vec4 dR[2];uniform vec2 dE[2];uniform vec4 uLamp;uniform vec4 uBulb[16];uniform vec3 uBulbC[16];
uniform vec4 uSp,uSd,uSc;uniform mat4 uLP;uniform int uTap;uniform vec4 uDb;uniform float uDa,uDs,uFoil,uPal;uniform vec3 uDc[3];
${TONE}
const vec3 LW=vec3(.2126,.7152,.0722);
/* phòng phản chiếu: trần sáng, sàn ấm, ô cửa sổ có nan — để bóng bay, heo đất, cúp vàng bóng như thật */
vec3 env(vec3 d){float t=d.y*.5+.5;vec3 c=mix(uE0,uE1,smoothstep(.15,.92,t))*(1.-.35*exp(-pow(d.y*3.2,2.)));
 vec3 L=uKey,T=normalize(cross(vec3(0.,1.,0.),L)),B=cross(L,T);float z=dot(d,L);if(z>0.){vec2 q=vec2(dot(d,T),dot(d,B))/z,a=abs(q);c+=uEw*smoothstep(.46,.32,a.x)*smoothstep(.52,.38,a.y)*mix(.35,1.,smoothstep(.01,.06,a.x)*smoothstep(.01,.06,abs(q.y-.05)));}
 return c+uE1*.55*smoothstep(.84,.98,dot(d,normalize(vec3(.90,.12,.42))));}
/* đèn rọi sân khấu: chùm nón, rìa mềm, bóng đổ thật (đọc từ bản đồ độ sâu nhìn từ ngọn đèn) */
float spot(vec3 N,vec3 d,float r){float cn=smoothstep(uSd.w,uSc.w,dot(-d,uSd.xyz)),nl=max(dot(N,d),0.);if(cn*nl<=0.)return 0.;
 vec4 q=uLP*vec4(vW+N*.012,1.);vec3 p=q.xyz/q.w*.5+.5;float sh=0.,a=6.2832*fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
 for(int i=0;i<20;i++){if(i>=uTap)break;float k=(float(i)+.5)/float(uTap);sh+=texture(tZ,vec3(p.xy+sqrt(k)*uPen*vec2(cos(a),sin(a)),p.z-.0008));a+=2.39996;}
 return cn*nl*sh/float(uTap)*uSp.w/(r*r);}
/* quả cầu gương: một miếng gương chỉ hắt sáng tới đây khi pháp tuyến của nó nằm đúng giữa hướng đèn và hướng từ quả cầu tới chỗ này.
   Tính ngược ra miếng gương nào, rồi chấm một đốm vuông mềm; hai ngọn đèn nên hai lớp đốm trôi lệch nhau */
vec3 disco(vec3 N){vec3 d=vW-uDb.xyz;float r=length(d);d/=r;float nl=dot(N,-d);if(nl<=.03)return vec3(0.);vec3 s=vec3(0.);float ca=cos(uDa),sa=sin(uDa);
 for(int k=0;k<2;k++){vec3 Q=normalize(d+(k==0?vec3(-.50,.30,.81):vec3(.66,-.16,.73)));Q=vec3(ca*Q.x+sa*Q.z,Q.y,ca*Q.z-sa*Q.x);float la=(asin(clamp(Q.y,-1.,1.))/3.14159+.5)*25.,j=floor(la),n=max(5.,floor(50.*cos((j+.5)/25.*3.14159-1.5708)+.5)),lo=(atan(Q.z,Q.x)/6.28319+.5)*n,i=floor(lo);
  vec2 f=abs(vec2(fract(lo),fract(la))-.5);float g=fract(sin(dot(vec2(i+float(k)*43.,j),vec2(12.9898,78.233)))*43758.5453),w=.045+.030*fract(g*17.),e=max(f.x,f.y);s+=(1.-smoothstep(w,w+.035,e))*step(.30,g)*(.35+.95*g)*uDc[int(g*97.)%3];}
 return s*nl*smoothstep(.45,1.35,r)/(.72+.10*r*r)*uDb.w*uDs;}
void main(){
 vec3 oc=texture(tO,vU).rgb*uOk;vec3 a=texture(tA,vU).rgb*cA*oc,s=texture(tS,vU).rgb*cS,n=texture(tN,vU).rgb*cN*mix(vec3(1.),oc,.7),l=texture(tL,vU).rgb*cL,f=texture(tF,vU).rgb*cF;
 vec3 N=normalize(vN),V=normalize(uEye-vW),K=vec3(0.),D=vec3(0.);float nv=max(dot(N,V),0.),sp=0.;
 if(uSp.w>0.){D=uSp.xyz-vW;float r=length(D);D/=r;sp=spot(N,D,r);vec3 q=vW-uAt;K=uSc.rgb*(sp+uSp.w/(r*r)*.055*exp(-dot(q,q)*1.1)*(.6+.4*dot(N,D)));}
 vec3 dc=vec3(0.);if(uDb.w>.002){dc=disco(N);K+=dc;}
 vec3 c=(a+s+n+l+f+K)*vC*texture(tC,vU).rgb*uTint+dc*.10;
 for(int i=0;i<2;i++){if(i>=uND)break;vec3 q=vP-dO[i];float x=dot(q,dU[i])/dot(dU[i],dU[i]),y=dot(q,dV[i])/dot(dV[i],dV[i]);vec3 m=normalize(cross(dU[i],dV[i]));
  if(x>0.&&x<1.&&y>0.&&y<1.&&abs(dot(q,m))<.022&&dot(N,m)>.5){vec2 uv=dR[i].xy+vec2(x,1.-y)*dR[i].zw;vec4 t=i==0?texture(tD0,uv):texture(tD1,uv);if(uRev<1.){float rw=floor((1.-y)*6.);t.a*=smoothstep(0.,.05,uRev*7.4-rw-x*1.35);}
   vec3 e=(dot(a,LW)*vec3(1.)+dot(s,LW)*vec3(1.06,1.,.88)+dot(n,LW)*vec3(.62,.76,1.5)+dot(l,LW)*vec3(1.42,.94,.52)+f*1.05+K)*dE[i].x;
   c=mix(c,t.rgb*(e+dE[i].y+uDk*.26),t.a);}}
 if(uGloss>0.){vec3 R=reflect(-V,N),e=env(R);float mt=step(.001,uMetal.r),nt=1.-smoothstep(.2,.9,uE1.g);
  if(uFoil>0.){/* đồ mạ vàng, bóng bay: thấy cả hai vòng dây đèn quanh phòng trong mặt bóng */float az=atan(R.x,R.z),q=pow(max(0.,sin(az*11.)),14.)*exp(-pow((R.y-.34)*24.,2.))+.8*pow(max(0.,sin(az*9.+1.7)),14.)*exp(-pow((R.y-.68)*24.,2.));vec3 E=(e*(.35+1.45*e)+vec3(.50,.36,.24)*smoothstep(.0,-.8,R.y)*.45+vec3(1.9,1.45,.92)*q)*uFoil;float gm=mt*(uMetal.b>.5?1.:smoothstep(.10,.34,vC.r-vC.b));   /* chỉ chỗ sơn vàng mới là kim loại */
   if(gm>.01)c=mix(c,c*.58+E*uMetal*uMetal*1.25+uMetal*uMetal*vec3(.50,.36,.20)*pow(1.-nv,3.),uGloss*gm);else c+=vec3(1.5,1.2,.8)*q*uFoil*uGloss*.42+e*(.05+.6*pow(1.-nv,4.))*uGloss;}
  else{c=mix(c,c*mix(vec3(.52),vec3(1.30,1.02,.80),nt)+e*(.30+.70*e)*uMetal*.92,mt*uGloss);c+=e*(.045+.75*pow(1.-nv,5.))*uGloss*(1.-.6*mt);}
  if(sp>0.)c+=uSc.rgb*mix(vec3(1.),uMetal,mt)*sp*uGloss*(pow(max(dot(R,D),0.),42.)*1.3+pow(max(dot(R,D),0.),7.)*.10);}
 if(uKind==1){for(int i=0;i<16;i++){if(distance(vP,uBulb[i].xyz)<.05){c=c*.6+uBulbC[i]*2.4*uBulb[i].w;}}}
 if(uKind==3){vec3 R=reflect(-V,N);c+=(uDc[0]*2.6*pow(max(dot(R,vec3(.36,.17,.917)),0.),38.)+vec3(.7,.8,1.)*1.4*pow(max(dot(R,vec3(-.60,.40,.69)),0.),26.))*min(1.,uDb.w*2.);}
 if(uKind==4&&vC.g<.2)c=mix(c,mix(vec3(.74,.060,.018),vec3(1.12,.27,.060),nv*nv),clamp(uLamp.w-.12,0.,1.)*.92);   /* lụa đèn lồng sáng từ bên trong */
 if(uKind==2&&distance(vP,uLamp.xyz)<.085&&N.y<.2)c+=vec3(1.,.80,.46)*2.4*uLamp.w;
 c+=c*.09*uHot+vec3(1.,.96,.9)*pow(1.-nv,3.)*.30*uHot;
 o=vec4(toneK(c*uExp,uPal),1.);}`;
/* chỉ ghi độ sâu: căn phòng nhìn từ ngọn đèn rọi */
const FSZ=`#version 300 es
precision mediump float;void main(){}`;
/* chùm sáng trong không khí: mặt nón mờ dần về rìa, có bụi lững lờ */
const VSC=`#version 300 es
layout(location=0) in vec3 aQ;uniform mat4 uVP;uniform vec3 uO,uX,uY,uZ;uniform vec2 uL;out vec3 n,w;out vec2 k;
void main(){vec3 q=uX*aQ.x+uY*aQ.y;w=uO+uZ*aQ.z*uL.x+q*aQ.z*uL.x*uL.y;n=normalize(q-uZ*uL.y);k=vec2(aQ.z,atan(aQ.y,aQ.x));gl_Position=uVP*vec4(w,1.);}`;
const FSC=`#version 300 es
precision highp float;in vec3 n,w;in vec2 k;out vec4 o;uniform vec3 uEye;uniform vec4 uC;uniform float uT;
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void main(){float e=pow(abs(dot(normalize(n),normalize(uEye-w))),2.4),f=smoothstep(.02,.20,k.x)*pow(max(1.-k.x,0.),.55);
 float m=.62+.38*ns(vec2(w.x*2.6+uT*.10,w.y*2.2-uT*.07))+.22*ns(w.xy*7.+uT*.13);o=vec4(uC.rgb*e*f*m*uC.a+(h(gl_FragCoord.xy)-.5)/255.,0.);}`;
/* ngoài cửa sổ: trời, mặt trời, trăng, mây, tán cây tròn như đất nặn */
const VSK=`#version 300 es
layout(location=0) in vec2 aQ;uniform mat4 uVP;uniform vec4 uB;uniform float uZ;out vec2 v;void main(){v=aQ*.5+.5;gl_Position=uVP*vec4(mix(uB.x,uB.z,v.x),mix(uB.y,uB.w,v.y),uZ,1.);}`;
const FSK=`#version 300 es
precision highp float;in vec2 v;out vec4 o;uniform vec3 s0,s1,s2,uSunC;uniform vec4 uSun;uniform vec4 uMoon;uniform float uT,uDay,uExp,uAsp;uniform vec4 uFw[10];uniform vec3 uFc[10];uniform float uSnow,uCity;uniform vec3 uFl,uHill;
${TONE}
float h1(float n){return fract(sin(n*91.7)*43758.5453);}float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<4;i++){s+=a*ns(p);p=p*2.03+17.;a*=.5;}return s;}
void puff(inout vec3 c,vec2 p,float n,float base,float amp,vec3 col,float seed,vec3 L){
 for(float k=-1.;k<=1.;k++){float id=floor(p.x*n)+k;vec2 ce=vec2((id+.5+(h1(id+seed)-.5)*.6)/n,base+amp*h1(id*1.7+seed));float r=(.62+.42*h1(id*2.3+seed))/n;vec2 q=(p-ce)/r;float d=length(q);
  if(d<1.){float z=sqrt(1.-d*d);float s=dot(vec3(q,z),L);vec3 m=col*(.62+.55*smoothstep(-.5,1.,s));c=mix(c,m,smoothstep(1.,.965,d));}}
 c=mix(c,col*.80,smoothstep(base+.012,base-.01,p.y));}
void main(){vec2 p=vec2(v.x*uAsp,v.y);vec3 c=mix(s2,s1,smoothstep(.12,.52,v.y));c=mix(c,s0,smoothstep(.42,1.05,v.y));
 float nt=1.-uDay;vec2 g=p*46.;float st=h2(floor(g));vec2 gf=fract(g)-.5;c+=nt*step(.955,st)*smoothstep(.22,.0,length(gf))*(.55+.45*sin(uT*2.+st*90.))*vec3(.9,.95,1.)*smoothstep(.3,.7,v.y);
 float ds=distance(p,vec2(uSun.x*uAsp,uSun.y));c+=uSunC*(exp(-ds*ds*26.)*.55+exp(-ds*5.)*.22)*uSun.w;c=mix(c,uSunC*1.6+.25,smoothstep(uSun.z,uSun.z-.012,ds)*uSun.w);
 vec2 mq=p-vec2(uMoon.x*uAsp,uMoon.y);float dm=length(mq);float ph=uMoon.z;float disc=smoothstep(.074,.068,dm);float lit;{float z=sqrt(max(0.,1.-dm*dm/.0052));vec3 mn=vec3(mq/.072,z);lit=smoothstep(-.05,.12,dot(mn,vec3(sin(ph),0.,-cos(ph))));}
 c+=uMoon.w*nt*(vec3(.75,.82,1.)*exp(-dm*9.)*.16*(.5-.5*cos(ph)));c=mix(c,vec3(.98,.95,.86)*(.88+.12*ns(mq*60.)),disc*lit*uMoon.w*nt);
 vec2 q=vec2(p.x*1.5-uT*.012,v.y*3.4);float cl=smoothstep(.50,.80,fb(q)+.16*fb(q*2.7+uT*.01));float cs=smoothstep(.45,.9,fb(q+vec2(.07,.16)));vec3 cc=mix(mix(vec3(1.05,1.03,1.02),uSunC*1.05,.35*uSun.w),s1*.86,cs*.7);cc=mix(s1*1.35+.012,cc,uDay);c=mix(c,cc,cl*.86*smoothstep(.22,.5,v.y));
 for(int i=0;i<10;i++){vec4 f=uFw[i];if(f.w<=0.)continue;if(f.z<0.){vec2 e=(v-vec2(f.x+sin(f.z*9.)*.004,f.y+f.z*.95))*vec2(uAsp,1.);float tl=smoothstep(.10,0.,-e.y)*step(e.y,.004);c+=vec3(1.,.82,.5)*(exp(-e.x*e.x*60000.)*tl*.9+exp(-dot(e,e)*9000.)*1.6);continue;}vec2 d=(v-f.xy)*vec2(uAsp,1.);float t=f.z;float R=.40*(1.-exp(-t*2.6));float r=length(d+vec2(0.,t*t*.05)),an=atan(d.y+t*t*.05,d.x);float n=34.;float k=floor((an/6.2832+.5)*n);float ar=(fract((an/6.2832+.5)*n)-.5);
  for(float s=0.;s<4.;s++){float rr=R*(1.-s*.23)*(.90+.16*h1(k+s*37.+float(i)*13.));float w=.0042+.004*t;float tail=smoothstep(rr-.055-.05*t,rr,r)*smoothstep(rr+w,rr,r);float spk=exp(-pow(ar*r*n*.19/.0062,2.)*.02);float tw=.65+.35*sin(uT*26.+k*3.+s);c+=uFc[i]*tail*spk*f.w*tw*(1.9-s*.3);}
  c+=uFc[i]*exp(-r*r*(14.+40.*t))*f.w*.55;}
 vec3 L=normalize(vec3((uSun.x-.5)*1.6*uDay-.2,.75,.62));vec3 tr=mix(vec3(.018,.03,.075),uHill,uDay)*mix(vec3(1.),uSunC,.35*uDay);tr=mix(tr,mix(vec3(.17,.23,.42),vec3(.93,.96,1.04),uDay)*mix(vec3(1.),uSunC,.22*uDay),uSnow*.94);
 if(uCity>0.){/* hai lớp nhà cao tầng, cửa sổ sáng đèn, mép nhà hắt màu pháo hoa */
  for(float k=0.;k<2.;k++){float x=p.x*(k<1.?10.5:7.6)+k*3.7+.4,id=floor(x),fx=fract(x),tl=step(.76,h1(id*3.1+k+1.)),ht=(k<1.?.255:.170)+(k<1.?.155:.095)*h1(id*1.3+k*9.+2.)+tl*(k<1.?.085:.035),sd=.5-abs(fx-.5),st=tl*step(ht-.055,v.y)*.13;
   float on=step(.045+st,sd)*step(v.y,ht)+tl*step(.478,sd)*step(v.y,ht+.055);vec3 bc=mix(mix(vec3(.040,.058,.165),vec3(.020,.030,.092),k),s2*.55,uDay*.9);bc*=.82+.36*fx;bc+=uFl*(.035+.11*smoothstep(ht-.22,ht,v.y));
   vec2 g=vec2((fx-.5)*(k<1.?6.:8.)+.5,v.y*(k<1.?50.:42.)),gi=floor(g),gf=fract(g);float r=h2(gi+id*17.+k*5.),w=step(.50,r)*step(.20,gf.x)*step(gf.x,.80)*step(.26,gf.y)*step(gf.y,.74)*step(v.y,ht-.014)*step(.085+st,sd)*(1.-uDay);
   bc+=w*mix(vec3(1.,.70,.32),vec3(.72,.84,1.),step(.86,r))*(.30+.34*k)*(.82+.18*sin(uT*.5+r*60.));c=mix(c,bc,clamp(on,0.,1.));c+=tl*vec3(1.,.16,.10)*exp(-dot(vec2((fx-.5)*.10,v.y-ht-.055),vec2((fx-.5)*.10,v.y-ht-.055))*90000.)*(.5+.5*sin(uT*2.2+id))*1.4;}
  c+=vec3(1.,.62,.30)*.10*smoothstep(.30,.10,v.y)*nt;}
 else{puff(c,p+vec2(.2,0.),4.6,.105,.050,mix(tr,s2,.52),3.,L);puff(c,p,3.4,.045,.055,mix(tr,s2,.14),11.,L);}
 if(uSnow>0.){for(float k=0.;k<3.;k++){vec2 u=p*(7.+k*4.)+vec2(sin(uT*.4+k)*.4,uT*(.55+k*.2));vec2 i=floor(u),f=fract(u)-.5;float r=h2(i+k*7.);vec2 j=vec2(r-.5,h2(i+3.)-.5)*.6;c=mix(c,vec3(1.1),uSnow*step(.45,r)*smoothstep(.13,.05,length(f-j))*.9);}}
 o=vec4(tone(c*uExp),1.);}`;
/* quầng sáng và bụi nắng: điểm cộng sáng */
const VSG=`#version 300 es
layout(location=0) in vec4 aP;layout(location=1) in vec4 aC;uniform mat4 uVP;uniform float uPx;out vec4 c;void main(){gl_Position=uVP*vec4(aP.xyz,1.);gl_PointSize=clamp(aP.w*uPx/gl_Position.w,0.,480.);c=aC;}`;
const FSG=`#version 300 es
precision highp float;in vec4 c;out vec4 o;void main(){float d=length(gl_PointCoord-.5)*2.;float a=max(0.,1.-d);a=a*a*(.35+.65*a);o=vec4(c.rgb*a*c.a,0.);}`;
/* bóng mềm dưới món đồ khi đứng riêng ở đầu trang */
const VSB=`#version 300 es
layout(location=0) in vec2 aQ;uniform mat4 uVP;uniform vec4 uC;uniform vec2 uR;out vec2 v;void main(){v=aQ;gl_Position=uVP*vec4(uC.x+aQ.x*uR.x,uC.y,uC.z+aQ.y*uR.y,1.);}`;
const FSB=`#version 300 es
precision highp float;in vec2 v;uniform vec4 uCol;out vec4 o;void main(){float d=length(v);float a=smoothstep(1.,.18,d);a*=a;o=vec4(uCol.rgb*uCol.a*a,uCol.a*a);}`;

const VSP=`#version 300 es
layout(location=0) in vec3 aP;layout(location=1) in vec2 aU;layout(location=2) in vec4 aC;uniform mat4 uVP;out vec2 u;out vec4 c;void main(){u=aU;c=aC;gl_Position=uVP*vec4(aP,1.);}`;
const FSP=`#version 300 es
precision highp float;in vec2 u;in vec4 c;out vec4 o;uniform vec3 uL;${TONE}
void main(){float s=floor(c.a+.5),a=1.,d=length(u);
 if(s==1.){vec2 q=u;q.x/=(.34+.5*smoothstep(-1.,.7,q.y));a=smoothstep(1.,.93,length(vec2(q.x,q.y)));}
 else if(s==2.){vec2 q=vec2(abs(u.x),u.y*1.05+.18);float h=q.x+q.y>1.?length(q-vec2(.25,.75))-.3536:min(length(q-vec2(0.,1.)),length(q-.5*max(q.x+q.y,0.)))*sign(q.x-q.y);a=smoothstep(.03,-.03,h);}
 else if(s==3.)a=smoothstep(1.,.25,d);
 else if(s==4.){vec2 q=vec2(u.x/(1.-u.y*u.y+.02),u.y);a=smoothstep(.62,.55,abs(q.x))*step(abs(u.y),1.);}
 else if(s==5.){float an=atan(u.x,u.y),k=cos(floor(.5+an/1.2566)*1.2566-an)*d;a=smoothstep(.52,.48,k);}
 if(a<.02)discard;o=vec4(tone(c.rgb*uL),1.)*a;}`;

/* lửa: mỗi ngọn là một tấm nhỏ luôn quay về phía người xem, hình giọt nước tự lay theo nhiễu bay lên.
   c = (hạt giống, loại, độ ngả, cỡ còn lại 0..1); loại 0 nến, 1 lưỡi lửa lò sưởi, 2 khói sau khi thổi tắt, 3 sương giá trên ô kính, 4 pháo bông que */
const FSL=`#version 300 es
precision highp float;in vec2 u;in vec4 c;out vec4 o;uniform float uT;
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void main(){float s=c.x*17.3,y=u.y,x=u.x;int k=int(c.y+.5);
 if(k==3){vec2 q=abs(u*2.-1.);float e=max(q.x,q.y),n=ns(u*9.+3.)*.5+ns(u*23.)*.32+ns(u*61.)*.18,d=length(max(q-vec2(.55,.50),0.))*1.5+e*.42+n*.55-.93;float a=smoothstep(.0,.42,d)*(.62+.38*n)*(.55+.45*smoothstep(.0,.30,u.y));o=vec4(vec3(.80,.89,1.)*a,a)*c.w*.62;return;}
 if(k==4){vec2 q=vec2(x,y*2.-1.);float r=length(q),an=atan(q.y,q.x)/6.28319+.5,a=0.,tt=floor(uT*21.);for(float j=0.;j<3.;j++){float n=11.+j*7.,z=an*n+j*.37+h(vec2(tt,j+s))*n,g=h(vec2(floor(z)+j*31.+s,tt+j*7.)),L=.30+.68*g,f=abs(fract(z)-.5)*6.28319/n*r;a+=smoothstep(.022,.003,f)*smoothstep(L,L*.15,r)*(.35+.65*g);float e=length(vec2(r-L*.90,f));a+=smoothstep(.055,.008,e)*step(.45,g)*1.1;}
  float co=exp(-r*r*90.)*1.7+exp(-r*r*10.)*.28;vec3 w=mix(vec3(1.,.60,.18),vec3(1.,.96,.84),clamp(co+a*.55,0.,1.));float al=min(a+co,1.6)*c.w;o=vec4(w*al,min(1.,al)*.30);return;}
 if(k==2){x+=sin(y*7.-uT*2.6+s)*.30*y+(ns(vec2(y*4.-uT*1.6,s))-.5)*.5*y;float w=.05+.30*y,a=smoothstep(1.,.2,abs(x)/w)*smoothstep(0.,.10,y)*pow(1.-y,1.4)*c.w*.42;o=vec4(vec3(.80,.78,.80)*a,a);return;}
 float n=ns(vec2(s,y*2.1-uT*(k==1?2.1:2.7)))-.5,m=ns(vec2(y*4.6-uT*4.4,s+9.))-.5;x+=(n*.62+m*.20)*y*y*(k==1?1.25:.95)+c.z*y*y*1.3;
 float w=(k==1?.86:.80)*pow(max(y+.012,0.),k==1?.40:.50)*pow(max(1.-y,0.),k==1?.80:.72)*1.06,d=abs(x)/max(w,1e-3);
 float a=smoothstep(1.,.80,d)*smoothstep(0.,.035,y),in1=smoothstep(.86,.38,d)*smoothstep(.96,.62,y),in2=smoothstep(.62,.12,d)*smoothstep(.70,.26,y);
 vec3 q=k==1?mix(vec3(.93,.20,.03),vec3(1.,.50,.07),in1):mix(vec3(1.,.47,.10),vec3(1.,.76,.30),in1);q=mix(q,k==1?vec3(1.,.84,.36):vec3(1.,.96,.80),in2);
 if(k==0){float f=smoothstep(.20,.0,y);q=mix(q,vec3(.36,.45,.98),f*.55);a*=1.-.45*f;}
 a*=k==1?.90:.96;o=vec4(q*a,a*(k==1?.80:.72));}`;

/* ================= CHUYỂN ĐỘNG: mỗi món cử động theo đúng tính cách của nó =================
   Một lần rê (hoặc chạm) = một động tác ngắn, có lấy đà và dư âm, không lặp khi chưa xong.
   Nghỉ thì chỉ còn nhịp thở, gió nhẹ, kim đồng hồ. Thời lượng dưới 1 giây, đáp về đúng chỗ cũ. */
const dmp=(t,f,k)=>Math.exp(-k*t)*Math.sin(f*t), arc=u=>u<=0||u>=1?0:4*u*(1-u), sq=v=>({sy:v,sx:1/Math.sqrt(v),sz:1/Math.sqrt(v)});
/* nhảy: khuỵu xuống lấy đà, bật lên, đáp xuống bẹp rồi nảy lại */
const hop=(t,h,a,b)=>{let y=0,v=1;if(t<a)v=1-.11*ss(0,a,t);else if(t<a+b){const u=(t-a)/b;y=h*arc(u);v=mixv(.89,1.07,ss(0,.28,u))-.07*ss(.55,1,u);}else{const u=t-a-b;v=1-.10*Math.exp(-9*u)*Math.cos(25*u);}return Object.assign({y:y},sq(v));};
const FOLLOW={cathead:'cat',cattail:'cat',lamphead:'lamp',laptoplid:'laptop',coin:'piggy',slipbase:'slip',globeball:'globe',pencil:'notebook'};
const PV={calendar:[1.30,2.43,0],cork:[2.38,2.88,0],clock:[1.30,2.80,.04],garland:[-.62,3.42,.05]};
const ACT={
 slip:{d:1.2,f:t=>({slip:{rx:.10*dmp(t,13,4.2),rz:.035*dmp(t,17,5)}})},
 piggy:{d:1.15,f:t=>({piggy:hop(t,.12,.10,.40),coin:{y:.15*arc((t-.16)/.52),ry:6.283*ss(.16,.70,t)}})},
 calendar:{d:1.7,f:t=>({calendar:{rz:.115*dmp(t,8.4,2.3)}})}, cork:{d:1.3,f:t=>({cork:{rz:.030*dmp(t,10,3)}})}, clock:{d:.9,f:t=>({clock:{rz:.085*dmp(t,46,4.6),y:.012*Math.abs(dmp(t,30,5))}})},
 notebook:{d:1.25,f:t=>{const e=ss(0,.18,t)*(1-ss(.95,1.2,t));return {notebook:{y:.012*arc(t/.4)},pencil:{y:.075*e,x:-.20*e+.055*Math.sin(t*21)*e,z:-.04*e+.012*Math.sin(t*10)*e,rx:-.85*e,rz:.18*Math.sin(t*21)*e}};}},
 paper:{d:1.0,f:t=>({paper:{y:.075*arc(t/.62),rz:.16*dmp(t,9,3.4),rx:.22*dmp(t,12,4)}})}, laptop:{d:1.0,f:t=>({laptoplid:{rx:.13*dmp(t,11,3.6)},laptop:{y:.010*arc(t/.3)}})},
 phone:{d:.72,f:t=>{const e=(t<.24||(t>.34&&t<.58))?1:0;return {phone:{x:.0065*Math.sin(t*118)*e,rz:.020*Math.sin(t*96)*e}};}},
 binders:{d:1.0,f:t=>({binders:{y:.022*arc(t/.45),rz:.028*dmp(t,13,4)}})}, boxes:{d:.8,f:t=>({boxes:{y:.018*arc(t/.36),rz:.018*dmp(t,14,5)}})}, bigbooks:{d:.8,f:t=>({bigbooks:{y:.014*arc(t/.36)}})},
 lamp:{d:1.4,f:t=>({lamphead:{rz:.30*dmp(t,9.5,2.8),rx:.06*dmp(t,13,4)}})}, cat:{d:1.9,f:t=>({cat:sq(1+.035*dmp(t,7,2.4)),cathead:{rz:-.10*dmp(t,6.5,2),ry:.12*dmp(t,5,2),y:.012*arc(t/.8)},cattail:{ry:.20*dmp(t,7,1.7)}})},
 purr:{d:2.4,f:t=>{const e=ss(0,.2,t)*(1-ss(1.9,2.4,t));return {cat:Object.assign({x:.0022*Math.sin(t*74)*e},sq(1+.045*e)),cathead:{rz:-.13*e+.04*Math.sin(t*6)*e,y:.018*e},cattail:{ry:.16*Math.sin(t*5)*e}};}},
 tea:{d:.9,f:t=>({tea:Object.assign(hop(t,.055,.08,.30),{rz:.05*dmp(t,17,5)})})}, cap:{d:1.35,f:t=>{const u=(t-.12)/.86;return {cap:Object.assign(hop(t,.42,.12,.86),{rx:-6.283*(u<=0?0:u>=1?1:ss(0,1,u)),rz:.18*arc(u)})};}},
 globe:{d:.01,f:()=>({})}, trophy:{d:1.0,f:()=>({})}, cup:{d:1.1,f:t=>({cup:Object.assign(hop(t,.05,.08,.30),{ry:6.283*ss(.05,.95,t)})})},
 backpack:{d:1.0,f:t=>({backpack:hop(t,.07,.10,.32)})}, stool:{d:1.1,f:t=>({stool:{ry:1.5708*2*(1-Math.exp(-4.2*t))*(t>1.05?0:1)}})}, basket:{d:1.2,f:t=>({basket:{rz:.075*dmp(t,11.5,3)}})}, paperball:{d:1.5,f:t=>{const x=.16*ss(0,.7,t)-.16*ss(.8,1.5,t);return {paperball:{x:x,rz:-x/.05,y:.03*arc(t/.4)}};}},
 slippers:{d:.9,f:t=>({slippers:{y:.030*Math.abs(Math.sin(t*10.5))*Math.exp(-2.4*t),rz:.03*Math.sin(t*21)*Math.exp(-3*t)}})}, cactus:{d:1.0,f:t=>({cactus:Object.assign(sq(1+.05*dmp(t,20,5)),{rz:.09*dmp(t,12,3.8)})})}, vase:{d:1.1,f:t=>({vase:{rz:.055*dmp(t,10,3.2)}})}, pencup:{d:1.0,f:t=>({pencup:Object.assign(hop(t,.035,.07,.26),{rz:.05*dmp(t,16,5)})})}, pillow:{d:.9,f:t=>({pillow:sq(1-.09*dmp(t,11,4.4))})},
 tree:{d:1.7,f:t=>({tree:{rz:.020*dmp(t,17,2.4),rx:.008*dmp(t,13,2.6)}})}, sock0:{d:2.2,f:t=>({sock0:{rz:.30*dmp(t,8.6,1.7)}})}, sock1:{d:2.2,f:t=>({sock1:{rz:.30*dmp(t,8.6,1.7)}})}, sock2:{d:2.2,f:t=>({sock2:{rz:.30*dmp(t,8.6,1.7)}})},
 gift3:{d:.8,f:t=>({gift3:{rz:.045*Math.sin(t*36)*Math.exp(-4.4*t),y:.040*arc((t-.1)/.4)}})}, gift4:{d:.8,f:t=>({gift4:{rz:.075*Math.sin(t*38)*Math.exp(-4.4*t),y:.05*arc((t-.1)/.4)}})}, cookies:{d:.9,f:t=>({cookies:Object.assign(hop(t,.045,.08,.28),{ry:.35*dmp(t,9,4)})})}, sprig:{d:.8,f:t=>({sprig:{y:.02*arc(t/.36),ry:.12*dmp(t,12,4)}})},
 flower:{d:1.0,f:t=>({flower:{rz:.022*dmp(t,13,3.4)}})},
 /* Noel ấm: nến ngả ngọn như có bàn tay lướt qua, lò sưởi bùng lên và nổ tàn lửa, đèn lồng lắc nhẹ */
 candles1:{d:1.3,f:()=>({})}, candles2:{d:1.3,f:()=>({})}, candles3:{d:1.3,f:()=>({})}, candles4:{d:1.3,f:()=>({})}, candles5:{d:1.3,f:()=>({})}, hearth:{d:1.6,f:()=>({})},
 lantern:{d:1.3,f:t=>({lantern:{rz:.050*dmp(t,11,3.2)}})}, logs:{d:.9,f:t=>({logs:{y:.022*arc(t/.36),rz:.030*dmp(t,13,4.4)}})}, plaidpillow:{d:.9,f:t=>({plaidpillow:sq(1-.09*dmp(t,11,4.4))})}, novel:{d:.9,f:t=>({novel:{y:.030*arc(t/.42),rx:.16*dmp(t,10,4)}})}, blanket:{d:.8,f:t=>({blanket:sq(1-.05*dmp(t,10,4.6))})},
 gift1:{d:.8,f:t=>({gift1:{rz:.075*Math.sin(t*38)*Math.exp(-4.4*t),y:.05*arc((t-.1)/.4)}})}, gift2:{d:.8,f:t=>({gift2:{rz:.050*Math.sin(t*36)*Math.exp(-4.4*t),y:.045*arc((t-.1)/.4)}})}, garland:{d:1.6,f:t=>({garland:{rz:.010*dmp(t,8,2.2)}})}, balloons:{d:1.8,f:t=>({balloons:{y:.07*arc(t/1.4)}})}, popper:{d:.7,f:t=>({popper:Object.assign({x:-.05*Math.exp(-9*t)*Math.sin(t*20)},sq(1+.12*dmp(t,24,8)))})}
};
/* Valentine: chùm bóng tim nhún, gấu gật đầu, bó hồng lay, thư nảy lên */
Object.assign(ACT,{bongtim:{d:1.8,f:t=>({bongtim:{y:.055*arc(t/1.2),rz:.030*dmp(t,6,1.8)}})},gau:{d:1.2,f:t=>({gau:hop(t,.05,.09,.32),gaudau:{rz:-.18*dmp(t,9,2.4)}})},hoahong:{d:1.2,f:t=>({hoahong:{rz:.045*dmp(t,10,3),rx:.02*dmp(t,8,3)}})},socola:{d:.9,f:t=>({socola:Object.assign(hop(t,.035,.07,.27),{ry:.35*dmp(t,9,4)})})},thu:{d:1.0,f:t=>({thu:{y:.060*arc(t/.55),ry:.25*dmp(t,9,3.4),rz:.08*dmp(t,12,4)}})}});
/* Tết: mai rung cho hoa rụng, dê gật gù, đèn lồng và câu đối đung đưa */
Object.assign(ACT,{mai:{d:1.8,f:t=>({mai:{rz:.016*dmp(t,15,2.2),rx:.007*dmp(t,12,2.4)}})},dao:{d:1.3,f:t=>({dao:{rz:.060*dmp(t,11,3)}})},de:{d:1.5,f:t=>({de:hop(t,.075,.10,.34),dehead:{rz:-.16*dmp(t,9,2.2),ry:.14*dmp(t,6,2)}})},mam:{d:.9,f:t=>({mam:sq(1+.030*dmp(t,15,5))})},banh:{d:.8,f:t=>({banh:{y:.03*arc(t/.36),rz:.03*dmp(t,14,5)}})},mut:{d:.9,f:t=>({mut:Object.assign(hop(t,.04,.07,.27),{ry:.5*dmp(t,8,3.6)})})},lixi:{d:1.0,f:t=>({lixi:{y:.07*arc(t/.6),ry:.30*dmp(t,9,3.4),rz:.10*dmp(t,12,4)}})},phao:{d:1.5,f:t=>({phao:{rz:.13*dmp(t,10,2.2)}})}});
[0,1,2].forEach(i=>{ACT['den'+i]={d:2.4,f:t=>({['den'+i]:{rz:.085*dmp(t,4.6,1.25),rx:.030*dmp(t,5.4,1.4)}})};});[0,1].forEach(i=>{ACT['doi'+i]={d:1.6,f:t=>({['doi'+i]:{rz:.040*dmp(t,8,2.2)}})};ACT['cuc'+i]={d:1.0,f:t=>({['cuc'+i]:Object.assign(sq(1-.05*dmp(t,13,4)),{rz:.05*dmp(t,10,3.6)})})};});
/* đêm giao thừa: chùm bóng nhún, kính thiên văn ngước lên, bánh kem nhún, quả cầu quay nhanh hơn */
Object.assign(ACT,{arch:{d:1.7,f:t=>({arch:{y:.020*dmp(t,7.5,1.9),rz:.018*dmp(t,6,1.8)}})},scope:{d:1.9,f:t=>{const e=ss(0,.45,t)*(1-ss(1.2,1.9,t));return {scope:{rx:-.16*e,ry:.20*e+.02*Math.sin(t*9)*e}};}},cake:{d:.9,f:t=>({cake:sq(1+.035*dmp(t,15,5))})},disco:{d:.4,f:()=>({})},starpillow:{d:.9,f:t=>({starpillow:Object.assign(sq(1-.10*dmp(t,11,4.4)),{rz:.10*dmp(t,9,3.6)})})}});
[0,1,2,3,38,39].forEach(i=>{ACT['digit'+i]={d:1.05,f:t=>({['digit'+i]:hop(t,.15,.09,.40)})};});
/* nhịp nghỉ: thở, đung đưa rất nhẹ */
const IDLE={cat:T=>sq(1+.016*Math.sin(T*1.75)),cathead:T=>({y:.0055*Math.sin(T*1.75-.55),rz:.010*Math.sin(T*.9)}),cattail:T=>({ry:.045*Math.sin(T*.8)*Math.max(0,Math.sin(T*.23))}),globeball:(T,S)=>({ax:[-.3987,.9171,0],an:S.spin||0}),garland:T=>({rz:.0026*Math.sin(T*.8)}),arch:T=>({y:.006*Math.sin(T*.9),rz:.0035*Math.sin(T*.62)}),disco:(T,S)=>({ry:-(S.discoA||0)}),scope:T=>({ry:.010*Math.sin(T*.35),rx:.006*Math.sin(T*.5)}),balloons:T=>({y:.016*Math.sin(T*.95)}),lamphead:T=>({rz:.004*Math.sin(T*.7)}),
 sock0:T=>({rz:.018*Math.sin(T*1.1)}),sock1:T=>({rz:.018*Math.sin(T*1.1+1.3)}),sock2:T=>({rz:.018*Math.sin(T*1.1+2.5)}),
 mai:T=>({rz:.0022*Math.sin(T*.7)}),dehead:T=>({rz:.030*Math.sin(T*1.1),ry:.10*Math.sin(T*.37)}),de:T=>sq(1+.008*Math.sin(T*2.1)),
 bongtim:T=>({y:.012*Math.sin(T*.9)}),gaudau:T=>({rz:.018*Math.sin(T*1.05),ry:.05*Math.sin(T*.4)}),
 /* khinh khí cầu trái tim: cứ 44 giây trôi qua trời chiều một lần */
 khinh:T=>{const u=((T+36)%44)/24;return u<1?{x:mixv(-1.55,1.85,u),y:.10*Math.sin(u*3.1)+.018*Math.sin(T*1.1),rz:.035*Math.sin(T*.8)}:{x:40};},
 /* đoàn lân: cứ 34 giây múa ngang cửa sổ một lần, vừa đi vừa nhún */
 lan:T=>{const u=((T+29)%34)/13;return u<1?{x:mixv(-2.05,2.10,u),y:.075*Math.abs(Math.sin(T*4.4))-.02,rz:.075*Math.sin(T*4.4),ry:.16*Math.sin(T*2.2)}:{x:40};},
 /* xe trượt của ông già Noel: cứ 26 giây bay ngang cửa sổ một lần, còn lại đứng khuất sau tường */
 sleigh:T=>{const u=((T+22)%26)/10.5;return u<1?{x:mixv(-1.75,2.05,u),y:.17*Math.sin(u*Math.PI)-.10+.016*Math.sin(T*5.4),rz:.13*Math.cos(u*Math.PI)}:{x:40};}};

for(let i=0;i<3;i++)IDLE['den'+i]=T=>({rz:.016*Math.sin(T*.9+i*1.7),rx:.007*Math.sin(T*.7+i)});for(let i=0;i<9;i++)IDLE['bao'+i]=T=>({rz:.075*Math.sin(T*1.25+i*1.9),ry:.22*Math.sin(T*.8+i*2.3)});
const S={ok:false,ready:null,room:'base',puff:{},out:{},cv:null,g:null,parts:{},order:[],host:null,view:'room',W:0,H:0,dpr:1,T:0,
 mood:{dark:0,lamp:0},moodG:{dark:0,lamp:0},hot:null,ptr:{x:.5,y:.5,in:false},pan:0,panG:0,cam:null,camG:null,packs:[],bits:[],acts:[],M:{},rev:1,party:0,partyG:0,run:false,vis:false,last:0,idle:0,intro:0,data:null,tex:{},dec:{},fw:[],snow:0,on:{},labels:()=>null,dirty:{},season:''};
const F={};                     /* các hàm nội bộ */
/* ---- tải và mở gói ---- */
F.unpack=async buf=>{const ds=new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('deflate-raw')));const a=new Uint8Array(await ds.arrayBuffer()),n=new DataView(a.buffer).getUint32(0,true),h=JSON.parse(new TextDecoder().decode(a.subarray(4,4+n)));let p=4+n;
 const col=(cnt,bytes)=>{const o=new Int32Array(cnt);if(bytes===1){let v=0;for(let i=0;i<cnt;i++){v=(v+a[p+i])&255;o[i]=v>127?v-256:v;}p+=cnt;return o;}let v=0;for(let i=0;i<cnt;i++){const z=a[p+i]|a[p+cnt+i]<<8|a[p+2*cnt+i]<<16;v+=(z>>>1)^-(z&1);o[i]=v;}p+=cnt*3;return o;};
 const nv=h.nv,px=col(nv,3),py=col(nv,3),pz=col(nv,3),u=col(nv,3),w=col(nv,3),nx=col(nv,1),ny=col(nv,1),nz=col(nv,1),cr=col(nv,1),cg=col(nv,1),cb=col(nv,1),ix=col(h.ni,3);
 const vb=new ArrayBuffer(nv*16),i16=new Int16Array(vb),u16=new Uint16Array(vb),i8=new Int8Array(vb),u8=new Uint8Array(vb);
 for(let i=0;i<nv;i++){i16[i*8]=px[i];i16[i*8+1]=py[i];i16[i*8+2]=pz[i];u16[i*8+4]=u[i];u16[i*8+5]=w[i];i8[i*16+12]=nx[i];i8[i*16+13]=ny[i];i8[i*16+14]=nz[i];u8[i*16+6]=cr[i];u8[i*16+7]=cg[i];u8[i*16+15]=cb[i];}
 return {h:h,vb:vb,ix:new Uint32Array(ix)};};
F.get=async(bases,f)=>{let e;for(const b of bases){try{const r=await fetch(b+f+VER27);if(r.ok)return r;}catch(x){e=x;}}throw e||new Error('không tải được '+f);};
F.prog=(v,f)=>{const g=S.g,p=g.createProgram();[[g.VERTEX_SHADER,v],[g.FRAGMENT_SHADER,f]].forEach(q=>{const s=g.createShader(q[0]);g.shaderSource(s,q[1]);g.compileShader(s);if(!g.getShaderParameter(s,g.COMPILE_STATUS))throw new Error('room shader '+g.getShaderInfoLog(s));g.attachShader(p,s);});g.linkProgram(p);if(!g.getProgramParameter(p,g.LINK_STATUS))throw new Error(g.getProgramInfoLog(p));
 const u={},n=g.getProgramParameter(p,g.ACTIVE_UNIFORMS);for(let i=0;i<n;i++){const a=g.getActiveUniform(p,i);u[a.name.replace('[0]','')]=g.getUniformLocation(p,a.name);}return {p:p,u:u};};
F.texture=(src,raw)=>{const g=S.g,t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,false);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);g.pixelStorei(g.UNPACK_COLORSPACE_CONVERSION_WEBGL,g.NONE);
 g.texImage2D(g.TEXTURE_2D,0,raw?g.RGBA8:g.SRGB8_ALPHA8,g.RGBA,g.UNSIGNED_BYTE,src);g.generateMipmap(g.TEXTURE_2D);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);
 const x=g.getExtension('EXT_texture_filter_anisotropic');if(x)g.texParameterf(g.TEXTURE_2D,x.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(8,g.getParameter(x.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));return t;};
F.img=async(b,f)=>{const r=await F.get(b,f),bl=await r.blob();try{return await createImageBitmap(bl,{colorSpaceConversion:'none',premultiplyAlpha:'none'});}catch(e){const i=new Image();i.src=URL.createObjectURL(bl);await i.decode();return i;}};
F.boot=async(bases,room)=>{
 S.bases=bases;S.cv=document.createElement('canvas');S.cv.className='room27';S.cv.setAttribute('aria-hidden','true');
 const g=S.g=S.cv.getContext('webgl2',{antialias:true,alpha:true,premultipliedAlpha:true,powerPreference:'default'});if(!g||!('DecompressionStream' in window))throw new Error('no webgl2');
 S.P={l:F.prog(VSP,FSL),p:F.prog(VSP,FSP),m:F.prog(VS,FS),k:F.prog(VSK,FSK),g:F.prog(VSG,FSG),b:F.prog(VSB,FSB)};
 const k=document.createElement('canvas');k.width=k.height=2;S.tex.F=F.texture(k);const kx=k.getContext('2d');kx.fillStyle='#808080';kx.fillRect(0,0,2,2);S.tex.O=F.texture(k,true);kx.fillStyle='#FFFFFF';kx.fillRect(0,0,2,2);S.tex.W=F.texture(k);
 await F.pack(room||'base').then(p=>{S.room=p.name;},e=>{if(!room||room==='base')throw e;return F.pack('base');});S.meta=S.packs[0].meta;await F.pack('icons').catch(e=>console.warn('icons',e.message));
 S.qvao=g.createVertexArray();g.bindVertexArray(S.qvao);const qb=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,qb);g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);
 S.gvao=g.createVertexArray();g.bindVertexArray(S.gvao);S.gb=g.createBuffer();S.pvao=g.createVertexArray();S.pb=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,S.gb);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,4,g.FLOAT,false,32,0);g.enableVertexAttribArray(1);g.vertexAttribPointer(1,4,g.FLOAT,false,32,16);
 g.bindVertexArray(S.pvao);g.bindBuffer(g.ARRAY_BUFFER,S.pb);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,3,g.FLOAT,false,36,0);g.enableVertexAttribArray(1);g.vertexAttribPointer(1,2,g.FLOAT,false,36,12);g.enableVertexAttribArray(2);g.vertexAttribPointer(2,4,g.FLOAT,false,36,20);g.bindVertexArray(null);
 F.wire();S.ok=true;F.applyData();F.layout();return true;};
/* một gói = lưới + các lớp ánh sáng. Phòng thường ngày là gói 'base'; dịp lễ thì thêm một gói đồ trang trí,
   hoặc thay hẳn bằng căn phòng riêng của dịp đó (gói có meta.room, lửa lò sưởi nằm ở lớp flash) */
F.pack=async name=>F.join(await F.fetch(name));
F.fetch=async name=>{
 const b=S.bases,im=q=>F.img(b,name+'-'+q+'.webp'),mesh=await F.get(b,name+'.bin').then(q=>q.arrayBuffer()).then(F.unpack),g=S.g,m=mesh.h,LY=m.icon?['amb']:m.layers||(m.room?['amb','night','lamp','flash']:['amb','sun','night','lamp']),key={amb:'A',sun:'S',night:'N',lamp:'L',flash:'F'};['fire','flame','steam','fizz'].forEach(k=>{if(m[k]&&!m[k].length)m[k]=null;});
 const p={name:name,meta:m,own:[],tex:{A:S.tex.F,S:S.tex.F,N:S.tex.F,L:S.tex.F,F:S.tex.F,O:S.tex.O,C:S.tex.W}},put=(k,i)=>{p.tex[k]=F.texture(i);p.own.push(k);};if(name==='base')p.src=mesh.vb;
 await Promise.all(LY.map(q=>im(q).then(i=>put(key[q],i))).concat(m.col?[im('col').then(i=>put('C',i))]:[]));
 p.vao=g.createVertexArray();g.bindVertexArray(p.vao);p.vb=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,p.vb);g.bufferData(g.ARRAY_BUFFER,mesh.vb,g.STATIC_DRAW);
 g.enableVertexAttribArray(0);g.vertexAttribPointer(0,3,g.SHORT,true,16,0);g.enableVertexAttribArray(1);g.vertexAttribPointer(1,2,g.UNSIGNED_SHORT,true,16,8);g.enableVertexAttribArray(2);g.vertexAttribPointer(2,3,g.BYTE,true,16,12);g.enableVertexAttribArray(3);g.vertexAttribPointer(3,2,g.UNSIGNED_BYTE,true,16,6);g.enableVertexAttribArray(4);g.vertexAttribPointer(4,1,g.UNSIGNED_BYTE,true,16,15);
 p.ib=g.createBuffer();g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,p.ib);g.bufferData(g.ELEMENT_ARRAY_BUFFER,mesh.ix,g.STATIC_DRAW);g.bindVertexArray(null);return p;};
/* đưa một gói vào phòng; phòng thì đứng đầu danh sách */
F.join=p=>{const m=p.meta;
 m.parts.forEach(q=>{const wall=q.lo[1]>1.3&&q.lo[2]<.06;S.parts[q.n]={n:q.n,pk:p,i:q.i,c:q.c,lo:q.lo,hi:q.hi,g:q.g,wall:wall,bk:/^book\d$/.test(q.n)?+q.n.slice(4):-1,pv:PV[q.n]||(m.pivot||{})[q.n]||[(q.lo[0]+q.hi[0])/2,wall?(q.lo[1]+q.hi[1])/2:q.lo[1],wall?0:(q.lo[2]+q.hi[2])/2],h:0,tint:[1,1,1],show:!m.icon,icon:!!m.icon,follow:FOLLOW[q.n],root:q.n,metal:METAL[q.n]||[0,0,0]};p.parts=(p.parts||[]).concat(q.n);S.order.push(q.n);if(m.alt&&m.alt[q.n])S.parts[q.n].show=false;});
 const root=n=>{let k=n,i=0;while(S.parts[k]&&S.parts[k].follow&&i++<4)k=S.parts[k].follow;return k;};Object.keys(m.follow||{}).forEach(n=>{S.parts[n].follow=m.follow[n];});S.order.forEach(n=>{S.parts[n].root=root(n);});
 if(p.name==='base'||m.room)S.packs.unshift(p);else S.packs.push(p);return p;};
F.drop=p=>{const g=S.g;(p.parts||[]).forEach(n=>{delete S.parts[n];S.order.splice(S.order.indexOf(n),1);delete S.dec[n];delete S.M[n];});p.own.forEach(k=>g.deleteTexture(p.tex[k]));g.deleteBuffer(p.vb);g.deleteBuffer(p.ib);g.deleteVertexArray(p.vao);S.packs=S.packs.filter(q=>q!==p);};
const METAL={digit0:[1.0,.66,.20],digit1:[1.0,.66,.20],digit2:[1.0,.66,.20],digit3:[1.0,.66,.20],coin:[1.0,.72,.26],cup:[1.0,.70,.24],treestar:[1.0,.72,.26],digit38:[1.0,.66,.20],digit39:[1.0,.66,.20],bongvang:[1.0,.70,.42],archgold:[1.0,.68,.22],disco:[.86,.90,1.0],discorod:[1.0,.72,.26],rays:[1.0,.70,.22],wallstars:[1.0,.74,.30],flakes:[1.0,.74,.28],cakestand:[1.0,.74,.30],scope:[.95,.72,.30]};
/* mặc áo cho dịp lễ: đổi phòng nếu dịp đó có phòng riêng, rồi thêm gói trang trí (nếu có). Đang tải thì phòng cũ vẫn đứng đó */
F.fest=async(name,room)=>{
 room=room||'base';const key=room+'/'+(name||'');if(!S.ok||S.dress===key)return;S.dress=key;const g=S.g,late=()=>S.dress!==key;
 S.packs.filter(p=>!p.meta.icon&&p!==S.packs[0]).forEach(p=>{F.drop(p);(p.meta.hide||[]).forEach(n=>{if(S.parts[n])S.parts[n].show=true;});});if(S.occT){g.deleteTexture(S.occT);S.occT=null;}S.packs[0].tex.O=S.tex.O;S.packs[0].occ=2;S.fest=null;
 if(S.room!==room){try{const p=await F.fetch(room);if(late()){F.drop(p);return;}F.drop(S.packs[0]);F.join(p);S.room=room;S.meta=p.meta;S.dec={};S.puff={};S.out={};S.hot=null;S.sec=-1;if(S.flashT){S.flashT=0;F.flashLayer();}}catch(e){console.warn('Căn phòng',room,e&&e.message);}}
 if(S.packs[0].meta.room)S.fest=S.packs[0];
 if(name){try{const [p,O]=await Promise.all([F.fetch(name),F.img(S.bases,name+'-occ.webp')]);if(late()){F.drop(p);return;}F.join(p);S.occT=S.packs[0].tex.O=F.texture(O,true);S.packs[0].occ=p.meta.occ||2;(p.meta.hide||[]).forEach(n=>{if(S.parts[n])S.parts[n].show=false;});S.fest=p;}catch(e){console.warn('Bộ trang trí',name,e&&e.message);}}
 F.applyData();F.wake();};
/* Sơn lại phòng ngày thường cho những dịp nhỏ: thay đúng màu sơn tường, vải rèm, nệm bệ cửa sổ ngay trên đỉnh lưới.
   Ánh sáng nướng tách khỏi màu nên bóng đổ vẫn khớp. c = [sọc tường 1, sọc tường 2, rèm, nệm]; không truyền gì thì trả màu gốc */
const SON=['#55A4F8','#4A99F0','#FFC83A','#FF8067'],b3=h=>hexl(h).map(v=>Math.round(255*Math.sqrt(v)));
F.paint=c=>{const p=S.packs[0],k=c?c.join():'';if(!p||!p.src||(p.son||'')===k)return;p.son=k;const v=new Uint8Array(p.src.slice(0)),g=S.g;
 if(c){const a=SON.map(b3),b=c.map(b3);for(let i=6;i<v.length;i+=16)for(let j=0;j<4;j++){const q=a[j];if(Math.abs(v[i]-q[0])<3&&Math.abs(v[i+1]-q[1])<3&&Math.abs(v[i+9]-q[2])<3){v[i]=b[j][0];v[i+1]=b[j][1];v[i+9]=b[j][2];break;}}}
 g.bindBuffer(g.ARRAY_BUFFER,p.vb);g.bufferSubData(g.ARRAY_BUFFER,0,v);F.wake();};
/* lớp ánh sáng hắt từ cửa sổ (pháo hoa) chỉ tải khi cần */
F.flashLayer=()=>{if(S.flashT)return;S.flashT=1;S.packs.filter(p=>!p.meta.icon&&!p.meta.room).forEach(p=>F.img(S.bases,p.name+'-flash.webp').then(i=>{p.tex.F=F.texture(i);p.own.push('F');}).catch(()=>{}));};
/* ---- máy ảnh ---- */
F.goal=()=>{
 const a=S.W/Math.max(1,S.H),v=S.view;
 if(v==='room'||(v==='tour'&&!S.tour)){const fov=21*RAD,tall=S.opt&&S.opt.tall,Hc=tall?Math.max(3.72,8.75/a):3.72,wd=Hc*a,mx=Math.max(0,4.32-wd/2);S.panMax=mx;const px=(S.ptr.x-.5),py=(S.ptr.y-.5);
  const cx=clamp((mx>0?(S.opt&&S.opt.cx!==undefined?S.opt.cx:-.36):0)+S.panG,-mx,mx);
  if(S.zoom){const b=F.box(S.zoom),c=[(b.lo[0]+b.hi[0])/2,(b.lo[1]+b.hi[1])/2,(b.lo[2]+b.hi[2])/2],k=.62;return {t:[mixv(cx,c[0],k),mixv(1.6,c[1],k),mixv(.25,c[2],k)],d:Hc/2/Math.tan(fov/2)*.50,yaw:0,el:8*RAD,f:fov};}
  return {t:[cx+px*.22,1.635+(tall?(Hc-3.72)*.42:0)-py*.08,.25],d:Hc/2/Math.tan(fov/2)*(1+.0),yaw:px*7.5*RAD,el:(8.6-py*3.2)*RAD,f:fov};}
 if(v==='tour'&&S.tour)return S.tour;
 const o=F.box(v),fov=24*RAD,h=o.hi[1]-o.lo[1],w=Math.max(o.hi[0]-o.lo[0],(o.hi[2]-o.lo[2])*.7),fit=Math.max(h/2*1.24,w/2/a*1.22,(o.hi[2]-o.lo[2])/2*Math.sin(((OBJ[v]||{}).el||12)*RAD)*1.24)*((OBJ[v]||{}).k||1),px=S.ptr.in?(S.ptr.x-.5):0,py=S.ptr.in?(S.ptr.y-.5):0;
 return {t:[(o.lo[0]+o.hi[0])/2,(o.lo[1]+o.hi[1])/2-h*.02,(o.lo[2]+o.hi[2])/2],d:fit/Math.tan(fov/2)+(o.hi[2]-o.lo[2])*.4,yaw:((OBJ[v]||{}).yaw||-16)*RAD+px*34*RAD,el:((OBJ[v]||{}).el||12)*RAD-py*16*RAD,f:fov};};
/* góc nhìn riêng của từng món khi đứng một mình ở đầu trang */
const OBJ={board:{yaw:-10,el:6},calendar:{yaw:-16,el:6},cork:{yaw:-14,el:6,k:.93},notebook:{yaw:-10,el:56,k:.80},paper:{yaw:-14,el:58,k:.88},laptop:{yaw:-20,el:18},phone:{yaw:-18,el:12},piggy:{yaw:-10,el:12},binders:{yaw:-20,el:10},books:{yaw:-20,el:10},lamp:{yaw:-14,el:10},cat:{yaw:-8,el:18},globe:{yaw:-10,el:12},clock:{yaw:-12,el:6},cap:{yaw:-16,el:20},house:{yaw:4,el:16},gear:{yaw:4,el:8},shield:{yaw:4,el:6},bulb:{yaw:2,el:6},glass:{yaw:2,el:4}};
F.names=v=>v==='books'?S.order.filter(n=>/^book\d$/.test(n)&&S.parts[n].show):S.order.filter(n=>S.parts[n].root===v&&(S.parts[n].show||S.parts[n].icon));
F.box=v=>{const lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];F.names(v).forEach(n=>{const p=S.parts[n];if(!p)return;for(let i=0;i<3;i++){lo[i]=Math.min(lo[i],p.lo[i]);hi[i]=Math.max(hi[i],p.hi[i]);}});return {lo:lo,hi:hi};};
F.step=(c,G,dt)=>{const k=1-Math.exp(-dt*S.camK);['d','yaw','el','f'].forEach(n=>{c[n]+=(G[n]-c[n])*k;});for(let i=0;i<3;i++)c.t[i]+=(G.t[i]-c.t[i])*k;return Math.abs(G.d-c.d)+Math.abs(G.yaw-c.yaw)*4+Math.abs(G.el-c.el)*4+Math.abs(G.t[0]-c.t[0])+Math.abs(G.t[1]-c.t[1])+Math.abs(G.t[2]-c.t[2]);};
F.vp=()=>{const c=S.cam,ce=Math.cos(c.el),e=[c.t[0]+c.d*Math.sin(c.yaw)*ce,c.t[1]+c.d*Math.sin(c.el),c.t[2]+c.d*Math.cos(c.yaw)*ce];S.eye=e;S.V=lookAt(e,c.t);S.Pm=persp(c.f,S.W/Math.max(1,S.H),Math.max(.2,c.d-9),c.d+12);S.VP=mul(S.Pm,S.V);};
F.project=p=>{const m=S.VP,w=m[3]*p[0]+m[7]*p[1]+m[11]*p[2]+m[15];return [(m[0]*p[0]+m[4]*p[1]+m[8]*p[2]+m[12])/w*.5+.5,.5-(m[1]*p[0]+m[5]*p[1]+m[9]*p[2]+m[13])/w*.5];};
F.ray=(x,y)=>{const c=S.cam,z=norm([S.eye[0]-c.t[0],S.eye[1]-c.t[1],S.eye[2]-c.t[2]]),r=norm(cross([0,1,0],z)),u=cross(z,r),h=Math.tan(c.f/2),a=S.W/S.H,nx=(x*2-1)*h*a,ny=(1-y*2)*h;return norm([-z[0]+r[0]*nx+u[0]*ny,-z[1]+r[1]*nx+u[1]*ny,-z[2]+r[2]*nx+u[2]*ny]);};
F.pick=(x,y)=>{if(!S.VP)return null;const d=F.ray(x,y),e=S.eye;let best=1e9,hit=null;S.order.forEach(n=>{if(SKIP[n]||!S.parts[n].show)return;const p=S.parts[n];let t0=0,t1=1e9;for(let i=0;i<3;i++){const inv=1/(d[i]||1e-9);let a=(p.lo[i]-.012-e[i])*inv,b=(p.hi[i]+.012-e[i])*inv;if(a>b){const q=a;a=b;b=q;}t0=Math.max(t0,a);t1=Math.min(t1,b);}if(t0<=t1&&t0<best){best=t0;hit=n;}});return hit;};
/* con số bóng bay: ba số đầu đúc sẵn, số cuối có vài bản cho những năm sau */
F.year=y=>{const t=String(y),ok=t.slice(0,3)==='202'&&'789'.includes(t[3]);['0','1','2'].forEach(i=>Room27.show('digit'+i,ok));[['digit3','7'],['digit38','8'],['digit39','9']].forEach(q=>Room27.show(q[0],ok&&t[3]===q[1]));F.wake();};
/* mặt có chữ, có số: đốm sáng lướt qua thật nhẹ để vẫn đọc được */
const QUIET={board:1,cork:1,calendar:1,slip:1,paper:1,notebook:1,laptop:1,phone:1,clock:1};
const SKIP={shutterL:1,shutterR:1,lan:1,khinh:1,vonghong:1,wallstars:1,discorod:1,shell:1,floor:1,rug:1,window:1,curtainL:1,curtainR:1,rod:1,wire:1,bulbs:1,shelf:1,cable:1,confetti:1,switch:1,sleigh:1,flakes:1,sillsnow:1,mantelfir:1,winlights:1};
const KEYR=n=>n&&S.parts[n]?S.parts[n].root:n, KEY=n=>!n?null:/^book\d$/.test(n)?'books':KEYR(n);
/* ---- ánh sáng ---- */
F.light=()=>{
 const d=S.now?S.now():new Date(),h=S.hour!==undefined&&S.hour!==null?S.hour:d.getHours()+d.getMinutes()/60+d.getSeconds()/3600,dk=Math.max(S.mood.dark,S.party*.80),lm=Math.max(S.mood.lamp,S.party),up=6.1,dn=17.7;
 const day=ss(up-.7,up+.6,h)*(1-ss(dn-.35,dn+.75,h)),gold=day*(1-ss(0,2.1,Math.min(h-up+.5,dn+.5-h))),sc=S.meta.sc,L=S.lit={h:h,day:day,gold:gold};
 const warm=[1,mixv(1,.74,gold),mixv(1,.50,gold)],full=1-dk;
 L.A=[mixv(1.0,1.0,day),mixv(.93,1,day),mixv(.82,1,day)].map((v,i)=>v*sc.amb*(mixv(.94,1,day))*(full+dk*[.085,.105,.165][i]));
 L.S=warm.map(v=>v*sc.sun*day*(1-.86*dk)*(.72+.28*(1-gold)));
 L.N=[1,1,1].map((v,i)=>v*sc.night*(1.05*dk*mixv(1,[2.7,2.1,1.25][i],day)+.12*full*(1-day)));
 L.L=[1,1,1].map(v=>v*sc.lamp*lm*1.2);L.lamp=lm;L.dk=dk;
 const e1=mixv(.98,.16,dk),fl=S.flash||[0,0,0];L.E0=[.42,.33,.28].map(v=>v*mixv(1,.25,dk));L.E1=[e1,e1*1.02,e1*1.10];L.Ew=[0,1,2].map(i=>(day*[1,.98,.92][i]*3.4+(1-day)*[.35,.45,.9][i]*(.5+dk))*(1-.35*dk)+fl[i]*5);
 const f=S.flash||[0,0,0];L.F=f.map(v=>v*sc.flash);
 /* căn phòng riêng của dịp lễ: nhuộm ánh sáng nền; lửa lò sưởi (nếu có) là nguồn sáng sống, bập bùng theo nhiễu, bùng lên khi thêm củi */
 L.disco=0;L.foil=0;if(S.meta.room){const q=S.grade||{},T=S.T,k=ss(.12,.5,dk),t=RM27()?0:1,by=(v,w)=>v.map((x,i)=>x*mixv(1,Array.isArray(w)?w[i]:w,k));if(q.amb)L.A=by(L.A,q.amb);if(q.night)L.N=by(L.N,q.night);
  L.L=L.L.map((v,i)=>v*(Array.isArray(q.lamp)?q.lamp[i]:q.lamp||1)*(1+(S.meta.flame?t*.02*Math.sin(T*9.3):0)));L.disco=(q.disco||0)*k;L.foil=(q.foil||0)*k;
  if(S.meta.fire){const pk=Math.exp(-Math.max(0,T-(S.poke||-99))*1.5),fk=S.fire=(1+t*(.085*Math.sin(T*7.1)*Math.sin(T*2.3+1)+.060*Math.sin(T*11.7+2)*Math.sin(T*3.7)+.045*Math.sin(T*1.7))+t*pk*.75)*mixv(.45,1,k);L.F=[1,1,1].map(v=>v*sc.flash*(q.fire||1)*fk);L.E0=L.E0.map((v,i)=>v+[.20,.075,.02][i]*fk*k);}
  else if(q.flash)L.F=L.F.map(v=>v*q.flash);}
 const mix3=(a,b,t)=>a.map((v,i)=>mixv(v,b[i],t)),hx=hexl;
 let z=mix3(hx('#070B22'),hx('#1E93F5'),day),m=mix3(hx('#16204F'),hx('#7FD2FF'),day),b=mix3(hx('#38427F'),hx('#E4FAFF'),day);
 const gd=Math.max(ss(0,.8,gold),3.6*day*(1-day));/* rạng đông và hoàng hôn: trời hồng cam đậm nhất lúc nửa ngày nửa đêm */z=mix3(z,hx('#5B63CE'),gd*.85);m=mix3(m,hx('#FF8478'),gd*.92);b=mix3(b,hx('#FFC55E'),gd);if(S.sky){const k=day*.92,c=S.sky.map(hx);z=mix3(z,c[0],k);m=mix3(m,c[1],k);b=mix3(b,c[2],k);}L.s=[z,m,b];
 const p=clamp((h-up)/(dn-up),0,1);L.sun=[.10+.80*p,.14+.72*Math.sin(Math.PI*p),.058,day];L.sunC=mix3([1,.95,.82],[1,.56,.28],gold);
 const q=((h-dn+24)%24)/(24-dn+up);L.moon=[.12+.76*clamp(q,0,1),.34+.42*Math.sin(Math.PI*clamp(q,0,1)),S.moonPhase===undefined?Math.PI:S.moonPhase,1];
 /* sân khấu: dìm cả phòng xuống để đèn rọi nổi lên */
 if(S.dim>0){const q=1-S.dim;['A','S','N','L','E0','E1','Ew'].forEach(k=>{L[k]=L[k].map(v=>v*q);});L.lamp*=q;L.disco*=mixv(1,q,.62);if(S.meta.fire)L.F=L.F.map(v=>v*mixv(1,q,.55));}};
/* ---- tư thế của từng mảnh trong khung hình này ---- */
F.mat=(o,q)=>{if(o.ax){const [x,y,z]=o.ax,c=Math.cos(o.an),s=Math.sin(o.an),k=1-c,m=[c+x*x*k,y*x*k+z*s,z*x*k-y*s,0,x*y*k-z*s,c+y*y*k,z*y*k+x*s,0,x*z*k+y*s,y*z*k-x*s,c+z*z*k,0,0,0,0,1];for(let i=0;i<3;i++)m[12+i]=q[i]+(o[['x','y','z'][i]]||0)-(m[i]*q[0]+m[4+i]*q[1]+m[8+i]*q[2]);return new Float32Array(m);}const cx=Math.cos(o.rx||0),sx=Math.sin(o.rx||0),cy=Math.cos(o.ry||0),sy=Math.sin(o.ry||0),cz=Math.cos(o.rz||0),sz=Math.sin(o.rz||0),X=o.sx||1,Y=o.sy||1,Z=o.sz||1;
 const m=[(cy*cz)*X,(cy*sz)*X,-sy*X,0,(sx*sy*cz-cx*sz)*Y,(sx*sy*sz+cx*cz)*Y,(sx*cy)*Y,0,(cx*sy*cz+sx*sz)*Z,(cx*sy*sz-sx*cz)*Z,(cx*cy)*Z,0,0,0,0,1];
 for(let i=0;i<3;i++)m[12+i]=q[i]+(o[['x','y','z'][i]]||0)-(m[i]*q[0]+m[4+i]*q[1]+m[8+i]*q[2]);return new Float32Array(m);};
F.poses=()=>{const T=S.T,A={};S.acts=S.acts.filter(a=>{const d=ACT[a.k];if(!d||T-a.t>d.d)return false;const o=d.f(T-a.t);for(const n in o)A[n]=Object.assign(A[n]||{},o[n]);return true;});
 const still=RM27(),M={};
 const get=n=>{if(M[n])return M[n];const p=S.parts[n],o={},id=!still&&IDLE[n]&&S.view!=='books'?IDLE[n](T,S):null,ac=S.pose&&S.pose[n]?Object.assign({},A[n],S.pose[n]):A[n];
  ['x','y','z','rx','ry','rz'].forEach(k=>{o[k]=(id&&id[k]||0)+(ac&&ac[k]||0);});['sx','sy','sz'].forEach(k=>{o[k]=(id&&id[k]||1)*(ac&&ac[k]||1);});
  if(id&&id.ax){o.ax=id.ax;o.an=id.an;}if(ac&&ac.ax){o.ax=ac.ax;o.an=ac.an;}
  const h=p.h;if(h>.001){if(p.wall){if(!p.follow)o.z+=h*.045;}else if(p.bk>=0){o.z+=h*.085;o.y+=h*.012;o.rx+=h*.05;}}
  if(p.bk>=0){const a=S.parts['book'+(p.bk+1)],b=S.parts['book'+(p.bk-1)];if(a&&a.show)o.rz+=a.h*.045;if(b&&b.show)o.rz-=b.h*.045;}
  let m=F.mat(o,p.pv);const up=p.follow&&S.parts[p.follow];if(up)m=mul(get(p.follow),m);return M[n]=m;};
 S.order.forEach(n=>{if(S.parts[n].show||S.parts[n].root===S.view)get(n);});S.M=M;return S.acts.length>0;};
F.act=(k,force)=>{if(!ACT[k]||(!force&&S.acts.some(a=>a.k===k)))return;if(force)S.acts=S.acts.filter(a=>a.k!==k);S.acts.push({k:k,t:S.T});if(k==='globe')S.spinV=9;if(k==='hearth')S.poke=S.T;if(k==='cake')S.sparkT=S.T;if(k==='disco')S.discoV=Math.max(S.discoV||0,.9);(S.meta.flame||[]).forEach(q=>{if(q[4].replace('jar','')===k)S.puff[q[4]]=S.T;});if(k==='mai'&&!RM27()){const m=S.parts.mai;for(let i=0;i<38;i++){const a=Math.random()*6.283,q=.72*Math.sqrt(Math.random());S.bits.push({x:m.pv[0]+Math.cos(a)*q,y:m.lo[1]+1.0+Math.random(),z:m.pv[2]+.05+Math.abs(Math.sin(a))*.32,vx:(Math.random()-.5)*.6,vy:-.05,vz:.12,a:a,b:0,va:(Math.random()-.5)*4,vb:2+Math.random()*3,s:.016+Math.random()*.010,r:.9,c:[[1.1,.68,.04],[1.15,.82,.16]][i%2],k:1,f:1.7});}}if(k==='tree'){const tr=S.parts.tree,tk=(tr.hi[1]-tr.lo[1])/1.31;S.twk=S.T;if(!RM27())for(let i=0;i<26;i++){const a=Math.random()*6.283,h=Math.random(),q=(.36*(1-h)+.05)*tk,st=Math.random()<.35;S.bits.push({x:tr.pv[0]+Math.cos(a)*q,y:tr.lo[1]+(.295+h*1.1)*tk,z:tr.pv[2]+Math.abs(Math.sin(a))*q+.05,vx:Math.cos(a)*.35,vy:.15+Math.random()*.3,vz:.10,a:a,b:0,va:(Math.random()-.5)*3,vb:st?3:0,s:st?.020:.012+Math.random()*.010,r:1,c:st?[1.3,.86,.22]:[1.12,1.14,1.18],k:st?5:3,f:1.9});}}F.wake();};
F.digits=()=>['digit0','digit1','digit2'].concat(['digit3','digit38','digit39'].filter(n=>S.parts[n]&&S.parts[n].show)).forEach((n,i)=>setTimeout(()=>F.act(n),i*120));
/* thổi tắt một cụm nến: khói bay lên, lát sau lửa tự bén lại */
F.blow=k=>{(S.meta.flame||[]).forEach(q=>{if(q[4].replace('jar','')===k&&F.lit(q,0)>.9)S.out[q[4]]=S.T;});F.wake();};
/* ---- đèn rọi ---- S.spotG = {at,from,ang,k,col}: nơi đèn cần tới; S.spot đuổi theo, nên chùm sáng quét từ món này sang món kia */
F.spotStep=dt=>{const G=S.spotG;if(!G){S.spot=null;return 0;}let c=S.spot;if(!c){c=S.spot={at:G.at.slice(),from:G.from.slice(),ang:G.ang*.12,k:0,col:G.col.slice()};}const q=1-Math.exp(-dt*(S.spotK||5)),q2=1-Math.exp(-dt*7.5);let m=0;
 for(let i=0;i<3;i++){const a=(G.at[i]-c.at[i])*q,b=(G.from[i]-c.from[i])*q;c.at[i]+=a;c.from[i]+=b;c.col[i]+=(G.col[i]-c.col[i])*q;m+=Math.abs(a)+Math.abs(b);}
 const x=(G.ang-c.ang)*q2,y=(G.k-c.k)*q2;c.ang+=x;c.k+=y;return m+Math.abs(x)*4+Math.abs(y)>.0006?1:0;};
F.shadow=()=>{const g=S.g,c=S.spot;if(!c||c.k<.004){S.SL=null;return;}
 if(!S.zb){const n=S.W*S.H>420000?2048:1024,t=g.createTexture();g.activeTexture(g.TEXTURE9);g.bindTexture(g.TEXTURE_2D,t);g.texStorage2D(g.TEXTURE_2D,1,g.DEPTH_COMPONENT24,n,n);[[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR],[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE],[g.TEXTURE_COMPARE_MODE,g.COMPARE_REF_TO_TEXTURE],[g.TEXTURE_COMPARE_FUNC,g.LEQUAL]].forEach(q=>g.texParameteri(g.TEXTURE_2D,q[0],q[1]));
  const f=g.createFramebuffer();g.bindFramebuffer(g.FRAMEBUFFER,f);g.framebufferTexture2D(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.TEXTURE_2D,t,0);g.drawBuffers([g.NONE]);g.readBuffer(g.NONE);g.bindFramebuffer(g.FRAMEBUFFER,null);S.zb={n:n,t:t,f:f,p:F.prog(VS,FSZ),c:F.prog(VSC,FSC)};
  const v=[];for(let i=0;i<=56;i++){const a=i/56*Math.PI*2;v.push(Math.cos(a),Math.sin(a),0,Math.cos(a),Math.sin(a),1);}S.zb.a=g.createVertexArray();g.bindVertexArray(S.zb.a);g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array(v),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,3,g.FLOAT,false,0,0);g.bindVertexArray(null);}
 const z=norm([c.at[0]-c.from[0],c.at[1]-c.from[1],c.at[2]-c.from[2]]),d=Math.hypot(c.at[0]-c.from[0],c.at[1]-c.from[1],c.at[2]-c.from[2]),LP=mul(persp(c.ang*2.16,1,1.1,d+2.6),lookAt(c.from,c.at));S.SL={z:z,d:d,LP:LP};
 const Z=S.zb,u=Z.p.u;g.bindFramebuffer(g.FRAMEBUFFER,Z.f);g.viewport(0,0,Z.n,Z.n);g.clear(g.DEPTH_BUFFER_BIT);g.enable(g.DEPTH_TEST);g.disable(g.BLEND);g.disable(g.CULL_FACE);g.enable(g.POLYGON_OFFSET_FILL);g.polygonOffset(2,4);g.useProgram(Z.p.p);g.uniformMatrix4fv(u.uVP,false,LP);g.uniform1f(u.uT,S.T);g.uniform1f(u.uS,S.meta.scale);
 S.packs.forEach(pk=>{g.bindVertexArray(pk.vao);pk.parts.forEach(n=>{const p=S.parts[n];if(!p||!p.show||n==='shell'||n==='floor'||n==='rug'||n==='confetti')return;g.uniformMatrix4fv(u.uM,false,S.M[n]||F.mat({},p.pv));F.sway(u,n,p);g.drawElements(g.TRIANGLES,p.c,g.UNSIGNED_INT,p.i*4);});});
 g.disable(g.POLYGON_OFFSET_FILL);g.bindFramebuffer(g.FRAMEBUFFER,null);g.bindVertexArray(null);};
F.sway=(u,n,p)=>{const g=S.g;if(n.slice(0,7)==='curtain')g.uniform4f(u.uSw,.022,p.hi[1]-.2,-1/(p.hi[1]-p.lo[1]),n==='curtainL'?0:2.1);else if(n==='flower')g.uniform4f(u.uSw,.012+.05*p.h,p.lo[1]+.42,1/(p.hi[1]-p.lo[1]),1.7);else if(n==='plant')g.uniform4f(u.uSw,.020+.05*p.h,p.lo[1]+.5,1/(p.hi[1]-p.lo[1]),1);else if(n==='balloons'||n==='bongtim'||n==='bongvang'){const q=S.parts.bongtim||p;g.uniform4f(u.uSw,.045,q.lo[1],1/(q.hi[1]-q.lo[1]),2.4);}else if(n==='flakes')g.uniform4f(u.uSw,.030,p.hi[1],-1/(p.hi[1]-p.lo[1]),1.1);else g.uniform4f(u.uSw,0,0,0,0);};
F.beam=()=>{const g=S.g,c=S.spot,L=S.SL;if(!L)return;const x=norm(cross([0,1,0],L.z)),y=cross(L.z,x),P=S.zb.c,u=P.u;g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE);g.depthMask(false);g.useProgram(P.p);g.bindVertexArray(S.zb.a);g.uniformMatrix4fv(u.uVP,false,S.VP);g.uniform3fv(u.uO,c.from);g.uniform3fv(u.uX,x);g.uniform3fv(u.uY,y);g.uniform3fv(u.uZ,L.z);g.uniform2f(u.uL,L.d*1.25,Math.tan(c.ang*.86));g.uniform3fv(u.uEye,S.eye);g.uniform4f(u.uC,c.col[0],c.col[1],c.col[2],.27*Math.min(1.6,c.k)*(S.beamK===undefined?1:S.beamK));g.uniform1f(u.uT,S.T);g.drawArrays(g.TRIANGLE_STRIP,0,114);g.depthMask(true);g.disable(g.BLEND);};
/* ---- lửa nến, lửa lò sưởi, khói, sương giá trên kính ----
   Mỗi ngọn có nhịp riêng nên không bao giờ lay cùng lúc. S.puff[món] = lúc bị lướt qua, S.out[món] = lúc bị thổi tắt (tự cháy lại sau 2,6 giây). */
const FLK=(i,T)=>1+.10*Math.sin(T*7.3+i*2.1)*Math.sin(T*3.1+i)+.06*Math.sin(T*13.7+i*5.3);
F.lit=(q,i)=>{const T=S.T,o=S.out[q[4]],e=o===undefined?9:T-o;if(e<2.6)return e<.12?1-e/.12:0;const u=clamp((e-2.6)/.45,0,1);return u*(1+.35*Math.sin(u*Math.PI));};
F.flames=()=>{
 const m=S.meta,g=S.g,V=S.V,T=RM27()?0:S.T,rt=[V[0],V[4],V[8]],up=norm([V[1]*.35,1,V[9]*.35]),v=[],add=(p,w,h,seed,k,lean,life)=>{[[-1,0],[1,0],[1,1],[-1,0],[1,1],[-1,1]].forEach(q=>{v.push(p[0]+rt[0]*q[0]*w+up[0]*q[1]*h,p[1]+rt[1]*q[0]*w+up[1]*q[1]*h,p[2]+rt[2]*q[0]*w+up[2]*q[1]*h,q[0],q[1],seed,k,lean,life);});};
 const wn=S.parts.window;if(wn&&S.snow){const x0=wn.lo[0]+.26,x1=wn.hi[0]-.26,y0=wn.lo[1]+.20,y1=wn.hi[1]-.10,z=.012;[[x0,y0],[x1,y0],[x1,y1],[x0,y0],[x1,y1],[x0,y1]].forEach(q=>{v.push(q[0],q[1],z,(q[0]-x0)/(x1-x0),(q[1]-y0)/(y1-y0),1,3,0,1);});}
 (m.fire||[]).forEach(f=>{const n=7,k=S.fire||1,pk=Math.exp(-Math.max(0,S.T-(S.poke||-99))*1.5);for(let j=0;j<2;j++)for(let i=0;i<n-j*2;i++){const c=n-j*2,t=(i+.5)/c*2-1,h=(.72+.28*Math.sin(T*(1.5+(i%3)*.45)+i*2.3+j*4))*(1-.46*t*t)*f[4]*(j?.70:1.02)*(.88+.12*k)*(1+.24*pk);add([f[0]+t*f[3]*.39,f[1]+(j?.012:.040),f[2]-.06+j*.13+.010*(i%3)],f[3]*(j?.205:.255),h,i*3.7+j*11,1,.12*Math.sin(T*1.3+i)-t*.20,1);}});
 (m.flame||[]).forEach((q,i)=>{if(q[4]==='sparkler'){const z=.150*q[3]*(1+.9*Math.exp(-Math.max(0,S.T-(S.sparkT||-99))*1.1));add([q[0],q[1]-z,q[2]+.02],z,z*2,i*3.1+1,4,0,1);return;}const e=S.T-(S.puff[q[4]]===undefined?-99:S.puff[q[4]]),lean=e<1.4&&T?.62*Math.exp(-3*e)*Math.cos(e*9+i)*(i%2?1:-1):0,b=F.lit(q,i),k=q[3];if(b>.01)add(q,.0235*k*(.75+.25*b),.112*k*b*(1+.05*Math.sin(T*2.1+i*1.7)),i*5.1+2,0,lean,b);
  const o=S.out[q[4]];if(o!==undefined&&T){const a=S.T-o;if(a>.06&&a<2.7)add(q,.085,.40*Math.min(1,.35+a*.6),i*2.3,2,.1,Math.min(1,(a-.06)*6)*(1-ss(1.5,2.7,a)));}});
 if(!v.length)return;const P=S.P.l;g.useProgram(P.p);g.bindVertexArray(S.pvao);g.bindBuffer(g.ARRAY_BUFFER,S.pb);g.bufferData(g.ARRAY_BUFFER,new Float32Array(v),g.DYNAMIC_DRAW);g.uniformMatrix4fv(P.u.uVP,false,S.VP);g.uniform1f(P.u.uT,T);g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA);g.depthMask(false);g.drawArrays(g.TRIANGLES,0,v.length/9);g.depthMask(true);g.disable(g.BLEND);};
/* quầng sáng của lửa, tàn lửa bay lên, hơi nóng trên cốc ca cao: chấm vào danh sách điểm sáng a */
F.warm=a=>{const m=S.meta,T=S.T,still=RM27(),h=(i,k)=>((Math.sin(i*12.9898+k*4.1)*43758.5453)%1+1)%1,dy=mixv(1,.45,S.lit.day*(1-S.lit.dk));
 (m.flame||[]).forEach((q,i)=>{if(q[4]==='sparkler'){const bo=Math.exp(-Math.max(0,T-(S.sparkT||-99))*1.1),fl=still?1:.82+.30*h(Math.floor(T*21)+i*7,3);a.push(q[0],q[1],q[2]+.05,.80*q[3]*(1+.5*bo),1,.74,.36,.30*fl*dy,q[0],q[1],q[2]+.04,.13*q[3],1,.93,.74,.75*fl);if(still)return;
   for(let j=0;j<10+Math.round(bo*26);j++){const sp=1.5+1.1*h(j,i+1),t=(h(j,i+2)+T*sp)%1,n=Math.floor(h(j,i+2)+T*sp),an=6.283*h(j+n*13,i+3),v=.10+.22*h(j+n*7,i+4),u=t*.75;a.push(q[0]+Math.cos(an)*v*u*(1+bo),q[1]+Math.sin(an)*v*u*(1+bo)-.42*u*u,q[2]+.05,.0075+.0060*h(j,i+5),1,.80,.42,(1-t)*(1-t)*1.5);}return;}const jar=/jar$/.test(q[4])?.42:1,b=Math.min(1,F.lit(q,i))*(still?1:FLK(i,T))*dy*jar,k=q[3];if(b<.02)return;a.push(q[0],q[1]+.050*k,q[2]+.05,.62*k,1,.54,.18,.31*b,q[0],q[1]+.048*k,q[2]+.03,.18*k,1,.70,.32,.32*b);});
 (m.fire||[]).forEach(f=>{const k=(S.fire||1)*dy;a.push(f[0],f[1]+.20,f[2]+.16,1.55,1,.40,.10,.40*k,f[0],f[1]+.10,f[2]+.10,.80,1,.52,.16,.34*k);if(still)return;const pk=Math.exp(-Math.max(0,T-(S.poke||-99))*.9),n=16+Math.round(pk*34);
  for(let i=0;i<n;i++){const sp=.24+.26*h(i,1),t=(h(i,2)+T*sp)%1,x=f[0]+(h(i,3)-.5)*f[3]*.86+Math.sin(T*(2+h(i,4)*3)+i)*.030*t,y=f[1]+.05+t*(f[4]*.92+pk*.30);a.push(x,y,f[2]+.05+.10*h(i,5),.010+.014*h(i,6),1,.62,.20,(1-t)*(.55+.45*Math.sin(T*(8+6*h(i,7))+i))*1.15);}});
 if(!still)(m.fizz||[]).forEach((q,i)=>{for(let j=0;j<9;j++){const t=(h(j,i+1)+T*(.22+.20*h(j,i+2)))%1;a.push(q[0]+(h(j,i+3)-.5)*.050+Math.sin(T*3+j)*.004,q[1]+.01+t*.15,q[2]+.01,.0055+.0050*h(j,i+4),1,.88,.55,(1-t)*.9);}});
 if(!still)(m.steam||[]).forEach(q=>{const p=S.parts.tea&&S.M.tea,ox=p?p[12]-0:0;for(let i=0;i<7;i++){const t=(i/7+T*.16)%1;a.push(q[0]+Math.sin(T*.9+i*1.9+t*4)*.022*(.3+t),q[1]+t*.27,q[2]+.01,.050+.115*t,.92,.88,.90,.15*Math.sin(Math.PI*Math.min(1,t*1.15))*(1-t)*dy);}});};
/* ---- vẽ một khung ---- */
F.draw=()=>{
 const g=S.g,P=S.P,L=S.lit,cv=S.cv,room=S.view==='room'||S.view==='tour';if(room)F.shadow();else S.SL=null;g.viewport(0,0,cv.width,cv.height);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);g.enable(g.DEPTH_TEST);g.disable(g.BLEND);g.disable(g.CULL_FACE);
 if(room){const u=P.k.u;g.useProgram(P.k.p);g.bindVertexArray(S.qvao);g.uniformMatrix4fv(u.uVP,false,S.VP);g.uniform4f(u.uB,-4.6,.7,-1.6,3.3);g.uniform1f(u.uZ,-.62);g.uniform1f(u.uAsp,3/2.6);
  g.uniform3fv(u.s0,L.s[0]);g.uniform3fv(u.s1,L.s[1]);g.uniform3fv(u.s2,L.s[2]);g.uniform3fv(u.uSunC,L.sunC);g.uniform4fv(u.uSun,L.sun);g.uniform4fv(u.uMoon,L.moon);g.uniform1f(u.uT,S.T);g.uniform1f(u.uDay,L.day);g.uniform1f(u.uExp,1.);g.uniform1f(u.uSnow,S.snow);g.uniform1f(u.uCity,S.city||0);g.uniform3fv(u.uFl,S.flash||[0,0,0]);g.uniform3fv(u.uHill,S.sky?hexl(S.sky[3]):[.10,.50,.13]);
  const f=new Float32Array(40),c=new Float32Array(30);S.fw.slice(0,10).forEach((w,i)=>{f.set([w.x,w.y,w.t,w.a],i*4);c.set(w.c,i*3);});g.uniform4fv(u.uFw,f);g.uniform3fv(u.uFc,c);g.drawArrays(g.TRIANGLE_STRIP,0,4);}
 else if(!S.noShade){const o=F.box(S.view),wl=o.lo[2]<.03&&o.lo[1]>1.2;g.disable(g.DEPTH_TEST);g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA);const u=P.b.u;g.useProgram(P.b.p);g.bindVertexArray(S.qvao);g.uniformMatrix4fv(u.uVP,false,S.VP);const y=o.lo[1]-(wl?(o.hi[1]-o.lo[1])*.10:.004);g.uniform4f(u.uC,(o.lo[0]+o.hi[0])/2,y,(o.lo[2]+o.hi[2])/2,0);g.uniform2f(u.uR,(o.hi[0]-o.lo[0])*.70,Math.max(.10,(o.hi[2]-o.lo[2])*.85));g.uniform4f(u.uCol,.09,.12,.28,S.mood.dark>.5?.55:.20);g.drawArrays(g.TRIANGLE_STRIP,0,4);g.enable(g.DEPTH_TEST);g.disable(g.BLEND);}
 const u=P.m.u;g.useProgram(P.m.p);[u.tA,u.tS,u.tN,u.tL,u.tF,u.tD0,u.tD1,u.tO,u.tC,u.tZ].forEach((q,i)=>g.uniform1i(q,i));
 if(S.SL){const c=S.spot,q=S.SL;g.uniform4f(u.uSp,c.from[0],c.from[1],c.from[2],c.k*q.d*q.d);g.uniform4f(u.uSd,q.z[0],q.z[1],q.z[2],Math.cos(c.ang));g.uniform4f(u.uSc,c.col[0],c.col[1],c.col[2],Math.cos(c.ang*.80));g.uniform3fv(u.uAt,c.at);g.uniform1f(u.uPen,.0042);g.uniform1i(u.uTap,(S.dk||1)<.7?8:20);g.uniformMatrix4fv(u.uLP,false,q.LP);g.activeTexture(g.TEXTURE9);g.bindTexture(g.TEXTURE_2D,S.zb.t);}else g.uniform4f(u.uSp,0,0,0,0);
 g.uniformMatrix4fv(u.uVP,false,S.VP);g.uniform1f(u.uT,S.T);g.uniform1f(u.uS,S.meta.scale);g.uniform3fv(u.uEye,S.eye);g.uniform3fv(u.uKey,norm([-.52,.66,.62]));g.uniform1f(u.uExp,room?1.08:1.12);g.uniform1f(u.uDk,room?L.dk:0);
 const obj=!room,A=obj?S.meta.sc.amb*mixv(1,.74,S.mood.dark):0,Z=[0,0,0];g.uniform3fv(u.cA,obj?[A,A,A]:L.A);g.uniform3fv(u.cS,obj?Z:L.S);g.uniform3fv(u.cN,obj?Z:L.N);g.uniform3fv(u.cL,obj?Z:L.L);g.uniform3fv(u.cF,obj?Z:L.F);
 g.uniform3fv(u.uE0,obj?[.42,.34,.30]:L.E0);g.uniform3fv(u.uE1,obj?[.95,.97,1.04]:L.E1);g.uniform3fv(u.uEw,obj?[3.2,3.2,3.1]:L.Ew);
 const bl=new Float32Array(64),bc=new Float32Array(48);S.meta.fairy.forEach((q,i)=>{if(i<16){bl.set([q[0],q[1],q[2],S.bulb?S.bulb(i,S.T)*Math.max(L.lamp,.55):L.lamp],i*4);bc.set(S.bulbC?S.bulbC(i):[1,.74,.38],i*3);}});g.uniform4fv(u.uBulb,bl);g.uniform3fv(u.uBulbC,bc);g.uniform4f(u.uLamp,S.meta.lamp[0],S.meta.lamp[1],S.meta.lamp[2],L.lamp);
 {const b=room&&S.meta.disco,k=b?L.disco||0:0;g.uniform4f(u.uDb,b?b[0]:0,b?b[1]:0,b?b[2]:0,k);g.uniform1f(u.uDa,S.discoA||0);g.uniform1f(u.uFoil,room?L.foil||0:0);g.uniform1f(u.uPal,S.grade&&S.grade.pale!==undefined?S.grade.pale:.15);   /* chỗ nắng gắt nhạt màu đi bao nhiêu */const c=S.discoC||DISCOC[0],v=new Float32Array(9);c.forEach((q,i)=>v.set(q,i*3));g.uniform3fv(u.uDc,v);}
 const only=room?null:F.names(S.view);
 S.packs.forEach(pk=>{g.bindVertexArray(pk.vao);['A','S','N','L','F'].forEach((k,i)=>{g.activeTexture(g.TEXTURE0+i);g.bindTexture(g.TEXTURE_2D,pk.tex[k]);});g.activeTexture(g.TEXTURE7);g.bindTexture(g.TEXTURE_2D,obj?S.tex.O:pk.tex.O);g.uniform1f(u.uOk,obj?2:pk.occ||2);g.activeTexture(g.TEXTURE8);g.bindTexture(g.TEXTURE_2D,pk.tex.C);
  (only||pk.parts).forEach(n=>{const p=S.parts[n];if(!p||p.pk!==pk||(!p.show&&!only))return;if(!S.M[n])S.M[n]=F.mat({},p.pv);const f=S.parts[p.root]||p;
   g.uniformMatrix4fv(u.uM,false,S.M[n]);
   g.uniform1f(u.uHot,room?(p.bk>=0?p.h:f.h)*(n==='hearth'?.18:1):0);g.uniform1f(u.uGloss,p.g);g.uniform3fv(u.uMetal,p.metal);g.uniform3fv(u.uTint,p.tint);g.uniform1f(u.uDs,QUIET[p.root]?.30:1);g.uniform1i(u.uKind,n==='bulbs'?1:n==='lamphead'?2:n==='disco'?3:/^den\d$/.test(n)?4:0);
   F.sway(u,n,p);
   const D=S.dec[n]||[];g.uniform1i(u.uND,D.length);g.uniform1f(u.uRev,n==='board'&&S.rev<1?S.rev:1);D.forEach((d,i)=>{g.activeTexture(g.TEXTURE5+i);g.bindTexture(g.TEXTURE_2D,d.tex);g.uniform3fv(F.ul('dO',i),d.f[0]);g.uniform3fv(F.ul('dU',i),d.f[1]);g.uniform3fv(F.ul('dV',i),d.f[2]);g.uniform4fv(F.ul('dR',i),d.r||[0,0,1,1]);g.uniform2f(F.ul('dE',i),d.alb,d.em||0);});
   g.drawElements(g.TRIANGLES,p.c,g.UNSIGNED_INT,p.i*4);
   if(n==='shell'&&(S.view==='tour'||(S.opt&&S.opt.tall))){const t=p.hi[1]*2;g.uniformMatrix4fv(u.uM,false,[1,0,0,0,0,-1,0,0,0,0,1,0,0,t-.002,0,1]);g.drawElements(g.TRIANGLES,p.c,g.UNSIGNED_INT,p.i*4);}});});
 if(room&&S.bits.length){const v=[];S.bits.forEach(b=>{const c=Math.cos(b.a),s=Math.sin(b.a),t=Math.cos(b.b),ax=[c*b.s,s*b.s*.4,s*b.s*.8],ay=[-s*b.s*t*b.r,c*b.s*t*b.r,Math.sin(b.b)*b.s*b.r],l=.72+.34*Math.abs(t);[[-1,-1],[1,-1],[1,1],[-1,-1],[1,1],[-1,1]].forEach(q=>{v.push(b.x+ax[0]*q[0]+ay[0]*q[1],b.y+ax[1]*q[0]+ay[1]*q[1],b.z+ax[2]*q[0]+ay[2]*q[1],q[0],q[1],b.c[0]*l,b.c[1]*l,b.c[2]*l,b.k);});});
  g.useProgram(P.p.p);g.bindVertexArray(S.pvao);g.bindBuffer(g.ARRAY_BUFFER,S.pb);g.bufferData(g.ARRAY_BUFFER,new Float32Array(v),g.DYNAMIC_DRAW);g.uniformMatrix4fv(P.p.u.uVP,false,S.VP);const k=mixv(1,.42,L.dk);g.uniform3f(P.p.u.uL,k+(S.flash?S.flash[0]*.4:0),k*.98+(S.flash?S.flash[1]*.4:0),k*.98+(S.flash?S.flash[2]*.4:0));g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA);g.drawArrays(g.TRIANGLES,0,v.length/9);g.disable(g.BLEND);}
 if(room&&S.meta.flame)F.flames();
 if(room){const a=[],m=L.lamp;S.meta.fairy.forEach((q,i)=>{const w=S.bulb?S.bulb(i,S.T)*Math.max(m,.35):m,c=S.bulbC?S.bulbC(i):[1,.70,.34];if(w>.02)a.push(q[0],q[1],q[2]+.03,.30,c[0],c[1],c[2],.42*w);});
  const G=S.fest&&S.fest.meta.glow;if(G){const tw=1+1.5*Math.exp(-Math.max(0,S.T-(S.twk||-99))*1.4),day=L.day*(1-L.dk);G.forEach((q,i)=>{const big=q[6]>.4,w=(big?.62+.18*Math.sin(S.T*1.3):.40+.75*Math.pow(.5+.5*Math.sin(S.T*(1.5+(i%5)*.14)-i*1.9),2))*tw*mixv(1,.52,day);a.push(q[0],q[1],q[2]+.03,q[6],q[3],q[4],q[5],(big?.42:.55)*w);});
   const sl=S.parts.sleigh,M=S.M.sleigh;if(sl&&M&&!RM27()){const x=M[0]*sl.pv[0]+M[4]*sl.pv[1]+M[8]*sl.pv[2]+M[12],y=M[1]*sl.pv[0]+M[5]*sl.pv[1]+M[9]*sl.pv[2]+M[13];if(x<5)for(let i=0;i<22;i++){const h=((Math.sin(i*12.9898)*43758.5453)%1+1)%1,k=i/22;a.push(x-.46-k*.62-.02*h,y+(h-.5)*.10*(.4+k)-.02+.05*k,sl.pv[2]+.02,.030+.045*h,1,.80,.42,(1-k)*(.35+.65*Math.pow(.5+.5*Math.sin(S.T*9+i*2.4),2)));}}}
  if(S.meta.flame)F.warm(a);
  if(m>.02)a.push(S.meta.lamp[0]+.02,S.meta.lamp[1]-.02,S.meta.lamp[2]+.16,1.15,1,.66,.30,.30*m);
  const dk=L.day*(1-L.dk);if(dk>.05)for(let i=0;i<26;i++){const r=i*12.9898,x=((Math.sin(r)*43758.5)%1+1)%1,y=((Math.sin(r*1.7)*24634.6)%1+1)%1,t=(y+S.T*(.010+.012*x))%1;a.push(-3.3+1.9*x+t*.5+Math.sin(S.T*.25+i)*.08,2.35-1.7*t,.12+.9*((x*7)%1),.022+.014*x,1,.93,.74,.62*dk*Math.sin(Math.PI*t)*(.6+.4*Math.sin(S.T*.8+i*2)));}
  if(S.SL&&S.spot.k>.05&&!RM27()){const c=S.spot,q=S.SL,x=norm(cross([0,1,0],q.z)),y=cross(q.z,x);for(let i=0;i<44;i++){const h=k=>((Math.sin(i*12.9898+k*4.1)*43758.5453)%1+1)%1,t=.64+.34*((h(1)+S.T*.008*(1+h(2)))%1),rr=Math.sqrt(h(3))*Math.tan(c.ang)*.86*t*q.d,an=h(4)*6.283+S.T*.05*(h(5)-.5),cx=Math.cos(an)*rr,cy=Math.sin(an)*rr;a.push(c.from[0]+q.z[0]*t*q.d+x[0]*cx+y[0]*cy,c.from[1]+q.z[1]*t*q.d+x[1]*cx+y[1]*cy+Math.sin(S.T*.4+i)*.03,c.from[2]+q.z[2]*t*q.d+x[2]*cx+y[2]*cy,.0035+.0060*h(6),c.col[0],c.col[1],c.col[2],.55*Math.min(1.4,c.k)*(.35+.65*Math.sin(S.T*(.5+h(7))+i)**2)*(S.beamK===undefined?1:S.beamK));}}
  if(a.length){g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE);g.depthMask(false);g.useProgram(P.g.p);g.bindVertexArray(S.gvao);g.bindBuffer(g.ARRAY_BUFFER,S.gb);g.bufferData(g.ARRAY_BUFFER,new Float32Array(a),g.DYNAMIC_DRAW);g.uniformMatrix4fv(P.g.u.uVP,false,S.VP);g.uniform1f(P.g.u.uPx,cv.height/Math.tan(S.cam.f/2)/2*2);g.drawArrays(g.POINTS,0,a.length/8);g.depthMask(true);g.disable(g.BLEND);}}
 if(room)F.beam();
 g.bindVertexArray(null);};
/* bấm vào quả cầu gương thì đổi bộ màu đèn */
const DISCOC=[[[1.0,.84,.56],[1.0,.93,.80],[.78,.86,1.0]],[[1.0,.52,.46],[1.0,.80,.42],[1.0,.90,.84]],[[.45,.72,1.0],[.50,1.0,.86],[.92,.95,1.0]],[[1.0,.45,.70],[.55,.65,1.0],[1.0,.82,.40]]];
F.disco=()=>{S.discoI=((S.discoI||0)+1)%DISCOC.length;S.discoC=DISCOC[S.discoI];S.discoV=2.4;F.wake();};
const UL={};F.ul=(n,i)=>{const k=n+i;return k in UL?UL[k]:(UL[k]=S.g.getUniformLocation(S.P.m.p,n+'['+i+']'));};
/* ---- vòng lặp: chạy hết tốc khi có tương tác, thong thả khi đứng yên ---- */
F.fly=(k,cb)=>{if(RM27()||S.view!=='room'||!S.ok){cb();return;}S.zoom=k;S.camK=9;S.hot=null;F.wake();setTimeout(()=>{cb();S.zoom=null;S.camK=7;},210);};
F.wake=()=>{S.idle=performance.now();if(S.run||!S.ok)return;S.run=true;S.last=0;requestAnimationFrame(F.tick);};
F.tick=t=>{
 if(!S.ok||!S.host||!S.cv.isConnected||!S.vis||document.hidden){S.run=false;return;}
 const calm=t-S.idle>1400,step=calm?(RM27()?1000:44):0;if(S.last&&t-S.last<step){requestAnimationFrame(F.tick);return;}
 const dt=S.last?Math.min((t-S.last)/1000,.05):.016;S.last=t;S.T+=dt;let busy=0;
 S.camG=F.goal();if(!S.cam)S.cam=JSON.parse(JSON.stringify(S.camG));busy+=F.step(S.cam,S.camG,dt)>.0015?1:0;
 ['dark','lamp'].forEach(k=>{const d=S.moodG[k]-S.mood[k];if(Math.abs(d)>.002){S.mood[k]+=d*(1-Math.exp(-dt*(k==='lamp'?9:5.5)));busy=1;}else S.mood[k]=S.moodG[k];});
 {const d=S.partyG-S.party;if(Math.abs(d)>.002){S.party+=d*(1-Math.exp(-dt*2.6));busy=1;}else S.party=S.partyG;}
 if(S.lapse){const q=S.lapse;q.t+=dt/q.d;const e=ss(0,1,q.t);S.hour=mixv(q.a,q.b,e);busy=1;if(q.t>=1){S.lapse=null;if(q.end)q.end();}}
 if(F.bits(dt))busy=1;if(F.fireworks(dt))busy=1;
 S.order.forEach(n=>{const p=S.parts[n],on=S.hot&&(p.bk>=0?S.hot===n:p.root===KEYR(S.hot))?1:0,d=on-p.h;if(Math.abs(d)>.003){p.h+=d*(1-Math.exp(-dt*(on?17:11)));busy=1;}else p.h=on;});
 /* thỉnh thoảng một món tự cử động: nhìn là biết căn phòng đang sống */
 if(!S.hot&&S.view==='room'&&!RM27()){S.nx=(S.nx===undefined?6:S.nx)-dt;if(S.nx<0){S.nx=6+Math.random()*5;const L=S.parts.bongtim?['bongtim','gau','cat','candles1','hoahong','piggy','gau','socola','candles2']:S.parts.mai?['de','mai','den0','cat','mam','cuc0','lixi','piggy','den1','dao','de']:S.parts.digit0?['digits','cat','arch','cake','starpillow','digits','piggy','scope','gift3']:S.parts.hearth?['hearth','cat','tree','candles2','sock1','piggy','hearth','candles1','tea','sock2','gift3','candles3']:['cat','cactus','piggy','cat','tea'],k=L[Math.random()*L.length|0];if(k==='digits')F.digits();else F.act(k);}}
 if(S.fx&&S.fx(S,dt))busy=1;if(S.stg&&S.view==='tour'&&S.stg(S,dt))busy=1;if(F.spotStep(dt))busy=1;
 if(S.rev<1){S.rev=Math.min(1,S.rev+dt/1.9);busy=1;}
 if(S.meta.disco&&!RM27()){S.discoA=((S.discoA||0)+dt*(.17+(S.discoV||0)))%(Math.PI*2);S.discoV=(S.discoV||0)*Math.exp(-dt*1.1);}
 if(S.spinV){S.spin=(S.spin||0)+S.spinV*dt;S.spinV*=Math.exp(-dt*1.15);if(S.spinV<.05)S.spinV=0;busy=1;}
 if(F.poses())busy=1;
 if(!calm&&S.last0){const e=t-S.last0;if(e<500){S.ema=(S.ema||16)*.94+Math.min(e,140)*.06;S.emaN=(S.emaN||0)+1;if(S.emaN>(S.ema>60?14:45)&&S.ema>26&&S.dpr*.8>=.8){/* hạ độ nét nhưng không bao giờ dưới 0,8 điểm ảnh, để chữ trên bảng luôn đọc được */S.dk=(S.dk||1)*.8;S.emaN=0;S.ema=16;S.W=0;F.layout();}}}S.last0=t;
 F.live();F.light();F.vp();F.draw();F.label();
 if(busy)S.idle=t;requestAnimationFrame(F.tick);};
/* giấy vụn, cánh hoa, tim… rơi trong phòng */
F.bits=dt=>{const A=S.bits;if(S.rain&&S.view==='room'&&!RM27()){S.rainT=(S.rainT||0)+dt*S.rain.rate;while(S.rainT>1){S.rainT--;const q=S.rain;A.push({x:-4.4+Math.random()*8.6,y:3.7,z:.35+Math.random()*1.5,vx:.12+Math.random()*.22,vy:-.22-Math.random()*.2,vz:0,a:Math.random()*6.3,b:Math.random()*6.3,va:(Math.random()-.5)*2,vb:1+Math.random()*2,s:q.s*(.7+Math.random()*.6),r:q.r||1,c:q.c[Math.random()*q.c.length|0],k:q.k,f:1.6});}}
 for(let i=A.length-1;i>=0;i--){const b=A[i];b.vx*=Math.exp(-dt*b.f*.8);b.vz*=Math.exp(-dt*b.f*.8);b.vy+=(-(.55+.2*Math.sin(b.b))*(b.g||1)-b.vy)*Math.min(1,dt*b.f);b.x+=(b.vx+Math.sin(S.T*1.6+b.a)*.16)*dt;b.y+=b.vy*dt;b.z+=b.vz*dt;b.a+=b.va*dt;b.b+=b.vb*dt;if(b.y<-.25||Math.abs(b.x)>5)A.splice(i,1);}
 return A.length>0;};
F.burst=(n,x,y,z,cols,k)=>{if(RM27())return;for(let i=0;i<n;i++){const a=(Math.random()-.5)*2.2,u=2.4+Math.random()*3.6;S.bits.push({x:x+Math.random()*.1,y:y,z:z,vx:Math.sin(a)*u,vy:Math.cos(a)*u*.95,vz:(Math.random()-.3)*1.8,a:Math.random()*6.3,b:Math.random()*6.3,va:(Math.random()-.5)*9,vb:4+Math.random()*7,s:.017+Math.random()*.017,r:.55+Math.random()*.4,c:cols[Math.random()*cols.length|0],k:k||0,f:2.1});}F.wake();};
/* pháo hoa ngoài cửa sổ: bay lên, nở, hắt sáng vào phòng */
const FWC=[[1.5,.42,.22],[1.5,1.05,.35],[.45,1.3,.75],[.45,.75,1.7],[1.45,.5,1.1],[1.35,1.2,1.0]];
F.fireworks=dt=>{if(!S.fwOn&&!S.fw.length){S.flash=null;return false;}const night=S.lit?1-S.lit.day:0;if(S.fwOn&&night>.6&&!RM27()){S.fwN=(S.fwN||0)-dt;if(S.fwN<=0&&S.fw.length<9){S.fwN=S.fwOn===2?.16+Math.random()*.30:.7+Math.random()*1.5;S.fw.push({x:.14+Math.random()*.74,y:.50+Math.random()*.36,t:-.62,a:1,c:FWC[Math.random()*FWC.length|0]});}}
 const f=[0,0,0];S.fw=S.fw.filter(w=>{w.t+=dt;w.a=w.t<0?1:Math.pow(Math.max(0,1-w.t/2.4),1.35);if(w.t>0){const e=Math.min(1,w.t*14)*Math.exp(-w.t*2.7)*.62;for(let i=0;i<3;i++)f[i]+=w.c[i]*e;}return w.t<2.4;});S.flash=S.fw.length?f:null;return true;};
F.lapse=(to,dur,end)=>{const d=new Date(),n=S.hour!==undefined&&S.hour!==null?S.hour:d.getHours()+d.getMinutes()/60;S.lapse={a:n,b:to,t:0,d:dur||1.6,end:end};F.wake();};
/* ---- số liệu thật vẽ lên đồ vật ---- */
F.canvas=(k,w,h)=>{let c=S.dirty[k];if(!c){c=S.dirty[k]=document.createElement('canvas');c.width=w;c.height=h;}const x=c.getContext('2d');x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,w,h);return x;};
F.put=(name,slot,frame,key,o)=>{const g=S.g,c=S.dirty[key],D=S.dec[name]||(S.dec[name]=[]);let d=D[slot];
 if(!d){d=D[slot]={tex:S.tex['d_'+key]||(S.tex['d_'+key]=F.texture(c)),f:frame};}else if(!o||!o.shared){g.activeTexture(g.TEXTURE5);g.bindTexture(g.TEXTURE_2D,d.tex);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);g.texImage2D(g.TEXTURE_2D,0,g.SRGB8_ALPHA8,g.RGBA,g.UNSIGNED_BYTE,c);g.generateMipmap(g.TEXTURE_2D);}
 Object.assign(d,{alb:1,em:0},o||{});};
F.live=()=>{ /* kim đồng hồ nhảy từng giây */
 const d=S.now?S.now():new Date(),s=d.getSeconds();if(s===S.sec||!S.data)return;S.sec=s;const x=F.canvas('clock',320,320),q=(a,l,w,c,b)=>{x.save();x.translate(160,160);x.rotate(a);x.shadowColor='rgba(20,28,60,.28)';x.shadowBlur=6;x.shadowOffsetY=4;x.strokeStyle=c;x.lineWidth=w;x.lineCap='round';x.beginPath();x.moveTo(0,b||0);x.lineTo(0,-l);x.stroke();x.restore();};
 const h=d.getHours()%12+d.getMinutes()/60,m=d.getMinutes()+s/60;q(h/12*Math.PI*2,72,13,'#262C48');q(m/60*Math.PI*2,108,9,'#262C48');q(s/60*Math.PI*2,116,4,'#FF5A3D',26);x.fillStyle='#FF5A3D';x.beginPath();x.arc(160,160,10,0,7);x.fill();
 F.put('clock',0,S.meta.decal.clock,'clock');};
F.applyData=()=>{ if(!S.ok||!S.data)return; S.sec=-1; const D=S.meta.decal,d=S.data;Object.keys(Paint27).forEach(k=>{try{(S.scene&&S.scene[k]||Paint27[k])(S,F,D,d);}catch(e){console.warn('room paint',k,e);}});F.wake();};
/* ---- nhãn khi rê vào món đồ ---- */
F.label=()=>{const l=S.lab;if(!l)return;const k=S.hot&&S.view==='room'&&!(S.opt&&S.opt.tall)?S.labels(KEY(S.hot),S.hot):null;if(!k){if(l.on){l.on=false;l.el.classList.remove('on');}return;}
 const b=S.parts[S.hot].bk>=0?S.parts[S.hot]:F.box(KEYR(S.hot)),q=F.project([(b.lo[0]+b.hi[0])/2,b.hi[1]+.05,(b.lo[2]+b.hi[2])/2]);const h=k.t+'|'+(k.s||'');if(l.h!==h){l.h=h;l.el.innerHTML='<b>'+H(k.t)+'</b>'+(k.s?'<span>'+H(k.s)+'</span>':'');}
 const w=l.el.offsetWidth/2+10,ht=l.el.offsetHeight+14;l.el.style.transform='translate('+clamp(q[0]*S.W,w,S.W-w).toFixed(1)+'px,'+Math.max(ht,q[1]*S.H).toFixed(1)+'px) translate(-50%,-100%)';if(!l.on){l.on=true;l.el.classList.add('on');}};
F.wire=()=>{
 const c=S.cv;let sx=0,sp=0,mv=false,dn=false;
 const at=e=>{const r=c.getBoundingClientRect();return [(e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height];};
 c.addEventListener('pointermove',e=>{const p=at(e);S.ptr.x=p[0];S.ptr.y=p[1];S.ptr.in=true;
  if(dn&&S.view==='room'&&S.panMax>0){const dx=(e.clientX-sx)/S.H*3.72;if(Math.abs(e.clientX-sx)>7)mv=true;S.panG=clamp(sp-dx,-S.panMax*2,S.panMax*2);if(e.pointerType==='touch')S.ptr.x=S.ptr.y=.5;}
  if(e.pointerType!=='touch'&&S.view==='room'){const h=F.pick(p[0],p[1]),was=KEY(S.hot),k=KEY(h);if(h!==S.hot){S.hot=h;if(h&&(k!==was))F.act(k);}c.style.cursor=h&&S.on.can&&S.on.can(k)&&!(S.opt&&S.opt.tall)?'pointer':'';}
  F.wake();});
 c.addEventListener('pointerleave',()=>{S.ptr.x=S.ptr.y=.5;S.ptr.in=false;S.hot=null;c.style.cursor='';F.wake();});
 c.addEventListener('pointerdown',e=>{dn=true;mv=false;sx=e.clientX;sp=S.panG;});
 const end=()=>{dn=false;S.panG=clamp(S.panG,-S.panMax||0,S.panMax||0);};addEventListener('pointerup',end);addEventListener('pointercancel',end);
 c.addEventListener('click',e=>{if(mv)return;const p=at(e);if(S.view==='tour')return;if(S.view!=='room'){F.act(S.view==='books'?'binders':S.view,true);return;}const h=F.pick(p[0],p[1]);if(!h)return;const k=KEY(h);F.act(k);if(S.on.pick&&S.on.can(k)){S.hot=h;S.on.pick(k,h);F.wake();}});
 c.addEventListener('webglcontextlost',e=>{e.preventDefault();S.ok=false;S.cv.remove();document.documentElement.classList.add('noroom27');});
 new ResizeObserver(()=>F.layout()).observe(c);
 new IntersectionObserver(es=>{S.vis=es[es.length-1].isIntersecting;if(S.vis)F.wake();}).observe(c);
 document.addEventListener('visibilitychange',()=>{if(!document.hidden)F.wake();});};
F.layout=()=>{if(!S.ok||!S.host)return;const w=S.cv.clientWidth,h=S.cv.clientHeight;if(!w||!h)return;const big=w*h>520000,dpr=Math.min(window.devicePixelRatio||1,big?1.75:2)*(S.dk||1);if(w===S.W&&h===S.H&&dpr===S.dpr)return;S.W=w;S.H=h;S.dpr=dpr;S.cv.width=Math.round(w*dpr);S.cv.height=Math.round(h*dpr);S.camG=F.goal();S.cam=JSON.parse(JSON.stringify(S.camG));F.light();F.vp();F.poses();F.draw();F.wake();};
/* ---- giao diện dùng từ bên ngoài ---- */
S.camK=7;
return {
 S:S,F:F,OBJ:OBJ,
 load(b,room){return S.ready||(S.ready=F.boot(b,room).catch(e=>{console.warn('Góc dạy học 3D không chạy được:',e&&e.message);document.documentElement.classList.add('noroom27');return false;}));},
 mount(host,view,opt){ if(!S.cv||!S.ok||!host)return false; const same=S.view===view; S.host=host;S.view=view;S.opt=opt||null;S.hot=null; if(S.cv.parentNode!==host)host.prepend(S.cv);
  if(!S.lab){const e=document.createElement('div');e.className='rl27';e.setAttribute('aria-hidden','true');S.lab={el:e,on:false,h:''};} if(view==='room')host.appendChild(S.lab.el);
  if(!same){S.W=0;S.cam=null;S.panG=0;} F.layout(); if(S.W&&S.VP)F.draw(); F.wake();return true;},
 data(d){S.data=d;F.applyData();},
 fest:F.fest,blow:F.blow,mood(m,now){Object.assign(S.moodG,m);if(now)Object.assign(S.mood,m);F.wake();},
 tint(n,hex){const p=S.parts[n];if(p)p.tint=hex?hexl(hex).map(v=>v*1.12+.012):[1,1,1];},
 show(n,on){const p=S.parts[n];if(p)p.show=on;},
 /* lần đầu mở phòng: đèn sáng dần lên và máy ảnh tiến vào. Màn hình hẹp chỉ thấy một khúc phòng, nên máy quay lia từ lò sưởi (góc phải) về bảng: biết phòng còn rộng và kéo ngang được */
 intro(){ if(RM27()||!S.ok)return; S.mood.dark=1; S.mood.lamp=1; if(S.view==='room'&&S.camG){const nar=S.panMax>.6;S.cam=JSON.parse(JSON.stringify(S.camG));if(nar){S.cam.t[0]+=S.panMax*(S.meta.fire?1.25:.7);S.cam.yaw+=.05;}else{S.cam.d*=1.16;S.cam.yaw-=.16;S.cam.el+=.09;}S.camK=nar?1.05:2.6;setTimeout(()=>{S.camK=7;},nar?4400:1900);} F.wake(); },
 /* ảnh nhỏ của từng món (nền trong) để làm biểu tượng khắp app; vẽ lại khi số liệu đổi */
 icons(list,px){ if(!S.ok)return {}; const c=S.cv,k={v:S.view,W:S.W,H:S.H,w:c.width,h:c.height,cam:S.cam,ptr:S.ptr,rev:S.rev,A:S.acts,V:S.VP},out={},q=document.createElement('canvas'),x=q.getContext('2d');q.width=q.height=px;S.ptr={x:.5,y:.5,in:false};S.rev=1;S.acts=[];S.noShade=1;x.imageSmoothingQuality='high';
  c.width=c.height=px*2;S.W=S.H=px*2;list.forEach(n=>{S.view=n;S.cam=F.goal();F.light();F.vp();F.poses();F.draw();x.clearRect(0,0,px,px);x.drawImage(c,0,0,px,px);out[n]=q.toDataURL('image/webp',.9);});
  S.noShade=0;S.view=k.v;S.W=k.W;S.H=k.H;S.cam=k.cam;S.ptr=k.ptr;S.rev=k.rev;S.acts=k.A;c.width=k.w;c.height=k.h;S.VP=k.V;if(S.cam&&S.W){F.light();F.vp();F.poses();F.draw();}return out;},
 act:F.act,fly:F.fly,wake:F.wake,hexl:hexl
};
})();

/* ================================================================
   Nét vẽ trên từng món đồ. Tất cả lấy từ sổ của người dùng.
   ================================================================ */
const HAND27='"Playpen Sans","Gaegu","Google Sans Flex",ui-rounded,system-ui,sans-serif', SANS27='"Google Sans Flex","Be Vietnam Pro",system-ui,sans-serif';
function fitText27(x,t,max,size,wt,fam,min){let s=size;do{x.font=wt+' '+s+'px '+fam;if(x.measureText(t).width<=max)return t;s-=1;}while(s>(min||size*.72));while(t.length>2&&x.measureText(t+'…').width>max)t=t.slice(0,-1);return t.trim()+'…';}
/* câu đối: vế trên (chữ cuối thanh trắc) treo bên phải, vế dưới bên trái, đúng lối xưa */
const DOI27=['Nghề vui tựa nắng ngoài hiên','Chữ sáng như mai đầu ngõ'];
const Paint27={
 doi(S,F,D,d){
  const m=S.meta.decal; if(!m.doi0)return; [0,1].forEach(q=>{const w=148,h=1460,x=F.canvas('doi'+q,w,h),t=DOI27[q].split(' '),st=(h-250)/(t.length-1);x.textAlign='center';x.strokeStyle='#FFCF66';x.lineWidth=4;x.strokeRect(10,10,w-20,h-20);x.lineWidth=2;x.strokeRect(18,18,w-36,h-36);x.fillStyle='#FFE08A';
   t.forEach((s,i)=>{const y=150+i*st;x.fillText(fitText27(x,s,w-26,72,700,HAND27,30),w/2,y);if(i<t.length-1){x.beginPath();x.arc(w/2,y+st*.5-16,4.5,0,7);x.fill();}});
   [52,h-46].forEach(y=>{for(let i=0;i<5;i++){const a=i*1.2566-1.5708;x.beginPath();x.ellipse(w/2+Math.cos(a)*11,y+Math.sin(a)*11,9,6,a,0,7);x.fill();}});F.put('doi'+q,0,m['doi'+q],'doi'+q);});},
 /* dây cờ chữ phía trên bảng (đồ trang trí ngày lễ) */
 garland(S,F,D,d){
  const m=S.fest&&S.fest.meta; if(!m||!m.decal.garland||!d.fest)return; const w=1700,h=188,x=F.canvas('garland',w,h),P=m.garland,nl=S.fest.name==='noel',t=Array.from(d.fest.flag||''),o=Math.max(0,Math.floor((P.length-t.length)/2));x.textAlign='center';x.fillStyle=S.flagC||'#FFFFFF';x.shadowColor=S.flagC?'transparent':'rgba(30,20,60,.35)';x.shadowBlur=5;x.shadowOffsetY=3;
  P.forEach((q,i)=>{const c=t[i-o],px=q[0]*w,py=(1-q[1])*h;if(c&&c!==' '){x.font='760 '+(nl?56:60)+'px '+SANS27;x.fillText(c,px,py+76);}else{x.fillStyle=nl?'#FFE48A':S.flagC||'#FFFFFF';x.font='40px '+SANS27;x.fillText('★',px,py+(nl?70:66));x.fillStyle=S.flagC||'#FFFFFF';}});
  F.put('garland',0,m.decal.garland,'garland');},
 /* bảng xanh: các ca dạy hôm nay; nội dung đổi thì phấn viết lại từng dòng */
 board(S,F,D,d){
  const sig=JSON.stringify(d.board);if(sig!==S.sigB){S.sigB=sig;if(!RM27())S.rev=0;}
  const w=1310,h=710,x=F.canvas('board',w,h);x.textBaseline='alphabetic';const chalk='#F4F7F2',yel='#FFE07A',mut='rgba(236,244,238,.72)';
  /* vệt lau bảng */
  for(let i=0;i<7;i++){x.save();x.translate(180+i*160,120+((i*97)%5)*95);x.rotate(-.35);x.scale(1,.24);const g=x.createRadialGradient(0,0,20,0,0,260);g.addColorStop(0,'rgba(255,255,255,.050)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.beginPath();x.arc(0,0,260,0,7);x.fill();x.restore();}
  x.fillStyle=yel;fitAt(d.board.title,64,104,w-128,62,700);
  x.strokeStyle=yel;x.lineWidth=5;x.lineCap='round';x.beginPath();x.moveTo(64,132);x.bezierCurveTo(240,122,420,142,64+Math.min(w-128,x.measureText(d.board.title).width),130);x.stroke();
  function fitAt(t,px,py,max,s,wt){t=fitText27(x,t,max,s,wt,HAND27);x.fillText(t,px,py);return x.measureText(t).width;}
  const L=d.board.rows,few=L.length<=3,step=Math.min(few?142:112,(h-(d.board.next?250:190))/Math.max(1,Math.min(L.length,5)));
  if(!L.length){x.fillStyle=chalk;x.textAlign='center';fitAt(d.board.empty,w/2,390,w-160,58,600);x.textAlign='left';x.font='600 40px '+HAND27;}
  L.slice(0,5).forEach((r,i)=>{const y=(few?236:214)+i*step,s=Math.min(few?72:56,step*.52);x.fillStyle=r.c;x.beginPath();x.arc(82,y-s*.33,s*.24,0,7);x.fill();x.fillStyle=chalk;const tw=fitAt(r.time,126,y,260,s,700);
   const nx=126+Math.max(tw+34,s*3.45),st=r.done?210:0;fitAt(r.name,nx,y,w-nx-64-st,s,500);
   if(r.done){x.strokeStyle='#9BF0B8';x.lineWidth=s*.13;x.lineJoin='round';x.beginPath();x.moveTo(w-150,y-s*.36);x.lineTo(w-126,y-s*.08);x.lineTo(w-78,y-s*.78);x.stroke();}});
  if(d.board.next){x.fillStyle=mut;x.textAlign='right';fitAt(d.board.next,w-64,h-44,w-420,42,500);x.textAlign='left';}
  if(L.length>5){x.fillStyle=yel;x.font='600 40px '+HAND27;x.textAlign='right';x.fillText('+'+(L.length-5)+' ca',w-64,100);x.textAlign='left';}
  /* hạt phấn: ăn mòn nét chữ một chút cho ra phấn */
  x.globalCompositeOperation='destination-out';for(let i=0;i<5200;i++){const a=Math.sin(i*12.9898)*43758.5453,b=Math.sin(i*78.233)*24634.6345;x.globalAlpha=.55;x.fillRect((a-Math.floor(a))*w,(b-Math.floor(b))*h,1.7,1.7);}x.globalAlpha=1;x.globalCompositeOperation='source-over';
  F.put('board',0,D.board,'board');},
 /* lịch bloc */
 calendar(S,F,D,d){
  const w=420,h=482,x=F.canvas('calendar',w,h),c=d.cal;x.textAlign='center';const red='#DE3B2A',ink=c.sun?red:'#17614B';
  x.fillStyle=ink;x.font='600 33px '+SANS27;x.fillText(fitText27(x,c.month,w-60,33,600,SANS27),w/2,62);
  x.font='760 216px '+SANS27;x.fillText(c.day,w/2,262);x.font='680 38px '+SANS27;x.fillText(fitText27(x,c.dow,w-60,38,680,SANS27),w/2,322);
  x.fillStyle='rgba(30,36,64,.16)';x.fillRect(46,350,w-92,2);x.fillStyle='#4A5170';x.font='560 27px '+SANS27;x.fillText(fitText27(x,c.l1,w-56,27,560,SANS27),w/2,394);x.fillStyle=red;x.font='560 25px '+SANS27;x.fillText(fitText27(x,c.l2,w-56,25,560,SANS27),w/2,434);
  F.put('calendar',0,D.calendar,'calendar');},
 /* giá kẹp phiếu cạnh heo đất: còn bao nhiêu tiền chưa thu */
 slip(S,F,D,d){
  const w=680,h=910,x=F.canvas('slip',w,h),q=d.due;x.textAlign='center';x.fillStyle=q.ok?'#5FD6A0':'#FFC531';x.fillRect(0,0,w,190);x.fillStyle='#2B1A00';x.fillText(fitText27(x,q.head,w-90,92,740,SANS27),w/2,130);
  x.fillStyle=q.ok?'#0E7A52':'#6A4A08';x.fillText(fitText27(x,q.l,w-80,86,660,SANS27),w/2,q.ok?420:330);
  if(q.ok){x.strokeStyle='#12935F';x.lineWidth=52;x.lineCap='round';x.lineJoin='round';x.beginPath();x.moveTo(210,640);x.lineTo(306,736);x.lineTo(480,540);x.stroke();}
  else{x.fillStyle='#C8321F';x.fillText(fitText27(x,q.v,w-70,250,800,SANS27),w/2,574);x.fillText(fitText27(x,q.u,w-120,96,700,SANS27),w/2,680);x.fillStyle='#4A5378';x.fillText(fitText27(x,q.n,w-120,78,620,SANS27),w/2,820);}
  F.put('slip',0,D.slip,'slip');},
 /* bảng ghim: ảnh từng học sinh */
 cork(S,F,D,d){
  const w=944,h=880,L=d.stu,x=F.canvas('cork',w,h),n=Math.min(L.length,12),cols=n<=4?2:n<=9?3:4,rows=Math.max(1,Math.ceil(n/cols)),cw=(w-70)/cols,ch=(h-60)/rows,s=Math.min(cw*.80,ch*.70);
  if(!n){x.fillStyle='#FFFDF6';x.save();x.translate(w/2,h/2);x.rotate(-.03);x.shadowColor='rgba(60,30,5,.35)';x.shadowBlur=22;x.shadowOffsetY=12;x.fillRect(-270,-120,540,240);x.shadowColor='transparent';x.fillStyle='#39406A';x.textAlign='center';x.fillText(fitText27(x,d.noStu,470,44,600,HAND27),0,14);x.restore();}
  for(let i=0;i<n;i++){const q=L[i],cx=35+cw*(i%cols+.5),cy=36+ch*(Math.floor(i/cols)+.5),ph=s*1.24;x.save();x.translate(cx,cy);x.rotate(((i*37)%9-4)*.017);
   x.shadowColor='rgba(60,30,5,.38)';x.shadowBlur=16;x.shadowOffsetX=3;x.shadowOffsetY=9;x.fillStyle='#FFFFFF';x.beginPath();x.roundRect(-s/2,-ph/2,s,ph,8);x.fill();x.shadowColor='transparent';
   x.fillStyle=q.bg||'#E8EDFB';x.fillRect(-s/2+s*.065,-ph/2+s*.065,s*.87,s*.87);if(q.img){x.save();x.beginPath();x.rect(-s/2+s*.065,-ph/2+s*.065,s*.87,s*.87);x.clip();x.drawImage(q.img,-s/2+s*.065,-ph/2+s*.065,s*.87,s*.87);x.restore();}
   else{x.fillStyle='#4A5378';x.textAlign='center';x.font='700 '+s*.34+'px '+SANS27;x.fillText(q.ini,0,-ph/2+s*.62);}
   x.fillStyle='#2C3354';x.textAlign='center';x.fillText(fitText27(x,q.name,s*.88,s*.165,600,HAND27),0,ph/2-s*.09);
   x.fillStyle=['#FF5A3D','#2E7BFF','#FFB41F','#17A673'][i%4];x.shadowColor='rgba(0,0,0,.3)';x.shadowBlur=5;x.shadowOffsetY=4;x.beginPath();x.arc(0,-ph/2+5,s*.052,0,7);x.fill();x.restore();}
  if(L.length>n){x.fillStyle='#FFFDF6';x.font='700 34px '+HAND27;x.textAlign='right';x.fillText('+'+(L.length-n),w-26,h-18);}
  F.put('cork',0,D.cork,'cork');},
 /* máy tính: trợ lý */
 laptop(S,F,D,d){
  const w=620,h=385,x=F.canvas('laptop',w,h),g=x.createLinearGradient(0,0,w,h);g.addColorStop(0,'#2A3BB8');g.addColorStop(.55,'#5B49E0');g.addColorStop(1,'#C05BD8');x.fillStyle=g;x.fillRect(0,0,w,h);
  const bub=(t,px,py,max,me)=>{const tt=fitText27(x,t,max,25,560,SANS27,19),tw=x.measureText(tt).width;x.fillStyle=me?'rgba(255,255,255,.24)':'#FFFFFF';x.beginPath();x.roundRect(me?w-px-tw-44:px,py,tw+44,58,24);x.fill();x.fillStyle=me?'#fff':'#262D55';x.fillText(tt,(me?w-px-tw-44:px)+22,py+38);};
  x.textAlign='left';bub(d.ai[0],34,52,460);bub(d.ai[1],34,138,430,true);bub(d.ai[2],34,224,480);x.fillStyle='rgba(255,255,255,.16)';x.beginPath();x.roundRect(34,310,w-68,46,23);x.fill();
  F.put('laptoplid',0,D.laptoplid,'laptop',{alb:.7,em:.62});
  const k=F.canvas('keys',555,175);k.fillStyle='rgba(90,102,146,.42)';for(let r=0;r<4;r++)for(let i=1;i<11;i++)k.fillRect(i*50.4-2.5,r*45,4.5,40);F.put('laptop',0,D.laptop,'keys');},
 /* sổ điểm danh đang mở */
 notebook(S,F,D,d){
  const w=960,h=640,x=F.canvas('notebook',w,h);x.textAlign='left';x.strokeStyle='rgba(74,108,214,.26)';x.lineWidth=2;for(let i=0;i<9;i++){x.beginPath();x.moveTo(44,150+i*56);x.lineTo(w/2-34,150+i*56);x.moveTo(w/2+34,150+i*56);x.lineTo(w-44,150+i*56);x.stroke();}
  x.strokeStyle='rgba(240,90,80,.42)';x.beginPath();x.moveTo(92,40);x.lineTo(92,h-30);x.moveTo(w/2+82,40);x.lineTo(w/2+82,h-30);x.stroke();
  x.fillStyle='#2A3154';x.fillText(fitText27(x,d.note.title,w/2-150,38,700,HAND27),106,104);x.fillStyle='#5A6388';x.fillText(fitText27(x,d.note.sub,w/2-150,30,500,HAND27),w/2+98,104);
  d.note.rows.slice(0,16).forEach((r,i)=>{const c=i<8?0:1,y=192+(i%8)*56,px=c?w/2+98:106;x.fillStyle='#2F3658';x.fillText(fitText27(x,r.name,w/2-250,30,500,HAND27),px,y);const tx=(c?w:w/2)-104;x.lineWidth=6;x.lineCap='round';x.lineJoin='round';x.strokeStyle=r.ok?'#17A673':'#F04A3A';x.beginPath();if(r.ok){x.moveTo(tx,y-13);x.lineTo(tx+11,y-1);x.lineTo(tx+34,y-28);}else{x.moveTo(tx+3,y-24);x.lineTo(tx+27,y-1);x.moveTo(tx+27,y-24);x.lineTo(tx+3,y-1);}x.stroke();});
  F.put('notebook',0,D.notebook,'notebook');},
 /* bài kiểm tra mới nhất, điểm chấm đỏ */
 paper(S,F,D,d){
  const w=360,h=504,x=F.canvas('paper',w,h),p=d.paper;x.strokeStyle='rgba(74,108,214,.24)';x.lineWidth=2;for(let i=0;i<10;i++){x.beginPath();x.moveTo(28,170+i*32);x.lineTo(w-28,170+i*32);x.stroke();}
  x.fillStyle='#2F3658';x.fillText(fitText27(x,p.name,190,27,600,HAND27),28,56);x.fillStyle='#6A7296';x.fillText(fitText27(x,p.title,190,21,500,HAND27),28,92);
  x.strokeStyle='rgba(47,54,88,.55)';x.lineWidth=3;x.lineCap='round';for(let i=0;i<8;i++){x.beginPath();let y=192+i*32;x.moveTo(34,y);for(let k=0;k<7+((i*3)%4);k++)x.quadraticCurveTo(44+k*26,y-13-(k*i)%5,56+k*26,y+((k+i)%3)-1);x.stroke();}
  if(p.score!==''){x.save();x.translate(w-78,72);x.rotate(-.13);x.strokeStyle='#EE3B2B';x.lineWidth=6;x.beginPath();x.ellipse(0,0,62,46,0,.3,6.9);x.stroke();x.fillStyle='#EE3B2B';x.textAlign='center';x.fillText(fitText27(x,p.score,92,58,700,HAND27,30),0,20);x.restore();x.textAlign='left';}
  F.put('paper',0,D.paper,'paper');},
 /* điện thoại: nhắn phụ huynh */
 phone(S,F,D,d){
  const w=242,h=510,x=F.canvas('phone',w,h),g=x.createLinearGradient(0,0,0,h);g.addColorStop(0,'#EAF1FF');g.addColorStop(1,'#CFE0FF');x.fillStyle=g;x.fillRect(0,0,w,h);x.fillStyle='#2E6BFF';x.fillRect(0,0,w,72);x.fillStyle='#fff';x.textAlign='left';x.fillText(fitText27(x,d.phone,w-40,24,650,SANS27),20,47);
  [[0,100,150,46],[1,162,170,64],[0,244,176,46],[1,308,120,46]].forEach(b=>{x.fillStyle=b[0]?'#2E7BFF':'#FFFFFF';x.beginPath();x.roundRect(b[0]?w-14-b[2]:14,b[1],b[2],b[3],18);x.fill();x.fillStyle=b[0]?'rgba(255,255,255,.75)':'rgba(40,52,96,.35)';x.fillRect((b[0]?w-14-b[2]:14)+16,b[1]+18,b[2]-50,8);if(b[3]>50)x.fillRect((b[0]?w-14-b[2]:14)+16,b[1]+36,b[2]-86,8);});
  F.put('phone',0,D.phone,'phone',{alb:.7,em:.5});},
 /* gáy sổ lớp: đúng màu và tên lớp */
 books(S,F,D,d){
  const w=1280,h=520,x=F.canvas('books',w,h),cw=w/10;
  for(let i=0;i<10;i++){const c=d.cls[i],n='book'+i,has=!!c;Room27.show(n,has);if(!has)continue;Room27.tint(n,c.c);const f=D[n],bw=f[1][0],bh=f[2][1],px=cw,py=h,ar=(bh/bw)/(py/px);
   x.save();x.beginPath();x.rect(i*cw,0,cw,h);x.clip();x.translate(i*cw+cw/2,h/2);x.fillStyle='rgba(255,255,255,.95)';x.beginPath();x.roundRect(-cw*.32,-h*.40,cw*.64,h*.62,10);x.fill();
   x.scale(1,1/ar);x.rotate(-Math.PI/2);const L=h*.58*ar;x.fillStyle='#232A4A';x.textAlign='center';x.textBaseline='middle';x.fillText(fitText27(x,c.name,L*.94,cw*.40,650,SANS27,cw*.27),h*.09*ar,2);x.restore();
   F.put(n,0,f,'books',{alb:1,r:[i/10,0,.1,1],shared:i>0,em:0});}
  /* cả mười cuốn dùng chung một ảnh: chỉ cần nạp lại một lần */
  const g=S.g;if(S.tex.d_books){g.activeTexture(g.TEXTURE5);g.bindTexture(g.TEXTURE_2D,S.tex.d_books);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);g.texImage2D(g.TEXTURE_2D,0,g.SRGB8_ALPHA8,g.RGBA,g.UNSIGNED_BYTE,S.dirty.books);g.generateMipmap(g.TEXTURE_2D);}}
};
