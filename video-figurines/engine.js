// Moteur commun : rendu Three.js de figurines en plastique articulées, décors, sous-titres.
// Chaque vidéo (videos/<id>.js) importe ce module ; la chronologie vient de build/<id>/timeline.json.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
export { THREE };

export const W = 720, H = 1280;
export const VID = new URLSearchParams(location.search).get('v');
export const TL = await (await fetch(`build/${VID}/timeline.json`)).json();
await document.fonts.load('800 40px Baloo');
await document.fonts.load('700 40px Baloo');
// ------------------------------------------------------------------ utils
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
const ease = t => (t = clamp(t), t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const easeOut = t => 1 - Math.pow(1 - clamp(t), 3);
const backOut = t => { t = clamp(t); const c1 = 2.2, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); };
function keys(u, arr) {
  if (u <= arr[0][0]) return arr[0][1];
  for (let i = 0; i < arr.length - 1; i++) {
    const [t0, v0] = arr[i], [t1, v1] = arr[i + 1];
    if (u <= t1) {
      const k = ease((u - t0) / (t1 - t0));
      return Array.isArray(v0) ? v0.map((v, j) => lerp(v, v1[j], k)) : lerp(v0, v1, k);
    }
  }
  return arr[arr.length - 1][1];
}
let seed = 11;
const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

// ------------------------------------------------------------------ renderer
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
document.getElementById('stage').prepend(renderer.domElement);

const scene = new THREE.Scene();
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.45;
const camera = new THREE.PerspectiveCamera(38, W / H, 0.1, 400);
scene.add(camera);

const hemi = new THREE.HemisphereLight(0xfff4e6, 0x6a5a7a, 1.1);
scene.add(hemi);
const key = new THREE.DirectionalLight(0xfff1dd, 2.2);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
Object.assign(key.shadow.camera, { left: -30, right: 30, top: 30, bottom: -30, near: 1, far: 120 });
key.shadow.bias = -0.0004;
key.shadow.radius = 4;
scene.add(key, key.target);

// ------------------------------------------------------------------ matériaux
const matCache = {};
function plastic(color, o = {}) {
  const k = color + JSON.stringify(o);
  if (!matCache[k]) matCache[k] = new THREE.MeshPhysicalMaterial({
    color, roughness: 0.36, metalness: 0, clearcoat: 0.7, clearcoatRoughness: 0.18, ...o });
  return matCache[k];
}
const matte = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.85, ...o });
const glow = color => new THREE.MeshBasicMaterial({ color, toneMapped: false });
const BLACK = plastic(0x161616, { clearcoat: 1 });

function mesh(geo, mat, x = 0, y = 0, z = 0, parent) {
  const m = new THREE.Mesh(geo, mat);
  m.position.set(x, y, z);
  m.castShadow = true;
  m.receiveShadow = true;
  if (parent) parent.add(m);
  return m;
}
const rbox = (w, h, d, r = 0.12) => new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2, h / 2, d / 2) * 0.99);

function canvasTex(w, h, draw) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const g = c.getContext('2d');
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  tex.redraw = (...a) => { draw(g, w, h, ...a); tex.needsUpdate = true; };
  tex.redraw();
  return tex;
}
function rr(g, x, y, w, h, r) { g.beginPath(); g.roundRect(x, y, w, h, r); }

