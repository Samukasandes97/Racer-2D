/* Mundo 3D do mapa (WebGL puro, sem bibliotecas): desenha os blocos do mapa para um canvas pequeno (480x270),
   que o jogo cola por baixo do carro 2D e do cockpit. Também responde "qual a altura do chão aqui?" (colisão). */
(function(){
'use strict';
const MAP='mapa/';
const cvs=document.createElement('canvas');cvs.width=480;cvs.height=270;
const gl=cvs.getContext('webgl',{alpha:true,antialias:false,premultipliedAlpha:false,preserveDrawingBuffer:false});
const W3={canvas:cvs,ready:false,start:{x:0,z:0,hd:0},cfg:null,grid:null,loaded:0};
window.World3D=W3;
if(!gl){W3.error='sem WebGL';return}
// ---------- matrizes (coluna-maior) ----------
const m4={
  persp(f,a,n,r,sh){const t=1/Math.tan(f/2),o=new Float32Array(16);o[0]=t/a;o[5]=t;o[9]=sh||0;o[10]=(r+n)/(n-r);o[11]=-1;o[14]=2*r*n/(n-r);return o},
  look(e,c,u){let zx=e[0]-c[0],zy=e[1]-c[1],zz=e[2]-c[2],l=Math.hypot(zx,zy,zz);zx/=l;zy/=l;zz/=l;
    let xx=u[1]*zz-u[2]*zy,xy=u[2]*zx-u[0]*zz,xz=u[0]*zy-u[1]*zx;l=Math.hypot(xx,xy,xz);xx/=l;xy/=l;xz/=l;
    const yx=zy*xz-zz*xy,yy=zz*xx-zx*xz,yz=zx*xy-zy*xx,o=new Float32Array(16);
    o[0]=xx;o[1]=yx;o[2]=zx;o[4]=xy;o[5]=yy;o[6]=zy;o[8]=xz;o[9]=yz;o[10]=zz;
    o[12]=-(xx*e[0]+xy*e[1]+xz*e[2]);o[13]=-(yx*e[0]+yy*e[1]+yz*e[2]);o[14]=-(zx*e[0]+zy*e[1]+zz*e[2]);o[15]=1;return o},
  mul(a,b){const o=new Float32Array(16);for(let i=0;i<4;i++)for(let j=0;j<4;j++){let s=0;for(let k=0;k<4;k++)s+=a[k*4+j]*b[i*4+k];o[i*4+j]=s}return o}
};
// ---------- shader ----------
const VS=`attribute vec3 aP;attribute vec2 aT;attribute float aS;uniform mat4 uM;uniform vec3 uMn,uExt;varying vec2 vT;varying float vS;varying vec3 vW;varying float vD;
void main(){vec3 p=uMn+aP*uExt;vec4 c=uM*vec4(p,1.);gl_Position=c;vT=aT;vS=aS;vW=p;vD=c.w;}`;
const DER=gl.getExtension('OES_standard_derivatives');
const FS=(DER?'#extension GL_OES_standard_derivatives : enable\n':'')+`precision highp float;uniform sampler2D uTex,uTop;uniform vec3 uCar,uFwd,uFog,uTint,uEye,uSunD,uSunC;uniform vec2 uFogR;uniform vec4 uTopP;uniform vec2 uTopY;uniform float uHead,uTime,uNight,uHasTop;
varying vec2 vT;varying float vS;varying vec3 vW;varying float vD;
void main(){vec3 t=texture2D(uTex,vT).rgb;if(t.r+t.g+t.b<.045)discard;
 vec3 n=vec3(0.,1.,0.);
 #ifdef GL_OES_standard_derivatives
 n=normalize(cross(dFdx(vW),dFdy(vW)));if(dot(n,uEye-vW)<0.)n=-n;
 #endif
 float nd=max(dot(n,uSunD),0.);float sh=1.;
 if(nd>.001&&uHasTop>.5&&(uSunC.r+uSunC.g+uSunC.b)>.03){
  vec3 p=vW+n*.12;float s=.07;
  for(int k=0;k<14;k++){p+=uSunD*s;s*=1.38;vec2 tc=(p.xz-uTopP.xy)*uTopP.zw;float h=texture2D(uTop,tc).r*uTopY.y+uTopY.x;if(h>p.y+.02){sh=0.;break;}}}
 vec3 col=t*vS*(uTint+uSunC*nd*sh);
 vec3 d=vW-uCar;float al=dot(d.xz,uFwd.xz);float ac=abs(d.x*uFwd.z-d.z*uFwd.x);
 float cone=uHead*step(0.,al)*smoothstep(1.2,.025,al)*smoothstep(.05+al*.34,0.,ac)*smoothstep(.28,.0,abs(d.y));
 col+=t*vec3(1.15,1.02,.8)*cone*1.1;
 float lum=dot(t,vec3(.3,.59,.11));col+=t*smoothstep(.55,.9,lum)*.10*(.4+.6*uNight);
 /* janelas dos predios acesas a noite (parede, textura escura/azulada, sorteio por janela) */
 float wall=1.-abs(n.y);vec2 g=floor(vec2(vW.x+vW.z,vW.y)*vec2(16.,9.));
 float hh=fract(sin(dot(g,vec2(12.9898,78.233)))*43758.5453);
 float win=step(.6,hh)*smoothstep(.55,.9,wall)*smoothstep(.05,.12,vW.y-uCar.y+.04)*(1.-smoothstep(.3,.5,lum))*step(t.r*.85,t.b+.05);
 col+=vec3(1.,.78,.42)*win*uNight*.9;
 float f=clamp((vD-uFogR.x)/(uFogR.y-uFogR.x),0.,1.);col=mix(col,uFog,f*f*(3.-2.*f));
 gl_FragColor=vec4(col,1.);}`;
function sh(t,s){const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(o));return o}
const pr=gl.createProgram();gl.attachShader(pr,sh(gl.VERTEX_SHADER,VS));gl.attachShader(pr,sh(gl.FRAGMENT_SHADER,FS));gl.linkProgram(pr);
if(!gl.getProgramParameter(pr,gl.LINK_STATUS)){W3.error=gl.getProgramInfoLog(pr);return}
gl.useProgram(pr);
const A={P:gl.getAttribLocation(pr,'aP'),T:gl.getAttribLocation(pr,'aT'),S:gl.getAttribLocation(pr,'aS')};
const U={};['uM','uMn','uExt','uTex','uTop','uEye','uSunD','uSunC','uTopP','uTopY','uNight','uHasTop','uCar','uFwd','uFog','uTint','uFogR','uHead','uTime'].forEach(n=>U[n]=gl.getUniformLocation(pr,n));
gl.enable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);
const idxExt=gl.getExtension('OES_element_index_uint');
// ---------- dados ----------
let tex=null;const tiles=new Map();let index=[];const loading=new Set();
const img=new Image();img.onload=()=>{tex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,tex);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,img);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE)};
img.src=MAP+'atlas.png';
W3.light={d:[0,1,0],c:[0,0,0],night:1};W3.shadows=true;let topTex=null;
Promise.all([fetch(MAP+'tiles.json').then(r=>r.json()),fetch(MAP+'grid.wav').then(r=>r.arrayBuffer()).then(a=>fetch(MAP+'grid2.wav').then(r=>r.ok?r.arrayBuffer():new ArrayBuffer(0)).catch(()=>new ArrayBuffer(0)).then(b=>{const o=new Uint8Array(a.byteLength+b.byteLength);o.set(new Uint8Array(a),0);o.set(new Uint8Array(b),a.byteLength);return o.buffer})),fetch(MAP+'obs.wav').then(r=>r.arrayBuffer()),fetch(MAP+'start.json').then(r=>r.json()),fetch(MAP+'road.wav').then(r=>r.arrayBuffer()),fetch(MAP+'top.wav').then(r=>r.arrayBuffer())]).then(([cfg,g,ob,st,rd,tp])=>{
  topTex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,topTex);gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);gl.texImage2D(gl.TEXTURE_2D,0,gl.LUMINANCE,cfg.GW,cfg.GH,0,gl.LUMINANCE,gl.UNSIGNED_BYTE,new Uint8Array(tp));
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
  W3.cfg=cfg;W3.grid=new Int16Array(g);W3.obsg=new Uint8Array(ob);W3.roadg=new Uint8Array(rd);W3.start=st;index=cfg.tiles;W3.ready=true}).catch(e=>{W3.error=String(e)});
