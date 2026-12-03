// Rendu 3D « figurines en plastique articulées » – piloté image par image par render.js
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const W = 720, H = 1280;
const TL = await (await fetch('build/timeline.json')).json();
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
const sceneOf = id => TL.scenes.find(s => s.id === id);
const linesOf = id => TL.lines.filter(l => l.scene === id);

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
const HAIR = { emma: 0x6b3a1f, lea: 0x1b1414, papa: 0x4a2e1c };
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
  if (o.style === 'short') {
    const back = mesh(new THREE.CylinderGeometry(1.1, 1.06, 1.2, 32, 1, true, Math.PI * 0.42, Math.PI * 1.16), hair, 0, 1.15, 0, head);
    back.material = plastic(o.hair, { side: THREE.DoubleSide });
    // barbe + moustache
    f.mustache = mesh(rbox(0.7, 0.17, 0.14, 0.07), hair, 0, 1.0, 0.92, head);
    const chin = mesh(new THREE.SphereGeometry(0.55, 20, 12, 0, Math.PI * 2, Math.PI * 0.55, Math.PI * 0.45), hair, 0, 0.72, 0.42, head);
    chin.scale.set(1.25, 0.9, 1.0);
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
    smile.visible = talk < 0.12 && ex === 'smile';
    flat.visible = talk < 0.12 && ex === 'flat';
    open.visible = talk >= 0.12 || ex === 'open' || ex === 'o';
    const oy = talk >= 0.12 ? 0.25 + talk * 0.85 : ex === 'open' ? 1.05 : 0.6;
    open.scale.set(ex === 'o' && talk < 0.12 ? 0.6 : 0.9, oy, 1);
    smile.scale.set(1, ex === 'smile' && d.big ? 1.15 : 0.75, 1);
    const B = { neutral: [0, 0, 0], angry: [-0.35, -0.05, 0], worried: [0.4, 0.04, 0], up: [0, 0.14, 0], smug: [0.3, 0.1, 1] }[d.brows || 'neutral'];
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

const emma = makeFigure({ skin: 0xf6cda6, shirt: 0xb79ce8, pants: 0x4d6fae, hair: HAIR.emma, style: 'long', hoodie: true, cheeks: true, shoes: 0xf2f2f2 });
const lea = makeFigure({ skin: 0x9a6443, shirt: 0xf4f1ea, pants: 0x1f1f24, hair: HAIR.lea, style: 'bun', blazer: 0x222228, cheeks: true, shoes: 0x1a1a1a });
const papa = makeFigure({ skin: 0xf0c49a, shirt: 0xcfe0f2, pants: 0x4c4f58, hair: HAIR.papa, style: 'short', tie: 0x2c3550, glasses: true, shoes: 0x3a2618 });
const extras = [0xff8a5c, 0x6cc4a1, 0xffd166, 0x7aa6ff, 0xe06c9f, 0x9ad65f].map((c, i) => makeFigure({
  skin: [0xf6cda6, 0xc98d63, 0x8a5a3c][i % 3], shirt: c, pants: 0x3c4a6b, hair: [0x2b1b12, 0xd9a441, 0x111111, 0x7a3b1a][i % 4],
  style: ['short', 'long', 'pony', 'short', 'bun', 'long'][i], shoes: 0x333333 }));
[emma, lea, papa, ...extras].forEach(f => scene.add(f.root));

// ------------------------------------------------------------------ téléphone
function makePhone() {
  const g = new THREE.Group();
  mesh(rbox(1.3, 2.6, 0.16, 0.16), plastic(0x23232b, { clearcoat: 1 }), 0, 0, 0, g);
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(1.16, 2.46), new THREE.MeshBasicMaterial({ map: phoneTex, toneMapped: false }));
  scr.position.z = 0.085; g.add(scr);
  return g;
}
let phoneState = { mode: 'quiz', p: 0, q: 0, xp: 25 };
const QUIZ = [
  { tag: 'SVT', q: 'Où a lieu la photosynthèse ?', a: ['Noyau', 'Chloroplaste', 'Mitochondrie'], ok: 1 },
  { tag: 'MATHS', q: 'Dérivée de 3x² ?', a: ['3x', '6x', 'x³'], ok: 1 },
  { tag: 'HISTOIRE', q: 'Chute du mur de Berlin ?', a: ['1989', '1968', '1945'], ok: 0 },
];
function drawPhone(g, w, h, st = phoneState) {
  g.clearRect(0, 0, w, h);
  const font = (s, wgt = 800) => `${wgt} ${s}px Baloo, "Noto Color Emoji", sans-serif`;
  // barre d'état
  const status = (dark) => {
    g.fillStyle = dark ? '#fff' : '#222'; g.font = font(26, 700); g.textAlign = 'left';
    g.fillText('22:47', 34, 48); g.textAlign = 'right'; g.fillText('▮▮▮ 78%', w - 30, 48);
    g.fillStyle = '#111'; rr(g, w / 2 - 70, 18, 140, 38, 19); g.fill();
  };
  if (st.mode === 'chat') {
    g.fillStyle = '#eef1f6'; g.fillRect(0, 0, w, h); status(false);
    g.fillStyle = '#fff'; g.fillRect(0, 70, w, 90);
    g.fillStyle = '#ff7eb6'; g.beginPath(); g.arc(70, 115, 30, 0, 7); g.fill();
    g.fillStyle = '#fff'; g.font = font(30); g.textAlign = 'center'; g.fillText('L', 70, 126);
    g.fillStyle = '#222'; g.textAlign = 'left'; g.font = font(32); g.fillText('Léa 💅', 115, 125);
    g.fillStyle = '#dfe3ea'; rr(g, 26, 200, 290, 70, 30); g.fill();
    g.fillStyle = '#333'; g.font = font(28, 700); g.fillText('t\'as révisé pour demain ?', 44, 245);
    const msg = 'À L\'AIDE !!! 😭😭';
    const n = Math.floor(clamp(st.p) * msg.length * 1.0);
    if (st.sent) {
      const y = 300 - 0 * 1;
      g.fillStyle = '#2f80ff'; rr(g, w - 330, y, 304, 74, 32); g.fill();
      g.fillStyle = '#fff'; g.font = font(34); g.textAlign = 'right'; g.fillText(msg, w - 46, y + 50);
      g.fillStyle = '#8a93a3'; g.font = font(20, 700); g.fillText('Lu', w - 34, y + 104);
    }
    // champ de saisie + clavier
    g.fillStyle = '#fff'; rr(g, 20, h - 470, w - 40, 70, 35); g.fill();
    g.fillStyle = '#222'; g.textAlign = 'left'; g.font = font(32);
    g.fillText(st.sent ? '' : Array.from(msg).slice(0, n).join('') + (Math.floor(st.t * 3) % 2 ? '|' : ''), 44, h - 422);
    g.fillStyle = '#d3d7de'; g.fillRect(0, h - 380, w, 380);
    const rows = ['AZERTYUIOP', 'QSDFGHJKLM', 'WXCVBN'];
    rows.forEach((r, i) => [...r].forEach((c, j) => {
      const kw = 38, x = 12 + j * 43 + i * 18 + (i === 2 ? 40 : 0), y = h - 360 + i * 78;
      g.fillStyle = '#fff'; rr(g, x, y, kw, 62, 8); g.fill();
      g.fillStyle = '#222'; g.font = font(26, 700); g.textAlign = 'center'; g.fillText(c, x + kw / 2, y + 42);
    }));
    return;
  }
  if (st.mode === 'camera') {
    g.fillStyle = '#111'; g.fillRect(0, 0, w, h);
    // aperçu du cahier
    g.save(); g.translate(w / 2, h / 2 - 40); g.rotate(-0.06);
    g.fillStyle = '#fbfbf5'; g.fillRect(-180, -280, 360, 520);
    g.strokeStyle = '#9cc3ff'; g.lineWidth = 2;
    for (let y = -240; y < 240; y += 30) { g.beginPath(); g.moveTo(-170, y); g.lineTo(170, y); g.stroke(); }
    g.fillStyle = '#c0392b'; g.font = font(30); g.textAlign = 'left'; g.fillText('La photosynthèse', -160, -250);
    g.fillStyle = '#ffe14a88'; g.fillRect(-165, -205, 260, 26);
    g.fillStyle = '#334'; g.font = font(20, 700);
    ['La plante capte la lumière', 'pour fabriquer son sucre', 'à partir de CO2 et d\'eau.', '→ dans le chloroplaste !', 'Équation : 6CO2 + 6H2O', '→ C6H12O6 + 6O2'].forEach((t, i) => g.fillText(t, -160, -185 + i * 30));
    g.restore();
    g.strokeStyle = '#ffd84a'; g.lineWidth = 6;
    [[60, 120], [w - 60, 120], [60, h - 260], [w - 60, h - 260]].forEach(([x, y], i) => {
      g.beginPath(); const sx = i % 2 ? -1 : 1, sy = i > 1 ? -1 : 1;
      g.moveTo(x, y + sy * 50); g.lineTo(x, y); g.lineTo(x + sx * 50, y); g.stroke();
    });
    g.fillStyle = '#fff'; g.beginPath(); g.arc(w / 2, h - 110, 52, 0, 7); g.fill();
    g.strokeStyle = '#111'; g.lineWidth = 5; g.beginPath(); g.arc(w / 2, h - 110, 42, 0, 7); g.stroke();
    return;
  }
  if (st.mode === 'home') {
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#6a5cff'); gr.addColorStop(1, '#ff7eb6');
    g.fillStyle = gr; g.fillRect(0, 0, w, h); status(true);
    for (let i = 0; i < 16; i++) {
      const x = 40 + (i % 4) * 100, y = 110 + Math.floor(i / 4) * 125;
      g.fillStyle = ['#ffd166', '#06d6a0', '#118ab2', '#ef476f'][i % 4]; rr(g, x, y, 76, 76, 20); g.fill();
    }
    return;
  }
  // ---- quiz RéviZap
  const qz = QUIZ[st.q % QUIZ.length];
  g.fillStyle = '#f3fff1'; g.fillRect(0, 0, w, h); status(false);
  g.fillStyle = '#2b1b5e'; g.font = font(44); g.textAlign = 'left'; g.fillText('⚡ RéviZap', 30, 118);
  g.fillStyle = '#ff9d2e'; rr(g, w - 150, 80, 122, 50, 25); g.fill();
  g.fillStyle = '#fff'; g.font = font(28); g.textAlign = 'center'; g.fillText(`🔥 ${st.streak || 7}`, w - 89, 115);
  // barre XP
  g.fillStyle = '#dfe9dc'; rr(g, 30, 150, w - 60, 22, 11); g.fill();
  g.fillStyle = '#49d35a'; rr(g, 30, 150, (w - 60) * clamp(0.35 + (st.bar || 0) * 0.5), 22, 11); g.fill();
  if (st.build !== undefined && st.build < 1) {
    // transformation cours -> quiz
    const k = st.build;
    g.globalAlpha = 1 - k; g.fillStyle = '#fbfbf5'; g.fillRect(40, 220, w - 80, 560);
    g.fillStyle = '#556'; g.font = font(24, 700); g.textAlign = 'left';
    for (let i = 0; i < 9; i++) g.fillRect(70, 260 + i * 55, (w - 160) * (0.5 + 0.5 * ((i * 37) % 10) / 10), 14);
    g.globalAlpha = 1;
  }
  const ka = st.build === undefined ? 1 : clamp(st.build * 1.5 - 0.3);
  g.globalAlpha = ka;
  g.fillStyle = '#fff'; g.strokeStyle = '#49d35a'; g.lineWidth = 6;
  rr(g, 30, 210, w - 60, 600, 34); g.fill(); g.stroke();
  g.fillStyle = '#7b5cff'; rr(g, 56, 236, 140, 44, 22); g.fill();
  g.fillStyle = '#fff'; g.font = font(26); g.textAlign = 'center'; g.fillText(qz.tag, 126, 268);
  g.fillStyle = '#c8b9ff'; rr(g, w - 190, 236, 136, 44, 22); g.fill();
  g.fillStyle = '#3b2a8a'; g.fillText(`+${st.xp} XP`, w - 122, 268);
  g.fillStyle = '#17401d'; g.font = font(44); g.textAlign = 'center';
  wrap(g, qz.q, w / 2, 350, w - 120, 50);
  qz.a.forEach((a, i) => {
    const y = 460 + i * 105;
    const good = st.answered && i === qz.ok;
    g.fillStyle = good ? '#49d35a' : '#f1f4f0'; g.strokeStyle = good ? '#2e9e3e' : '#d8ddd5'; g.lineWidth = 4;
    rr(g, 60, y, w - 120, 84, 26); g.fill(); g.stroke();
    g.fillStyle = good ? '#fff' : '#333'; g.font = font(36); g.fillText((good ? '✔ ' : '') + a, w / 2, y + 56);
  });
  g.globalAlpha = 1;
  // tab bar
  g.fillStyle = '#fff'; g.fillRect(0, h - 90, w, 90);
  ['🏠', '📚', '🏆', '👤'].forEach((e, i) => { g.font = font(36); g.fillText(e, 70 + i * 103, h - 32); });
}
function wrap(g, text, x, y, mw, lh) {
  const words = text.split(' '); let line = '', yy = y;
  for (const wd of words) {
    const t = line ? line + ' ' + wd : wd;
    if (g.measureText(t).width > mw && line) { g.fillText(line, x, yy); line = wd; yy += lh; } else line = t;
  }
  g.fillText(line, x, yy);
}
const phoneTex = canvasTex(450, 920, drawPhone);
const heldPhone = makePhone(); scene.add(heldPhone);
// gros plan : téléphone + deux mains attachés à la caméra
const hero = new THREE.Group();
const heroPhone = makePhone(); hero.add(heroPhone);
const heroHands = [-1, 1].map(s => {
  const hg = new THREE.TorusGeometry(0.34, 0.2, 12, 24, Math.PI * 1.35);
  const m = mesh(hg, plastic(0xf6cda6), s * 0.68, -0.55, 0.0, hero);
  m.rotation.set(0, s * 0.3, s > 0 ? Math.PI * 1.1 : -Math.PI * 0.1);
  return m;
});
const heroPapaSkin = plastic(0xf0c49a), heroEmmaSkin = plastic(0xf6cda6);
camera.add(hero);

