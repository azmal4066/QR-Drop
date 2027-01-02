(() => {
  const ON = __ON__;
  if (!ON || matchMedia('(prefers-reduced-motion: reduce)').matches) { window.qrverse?.stop(); return; }
  if (window.qrverse) return;

  const FRAG = `
precision highp float;
uniform vec2 res; uniform float time, mode, world; uniform vec3 P[5]; uniform vec2 cam; uniform vec3 C[3];
float hash(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float noise(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
 return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
 mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){float v=0.,a=.5;for(int i=0;i< 5;i++){v+=a*noise(p);p*=2.03;a*=.5;}return v;}
vec3 air(int k){return k==0?vec3(.3,.65,1.):k==1?vec3(1.,.38,.12):k==2?vec3(.65,.9,1.):k==3?vec3(1.,.75,.5):vec3(.75,.35,1.);}
vec3 ground(int k,float h,vec3 p){
 if(k==0) return h<.5?mix(vec3(.01,.08,.25),vec3(.03,.35,.55),h*2.):mix(vec3(.12,.45,.15),vec3(.55,.45,.3),(h-.5)*5.);
 if(k==1) return mix(vec3(1.5,.45,.05),vec3(.09,.04,.04),smoothstep(.4,.52,h));
 if(k==2) return mix(vec3(.25,.5,.75),vec3(.96,.98,1.),smoothstep(.35,.65,h));
 if(k==3){float b=sin(p.y*14.+fbm(p*3.)*5.);return mix(vec3(.75,.4,.2),vec3(.98,.86,.65),b*.5+.5);}
 return mix(vec3(.08,.02,.18),mix(vec3(.5,.12,.7),vec3(.2,1.,.8),smoothstep(.6,.75,h)),smoothstep(.38,.62,h));}
vec3 stars(vec2 uv){vec3 c=vec3(.012,.012,.04);
 float n=fbm(vec3(uv*2.2,time*.01));c+=mix(vec3(.25,.03,.35),vec3(.02,.2,.4),fbm(vec3(uv*1.4,4.)))*n*n*1.3;
 for(float s=1.;s<=3.;s++){vec2 g=uv*(30.*s),id=floor(g),f=fract(g)-.5;float h=hash(vec3(id,s));
  if(h>.93)c+=vec3(.7,.8,1.)*smoothstep(.18,0.,length(f))*(.6+.4*sin(time*2.+h*90.));}
 return c;}
float land(vec2 p){float v=0.,a=.5;for(int i=0;i< 5;i++){v+=a*noise(vec3(p,world));p*=2.07;a*=.5;}return v;}
vec3 surface(vec2 uv){
 int k=int(world);vec3 ro=vec3(time*.25,1.25,time*.6),rd=normalize(vec3(uv.x+cam.x,uv.y-.18+cam.y,1.1));
 vec3 sun=normalize(vec3(.4,.35,.8)),sky=mix(air(k)*.75,vec3(.01,.01,.05),clamp(rd.y*2.2,0.,1.));
 sky+=air(k)*pow(max(dot(rd,sun),0.),60.)+stars(rd.xy*1.5)*clamp(rd.y*3.,0.,1.)*.6;
 float t=.1,hit=0.;
 for(int i=0;i< 90;i++){vec3 p=ro+rd*t;float d=p.y-land(p.xz*.7)*1.35;
  if(d<.002*t){hit=1.;break;}t+=d*.45;if(t>18.)break;}
 if(hit<.5)return sky;
 vec3 p=ro+rd*t;float h=land(p.xz*.7),e=.02;
 vec3 n=normalize(vec3(h-land((p.xz+vec2(e,0.))*.7),e/1.35,h-land((p.xz+vec2(0.,e))*.7)));
 vec3 col=ground(k,h,vec3(p.x,h*3.,p.z))*(.25+.95*max(dot(n,sun),0.));
 if(k==1&&h<.44)col=vec3(1.6,.5,.08)*(.8+.4*noise(vec3(p.xz*5.,time)));
 return mix(col,air(k)*.6,1.-exp(-t*t*.008));}
float sm(float a,float b,float k){float h=clamp(.5+.5*(b-a)/k,0.,1.);return mix(b,a,h)-k*h*(1.-h);}
float ell(vec3 p,vec3 r){float a=length(p/r),b=length(p/(r*r));return a*(a-1.)/b;}
float seg(vec3 p,vec3 a,vec3 b,float r){vec3 d=b-a;return length(p-a-d*clamp(dot(p-a,d)/dot(d,d),0.,1.))-r;}
float body(vec3 p,int k){
 if(k==3){ vec3 q=vec3(abs(p.x),p.yz);
  float d=sm(ell(p-vec3(0.,.08,0.),vec3(.4,.34,.26)),ell(p-vec3(0.,-.34,0.),vec3(.2,.3,.18)),.15);
  d=sm(d,ell(p-vec3(0.,.48,.05),vec3(.17,.15,.16)),.08);
  d=min(d,seg(q,vec3(.1,.57,0.),vec3(.34,.86,-.05),.045));
  d=sm(d,seg(q,vec3(.34,.24,0.),vec3(.78,.42,.1),.09),.08);
  d=sm(d,seg(q,vec3(.3,-.02,0.),vec3(.72,-.34,.15),.08),.08);
  d=min(d,min(length(q-vec3(.82,.47,.12))-.14,length(q-vec3(.76,-.4,.17))-.12));
  return d+(noise(p*11.)-.5)*.035;}
 if(k==4){float d=9.;vec3 a=vec3(0.,.35,.15);
  for(int i=1;i<=9;i++){float f=float(i);vec3 b=vec3(sin(time*2.+f*.8)*.4*min(f/3.,1.),.35-f*.13,cos(time*2.+f*.8)*.2);
   d=sm(d,seg(p,a,b,.17-f*.013),.07);a=b;}
  vec3 q=vec3(abs(p.x),p.yz);
  d=sm(d,ell(p-vec3(0.,.42,.22),vec3(.2,.17,.3)),.08);
  d=min(d,seg(q,vec3(.1,.53,.15),vec3(.38,.88,-.1),.03));
  return min(d,seg(q,vec3(.15,.38,.4),vec3(.55,.3,.35),.018));}
 if(k==0){ vec3 q=vec3(abs(p.x),p.yz);
  float d=length(p-vec3(0.,.42,0.))-.23;
  d=min(d,sm(ell(p-vec3(0.,-.02,0.),vec3(.3,.27,.22)),ell(p-vec3(0.,-.38,0.),vec3(.14,.24,.14)),.12));
  d=min(d,seg(q,vec3(.42,.08,0.),vec3(.58,-.3,.15),.08));
  d=min(d,length(q-vec3(.62,-.44,.18))-.11);
  return min(d,length(vec2(length(p.xz)-.38,p.y-.74))-.025);}
 if(k==1){ p.y-=sin(time*1.6-p.x*2.2)*.1*(p.x+.3);
  float d=ell(p,vec3(.8,.32,.34));
  d=sm(d,seg(p,vec3(-.6,0.,0.),vec3(-.95,.02,0.),.07),.15);
  d=sm(d,ell(p-vec3(-1.02,.02,0.),vec3(.14,.035,.36)),.08);
  return sm(d,ell(vec3(p.x-.1,p.y+.24,abs(p.z)-.36),vec3(.16,.04,.3)),.08);}
 p.y-=sin(time*2.6)*p.x*p.x*.45;
 float d=ell(p,vec3(.95,.07+.12*max(0.,1.-abs(p.x)*1.6),.5*max(.12,1.-abs(p.x)*.85)));
 return min(d*.7,seg(p,vec3(0.,0.,-.4),vec3(0.,.05,-1.),.025));}
vec3 being(vec3 col,int i,vec3 at){
  vec2 q=(gl_FragCoord.xy-at.xy)/at.z;
  if(dot(q,q)>1.7)return col;
  float yaw=sin(time*.4+float(i)*2.)*.4,pit=i==2?.9:.12;
  mat3 Y=mat3(cos(yaw),0.,sin(yaw),0.,1.,0.,-sin(yaw),0.,cos(yaw));
  mat3 X=mat3(1.,0.,0.,0.,cos(pit),-sin(pit),0.,sin(pit),cos(pit));
  mat3 M=Y*X;
  vec3 ro=M*vec3(q,2.),rd=M*vec3(0.,0.,-1.);float t=0.,near=9.;
  for(int s=0;s< 64;s++){float d=body(ro+rd*t,i);near=min(near,d);
   if(d<.002){
    vec3 p=ro+rd*t;vec2 e=vec2(.004,0.);
    vec3 n=normalize(vec3(body(p+e.xyy,i)-body(p-e.xyy,i),body(p+e.yxy,i)-body(p-e.yxy,i),body(p+e.yyx,i)-body(p-e.yyx,i)));
    vec3 L=M*normalize(vec3(-.6,.6,.6)),r=reflect(rd,n);
    float dif=max(dot(n,L),0.),spec=pow(max(dot(r,L),0.),40.),rim=pow(1.-max(dot(n,-rd),0.),3.);
    vec3 env=mix(vec3(.05,.03,.12),vec3(.45,.6,.9),r.y*.5+.5)+vec3(1.,.5,.2)*pow(max(r.x,0.),6.);
    float grain=fbm(p*9.);
    vec3 c;
    if(i==0){c=env*.75+vec3(.22,.24,.28)*dif+vec3(spec);c*=.85+.3*grain;
     c+=vec3(.1,.9,1.)*(1.-smoothstep(.04,.09,length(p.xy-vec2(0.,.43)))*step(0.,p.z)+1.-smoothstep(.05,.1,length(p.xy-vec2(0.,.02)))*step(0.,p.z)+step(.7,p.y))*1.4;}
    else if(i==1){c=mix(vec3(.75,.8,.85),vec3(.07,.15,.3),smoothstep(-.12,.08,p.y))*(.15+dif)*(.7+.6*grain)+spec*.4+rim*vec3(.2,.6,1.);
     c+=vec3(.2,1.,.9)*smoothstep(.72,.8,noise(p*16.))*step(0.,p.y);
     c=mix(c,vec3(.01),1.-smoothstep(.03,.05,length(p.xy-vec2(.55,0.))));}
    else if(i==3){c=vec3(.09,.06,.07)*(.3+1.4*dif)*(.5+grain)+env*.12+spec*.4+rim*vec3(1.,.3,.05);
     c+=vec3(2.,.6,.05)*(1.-smoothstep(0.,.07,abs(noise(p*7.+vec3(0.,-time*.4,0.))-.5)));
     c+=vec3(2.,1.5,.3)*(1.-smoothstep(.025,.045,length(vec2(abs(p.x)-.065,p.y-.5))))*step(.1,p.z);}
    else if(i==4){float sc=noise(p*26.);c=mix(vec3(.02,.2,.28),vec3(.1,.55,.6),sc)*(.2+1.2*dif)+env*.25+spec+rim*vec3(.3,.9,1.);
     c+=vec3(.6,.9,1.)*(1.-smoothstep(0.,.03,abs(noise(p*4.+vec3(time*2.))-.5)))*.9;
     c+=vec3(2.,2.,1.)*(1.-smoothstep(.025,.045,length(vec2(abs(p.x)-.1,p.y-.48))))*step(.3,p.z);}
    else{c=vec3(.18,.05,.3)*(.3+dif)+env*.2+spec+rim*vec3(1.,.3,.8);
     c+=vec3(1.,.35,.75)*smoothstep(0.,.06,.06-abs(noise(p*6.+vec3(0.,0.,time*.3))-.5));}
    near=0.;col=c;break;}
   t+=d*.8;if(t>4.)break;}
  if(near>0.)col+=(i==0?vec3(.1,.7,1.):i==1?vec3(.2,.9,.8):i==2?vec3(1.,.25,.7):i==3?vec3(1.,.35,.05):vec3(.3,.8,1.))*exp(-near*14.)*.3;
   return col;}
vec3 beings(vec3 col){
 for(int i=0;i< 3;i++)col=being(col,i,C[i]);
 // energy beam from the sentinel to one of the others
 float f=fract(time*.35);
 if(f<.4){vec2 a=C[0].xy,b=mod(floor(time*.35),2.)< 1.?C[1].xy:C[2].xy,pa=gl_FragCoord.xy-a,ba=b-a;
  float h=clamp(dot(pa,ba)/dot(ba,ba),0.,1.),u=f/.4;
  float d=length(pa-ba*h)+(noise(vec3(h*24.,time*18.,0.))-.5)*10.;
  col+=vec3(.5,.85,1.)*(2./(abs(d)+1.5))*step(h,u*1.3)*step(u*1.3-.45,h);
  col+=vec3(1.,.8,.6)*exp(-length(gl_FragCoord.xy-b)/(C[0].z*.25))*smoothstep(.7,1.,u);}
 return col;}
void main(){
 float m=min(res.x,res.y);vec2 uv=(gl_FragCoord.xy-.5*res)/m;
 if(mode>.5&&mode< 1.5){gl_FragColor=vec4(surface(uv),1.);return;}
 vec3 col=stars(uv+cam*.08),sun=normalize(vec3(-.6,.5,.6));
 for(int i=0;i< 5;i++){
  vec2 q=(gl_FragCoord.xy-P[i].xy)/P[i].z;float d=length(q);
  col+=air(i)*exp(-abs(d-1.)*9.)*.45*step(1.,d);
  if(d< 1.){vec3 n=vec3(q,sqrt(1.-d*d));float a=time*.08+float(i);
   vec3 s=vec3(n.x*cos(a)+n.z*sin(a),n.y,n.z*cos(a)-n.x*sin(a));
   float fine=fbm(s*11.),h=fbm(s*2.6+float(i)*7.)*.72+fine*.23+fbm(s*47.)*.09-.02;
   vec3 ls=vec3(sun.x*cos(a)+sun.z*sin(a),sun.y,sun.z*cos(a)-sun.x*sin(a));
   vec3 c=ground(i,h,s)*(.08+1.15*max(dot(n,sun),0.));
   if(i!=3)c*=1.+clamp((fine-fbm((s+ls*.015)*11.))*3.,-.4,.6);
   c*=.9+.2*noise(s*130.);
   if(i==0&&h<.5)c+=vec3(.9,.95,1.)*pow(max(dot(reflect(-sun,n),vec3(0.,0.,1.)),0.),35.)*.7;
   if(i==1&&h<.45)c+=vec3(.9,.25,0.);
   if(i==0||i==4)c=mix(c,vec3(1.),smoothstep(.55,.75,fbm(s*4.+time*.03))*.7*max(dot(n,sun),.1));
   c+=air(i)*pow(1.-n.z,2.5)*.9;col=mix(c,col,smoothstep(1.-3./P[i].z,1.,d));}
  if(i==3){vec2 r=vec2(q.x+q.y*.25,(q.y-q.x*.25)*3.4);float rr=length(r);
   if(rr>1.35&&rr< 2.2&&(q.y-q.x*.25< 0.||d>1.))col=mix(col,vec3(.95,.8,.6)*(.6+.5*noise(vec3(rr*22.))),.75);}
 }
 if(mode<.5)col=beings(col);else col=being(col*.75,world<.5?3:4,C[0]);
 gl_FragColor=vec4(col,1.);}`;

  const names = ['Veyra, the ocean world', 'Cindral, the lava world', 'Glacine, the ice world', 'Mirelle, the ringed giant', 'Thornix, the crystal world'];
  const spots = [[-.62, .34, .17], [.66, .4, .13], [-.5, -.42, .11], [.55, -.28, .2], [0, .04, .09]];

  const el = (tag, css, parent, text) => {
    const n = document.createElement(tag); n.style.cssText = css; if (text) n.textContent = text;
    parent.appendChild(n); return n;
  };
  const host = document.querySelector('.stApp') || document.body;
  const cv = el('canvas', '', host);
  const gl = cv.getContext('webgl');
  if (!gl) { cv.remove(); return; }
  const style = el('style', '', document.head, '[data-testid="stMain"],[data-testid="stHeader"]{position:relative;z-index:1}');
  const pill = 'position:fixed;z-index:1002;border:1px solid #fff6;border-radius:30px;padding:11px 18px;background:#0a0b24cc;color:#fff;font-weight:800;cursor:pointer;';
  const open = el('button', pill + 'right:14px;bottom:14px', document.body, '🪐 Multiverse');
  const back = el('button', pill + 'left:14px;top:14px;display:none', document.body, '← Back');
  const label = el('div', pill + 'left:50%;bottom:18px;transform:translateX(-50%);display:none;cursor:default;text-align:center;width:max-content;max-width:90vw', document.body);

  const make = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(s)); return s; };
  const prog = gl.createProgram();
  gl.attachShader(prog, make(gl.VERTEX_SHADER, 'attribute vec2 p;void main(){gl_Position=vec4(p,0,1);}'));
  gl.attachShader(prog, make(gl.FRAGMENT_SHADER, FRAG));
  gl.linkProgram(prog); gl.useProgram(prog);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(prog, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  const U = n => gl.getUniformLocation(prog, n);
  const u = { res: U('res'), time: U('time'), mode: U('mode'), world: U('world'), P: U('P'), cam: U('cam'), C: U('C') };

  let slow = 33, prev = 0, explore = false, mode = 0, world = 0, target = -1, raf, last = 0, pinch = 0;
  const cam = { x: 0, y: 0, z: 1 }, want = { x: 0, y: 0, z: 1 }, look = { x: 0, y: 0 };

  function size() {
    // up to 4K; lowered automatically when the device cannot keep up
    const best = Math.min(Math.max(devicePixelRatio || 1, 1.5), 3840 / innerWidth);
    // cap the pixels drawn per frame: a full 4K shader can stall a laptop GPU
    const budget = mode === 1 ? 6e5 : explore ? 2e6 : 9e5;
    const scale = Math.min(best, Math.sqrt(budget / (innerWidth * innerHeight)));
    cv.width = innerWidth * scale; cv.height = innerHeight * scale;
    cv.style.cssText = `position:fixed;inset:0;width:100vw;height:100vh;z-index:${explore ? 1001 : 0};` +
      (explore ? 'touch-action:none;cursor:grab' : 'pointer-events:none');
    gl.viewport(0, 0, cv.width, cv.height);
  }
  // planet position and radius in canvas pixels
  const place = (i, t) => {
    const m = Math.min(cv.width, cv.height), [x, y, r] = spots[i];
    return [cv.width / 2 + (x - cam.x + Math.sin(t / 9 + i) * .015) * cam.z * m,
      cv.height / 2 + (y - cam.y + Math.cos(t / 11 + i) * .015) * cam.z * m, r * cam.z * m];
  };

  function show() {
    open.style.display = explore ? 'none' : '';
    if (start) start.style.display = explore ? 'none' : '';
    back.style.display = label.style.display = explore ? '' : 'none';
    label.textContent = mode ? names[world] : 'Tap a planet to fly into it';
    size();
  }
  function reset() { mode = 0; target = -1; Object.assign(want, { x: 0, y: 0, z: 1 }); Object.assign(cam, want); }
  open.onclick = () => { explore = true; reset(); show(); };
  back.onclick = () => { if (mode === 2) return battle(false); if (!mode) explore = false; reset(); show(); };
  function enter(i) { mode = 1; world = i; target = -1; Object.assign(look, { x: 0, y: 0 }); show(); }

  function zoom(f) {
    if (mode) { if (f < 1) { reset(); show(); } return; }
    want.z = Math.max(.6, Math.min(14, want.z * f)); target = -1;
    if (f > 1) {  // head for the planet nearest the middle
      const d = i => Math.hypot(spots[i][0] - want.x, spots[i][1] - want.y);
      const i = [0, 1, 2, 3, 4].sort((a, b) => d(a) - d(b))[0];
      want.x += (spots[i][0] - want.x) * .35; want.y += (spots[i][1] - want.y) * .35;
    }
  }
  cv.onwheel = e => { e.preventDefault(); zoom(e.deltaY < 0 ? 1.18 : .85); };
  cv.onpointerdown = e => {
    if (mode) return;
    const s = cv.width / innerWidth, px = e.clientX * s, py = cv.height - e.clientY * s;
    for (let i = 0; i < 5; i++) {
      const [x, y, r] = place(i, last / 1000);
      if (Math.hypot(px - x, py - y) < r * 1.3) { target = i; Object.assign(want, { x: spots[i][0], y: spots[i][1], z: 1.1 / spots[i][2] }); }
    }
  };
  cv.onpointermove = e => { if (mode) Object.assign(look, { x: e.clientX / innerWidth - .5, y: .5 - e.clientY / innerHeight }); };
  cv.ontouchmove = e => {
    if (e.touches.length !== 2) return;
    const d = Math.hypot(e.touches[0].clientX - e.touches[1].clientX, e.touches[0].clientY - e.touches[1].clientY);
    if (pinch) zoom(d / pinch);
    pinch = d;
  };
  cv.ontouchend = () => { pinch = 0; };
  const key = e => { if (e.key === 'Escape' && explore) back.onclick(); };

  function draw(now) {
    raf = requestAnimationFrame(draw);
    const gap = now - (prev || now);
    slow = slow * .9 + Math.min(gap, 300) * .1; prev = now;
    slowFrames = gap > 200 && !document.hidden ? slowFrames + 1 : 0;
    if (slowFrames > 20 && !explore) return window.qrverse.stop();  // too slow for this device
    if (gl.isContextLost()) return window.qrverse.stop();
    if (!explore && now - last < Math.min(120, Math.max(30, slow * 1.5))) return;
    last = now;
    for (const k of ['x', 'y', 'z']) cam[k] += (want[k] - cam[k]) * .06;
    if (target >= 0 && cam.z > want.z * .85) enter(target);
    if (!mode && explore && cam.z > 9) {
      const i = [0, 1, 2, 3, 4].find(i => Math.hypot(spots[i][0] - cam.x, spots[i][1] - cam.y) < spots[i][2]);
      if (i !== undefined) enter(i);
    }
    const t = now / 1000;
    gl.uniform2f(u.res, cv.width, cv.height); gl.uniform1f(u.time, t % 600);
    gl.uniform1f(u.mode, mode); gl.uniform1f(u.world, world);
    gl.uniform2f(u.cam, mode ? look.x : cam.x, mode ? look.y : cam.y);
    gl.uniform3fv(u.P, [0, 1, 2, 3, 4].flatMap(i => place(i, t)));
    const m = Math.min(cv.width, cv.height);
    if (mode === 2) fight(t); else
    gl.uniform3fv(u.C, [[-.34, .17, .17], [.34, .2, .17], [.3, -.26, .15]].flatMap(([x, y, r], i) =>
      [cv.width * (.5 + x * 1.05) + Math.sin(t * .5 + i * 2) * m * .07, cv.height * (.5 + y) + Math.cos(t * .7 + i) * m * .05, r * m]));
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }

  const fg = el('canvas', 'position:fixed;inset:0;width:100vw;height:100vh;z-index:1001;display:none;touch-action:none;cursor:crosshair', document.body);
  const g2 = fg.getContext('2d');
  const start = el('button', pill + 'right:14px;bottom:70px', document.body, '⚔ Battle');
  const foes = ['Agnivar, the magma titan', 'Neelakshi, the storm serpent'];
  let game = null;
  const newGame = () => ({ boss: 0, hp: 100, me: 100, orbs: [], shots: [], next: 0, down: 0, over: '', x: innerWidth / 2, y: innerHeight * .42, r: 0, then: 0 });
  function battle(on) {
    explore = on; mode = on ? 2 : 0; world = 0; game = on ? newGame() : null;
    reset(); if (on) mode = 2;
    fg.style.display = on ? '' : 'none';
    show(); start.style.display = on ? 'none' : '';
    if (on) label.textContent = 'Tap the boss to attack. Hold for a power blast. Tap fireballs to block.';
  }
  start.onclick = () => battle(true);
  fg.onpointerdown = () => { if (game) game.down = performance.now(); };
  fg.onpointerup = e => {
    if (!game) return;
    if (game.over) { game = newGame(); world = 0; return; }
    const power = performance.now() - game.down > 600, x = e.clientX, y = e.clientY;
    game.shots.push({ x, y, life: 1, power });
    const n = game.orbs.length;
    game.orbs = game.orbs.filter(o => Math.hypot(o.px - x, o.py - y) > o.pr + (power ? 110 : 30));
    if (n === game.orbs.length && Math.hypot(game.x - x, game.y - y) < game.r) game.hp -= power ? 11 : 3;
    if (game.hp > 0) return;
    if (game.boss === 0) { game.boss = world = 1; game.hp = 100; game.orbs = []; }
    else game.over = 'You win. Tap to play again.';
  };
  function glow(x, y, r, c) {
    const grad = g2.createRadialGradient(x, y, 0, x, y, r);
    grad.addColorStop(0, '#fff'); grad.addColorStop(.35, c); grad.addColorStop(1, 'transparent');
    g2.fillStyle = grad; g2.fillRect(x - r, y - r, r * 2, r * 2);
  }
  function fight(t) {
    const G = game, W = innerWidth, H = innerHeight, d = Math.min(devicePixelRatio || 1, 2);
    const dt = Math.min(t - (G.then || t), .1); G.then = t;
    fg.width = W * d; fg.height = H * d; g2.setTransform(d, 0, 0, d, 0, 0);
    G.r = Math.min(W, H) * .22;
    G.x = W / 2 + Math.sin(t * (G.boss ? 1.3 : .8)) * W * .27; G.y = H * .45 + Math.sin(t * 1.9) * H * .07;
    const k = cv.width / W;
    gl.uniform3fv(u.C, [G.x * k, cv.height - G.y * k, G.r * k, 0, 0, 1, 0, 0, 1]);
    if (!G.over && t > G.next) {
      G.next = t + (G.boss ? 1.1 : 1.6);
      G.orbs.push({ x: G.x, y: G.y, tx: W * (.15 + Math.random() * .7), q: 0, px: G.x, py: G.y, pr: 14 });
    }
    G.orbs.forEach(o => {
      o.q += dt / 2.6; o.px = o.x + (o.tx - o.x) * o.q; o.py = o.y + (H * .9 - o.y) * o.q * o.q; o.pr = 14 + o.q * 34;
      glow(o.px, o.py, o.pr * 1.6, G.boss ? '#3cf' : '#f60');
      if (o.q >= 1) G.me -= 10;
    });
    G.orbs = G.orbs.filter(o => o.q < 1);
    G.shots = G.shots.filter(b => (b.life -= dt * 3) > 0);
    G.shots.forEach(b => {
      g2.globalAlpha = b.life; g2.strokeStyle = b.power ? '#ffd54a' : '#7ff';
      [b.power ? 26 : 10, b.power ? 8 : 3].forEach(w => { g2.lineWidth = w; g2.beginPath(); g2.moveTo(W / 2, H); g2.lineTo(b.x, b.y); g2.stroke(); });
      glow(b.x, b.y, b.power ? 130 : 50, b.power ? '#fa0' : '#3ef'); g2.globalAlpha = 1;
    });
    if (G.down && performance.now() - G.down > 600) glow(W / 2, H - 40, 70, '#fa0');
    if (G.me <= 0) { G.over = 'You lost. Tap to try again.'; G.orbs = []; }
    const bar = (y, v, c, text) => {
      const w = Math.min(420, W - 40), x = (W - w) / 2;
      g2.fillStyle = '#0009'; g2.fillRect(x, y, w, 16);
      g2.fillStyle = c; g2.fillRect(x, y, w * Math.max(0, v) / 100, 16);
      g2.fillStyle = '#fff'; g2.font = '800 14px sans-serif'; g2.textAlign = 'center'; g2.fillText(text, W / 2, y + 32);
    };
    bar(70, G.hp, '#ff4f6d', foes[G.boss]); bar(H - 140, G.me, '#5cffb0', 'You');
    if (G.over) { g2.font = '800 26px sans-serif'; g2.fillText(G.over, W / 2, H / 2); }
  }

  // if the GPU gives up, remove the 3D layer so the app stays readable
  cv.addEventListener('webglcontextlost', () => window.qrverse?.stop());
  let slowFrames = 0;
  addEventListener('resize', size); addEventListener('keydown', key);
  window.qrverse = { stop() {
    cancelAnimationFrame(raf); removeEventListener('resize', size); removeEventListener('keydown', key);
    [cv, style, open, back, label, fg, start].forEach(n => n.remove()); delete window.qrverse;
  } };
  show(); raf = requestAnimationFrame(draw);
})();