// ------------------------------------------------------------------ figurine
function makeFigure(o) {
  const root = new THREE.Group();
  const body = new THREE.Group();
  root.add(body);
  const skin = plastic(o.skin);
  const shirt = plastic(o.shirt);
  const pants = plastic(o.pants);
  const f = { root, body, o };

  // jambes
  f.legs = [-1, 1].map(s => {
    const hip = new THREE.Group();
    hip.position.set(s * 0.53, 3.0, 0);
    body.add(hip);
    mesh(rbox(0.98, 2.7, 1.12, 0.2), pants, 0, -1.3, 0, hip);
    mesh(rbox(1.02, 0.42, 1.42, 0.16), plastic(o.shoes || 0x2b2b2b), 0, -2.75, 0.14, hip);
    return hip;
  });
  mesh(rbox(2.16, 0.62, 1.2, 0.2), pants, 0, 3.1, 0, body);

  // torse trapézoïdal
  const sh = new THREE.Shape();
  sh.moveTo(-1.1, 0); sh.lineTo(1.1, 0); sh.lineTo(1.0, 2.05);
  sh.quadraticCurveTo(0.98, 2.45, 0.55, 2.5); sh.lineTo(-0.55, 2.5);
  sh.quadraticCurveTo(-0.98, 2.45, -1.0, 2.05); sh.closePath();
  const tg = new THREE.ExtrudeGeometry(sh, { depth: 0.9, bevelEnabled: true, bevelThickness: 0.14, bevelSize: 0.12, bevelSegments: 4 });
  tg.translate(0, 0, -0.45);
  f.torso = mesh(tg, shirt, 0, 3.3, 0, body);
  if (o.tie) {
    const ts = new THREE.Shape();
    ts.moveTo(-0.13, 2.4); ts.lineTo(0.13, 2.4); ts.lineTo(0.2, 0.7); ts.lineTo(0, 0.45); ts.lineTo(-0.2, 0.7); ts.closePath();
    mesh(new THREE.ExtrudeGeometry(ts, { depth: 0.05, bevelEnabled: false }), plastic(o.tie), 0, 3.3, 0.6, body);
    const col = new THREE.Shape();
    col.moveTo(-0.55, 2.55); col.lineTo(0, 2.1); col.lineTo(0.55, 2.55); col.lineTo(0.35, 2.6); col.lineTo(0, 2.35); col.lineTo(-0.35, 2.6);
    mesh(new THREE.ExtrudeGeometry(col, { depth: 0.06, bevelEnabled: false }), plastic(0xffffff), 0, 3.3, 0.6, body);
  }
  if (o.blazer) { // revers de veste sur haut sombre
    const v = new THREE.Shape();
    v.moveTo(-0.5, 2.55); v.lineTo(0.5, 2.55); v.lineTo(0, 0.9); v.closePath();
    mesh(new THREE.ExtrudeGeometry(v, { depth: 0.05, bevelEnabled: false }), plastic(o.blazer), 0, 3.3, 0.6, body);
  }
  if (o.hoodie) {
    const hood = new THREE.Mesh(new THREE.TorusGeometry(0.75, 0.28, 10, 24), shirt);
    hood.rotation.x = Math.PI / 2 - 0.25; hood.position.set(0, 5.75, -0.2); body.add(hood);
    mesh(rbox(1.3, 0.55, 0.12, 0.1), plastic(new THREE.Color(o.shirt).multiplyScalar(0.85).getHex()), 0, 3.85, 0.63, body);
    [-0.25, 0.25].forEach(x => mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.8), plastic(0xffffff), x, 5.25, 0.62, body));
  }

  // bras + mains en C
  const handGeo = new THREE.TorusGeometry(0.3, 0.15, 10, 24, Math.PI * 1.45);
  handGeo.rotateZ(Math.PI / 2 - (Math.PI * 1.45 + Math.PI * 2) / 2);
  handGeo.rotateX(Math.PI / 2);
  f.arms = [-1, 1].map(s => {
    const shd = new THREE.Group();
    shd.position.set(s * 1.2, 5.45, 0);
    body.add(shd);
    const arm = mesh(new THREE.CapsuleGeometry(0.37, 1.45, 6, 14), shirt, s * 0.08, -0.85, 0, shd);
    arm.rotation.z = s * 0.08;
    const hand = new THREE.Group();
    hand.position.set(s * 0.16, -2.0, 0.05);
    shd.add(hand);
    mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.35, 12), skin, 0, 0.1, 0, hand);
    mesh(handGeo, skin, 0, -0.25, 0.1, hand);
    shd.userData.hand = hand;
    return shd;
  });

  // tête
  mesh(new THREE.CylinderGeometry(0.4, 0.4, 0.35, 16), skin, 0, 5.88, 0, body);
  const head = new THREE.Group();
  head.position.set(0, 5.98, 0);
  body.add(head);
  f.head = head;
  const hm = mesh(new THREE.SphereGeometry(1, 40, 28), skin, 0, 1.05, 0, head);
  hm.scale.set(1.0, 1.1, 0.97);
  const eyeGeo = new THREE.SphereGeometry(0.115, 16, 12);
  f.eyes = [-1, 1].map(s => { const e = mesh(eyeGeo, BLACK, s * 0.34, 1.2, 0.9, head); e.scale.set(1, 1.15, 0.5); return e; });
  const browGeo = rbox(0.34, 0.075, 0.06, 0.03);
  f.brows = [-1, 1].map(s => mesh(browGeo, BLACK, s * 0.36, 1.5, 0.86, head));
  f.brows.forEach(b => { b.castShadow = false; });
  const smile = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.045, 8, 24, Math.PI), BLACK);
  smile.rotation.z = Math.PI; smile.position.set(0, 0.93, 0.92); smile.scale.set(1, 0.75, 1); head.add(smile);
  const open = new THREE.Group();
  open.position.set(0, 0.8, 0.9); head.add(open);
  const om = new THREE.Mesh(new THREE.CircleGeometry(0.27, 28), plastic(0x3a0d10));
  om.scale.set(1.1, 1, 1); open.add(om);
  const tongue = new THREE.Mesh(new THREE.CircleGeometry(0.15, 20), plastic(0xd9545e));
  tongue.position.set(0, -0.12, 0.01); tongue.scale.set(1.3, 0.6, 1); open.add(tongue);
  open.rotation.x = -0.35;
  const flat = mesh(rbox(0.38, 0.06, 0.05, 0.025), BLACK, 0, 0.85, 0.94, head);
  f.mouth = { smile, open, flat };
  if (o.cheeks) [-1, 1].forEach(s => {
    const c = new THREE.Mesh(new THREE.CircleGeometry(0.16, 20), new THREE.MeshBasicMaterial({ color: 0xff8f9a, transparent: true, opacity: 0.45 }));
    c.position.set(s * 0.6, 0.95, 0.79); c.rotation.y = s * 0.6; head.add(c);
  });

  // cheveux
  const hair = plastic(o.hair);
  const cap = mesh(new THREE.SphereGeometry(1.1, 40, 20, 0, Math.PI * 2, 0, o.style === 'short' ? 1.1 : 1.02), hair, 0, 1.12, 0, head);
  cap.scale.set(1.04, 1.08, 1.06);
  if (o.style === 'short' || o.style === 'pony') {
    const back = mesh(new THREE.CylinderGeometry(1.1, 1.06, 1.2, 32, 1, true, Math.PI * 0.42, Math.PI * 1.16), hair, 0, 1.15, 0, head);
    back.material = plastic(o.hair, { side: THREE.DoubleSide });
    // barbe + moustache
    if (o.style === 'pony') {
      const p = mesh(new THREE.CapsuleGeometry(0.42, 1.3, 6, 12), hair, 0, 1.0, -1.3, head); p.rotation.x = 0.35;
      mesh(new THREE.TorusGeometry(0.3, 0.1, 8, 16), plastic(0xe85a7a), 0, 1.75, -1.15, head).rotation.x = 1.2;
    } else {
    f.mustache = mesh(rbox(0.7, 0.17, 0.14, 0.07), hair, 0, 1.0, 0.92, head);
    const chin = mesh(new THREE.SphereGeometry(0.55, 20, 12, 0, Math.PI * 2, Math.PI * 0.55, Math.PI * 0.45), hair, 0, 0.72, 0.42, head);
    chin.scale.set(1.25, 0.9, 1.0);
    }
  } else {
    const long = new THREE.CylinderGeometry(1.12, 1.32, 2.5, 36, 1, true, Math.PI * 0.27, Math.PI * 1.46);
    const lm = mesh(long, plastic(o.hair, { side: THREE.DoubleSide }), 0, 0.15, -0.02, head);
    lm.scale.z = 1.04;
    if (o.style === 'bun') mesh(new THREE.SphereGeometry(0.55, 24, 16), hair, 0, 2.35, -0.35, head);
    if (o.style === 'pony') { const p = mesh(new THREE.CapsuleGeometry(0.4, 1.0, 6, 12), hair, 0, 1.2, -1.35, head); p.rotation.x = 0.5; }
  }
  if (o.glasses) {
    const gl = new THREE.Group(); gl.position.set(0, 1.22, 0.98); head.add(gl);
    f.glasses = gl;
    [-1, 1].forEach(s => mesh(new THREE.TorusGeometry(0.24, 0.04, 8, 24), BLACK, s * 0.34, 0, 0, gl));
    mesh(new THREE.BoxGeometry(0.2, 0.04, 0.04), BLACK, 0, 0.03, 0, gl);
    const lens = new THREE.Mesh(new THREE.CircleGeometry(0.22, 20), new THREE.MeshBasicMaterial({ color: 0x9fd8ff, transparent: true, opacity: 0.35, toneMapped: false }));
    [-1, 1].forEach(s => { const l = lens.clone(); l.position.x = s * 0.34; gl.add(l); f.lenses = (f.lenses || []).concat(l); });
  }

  // pose
  f.set = (p = {}) => {
    const d = { armL: [0, 0], armR: [0, 0], legs: [0, 0], head: [0, 0, 0], lean: [0, 0], ...p };
    f.arms[0].rotation.set(d.armL[0], 0, -(d.armL[1] || 0));
    f.arms[1].rotation.set(d.armR[0], 0, d.armR[1] || 0);
    f.legs[0].rotation.x = d.legs[0];
    f.legs[1].rotation.x = d.legs[1];
    head.rotation.set(d.head[0], d.head[1], d.head[2]);
    body.rotation.set(d.lean[0], 0, d.lean[1]);
    body.position.y = d.bob || 0;
    // expression
    const ex = d.face || 'smile';
    const talk = d.talk || 0;
    smile.visible = talk < 0.12 && (ex === 'smile' || ex === 'sad');
    smile.rotation.z = ex === 'sad' ? 0 : Math.PI;
    smile.position.y = ex === 'sad' ? 0.72 : 0.93;
    flat.visible = talk < 0.12 && ex === 'flat';
    open.visible = talk >= 0.12 || ex === 'open' || ex === 'o';
    const oy = talk >= 0.12 ? 0.25 + talk * 0.85 : ex === 'open' ? 1.05 : 0.6;
    open.scale.set(ex === 'o' && talk < 0.12 ? 0.6 : 0.9, oy, 1);
    smile.scale.set(1, ex === 'smile' && d.big ? 1.15 : 0.75, 1);
    const B = { sad: [0.45, 0.02, 0], neutral: [0, 0, 0], angry: [-0.35, -0.05, 0], worried: [0.4, 0.04, 0], up: [0, 0.14, 0], smug: [0.3, 0.1, 1] }[d.brows || 'neutral'];
    f.brows.forEach((b, i) => {
      const s = i === 0 ? -1 : 1;
      b.rotation.z = -s * B[0];
      b.position.y = 1.5 + B[1] + (B[2] && i === 1 ? 0.12 : 0);
    });
    const bl = d.blink ? 0.12 : 1;
    f.eyes.forEach(e => { e.scale.y = 1.15 * bl; });
  };
  f.set();
  return f;
}