// ------------------------------------------------------------------ décors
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
  const g = new THREE.Group(); g.name = name; scene.add(g); sets[name] = g;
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

// --- chambre
const bed = room('chambre', { wall: 0xd7c4ef, wall2: 0xe6d8f6, floor: floorTex('#c99a6b', '#b8895c', 'planks') });
{
  const g = bed;
  windowNight(g, -2, 11, -9.9);
  mesh(rbox(7.2, 1.8, 13.5, 0.3), plastic(0xf0e3d0), -10.6, 0.9, -3, g);       // lit
  mesh(rbox(6.8, 1.3, 13, 0.4), plastic(0xffffff), -10.6, 2.35, -3, g);        // matelas
  mesh(rbox(7.0, 0.7, 8, 0.35), plastic(0xff9fc2), -10.6, 3.2, 0.2, g);        // couette
  mesh(rbox(4.5, 1.0, 2.0, 0.45), plastic(0xfff3f8), -10.6, 3.3, -8.2, g);     // oreiller
  mesh(rbox(7.6, 6.5, 0.6, 0.25), plastic(0xf0e3d0), -10.6, 3.25, -9.8, g);    // tête de lit
  mesh(rbox(10, 0.4, 4.2, 0.1), plastic(0xffffff), 7, 5.0, -7.8, g);          // bureau
  [[2.5, -9.4], [11.5, -9.4], [2.5, -6.2], [11.5, -6.2]].forEach(([x, z]) => mesh(rbox(0.4, 5, 0.4, 0.1), plastic(0xffffff), x, 2.5, z, g));
  sets.deskLamp = lamp(g, 10.2, 5.2, -8.6);
  const nb = canvasTex(256, 340, (c, w, h) => {
    c.fillStyle = '#fbfbf5'; c.fillRect(0, 0, w, h); c.strokeStyle = '#9cc3ff'; c.lineWidth = 2;
    for (let y = 30; y < h; y += 18) { c.beginPath(); c.moveTo(10, y); c.lineTo(w - 10, y); c.stroke(); }
    c.fillStyle = '#c0392b'; c.font = '800 24px Baloo'; c.fillText('Photosynthèse', 16, 26);
    c.fillStyle = '#ffe14a99'; c.fillRect(14, 58, 180, 14);
    c.fillStyle = '#445'; for (let i = 0; i < 12; i++) c.fillRect(16, 46 + i * 18, 90 + (i * 53) % 130, 7);
  });
  const nbm = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 4.2), new THREE.MeshStandardMaterial({ map: nb, roughness: 0.9 }));
  nbm.rotation.x = -Math.PI / 2; nbm.rotation.z = 0.12; nbm.position.set(6, 5.22, -7.6); nbm.receiveShadow = true; g.add(nbm);
  sets.notebook = nbm;
  const hl = mesh(new THREE.CapsuleGeometry(0.18, 1.0, 4, 8), plastic(0xd16bff), 8.6, 5.4, -6.9, g); hl.rotation.set(Math.PI / 2, 0, 0.8);
  mesh(rbox(3.2, 0.25, 3.2, 0.1), plastic(0xffd1e6), 7, 2.9, -4.6, g); // chaise
  fairyLights(g, -14.5, -6, 13.5, -9.7, 1.4, 24);
  fairyLights(g, 5, 14.5, 14, -9.7, 1.0, 20);
  const pst = canvasTex(256, 340, (c, w, h) => {
    c.fillStyle = '#1c1240'; c.fillRect(0, 0, w, h); c.fillStyle = '#ffe14a'; c.font = '800 66px Baloo'; c.textAlign = 'center';
    c.fillText('NO', w / 2, 130); c.fillText('STRESS', w / 2, 200); c.font = '64px "Noto Color Emoji"'; c.fillText('😎', w / 2, 290);
  });
  const ps = new THREE.Mesh(new THREE.PlaneGeometry(4, 5.3), new THREE.MeshStandardMaterial({ map: pst })); ps.position.set(7, 12.5, -9.9); g.add(ps);
  const rug = mesh(new THREE.CircleGeometry(5.5, 40), matte(0xffb3cf), 1.5, 0.03, 0, g); rug.rotation.x = -Math.PI / 2;
  // porte (couloir éclairé)
  const door = new THREE.Mesh(new THREE.PlaneGeometry(5, 10.5), glow(0xffb866)); door.position.set(-4, 0.01, 18); // inutilisé
  const doorGlow = new THREE.Mesh(new THREE.PlaneGeometry(5.4, 10.2), new THREE.MeshBasicMaterial({ color: 0xffc27a, toneMapped: false }));
  doorGlow.position.set(14.9, 5.1, 2); doorGlow.rotation.y = -Math.PI / 2; g.add(doorGlow);
  const df = plastic(0xffffff);
  mesh(new THREE.BoxGeometry(0.5, 10.8, 0.5), df, 14.7, 5.4, -0.9, g); mesh(new THREE.BoxGeometry(0.5, 10.8, 0.5), df, 14.7, 5.4, 4.9, g);
  mesh(new THREE.BoxGeometry(0.5, 0.5, 6.3), df, 14.7, 10.6, 2, g);
  const hallL = new THREE.PointLight(0xffb866, 60, 30, 1.5); hallL.position.set(13, 8, 2); g.add(hallL);
  // étagère de livres
  mesh(rbox(9, 0.3, 1.6, 0.08), plastic(0xffffff), -10, 9.5, -9.1, g);
  for (let i = 0; i < 12; i++) { const b = book(BOOKC[i % 8], 0.45, 1.8 + (i % 3) * 0.2, 1.3); b.position.set(-14 + i * 0.6, 10.6, -9.1); b.rotation.z = (i === 11) * 0.3; g.add(b); }
}
// piles de livres qui tombent (scène 3)
const fallen = [];
{
  const towers = [[-5, -4], [-2.5, -6.5], [5, -5], [7.5, -2], [-6.5, 0.5], [6.8, 2.2], [1, -7.5], [-3.8, 3.5], [4, 4.2]];
  towers.forEach(([x, z], k) => {
    const n = 9 + Math.floor(rnd() * 10);
    let y = 0;
    for (let j = 0; j < n; j++) {
      const h = 0.45 + rnd() * 0.25;
      const b = book(BOOKC[Math.floor(rnd() * 8)], 2.0 + rnd() * 0.8, h, 1.5 + rnd() * 0.5);
      b.userData = { x: x + (rnd() - 0.5) * 0.4, z: z + (rnd() - 0.5) * 0.4, y: y + h / 2, rot: (rnd() - 0.5) * 0.9, delay: j * 0.045 + k * 0.035 + rnd() * 0.05 };
      y += h;
      bed.add(b); fallen.push(b);
    }
  });
}
function placeBooks(u) { // u = temps depuis le début de la chute (secondes)
  for (const b of fallen) {
    const d = b.userData; const tt = u - d.delay;
    const visible = tt > 0;
    b.visible = visible;
    if (!visible) continue;
    const fallT = 0.32;
    let y = d.y;
    if (tt < fallT) y = d.y + 18 * (1 - (tt / fallT) ** 2);
    else if (tt < fallT + 0.15) y = d.y + 0.6 * Math.sin(Math.PI * (tt - fallT) / 0.15);
    b.position.set(d.x, y, d.z);
    b.rotation.set(tt < fallT ? (1 - tt / fallT) * 1.5 : 0, d.rot, 0);
  }
}