// altura do chao em camadas (pontes, rampas, tuneis). Retorna a camada mais alta que o carro alcanca (<= gy+degrau); null = parede/vazio
// area dirigivel (ruas + rampas); fora disso (praca, parque, terreno) e' barreira
W3.road=function(x,z){const c=W3.cfg;if(!c)return true;const i=Math.floor((x-c.x0)/c.CELL),j=Math.floor((z-c.z0)/c.CELL);if(i<0||j<0||i>=c.GW||j>=c.GH)return false;const k=j*c.GW+i;return(W3.roadg[k>>3]>>(7-(k&7))&1)===1};
W3.obs=function(x,z){const c=W3.cfg;if(!c)return false;const ix=Math.floor((x-c.x0)/c.OS),iz=Math.floor((z-c.z0)/c.OS);return ix>=0&&iz>=0&&ix<c.OW&&iz<c.OH&&(W3.obsg[(iz*c.OW+ix)>>3]>>(7-((iz*c.OW+ix)&7))&1)===1};
// obstaculo ciente de camada: em cima de viaduto/ponte (carro bem acima do chao da camada 0) os obstaculos que vem do chao (pilares, fachadas sob o tabuleiro) nao valem
W3.obsG=function(x,z,gy){if(!W3.obs(x,z))return false;const c=W3.cfg;if(gy!==undefined){const ix=Math.floor((x-c.x0)/c.CELL),iz=Math.floor((z-c.z0)/c.CELL);if(ix>=0&&iz>=0&&ix<c.GW&&iz<c.GH){const v=W3.grid[iz*c.GW+ix];if(v!==-32768&&gy>v/1000+.1&&W3.grid[c.GW*c.GH+iz*c.GW+ix]!==-32768)return false}}return true};
W3.height=function(x,z,gy,step){const c=W3.cfg;if(!c)return 0;const ix=Math.floor((x-c.x0)/c.CELL),iz=Math.floor((z-c.z0)/c.CELL);
  if(ix<0||iz<0||ix>=c.GW||iz>=c.GH)return null;const n=c.GW*c.GH,lim=(gy===undefined?9:gy)+(step===undefined?.14:step);let best=null;
  for(let l=0;l<c.LAY;l++){const v=W3.grid[l*n+iz*c.GW+ix];if(v===-32768)break;const h=v/1000;if(h<=lim&&(best===null||h>best))best=h}
  return best};
