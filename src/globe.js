// Gerçek uydu görüntüsü kaplı küre + gerçek koordinatlı güzergâhlar.
const D = Math.PI / 180, AW = 1080, AH = 1240, CY = 620;
let gl, uni, ctx2;
async function initGlobe() {
  const cv = document.querySelector('#gl'), dpr = devicePixelRatio; cv.width = AW * dpr; cv.height = AH * dpr;
  const c2 = document.querySelector('#over'); c2.width = AW * dpr; c2.height = AH * dpr; ctx2 = c2.getContext('2d'); ctx2.scale(dpr, dpr);
  gl = cv.getContext('webgl2', { preserveDrawingBuffer: true, antialias: false }); if (!gl) throw Error('webgl yok');
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(o)); return o; };
  const p = gl.createProgram();
  gl.attachShader(p, sh(gl.VERTEX_SHADER, `#version 300 es
  in vec2 a;void main(){gl_Position=vec4(a,0,1);}`));
  gl.attachShader(p, sh(gl.FRAGMENT_SHADER, `#version 300 es
  precision highp float;uniform sampler2D W,E;uniform vec2 c;uniform float R,dpr;uniform vec2 sz;out vec4 o;const float PI=3.14159265;
  vec4 w4(float t){float a=t*t,b=a*t;return vec4(-b+3.*a-3.*t+1.,3.*b-6.*a+4.,-3.*b+3.*a+3.*t+1.,b)/6.;}
  vec3 bic(sampler2D s,vec2 uv){vec2 S=vec2(textureSize(s,0));vec2 p=uv*S-.5,f=fract(p);p-=f;vec4 x=w4(f.x),y=w4(f.y);
   vec4 k=vec4(x.x+x.y,x.z+x.w,y.x+y.y,y.z+y.w);vec4 q=vec4(p.x-.5+x.y/k.x,p.x+1.5+x.w/k.y,p.y-.5+y.y/k.z,p.y+1.5+y.w/k.w);
   float sx=k.x,sy=k.z;return mix(mix(textureLod(s,vec2(q.y,q.w)/S,0.).rgb,textureLod(s,vec2(q.x,q.w)/S,0.).rgb,sx),mix(textureLod(s,vec2(q.y,q.z)/S,0.).rgb,textureLod(s,vec2(q.x,q.z)/S,0.).rgb,sx),sy);}
  void main(){vec2 q=(vec2(gl_FragCoord.x,sz.y-gl_FragCoord.y)/dpr-vec2(540.,${CY}.));float r=length(q)/R;
   if(r>1.){float g=exp(-(r-1.)*R/38.);o=vec4(vec3(.012,.018,.035)+vec3(.25,.5,.95)*g*.75,1.);return;}
   vec3 v=vec3(q.x/R,-q.y/R,sqrt(1.-r*r));float s=sin(c.y),k=cos(c.y);
   float lat=asin(clamp(v.y*k+v.z*s,-1.,1.)),lon=c.x+atan(v.x,v.z*k-v.y*s);
   float u=fract(lon/(2.*PI)+.5),w=.5-lat/PI;vec3 t=u<.5?bic(W,vec2(u*2.,w)):bic(E,vec2(u*2.-1.,w));
   t=pow(t,vec3(.82))*1.12;float sh=mix(1.,.45+.55*pow(v.z,.45),smoothstep(3000.,700.,R));t*=sh;t+=vec3(.2,.42,.8)*pow(1.-v.z,4.)*.6;o=vec4(t,1.);}`));
  gl.linkProgram(p); gl.useProgram(p);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.bindAttribLocation(p, 0, 'a'); gl.vertexAttribPointer(gl.getAttribLocation(p, 'a'), 2, gl.FLOAT, false, 0, 0);
  uni = n => gl.getUniformLocation(p, n);
  for (const [i, n] of ['w', 'e'].entries()) {
    const im = new Image(); im.src = `${n}.jpg`.replace(/^/, 'map/'); await im.decode();
    gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB8, gl.RGB, gl.UNSIGNED_BYTE, im);
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
  }
  gl.uniform1i(uni('W'), 0); gl.uniform1i(uni('E'), 1); gl.uniform1f(uni('dpr'), dpr); gl.uniform2f(uni('sz'), cv.width, cv.height); gl.viewport(0, 0, cv.width, cv.height);
}
const PLACES = { 'Üsküp': [21.43, 42.0], 'Zagreb': [15.98, 45.81], 'Paris': [2.35, 48.86], 'Londra': [-.13, 51.51], 'Dublin': [-6.27, 53.35], 'Kalküta': [88.36, 22.57],
  'Kluşino': [35.0, 55.67], 'Lyubertsi': [37.9, 55.68], 'Saratov': [46.03, 51.53], 'Orenburg': [55.1, 51.77], 'Baykonur': [63.34, 45.92], 'İniş: Engels yakını': [46.0, 51.27] };
// Dublin - Süveyş - Kalküta deniz yolunun ana dönüş noktaları (yaklaşık)
const SEA = [[-6.2, 53.3], [-5.6, 51.8], [-6.5, 49], [-10, 43.5], [-9.9, 38.5], [-9, 36.6], [-5.6, 35.95], [0, 36.6], [10, 37.8], [15, 36], [24, 33.8], [32.4, 31.4], [32.5, 29.8], [34.2, 27.2], [38.5, 20.5], [43.2, 12.8], [51.5, 12.8], [65, 10], [77, 6.6], [80.5, 5.6], [82.5, 7.5], [85, 13.5], [88.1, 20.8], [88.36, 22.57]];
const xyz = ([a, b]) => [Math.cos(b * D) * Math.cos(a * D), Math.cos(b * D) * Math.sin(a * D), Math.sin(b * D)];
function great(a, b, n = 40) { const A = xyz(a), B = xyz(b), w = Math.acos(Math.min(1, A[0] * B[0] + A[1] * B[1] + A[2] * B[2])), r = [];
  for (let i = 0; i <= n; i++) { const t = i / n, p = Math.sin((1 - t) * w) / Math.sin(w), q = Math.sin(t * w) / Math.sin(w), v = A.map((x, k) => x * p + B[k] * q); r.push([Math.atan2(v[1], v[0]) / D, Math.asin(v[2]) / D]); } return r; }