// --- cuisine
const kit = room('cuisine', { wall: 0xbfe6d6, wall2: 0xd4efe4, floor: floorTex('#f4f1ea', '#d9d4ca', 'tiles') });
{
  const g = kit;
  windowNight(g, -6, 11, -9.9, 7, 6, false);
  sets.kitWinDay = new THREE.Group(); g.add(sets.kitWinDay); windowNight(sets.kitWinDay, -6, 11, -9.85, 7, 6, true);
  mesh(rbox(26, 5, 3.6, 0.15), plastic(0xffffff), 2, 2.5, -8.2, g);                  // plan de travail
  mesh(rbox(26.2, 0.4, 3.9, 0.1), plastic(0xf3a65a), 2, 5.15, -8.2, g);
  for (let i = 0; i < 6; i++) mesh(rbox(0.9, 0.2, 0.2, 0.08), plastic(0x999999), -9 + i * 4.3, 3.8, -6.3, g);
  mesh(rbox(5.5, 13, 4, 0.3), plastic(0xf7f7f7), 12, 6.5, -7.8, g);                   // frigo
  mesh(rbox(0.3, 3, 0.4, 0.1), plastic(0xaaaaaa), 9.6, 8, -5.7, g);
  mesh(rbox(10, 0.5, 6.5, 0.2), plastic(0xd9a066), 0, 4.6, 0, g);                     // table
  [[-4.3, -2.6], [4.3, -2.6], [-4.3, 2.6], [4.3, 2.6]].forEach(([x, z]) => mesh(rbox(0.5, 4.4, 0.5, 0.1), plastic(0xd9a066), x, 2.2, z, g));
  mesh(rbox(3.2, 0.3, 3.2, 0.1), plastic(0xff8a5c), -6.8, 2.9, 0.5, g);                // chaise
  const mug = new THREE.Group(); g.add(mug); mug.position.set(-2.6, 4.85, 1.2); sets.mug = mug;
  mesh(new THREE.CylinderGeometry(0.5, 0.45, 1.0, 20), plastic(0xff6f61), 0, 0.5, 0, mug);
  const hd = mesh(new THREE.TorusGeometry(0.3, 0.09, 8, 16), plastic(0xff6f61), 0.55, 0.5, 0, mug);
  const bowl = new THREE.Group(); g.add(bowl); bowl.position.set(2.2, 4.85, 1.2); sets.bowl = bowl;
  mesh(new THREE.SphereGeometry(0.9, 24, 12, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), plastic(0x7aa6ff, { side: THREE.DoubleSide }), 0, 0.85, 0, bowl);
  const milk = new THREE.Mesh(new THREE.CircleGeometry(0.82, 24), plastic(0xfff8ef)); milk.rotation.x = -Math.PI / 2; milk.position.y = 0.7; bowl.add(milk);
  for (let i = 0; i < 9; i++) { const c = mesh(new THREE.TorusGeometry(0.12, 0.05, 6, 10), plastic(0xf2b33d), Math.cos(i) * 0.45, 0.74, Math.sin(i * 1.7) * 0.45, bowl); c.rotation.x = Math.PI / 2; }
  const pend = new THREE.Group(); pend.position.set(0, 15, 0); g.add(pend);
  mesh(new THREE.CylinderGeometry(0.05, 0.05, 6), matte(0x222222), 0, 3, 0, pend);
  mesh(new THREE.ConeGeometry(2, 1.6, 24, 1, true), plastic(0x2c3550, { side: THREE.DoubleSide }), 0, -0.5, 0, pend);
  sets.kitLight = new THREE.PointLight(0xffd59a, 80, 40, 1.4); sets.kitLight.position.set(0, 13.5, 0); g.add(sets.kitLight);
}