function wrap(g, text, x, y, mw, lh) {
  const words = text.split(' '); let line = '', yy = y;
  for (const wd of words) {
    const t = line ? line + ' ' + wd : wd;
    if (g.measureText(t).width > mw && line) { g.fillText(line, x, yy); line = wd; yy += lh; } else line = t;
  }
  g.fillText(line, x, yy);
}
const sets = {};
function floorTex(c1, c2, kind) {
  const t = canvasTex(512, 512, (g, w, h) => {
    if (kind === 'planks') {
      for (let i = 0; i < 8; i++) {
        g.fillStyle = i % 2 ? c1 : c2; g.fillRect(0, i * 64, w, 64);
        g.fillStyle = 'rgba(0,0,0,.12)'; g.fillRect(0, i * 64, w, 3);
        g.fillRect(((i * 173) % 400) + 40, i * 64, 3, 64);
      }
    } else {
      for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { g.fillStyle = (i + j) % 2 ? c1 : c2; g.fillRect(i * 64, j * 64, 64, 64); }
    }
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(4, 4);
  return t;
}
function room(name, { wall, wall2, floor }) {
  const g = newSet(name);
  const fl = mesh(new THREE.PlaneGeometry(60, 50), new THREE.MeshStandardMaterial({ map: floor, roughness: 0.6 }), 0, 0, 0, g);
  fl.rotation.x = -Math.PI / 2; fl.position.z = 3;
  const bw = mesh(new THREE.PlaneGeometry(60, 30), matte(wall), 0, 15, -10, g);
  const lw = mesh(new THREE.PlaneGeometry(50, 30), matte(wall2 || wall), -15, 15, 3, g); lw.rotation.y = Math.PI / 2;
  const rw = mesh(new THREE.PlaneGeometry(50, 30), matte(wall2 || wall), 15, 15, 3, g); rw.rotation.y = -Math.PI / 2;
  mesh(new THREE.BoxGeometry(60, 0.8, 0.3), matte(0xffffff), 0, 0.4, -9.85, g); // plinthe
  return g;
}
function windowNight(parent, x, y, z, w = 7, h = 6, day = false) {
  const tex = canvasTex(256, 220, (g, cw, ch) => {
    const gr = g.createLinearGradient(0, 0, 0, ch);
    if (day) { gr.addColorStop(0, '#8fd3ff'); gr.addColorStop(1, '#e6f6ff'); }
    else { gr.addColorStop(0, '#0b1640'); gr.addColorStop(1, '#2a4a8a'); }
    g.fillStyle = gr; g.fillRect(0, 0, cw, ch);
    if (!day) {
      g.fillStyle = '#fff'; for (let i = 0; i < 40; i++) g.fillRect((i * 97) % cw, (i * 53) % (ch * 0.7), 2, 2);
      g.fillStyle = '#fff6c9'; g.beginPath(); g.arc(cw * 0.72, ch * 0.28, 24, 0, 7); g.fill();
      g.fillStyle = '#111a3a'; for (let i = 0; i < 6; i++) g.fillRect(i * 45, ch - 40 - (i * 29) % 50, 40, 90);
      g.fillStyle = '#ffd66b'; for (let i = 0; i < 12; i++) g.fillRect(8 + (i * 47) % 240, ch - 30 - (i * 13) % 40, 5, 6);
    } else {
      g.fillStyle = '#fff'; [[60, 60], [150, 90], [200, 40]].forEach(([a, b]) => { g.beginPath(); g.arc(a, b, 22, 0, 7); g.arc(a + 25, b, 18, 0, 7); g.fill(); });
    }
  });
  const gl = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false }));
  gl.position.set(x, y, z); parent.add(gl);
  const fm = plastic(0xffffff);
  mesh(new THREE.BoxGeometry(w + 0.8, 0.4, 0.5), fm, x, y + h / 2, z, parent);
  mesh(new THREE.BoxGeometry(w + 1.4, 0.45, 0.9), fm, x, y - h / 2, z + 0.2, parent);
  mesh(new THREE.BoxGeometry(0.4, h, 0.5), fm, x - w / 2, y, z, parent);
  mesh(new THREE.BoxGeometry(0.4, h, 0.5), fm, x + w / 2, y, z, parent);
  mesh(new THREE.BoxGeometry(0.25, h, 0.3), fm, x, y, z, parent);
}
function book(color, w = 2.2, h = 0.45, d = 1.6) {
  const g = new THREE.Group();
  mesh(rbox(w, h, d, 0.06), plastic(color), 0, 0, 0, g);
  mesh(new THREE.BoxGeometry(w * 0.94, h * 0.7, d * 0.04), matte(0xfdf8ea), 0, 0, d / 2, g);
  return g;
}
const BOOKC = [0xe74c3c, 0x3498db, 0xf1c40f, 0x2ecc71, 0x9b59b6, 0xe67e22, 0x1abc9c, 0xff7eb6];
function fairyLights(parent, x0, x1, y, z, sag, n) {
  for (let i = 0; i <= n; i++) {
    const k = i / n, x = lerp(x0, x1, k), yy = y - sag * 4 * k * (1 - k);
    const b = new THREE.Mesh(new THREE.SphereGeometry(0.16, 10, 8), glow(i % 3 ? 0xffd27a : 0xfff2c4));
    b.position.set(x, yy, z); parent.add(b);
  }
}
function lamp(parent, x, y, z, color = 0xffc27a, intensity = 30) {
  const base = mesh(new THREE.CylinderGeometry(0.6, 0.8, 0.25, 20), plastic(0xff6f61), x, y + 0.12, z, parent);
  mesh(new THREE.CylinderGeometry(0.12, 0.12, 2.4), plastic(0xff6f61), x, y + 1.3, z, parent);
  mesh(new THREE.ConeGeometry(1.0, 1.1, 24, 1, true), plastic(0xff6f61, { side: THREE.DoubleSide }), x, y + 2.7, z + 0.2, parent);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.3, 12, 10), glow(0xfff0c8)); bulb.position.set(x, y + 2.35, z + 0.2); parent.add(bulb);
  const L = new THREE.PointLight(color, intensity, 40, 1.6); L.position.set(x, y + 2.2, z + 0.8); parent.add(L);
  return L;
}