let inflight=0;
function loadTile(t){if(loading.has(t.f)||tiles.has(t.f))return;loading.add(t.f);inflight++;
  fetch(MAP+t.f).then(r=>r.arrayBuffer()).then(b=>{
    const dv=new DataView(b),nv=dv.getUint32(0,true),ni=dv.getUint32(4,true);let o=8;
    const q=new Uint16Array(b,o,nv*3);o+=nv*6;const uv=new Uint16Array(b,o,nv*2);o+=nv*4;const sd=new Uint8Array(b,o,nv);o+=nv+((4-nv%4)%4);
    const ind=new Uint16Array(b,o,ni);
    const mk=(tp,d)=>{const bf=gl.createBuffer();gl.bindBuffer(tp,bf);gl.bufferData(tp,d,gl.STATIC_DRAW);return bf};
    const mn=t.mn,ex=t.ext,rad=.5*Math.hypot(ex[0],ex[1],ex[2]);
    tiles.set(t.f,{t,bp:mk(gl.ARRAY_BUFFER,q),bu:mk(gl.ARRAY_BUFFER,uv),bs:mk(gl.ARRAY_BUFFER,sd),bi:mk(gl.ELEMENT_ARRAY_BUFFER,ind),n:ni,c:[mn[0]+ex[0]/2,mn[1]+ex[1]/2,mn[2]+ex[2]/2],r:rad});
    loading.delete(t.f);inflight--;W3.loaded=tiles.size}).catch(()=>{loading.delete(t.f);inflight--})}