// --- salle de classe
const cls = room('classe', { wall: 0xf6e7c8, wall2: 0xfaf0dc, floor: floorTex('#b88b5e', '#a77c52', 'planks') });
{
  const g = cls;
  const board = canvasTex(1024, 420, (c, w, h) => {
    c.fillStyle = '#2f5d46'; c.fillRect(0, 0, w, h);
    c.fillStyle = '#f5f5f5'; c.font = '700 74px Baloo'; c.fillText('CONTRÔLE de SVT ✏️', 60, 120);
    c.font = '700 52px Baloo'; c.fillText('1) Où a lieu la photosynthèse ?', 60, 230); c.fillText('2) Rôle de la chlorophylle ?', 60, 320);
  });
  mesh(rbox(21, 8.6, 0.4, 0.2), plastic(0x8a6a4a), 0, 10.5, -9.8, g);
  const bm = new THREE.Mesh(new THREE.PlaneGeometry(20, 8), new THREE.MeshStandardMaterial({ map: board, roughness: 0.95 })); bm.position.set(0, 10.5, -9.55); g.add(bm);
  windowNight(g, 0, 11, 2, 7, 6, true); g.children[g.children.length - 6].rotation.y = 0;
  sets.desks = [];
  for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) {
    const x = -8 + c * 8, z = -3 + r * 6.5;
    mesh(rbox(5.5, 0.35, 3, 0.1), plastic(0xe9c38f), x, 4.6, z, g);
    mesh(rbox(5.0, 4.4, 0.3, 0.1), plastic(0x5f7fbf), x, 2.3, z - 1.3, g);
    mesh(rbox(3, 0.3, 2.6, 0.1), plastic(0x5f7fbf), x, 2.8, z + 2.3, g);
    sets.desks.push([x, z]);
  }
  const paper = canvasTex(512, 680, (c, w, h, k = 1) => {
    c.fillStyle = '#fffef8'; c.fillRect(0, 0, w, h); c.strokeStyle = '#a9c8ff'; c.lineWidth = 2;
    for (let y = 120; y < h; y += 34) { c.beginPath(); c.moveTo(20, y); c.lineTo(w - 20, y); c.stroke(); }
    c.strokeStyle = '#ff8c8c'; c.beginPath(); c.moveTo(70, 0); c.lineTo(70, h); c.stroke();
    c.fillStyle = '#2b3a8a'; c.font = '700 30px Baloo'; c.fillText('Emma — Contrôle SVT', 90, 70);
    c.fillStyle = '#2b3a8a'; for (let i = 0; i < 14; i++) c.fillRect(90, 140 + i * 34, 120 + (i * 71) % 260, 6);
    if (k > 0) {
      c.save(); c.translate(w - 150, 150); c.scale(k, k); c.rotate(-0.12);
      c.strokeStyle = '#e02424'; c.lineWidth = 9; c.beginPath(); c.ellipse(0, 0, 120, 82, 0, 0, 7); c.stroke();
      c.fillStyle = '#e02424'; c.font = '800 92px Baloo'; c.textAlign = 'center'; c.fillText('18/20', 0, 30);
      c.font = '800 42px Baloo'; c.fillText('Bravo !', 0, 130);
      c.restore();
    }
  });
  sets.paperTex = paper;
  const pm = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 4.5), new THREE.MeshStandardMaterial({ map: paper, roughness: 0.9 }));
  pm.rotation.x = -Math.PI / 2; pm.rotation.z = 0.1; pm.position.set(0, 4.8, -3 + 6.5); pm.receiveShadow = true; g.add(pm);
  sets.paper = pm;
}