// ------------------------------------------------------------------ téléphone générique
// drawFn(g, w, h, state) dessine l'écran ; phone.show(state) le redessine
export function makePhoneKit(drawFn) {
  const tex = canvasTex(450, 920, (g, w, h, st) => { g.clearRect(0, 0, w, h); if (st) drawFn(g, w, h, st); });
  const make = () => {
    const gp = new THREE.Group();
    mesh(rbox(1.3, 2.6, 0.16, 0.16), plastic(0x23232b, { clearcoat: 1 }), 0, 0, 0, gp);
    const scr = new THREE.Mesh(new THREE.PlaneGeometry(1.16, 2.46), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false }));
    scr.position.z = 0.085; gp.add(scr);
    return gp;
  };
  const held = make(); scene.add(held);
  const hero = new THREE.Group(); hero.add(make());
  const handMat = plastic(0xf6cda6);
  [-1, 1].forEach(sd => {
    const m = mesh(new THREE.TorusGeometry(0.34, 0.2, 12, 24, Math.PI * 1.35), handMat, sd * 0.68, -0.55, 0, hero);
    m.rotation.set(0, sd * 0.3, sd > 0 ? Math.PI * 1.1 : -Math.PI * 0.1);
  });
  camera.add(hero);
  const kit = {
    tex, held, hero, handMat,
    draw(st) { tex.redraw(st); },
    hold(fig, side = 1, st) {
      const hand = fig.arms[side === 1 ? 1 : 0].userData.hand;
      hand.add(held); held.visible = true;
      held.position.set(-side * 0.25, -0.5, 0.55); held.rotation.set(-1.25, side * -0.35, 0); held.scale.setScalar(0.5);
      if (st) tex.redraw(st);
    },
    closeup(st, dist = 3.3, y = -0.15, skin) {
      hero.visible = true; hero.position.set(0, y, -dist); hero.rotation.set(0.05, 0, 0);
      if (skin !== undefined) handMat.color.set(skin);
      tex.redraw(st);
    },
    reset() { held.visible = false; hero.visible = false; },
  };
  return kit;
}

