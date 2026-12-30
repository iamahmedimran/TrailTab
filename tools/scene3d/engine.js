// ---- WebGL2 renderer: physically based materials, shadows, planar reflections and bloom. No library or network.
// Used only by bake.py, on a computer. The app plays the finished pictures and contains none of this.
const TEX_VS='#version 300 es\nout vec2 u;void main(){u=vec2(gl_VertexID&1,gl_VertexID>>1)*2.;gl_Position=vec4(u*2.-1.,0,1);}';
// Tileable texture maps are generated once on the GPU: colour + height in one array, normal + roughness + occlusion in the other.
const TEX_FS=`#version 300 es
precision highp float;in vec2 u;uniform int L;layout(location=0) out vec4 oA;layout(location=1) out vec4 oN;
float hs(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float vn(vec2 p,vec2 per){vec2 i=floor(p),f=fract(p);f=f*f*f*(f*(f*6.-15.)+10.);vec2 a=mod(i,per),b=mod(i+1.,per);
 return mix(mix(hs(a),hs(vec2(b.x,a.y)),f.x),mix(hs(vec2(a.x,b.y)),hs(b),f.x),f.y);}
float fbm(vec2 p,vec2 per){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*vn(p*per+float(i)*per,per);per*=2.;a*=.5;}return s;}
float ridge(vec2 p,vec2 per){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*(1.-abs(2.*vn(p*per,per)-1.));per*=2.;a*=.5;}return s;}
vec3 vor(vec2 p,float per){p*=per;vec2 i=floor(p),f=fract(p);float a=9.,b=9.,id=0.;for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 g=vec2(x,y),c=mod(i+g,per);
 vec2 o=vec2(hs(c),hs(c+71.));float d=length(g+o-f);if(d<a){b=a;a=d;id=hs(c+13.);}else if(d<b)b=d;}return vec3(a,b,id);}
float H(vec2 p){vec3 v;switch(L){
 case 0:return .5+.12*fbm(p,vec2(24));
 case 1:{vec2 q=p+.1*(fbm(p,vec2(5))-.5);v=vor(q,9.);return .5*ridge(q,vec2(3,6))+.12*v.z*smoothstep(0.,.1,v.y-v.x)+.3*fbm(p,vec2(14));}
 case 2:return .5+.22*sin(6.2832*(p.y*9.+1.1*fbm(p,vec2(4))))*fbm(p,vec2(5))+.3*hs(floor(p*256.));
 case 3:return .6*fbm(p,vec2(48,20))+.4*fbm(p,vec2(9));
 case 4:return .8*fbm(p,vec2(6))+.05*hs(floor(p*256.));
 case 5:return ridge(p,vec2(14,3))*.8+.2*fbm(p,vec2(30));
 case 6:return .7*ridge(p,vec2(34,7))+.3*fbm(p,vec2(10));
 case 7:{vec2 w=p*36.;float a=mod(floor(w.x)+floor(w.y),2.);vec2 f=abs(fract(w)-.5);return .35+.5*mix(1.-2.*f.x,1.-2.*f.y,a)+.15*fbm(p,vec2(12));}
 case 8:v=vor(p+.02*fbm(p,vec2(10)),40.);return .5*smoothstep(0.,.45,v.y-v.x)+.12*v.z+.4*fbm(p,vec2(5));
 case 9:return .55+.3*sin(6.2832*(p.x*7.+2.*fbm(p,vec2(4,1))))*.6+.3*fbm(p,vec2(60,3));
 case 10:return .5+.25*fbm(p,vec2(90,2))+.12*fbm(p,vec2(4));
 case 11:return .6*fbm(p,vec2(5))+.4*ridge(p,vec2(9));
 case 12:return .5+.05*fbm(p,vec2(5));
 case 13:return .45*fbm(p,vec2(2,26))+.35*ridge(p,vec2(5,9))+.25*fbm(p,vec2(20));
 }return .5;}
void main(){vec2 p=fract(u);float e=1./256.,h=H(p),x=H(fract(p+vec2(e,0))),y=H(fract(p+vec2(0,e)));float s=6.,r=.6,ao=1.;vec3 c=vec3(1);float n=fbm(p,vec2(4));
 if(L==1){s=9.;c=vec3(mix(.42,1.,h))*mix(vec3(1.04,1,.95),vec3(.92,.98,1.04),n);r=.82-.15*h;}
 else if(L==2){s=3.;c=vec3(.82+.22*h);r=.9;}else if(L==3){s=7.;c=mix(vec3(.45,.55,.38),vec3(1.12,1.05,.72),h);r=.85;}
 else if(L==4){s=3.;c=vec3(.9+.12*h);r=.55+.25*n;}else if(L==5){s=9.;c=vec3(.45+.7*h);r=.9;}
 else if(L==6){s=8.;c=mix(vec3(.35,.5,.45),vec3(1.15,1.12,.85),h);r=.8;}else if(L==7){s=4.;c=vec3(.75+.3*h);r=.88;}
 else if(L==8){s=5.;c=vec3(.62+.42*h)*mix(vec3(.92),vec3(1.08),n);r=.62-.22*h;}else if(L==9){s=4.;c=mix(vec3(.55,.5,.45),vec3(1.1),h);r=.6;}
 else if(L==10){s=1.6;c=vec3(.92+.1*h);r=.42+.45*(h-.5)+.2*n;}else if(L==11){s=5.;r=.05;}
 else if(L==12){float v=pow(1.-abs(2.*fbm(p+.2*n,vec2(3))-1.),14.);c=mix(vec3(.7+.3*n),vec3(2.1,1.9,1.5),v*.55);r=.16+.12*n;s=1.;}
 else if(L==13){s=9.;c=mix(vec3(.5,.46,.44),vec3(1.12,1.04,.95),h);r=.9;}else{s=1.5;r=.5;}
 ao=clamp(.45+.75*h,0.,1.);oA=vec4(clamp(c*.7,0.,1.),h);oN=vec4(normalize(vec3((h-x)*s,(h-y)*s,1.)).xy*.5+.5,clamp(r,.03,1.),ao);}`;
