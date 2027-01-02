// Rendering: shared uniforms, surface shader, water, sky, particles and post-processing.
import * as T from '../lib/three.js';

export const V3 = (x, y, z) => new T.Vector3(x, y, z), C = (r, g, b) => new T.Color().setRGB(r, g, b);
// One set of uniforms drives every material, so a world change is only a change of numbers.
export const U = {
  uTime: { value: 0 }, uBend: { value: new T.Vector2() }, uCamZ: { value: 0 }, /* 1 on circuits, where the view turns freely */ uFree: { value: 0 }, uMirror: { value: 0 },
  uSun: { value: V3(.4, .7, .5).normalize() }, uSunC: { value: C(1, 1, 1) }, uSkyC: { value: C(1, 1, 1) }, uGndC: { value: C(.3, .3, .3) },
  uFog: { value: C(.6, .7, .7) }, uFogD: { value: new T.Vector3(40, 300, .95) }, uHor: { value: C(.7, .75, .78) }, uZen: { value: C(.45, .52, .6) },
  uWet: { value: .5 }, uSnow: { value: 0 }, uNight: { value: 0 }, uLampP: { value: [V3(0, -99, 0), V3(0, -99, 0), V3(0, -99, 0), V3(0, -99, 0)] }, uLampC: { value: C(1, .5, .16) },
};
const BLANK = (() => { const t = new T.DataTexture(new Uint8Array([120, 140, 160, 0]), 1, 1); t.needsUpdate = true; return t; })();
Object.assign(U, { uShA: { value: null }, uShB: { value: null }, uShMA: { value: new T.Matrix4() }, uShMB: { value: new T.Matrix4() }, uShOn: { value: 0 }, uEnv: { value: BLANK }, uEnvT: { value: C(1, 1, 1) } });
/** sunlight reaching a point: a wide map for the scenery, a fine one for everything that moves */
const SHADOW = `
uniform highp sampler2DShadow uShA,uShB; uniform mat4 uShMA,uShMB; uniform float uShOn;
float sunlit(vec3 w,vec3 n){ if(uShOn<.5) return 1.; float s=1.; vec3 q=(uShMA*vec4(w+n*.09,1.)).xyz; vec2 e=abs(q.xy-.5);
if(max(e.x,e.y)<.5&&q.z<1.){ q.z-=.0006; float t=1./2048.; float k=texture(uShA,q+vec3(-.6,-1.3,0.)*t)+texture(uShA,q+vec3(1.3,-.6,0.)*t)+texture(uShA,q+vec3(.6,1.3,0.)*t)+texture(uShA,q+vec3(-1.3,.6,0.)*t); s=mix(k*.25,1.,smoothstep(.40,.5,max(e.x,e.y))); }
q=(uShMB*vec4(w+n*.03,1.)).xyz; e=abs(q.xy-.5); if(max(e.x,e.y)<.5&&q.z<1.){ q.z-=.0008; float t=1./1024.; float k=texture(uShB,q+vec3(-.8,-.5,0.)*t)+texture(uShB,q+vec3(.8,-.3,0.)*t)+texture(uShB,q+vec3(0.,.9,0.)*t); s*=mix(k/3.,1.,smoothstep(.42,.5,max(e.x,e.y))); } return s; }`;
/** what shiny things mirror: sky, the region's horizon, the ground */
const ENV = `
uniform sampler2D uEnv; uniform vec3 uEnvT;
vec3 envc(vec3 d,vec3 gnd){ float h=d.y/max(.05,length(d.xz)); vec4 b=texture2D(uEnv,vec2(abs(fract(atan(d.x,-d.z)/4.5+.25)*2.-1.),clamp((h*1100.+840.)/1237.,0.,1.))); vec3 s=mix(skyc(vec3(d.x,abs(d.y),d.z)),b.rgb*uEnvT,b.a*.85); return mix(gnd,s,smoothstep(-.10,.06,d.y)); }`;
export const BEND = `
uniform vec2 uBend; uniform float uCamZ,uFree;
float far(vec4 w){ return mix(uCamZ-w.z,distance(w.xyz,cameraPosition),uFree); }
vec4 bend(vec4 w){ float d=max(0.,uCamZ-w.z-6.); w.x+=uBend.x*d*d; w.y-=uBend.y*d*d; return w; }`;
const SKY = `
uniform vec3 uHor,uZen,uSunC,uSun,uFog;
vec3 skyc(vec3 d){ float h=clamp(d.y,0.,1.); vec3 c=mix(uHor,uZen,pow(h,.48)); return c+uSunC*.10*pow(max(dot(d,uSun),0.),6.); }`;
const FOG = `
uniform vec3 uFogD; uniform float uFree;
vec3 fogged(vec3 c,float d,float y){ float f=clamp((d-uFogD.x)/(uFogD.y-uFogD.x),0.,1.); f=1.-exp(-2.6*f*f-1.1*f); f*=uFogD.z*mix(1.,.82,clamp(y/45.,0.,1.)); f=max(f,smoothstep(.8,1.,(d-uFogD.x)/(uFogD.y-uFogD.x))); return mix(c,uFog,f); }`;

export const loader = new T.TextureLoader();
export const pending = [];
export function tex(name, srgb = true, rep = true, aniso = 8) {
  let t; pending.push(new Promise((ok, no) => { t = loader.load(`tex/${name}.webp`, ok, undefined, () => no(new Error('texture ' + name))); }));
  if (srgb) t.colorSpace = T.SRGBColorSpace; if (rep) t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = aniso; if (name.startsWith('bd_')) { t.generateMipmaps = false; t.minFilter = T.LinearFilter; } return t;
}