// ------------------------------------------------------------------ DOM / sous-titres
export const $ = id => document.getElementById(id);
export const dom = { hook: $('hook'), cap: $('cap'), who: $('who'), big: $('big'), flash: $('flash'), xp: $('xp'), cards: $('cards'), end: $('end'), vig: $('vignette'), title: $('title'), fx: $('fx') };
export const WHO = {};
export const capOpts = { words: 3, upper: false };
export function renderCaption(t) {
  const l = TL.lines.find(l => t >= l.start - 0.05 && t <= l.start + l.dur + 0.25 && !l.nocap);
  if (!l) { dom.cap.innerHTML = ''; dom.who.style.opacity = 0; return; }
  let words = (capOpts.upper ? l.cap.toUpperCase() : l.cap).split(' ').filter(Boolean);
  const tot = words.reduce((a, w) => a + w.length + 1, 0);
  let acc = 0, cur = 0;
  const times = words.map(w => { const s = l.start + l.dur * acc / tot; acc += w.length + 1; return s; });
  times.forEach((s, i) => { if (t >= s) cur = i; });
  const N = capOpts.words;
  const chunk = Math.floor(cur / N);
  const shown = words.slice(chunk * N, chunk * N + N);
  const pop = backOut((t - times[chunk * N]) / 0.18);
  dom.cap.innerHTML = shown.map((w, i) => `<span class="${chunk * N + i === cur ? 'on' : ''}">${w}</span>`).join(' ');
  dom.cap.style.transform = `scale(${0.75 + 0.25 * pop})`;
  const who = WHO[l.who];
  if (who) { dom.who.style.opacity = 1; dom.who.firstChild.textContent = who[0]; dom.who.firstChild.style.background = who[1]; }
  else dom.who.style.opacity = 0;
}
export function talk(who, t) {
  for (const l of TL.lines) if (l.who === who && t >= l.start && t < l.start + l.dur) {
    const i = Math.floor((t - l.start) * 30); return l.env[Math.min(i, l.env.length - 1)] || 0;
  }
  return 0;
}
export const blink = (t, off = 0) => ((t + off) % 3.1) < 0.1;
export function pops(list, t, cls = 'xp') {
  // list: [[tDébut, html, x, y, durée?]]
  return list.filter(([s, , , , d = 1.1]) => t >= s && t < s + d).map(([s, txt, x, y, d = 1.1]) => {
    const k = (t - s) / d, sc = backOut(k * 4);
    return `<div class="${cls}" style="left:${x}px;top:${y - k * 120}px;opacity:${1 - clamp((k - 0.75) * 4)};transform:translate(-50%,0) scale(${sc}) rotate(-6deg)">${txt}</div>`;
  }).join('');
}