const PBR_VS=`#version 300 es
layout(location=0) in vec3 p;layout(location=1) in vec3 n;layout(location=2) in vec2 k;
uniform mat4 uM,uVP,uL;uniform vec4 uMat[144];out vec3 vP,vN,vO,vG;out vec4 vS;out float vX;flat out vec4 A,B,C;
void main(){vec4 w=uM*vec4(p,1);vP=w.xyz;vN=mat3(uM)*n;vO=p;vG=n;vX=k.y;int i=int(k.x+.5)*3;A=uMat[i];B=uMat[i+1];C=uMat[i+2];vS=uL*w;gl_Position=uVP*w;}`;
const PBR_FS=`#version 300 es
precision highp float;precision highp sampler2DArray;precision highp sampler2DShadow;
in vec3 vP,vN,vO,vG;in vec4 vS;in float vX;flat in vec4 A,B,C;
uniform sampler2DArray uA,uN;uniform sampler2DShadow uS;uniform sampler2D uR,uI;uniform mat4 uM;uniform vec3 uCam,uSun,uPt,uPc;uniform vec2 uRes;uniform float uT,uMir,uPl,uSr;
out vec4 o;
const float PI=3.14159265;
// Studio sky used for ambient light and reflections; wider features at higher roughness stand in for prefiltering.
vec3 env(vec3 d,float r){float b=.06+r*.9;vec3 c=mix(vec3(.05,.13,.13),vec3(1.05,.86,.66),smoothstep(-b-.1,b*.6,d.y));c=mix(c,vec3(.36,.56,.68),smoothstep(-.05,.55+b*.5,d.y));
 float s=dot(d,uSun);c+=vec3(3.4,2.9,2.2)*smoothstep(.93-r*.9,.985+r*.012,s)*(1.-.8*r);
 float k=smoothstep(.25+b*.4,.0,abs(d.x-.62))*smoothstep(-.1-b,.35,d.y)*smoothstep(-.6-b,.3,d.z);c+=vec3(.75,.95,1.1)*k*(1.-.7*r);
 return c+vec3(1.1,.9,.65)*smoothstep(.12+b*.3,.0,abs(d.x+.78))*smoothstep(-.2-b,.2,d.y)*(1.-.8*r)*.8;}
float D(float a,float h){float q=(h*a-h)*h+1.;return a/(PI*q*q);}
float V(float a,float v,float l){return .5/max(l*sqrt(v*v*(1.-a)+a)+v*sqrt(l*l*(1.-a)+a),1e-4);}
vec3 brdf(vec3 F0,float r,float v){vec4 q=r*vec4(-1,-.0275,-.572,.022)+vec4(1,.0425,1.04,-.04);float a=min(q.x*q.x,exp2(-9.28*v))*q.x+q.y;vec2 f=vec2(-1.04,1.04)*a+q.zw;return F0*f.x+f.y;}
void tri(float L,float s,vec3 n,out vec4 a,out vec4 m,out vec3 d){vec3 w=pow(abs(n),vec3(5));w/=w.x+w.y+w.z;vec3 q=vO*s;
 vec4 mx=texture(uN,vec3(q.zy,L)),my=texture(uN,vec3(q.xz,L)),mz=texture(uN,vec3(q.xy,L));
 a=texture(uA,vec3(q.zy,L))*w.x+texture(uA,vec3(q.xz,L))*w.y+texture(uA,vec3(q.xy,L))*w.z;a.rgb/=.7;m=mx*w.x+my*w.y+mz*w.z;
 vec2 x=mx.xy*2.-1.,y=my.xy*2.-1.,z=mz.xy*2.-1.;d=vec3(0,x.y,x.x)*w.x+vec3(y.x,0,y.y)*w.y+vec3(z,0)*w.z;}
float shadow(vec3 n){vec3 q=vS.xyz/vS.w*.5+.5;if(q.z>1.||any(lessThan(q.xy,vec2(0)))||any(greaterThan(q.xy,vec2(1))))return 1.;float s=0.,b=.0016+.004*(1.-max(dot(n,uSun),0.));
 for(int y=-1;y<2;y++)for(int x=-1;x<2;x++)s+=texture(uS,vec3(q.xy+vec2(x,y)*uSr*1.25,q.z-b));return s/9.;}
vec4 mirror(vec2 off,float blur){vec2 c=gl_FragCoord.xy/uRes+off;if(blur<.0005)return texture(uR,c);vec4 s=texture(uR,c)*2.;
 for(int i=0;i<8;i++){float a=float(i)*2.399,r=sqrt(float(i+1)/8.);s+=texture(uR,c+vec2(cos(a),sin(a)*1.4)*r*blur);}return s/10.;}
void main(){
 if(uMir<0.&&vP.y<uPl+.0015)discard;
 float side=(gl_FrontFacing?1.:-1.)*uMir;vec3 N0=normalize(vN)*side,G=normalize(vG)*side,E=normalize(uCam-vP);int T=int(A.w/100.+.001);float L=A.w-float(T)*100.;
 vec4 a,m;vec3 d;vec3 col=A.rgb;float rough=B.x,metal=B.y,alpha=1.,coat=C.z,soft=C.y;vec3 glow=vec3(0),O=G;
 if(T==1){ // terrain: sand, grass, rock and snow blended by slope, height and the painted path
  vec4 a2,m2;vec3 d2;tri(1.,1.7,G,a,m,d);float up=G.y,j=a.a-.5;vec4 gs=texture(uA,vec3(vO.xz*2.6,3)),gn=texture(uN,vec3(vO.xz*2.6,3)),ss=texture(uA,vec3(vO.xz*1.9,2)),sn=texture(uN,vec3(vO.xz*1.9,2));
  float rd=length(vO.xz),big=texture(uA,vec3(vO.xz*.35+.3,4)).a-.4,rock=max(smoothstep(.86,.66,up+j*.18),smoothstep(.2,.34,vO.y+j*.12)),sand=max(smoothstep(.052,.03,vO.y+big*.05),smoothstep(.84,.95,rd+big*.25));sand=max(sand,vX);
  float snow=smoothstep(.4,.5,vO.y+j*.22+big*.12)*smoothstep(.3,.55,up+j*.3);
  vec3 cr=mix(vec3(.2,.18,.165),vec3(.36,.35,.35),smoothstep(.05,.5,vO.y))*a.rgb*1.25,cg=mix(vec3(.075,.25,.13),vec3(.22,.33,.1),clamp(big*2.+.4,0.,1.))*gs.rgb/.7,cs=mix(vec3(.72,.55,.36),vec3(.42,.27,.15),vX*.75)*ss.rgb/.7;
  col=mix(cg,cs,sand);vec3 dg=vec3(gn.x*2.-1.,0,gn.y*2.-1.),ds=vec3(sn.x*2.-1.,0,sn.y*2.-1.);vec3 dd=mix(dg,ds,sand);float rr=mix(gn.z,sn.z,sand),ao=mix(gn.w,sn.w,sand);
  col=mix(col,cr,rock);dd=mix(dd,d*1.3,rock);rr=mix(rr,m.z,rock);ao=mix(ao,m.w,rock);col=mix(col,vec3(.86,.92,.98),snow);dd=mix(dd,d*.35,snow);rr=mix(rr,.5,snow);ao=mix(ao,1.,snow);
  float wet=smoothstep(.045,.012,vO.y)*step(rd,.96);col*=1.-.45*wet;rr=mix(rr,.25,wet);rough=rr;m.w=ao;O=normalize(G+dd*.9);
 }else if(T==2){ // water
  vec2 q=vO.xz*1.5;vec2 w=texture(uN,vec3(q+vec2(.021,.013)*uT,11)).xy+texture(uN,vec3(q*1.7-vec2(.017,.024)*uT,11)).xy-1.;O=normalize(vec3(w.x*.16,1.,w.y*.16));
  vec3 N=normalize(mat3(uM)*O);float v=max(dot(N,E),.02),f=.03+.97*pow(1.-v,5.);vec3 R=reflect(-E,N);vec4 rf=mirror(N.xz*vec2(.09,.05),0.);vec3 sky=env(R,.04)*.75;
  vec3 re=mix(sky,rf.rgb/max(rf.a,.001),rf.a);float deep=smoothstep(.0,.55,vX),sh=mix(.45,1.,shadow(vec3(0,1,0)));vec3 body=mix(vec3(.13,.46,.44),vec3(.008,.11,.145),deep)*sh;
  vec3 h=normalize(E+uSun);float sp=D(.0009,max(dot(N,h),0.))*.02*sh;float foam=smoothstep(.1,.0,vX+.05*sin(uT*1.3+w.x*9.)+w.y*.06);
  f=clamp(f*1.7+.1,0.,1.);alpha=mix(.5,.94,deep);alpha=max(alpha,f);vec3 c=mix(body,re,f)+vec3(1,.9,.75)*min(sp,5.);c=mix(c,vec3(.85,.95,.96)*sh,foam*.6);alpha=max(alpha,foam*.7);o=vec4(c*alpha,alpha);return;
 }else if(T==6){ // flame
  float k=clamp(vX+.12*sin(uT*17.+vO.y*30.),0.,1.);vec3 c=mix(vec3(9.,5.2,1.6),vec3(6.,1.25,.12),k);o=vec4(c*B.z,1.);return;
 }else if(T==7){ // waterfall
  float s=texture(uA,vec3(vO.x*1.8+vO.z*1.3,vO.y*.35+uT*.42,6)).a+.35*texture(uA,vec3(vO.x*4.+vO.z*3.,vO.y*.8+uT*.7,3)).a;alpha=smoothstep(.98,.55,vX)*mix(.5,1.,smoothstep(.45,.8,s));vec3 c=mix(vec3(.14,.45,.5),vec3(1.,1.12,1.15),smoothstep(.42,.85,s));o=vec4(c*alpha,alpha);return;
 }else{
  tri(L,B.w,G,a,m,d);col*=a.rgb;rough=clamp(B.x*(.45+m.z),.04,1.);O=normalize(G+d*C.x);
  if(T==5&&G.z>.6){ // badge: the icon is a raised, glowing metal inlay
   vec2 u=vec2(vO.x,-vO.y)/B.w*.5+.5;u=vec2(vO.x,-vO.y)/1.5+.5;float e=1./128.,h=texture(uI,u).r;vec2 g=vec2(texture(uI,u+vec2(e,0)).r-texture(uI,u-vec2(e,0)).r,texture(uI,u+vec2(0,e)).r-texture(uI,u-vec2(0,e)).r);
   float k=smoothstep(.42,.6,h);O=normalize(O+vec3(-g.x,g.y,0)*2.6);col=mix(col*(1.-.5*smoothstep(.05,.42,h)),vec3(1.,.8,.54),k);metal=mix(metal,.75,k);rough=mix(rough,.28,k);coat*=1.-k;glow=vec3(1.,.72,.38)*k*C.w;}
 }
 vec3 N=normalize(mat3(uM)*O);float v=max(dot(N,E),.03),ao=mix(1.,m.w,.85),al=max(rough*rough,.0025);al*=al;
 vec3 F0=mix(vec3(.04),col,metal),df=col*(1.-metal);float nl=dot(N,uSun),sh=shadow(N0);vec3 h=normalize(E+uSun);float dl=max(nl,0.);
 float wr=max((nl+soft)/(1.+soft),0.);vec3 sun=vec3(3.5,3.05,2.45);vec3 F=F0+(1.-F0)*pow(1.-max(dot(E,h),0.),5.);
 vec3 c=(df/PI*(1.-F)*mix(dl,wr,step(.001,soft))+F*min(D(al,max(dot(N,h),0.))*V(al,v,max(dl,.001)),40.)*dl)*sun*mix(sh,max(sh,.45),soft);
 vec3 lp=uPt-vP;float q2=dot(lp,lp);lp/=sqrt(q2);float pl=max(dot(N,lp),0.);vec3 hp=normalize(E+lp),pc=uPc/(q2*14.+.12);c+=(df/PI+F0*min(D(max(al,.004),max(dot(N,hp),0.))*V(al,v,max(pl,.01)),8.))*pl*pc;
 vec3 amb=mix(vec3(.1,.16,.17),vec3(.5,.6,.68),N.y*.5+.5)+vec3(.12,.08,.03)*(1.-abs(N.y));c+=df*amb*ao*mix(1.,1.25,soft);
 vec3 R=reflect(-E,N);float so=clamp(pow(v+ao,2.)-1.+ao,0.,1.);vec3 rl=env(R,rough);
 if(T==3&&N0.y>.9){vec4 rf=mirror(N.xz*.05,.022*rough+.002);rl=mix(rl*.28,rf.rgb/max(rf.a,.001),clamp(rf.a,0.,1.));vec3 fr=clamp(brdf(F0,rough,v)*2.+.42,0.,1.);c=mix(c,rl,fr);}
 else c+=rl*brdf(F0,rough,v)*so*mix(.55,1.,sh);
 if(coat>0.){float f=.04+.96*pow(1.-max(dot(N0,E),0.),5.);f*=coat;vec3 r2=reflect(-E,N0);c=c*(1.-f)+env(r2,.06)*f+min(D(.0002,max(dot(N0,h),0.))*.01,6.)*coat*sh*step(0.,dot(N0,uSun));}
 c+=A.rgb*B.z+glow;o=vec4(c,1.);}`;