/** Surface material. o: map, nmap, map2 (terrain blend by colour.a), alpha, prop (gloss in colour.a), box (box-projected map), glow, uv scale, wind */
export function surf(o = {}) {
  const d = {}; for (const k of ['map', 'nmap', 'map2', 'alpha', 'prop', 'box', 'lamps', 'cloth', 'ghost', 'road', 'macro', 'dirt', 'fine', 'skin', 'fur', 'crowd', 'tail']) if (o[k]) d[k.toUpperCase()] = k === 'macro' ? o[k].toFixed(2) : k === 'fine' ? (o.fineS || 9).toFixed(1) : 1; /* which way the hair lies; the tail bends, so its pattern is fixed to its shape at rest */ d.HAIR = o.tail ? 'vec3(0.,1.,0.)' : 'vec3(0.,-.55,.835)'; d.SAG = o.tail ? 'vec3(0.)' : 'vec3(0.,-.38,.30)'; d.REST = o.tail ? 'rest' : 'position';
  return new T.ShaderMaterial({
    defines: d, side: o.double ? T.DoubleSide : T.FrontSide, transparent: !!(o.blend || o.ghost || o.road), depthWrite: !o.road, polygonOffset: !!o.road, polygonOffsetFactor: -1, polygonOffsetUnits: -1, alphaToCoverage: !!(o.alpha || o.fur),
    uniforms: { ...U, map: { value: o.map || null }, nmap: { value: o.nmap || null }, map2: { value: o.map2 || o.fine || null }, uS: { value: o.scale || 1 }, uN: { value: o.bump ?? 1 }, uGloss: { value: o.gloss ?? .25 }, uTint: { value: o.tint || C(1, 1, 1) }, uRoad: { value: new T.Vector4(0, 0, 0, 0) }, uDust: { value: C(.5, .4, .25) }, uFlash: { value: 0 }, uBrake: { value: 0 }, ...(o.crowd ? { uJoy: { value: 1 } } : {}), ...(o.skin || o.fur ? { uB: { value: new Float32Array(384) }, uFur: { value: new T.Vector2(.04, 6) } } : {}) },
    vertexShader: `${BEND}
attribute vec4 acol; varying vec3 vN,vW; varying vec2 vUv; varying vec4 vC; varying float vY; uniform float uTime,uS;
#ifdef BOX
varying vec3 vL,vLN,vA,vB;
#endif
#ifdef PROP
attribute float kind; varying vec4 vK;
#endif
#ifdef TAIL
attribute vec3 rest;
#endif
#ifdef CROWD
attribute vec4 rig; uniform float uJoy;
#endif
#if defined(SKIN)||defined(FUR)
attribute vec4 rig; uniform mat4 uB[24]; uniform vec2 uFur;
#endif
#ifdef FUR
varying float vF;
#endif
void main(){ vec3 p=position,n=normal; vC=vec4(pow(acol.rgb,vec3(2.2)),acol.a); vUv=uv*uS;
#ifdef PROP
vK=vec4(REST,kind/30.);
#endif
#ifdef SKIN
/* two bones and a weight */ mat4 sk=uB[int(rig.x+.5)]*(rig.z/255.)+uB[int(rig.y+.5)]*(1.-rig.z/255.); p=(sk*vec4(p,1.)).xyz; n=normalize(mat3(sk)*n);
#endif
#ifdef CROWD
/* onlookers: rig = part (0 body, 1 right arm, 2 left arm, 3 head), how far down the arm, height and distance of the shoulder. Each one cheers in a way of their own */
{ float s1=fract(instanceMatrix[3].x*.371+instanceMatrix[3].z*.613),s2=fract(s1*17.3),T=uTime*(4.4+2.2*s2)+s1*40.,on=smoothstep(.15,.5,sin(uTime*.55+s1*25.)*.5+.62)*(.55+.45*uJoy); float py=rig.z/100.,sd=rig.x>1.5?-1.:1.;
if(rig.x>2.5){ float w=rig.y/255.,a=(.45*sin(uTime*.8+s1*30.)+.15*sin(uTime*2.3+s2*9.))*w,b=(.10*sin(T)*on-.05)*w; p.y-=py; p.yz=mat2(cos(b),sin(b),-sin(b),cos(b))*p.yz; n.yz=mat2(cos(b),sin(b),-sin(b),cos(b))*n.yz; p.xz=mat2(cos(a),-sin(a),sin(a),cos(a))*p.xz; n.xz=mat2(cos(a),-sin(a),sin(a),cos(a))*n.xz; p.y+=py; }
else if(rig.x>.5){ float w=rig.y/255.,el=smoothstep(.30,.48,w),up,fo,be; if(s2<.36){ /* one arm waves */ float k=step(0.,sd*(s1-.5)); up=mix(.12,2.45+.28*sin(T*1.5),k*on); fo=.1*k*on; be=mix(.25,-.35*sin(T*1.5),k*on); } else if(s2<.72){ /* both arms up */ up=mix(.12,2.3+.35*sin(T+sd*.3),on); fo=.15; be=.25+.35*on*(sin(T)*.5+.5); } else { /* claps */ up=.16; fo=mix(.1,1.05,on); be=mix(.25,1.05+.38*sin(T*2.),on); }
vec3 q=p-vec3(sd*rig.w/400.,py,0.); float L=-.30*py/1.3; /* forearm about the elbow: inwards */ { vec3 r=q-vec3(0.,L,0.); float a=-sd*be*el*.85; mat2 m=mat2(cos(a),sin(a),-sin(a),cos(a)); r.xy=m*r.xy; n.xy=mix(n.xy,m*n.xy,el); q=r+vec3(0.,L,0.); } { float a=fo*1.15; mat2 m=mat2(cos(a),-sin(a),sin(a),cos(a)); q.yz=mat2(cos(a),sin(a),-sin(a),cos(a))*q.yz; n.yz=mat2(cos(a),sin(a),-sin(a),cos(a))*n.yz; } { float a=sd*up; mat2 m=mat2(cos(a),sin(a),-sin(a),cos(a)); q.xy=m*q.xy; n.xy=m*n.xy; } p=q+vec3(sd*rig.w/400.,py,0.); }
float sw=(.035*sin(T*.5)*(.3+on)+.012*sin(uTime*1.1+s1*20.))*p.y; p.x+=sw; p.z+=.02*sin(T*.5+1.)*on*p.y; p.y+=abs(sin(T*.5))*.13*on*step(.30,s2)*(.4+.6*uJoy)+.006*sin(uTime*2.+s1*9.)*smoothstep(.9,1.3,p.y); }
#endif
#ifdef FUR
/* coat: thin shells, one per instance, each a little further out; hair sags and is combed back */
vF=(float(gl_InstanceID)+1.)/uFur.y; { float L=uFur.x*rig.w/255.; p+=(n*vF+SAG*vF*vF)*L; } if(rig.w<2.) vF=9.;
#endif
#ifdef INSTANCING
mat4 m=modelMatrix*instanceMatrix;
#elif defined(USE_INSTANCING)
mat4 m=modelMatrix*instanceMatrix;
#else
mat4 m=modelMatrix;
#endif
#ifdef BOX
vL=p*uS; vLN=n; vA=normalize(m[0].xyz); vB=normalize(m[2].xyz);
#endif
vec4 w=m*vec4(p,1.);
#ifdef ALPHA
float k=acol.a; w.x+=k*(sin(uTime*1.7+w.z*.35+w.x*.2)*.10+sin(uTime*3.9+w.z*1.3)*.03); 
#endif
#ifdef CLOTH
w.z+=acol.a*(sin(uTime*2.6+w.x*1.3)*.16+sin(uTime*4.1+w.x*3.)*.05);
#endif
vY=w.y; vN=mat3(m)*n; vW=w.xyz; w=bend(w); vec4 v=viewMatrix*w; gl_Position=projectionMatrix*v; }`,
    fragmentShader: `${SKY}${FOG}${SHADOW}${ENV}
uniform sampler2D map,nmap,map2; uniform float uBrake; uniform vec4 uRoad; uniform vec3 uDust; uniform float uMirror,uN,uGloss,uWet,uFlash,uCamZ; uniform vec3 uSkyC,uGndC,uTint,uLampP[4],uLampC; uniform float uSnow,uNight; varying vec3 vN,vW; varying vec2 vUv; varying vec4 vC; varying float vY;
#ifdef BOX
varying vec3 vL,vLN,vA,vB;
#endif
#ifdef FUR
varying float vF;
#endif
#ifdef PROP
varying vec4 vK;
float h3(vec3 p){ p=fract(p*.3183+vec3(.1,.2,.3)); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float n3(vec3 x){ vec3 i=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }
#endif
float rr(vec2 p,vec2 b,float r){ p=abs(p)-b+r; return length(max(p,0.))+min(max(p.x,p.y),0.)-r; }
void main(){ if(uMirror>.5&&vY>.03) discard;
vec3 n=normalize(vN); if(!gl_FrontFacing&&uMirror<.5) n=-n; vec3 vd=cameraPosition-vW; float dist=length(vd); vd/=dist;
vec4 a=vec4(1.); float gl=uGloss;
#ifdef BOX
vec3 bw=abs(normalize(vLN)); bw=bw*bw*bw*bw; bw/=bw.x+bw.y+bw.z; a=texture2D(map,vL.zy)*bw.x+texture2D(map,vL.xz)*bw.y+texture2D(map,vL.xy)*bw.z; a.rgb*=vC.rgb*2.2; { float av=max(.03,texture2D(map,vL.xy,12.).g); a.rgb*=mix(1.,clamp((texture2D(map,vL.zy*3.7).g*bw.x+texture2D(map,vL.xz*3.7).g*bw.y+texture2D(map,vL.xy*3.7).g*bw.z)/av,.45,1.6),.55); } // a second, finer grain
#ifdef NMAP
if(dist<90.){ vec3 m1=texture2D(nmap,vL.zy).xyz*2.-1.,m2=texture2D(nmap,vL.xz).xyz*2.-1.,m3=texture2D(nmap,vL.xy).xyz*2.-1.,f1=texture2D(nmap,vL.zy*3.7).xyz*2.-1.,f3=texture2D(nmap,vL.xy*3.7).xyz*2.-1.; vec3 g=vec3(m2.x*bw.y+(m3.x+f3.x*.6)*bw.z,(m1.y+f1.y*.6)*bw.x+(m3.y+f3.y*.6)*bw.z,(m1.x+f1.x*.6)*bw.x+m2.y*bw.y); n=normalize(n+(g.x*vA+vec3(0.,g.y,0.)+g.z*vB)*uN*smoothstep(90.,30.,dist)); }
#endif
#elif defined(MAP)
a=texture2D(map,vUv);
#ifdef ALPHA
a.a=(a.a-.42)/max(fwidth(a.a),.0001)+.5; if(a.a<.3) discard; a.rgb*=vC.rgb;
#elif defined(MAP2)
vec3 b=texture2D(map2,vUv*.7).rgb; float q=clamp((vC.a-.5)*3.2+.5+(dot(a.rgb,vec3(1.2))-.35)*.9,0.,1.); a.rgb=mix(b,a.rgb*mix(.72,1.15,texture2D(map,vUv*.11).g*3.),q)*vC.rgb;
#elif defined(ROAD)
{ vec2 m=vUv/.3; float x=m.x,ax=abs(x),big=.35+(texture2D(map,m*.021,3.).g-.150)*3.2,mid=.35+(texture2D(map,m*.083+.4,2.).g-.150)*2.2,fine=a.g*2.33; // x across, y along, in metres
float w=(texture2D(map,vec2(.3,m.y*.006),4.).g-.15)*9.; float rut=exp(-pow((abs(x-w)-1.05)/.42,2.))*.8+exp(-pow((abs(x-3.6+w)-1.)/.38,2.))*.55+exp(-pow((abs(x+3.5+w)-1.)/.38,2.))*.55; rut*=smoothstep(.15,.5,mid+.1);
float e=smoothstep(5.0,7.3,ax+(mid-.35)*4.+(big-.35)*3.);
vec3 asph=vec3(.20,.195,.19)*(.45+1.35*fine)*mix(.78,1.2,smoothstep(.2,.55,big)); float patch_=smoothstep(.50,.53,big+mid*.25); asph*=1.-.28*patch_; asph*=1.-.35*rut;
float line=(smoothstep(.10,.06,abs(x))*step(fract(m.y/9.),.38)+smoothstep(.07,.04,abs(ax-6.55)))*smoothstep(.20,.36,fine+mid*.3); asph=mix(asph,vec3(.74,.72,.66),line*.75);
vec3 dust=uDust*(.6+1.1*fine); a.rgb=mix(asph,dust,clamp(e*.9+.20*smoothstep(.34,.5,mid)*(1.-rut),0.,1.)); float al=1.-smoothstep(6.9,7.5,ax);
a.rgb=mix(uDust*.30,a.rgb,uRoad.x); a.a=mix(rut*uRoad.y*(.5+fine),al,uRoad.x); gl=.25*uRoad.x; }
#else
a.rgb*=vC.rgb;
#ifdef MACRO
{ float av=max(.03,texture2D(map,vUv,12.).g); a.rgb*=mix(1.,clamp(texture2D(map,vUv*.137+.31,2.).g/av,.55,1.45),.75*MACRO)*mix(1.,clamp(texture2D(map,vUv*.031+.17,2.).g/av,.6,1.35),.6*MACRO); }
#endif
#ifdef FINE
if(dist<45.){ vec2 q=vUv*FINE; float av=max(.03,texture2D(map2,q,12.).g),g1=texture2D(map2,q).g/av,g2=texture2D(map2,q*2.7+.4).g/av; a.rgb*=mix(1.,clamp(g1*.55+g2*.45,.5,1.45),.55*smoothstep(45.,18.,dist)); }
#endif
#ifdef DIRT
{ float dq=texture2D(map,vUv*.21+.6,1.).g/max(.03,texture2D(map,vUv,12.).g)-1.; a.rgb*=mix(vec3(1.),vec3(.66,.58,.47),(1.-smoothstep(-.05,.75,vY+dq*.9))*step(-.6,vY)*(1.-abs(normalize(vN).y))); }
#endif
#endif
#else
a.rgb=vC.rgb;
#endif
#ifdef CLOTH
{ float px=length(fwidth(vW)),q=vW.x+vW.z; a.rgb*=1.+.20*sin(vW.y*330.)*sin(q*240.)*smoothstep(.012,.004,px)+.10*sin(vW.y*47.+sin(q*9.)*.6)*smoothstep(.06,.02,px); }
#endif
#ifdef PROP
gl=vC.a; vec3 f0=vec3(.07); float sk=1.; float em=step(.995,vC.a);
if(vK.w>5.5){ float q=sin(atan(-vK.z,vK.x)+vK.y*5.2),w=fwidth(q)+.02; a.rgb=mix(vec3(.02,.20,.09),vec3(.45,.02,.02),smoothstep(-w,w,q))*(.9+.2*n3(vK.xyz*22.)); }
#ifdef FUR
if(vF>1.5) discard; { vec3 h=HAIR,k=vK.xyz-h*dot(vK.xyz,h)*.55; float q=n3(k*265.)*.62+n3(k*118.+3.)*.38,px=length(fwidth(vK.xyz)),t=.30+.48*vF; /* strands thin out towards the tip; when they are finer than a dot they become a veil */ float v=mix(smoothstep(t-.07,t+.07,q),.85-.8*vF,smoothstep(.0035,.010,px)); if(v<.06) discard; a.a=v; a.rgb*=.66+.62*vF; gl*=.6; }
#endif
float fur=clamp(1.-abs(vK.w-1.)*2.,0.,1.),clo=smoothstep(1.5,1.9,vK.w)*step(vK.w,5.5),px=length(fwidth(vK.xyz));
if(fur>.01&&px<.02){ // hairs lie back and down: noise drawn out along that way, which also tips the normal
vec3 h=HAIR,k=vK.xyz-h*dot(vK.xyz,h)*.86; float a1=n3(k*150.),a2=n3(k*62.+7.),f1=smoothstep(.010,.003,px),f2=smoothstep(.024,.008,px); a.rgb*=1.+fur*((a1-.5)*.60*f1+(a2-.5)*.34*f2);
vec3 g=vec3(dFdx(a1*f1+a2*f2*1.6),dFdy(a1*f1+a2*f2*1.6),0.),s1=dFdx(vW),s2=dFdy(vW); n=normalize(n-fur*.0028*(g.x*s1/max(dot(s1,s1),1e-8)+g.y*s2/max(dot(s2,s2),1e-8))); }
if(clo>.01){ // woven stripes (3) and a checked headscarf (4): cream on dark wool, brown on pale
float wa=smoothstep(2.6,2.95,vK.w)*(1.-smoothstep(3.1,3.5,vK.w)),wb=smoothstep(3.55,3.9,vK.w),lu=dot(a.rgb,vec3(.3,.5,.2)); vec3 o=lu>.22?a.rgb*vec3(.34,.22,.15):mix(a.rgb,vec3(.62,.55,.42),.72);
float s=abs(vK.x)<.34?abs(vK.x):vK.y*.75+vK.z*.55,w2=fwidth(s*15.)+.02,q=abs(fract(s*15.)-.5); a.rgb=mix(a.rgb,o,wa*(1.-smoothstep(.085-w2*.5,.085+w2*.5,q))*(1.-smoothstep(.3,.8,w2)));
vec2 t2=vec2(vK.x*.8+vK.z*.45+vK.y*.25,vK.y-vK.z*.3+vK.x*.2)*21.,f2=abs(fract(t2)-.5),w3=fwidth(t2)+.03; float ck=max(1.-smoothstep(.10-w3.x*.5,.10+w3.x*.5,f2.x),1.-smoothstep(.10-w3.y*.5,.10+w3.y*.5,f2.y)); a.rgb=mix(a.rgb,vec3(.66,.60,.48),wb*mix(ck,.36,smoothstep(.35,.9,max(w3.x,w3.y)))*.85); }
if(vK.w<-.5&&vK.w>-3.05&&px<.012){ /* -1: scaly hide, -2: wet mottled skin, -3: feathers */ vec3 q=vK.xyz*(vK.w>-1.5?62.:vK.w>-2.5?46.:40.),b=floor(q); float d1=9.,d2=9.,id=0.; for(int i=0;i<27;i++){ vec3 o=vec3(i%3-1,(i/3)%3-1,i/9-1),c=b+o; vec3 r=o+vec3(h3(c),h3(c+7.1),h3(c+3.7))*.8+.1-(q-b); float d=dot(r,r); if(d<d1){ d2=d1; d1=d; id=h3(c+1.3); } else if(d<d2) d2=d; } d1=sqrt(d1); d2=sqrt(d2); float e=smoothstep(.0,.22,d2-d1),f=smoothstep(.012,.003,px),H;
if(vK.w>-1.5){ a.rgb*=mix(1.,(.45+.55*e)*(.82+.4*id),f); gl=mix(gl,gl*(.5+.9*e),f); H=e*(1.-d1*.5); } else if(vK.w>-2.5){ float m=n3(vK.xyz*19.),z=n3(vK.xyz*52.); a.rgb*=.80+.55*m*m+.25*(z-.5); a.rgb=mix(a.rgb,a.rgb*vec3(1.7,1.9,1.8)+.04,smoothstep(.34,.12,d1)*step(.55,id)*f); H=.35*(1.-smoothstep(.0,.5,d1))+z*.5; gl*=.9+.15*z; } else { float s=sin(atan(vK.x,vK.z)*9.+vK.y*40.); H=e*.6; a.rgb*=mix(1.,.80+.28*e+.10*id,f); gl*=.7; }
vec3 g=vec3(dFdx(H),dFdy(H),0.)*f,s1=dFdx(vW),s2=dFdy(vW); n=normalize(n-.0030*(g.x*s1/max(dot(s1,s1),1e-8)+g.y*s2/max(dot(s2,s2),1e-8))); }
#if !defined(SKIN)&&!defined(FUR)&&!defined(CROWD)
if(vK.w<-3.05){ /* what things are made of, see tools/finish.py */
vec3 p=vK.xyz; float m=-vK.w,H=0.,hb=.003,near=smoothstep(.012,.003,px),mid=smoothstep(.05,.012,px); vec3 sand=vec3(.40,.31,.20);
#define IS(x) (abs(m-x)<.012)
float gap=0.,gls=0.; if(IS(3.433)){ /* taxi: panel gaps */ vec2 k=abs(p.xz); float s=1e3; if(k.x>.56&&p.y<.80){ s=abs(rr(vec2(p.z-.055,p.y-.62),vec2(.415,.205),.05)); } else if(p.y>.5){ s=p.z<0.?abs(rr(vec2(p.x,p.z+.99),vec2(.47,.37),.07)):p.z>.70?abs(rr(vec2(p.x,p.z-1.02),vec2(.49,.29),.07)):1e3; } gap=s; m=3.4; }
else if(IS(3.467)){ /* minibus: doors, and windows let into the sheet metal */ float s=1e3,g=1e3; if(p.z>1.60&&abs(p.x)<.70){ s=min(abs(p.x)+step(1.46,p.y),abs(rr(vec2(p.x,p.y-.96),vec2(.60,.50),.06))); g=rr(vec2(abs(p.x)-.28,p.y-1.19),vec2(.245,.185),.05); } else if(abs(p.x)>.60){ s=min(abs(rr(vec2(p.z-.02,p.y-.90),vec2(.53,.48),.07)),abs(rr(vec2(p.z-1.02,p.y-.94),vec2(.44,.50),.07))); s=min(s,abs(rr(vec2(p.z-1.55,p.y-.95),vec2(.045,.05),.015))); g=rr(vec2(abs(p.z-1.055)-.225,p.y-1.24),vec2(.19,.165),.05); } else if(p.z<-.9&&p.y>.55) s=abs(rr(vec2(p.x,p.z+1.21),vec2(.56-.08*(-.9-p.z),.30),.06)); gap=min(s,abs(g)*.45); gls=smoothstep(px,-px,g); m=3.4; } else gap=1e3;
if(IS(3.4)){ /* car paint under varnish: fine flakes, road dust low down */ a.rgb=min(a.rgb,vec3(.66)); a.rgb*=mix(1.,.72,smoothstep(.30,.62,min(a.r,min(a.g,a.b)))); a.rgb*=1.+(h3(floor(p*900.))-.5)*.16*smoothstep(.003,.0008,px); float d=smoothstep(.52,.14,p.y+(n3(p*9.)-.5)*.30)*(.45+.55*n3(p*38.)); a.rgb=mix(a.rgb,sand*(.6+.5*n3(p*70.)),d*.50); gl=mix(.86,.34,d*.9); f0=vec3(.045); sk=.25; float q=max(px*.7,.0035),l=smoothstep(q+px*.6,q*.5,gap)*min(1.,.0055/px); a.rgb*=1.-.90*l; gl*=1.-.7*l; if(gls>.01){ a.rgb=mix(a.rgb,vec3(.012,.016,.018)+.03*smoothstep(.2,-.1,abs(fract(p.y*3.)-.5)),gls); gl=mix(gl,.95,gls); f0=mix(f0,vec3(.13),gls); } }
else if(IS(3.533)){ /* glass */ a.rgb=vec3(.020,.028,.030)+.02*n3(p*5.); gl=.95; f0=vec3(.16); sk=.3; }
else if(IS(3.667)){ /* chrome and polished metal */ float d=n3(p*26.); f0=mix(vec3(.62,.63,.65),a.rgb*1.1,.45)*(.72+.2*d); a.rgb*=.16; gl=.95; sk=.3; }
else if(IS(3.8)){ /* rubber: dusty on the tread, clean letters' ring on the side */ float d=n3(p*34.),e=n3(p*120.); a.rgb=mix(vec3(.020,.020,.022),sand*.30,smoothstep(.45,1.,d*.6+e*.4)*.45+.04); gl=.16; H=e*.4; }
else if(IS(3.933)){ /* wood: grain along the piece, varnished when glossy */ vec3 q=gl>.3?p*vec3(1.,1.,.06):p.yzx*vec3(.10,1.,1.); if(gl<=.3) q=p*vec3(1.,.08,1.); float w=n3(q*16.),g=n3(q*vec3(150.)+w*4.),r=abs(fract((q.x*9.+q.y*9.+q.z*9.)+w*2.2)-.5)*2.; a.rgb*=mix(1.,(.62+.62*smoothstep(.0,.8,r))*(.74+.52*g),mid); H=g*.5+r*.2; hb=.0012; if(gl>.3){ gl=.72; f0=vec3(.045); sk=.4; } }
else if(IS(4.)){ /* painted planks of a boat: seams, brush marks, salt and chips */ float y=p.y/.17+.12*p.z*p.z*.2,s=abs(fract(y)-.5)*2.,w=fwidth(y)*2.+.03,sm=smoothstep(1.-.07-w,1.-.02,s)*mid,g=n3(vec3(p.x*40.,p.y*90.,p.z*5.)),c1=n3(p*11.)*.6+n3(p*47.)*.4; a.rgb=min(a.rgb,vec3(.62))*(.82+.34*g); float ch=smoothstep(.66,.70,c1)*mid; a.rgb=mix(a.rgb,vec3(.20,.135,.075)*(.6+.8*g),ch); a.rgb*=1.-.72*sm; a.rgb=mix(a.rgb,vec3(.50,.47,.40),smoothstep(.45,.05,p.y+(c1-.5)*.5)*.30); gl=mix(.40,.10,ch); H=g*.3-sm*1.2-ch*.5; hb=.004; sk=.5; }
else if(IS(4.067)){ /* leather and plastic seats: pores and creases */ float e=n3(p*210.),w=n3(p*30.); a.rgb*=.80+.28*w+.16*e; H=e*.5+w*.5; hb=.0016*near; gl=.34+.16*w; sk=.6; }
else if(IS(4.133)){ /* weathered marble: veins, warm patina, rain streaks, pits */ float b=n3(p*1.7),w=n3(p*4.3+b*3.),v=1.-abs(n3(p*2.3+w*1.7)*2.-1.),u=1.-abs(n3(p*7.1+w*2.)*2.-1.),t=n3(vec3(p.x*7.,p.y*.55,p.z*7.)),e=n3(p*46.); a.rgb=vec3(.66,.60,.50)*(.55+.45*min(1.,dot(a.rgb,vec3(.5))));
a.rgb*=.80+.34*b; a.rgb=mix(a.rgb,vec3(.34,.30,.27),pow(v,14.)*.55+pow(u,18.)*.30); a.rgb=mix(a.rgb,vec3(.50,.36,.20),smoothstep(.50,.85,w)*.38); a.rgb*=1.-.36*smoothstep(.50,.80,t); a.rgb*=1.-.26*smoothstep(.72,.90,e*.75+w*.25)*mid; a.rgb*=mix(.62,1.,smoothstep(-.05,.5,p.y)); H=e*.5-.6*smoothstep(.72,.90,e*.75+w*.25); hb=.005; gl=.20; if(n.y>.45) a.rgb=mix(a.rgb,vec3(.68,.75,.87),uSnow*.9); }
else if(IS(4.2)){ /* fired clay and limewash: throwing rings, blots */ float e=n3(p*60.),w=n3(p*6.),r=sin(p.y*130.+w*5.); a.rgb=min(a.rgb,vec3(.62))*(.74+.30*w+.18*e+.05*r*near); a.rgb=mix(a.rgb,sand*.7,smoothstep(.35,.0,p.y+(w-.5)*.3)*.5); H=e*.4+r*.18; hb=.0030; gl=.12; if(n.y>.45) a.rgb=mix(a.rgb,vec3(.68,.75,.87),uSnow*.9); }
else if(IS(3.167)){ /* the flying carpet, knot by knot */ vec2 q=vec2(p.x,p.z),k=abs(q); float w=max(px,.0015); q=mix(q,(floor(q/.006)+.5)*.006,smoothstep(.006,.002,px)); k=abs(q); vec3 red=vec3(.40,.028,.022),blu=vec3(.020,.040,.15),crm=vec3(.66,.52,.30),ocr=vec3(.56,.27,.045),C=red;
float ed=min(.80-k.x,1.30-k.y); vec2 z=vec2(k.x/.27,(abs(fract(q.y/.72+.5)-.5)*.72)/.34); float d=z.x+z.y; vec2 s2=abs(fract(q/.090)-.5); float di=s2.x+s2.y;
if(ed>.24){ float st=floor(d*7.); C=d<1.25?(mod(st,4.)<1.?crm:mod(st,4.)<2.?blu:mod(st,4.)<3.?ocr:red):red; if(d>=1.25){ float a2=abs(k.x-.44)/.10+abs(fract(q.y/.36)-.5)*.36/.13; C=a2<.35?crm:a2<.7?blu:a2<1.?ocr:(di<.16?ocr*.8:red*.85); } else if(d<.28) C=crm; }
else if(ed>.215) C=crm; else if(ed>.075){ float u=ed>.145?0.:1.,l=k.x>.80-.24&&k.x-.80>k.y-1.30?q.y:q.x; float tr=abs(fract(l/.14)-.5)*2.; float h=(ed-.075)/.14; C=abs(h-.5)*2.<1.-tr?(abs(h-.5)*2.<.55-tr?red:crm):blu; } else if(ed>.055) C=crm; else if(ed>.0) C=mod(floor((q.x+q.y)/.035),2.)<1.?ocr:red*.7; else C=crm*.9;
a.rgb=C*(.78+.30*n3(p*vec3(14.,1.,60.))+.16*n3(p*230.)*near); a.rgb*=1.+.22*sin(p.x*1047.)*sin(p.z*1047.)*smoothstep(.0022,.0008,px); H=n3(p*190.); hb=.0022; gl=.02; }
else if(IS(3.233)){ /* rear lamps: ribbed red glass, brighter when braking */ float r=.75+.25*sin(p.x*260.)*smoothstep(.006,.002,px); a.rgb=vec3(.42,.008,.006)*r; gl=.9; f0=vec3(.06); sk=.3; em=clamp(uBrake*.75+uNight*.22,0.,1.); }
else if(IS(3.3)){ /* headlamps: reflector behind ribbed glass */ float r=.5+.5*sin(p.x*190.)*smoothstep(.008,.002,px); a.rgb=mix(vec3(.30,.31,.33),vec3(.85,.80,.70),r*.6); gl=.95; f0=vec3(.20); sk=.3; em=.10+.55*uNight; }
H*=mid; if(hb>0.){ vec3 s1=dFdx(vW),s2=dFdy(vW); n=normalize(n-hb*(dFdx(H)*s1/max(dot(s1,s1),1e-8)+dFdy(H)*s2/max(dot(s2,s2),1e-8))); } }
#endif
if(clo>.01&&px<.006){ vec3 w=vK.xyz*900.; float t=sin(w.x+w.z*.5)*sin(w.y)*smoothstep(.0025,.0008,px),b1=n3(vK.xyz*vec3(38.,16.,38.)); a.rgb*=1.+clo*(t*.16+(b1-.5)*.22); }
#endif
a.rgb*=uTint;
#if defined(NMAP)&&!defined(BOX)
if(dist<90.){ vec3 dp1=dFdx(vW),dp2=dFdy(vW); vec2 d1=dFdx(vUv),d2=dFdy(vUv); vec3 p2=cross(dp2,n),p1=cross(n,dp1); vec3 tt=p2*d1.x+p1*d2.x,bb=p2*d1.y+p1*d2.y; float im=inversesqrt(max(dot(tt,tt),dot(bb,bb))+1e-12); vec3 m=texture2D(nmap,vUv).xyz*2.-1.; m.xy*=uN*smoothstep(90.,30.,dist); n=normalize(tt*im*m.x+bb*im*m.y+n*m.z); }
#endif
if(uMirror>.5) n.y=-n.y; float up=n.y*.5+.5;
#ifndef PROP
#ifdef ALPHA
if(uSnow>.01){ /* snow lies on the tufts that catch the light; the hollows stay dark green */ float lu=dot(a.rgb,vec3(.3,.6,.1)),cl=sin(vW.x*2.3+vW.y*3.1)*sin(vW.y*2.7-vW.z*1.9+vW.x); a.rgb=mix(a.rgb*.85,vec3(.74,.79,.87),uSnow*clamp(smoothstep(.018,.10,lu)*(.62+.30*cl),0.,.86)); }
#else
#ifdef ROAD
{ float pk=1.-smoothstep(6.4,7.4,abs(vUv.x/.3)); a.a=mix(a.a,clamp(a.a*1.9+.20,0.,.85)*pk,uSnow); a.rgb=mix(a.rgb,vec3(.30,.34,.41)*(.55+1.3*texture2D(map,vUv*.35).g),uSnow); gl=mix(gl,.5,uSnow); }
#else
if(uSnow>.01){ /* wind-blown relief of the snow in place of the ground's own grain, and a few glints */ float sn=uSnow*smoothstep(.35,.75,n.y); vec2 q1=vW.xz*.016,q2=vW.xz*.053+.3,ex=vec2(.012,0.); vec2 dg=vec2(texture2D(map,q1+ex,3.).g-texture2D(map,q1-ex,3.).g,texture2D(map,q1+ex.yx,3.).g-texture2D(map,q1-ex.yx,3.).g)+.6*vec2(texture2D(map,q2+ex,2.5).g-texture2D(map,q2-ex,2.5).g,texture2D(map,q2+ex.yx,2.5).g-texture2D(map,q2-ex.yx,2.5).g); vec3 bn=normalize(vN); if(!gl_FrontFacing) bn=-bn; n=normalize(mix(n,bn,.80*sn)-sn*2.2*smoothstep(220.,40.,dist)*vec3(dg.x,0.,dg.y)); vec2 gq=floor(vW.xz*70.); a.rgb+=sn*step(.9965,fract(sin(dot(gq,vec2(12.9898,78.233)))*43758.5453))*smoothstep(14.,4.,dist)*2.5; }
a.rgb=mix(a.rgb,vec3(.68,.75,.87),uSnow*smoothstep(.35,.75,n.y+a.g*.25)*(.93-.58*mix(1.-smoothstep(2.4,4.4,abs(vW.x)),.4,uFree)*smoothstep(.05,.45,1.-a.g*1.2)));
#endif
#endif
#endif
#ifdef ALPHA
up=.72; float sl=.62;
#else
float sl=max(0.,(dot(n,uSun)+.25)/1.25);
#endif
vec3 wp=vW; if(uMirror>.5) wp.y=-wp.y; vec3 gn=normalize(vN); if(!gl_FrontFacing&&uMirror<.5) gn=-gn;
#ifdef ALPHA
float sh=sunlit(wp,vec3(0.));
#else
float sh=dot(gn,uSun)>-.25?sunlit(wp,gn):1.;
#endif
sl*=sh;
#if defined(MAP)&&!defined(ALPHA)&&!defined(MAP2)&&!defined(ROAD)
#ifndef MACRO
a.rgb*=mix(.80,1.14,smoothstep(.15,.75,texture2D(map,vUv*.137+.31).g));
#endif
#endif
vec3 c=a.rgb*(mix(uGndC,uSkyC,up)*mix(.72,1.,sh)+uSunC*sl);
float lamp=0.; for(int i=0;i<4;i++){ vec3 l=uLampP[i]-vW; float q=dot(l,l); float k=max(0.,dot(n,l)/sqrt(q)*.7+.3); lamp+=mix(k/(1.+q*.42),k*(i==3?.16:.55)/(1.+q*(i==3?.05:.10)),uNight); } c+=a.rgb*uLampC*min(lamp,.75+(1.-uNight)*9.)*(7.-3.2*uNight);
#ifndef ALPHA
float fr=pow(1.-max(dot(n,vd),0.),4.); vec3 r=reflect(-vd,n); vec3 hv=normalize(uSun+vd); 
#ifdef PROP
float sg=.55*sk;
#else
float sg=uWet*2.;
#endif
c+=skyc(vec3(r.x,abs(r.y),r.z))*(fr*.85+.05)*gl*clamp(up*1.6-.25,0.,1.)*sg; c+=uSunC*pow(max(dot(n,hv),0.),8.+gl*120.)*gl*gl*1.6*sh
#ifdef PROP
*sk
#endif
;
#endif
#ifdef PROP
c=mix(c,a.rgb*vec3(4.6,3.2,2.2)*(1.+.12*sin(uCamZ*.8)),em);
float pt=smoothstep(.45,.80,gl)*(1.-em); if(pt>.01){ float f5=pow(1.-max(dot(n,vd),0.),5.); c+=pt*(envc(r,(uGndC*.8+uSunC*.16*sh)*vec3(.55,.5,.44))*(f0+(.90-f0)*f5)+uSunC*sh*pow(max(dot(n,hv),0.),420.)*5.); }
float rim=pow(1.-max(dot(n,vd),0.),2.5); c+=a.rgb*uSkyC*rim*(.35+.75*fur+.25*clo)+a.rgb*uSunC*rim*sh*fur*.22;
#endif
c=mix(c,vec3(2.2,.5,.3),uFlash); gl_FragColor=vec4(fogged(c,mix(uCamZ-vW.z,distance(vW,cameraPosition),uFree),vY),a.a);
#ifdef GHOST
gl_FragColor=vec4(mix(c,vec3(.25,.85,1.25),.6)*(.6+pow(1.-max(dot(n,vd),0.),2.)*1.6),.30+.5*pow(1.-max(dot(n,vd),0.),2.));
#endif
}` });
}