// o mapa inteiro fica na memoria (nada some): carrega do mais perto do carro para o mais longe, 6 por vez
function stream(x,z){const c=W3.cfg;if(!c||inflight>=6||tiles.size>=index.length)return;
  const todo=index.filter(t=>!tiles.has(t.f)&&!loading.has(t.f));
  todo.sort((a,b)=>Math.hypot(a.mn[0]+a.ext[0]/2-x,a.mn[2]+a.ext[2]/2-z)-Math.hypot(b.mn[0]+b.ext[0]/2-x,b.mn[2]+b.ext[2]/2-z));
  for(const t of todo){if(inflight>=6)break;loadTile(t)}}
W3.tilesReady=(x,z,R)=>{const c=W3.cfg;if(!c)return false;for(const t of index){if(Math.hypot(t.mn[0]+t.ext[0]/2-x,t.mn[2]+t.ext[2]/2-z)<R+t.ext[0]*.5&&!tiles.has(t.f))return false}return true};
W3.stream=stream;
W3.progress=()=>index.length?tiles.size/index.length:0;
// cam: {eye:[x,y,z], at:[x,y,z], fov(rad), far}; car:{p:[x,y,z], fwd:[x,z], head:0..1}; fog:[r,g,b]
W3.render=function(cam,car,fog,tint,time){
  stream(cam.eye[0],cam.eye[2]);
  gl.viewport(0,0,480,270);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  if(!tex)return;
  const M=m4.mul(m4.persp(cam.fov,480/270,.005,cam.far,cam.sh),m4.look(cam.eye,cam.at,[0,1,0]));
  gl.uniformMatrix4fv(U.uM,false,M);gl.uniform3f(U.uCar,car.p[0],car.p[1],car.p[2]);gl.uniform3f(U.uFwd,car.fwd[0],0,car.fwd[1]);
  gl.uniform3f(U.uFog,fog[0],fog[1],fog[2]);gl.uniform3f(U.uTint,tint[0],tint[1],tint[2]);gl.uniform2f(U.uFogR,cam.far*.35,cam.far);gl.uniform1f(U.uHead,car.head);gl.uniform1f(U.uTime,time||0);
  const LT=W3.light,c0=W3.cfg;gl.uniform3f(U.uEye,cam.eye[0],cam.eye[1],cam.eye[2]);gl.uniform3f(U.uSunD,LT.d[0],LT.d[1],LT.d[2]);gl.uniform3f(U.uSunC,LT.c[0],LT.c[1],LT.c[2]);gl.uniform1f(U.uNight,LT.night);
  gl.uniform1f(U.uHasTop,topTex&&W3.shadows?1:0);if(c0&&c0.TOP){gl.uniform4f(U.uTopP,c0.x0,c0.z0,1/(c0.GW*c0.CELL),1/(c0.GH*c0.CELL));gl.uniform2f(U.uTopY,c0.TOP.ymin,c0.TOP.ymax-c0.TOP.ymin)}
  gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,tex);gl.uniform1i(U.uTex,0);
  gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,topTex||tex);gl.uniform1i(U.uTop,1);gl.activeTexture(gl.TEXTURE0);
  gl.enableVertexAttribArray(A.P);gl.enableVertexAttribArray(A.T);gl.enableVertexAttribArray(A.S);
  const fx=cam.at[0]-cam.eye[0],fy=cam.at[1]-cam.eye[1],fz=cam.at[2]-cam.eye[2],fl=Math.hypot(fx,fy,fz);
  for(const o of tiles.values()){
    const dx=o.c[0]-cam.eye[0],dy=o.c[1]-cam.eye[1],dz=o.c[2]-cam.eye[2];
    if(Math.hypot(dx,dy,dz)>cam.far+o.r||(dx*fx+dy*fy+dz*fz)/fl<-o.r)continue;
    gl.uniform3f(U.uMn,o.t.mn[0],o.t.mn[1],o.t.mn[2]);gl.uniform3f(U.uExt,o.t.ext[0],o.t.ext[1],o.t.ext[2]);
    gl.bindBuffer(gl.ARRAY_BUFFER,o.bp);gl.vertexAttribPointer(A.P,3,gl.UNSIGNED_SHORT,true,0,0);
    gl.bindBuffer(gl.ARRAY_BUFFER,o.bu);gl.vertexAttribPointer(A.T,2,gl.UNSIGNED_SHORT,true,0,0);
    gl.bindBuffer(gl.ARRAY_BUFFER,o.bs);gl.vertexAttribPointer(A.S,1,gl.UNSIGNED_BYTE,true,0,0);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,o.bi);gl.drawElements(gl.TRIANGLES,o.n,gl.UNSIGNED_SHORT,0)}
  W3.dynDraw(cam,fog,[tint[0]+LT.c[0]*.7,tint[1]+LT.c[1]*.7,tint[2]+LT.c[2]*.7]);
};