const DEPTH_FS='#version 300 es\nprecision mediump float;void main(){}';
const POST_FS=`#version 300 es
precision highp float;in vec2 u;uniform sampler2D a,b;uniform int K;uniform vec2 px;uniform float uB;out vec4 o;
vec3 tone(vec3 x){x*=.82;x=x*(2.51*x+.03)/(x*(2.43*x+.59)+.14);return pow(clamp(x,0.,1.),vec3(1./2.2));}
void main(){
 if(K==0){vec3 c=vec3(0);for(int i=0;i<4;i++){vec3 s=min(texture(a,u+px*(vec2(i&1,i>>1)-.5)).rgb,vec3(12.));float l=max(s.r,max(s.g,s.b));c+=s*max(l-1.7,0.)/max(l,.001);}o=vec4(c*.25,1);}
 else if(K==1){vec3 c=texture(a,u).rgb*4.;for(int i=0;i<4;i++)c+=texture(a,u+px*(vec2(i&1,i>>1)*2.-1.)).rgb;o=vec4(c/8.,1);}
 else if(K==2){vec3 c=vec3(0);for(int y=-1;y<2;y++)for(int x=-1;x<2;x++)c+=texture(a,u+px*vec2(x,y)).rgb*float((2-abs(x))*(2-abs(y)));o=vec4(c/16.,1);}
 else{vec4 c=texture(a,u);vec3 k=c.a>.001?tone(c.rgb/c.a)*c.a:vec3(0);vec2 e=smoothstep(vec2(0),vec2(.12),min(u,1.-u));vec3 g=1.-exp(-texture(b,u).rgb*uB*e.x*e.y);g=pow(g,vec3(.8));k=k+g*(1.-k);float al=max(c.a+(1.-c.a)*max(g.r,max(g.g,g.b)),max(k.r,max(k.g,k.b)));o=vec4(k,min(al,1.));}}`;