/** soft dark overlay used for ground shadows: colour.a = strength; uv far from 0 fades out */
/** falling water: two scrolling layers of foam */
export const fallMat = foam => new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, uniforms: { ...U, foam: { value: foam } }, vertexShader: `${BEND} attribute vec4 acol; varying float a,d; varying vec2 u; void main(){ vec4 w=modelMatrix*vec4(position,1.); a=acol.a; u=uv; d=far(w); gl_Position=projectionMatrix*viewMatrix*bend(w); }`, fragmentShader: `uniform sampler2D foam; uniform float uTime; uniform vec3 uSkyC,uSunC,uFog; varying float a,d; varying vec2 u; void main(){ float f=texture2D(foam,vec2(u.x*1.7,u.y*.35+uTime*.55)).g,g=texture2D(foam,vec2(u.x*3.1+.3,u.y*.6+uTime*.9)).r; vec3 c=mix(vec3(.45,.68,.72),vec3(1.),clamp(f+g*.7,0.,1.))*(uSkyC*.7+uSunC*.35); gl_FragColor=vec4(mix(c,uFog,smoothstep(60.,290.,d)),a*clamp(.5+f*.8+g*.4,0.,1.)); }` });
/** running water on raised basins and standing waves (no mirror): colour.a = foam */
export const poolMat = (nrm, foam) => new T.ShaderMaterial({ uniforms: { ...U, nrm: { value: nrm }, foam: { value: foam } }, vertexShader: `${BEND} attribute vec4 acol; varying vec3 vW,vN; varying float a; void main(){ vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; vN=mat3(modelMatrix)*normal; a=acol.a; gl_Position=projectionMatrix*viewMatrix*bend(w); }`, fragmentShader: `${SKY}${FOG} uniform sampler2D nrm,foam; uniform float uTime,uCamZ; uniform vec3 uSkyC; varying vec3 vW,vN; varying float a; void main(){ vec2 p=vW.xz; vec3 m=texture2D(nrm,p*vec2(.2,.13)+vec2(0.,uTime*.13)).xyz*2.-1.; vec3 n=normalize(normalize(vN)+vec3(m.x,0.,-m.y)*.35),vd=normalize(cameraPosition-vW); float fr=.05+.9*pow(1.-max(dot(n,vd),0.),4.); vec3 r=reflect(-vd,n); vec3 c=mix(vec3(.02,.17,.17)*uSkyC,skyc(vec3(r.x,abs(r.y),r.z)),fr); float f=texture2D(foam,p*vec2(.18,.08)+vec2(0.,uTime*.16)).g,g=texture2D(foam,p*vec2(.45,.3)+vec2(0.,uTime*.3)).r; float k=clamp(smoothstep(.75-a*.6,1.15-a*.5,f*.8+g*.55)+a*a*.35,0.,1.); c=mix(c,vec3(.9,.95,.97)*(uSkyC*.8+uSunC*.3),k*.92); gl_FragColor=vec4(fogged(c,mix(uCamZ-vW.z,distance(vW,cameraPosition),uFree),vW.y),1.); }` });
/** people far off in the stands: pictures of the real models, four frames each (see fanPics in match.js) */
export const fanMat = map => new T.ShaderMaterial({ side: T.DoubleSide, uniforms: { ...U, map: { value: map }, uJoy: { value: 0 } }, vertexShader: `${BEND} attribute vec3 cell; uniform float uTime,uJoy; varying vec2 u; varying vec3 vW; varying float l; uniform vec3 uSun; void main(){ float t=uTime*(2.6+1.6*cell.z)+cell.z*40.,f=mod(floor(t*1.5),4.),on=step(fract(cell.z*13.7+floor(uTime*.21+cell.z*9.)*.37),.30+.70*uJoy); f=on*(f>2.5?2.:f+1.); u=vec2((uv.x*.96+.02+cell.x)/8.,1.-(cell.y*4.+f+1.-uv.y*.985)/8.); vec3 p=position; p.x+=.05*sin(t)*p.y*on; vec4 w=modelMatrix*instanceMatrix*vec4(p,1.); vec3 n=normalize(mat3(instanceMatrix)*vec3(0.,.35,-1.)); l=.62+.62*max(dot(n,uSun),0.)+.12*fract(cell.z*31.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*bend(w); }`, fragmentShader: `${SKY}${FOG} uniform sampler2D map; varying vec2 u; varying vec3 vW; varying float l; void main(){ vec4 a=texture2D(map,u); float k=(a.a-.5)/max(fwidth(a.a),.001)+.5; if(k<.3) discard; gl_FragColor=vec4(fogged(min(a.rgb/max(a.a,.3),vec3(1.3))*l,distance(vW,cameraPosition),vW.y),clamp(k,0.,1.)); }` });
/** windscreens: see-through, with the sky sliding over them */
export const paneMat = () => new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, uniforms: U, vertexShader: `${BEND} varying vec3 n,w; varying vec2 u; void main(){ u=uv; n=mat3(modelMatrix)*normal; vec4 p=modelMatrix*vec4(position,1.); w=p.xyz; gl_Position=projectionMatrix*viewMatrix*bend(p); }`, fragmentShader: `${SKY}${FOG}${ENV} uniform vec3 uGndC; varying vec3 n,w; varying vec2 u; void main(){ vec3 q=normalize(n),v=normalize(cameraPosition-w); if(dot(q,v)<0.) q=-q; float f=pow(1.-max(dot(q,v),0.),5.),d=.06*smoothstep(.55,1.,length((u-.5)*vec2(1.7,1.9))); vec3 r=reflect(-v,q),c=envc(r,uGndC*.5); float g=pow(max(dot(r,uSun),0.),300.); float a=clamp(.08+.80*f+d+g,0.,1.); gl_FragColor=vec4(c*(.07+.86*f)/a+vec3(.55,.5,.42)*d/a+uSunC*g*3.,a); }` });
export const shadeMat = () => new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: U, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, vertexShader: `${BEND} attribute vec4 acol; varying float a,d; varying vec2 u; void main(){ vec4 w=modelMatrix*vec4(position,1.); a=acol.a; u=uv; d=far(w); gl_Position=projectionMatrix*viewMatrix*bend(w); }`, fragmentShader: `uniform float uMirror,uShOn; varying float a,d; varying vec2 u; void main(){ if(uMirror>.5) discard; gl_FragColor=vec4(.015,.025,.05,mix(1.,.45,uShOn)*a*(1.-smoothstep(.15,1.,length(u)))*(1.-smoothstep(40.,240.,d))); }` });

