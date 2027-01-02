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
vec3 beings(vec3 col){
 for(int i=0;i< 3;i++){
  vec2 q=(gl_FragCoord.xy-C[i].xy)/C[i].z;
  if(dot(q,q)>1.7)continue;
  float yaw=sin(time*.4+float(i)*2.)*.6,pit=i==2?.9:.15;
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
    else{c=vec3(.18,.05,.3)*(.3+dif)+env*.2+spec+rim*vec3(1.,.3,.8);
     c+=vec3(1.,.35,.75)*smoothstep(0.,.06,.06-abs(noise(p*6.+vec3(0.,0.,time*.3))-.5));}
    near=0.;col=c;break;}
   t+=d*.8;if(t>4.)break;}
  if(near>0.)col+=(i==0?vec3(.1,.7,1.):i==1?vec3(.2,.9,.8):vec3(1.,.25,.7))*exp(-near*14.)*.3;
 }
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
 if(mode>.5){gl_FragColor=vec4(surface(uv),1.);return;}
 vec3 col=stars(uv+cam*.08),sun=normalize(vec3(-.6,.5,.6));
 for(int i=0;i< 5;i++){
  vec2 q=(gl_FragCoord.xy-P[i].xy)/P[i].z;float d=length(q);
  col+=air(i)*exp(-abs(d-1.)*9.)*.45*step(1.,d);
  if(d< 1.){vec3 n=vec3(q,sqrt(1.-d*d));float a=time*.08+float(i);
   vec3 s=vec3(n.x*cos(a)+n.z*sin(a),n.y,n.z*cos(a)-n.x*sin(a));
   float h=fbm(s*2.6+float(i)*7.)*.75+fbm(s*11.)*.25;
   vec3 c=ground(i,h,s)*(.08+1.15*max(dot(n,sun),0.));
   if(i==1&&h<.45)c+=vec3(.9,.25,0.);
   if(i==0||i==4)c=mix(c,vec3(1.),smoothstep(.55,.75,fbm(s*4.+time*.03))*.7*max(dot(n,sun),.1));
   c+=air(i)*pow(1.-n.z,2.5)*.9;col=mix(c,col,smoothstep(1.-3./P[i].z,1.,d));}
  if(i==3){vec2 r=vec2(q.x+q.y*.25,(q.y-q.x*.25)*3.4);float rr=length(r);
   if(rr>1.35&&rr< 2.2&&(q.y-q.x*.25< 0.||d>1.))col=mix(col,vec3(.95,.8,.6)*(.6+.5*noise(vec3(rr*22.))),.75);}
 }
 col=beings(col);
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

  let quality = 1, slow = 33, prev = 0, explore = false, mode = 0, world = 0, target = -1, raf, last = 0, pinch = 0;
  const cam = { x: 0, y: 0, z: 1 }, want = { x: 0, y: 0, z: 1 }, look = { x: 0, y: 0 };

  function size() {
    // up to 4K; lowered automatically when the device cannot keep up
    const scale = Math.min(devicePixelRatio || 1, 3840 / innerWidth) * quality * (mode ? .7 : 1);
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
    back.style.display = label.style.display = explore ? '' : 'none';
    label.textContent = mode ? names[world] : 'Tap a planet to fly into it';
    size();
  }
  function reset() { mode = 0; target = -1; Object.assign(want, { x: 0, y: 0, z: 1 }); Object.assign(cam, want); }
  open.onclick = () => { explore = true; reset(); show(); };
  back.onclick = () => { if (!mode) explore = false; reset(); show(); };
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
    slow = slow * .9 + Math.min(now - (prev || now), 300) * .1; prev = now;
    if (slow > 45 && quality > .35) { quality *= .75; slow = 33; size(); }
    if (!explore && now - last < 30) return;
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
    gl.uniform3fv(u.C, [[-.34, .17, .17], [.34, .2, .17], [.3, -.26, .15]].flatMap(([x, y, r], i) =>
      [cv.width * (.5 + x * 1.05) + Math.sin(t * .5 + i * 2) * m * .07, cv.height * (.5 + y) + Math.cos(t * .7 + i) * m * .05, r * m]));
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }

  addEventListener('resize', size); addEventListener('keydown', key);
  window.qrverse = { stop() {
    cancelAnimationFrame(raf); removeEventListener('resize', size); removeEventListener('keydown', key);
    [cv, style, open, back, label].forEach(n => n.remove()); delete window.qrverse;
  } };
  size(); raf = requestAnimationFrame(draw);
})();