// 4x4 matrices, column-major.
const mul4=(a,b)=>{let o=new Float32Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++)o[c*4+r]=a[r]*b[c*4]+a[4+r]*b[c*4+1]+a[8+r]*b[c*4+2]+a[12+r]*b[c*4+3];return o};
const place4=({x=0,y=0,z=0,rx=0,ry=0,rz=0,s=1,sy=1}={})=>{let a=Math.cos(rx),b=Math.sin(rx),c=Math.cos(ry),d=Math.sin(ry),e=Math.cos(rz),f=Math.sin(rz);
 // Order: scale, then rotate about z, x and y, then move.
 return new Float32Array([(c*e+d*b*f)*s,a*f*s,(-d*e+c*b*f)*s,0,(-c*f+d*b*e)*s*sy,a*e*s*sy,(d*f+c*b*e)*s*sy,0,d*a*s,-b*s,c*a*s,0,x,y,z,1])};
let G3;
// Returns the renderer, or null while it is starting or when WebGL2 with float targets is missing.
function gl3(){try{if(G3===undefined)G3=make3D();if(G3?.pending){if(!G3.poll())return null;G3=G3.finish()}}catch(e){G3=null}return G3&&!G3.dead?G3:null}
const gl3Wait=()=>!!G3?.pending; // shaders are still compiling in the background
function make3D(){
 let mode=readStore('trailtab.scene3d');
 let cv=document.createElement('canvas'),gl=cv.getContext('webgl2',{alpha:true,antialias:false,depth:false,stencil:false,powerPreference:'high-performance'});if(!gl)return null;
 let info=gl.getExtension('WEBGL_debug_renderer_info'),name=info?String(gl.getParameter(info.UNMASKED_RENDERER_WEBGL)):'';
 if(mode!=='full'&&/swiftshader|llvmpipe|software|basic render/i.test(name))return null;
 if(!gl.getExtension('EXT_color_buffer_float')&&!gl.getExtension('EXT_color_buffer_half_float'))return null;
 let compile=(t,src)=>{let s=gl.createShader(t);gl.shaderSource(s,src);gl.compileShader(s);return s},link=(v,f)=>{let p=gl.createProgram();for(let s of [compile(gl.VERTEX_SHADER,v),compile(gl.FRAGMENT_SHADER,f)])gl.attachShader(p,s);gl.linkProgram(p);return p},linked=p=>{
  if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p)+gl.getAttachedShaders(p).map(s=>gl.getShaderInfoLog(s)).join());let u={};for(let i=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i--;){let n=gl.getActiveUniform(p,i).name;u[n.replace('[0]','')]=gl.getUniformLocation(p,n)}return {p,u}};
 let raw=[[TEX_VS,TEX_FS],[PBR_VS,PBR_FS],[PBR_VS,DEPTH_FS],[TEX_VS,POST_FS]].map(a=>link(...a)),par=gl.getExtension('KHR_parallel_shader_compile'),asked=0;
 return {pending:true,poll:()=>par?raw.every(p=>gl.getProgramParameter(p,par.COMPLETION_STATUS_KHR)):asked++>0,finish(){
 let [pTex,pbr,dep,post]=raw.map(linked),empty=gl.createVertexArray(),fbo=gl.createFramebuffer();
 // Texture maps
 const SIZE=256,LAYERS=14,arr=()=>{let t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D_ARRAY,t);gl.texStorage3D(gl.TEXTURE_2D_ARRAY,9,gl.RGBA8,SIZE,SIZE,LAYERS);gl.texParameteri(gl.TEXTURE_2D_ARRAY,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);let x=gl.getExtension('EXT_texture_filter_anisotropic');if(x)gl.texParameterf(gl.TEXTURE_2D_ARRAY,x.TEXTURE_MAX_ANISOTROPY_EXT,4);return t};
 let tA=arr(),tN=arr();gl.bindFramebuffer(gl.FRAMEBUFFER,fbo);gl.drawBuffers([gl.COLOR_ATTACHMENT0,gl.COLOR_ATTACHMENT1]);gl.viewport(0,0,SIZE,SIZE);gl.useProgram(pTex.p);gl.bindVertexArray(empty);
 for(let i=0;i<LAYERS;i++){gl.framebufferTextureLayer(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,tA,0,i);gl.framebufferTextureLayer(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT1,tN,0,i);gl.uniform1i(pTex.u.L,i);gl.drawArrays(gl.TRIANGLES,0,3)}
 for(let t of [tA,tN]){gl.bindTexture(gl.TEXTURE_2D_ARRAY,t);gl.generateMipmap(gl.TEXTURE_2D_ARRAY)}
 gl.deleteFramebuffer(fbo);
 let mats=new Float32Array(144*4),lin=v=>Math.pow(v/255,2.2);
 Object.values(MATS).forEach(([rgb,layer,rough,metal,o={}],i)=>mats.set([...rgb.map(lin),layer+100*(o.type||0),rough,metal,o.glow||0,o.scale||2,o.bump??.6,o.soft||0,o.coat||0,o.inlay||0],i*12));
 let tex=(w,h,f,filter=gl.LINEAR)=>{let t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texStorage2D(gl.TEXTURE_2D,1,f,w,h);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,filter);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,filter);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);return t};
 let frame=(t,depth)=>{let f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);if(t)gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);if(depth)gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,depth);return f};
 let buffer=(f,w,h,s)=>{let r=gl.createRenderbuffer();gl.bindRenderbuffer(gl.RENDERBUFFER,r);gl.renderbufferStorageMultisample(gl.RENDERBUFFER,s,f,w,h);return r};
 let HDR=gl.RGBA16F,samples=Math.min(4,...gl.getInternalformatParameter(gl.RENDERBUFFER,HDR,gl.SAMPLES).slice(0,1),gl.getParameter(gl.MAX_SAMPLES));
 let shadows={},targets={},meshes={},icons={},blank=null;
 const shadowFor=n=>shadows[n]||(shadows[n]=(()=>{let t=tex(n,n,gl.DEPTH_COMPONENT24);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE);let f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,t,0);gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE);return {t,f,n}})());
 const targetFor=n=>targets[n]||(targets[n]=(()=>{let col=tex(n,n,HDR),h=Math.max(8,n>>1),ref=tex(h,h,HDR),ms=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,ms);
  gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.RENDERBUFFER,buffer(HDR,n,n,samples));gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,buffer(gl.DEPTH_COMPONENT24,n,n,samples));
  if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('Unsupported render target');
  let mips=[];for(let s=h;s>=6&&mips.length<5;s>>=1){let t=tex(s,s,HDR),e=tex(s,s,HDR);mips.push({s,t,f:frame(t),e,g:frame(e)})}
  return {n,h,col,cf:frame(col),ref,rf:frame(ref,buffer(gl.DEPTH_COMPONENT24,h,h,0)),ms,mips}})());
 const upload=data=>{let vao=gl.createVertexArray(),b=gl.createBuffer();gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,data,gl.STATIC_DRAW);[[3,0],[3,12],[2,24]].forEach(([n,o],i)=>{gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,gl.FLOAT,false,32,o)});return {vao,n:data.length/8}};
 // Builds a model for at most `ms` milliseconds per call; returns it once complete.
 let jobs={};function* assemble(k){let m=yield* MODELS[k]();for(let g of m.groups){g.vb=upload(yield* joinParts(g.mesh.parts));g.mesh=null}return m}
 const model=(k,ms=1e9)=>{if(meshes[k])return meshes[k];let j=jobs[k]||(jobs[k]=assemble(k)),end=performance.now()+ms;do{let r=j.next();if(r.done){delete jobs[k];return meshes[k]=r.value}}while(performance.now()<end);return null};
 const SUN=(v=>{let l=Math.hypot(...v);return v.map(x=>x/l)})([-.5,.72,.56]);
 const lightVP=r=>{let f=SUN,x=[f[2],0,-f[0]],l=Math.hypot(...x);x=x.map(v=>v/l);let y=[f[1]*x[2]-f[2]*x[1],f[2]*x[0]-f[0]*x[2],f[0]*x[1]-f[1]*x[0]],k=1/r;return new Float32Array([x[0]*k,y[0]*k,-f[0]*k*.5,0,x[1]*k,y[1]*k,-f[1]*k*.5,0,x[2]*k,y[2]*k,-f[2]*k*.5,0,0,0,0,1])};
 const bind=(unit,kind,t)=>{gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(kind,t)};
 blank=tex(1,1,gl.RGBA8);
 let setIcon=(key,canvas)=>{let t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,canvas);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);icons[key]=t};
 // Draws model `kind` at `n` pixels square and copies it into the 2D context `ctx`.
 function draw(kind,ctx,n,{turn=0,t=0,icon=null}={}){
  if(api.dead||gl.isContextLost()){api.dead=true;return false}
  let m=model(kind),tg=targetFor(n),sh=shadowFor(n>200&&api.quality>1?1024:512),F=4.2,ct=Math.cos(m.tilt),st=Math.sin(m.tilt),z=m.zoom*2*F,lift=-2*(m.lift||0);
  // Same projection as the flat renderer: camera at distance F, tilted down.
  let nz=F-2.6,fz=F+2.6,za=(fz+nz)/(fz-nz),zb=-2*fz*nz/(fz-nz),W=[0,-st,-ct,F],Y=[0,ct,-st,0],VP=new Float32Array(16);
  for(let c=0;c<4;c++){VP[c*4]=c===0?z:0;VP[c*4+1]=z*Y[c]-lift*-W[c];VP[c*4+2]=za*W[c]+(c===3?zb:0);VP[c*4+3]=W[c]}
  let cam=[0,F*st,F*ct],LV=lightVP(m.size||1.5),spin=place4({ry:turn}),pl=m.plane??-9,MIR=new Float32Array([1,0,0,0,0,-1,0,0,0,0,1,0,0,2*pl,0,1]);
  let items=m.groups.map(g=>({g,M:g.at?mul4(spin,place4(g.at(t))):spin})),lamp=m.lamp?m.lamp(t):[0,0,0,0,0,0],lp=[lamp[0]*Math.cos(turn)+lamp[2]*Math.sin(turn),lamp[1],-lamp[0]*Math.sin(turn)+lamp[2]*Math.cos(turn)];
  let pass=(P,vp,list)=>{gl.uniformMatrix4fv(P.u.uVP,false,vp);for(let {g,M} of list){gl.uniformMatrix4fv(P.u.uM,false,M);gl.bindVertexArray(g.vb.vao);gl.drawArrays(gl.TRIANGLES,0,g.vb.n)}};
  gl.enable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.depthMask(true);
  // 1. Sun shadow map
  gl.useProgram(dep.p);gl.bindFramebuffer(gl.FRAMEBUFFER,sh.f);gl.viewport(0,0,sh.n,sh.n);gl.clear(gl.DEPTH_BUFFER_BIT);gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1.5,3);pass(dep,LV,items.filter(i=>!i.g.blend&&!i.g.noShadow));gl.disable(gl.POLYGON_OFFSET_FILL);
  let u=pbr.u;gl.useProgram(pbr.p);gl.uniform4fv(u.uMat,mats);gl.uniformMatrix4fv(u.uL,false,LV);gl.uniform3fv(u.uSun,SUN);gl.uniform3fv(u.uPt,lp);gl.uniform3fv(u.uPc,lamp.slice(3));gl.uniform1f(u.uT,t%1000);gl.uniform1f(u.uPl,pl);gl.uniform1f(u.uSr,1/sh.n);
  ['uA','uN','uS','uR','uI'].forEach((k,i)=>gl.uniform1i(u[k],i));bind(0,gl.TEXTURE_2D_ARRAY,tA);bind(1,gl.TEXTURE_2D_ARRAY,tN);bind(2,gl.TEXTURE_2D,sh.t);bind(3,gl.TEXTURE_2D,blank);bind(4,gl.TEXTURE_2D,icons[icon]||blank);
  gl.clearColor(0,0,0,0);
  // 2. Planar reflection: the same scene mirrored in the water or polished floor
  if(m.plane!=null){gl.bindFramebuffer(gl.FRAMEBUFFER,tg.rf);gl.viewport(0,0,tg.h,tg.h);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.uniform1f(u.uMir,-1);gl.uniform3fv(u.uCam,[cam[0],2*pl-cam[1],cam[2]]);gl.uniform2f(u.uRes,tg.h,tg.h);pass(pbr,mul4(VP,MIR),items.filter(i=>!i.g.blend&&!i.g.noMirror));bind(3,gl.TEXTURE_2D,tg.ref)}
  // 3. Main pass, multisampled and in high dynamic range
  gl.bindFramebuffer(gl.FRAMEBUFFER,tg.ms);gl.viewport(0,0,n,n);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.uniform1f(u.uMir,1);gl.uniform3fv(u.uCam,cam);gl.uniform2f(u.uRes,n,n);pass(pbr,VP,items.filter(i=>!i.g.blend));
  let see=items.filter(i=>i.g.blend);if(see.length){gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);pass(pbr,VP,see);gl.disable(gl.BLEND);gl.depthMask(true)}
  gl.bindFramebuffer(gl.READ_FRAMEBUFFER,tg.ms);gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,tg.cf);gl.blitFramebuffer(0,0,n,n,0,0,n,n,gl.COLOR_BUFFER_BIT,gl.NEAREST);gl.invalidateFramebuffer(gl.READ_FRAMEBUFFER,[gl.COLOR_ATTACHMENT0,gl.DEPTH_ATTACHMENT]);
  // 4. Bloom: bright parts, blurred through a chain of smaller images
  gl.disable(gl.DEPTH_TEST);bind(1,gl.TEXTURE_2D,blank);gl.useProgram(post.p);gl.bindVertexArray(empty);let v=post.u,step=(k,src,s,f,size)=>{gl.uniform1i(v.K,k);bind(0,gl.TEXTURE_2D,src);gl.uniform2f(v.px,1/s,1/s);gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.viewport(0,0,size,size);gl.drawArrays(gl.TRIANGLES,0,3)};
  gl.uniform1i(v.a,0);gl.uniform1i(v.b,1);let c=tg.mips;step(0,tg.col,n,c[0].f,c[0].s);for(let i=1;i<c.length;i++)step(1,c[i-1].t,c[i-1].s,c[i].f,c[i].s);
  let last=c[c.length-1].t;for(let i=c.length-2;i>=0;i--){step(1,c[i].t,c[i].s,c[i].g,c[i].s);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);step(2,last,c[i+1].s,c[i].g,c[i].s);gl.disable(gl.BLEND);last=c[i].e}
  // 5. Tone mapping, then copy to the page
  if(cv.width<n||cv.height<n)cv.width=cv.height=n;gl.uniform1f(v.uB,m.bloom??.5);bind(1,gl.TEXTURE_2D,last);gl.viewport(0,0,n,n);gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.uniform1i(v.K,3);bind(0,gl.TEXTURE_2D,tg.col);gl.clear(gl.COLOR_BUFFER_BIT);gl.drawArrays(gl.TRIANGLES,0,3);
  ctx.clearRect(0,0,n,n);ctx.drawImage(cv,0,cv.height-n,n,n,0,0,n,n);return true}
 let api={gl,draw,setIcon,icons,model,ready:k=>!!model(k,14),dead:false,quality:2};
 cv.addEventListener('webglcontextlost',e=>{e.preventDefault();api.dead=true;document.documentElement.classList.remove('gl3')});
 return api}}}