// ------------------------------------------------------------------ caméra / lumière / outils de scène
export function cam(pos, target, fov = 38, shake = 0, t = 0) {
  camera.position.set(pos[0] + Math.sin(t * 1.7) * 0.06 + Math.sin(t * 31) * shake, pos[1] + Math.sin(t * 2.3) * 0.05 + Math.cos(t * 27) * shake, pos[2]);
  camera.fov = fov; camera.updateProjectionMatrix();
  camera.lookAt(target[0], target[1], target[2]);
}
export function showSet(name) { for (const k in sets) if (sets[k] && sets[k].isGroup && sets[k].userData.isSet) sets[k].visible = k === name; }
export function lights({ hemiI = 1.1, keyI = 2.2, keyPos = [10, 30, 18], hemiCol = 0xfff4e6, keyCol = 0xfff1dd, exp = 1.05, env = 0.45, bg = null } = {}) {
  hemi.intensity = hemiI; hemi.color.set(hemiCol); key.intensity = keyI; key.color.set(keyCol);
  key.position.set(...keyPos); key.target.position.set(0, 0, 0);
  renderer.toneMappingExposure = exp; scene.environmentIntensity = env;
  scene.background = bg === null ? null : new THREE.Color(bg);
}
export function place(f, x, y, z, ry = 0) { f.root.visible = true; f.root.position.set(x, y, z); f.root.rotation.y = ry; }
export const SIT = { legs: [-Math.PI / 2, -Math.PI / 2] };
export function punch(u, amt = 6) { return amt * (1 - easeOut(u / 0.3)); }
export const sceneOf = id => TL.scenes.find(s => s.id === id);
export const linesOf = id => TL.lines.filter(l => l.scene === id);
export function newSet(name) { const g = new THREE.Group(); g.userData.isSet = true; g.name = name; scene.add(g); sets[name] = g; return g; }
export const figures = [];
export function figure(o) { const f = makeFigure(o); scene.add(f.root); figures.push(f); return f; }