/** Clouds: one tileable density texture projected on a plane, twice, lit towards the sun. */
export function sky(cloud) {
  const m = new T.Mesh(new T.SphereGeometry(1500, 24, 16), new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, depthTest: false, uniforms: { ...U, cl: { value: cloud }, uCl: { value: new T.Vector4(.9, .4, 1, 0) } },
    vertexShader: `varying vec3 d; void main(){ d=position; vec4 p=modelMatrix*vec4(position,1.); gl_Position=projectionMatrix*viewMatrix*p; }`,
    fragmentShader: `${SKY} varying vec3 d; uniform sampler2D cl; uniform vec4 uCl; uniform float uTime,uMirror,uNight;
void main(){ vec3 v=normalize(d); v.y=abs(v.y); vec3 c=skyc(v); if(uNight>.01){ vec2 g=vec2(atan(v.x,v.z)*58.,v.y*64.),ce=floor(g),q=fract(g)-.5; float h=fract(sin(dot(ce,vec2(127.1,311.7)))*43758.5); vec2 o=(vec2(fract(h*71.),fract(h*193.))-.5)*.7; c+=vec3(.9,.95,1.1)*uNight*smoothstep(.075,.0,length(q-o))*step(.80,h)*(.6+.6*sin(uTime*(1.+h*3.)+h*40.))*smoothstep(.06,.3,v.y); float md=dot(v,normalize(vec3(-.16,.40,-1.))); c+=uNight*(vec3(1.5,1.45,1.25)*smoothstep(.99905,.9992,md)*(1.-.8*smoothstep(.9990,.9993,dot(v,normalize(vec3(-.135,.415,-1.)))))+vec3(.16,.20,.30)*pow(max(md,0.),90.)); } vec2 p=v.xz/(v.y+.10)*.10+vec2(uTime*.0012,uTime*.002); float a=texture2D(cl,p).r,b=texture2D(cl,p*2.3+.3).r; float k=a*.72+b*.28; vec2 s=uSun.xz*.014; float l=texture2D(cl,p+s).r*.72+texture2D(cl,(p+s)*2.3+.3).r*.28; float den=smoothstep(.62-uCl.x*.5,.95-uCl.x*.25,k); float li=clamp(.55+(k-l)*3.2-den*.3,0.,1.); vec3 cc=mix(uZen*uCl.y,uHor*1.25*uCl.z,li); c=mix(c,cc,den*smoothstep(.0,.16,v.y)); c=mix(uFog,c,smoothstep(.0,.13,v.y)); gl_FragColor=vec4(c,1.); }` }));
  m.renderOrder = -10; m.frustumCulled = false; return m;
}
export function backdrop(map, arc = 2.25, h = 1237, y = -222) {
  const g = new T.CylinderGeometry(1100, 1100, h, 32, 1, true, Math.PI - arc / 2, arc); g.scale(-1, 1, 1);
  const m = new T.Mesh(g, new T.ShaderMaterial({ side: T.DoubleSide, transparent: true, depthWrite: false, uniforms: { ...U, map: { value: map }, uTint: { value: C(1, 1, 1) } },
    vertexShader: `varying vec2 u; varying float y; void main(){ u=uv; vec4 p=modelMatrix*vec4(position,1.); y=p.y; gl_Position=projectionMatrix*viewMatrix*p; gl_Position.z=gl_Position.w*.99999; }`,
    fragmentShader: `uniform sampler2D map; uniform vec3 uFog,uTint; varying vec2 u; varying float y; void main(){ vec4 c=texture2D(map,u); float e=smoothstep(0.,.07,u.x)*smoothstep(1.,.93,u.x); gl_FragColor=vec4(mix(uFog,c.rgb*uTint,.58),c.a*e); }` }));
  m.position.y = y + h / 2; m.renderOrder = -9; m.frustumCulled = false; return m;
}