// --- salon (nuit)
const liv = room('salon', { wall: 0x3c4a78, wall2: 0x46558a, floor: floorTex('#7a5a3e', '#6d5036', 'planks') });
{
  const g = liv;
  windowNight(g, 7, 11, -9.9);
  mesh(rbox(15, 3, 5, 0.6), plastic(0x6c7fa8), -1, 1.9, -6.5, g);       // canapé assise
  mesh(rbox(15, 5, 1.8, 0.7), plastic(0x6c7fa8), -1, 4.2, -8.6, g);     // dossier
  [-1, 1].forEach(s => mesh(rbox(1.8, 4.2, 5.4, 0.7), plastic(0x5d6f97), -1 + s * 7.8, 2.6, -6.6, g));
  mesh(rbox(3, 2.2, 1.0, 0.4), plastic(0xffd166), -5.5, 4.2, -7.4, g);  // coussin
  mesh(rbox(8, 0.4, 4, 0.15), plastic(0xd9a066), 0, 2.4, 1, g);         // table basse
  [[-3.5, -0.6], [3.5, -0.6], [-3.5, 2.6], [3.5, 2.6]].forEach(([x, z]) => mesh(rbox(0.4, 2.2, 0.4, 0.1), plastic(0xd9a066), x, 1.1, z, g));
  const mug = new THREE.Group(); mug.position.set(2, 2.6, 1); g.add(mug);
  mesh(new THREE.CylinderGeometry(0.5, 0.45, 1.0, 20), plastic(0xffd166), 0, 0.5, 0, mug);
  fairyLights(g, -14, -3, 15, -9.7, 1.2, 20);
}

// --- studio de fin
const studio = new THREE.Group(); scene.add(studio); sets.studio = studio;
{
  const cyc = new THREE.Mesh(new THREE.CylinderGeometry(30, 30, 40, 64, 1, true, Math.PI * 0.5, Math.PI),
    new THREE.MeshStandardMaterial({ color: 0x8f7cff, side: THREE.BackSide, roughness: 0.9 }));
  cyc.position.set(0, 18, 8); studio.add(cyc);
  const fl = mesh(new THREE.CircleGeometry(40, 48), matte(0x9d8cff), 0, 0, 0, studio); fl.rotation.x = -Math.PI / 2;
  for (let i = 0; i < 40; i++) {
    const c = new THREE.Mesh(rbox(0.5, 0.18, 0.3, 0.05), plastic(BOOKC[i % 8]));
    c.userData = { x: (rnd() - 0.5) * 22, y: rnd() * 30, z: -4 + rnd() * 6, s: 2 + rnd() * 3, r: rnd() * 6 };
    studio.add(c); (sets.confetti = sets.confetti || []).push(c);
  }
}

// ------------------------------------------------------------------ DOM
const $ = id => document.getElementById(id);
const dom = { hook: $('hook'), cap: $('cap'), who: $('who'), big: $('big'), flash: $('flash'), xp: $('xp'), cards: $('cards'), end: $('end'), vig: $('vignette') };
const WHO = { PAPA: ['PAPA', '#2c3550'], EMMA: ['EMMA', '#8e6ad8'], LEA: ['LÉA', '#e0568f'] };
function renderCaption(t) {
  const l = TL.lines.find(l => t >= l.start - 0.05 && t <= l.start + l.dur + 0.25);
  if (!l) { dom.cap.innerHTML = ''; dom.who.style.opacity = 0; return; }
  const words = l.cap.split(' ');
  const tot = words.reduce((a, w) => a + w.length + 1, 0);
  let acc = 0, cur = 0;
  const times = words.map(w => { const s = l.start + l.dur * acc / tot; acc += w.length + 1; return s; });
  times.forEach((s, i) => { if (t >= s) cur = i; });
  const chunk = Math.floor(cur / 3);
  const shown = words.slice(chunk * 3, chunk * 3 + 3);
  const st = times[chunk * 3];
  const pop = backOut((t - st) / 0.18);
  dom.cap.innerHTML = shown.map((w, i) => `<span class="${chunk * 3 + i === cur ? 'on' : ''}">${w}</span>`).join(' ');
  dom.cap.style.transform = `scale(${0.75 + 0.25 * pop})`;
  const [n, c] = WHO[l.who];
  dom.who.style.opacity = 1; dom.who.firstChild.textContent = n; dom.who.firstChild.style.background = c;
}
function talk(who, t) {
  for (const l of TL.lines) if (l.who === who && t >= l.start && t < l.start + l.dur) {
    const i = Math.floor((t - l.start) * 30); return l.env[Math.min(i, l.env.length - 1)] || 0;
  }
  return 0;
}
const blink = (t, off = 0) => ((t + off) % 3.1) < 0.1;
function xpPop(list, t) {
  // list: [[tStart, text, x, y]]
  dom.xp.innerHTML = list.filter(([s]) => t >= s && t < s + 1.1).map(([s, txt, x, y]) => {
    const k = (t - s) / 1.1, sc = backOut(k * 4);
    return `<div class="xp" style="left:${x}px;top:${y - k * 120}px;opacity:${1 - clamp((k - 0.75) * 4)};transform:translate(-50%,0) scale(${sc}) rotate(-6deg)">${txt}</div>`;
  }).join('');
}