// ---------- geometria dinamica (carros do trânsito, semáforos): caixas coloridas desenhadas junto do mapa ----------
const VS2=`attribute vec3 aP;attribute vec4 aC;uniform mat4 uM;varying vec4 vC;varying float vD;void main(){vec4 c=uM*vec4(aP,1.);gl_Position=c;vC=aC;vD=c.w;}`;
const FS2=`precision mediump float;uniform vec3 uFog,uTint;uniform vec2 uFogR;varying vec4 vC;varying float vD;
void main(){vec3 col=vC.rgb*(1.-vC.a)*uTint+vC.rgb*vC.a;float f=clamp((vD-uFogR.x)/(uFogR.y-uFogR.x),0.,1.);col=mix(col,uFog,f*f*(3.-2.*f));gl_FragColor=vec4(col,1.);}`;
const pr2=gl.createProgram();gl.attachShader(pr2,sh(gl.VERTEX_SHADER,VS2));gl.attachShader(pr2,sh(gl.FRAGMENT_SHADER,FS2));gl.linkProgram(pr2);
const A2={P:gl.getAttribLocation(pr2,'aP'),C:gl.getAttribLocation(pr2,'aC')};
const U2={};['uM','uFog','uTint','uFogR'].forEach(n=>U2[n]=gl.getUniformLocation(pr2,n));
const dynBuf=gl.createBuffer();let dyn=new Float32Array(7*36*2000),dn=0;
const FACE=[[0,1,0,1],[0,-1,0,.5],[1,0,0,.8],[-1,0,0,.8],[0,0,1,.9],[0,0,-1,.9]];
// caixa orientada: centro (cx,cy,cz), meio-tamanho hl (frente), hh (altura), hw (lado), rumo hd; cor rgb 0..1; em = emissivo 0..1
W3.dynBegin=()=>{dn=0;spr=[]};
W3.box=function(cx,cy,cz,hl,hh,hw,hd,r,g,b,em){
  if((dn+36)*7>dyn.length){const nd=new Float32Array(dyn.length*2);nd.set(dyn);dyn=nd}
  const s=Math.sin(hd),c=Math.cos(hd);
  const P=(a,bb,cc)=>{const lx=a*hl,ly=bb*hh,lz=cc*hw;return [cx+s*lx-c*lz,cy+ly,cz+c*lx+s*lz]};   // frente = (sin,cos); direita = (-cos,sin)
  const faces=[[[1,1,1],[1,1,-1],[-1,1,-1],[-1,1,1],1],[[1,-1,1],[-1,-1,1],[-1,-1,-1],[1,-1,-1],.45],
    [[1,-1,1],[1,-1,-1],[1,1,-1],[1,1,1],.88],[[-1,-1,-1],[-1,-1,1],[-1,1,1],[-1,1,-1],.88],
    [[1,-1,1],[1,1,1],[-1,1,1],[-1,-1,1],.72],[[1,-1,-1],[-1,-1,-1],[-1,1,-1],[1,1,-1],.72]];
  for(const f of faces){const sh_=f[4],q=[P(...f[0]),P(...f[1]),P(...f[2]),P(...f[3])];
    for(const k of [0,1,2,0,2,3]){const p=q[k],o=dn*7;dyn[o]=p[0];dyn[o+1]=p[1];dyn[o+2]=p[2];dyn[o+3]=r*sh_;dyn[o+4]=g*sh_;dyn[o+5]=b*sh_;dyn[o+6]=em||0;dn++}}
};
// ---- carros-sprite (billboards texturizados, com profundidade: predios tapam os carros): atlas recortado das imagens enviadas
const VS3=`attribute vec3 aP;attribute vec2 aT;uniform mat4 uM;varying vec2 vT;varying float vD;void main(){vec4 c=uM*vec4(aP,1.);gl_Position=c;vT=aT;vD=c.w;}`;
const FS3=`precision mediump float;uniform sampler2D uS;uniform vec3 uFog,uTint;uniform vec2 uFogR;varying vec2 vT;varying float vD;
void main(){vec4 t=texture2D(uS,vT);if(t.a<.5)discard;vec3 col=t.rgb*uTint;float f=clamp((vD-uFogR.x)/(uFogR.y-uFogR.x),0.,1.);col=mix(col,uFog,f*f*(3.-2.*f));gl_FragColor=vec4(col,1.);}`;
const pr3=gl.createProgram();gl.attachShader(pr3,sh(gl.VERTEX_SHADER,VS3));gl.attachShader(pr3,sh(gl.FRAGMENT_SHADER,FS3));gl.linkProgram(pr3);
const A3={P:gl.getAttribLocation(pr3,'aP'),T:gl.getAttribLocation(pr3,'aT')};const U3={};['uM','uS','uFog','uTint','uFogR'].forEach(n=>U3[n]=gl.getUniformLocation(pr3,n));
let sprTex=null,sprBuf=gl.createBuffer(),spr=[];W3.eye=[0,0,0];
W3.sprLoad=function(url){const im=new Image();im.onload=()=>{sprTex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,sprTex);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,im);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);W3.sprReady=true;W3.sprW=im.width;W3.sprH=im.height};im.src=url};
// centro da base (cx,cy,cz), largura/altura no mundo, retangulo do atlas em pixels
W3.sprite=function(cx,cy,cz,w,h,x,y,sw,sh_){spr.push([cx,cy,cz,w,h,x,y,sw,sh_])};
function sprDraw(cam,fog,tint,M){
  if(!spr.length||!sprTex)return;const n=spr.length,d=new Float32Array(n*30);let o=0;const iw=W3.sprW,ih=W3.sprH;
  for(const q of spr){let dx=q[0]-cam.eye[0],dz=q[2]-cam.eye[2];const l=Math.hypot(dx,dz)||1;dx/=l;dz/=l;const rx=-dz*q[3]/2,rz=dx*q[3]/2;
    const u0=q[5]/iw,u1=(q[5]+q[7])/iw,v0=q[6]/ih,v1=(q[6]+q[8])/ih,x=q[0],y=q[1],z=q[2],yt=y+q[4];
    const V=[x-rx,y,z-rz,u0,v1, x+rx,y,z+rz,u1,v1, x+rx,yt,z+rz,u1,v0, x-rx,y,z-rz,u0,v1, x+rx,yt,z+rz,u1,v0, x-rx,yt,z-rz,u0,v0];
    for(let i=0;i<30;i++)d[o++]=V[i]}
  gl.useProgram(pr3);gl.uniformMatrix4fv(U3.uM,false,M);gl.uniform3f(U3.uFog,fog[0],fog[1],fog[2]);gl.uniform3f(U3.uTint,tint[0],tint[1],tint[2]);gl.uniform2f(U3.uFogR,cam.far*.35,cam.far);
  gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,sprTex);gl.uniform1i(U3.uS,0);
  gl.bindBuffer(gl.ARRAY_BUFFER,sprBuf);gl.bufferData(gl.ARRAY_BUFFER,d,gl.DYNAMIC_DRAW);
  gl.disableVertexAttribArray(A.T);gl.disableVertexAttribArray(A.S);gl.disableVertexAttribArray(A.P);
  gl.enableVertexAttribArray(A3.P);gl.enableVertexAttribArray(A3.T);gl.vertexAttribPointer(A3.P,3,gl.FLOAT,false,20,0);gl.vertexAttribPointer(A3.T,2,gl.FLOAT,false,20,12);
  gl.drawArrays(gl.TRIANGLES,0,n*6);gl.disableVertexAttribArray(A3.P);gl.disableVertexAttribArray(A3.T);gl.useProgram(pr)}