/** Water: planar mirror + ripples + bank foam + rapids + the rider's wake (a small ring texture of past positions). */
export const WAKE = 256;
export function water(nrm, foam) {
  const wake = new T.DataTexture(new Float32Array(WAKE * 4), WAKE, 1, T.RGBAFormat, T.FloatType); wake.needsUpdate = true;
  const g = new T.PlaneGeometry(360, 330, 10, 80); g.rotateX(-Math.PI / 2); g.translate(0, 0, -150);
  const u = { ...U, nrm: { value: nrm }, foam: { value: foam }, mir: { value: null }, wake: { value: wake }, uRes: { value: new T.Vector2(1, 1) }, uDeep: { value: C(.02, .06, .06) }, uShal: { value: C(.1, .16, .1) }, uHalf: { value: 8 }, uRap: { value: .5 }, uP: { value: V3(0, 0, 0) }, uFlow: { value: 1 }, uMir: { value: 1 }, uWkS: { value: .25 }, uDry: { value: new T.Vector2(1e6, 1e6) } };
  const m = new T.Mesh(g, new T.ShaderMaterial({ uniforms: u,
    vertexShader: `${BEND} uniform float uTime; uniform vec2 uDry; varying vec3 vW; void main(){ vec4 w=modelMatrix*vec4(position,1.); w.y-=1.8*smoothstep(uDry.x-5.,uDry.x,-w.z)*(1.-smoothstep(uDry.y,uDry.y+5.,-w.z)); float k=smoothstep(120.,10.,uCamZ-w.z); w.y+=k*(sin(w.z*.55+uTime*1.6)*.05+sin(w.z*.21-uTime*.9+w.x*.3)*.06); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*bend(w); }`,
    fragmentShader: `${SKY}${FOG} uniform sampler2D nrm,foam,mir,wake; uniform vec2 uRes; uniform vec3 uDeep,uShal,uP,uSkyC; uniform float uTime,uHalf,uRap,uFlow,uMir,uCamZ,uWkS; varying vec3 vW;
void main(){ vec3 vd=cameraPosition-vW; float dist=length(vd); vd/=dist; vec2 p=vW.xz; float t=uTime*uFlow;
 vec3 n1=texture2D(nrm,p*vec2(.11,.075)+vec2(.01*t,t*.055)).xyz*2.-1., n2=texture2D(nrm,p*vec2(.29,.21)+vec2(-.03*t,t*.12)).xyz*2.-1., n3=texture2D(nrm,p*.027+vec2(t*.006,t*.018)).xyz*2.-1.;
 float fade=1./(1.+dist*.022); vec2 s=(n1.xy*.55+n2.xy*.42*fade+n3.xy*.5)*(.20+.22*uRap)*mix(.5,1.,fade);
 // wake: column = distance travelled, r = x then, g = strength then
 float q=uP.z*-1.-(-vW.z); float fw=0.,ed=0.; if(q>-.6&&q<62.){ float id=-vW.z/uWkS; float i0=floor(id); vec4 a=texture2D(wake,vec2((mod(i0,${WAKE}.)+.5)/${WAKE}.,.5)),b=texture2D(wake,vec2((mod(i0+1.,${WAKE}.)+.5)/${WAKE}.,.5)); a=mix(a,b,id-i0); float dx=vW.x-a.r; float w=.26+max(q,0.)*.115; float in_=smoothstep(w,w*.25,abs(dx)); ed=smoothstep(.42+q*.012,0.,abs(abs(dx)-w*1.02)); float life=exp(-max(q,0.)*.055)*a.g*smoothstep(-.6,.25,q); fw=in_*life*1.25; ed*=life; s+=vec2(sign(dx)*ed*.5+(n2.x*fw),n2.y*fw)*.9; }
 vec3 n=normalize(vec3(s.x,1.,-s.y)); float nv=max(dot(n,vd),0.); float fr=.03+.97*pow(1.-nv,4.2); fr=clamp(fr*1.1,0.,.93);
 vec3 r=reflect(-vd,n); vec3 rc=skyc(vec3(r.x,abs(r.y),r.z)); vec2 uv=gl_FragCoord.xy/uRes+vec2(s.x,-abs(s.y)*.8)*.16*mix(.35,1.,1.-fade*.3); if(uMir>.5) rc=texture2D(mir,clamp(uv,.002,.998)).rgb;
 float edge=uHalf-abs(vW.x); float sh=smoothstep(3.6,0.,edge+n3.x*1.2); vec3 body=mix(uDeep,uShal,sh*.8+.25*clamp(n1.y+n3.y+.2,0.,1.)); body*=uSkyC; vec3 c=mix(body,rc,fr); vec3 h=normalize(uSun+vd); c+=uSunC*pow(max(dot(n,h),0.),180.)*2.5;
 vec3 f1=texture2D(foam,p*vec2(.16,.085)+vec2(0.,t*.10)+s*.1).rgb,f2=texture2D(foam,p*vec2(.42,.3)+vec2(.02*t,t*.2)).rgb; 
 float rap=smoothstep(.98-.46*uRap,1.28-.40*uRap,f1.g*.72+texture2D(foam,p*vec2(.045,.014)+vec2(0.,t*.03)).g*.62)*uRap; float bk=smoothstep(1.3,.0,edge-.25+f1.g*1.1)*(.35+.65*uRap);
 float fo=clamp(rap+bk,0.,1.)*mix(f2.r*1.1,1.,f1.b*f1.g*.9); float wk=fw*(.45+.9*f2.g)*(.55+f2.r*.7)+ed*(.35+f2.r*.9)*.75; fo=clamp(fo*.85+wk,0.,1.); vec3 fc=vec3(.90,.95,.97)*(uSkyC*.80+uSunC*.35)*(.72+.28*f2.b); c=mix(c,fc,fo*.93);
 gl_FragColor=vec4(fogged(c,mix(uCamZ-vW.z,distance(vW,cameraPosition),uFree),0.),1.); }` }));
  m.frustumCulled = false; m.userData = { u, wake }; return m;
}