// boucle : S = { idScène: (u, durée, t) => {...} } ; reset() appelé à chaque image
export function run(S, { reset = () => {}, captions = (id) => true } = {}) {
  window.TOTAL = TL.total;
  window.renderAt = (t) => {
    figures.forEach(f => { f.root.visible = false; f.root.scale.setScalar(1); f.root.rotation.set(0, 0, 0); f.root.position.set(0, 0, 0); f.set(); });
    for (const k of Object.keys(dom)) if (dom[k] && k !== 'who' && k !== 'cap' && k !== 'vig' && k !== 'end') dom[k].innerHTML = '';
    dom.flash.style.opacity = 0; dom.end.style.display = 'none'; dom.vig.style.opacity = 1;
    reset(t);
    const sc = TL.scenes.find(s => t >= s.start && t < s.start + s.dur) || TL.scenes[TL.scenes.length - 1];
    const u = t - sc.start;
    if (!S[sc.id]) throw new Error('scène manquante ' + sc.id);
    S[sc.id](u, sc.dur, t);
    if (captions(sc.id)) renderCaption(t); else { dom.cap.innerHTML = ''; dom.who.style.opacity = 0; }
    renderer.render(scene, camera);
  };
  window.READY = true;
}

export { clamp, lerp, ease, easeOut, backOut, keys, rnd, renderer, scene, camera, hemi, key, plastic, matte, glow, BLACK, mesh, rbox,
  canvasTex, rr, makeFigure, wrap, sets, floorTex, room, windowNight, book, BOOKC, fairyLights, lamp };