W3.dynDraw=function(cam,fog,tint){
  W3.eye=cam.eye;
  if(spr.length){const M0=m4.mul(m4.persp(cam.fov,480/270,.005,cam.far,cam.sh),m4.look(cam.eye,cam.at,[0,1,0]));sprDraw(cam,fog,tint,M0)}
  if(!dn){spr=[];return}
  const M=m4.mul(m4.persp(cam.fov,480/270,.005,cam.far,cam.sh),m4.look(cam.eye,cam.at,[0,1,0]));
  gl.useProgram(pr2);gl.uniformMatrix4fv(U2.uM,false,M);gl.uniform3f(U2.uFog,fog[0],fog[1],fog[2]);gl.uniform3f(U2.uTint,tint[0],tint[1],tint[2]);gl.uniform2f(U2.uFogR,cam.far*.35,cam.far);
  gl.bindBuffer(gl.ARRAY_BUFFER,dynBuf);gl.bufferData(gl.ARRAY_BUFFER,dyn.subarray(0,dn*7),gl.DYNAMIC_DRAW);
  gl.disableVertexAttribArray(A.T);gl.disableVertexAttribArray(A.S);gl.disableVertexAttribArray(A.P);
  gl.enableVertexAttribArray(A2.P);gl.enableVertexAttribArray(A2.C);
  gl.vertexAttribPointer(A2.P,3,gl.FLOAT,false,28,0);gl.vertexAttribPointer(A2.C,4,gl.FLOAT,false,28,12);
  gl.drawArrays(gl.TRIANGLES,0,dn);
  gl.disableVertexAttribArray(A2.P);gl.disableVertexAttribArray(A2.C);gl.useProgram(pr);
};
// projeta um ponto do mundo para a tela 480x270 (para achar o horizonte)
W3.project=function(cam,p){const M=m4.mul(m4.persp(cam.fov,480/270,.005,cam.far,cam.sh),m4.look(cam.eye,cam.at,[0,1,0]));
  const x=M[0]*p[0]+M[4]*p[1]+M[8]*p[2]+M[12],y=M[1]*p[0]+M[5]*p[1]+M[9]*p[2]+M[13],w=M[3]*p[0]+M[7]*p[1]+M[11]*p[2]+M[15];
  return [(x/w*.5+.5)*480,(1-(y/w*.5+.5))*270,w]};
})();