/** Soft sprites: spray, mist, embers. */
export class Puffs {
  constructor(n = 420) {
    this.n = n; this.i = 0; this.p = new Float32Array(n * 3); this.v = new Float32Array(n * 3); this.d = new Float32Array(n * 4); this.life = new Float32Array(n); this.max = new Float32Array(n).fill(1); this.g = new Float32Array(n); this.c = new Float32Array(n * 3);
    const g = this.geo = new T.BufferGeometry(); g.setAttribute('position', this.A = new T.BufferAttribute(this.p, 3)); g.setAttribute('d', this.D = new T.BufferAttribute(this.d, 4)); g.setAttribute('pc', this.CC = new T.BufferAttribute(this.c, 3));
    this.mesh = new T.Points(g, new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, uniforms: { ...U, uH: this.uH = { value: 800 } },
      vertexShader: `${BEND} attribute vec4 d; attribute vec3 pc; uniform float uH; varying vec4 o; varying vec3 k; void main(){ o=d; k=pc; vec4 v=viewMatrix*bend(vec4(position,1.)); gl_Position=projectionMatrix*v; gl_PointSize=d.w<.5?min(d.x*uH/max(.5,-v.z),110.):0.; o.y*=smoothstep(1.2,4.5,-v.z); if(d.y<=0.) gl_Position=vec4(9.); }`,
      fragmentShader: `varying vec4 o; varying vec3 k; uniform vec3 uSkyC,uSunC; void main(){ vec2 q=gl_PointCoord*2.-1.; float r=dot(q,q); if(r>1.) discard; float a=(1.-r); a*=a*o.y; vec3 c=o.z>.5?k*3.:k*(uSkyC*.8+uSunC*.35); gl_FragColor=vec4(c*a,o.z>.5?0.:a); }` })); this.mesh.frustumCulled = false; this.mesh.renderOrder = 5;
  }
  add(x, y, z, vx, vy, vz, size, life, grav = 9, alpha = .5, glow = 0, col = [.92, .97, 1]) { const i = this.i = (this.i + 1) % this.n, j = i * 3; this.p[j] = x; this.p[j + 1] = y; this.p[j + 2] = z; this.v[j] = vx; this.v[j + 1] = vy; this.v[j + 2] = vz; this.life[i] = this.max[i] = life; this.g[i] = grav; this.d[i * 4] = size; this.d[i * 4 + 1] = alpha; this.d[i * 4 + 2] = glow; this.d[i * 4 + 3] = 0; this.c.set(col, j); (this.al ||= new Float32Array(this.n))[i] = alpha; }
  step(dt) {
    for (let i = 0; i < this.n; i++) { if (this.life[i] <= 0) continue; const j = i * 3; this.life[i] -= dt; this.v[j + 1] -= this.g[i] * dt; for (let k = 0; k < 3; k++) this.p[j + k] += this.v[j + k] * dt; const q = Math.max(0, this.life[i] / this.max[i]); this.d[i * 4 + 1] = this.al[i] * Math.min(1, q * 1.6); this.d[i * 4] *= 1 + dt * 1.1; if (this.g[i] > 2 && this.p[j + 1] < -.1) this.life[i] = this.d[i * 4 + 1] = 0; }
    this.A.needsUpdate = this.D.needsUpdate = this.CC.needsUpdate = true;
  }
}