// ------------------------------------------------------------------ scènes
function cam(pos, target, fov = 38, shake = 0, t = 0) {
  camera.position.set(pos[0] + Math.sin(t * 1.7) * 0.06 + Math.sin(t * 31) * shake, pos[1] + Math.sin(t * 2.3) * 0.05 + Math.cos(t * 27) * shake, pos[2]);
  camera.fov = fov; camera.updateProjectionMatrix();
  camera.lookAt(target[0], target[1], target[2]);
}
function showSet(name) { for (const k of ['chambre', 'cuisine', 'classe', 'salon', 'studio']) sets[k].visible = k === name; }
function lights({ hemiI = 1.1, keyI = 2.2, keyPos = [10, 30, 18], hemiCol = 0xfff4e6, keyCol = 0xfff1dd, exp = 1.05, env = 0.45 } = {}) {
  hemi.intensity = hemiI; hemi.color.set(hemiCol); key.intensity = keyI; key.color.set(keyCol);
  key.position.set(...keyPos); key.target.position.set(0, 0, 0);
  renderer.toneMappingExposure = exp; scene.environmentIntensity = env;
}
const phoneGlow = new THREE.PointLight(0x9fd0ff, 0, 8, 2); scene.add(phoneGlow);
function holdPhone(fig, side = 1, mode) {
  const hand = fig.arms[side === 1 ? 1 : 0].userData.hand;
  hand.add(heldPhone); heldPhone.visible = true;
  heldPhone.position.set(-side * 0.25, -0.5, 0.55);
  heldPhone.rotation.set(-1.25, side * -0.35, 0);
  heldPhone.scale.setScalar(0.5);
}
function resetAll() {
  [emma, lea, papa, ...extras].forEach(f => { f.root.visible = false; f.root.scale.setScalar(1); f.root.rotation.set(0, 0, 0); f.set(); });
  heldPhone.visible = false; hero.visible = false; phoneGlow.intensity = 0;
  if (papa.glasses) papa.glasses.visible = false;
  fallen.forEach(b => (b.visible = false));
  dom.hook.textContent = ''; dom.big.textContent = ''; dom.flash.style.opacity = 0; dom.xp.innerHTML = '';
  dom.cards.innerHTML = ''; dom.end.style.display = 'none'; dom.vig.style.opacity = 1;
  heroHands.forEach(h => (h.material = heroEmmaSkin));
  sets.deskLamp.intensity = 30;
}
function place(f, x, y, z, ry = 0) { f.root.visible = true; f.root.position.set(x, y, z); f.root.rotation.y = ry; }
const SIT = { legs: [-Math.PI / 2, -Math.PI / 2] };
function heroShot(mode, extra = {}, dist = 3.3, y = -0.15) {
  hero.visible = true; hero.position.set(0, y, -dist); hero.rotation.set(0.05, 0, 0);
  phoneState = { mode, ...extra }; phoneTex.redraw(phoneState);
}
function punch(u, amt = 6) { return amt * (1 - easeOut(u / 0.3)); }