const chain = ps => ps.slice(1).flatMap((p, i) => great(ps[i], p, 24));
function orbit() { // Vostok 1 yer izi: eğim 64,95°, 108 dakika, Dünya'nın dönüşü dahil
  const i = 64.95 * D, u0 = Math.asin(Math.sin(45.92 * D) / Math.sin(i)), u1 = 2 * Math.PI + Math.asin(Math.sin(51.27 * D) / Math.sin(i)), r = []; let prev, base = 0;
  const nd = u => Math.atan2(Math.cos(i) * Math.sin(u), Math.cos(u)) / D; let acc = 0, last = nd(u0);
  for (let k = 0; k <= 400; k++) { const f = k / 400, u = u0 + (u1 - u0) * f, n = nd(u); let d = n - last; if (d < -180) d += 360; acc += d; last = n; r.push([63.34 + acc - 15.04 * 1.8 * f, Math.asin(Math.sin(i) * Math.sin(u)) / D]); }
  const e = r[400][0] - 360 - 46.0; return r.map(([a, b], k) => [a - e * k / 400, b]); }
const ROUTES = { sea: () => chain(SEA), orbit };
function drawGlobe(m, v, dur) {
  const f = Math.min(1, v / (m.move || dur)), e = f * f * (3 - 2 * f), [a, b] = m.view;
  const lon = a[0] + (b[0] - a[0]) * e, lat = a[1] + (b[1] - a[1]) * e, R = Math.exp(Math.log(a[2]) + (Math.log(b[2]) - Math.log(a[2])) * e);
  gl.uniform2f(uni('c'), lon * D, lat * D); gl.uniform1f(uni('R'), R); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.finish();
  const g = ctx2, sl = Math.sin(lat * D), cl = Math.cos(lat * D); g.clearRect(0, 0, AW, AH); g.lineJoin = g.lineCap = 'round';
  const P = ([x, y]) => { const l = (x - lon) * D, s = Math.sin(y * D), c = Math.cos(y * D), k = Math.cos(l); return [540 + R * c * Math.sin(l), CY - R * (cl * s - sl * c * k), sl * s + cl * c * k]; };
  const line = (pts, w, col, dash) => { g.beginPath(); let on = false; for (const p of pts) { const q = P(p); if (q[2] < .02) { on = false; continue; } on ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]); on = true; } g.setLineDash(dash || []); g.lineWidth = w; g.strokeStyle = col; g.stroke(); g.setLineDash([]); };
  const ca = Math.min(1, Math.max(0, (R - 900) / 1500)) * .55;
  if (ca > 0) for (const c of COAST) { const q = P(c[0]); if (q[2] < .1 || q[0] < -900 || q[0] > 1980 || q[1] < -900 || q[1] > 2140) { if (c.length < 400) continue; } line(c, 1.3, `rgba(255,255,255,${ca})`); }
  const col = '#ffcf4a';
  if (m.route) { const pts = ROUTES[m.route] ? ROUTES[m.route]() : chain(m.route.split('>').map(n => PLACES[n]));
    const h = Math.min(1, Math.max(0, (v - (m.delay ?? .5)) / (m.draw || dur - 1.2))), n = h * (pts.length - 1), k = Math.floor(n), s = pts.slice(0, k + 1);
    if (k < pts.length - 1) s.push(pts[k].map((x, i) => x + (pts[k + 1][i] - x) * (n - k)));
    if (s.length > 1) { line(s, 13, 'rgba(0,0,0,.45)'); line(s, 7, col, m.route === 'sea' ? [16, 13] : null); }
    const q = P(s.at(-1)); if (q[2] > .02 && h > 0) { g.beginPath(); g.arc(q[0], q[1], 13, 0, 7); g.fillStyle = '#fff'; g.fill(); g.lineWidth = 5; g.strokeStyle = col; g.stroke(); } }
  for (const [name, at, side] of m.pins || []) { const o = Math.min(1, Math.max(0, (v - at) * 4)); if (!o) continue; const q = P(PLACES[name]); if (q[2] < .05) continue;
    g.globalAlpha = o; const pul = (v * 1.1) % 1; g.beginPath(); g.arc(q[0], q[1], 12 + 34 * pul, 0, 7); g.lineWidth = 4; g.strokeStyle = `rgba(255,207,74,${1 - pul})`; g.stroke();
    g.beginPath(); g.arc(q[0], q[1], 12, 0, 7); g.fillStyle = col; g.fill(); g.lineWidth = 4; g.strokeStyle = '#111'; g.stroke();
    g.font = '700 38px Inter'; const w = g.measureText(name).width, L = side === 'l', up = side === 'u', dn = side === 'd'; const x = up || dn ? q[0] - w / 2 : L ? q[0] - w - 42 : q[0] + 42, y = q[1] + (up ? -52 : dn ? 52 : 0);
    g.fillStyle = 'rgba(10,14,24,.82)'; g.fillRect(x - 14, y - 29, w + 28, 58); g.fillStyle = '#fff'; g.textBaseline = 'middle'; g.fillText(name, x, y + 1); g.globalAlpha = 1; }
}