/** HDR scene → bloom → speed blur, tone curve, grade, vignette. */
/** Sun shadows. The wide map is redrawn only when the view has moved on; the fine one every frame. */
export class Shadows {
  constructor(r) {
    this.r = r; const rt = n => { const d = new T.DepthTexture(n, n, T.UnsignedIntType); d.compareFunction = T.LessEqualCompare; d.minFilter = d.magFilter = T.LinearFilter; return new T.WebGLRenderTarget(n, n, { depthTexture: d, format: T.RedFormat, minFilter: T.NearestFilter, magFilter: T.NearestFilter }); };
    this.A = rt(2048); this.A2 = rt(2048); this.B = rt(1024); this.px = new T.Scene(); this.px.matrixWorldAutoUpdate = false; this.mat4 = { value: new T.Matrix4() }; this.job = null; for (const k of [this.A, this.A2, this.B]) { r.setRenderTarget(k); r.clear(); } r.setRenderTarget(null); /* must exist even when shadows are off: an empty shadow sampler blanks every surface */ U.uShA.value = this.A.depthTexture; U.uShB.value = this.B.depthTexture; this.ca = new T.OrthographicCamera(-58, 58, 58, -58, 1, 320); this.cb = new T.OrthographicCamera(-15, 15, 15, -15, 1, 120); this.ca.layers.set(1); this.cb.layers.set(2); this.at = V3(1e9, 0, 0); this.sun = V3(0, 0, 0);
    const vs = 'varying vec2 u; attribute vec4 rig; uniform mat4 uB[24]; uniform float uSk; void main(){ u=uv; vec4 w=vec4(position,1.); if(uSk>.5) w=(uB[int(rig.x+.5)]*(rig.z/255.)+uB[int(rig.y+.5)]*(1.-rig.z/255.))*w;\n#ifdef USE_INSTANCING\nw=instanceMatrix*w;\n#endif\ngl_Position=projectionMatrix*viewMatrix*modelMatrix*w; }'; const un = () => ({ uB: { value: new Float32Array(384) }, uSk: { value: 0 } }); this.m = new T.ShaderMaterial({ uniforms: un(), vertexShader: vs, fragmentShader: 'void main(){ gl_FragColor=vec4(1.); }', side: T.DoubleSide, colorWrite: false }); this.ma = new T.ShaderMaterial({ uniforms: { ...un(), map: { value: null } }, vertexShader: vs, fragmentShader: 'varying vec2 u; uniform sampler2D map; void main(){ if(texture2D(map,u).a<.42) discard; gl_FragColor=vec4(1.); }', side: T.DoubleSide, colorWrite: false });
  }
  /** marks what casts a shadow: layer 1 scenery, 2 moving things, 3 leaves */
  tag(o, l) { o.traverse(m => { const a = m.material; if (!m.isMesh || !a?.defines || a.defines.FUR || a.transparent || !a.uniforms?.uFlash) return; if (a.defines.ALPHA) { m.layers.enable(3); this.ma.uniforms.map.value = a.uniforms.map.value; } else m.layers.enable(l); }); }
  aim(c, M, p, n) { const s = U.uSun.value, ext = c.right * 2, t = ext / n; c.position.copy(p).addScaledVector(s, c.far * .5); c.up.set(0, 1, 0); if (Math.abs(s.y) > .98) c.up.set(0, 0, 1); c.lookAt(p); c.updateMatrixWorld(); const q = p.clone().applyMatrix4(c.matrixWorldInverse.copy(c.matrixWorld).invert()), o = V3(0, 0, 0).applyMatrix4(c.matrixWorldInverse); void q; const dx = o.x % t, dy = o.y % t; c.position.add(V3(dx, dy, 0).applyQuaternion(c.quaternion)); c.updateMatrixWorld(); c.matrixWorldInverse.copy(c.matrixWorld).invert(); M.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse); }
  /** draws some objects into a map without touching the scene they belong to */
  cast(list, cam, leaves) { const p = this.px, r = this.r; p.children = list; p.overrideMaterial = this.m; r.render(p, cam); if (leaves) { p.overrideMaterial = this.ma; cam.layers.set(3); r.render(p, cam); cam.layers.set(1); } p.children = []; }
  /** far = point the wide map is centred on, near = the player. fixed = scenery in portions, moving = the rest. The wide map is drawn a few pieces per frame on a spare copy, then shown: redrawing it at once made the picture stutter. */
  run(fixed, moving, far, near, all) {
    if (this.off) { U.uShOn.value = 0; this.at.x = 1e9; this.job = null; return; }
    const r = this.r, auto = r.autoClear, s = U.uSun.value; U.uShOn.value = 1; r.autoClear = false; const d = this.at.distanceTo(far); all ||= d > 60; if (all) this.job = null;
    if (!this.job && (all || d > 9 || this.sun.distanceToSquared(s) > 1e-6)) { this.sun.copy(s); this.at.copy(far); this.aim(this.ca, this.mat4, far, 2048); this.job = { todo: fixed.slice(), n: Math.max(1, Math.ceil(fixed.length / 8)) }; r.setRenderTarget(this.A2); r.clear(); }
    if (this.job) { const j = this.job, l = j.todo.splice(0, all ? 1e9 : j.n).flat(); for (const o of l) o.updateMatrixWorld(); r.setRenderTarget(this.A2); this.cast(l, this.ca, 1); if (!j.todo.length) { [this.A, this.A2] = [this.A2, this.A]; U.uShA.value = this.A.depthTexture; U.uShMA.value.copy(this.mat4.value); this.job = null; } }
    for (const o of moving) o.updateMatrixWorld(); this.aim(this.cb, U.uShMB, near, 1024); r.setRenderTarget(this.B); r.clear(); /* bodies cast the shadow of their light copy */ const tw = []; for (const o of moving) o.traverseVisible(m => { const q = m.userData.lod; if (q && m.geometry === q[0]) { m.geometry = q[1]; tw.push(m); } }); this.cast(moving, this.cb); for (const m of tw) m.geometry = m.userData.lod[0]; r.autoClear = auto;
  }
}
export class Post {
  constructor(r) {
    this.r = r; this.cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); const tri = new T.BufferGeometry(); tri.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); this.q = new T.Mesh(tri); this.q.frustumCulled = false; this.sc = new T.Scene(); this.sc.add(this.q);
    const vs = `varying vec2 u; void main(){ u=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }`, mk = (f, un) => new T.ShaderMaterial({ vertexShader: vs, fragmentShader: f, uniforms: un, depthTest: false, depthWrite: false });
    this.down = mk(`varying vec2 u; uniform sampler2D s; uniform vec2 px; uniform float th; void main(){ vec3 c=(texture2D(s,u+px*vec2(-1,-1)).rgb+texture2D(s,u+px*vec2(1,-1)).rgb+texture2D(s,u+px*vec2(-1,1)).rgb+texture2D(s,u+px).rgb)*.25; c=min(c,vec3(12.)); float l=max(c.r,max(c.g,c.b)); gl_FragColor=vec4(c*(th>0.?smoothstep(th,th*2.2,l):1.),1.); }`, { s: { value: null }, px: { value: new T.Vector2() }, th: { value: 0 } });
    this.blur = mk(`varying vec2 u; uniform sampler2D s; uniform vec2 px; void main(){ vec3 c=texture2D(s,u).rgb*.227; c+=(texture2D(s,u+px*1.385).rgb+texture2D(s,u-px*1.385).rgb)*.316; c+=(texture2D(s,u+px*3.23).rgb+texture2D(s,u-px*3.23).rgb)*.0703; gl_FragColor=vec4(c,1.); }`, { s: { value: null }, px: { value: new T.Vector2() } });
    this.fin = mk(`varying vec2 u; uniform sampler2D s,b1,b2,ao; uniform float uAo; uniform vec2 uC; uniform float uB,uA,uR,uF,uSat; uniform vec3 uG,uFC; uniform vec2 sx;
vec3 sq(vec2 p){ vec3 c=texture2D(s,p).rgb; return c/(1.+max(c.r,max(c.g,c.b))); }
/* the picture at full sharpness: edges are strengthened where there is room, never beyond what surrounds them */
vec3 crisp(vec2 p){ vec3 e=sq(p),a=sq(p-vec2(0.,sx.y)),b=sq(p-vec2(sx.x,0.)),f=sq(p+vec2(sx.x,0.)),h=sq(p+vec2(0.,sx.y)); vec3 mn=min(e,min(min(a,b),min(f,h))),mx=max(e,max(max(a,b),max(f,h))); vec3 k=sqrt(clamp(min(mn,1.-mx)/max(mx,vec3(1e-4)),0.,1.))*-.17; vec3 c=clamp((e+k*(a+b+f+h))/(1.+4.*k),mn*.85,min(mx*1.1,vec3(.985))); return c/(1.-max(c.r,max(c.g,c.b))); }
vec3 tone(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
void main(){ vec2 d=u-uC; float r=length(d*vec2(uA,1./sqrt(uR))); float k=smoothstep(.46,.95,r)*uB*.55*(u.y<uC.y?.45:1.); float j=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453); vec3 c=vec3(0.); 
#if TAPS>1
if(k<.004) c=crisp(u); else { for(int i=0;i<TAPS;i++) c+=min(texture2D(s,u-d*k*(float(i)+j)/float(TAPS)).rgb,vec3(20.)); c/=float(TAPS); c=mix(crisp(u),c,smoothstep(.004,.02,k)); }
#else
c=crisp(u);
#endif
if(uAo>0.){ float o=texture2D(ao,u).r; c*=mix(vec3(1.),vec3(o*o*.55+o*.45)+vec3(.05,.03,.0)*(1.-o),uAo); } c+=texture2D(b1,u).rgb*.38+texture2D(b2,u).rgb*.42; c=tone(c*uG*.86); float l=dot(c,vec3(.3,.6,.1)); c=mix(vec3(l),c,uSat); c=mix(c,c*c*(3.-2.*c),.28); c*=1.-.42*smoothstep(.38,1.05,length((u-.5)*vec2(.85,1.15))*1.25); c=mix(c,uFC,uF); c=pow(c,vec3(1./2.2)); gl_FragColor=vec4(c+(j-.5)*.006,1.); }`, { s: { value: null }, b1: { value: null }, b2: { value: null }, uC: { value: new T.Vector2(.5, .52) }, uB: { value: 0 }, uA: { value: 1 }, uR: { value: 1 }, uF: { value: 0 }, uFC: { value: C(1, 1, 1) }, uG: { value: V3(1, 1, 1) }, uSat: { value: 1.05 }, ao: { value: null }, uAo: { value: 0 }, sx: { value: new T.Vector2() } });
    /* soft darkening in corners, under eaves and where things touch the ground, read from the depth of the picture */
    this.occ = mk(`varying vec2 u; uniform sampler2D s; uniform vec4 uP; uniform vec2 px; float dz(vec2 q){ float d=texture2D(s,q).r*2.-1.; return 2.*uP.z*uP.w/(uP.w+uP.z-d*(uP.w-uP.z)); } vec3 at(vec2 q){ q=(floor(q/px)+.5)*px; float z=dz(q); return vec3((q*2.-1.)*uP.xy*z,-z); }
void main(){ vec2 u0=(floor(u/px)+.5)*px; vec3 p=at(u0); float z=-p.z; if(z>70.){ gl_FragColor=vec4(1.); return; } vec3 r=at(u0+vec2(px.x,0.))-p,l=p-at(u0-vec2(px.x,0.)),t=at(u0+vec2(0.,px.y))-p,b=p-at(u0-vec2(0.,px.y)); vec3 n=normalize(cross(abs(r.z)<abs(l.z)?r:l,abs(t.z)<abs(b.z)?t:b)); ivec2 i=ivec2(gl_FragCoord.xy)&3; float j=float((i.x*5+i.y*9+((i.x^i.y)&1)*7)&15)/16.,o=0.,R=clamp(z*.055,.35,1.5); vec2 k=R/(uP.xy*z)*.5; k*=min(1.,.16/max(k.x,k.y));
for(int q=0;q<9;q++){ float f=(float(q)+.35+j*.6)/9.,a=(float(q)*.382+j)*6.2832; vec3 v=at(u+vec2(cos(a),sin(a))*k*f)-p; float d=length(v)+1e-4; o+=max(0.,dot(n,v)/d-.10-z*.0012)*smoothstep(R*1.5,R*.35,d); }
o=1.-o*2.3/9.; gl_FragColor=vec4(vec3(mix(clamp(o,0.,1.),1.,smoothstep(35.,70.,z))),1.); }`, { s: { value: null }, px: { value: new T.Vector2() }, uP: { value: new T.Vector4() } });
    this.even = mk(`varying vec2 u; uniform sampler2D s; uniform vec2 px; void main(){ vec2 q=u+px*.5; gl_FragColor=vec4(vec3((texture2D(s,q+px*vec2(-1.,-1.)).r+texture2D(s,q+px*vec2(1.,-1.)).r+texture2D(s,q+px*vec2(-1.,1.)).r+texture2D(s,q+px).r)*.25),1.); }`, { s: { value: null }, px: { value: new T.Vector2() } });
    this.fin.defines = { TAPS: 6 };
  }
  size(w, h, ms, occ) {
    for (const t of this.t || []) t.dispose(); const o = { type: T.HalfFloatType, depthBuffer: false }, a = (k) => new T.WebGLRenderTarget(Math.max(4, w / k | 0), Math.max(4, h / k | 0), o);
    this.fin.uniforms.sx.value.set(1 / w, 1 / h); this.scene = new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType, samples: ms }); if (occ) { this.scene.depthTexture = new T.DepthTexture(w, h, T.UnsignedIntType); this.o = new T.WebGLRenderTarget(w >> 1, h >> 1, { depthBuffer: false }); this.o2 = this.o.clone(); } else this.o = this.o2 = null; this.fin.uniforms.uAo.value = occ ? 1 : 0; this.mirror = new T.WebGLRenderTarget(w * .42 | 0, h * .42 | 0, { type: T.HalfFloatType }); this.a = a(4); this.b = a(4); this.c = a(12); this.d = a(12); this.t = [...(this.o ? [this.o, this.o2] : []), this.scene, this.mirror, this.a, this.b, this.c, this.d]; this.fin.uniforms.uA.value = Math.min(1, w / h); this.fin.uniforms.uR.value = Math.max(1, w / h);
  }
  pass(m, to) { this.q.material = m; this.r.setRenderTarget(to); this.r.render(this.sc, this.cam); }
  /** v: the camera that took the picture */
  run(v) {
    if (this.o && v) { const o = this.occ.uniforms, e = v.projectionMatrix.elements; o.s.value = this.scene.depthTexture; o.px.value.set(1 / this.scene.width, 1 / this.scene.height); o.uP.value.set(1 / e[0], 1 / e[5], v.near, v.far); this.pass(this.occ, this.o); this.even.uniforms.s.value = this.o.texture; this.even.uniforms.px.value.set(1 / this.o.width, 1 / this.o.height); this.pass(this.even, this.o2); this.fin.uniforms.ao.value = this.o2.texture; }
    const { down: d, blur: b, fin: f } = this, px = (m, t, x, y) => m.uniforms.px.value.set(x / t.width, y / t.height);
    d.uniforms.s.value = this.scene.texture; px(d, this.scene, 1, 1); d.uniforms.th.value = 1.15; this.pass(d, this.a); d.uniforms.s.value = this.a.texture; px(d, this.a, 1, 1); d.uniforms.th.value = 0; this.pass(d, this.c);
    for (const [x, y] of [[this.a, this.b], [this.c, this.d]]) { b.uniforms.s.value = x.texture; px(b, x, 1, 0); this.pass(b, y); b.uniforms.s.value = y.texture; px(b, x, 0, 1); this.pass(b, x); }
    f.uniforms.s.value = this.scene.texture; f.uniforms.b1.value = this.a.texture; f.uniforms.b2.value = this.c.texture; this.pass(f, null);
  }
}