const S = {};
S.s1_papa = (u, d, t) => {
  showSet('chambre'); lights({ hemiI: 0.7, keyI: 1.2, exp: 1.0 });
  dom.hook.textContent = '*contrôle demain à 8h*';
  place(papa, 12.2, 0, 2, -Math.PI / 2 + 0.25);
  const tk = talk('PAPA', t);
  const point = keys(u, [[0, 0], [0.4, -1.45], [d, -1.5]]);
  papa.set({ armR: [point, 0.1], armL: [0, 0.05], head: [0.08, 0, Math.sin(u * 6) * 0.04 * (tk > 0)], face: 'flat', brows: 'angry', talk: tk, blink: blink(t) , lean: [0.06, 0] });
  const z = keys(u, [[0, 1], [d, 0]]);
  cam([2.5 + z * 1.5, 7.2, 3.6], [12.2, 7.0, 2.2], 34 + punch(u, 8), 0, t);
};
S.s2_emma = (u, d, t) => {
  showSet('chambre'); lights({ hemiI: 0.8, keyI: 1.6 });
  dom.hook.textContent = '*contrôle demain à 8h*';
  place(emma, -10.6, 0.75, -4.5, 0);
  const tk = talk('EMMA', t);
  const thumbs = keys(u, [[0, 0], [0.3, -2.6], [d - 0.5, -2.7], [d - 0.2, 0]]);
  emma.set({ ...SIT, armR: [thumbs, 0.15], armL: [-1.1, -0.1], head: [0, 0.15, -0.08], face: 'smile', big: true, brows: 'up', talk: tk, blink: blink(t, 1) });
  holdPhone(emma, -1);
  cam([-6.0, 8.6, 10.5], [-10.4, 6.3, -4.2], 32 + punch(u), 0, t);
};
S.s3_panique = (u, d, t) => {
  showSet('chambre');
  const dark = keys(u, [[0, 0], [0.8, 1]]);
  lights({ hemiI: lerp(0.9, 0.35, dark), keyI: lerp(1.6, 0.4, dark), hemiCol: 0xb8c4ff, exp: 1.1 });
  dom.hook.textContent = '*contrôle demain à 8h*';
  placeBooks(u - 0.05);
  place(emma, 1.5, -2.42, 0, 0);
  const tk = talk('EMMA', t);
  const panic = u > 0.6;
  emma.set({ ...SIT, armL: panic ? [-0.4, 0.9] : [0, 0], armR: panic ? [-0.4, 0.9] : [0, 0], head: [0.05, Math.sin(u * 3) * 0.12, 0], face: panic ? 'o' : 'smile', brows: panic ? 'worried' : 'up', talk: tk, blink: blink(t) });
  const k = keys(u, [[0, 0], [0.9, 0], [2.6, 1]]);
  cam([lerp(1.5, 1.5, k), lerp(16, 4.6, k), lerp(22, 7.5, k)], [1.5, lerp(3, 4.4, k), 0], lerp(40, 34, k), u < 1.0 ? 0.05 : 0.01, t);
};
S.s4_sos = (u, d, t) => {
  showSet('chambre'); lights({ hemiI: 0.35, keyI: 0.4, hemiCol: 0xb8c4ff });
  placeBooks(99);
  place(emma, 1.5, -2.42, 0, 0); emma.set({ ...SIT, face: 'o', brows: 'worried' });
  cam([1.5, 4.3, 4.2], [1.5, 4.4, 0], 40, 0, t);
  heroShot('chat', { p: clamp((u - 0.15) / 1.4), sent: u > 1.75, t: u }, 3.0, -0.05);
  hero.position.y += -0.05 + Math.sin(u * 2) * 0.02;
  hero.rotation.z = Math.sin(u * 1.3) * 0.03;
  if (u > 1.75 && u < 2.1) dom.flash.style.opacity = 0.0;
};
S.s5_lea = (u, d, t) => {
  showSet('chambre'); lights({ hemiI: 0.75, keyI: 1.4 });
  placeBooks(99);
  place(emma, 0.3, -2.42, 0, 0.35);
  place(lea, 4.6, 0, 0.8, -0.45);
  const s = backOut(u / 0.35); lea.root.scale.setScalar(Math.max(0.01, s));
  const tl = talk('LEA', t), te = talk('EMMA', t);
  lea.set({ armL: [0, 0.75], armR: [keys(u, [[0, 0], [0.5, -1.2], [1.6, -1.0], [2.2, 0]]), 0.2], head: [0, -0.25, 0.05], face: 'smile', brows: 'smug', talk: tl, blink: blink(t, 2) });
  emma.set({ ...SIT, head: [-0.05, 0.45, te ? 0.15 : 0], face: te || u > 2.7 ? 'o' : 'smile', brows: u > 2.6 ? 'smug' : 'worried', talk: te, blink: blink(t) });
  cam([2.4, 5.6, 15.5], [2.4, 4.8, 0], 36 + punch(u), 0, t);
};
S.s6_etapes = (u, d, t) => {
  showSet('chambre'); lights({ hemiI: 0.95, keyI: 1.6 });
  placeBooks(99);
  const L = linesOf('s6_etapes'), sc = sceneOf('s6_etapes');
  const t1 = L[0].start - sc.start, t2 = L[1].start - sc.start, t3 = L[2].start - sc.start;
  const step = u < t2 - 0.1 ? 1 : u < t3 - 0.1 ? 2 : 3;
  const ss = [0, t1, t2, t3][step];
  const pop = backOut((u - ss) / 0.3);
  dom.big.textContent = String(step);
  dom.big.style.transform = `scale(${0.3 + 0.7 * pop}) rotate(${(1 - pop) * -20}deg)`;
  dom.big.style.opacity = clamp((u - ss) / 0.1);
  if (step === 1) {
    // vue au-dessus du bureau, photo du cahier
    cam([6, 13.5, -4.5], [6, 5.2, -7.6], 42, 0, t);
    heroShot('camera', {}, 3.4, 0.25);
    const fl = u - (t1 + 0.15);
    dom.flash.style.opacity = fl > 0 && fl < 0.35 ? 1 - fl / 0.35 : 0;
  } else if (step === 2) {
    cam([1.5, 4.5, 6], [1.5, 4.4, 0], 40, 0, t);
    place(emma, 1.5, -2.42, 0, 0); emma.set({ ...SIT, face: 'smile', brows: 'up' });
    heroShot('quiz', { build: clamp((u - t2) / 1.2), xp: 25, q: 0 }, 3.2, -0.1);
  } else {
    place(emma, 0.6, 0, 0.5, 0.15);
    place(lea, 6.0, 0, -0.5, -0.5);
    const tl = talk('LEA', t);
    const tap = u - t3;
    emma.set({ armR: [-1.2, -0.05], armL: [keys(tap, [[0, -0.9], [0.9, -0.9], [1.1, -1.3], [1.3, -0.9]]), 0.15], head: [0.25, 0, 0], face: tap > 1.2 ? 'open' : 'smile', big: true, brows: 'up', blink: blink(t) });
    holdPhone(emma, 1);
    phoneState = { mode: 'quiz', q: 0, xp: 25, answered: tap > 1.2 }; phoneTex.redraw(phoneState);
    lea.set({ armL: [0, 0.7], armR: [-0.6, 0.2], head: [0, -0.3, 0], face: 'smile', talk: tl, brows: 'smug', blink: blink(t, 1) });
    cam([2.5, 7, 15], [2.5, 5.2, 0], 36, 0, t);
    phoneGlow.position.set(0.6, 6.5, 3); phoneGlow.intensity = 6;
    // cartes de quiz flottantes (hologrammes)
    const cards = [[95, 330, 0], [505, 400, 1], [120, 560, 2]];
    dom.cards.innerHTML = cards.map(([x, y, q], i) => {
      const k = backOut((tap - 0.15 * i) / 0.4), Q = QUIZ[q];
      return `<div class="card" style="left:${x}px;top:${y + Math.sin(t * 2 + i) * 8}px;opacity:${clamp(k)};transform:scale(${k}) rotate(${(i - 1) * 5}deg)">${Q.q}
        ${Q.a.slice(0, 2).map((a, j) => `<div class="opt ${tap > 1.2 && j === Q.ok ? 'ok' : ''}">${tap > 1.2 && j === Q.ok ? '✔ ' : ''}${a}</div>`).join('')}</div>`;
    }).join('');
    xpPop([[t3 + sc.start + 1.25, '+25 XP ⚡', 360, 230]], t);
  }
};
S.s7_montage = (u, d, t) => {
  const sc = sceneOf('s7_montage');
  const ab = t => t - sc.start;
  xpPop([[sc.start + 0.6, '+25 XP', 470, 330], [sc.start + 1.8, '+30 XP 🔥', 250, 360], [sc.start + 3.0, '+35 XP 🚀', 480, 330]], t);
  if (u < 1.2) { // au lit, la nuit
    showSet('chambre'); lights({ hemiI: 0.25, keyI: 0.2, hemiCol: 0x8fa0ff, exp: 1.2 });
    placeBooks(99); sets.deskLamp.intensity = 0;
    place(emma, -10.6, 0.75, -4.5, 0);
    emma.set({ ...SIT, armL: [-1.25, -0.1], armR: [-1.25, 0.1], head: [0.3, 0, 0], face: 'smile', brows: 'up', blink: blink(t) });
    holdPhone(emma, 1);
    phoneState = { mode: 'quiz', q: 0, xp: 25, answered: u > 0.55 }; phoneTex.redraw(phoneState);
    phoneGlow.position.set(-10.6, 7.2, -1.5); phoneGlow.intensity = 30;
    cam([-8.2, 7.8, 4.5], [-10.6, 6.8, -4.5], 32 + punch(u, 5), 0, t);
  } else if (u < 2.4) { // petit-déj
    showSet('cuisine'); lights({ hemiI: 1.3, keyI: 2.6, keyPos: [-10, 25, 10] });
    sets.kitWinDay.visible = true; sets.kitLight.intensity = 20;
    place(emma, 0, 0.1, 4.6, Math.PI);
    emma.set({ ...SIT, armL: [-1.4, -0.1], armR: [-1.3, 0.2], head: [0.3, 0, 0], face: 'smile', blink: blink(t) });
    emma.root.rotation.y = Math.PI; emma.root.position.set(0.5, 0.1, -3.6);
    holdPhone(emma, 1);
    phoneState = { mode: 'quiz', q: 1, xp: 30, answered: u > 1.75 }; phoneTex.redraw(phoneState);
    emma.root.rotation.y = 0;
    cam([0.5, 9.5, 7], [0.5, 6.0, -3.6], 36 + punch(u - 1.2, 5), 0, t);
  } else { // classe
    showSet('classe'); lights({ hemiI: 1.2, keyI: 2.4, keyPos: [12, 28, 20] });
    sets.paper.visible = false;
    place(emma, 0, 0, 7.5, 0);
    const tk = talk('EMMA', t);
    emma.set({ armL: [-1.25, 0.1], armR: [-0.9, -0.1], head: [u < 2.75 ? 0.3 : -0.05, 0, 0], face: 'smile', big: true, brows: u > 3.2 ? 'up' : 'neutral', talk: tk, blink: blink(t) });
    holdPhone(emma, -1);
    phoneState = { mode: 'quiz', q: 2, xp: 35, answered: u > 2.95 }; phoneTex.redraw(phoneState);
    extras.forEach((f, i) => { const [x, z] = sets.desks[[0, 1, 2, 3, 5, 6][i]]; place(f, x, 0.1, z + 2.0, Math.PI); f.root.rotation.y = 0; f.root.position.y = 0.05; f.set({ ...SIT, head: [0, (i % 2 ? 0.3 : -0.2), 0], face: i % 2 ? 'smile' : 'flat', blink: blink(t, i) }); });
    const k = keys(u, [[2.4, 0], [d, 1]]);
    cam([lerp(3, 1.2, k), lerp(8, 7.2, k), lerp(20, 14.5, k)], [0, 6.2, 7.5], 32 + punch(u - 2.4, 5), 0, t);
  }
};
S.s8_note = (u, d, t) => {
  showSet('classe'); lights({ hemiI: 1.2, keyI: 2.4, keyPos: [12, 28, 20] });
  sets.paper.visible = true;
  const st = u - 0.9;
  sets.paperTex.redraw(st < 0 ? 0 : 1 + 1.2 * (1 - backOut(st / 0.35)));
  if (u < 1.3) {
    const z = keys(u, [[0, 0], [1.3, 1]]);
    cam([0, lerp(12, 9.6, z), 3.5 + 0.6], [0, 4.8, 3.5], 36, st > 0 && st < 0.25 ? 0.12 : 0, t);
  } else {
    place(emma, 0, 0.05, 6.0, 0);
    emma.set({ ...SIT, armL: [-1.5, 0.6], armR: [-1.5, 0.6], head: [-0.15, 0, 0], face: 'open', brows: 'up', talk: talk('EMMA', t), blink: false });
    extras.forEach((f, i) => { const [x, z] = sets.desks[[0, 1, 2, 3, 5, 6][i]]; place(f, x, 0.05, z + 2.0, 0); f.set({ ...SIT, head: [0, i % 2 ? 0.5 : -0.5, 0], face: 'o', brows: 'up' }); });
    cam([0, 6.9, 13.5], [0, 6.8, 6], 30 + punch(u - 1.3, 10), 0.03 * (u < 1.6), t);
  }
};
S.s9_cuisine = (u, d, t) => {
  showSet('cuisine'); lights({ hemiI: 0.9, keyI: 1.2, keyPos: [-10, 25, 10], keyCol: 0xffd9a8 });
  sets.kitWinDay.visible = false; sets.kitLight.intensity = 80;
  const L = linesOf('s9_cuisine'), sc = sceneOf('s9_cuisine');
  const tE = L[1].start - sc.start;
  place(papa, -6.8, 0.1, 0.5, Math.PI / 2);
  place(emma, 2.5, 0, 4.5, -Math.PI / 2 + 0.5);
  const tp = talk('PAPA', t), te = talk('EMMA', t);
  papa.set({ ...SIT, armL: [-1.3, 0.15], armR: [u < tE ? -1.6 : -1.3, 0.3], head: [-0.1, 0.25, 0], face: 'open', brows: 'up', talk: tp, blink: blink(t) });
  emma.set({ armR: [-1.6, -0.2], armL: [0, 0.1], head: [0.05, -0.25, u > tE ? 0.12 : 0], face: 'smile', big: true, brows: u > tE ? 'smug' : 'up', talk: te, blink: blink(t, 1) });
  holdPhone(emma, 1);
  phoneState = { mode: 'quiz', q: 0, xp: 25, answered: true }; phoneTex.redraw(phoneState);
  if (u < tE - 0.15) cam([0.0, 8.0, 7.5], [-6.6, 7.2, 0.6], 32 + punch(u, 8), 0, t);
  else cam([-3.8, 7.6, 13.5], [2.4, 6.6, 4.3], 32 + punch(u - tE + 0.15, 8), 0, t);
};
S.s10_nuit = (u, d, t) => {
  showSet('salon'); lights({ hemiI: 0.35, keyI: 0.25, hemiCol: 0x7f8fff, exp: 1.15 });
  place(papa, -1, 1.1, -6.2, 0);
  papa.glasses.visible = true;
  const tp = talk('PAPA', t);
  papa.set({ ...SIT, armL: [-1.35, -0.1], armR: [-1.35, 0.1], head: [0.32, 0, 0], face: 'smile', big: true, brows: 'up', talk: tp, blink: false });
  holdPhone(papa, 1);
  const done = u > d - 0.9;
  phoneState = { mode: 'quiz', q: 1, xp: 25, answered: done, streak: 1 }; phoneTex.redraw(phoneState);
  phoneGlow.position.set(-1, 8.3, -3.5); phoneGlow.intensity = 45;
  const k = keys(u, [[0, 0], [d, 1]]);
  cam([-1, lerp(9.5, 8.6, k), lerp(9, 4.5, k)], [-1, 8.2, -6.2], 34, 0, t);
  xpPop([[sceneOf('s10_nuit').start + d - 0.85, '+25 XP 🤓', 380, 300]], t);
};
S.s11_fin = (u, d, t) => {
  showSet('studio'); lights({ hemiI: 1.4, keyI: 2.6, keyPos: [8, 26, 22] });
  dom.vig.style.opacity = 0.4;
  const jump = i => Math.max(0, Math.sin((u * 6 + i) )) * 0.6;
  place(lea, -4.2, jump(0), 0.5, 0.25);
  place(emma, 0, jump(1), 1.5, 0);
  place(papa, 4.2, jump(2), 0.5, -0.25);
  papa.glasses.visible = true;
  const wave = i => -2.7 + Math.sin(u * 9 + i) * 0.35;
  lea.set({ armR: [wave(0), 0.3], armL: [0, 0.2], face: 'smile', big: true, talk: talk('LEA', t), blink: blink(t) });
  emma.set({ armR: [wave(1), 0.4], armL: [wave(2), 0.4], face: 'open', brows: 'up', blink: blink(t, 1) });
  papa.set({ armL: [wave(3), 0.3], armR: [-1.3, 0], face: 'smile', big: true, brows: 'up', blink: blink(t, 2) });
  holdPhone(papa, 1);
  phoneState = { mode: 'quiz', q: 1, xp: 25, answered: true }; phoneTex.redraw(phoneState);
  sets.confetti.forEach(c => { const d2 = c.userData; c.position.set(d2.x, 26 - ((d2.y + u * d2.s * 3) % 30), d2.z); c.rotation.set(u * d2.r, u * 2 + d2.r, 0); });
  cam([0, 6.0, 27], [0, 8.8, 0], 36, 0, t);
  dom.end.style.display = 'flex';
  const p = backOut(u / 0.45);
  $('logo').style.transform = `scale(${p}) rotate(${(1 - p) * 10}deg)`;
  $('tag').style.transform = `scale(${backOut((u - 0.35) / 0.4)}) rotate(-3deg)`;
  $('sub').style.opacity = clamp((u - 0.9) / 0.3);
};

// ------------------------------------------------------------------ boucle
window.TOTAL = TL.total;
window.renderAt = (t) => {
  resetAll();
  const sc = TL.scenes.find(s => t >= s.start && t < s.start + s.dur) || TL.scenes[TL.scenes.length - 1];
  const u = t - sc.start;
  S[sc.id](u, sc.dur, t);
  if (sc.id !== 's11_fin') renderCaption(t); else { dom.cap.innerHTML = ''; dom.who.style.opacity = 0; }
  // flash blanc de transition très court
  if (u < 0.06 && sc.start > 0 && sc.id !== 's4_sos') dom.flash.style.opacity = Math.max(+dom.flash.style.opacity || 0, 0.35 * (1 - u / 0.06));
  renderer.render(scene, camera);
};
window.renderAt(0);
window.READY = true;