/** Parts of props.bin as geometries; part.pivot is where the part attaches. */
export async function props(url = 'props.bin') {
  const r = await fetch(url); if (!r.ok) throw new Error('props ' + r.status); const b = await r.arrayBuffer(), n = new DataView(b).getUint32(0, true), h = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))), out = {};
  for (const k in h) { const { o, v, i, p, b: bo, y } = h[k]; let q = 4 + n + o; const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(b, q, v * 3), 3)); q += v * 12; const nb = new T.InterleavedBuffer(new Int8Array(b, q, v * 4), 4); g.setAttribute('normal', new T.InterleavedBufferAttribute(nb, 3, 0, true)); g.setAttribute('kind', new T.InterleavedBufferAttribute(nb, 1, 3)); q += v * 4; /* kind: 0 plain, 30 fur, 60 cloth */ g.setAttribute('acol', new T.BufferAttribute(new Uint8Array(b, q, v * 4), 4, true)); q += v * 4; g.setIndex(new T.BufferAttribute(new Uint32Array(b, q, i), 1)); if (bo) g.setAttribute('rig', new T.BufferAttribute(new Uint8Array(b, q + i * 4, v * 4), 4)); /* bone, bone, weight, length of hair */ g.setAttribute('uv', new T.BufferAttribute(new Float32Array(v * 2), 2)); out[k] = { geo: g, pivot: V3(...p), bones: bo, eyes: y }; }
  return out;
}
export { T };
