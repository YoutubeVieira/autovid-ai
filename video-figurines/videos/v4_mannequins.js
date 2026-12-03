// Vidéo « La ville où tout le monde se fige quand la musique passe » – figurines en plastique
import {
  THREE, TL, clamp, lerp, ease, easeOut, backOut, keys, plastic, matte, glow, mesh, rbox, canvasTex, sets, newSet,
  figure, place, cam, lights, talk, blink, punch, dom, capOpts, sceneOf, linesOf, run, scene, camera, renderer,
  makePhoneKit, rr, wrap,
} from '../engine.js';

// ---------------------------------------------------------------- style
capOpts.upper = true; capOpts.words = 2;
const st = document.createElement('style');
st.textContent = `
#cap{top:880px;font-size:62px}
#title,#fx{top:0;height:100%}
#cap span.on{color:#fff}
#hook{top:110px;font-size:54px;color:#fff;-webkit-text-stroke:10px #111;paint-order:stroke fill}
.timer{position:absolute;left:50%;top:95px;transform:translateX(-50%);padding:6px 34px 0;border-radius:40px;
  background:rgba(10,10,14,.85);border:5px solid #fff;color:#fff;font:800 54px/1.2 Baloo,sans-serif;white-space:nowrap}
.timer i{display:block;height:7px;margin:2px 0 8px;border-radius:4px;background:#555;overflow:hidden}
.timer i b{display:block;height:100%;background:#ffd23f}
.timer.red{border-color:#ff4d4d}.timer.red i b{background:#ff4d4d}
.timer.green{border-color:#4dff7a}.timer.green i b{background:#4dff7a}
.boom{position:absolute;left:50%;font:800 150px/1 Baloo,sans-serif;color:#fff;-webkit-text-stroke:14px #111;paint-order:stroke fill;
  text-shadow:0 12px 0 rgba(0,0,0,.35);white-space:nowrap}
.tag{position:absolute;padding:8px 22px 2px;background:#fff;border:6px solid #e3262f;border-radius:14px;color:#e3262f;
  font:800 52px/1.1 Baloo,sans-serif;transform:rotate(-6deg)}
.big{position:absolute;left:0;right:0;text-align:center;font:800 64px/1.05 Baloo,sans-serif;color:#ff3b3b;-webkit-text-stroke:10px #111;paint-order:stroke fill}
.drop{position:absolute;font-size:70px}
#flashbk{position:absolute;inset:0}
`;
document.head.appendChild(st);

// ---------------------------------------------------------------- matériaux
const MANNE = plastic(0xeae3d4, { clearcoat: 0.4, roughness: 0.45 });
const SKY = 0x8fd3ff;

// ---------------------------------------------------------------- personnages
const bernard = figure({ skin: 0xf3cba6, shirt: 0xffffff, pants: 0x4b4f5a, hair: 0x5a3820, style: 'short', tie: 0xd8262f, glasses: true, cheeks: true, shoes: 0x2b2b2b });
const maire = figure({ skin: 0xf0c49a, shirt: 0x1f2a4a, pants: 0x1f2a4a, hair: 0xb9b9b9, style: 'short', tie: 0xd8262f, blazer: 0xffffff, shoes: 0x111111 });
const mamie = figure({ skin: 0xf2cdb2, shirt: 0x8a5cd6, pants: 0x5a5f73, hair: 0xc4c4cc, style: 'bun', glasses: true, cheeks: true, shoes: 0x6a4a3a });
const leo = figure({ skin: 0xf3cba6, shirt: 0x2f8fe8, pants: 0xf2f2f2, hair: 0xf2cf4a, style: 'short', glasses: true, shoes: 0xffffff });
const boulanger = figure({ skin: 0xf3cba6, shirt: 0xffffff, pants: 0xf4f4f4, hair: 0x3a2618, style: 'short', cheeks: true, shoes: 0x333333 });
const gamin = figure({ skin: 0xc98d63, shirt: 0x37c45a, pants: 0x222222, hair: 0x1a1a1a, style: 'short', shoes: 0xff6a3d });
const COLS = [0xff8a5c, 0x6cc4a1, 0xffd166, 0x7aa6ff, 0xe06c9f, 0x9ad65f, 0xf2a03d, 0x4bc0c8];
const foule = COLS.map((c, i) => figure({ skin: [0xf6cda6, 0xc98d63, 0x8a5a3c][i % 3], shirt: c, pants: [0x3c4a6b, 0x2a2a2a, 0x6b4a3c][i % 3],
  hair: [0x2b1b12, 0xd9a441, 0x111111, 0x7a3b1a][i % 4], style: ['short', 'long', 'pony', 'short', 'bun', 'long', 'short', 'pony'][i], shoes: 0x333333, cheeks: i % 2 === 0 }));
// mannequins de la grande foule finale (simples)
const manns = Array.from({ length: 26 }, (_, i) => figure({ skin: 0xeae3d4, shirt: 0xeae3d4, pants: 0xeae3d4, hair: 0xeae3d4,
  style: ['short', 'bun', 'pony', 'short'][i % 4], glasses: i % 5 === 0, shoes: 0xeae3d4 }));

// lunettes de soleil de Léo
leo.lenses.forEach(l => { l.material = new THREE.MeshBasicMaterial({ color: 0x111111 }); l.scale.setScalar(1.2); });
// mèches de Léo (blond en pointes)
for (let i = 0; i < 7; i++) {
  const c = mesh(new THREE.ConeGeometry(0.32, 0.9, 8), plastic(0xf2cf4a), -0.9 + i * 0.3, 2.15 + (i % 2) * 0.12, 0.1 - (i % 3) * 0.25, leo.head);
  c.rotation.z = (i - 3) * -0.12;
}
// toque du boulanger
mesh(new THREE.CylinderGeometry(0.95, 0.95, 1.2, 24), plastic(0xffffff), 0, 2.55, 0, boulanger.head);
mesh(new THREE.SphereGeometry(1.25, 24, 16), plastic(0xffffff), 0, 3.4, 0, boulanger.head).scale.y = 0.75;
// bandeau du gamin
mesh(new THREE.CylinderGeometry(1.13, 1.13, 0.3, 28, 1, true), plastic(0xe3262f, { side: THREE.DoubleSide }), 0, 1.75, 0, gamin.head);

// transformation en mannequin (échange des matériaux)
function mannequin(f, on) {
  f.root.traverse(m => {
    if (!m.isMesh) return;
    if (m.userData.orig === undefined) m.userData.orig = m.material;
    if (m.userData.hidByMan) { m.visible = true; m.userData.hidByMan = false; }
    if (on && m.userData.orig.type === 'MeshBasicMaterial' && !m.userData.orig.map) { if (m.visible) { m.visible = false; m.userData.hidByMan = true; } return; }
    m.material = on ? MANNE : m.userData.orig;
  });
}
const allFig = [bernard, maire, mamie, leo, boulanger, gamin, ...foule];

// ---------------------------------------------------------------- accessoires
function makePigeon() {
  const g = new THREE.Group();
  mesh(new THREE.SphereGeometry(0.75, 18, 12), plastic(0x8a93a0), 0, 0.7, 0, g).scale.set(1, 0.85, 1.3);
  mesh(new THREE.SphereGeometry(0.45, 16, 12), plastic(0x7a8494), 0, 1.5, 0.6, g);
  mesh(new THREE.ConeGeometry(0.13, 0.4, 8), plastic(0xf2a03d), 0, 1.45, 1.1, g).rotation.x = Math.PI / 2;
  [-1, 1].forEach(s => mesh(new THREE.SphereGeometry(0.08, 8, 8), plastic(0xff3b2f), s * 0.22, 1.62, 0.95, g));
  mesh(new THREE.SphereGeometry(0.5, 12, 8), plastic(0x5e9a7c), 0, 1.05, 0.4, g).scale.set(1, 0.6, 0.6);
  [-1, 1].forEach(s => { const w = mesh(new THREE.SphereGeometry(0.55, 12, 8), plastic(0x6f7987), s * 0.6, 0.8, -0.1, g); w.scale.set(0.35, 0.7, 1.2); g.userData['w' + s] = w; });
  [-1, 1].forEach(s => mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.4), plastic(0xf2a03d), s * 0.2, 0.1, 0, g));
  return g;
}
function makeChien() {
  const g = new THREE.Group();
  const w = plastic(0xffffff);
  mesh(rbox(2.4, 1.3, 1.3, 0.4), w, 0, 1.6, 0, g);
  mesh(rbox(1.3, 1.2, 1.2, 0.4), w, 1.4, 2.4, 0, g);
  mesh(rbox(0.7, 0.5, 0.8, 0.2), w, 2.15, 2.2, 0, g);
  mesh(new THREE.SphereGeometry(0.16, 10, 8), plastic(0x111111), 2.55, 2.3, 0, g);
  [-1, 1].forEach(s => { mesh(new THREE.SphereGeometry(0.1, 8, 8), plastic(0x111111), 1.9, 2.65, s * 0.35, g); const e = mesh(rbox(0.35, 0.7, 0.2, 0.1), w, 1.3, 3.1, s * 0.4, g); e.rotation.x = s * 0.3; });
  const legs = [];
  [[-0.8, -0.4], [-0.8, 0.4], [0.8, -0.4], [0.8, 0.4]].forEach(([x, z], i) => { const lg = new THREE.Group(); lg.position.set(x, 1.1, z); g.add(lg); mesh(rbox(0.4, 1.1, 0.4, 0.15), w, 0, -0.5, 0, lg); legs.push(lg); });
  g.userData.legs = legs;
  const tail = mesh(rbox(0.25, 0.9, 0.25, 0.1), w, -1.3, 2.3, 0, g); tail.rotation.z = 0.7;
  return g;
}
function makeMouche() {
  const g = new THREE.Group();
  mesh(new THREE.SphereGeometry(0.16, 10, 8), plastic(0x161616), 0, 0, 0, g).scale.z = 1.4;
  [-1, 1].forEach(s => { const w = new THREE.Mesh(new THREE.CircleGeometry(0.2, 12), new THREE.MeshBasicMaterial({ color: 0xcfe8ff, transparent: true, opacity: 0.6, side: THREE.DoubleSide })); w.position.set(s * 0.18, 0.12, 0); w.rotation.x = -1.2; g.add(w); });
  return g;
}
function makeBaguette() {
  const b = mesh(new THREE.CapsuleGeometry(0.35, 4.2, 6, 12), plastic(0xd99a4e, { roughness: 0.6 }), 0, 0, 0);
  b.rotation.z = Math.PI / 2;
  return b;
}
function makeDeambulateur() {
  const g = new THREE.Group();
  const m = plastic(0xb9bec6, { metalness: 0.6 });
  [[-1, -0.8], [1, -0.8], [-1, 0.8], [1, 0.8]].forEach(([x, z]) => mesh(new THREE.CylinderGeometry(0.08, 0.08, 4.2, 8), m, x, 2.1, z, g));
  [-1, 1].forEach(x => mesh(new THREE.CylinderGeometry(0.1, 0.1, 1.8, 8), m, x, 4.2, 0, g).rotation.x = Math.PI / 2);
  mesh(new THREE.CylinderGeometry(0.08, 0.08, 2, 8), m, 0, 4.2, -0.8, g).rotation.z = Math.PI / 2;
  return g;
}
function makePoof() {
  const g = new THREE.Group();
  for (let i = 0; i < 14; i++) {
    const p = new THREE.Mesh(new THREE.SphereGeometry(1, 12, 10), new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: 0.9, roughness: 1 }));
    const a = i * 2.39, r = 1.2 + (i % 4) * 0.5;
    p.userData = { x: Math.cos(a) * r, y: 1 + (i % 5) * 1.5, z: Math.sin(a) * r * 0.6, s: 0.9 + (i % 3) * 0.4 };
    g.add(p);
  }
  scene.add(g);
  return g;
}
function poof(g, x, y, z, k) {
  // k : 0 -> 1 (durée ~0.7 s)
  g.visible = k > 0 && k < 1;
  if (!g.visible) return;
  g.position.set(x, y, z);
  g.children.forEach(p => {
    const d = p.userData, e = easeOut(k * 1.6);
    p.position.set(d.x * (0.5 + e), d.y + e * 1.2, d.z * (0.5 + e) + 1);
    p.scale.setScalar(d.s * (0.4 + e * 1.3) * (1 - k * 0.5));
    p.material.opacity = 0.95 * (1 - clamp((k - 0.5) * 2));
  });
}
const pigeon = makePigeon(); scene.add(pigeon);
const chien = makeChien(); scene.add(chien);
const mouche = makeMouche(); scene.add(mouche);
const baguette = makeBaguette(); scene.add(baguette);
const deamb = makeDeambulateur(); scene.add(deamb);
const ballon = mesh(new THREE.SphereGeometry(0.75, 20, 14), plastic(0xff6a3d), 0, 0, 0); scene.add(ballon);
const batte = mesh(new THREE.CylinderGeometry(0.18, 0.32, 4, 12), plastic(0xd9a066), 0, 0, 0); scene.add(batte);
const poofs = [makePoof(), makePoof()];
const PROPS = [pigeon, chien, mouche, baguette, deamb, ballon, batte, ...poofs];

// ---------------------------------------------------------------- textures panneaux
function signTex(w, h, bg, fg, lines, font = 72, stroke = null) {
  return canvasTex(w, h, (g) => {
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.font = `800 ${font}px Baloo, sans-serif`;
    lines.forEach((l, i) => g.fillText(l, w / 2, h / 2 + (i - (lines.length - 1) / 2) * font * 1.05));
    if (stroke) { g.strokeStyle = stroke; g.lineWidth = 14; g.strokeRect(7, 7, w - 14, h - 14); }
  });
}
function plane(tex, w, h, x, y, z, parent, ry = 0) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.7 }));
  m.position.set(x, y, z); m.rotation.y = ry; parent.add(m); return m;
}

// ---------------------------------------------------------------- décor : la place
const place_ = newSet('place');
{
  const g = place_;
  const dalle = canvasTex(512, 512, (c, w, h) => {
    c.fillStyle = '#e9e6df'; c.fillRect(0, 0, w, h);
    c.strokeStyle = '#cfcac0'; c.lineWidth = 4;
    for (let i = 0; i <= 8; i++) { c.beginPath(); c.moveTo(i * 64, 0); c.lineTo(i * 64, h); c.stroke(); c.beginPath(); c.moveTo(0, i * 64); c.lineTo(w, i * 64); c.stroke(); }
  });
  dalle.wrapS = dalle.wrapT = THREE.RepeatWrapping; dalle.repeat.set(10, 10);
  const sol = mesh(new THREE.PlaneGeometry(200, 200), new THREE.MeshStandardMaterial({ map: dalle, roughness: 0.8 }), 0, 0, 0, g);
  sol.rotation.x = -Math.PI / 2;
  // mairie
  const mairie = new THREE.Group(); mairie.position.set(0, 0, -26); g.add(mairie);
  mesh(rbox(30, 16, 8, 0.3), plastic(0xf1e6cf), 0, 8, 0, mairie);
  mesh(rbox(31, 1.2, 9, 0.3), plastic(0xc0392b), 0, 16.4, 0, mairie);
  mesh(rbox(10, 10, 7, 0.3), plastic(0xf1e6cf), 0, 21, 0, mairie);
  mesh(new THREE.ConeGeometry(7.5, 5, 4), plastic(0x2f4a7a), 0, 28.4, 0, mairie).rotation.y = Math.PI / 4;
  const horloge = canvasTex(256, 256, (c, w, h) => {
    c.fillStyle = '#fff'; c.beginPath(); c.arc(128, 128, 120, 0, 7); c.fill();
    c.lineWidth = 12; c.strokeStyle = '#222'; c.stroke();
    for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; c.fillStyle = '#222'; c.fillRect(128 + Math.cos(a) * 95 - 4, 128 + Math.sin(a) * 95 - 4, 8, 8); }
    c.lineCap = 'round'; c.lineWidth = 12; c.beginPath(); c.moveTo(128, 128); c.lineTo(128, 50); c.stroke();
    c.lineWidth = 9; c.beginPath(); c.moveTo(128, 128); c.lineTo(190, 128); c.stroke();
  });
  const hm = new THREE.Mesh(new THREE.CircleGeometry(3.6, 40), new THREE.MeshStandardMaterial({ map: horloge })); hm.position.set(0, 21.5, 3.55); mairie.add(hm);
  plane(signTex(1024, 150, '#ffffff', '#1f3a6e', ['MAIRIE DE BLOCVILLE'], 90), 22, 3.2, 0, 13.2, 4.05, mairie);
  for (let i = 0; i < 5; i++) { if (i === 2) continue; mesh(rbox(3, 4.5, 0.4, 0.2), plastic(0x6fb6e0), -10 + i * 5, 8, 4.0, mairie); }
  mesh(rbox(4.5, 7, 0.4, 0.2), plastic(0x6b3e26), 0, 3.5, 4.0, mairie);
  // drapeaux
  [-1, 1].forEach(s => { mesh(new THREE.CylinderGeometry(0.15, 0.15, 7), plastic(0x888888), s * 4, 18, 4.3, mairie); mesh(rbox(2.5, 1.6, 0.1, 0.05), plastic(s < 0 ? 0x2f5bd8 : 0xe3262f), s * 4 + 1.3, 20.5, 4.3, mairie); });
  // boulangerie (gauche)
  const boul = new THREE.Group(); boul.position.set(-24, 0, -14); boul.rotation.y = 0.5; g.add(boul);
  mesh(rbox(14, 11, 7, 0.3), plastic(0xf7d9a8), 0, 5.5, 0, boul);
  mesh(rbox(15, 0.8, 8, 0.2), plastic(0x8b4a2b), 0, 11.2, 0, boul);
  plane(signTex(800, 150, '#8b4a2b', '#ffe9b8', ['BOULANGERIE'], 100), 11, 2, 0, 9, 3.6, boul);
  mesh(rbox(9, 4, 0.3, 0.1), plastic(0xbfe3f2, { transparent: true, opacity: 0.7 }), 0, 4.5, 3.55, boul);
  for (let i = 0; i < 7; i++) { const s = mesh(rbox(1.6, 0.25, 0.25, 0.1), plastic([0xe0d8cc, 0xffffff][i % 2]), -4 + i * 1.3, 7.2, 3.6, boul); }
  // enceinte géante
  const enc = new THREE.Group(); enc.position.set(9, 0, -12); g.add(enc); sets.enceinte = enc;
  mesh(rbox(10, 16, 6, 0.5), plastic(0x18181c), 0, 8, 0, enc);
  sets.cones = [[0, 11.5, 3.4], [0, 4.5, 3.6]].map(([x, y, r]) => {
    const c = new THREE.Group(); c.position.set(x, y, 3.05); enc.add(c);
    mesh(new THREE.TorusGeometry(r, 0.35, 12, 40), plastic(0x2b2b30), 0, 0, 0, c);
    mesh(new THREE.CircleGeometry(r, 40), plastic(0x0d0d10), 0, 0, -0.1, c);
    mesh(new THREE.SphereGeometry(r * 0.3, 20, 12), plastic(0x2b2b30), 0, 0, 0, c).scale.z = 0.5;
    return c;
  });
  // boutique de Léo (droite)
  const bout = new THREE.Group(); bout.position.set(25, 0, -14); bout.rotation.y = -0.5; g.add(bout);
  mesh(rbox(14, 11, 7, 0.3), plastic(0x1a1a1f), 0, 5.5, 0, bout);
  plane(signTex(800, 150, '#1a1a1f', '#f5d76e', ['LÉO MODE'], 110), 11, 2, 0, 9, 3.6, bout);
  mesh(rbox(10, 5, 0.3, 0.1), plastic(0xfff4d0), 0, 4.2, 3.55, bout);
  // maisons colorées en arrière-plan
  const HC = [0xe74c3c, 0x3498db, 0xf1c40f, 0x2ecc71, 0x9b59b6, 0xe67e22, 0x1abc9c, 0xff7eb6];
  for (let i = 0; i < 14; i++) {
    const s = i % 2 ? 1 : -1, k = Math.floor(i / 2);
    const x = s * (40 + k * 9), z = -30 + k * 3, h = 12 + (i * 7) % 8;
    const hs = new THREE.Group(); hs.position.set(x, 0, z); g.add(hs);
    mesh(rbox(8.6, h, 8, 0.2), plastic(HC[i % 8]), 0, h / 2, 0, hs);
    mesh(new THREE.ConeGeometry(6.4, 4, 4), plastic(0x3a3a46), 0, h + 2, 0, hs).rotation.y = Math.PI / 4;
    for (let j = 0; j < 2; j++) mesh(rbox(1.8, 2.2, 0.3, 0.1), plastic(0xbfe3f2), -2 + j * 4, h - 4, 4.05, hs);
  }
  // montagnes
  for (let i = 0; i < 9; i++) {
    const m = new THREE.Group(); m.position.set(-90 + i * 23, 0, -110 - (i % 3) * 10); g.add(m);
    const hh = 40 + (i * 17) % 25;
    mesh(new THREE.ConeGeometry(22, hh, 4), plastic(0x9aa7b8), 0, hh / 2, 0, m).rotation.y = 0.5;
    mesh(new THREE.ConeGeometry(8.4, hh * 0.38, 4), plastic(0xffffff), 0, hh - hh * 0.19, 0, m).rotation.y = 0.5;
  }
  // pupitre du maire
  const pup = new THREE.Group(); pup.position.set(-6, 0, -6); g.add(pup); sets.pupitre = pup;
  mesh(rbox(4, 4.6, 2.4, 0.2), plastic(0x6b3e26), 0, 2.3, 0, pup);
  mesh(rbox(4.4, 0.4, 2.8, 0.1), plastic(0x8b5a36), 0, 4.8, 0, pup);
  mesh(new THREE.CylinderGeometry(0.06, 0.06, 1.6), plastic(0x222222), 0, 5.6, 0.8, pup);
  mesh(new THREE.SphereGeometry(0.25, 12, 10), plastic(0x222222), 0, 6.4, 0.8, pup);
  // borne à incendie
  const borne = new THREE.Group(); borne.position.set(14, 0, 2); g.add(borne); sets.borne = borne;
  mesh(new THREE.CylinderGeometry(0.7, 0.8, 3, 16), plastic(0xe3262f), 0, 1.5, 0, borne);
  mesh(new THREE.SphereGeometry(0.75, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2), plastic(0xe3262f), 0, 3, 0, borne);
  [-1, 1].forEach(s => mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.6, 10), plastic(0xe3262f), s * 0.9, 2, 0, borne).rotation.z = Math.PI / 2);
  // panneau de la règle
  const pan = new THREE.Group(); pan.position.set(-10, 0, -11); pan.rotation.y = 0.25; g.add(pan); sets.panneau = pan;
  [-1, 1].forEach(s => mesh(rbox(0.4, 9, 0.4, 0.1), plastic(0x6b3e26), s * 3.2, 4.5, -0.3, pan));
  mesh(rbox(7.6, 7.4, 0.4, 0.2), plastic(0xe3262f), 0, 6, 0, pan);
  plane(canvasTex(600, 580, (c, w, h) => {
    c.fillStyle = '#fff'; c.fillRect(0, 0, w, h); c.fillStyle = '#111'; c.textAlign = 'center';
    c.font = '800 64px Baloo'; c.fillText('RÈGLE N°1', w / 2, 90);
    c.font = '800 50px Baloo';
    ['POUR LIBÉRER', 'UN MANNEQUIN :', 'TIENS-LUI LA MAIN', 'TOUTE LA CHANSON', 'SANS BOUGER'].forEach((l, i) => c.fillText(l, w / 2, 180 + i * 78));
  }), 6.8, 6.6, 0, 6, 0.22, pan);
  // fond de ciel
  scene.background = new THREE.Color(SKY);
}

// ---------------------------------------------------------------- décor : vitrine de la boutique
const vit = newSet('vitrine');
{
  const g = vit;
  const sol = mesh(new THREE.PlaneGeometry(60, 40), plastic(0xf5f2ec, { roughness: 0.25 }), 0, 0, 0, g); sol.rotation.x = -Math.PI / 2;
  mesh(new THREE.PlaneGeometry(60, 40), matte(0x15151a), 0, 20, -8, g);
  const or = plastic(0xe2b13c, { metalness: 0.7, roughness: 0.25 });
  mesh(rbox(26, 0.8, 1, 0.2), or, 0, 15.5, -1, g);
  mesh(rbox(26, 0.8, 1, 0.2), or, 0, 0.4, -1, g);
  [-1, 1].forEach(s => mesh(rbox(0.8, 15.6, 1, 0.2), or, s * 12.6, 8, -1, g));
  plane(signTex(1024, 180, '#15151a', '#f5d76e', ['LÉO MODE'], 140), 20, 3.4, 0, 18, -7.9, g);
  sets.spots = [-6, 0, 6].map(x => { const s = new THREE.SpotLight(0xfff1d6, 260, 40, 0.45, 0.6, 1.3); s.position.set(x, 15, 4); s.target.position.set(x, 0, -3); g.add(s, s.target); return s; });
  for (let i = 0; i < 12; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.22, 10, 8), glow(0xfff1c2)); b.position.set(-11.5 + i * 2.1, 15.5, -0.4); g.add(b); }
  // étiquettes de prix (textures modifiables)
  sets.tags = [0, 1, 2].map(i => {
    const tex = canvasTex(300, 200, (c, w, h, txt = ['', ''], promo = false) => {
      c.fillStyle = '#fff'; c.fillRect(0, 0, w, h); c.strokeStyle = '#e3262f'; c.lineWidth = 10; c.strokeRect(5, 5, w - 10, h - 10);
      c.fillStyle = '#111'; c.textAlign = 'center'; c.font = '800 46px Baloo'; c.fillText(txt[0], w / 2, 80);
      c.font = '800 54px Baloo'; c.fillStyle = '#e3262f'; c.fillText(txt[1], w / 2, 150);
    });
    const m = plane(tex, 3.6, 2.4, -7 + i * 7, 12.2, -2, g);
    return { tex, m };
  });
}

// ---------------------------------------------------------------- décor : flash-back (entraînement)
const fb = newSet('flashback');
{
  const g = fb;
  const sol = mesh(new THREE.PlaneGeometry(60, 40), matte(0xc9a77a), 0, 0, 0, g); sol.rotation.x = -Math.PI / 2;
  mesh(new THREE.PlaneGeometry(60, 40), matte(0xe0c79c), 0, 20, -8, g);
  const ch = new THREE.Group(); g.add(ch); sets.chaise = ch;
  mesh(rbox(3.6, 0.4, 3.2, 0.1), plastic(0x8b5a36), 0, 2.8, 0, ch);
  mesh(rbox(3.6, 5.5, 0.4, 0.1), plastic(0x8b5a36), 0, 5.4, -1.5, ch);
  [[-1.5, -1.3], [1.5, -1.3], [-1.5, 1.3], [1.5, 1.3]].forEach(([x, z]) => mesh(rbox(0.35, 2.8, 0.35, 0.1), plastic(0x8b5a36), x, 1.4, z, ch));
  sets.cordes = [4.4, 5.3].map(y => { const c = mesh(new THREE.TorusGeometry(1.85, 0.16, 8, 30), plastic(0xd9b26b, { roughness: 0.9 }), 0, y, -0.3, g); c.rotation.x = Math.PI / 2; c.scale.set(1, 0.85, 1); return c; });
}

// ---------------------------------------------------------------- téléphone de Léo
const phone = makePhoneKit((g, w, h, s) => {
  if (s.mode === 'tuto') {
    g.fillStyle = '#efe4cf'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#5a4a3a'; g.font = '800 40px Baloo'; g.textAlign = 'center';
    g.fillText('TUTO : PLIER', w / 2, 240); g.fillText('UN DRAP-HOUSSE', w / 2, 290);
    g.fillStyle = '#fff'; g.save(); g.translate(w / 2, 470); g.rotate(Math.sin(s.t * 2) * 0.1);
    g.fillRect(-120, -70, 240, 140); g.strokeStyle = '#c9b89a'; g.lineWidth = 5; g.strokeRect(-120, -70, 240, 140); g.restore();
    g.fillStyle = '#8a7a6a'; g.font = '700 26px Baloo'; g.fillText('😴 12 vues', w / 2, 700);
  } else {
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#ff5fa2'); gr.addColorStop(1, '#ffcf3f');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.font = '800 54px Baloo'; g.textAlign = 'center'; g.fillStyle = '#fff'; g.strokeStyle = '#111'; g.lineWidth = 8;
    g.strokeText('BISOU BANANE', w / 2, 150); g.fillText('BISOU BANANE', w / 2, 150);
    g.font = '120px "Noto Color Emoji"';
    g.save(); g.translate(w / 2, 430); g.rotate(Math.sin(s.t * 10) * 0.35); g.fillText('🍌', 0, 40); g.restore();
    g.font = '70px "Noto Color Emoji"'; g.fillText('💋', w / 2 - 130, 330 + Math.sin(s.t * 8) * 20); g.fillText('🕺', w / 2 + 130, 330 + Math.cos(s.t * 8) * 20);
    g.fillStyle = '#fff'; g.font = '800 30px Baloo'; g.textAlign = 'right';
    g.fillText('❤️ 4,5 M', w - 24, 640); g.fillText('💬 210 K', w - 24, 700); g.fillText('↗ 98 K', w - 24, 760);
  }
  if (s.glitch) { g.fillStyle = 'rgba(0,255,255,.35)'; for (let i = 0; i < 8; i++) g.fillRect(0, (i * 137 + s.t * 900) % h, w, 18); }
});

// ---------------------------------------------------------------- outils DOM
const fmt = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
function timer(sec, cls = '') {
  dom.title.innerHTML = `<div class="timer ${cls}">${fmt(sec)} / 3:00<i><b style="width:${clamp(sec / 180) * 100}%"></b></i></div>`;
}
function boomTxt(txt, u, y = 520, rot = -8) {
  if (u < 0 || u > 0.9) return '';
  const s = backOut(u / 0.25), o = 1 - clamp((u - 0.65) / 0.25);
  return `<div class="boom" style="top:${y}px;opacity:${o};transform:translateX(-50%) scale(${s}) rotate(${rot}deg)">${txt}</div>`;
}
function hook(txt) { dom.hook.textContent = txt; }

// ---------------------------------------------------------------- poses
const ANIMS = {
  fige: [{ armL: [-2.6, 0.3], armR: [0.6, 0.2], legs: [-0.6, 0.5], lean: [0.15, 0.1], face: 'open', brows: 'up' },
    { armL: [-1.2, 0.8], armR: [-2.2, 0.2], legs: [0.4, -0.4], lean: [0, -0.1], face: 'o', brows: 'worried' },
    { armL: [-0.3, 1.4], armR: [-0.3, 1.4], legs: [0, -0.8], face: 'smile', big: true },
    { armL: [-1.6, 0.1], armR: [-0.4, 0.6], legs: [0.3, 0], head: [0.3, 0.4, 0], face: 'flat' }],
};
function danse(f, t, ph = 0, amp = 1) {
  const s = Math.sin(t * 8 + ph), c = Math.cos(t * 8 + ph);
  f.set({ armL: [-2.2 - s * 0.6 * amp, 0.5 + c * 0.3], armR: [-0.6 + s * 0.8 * amp, 0.6 - c * 0.3], legs: [s * 0.4 * amp, -s * 0.4 * amp],
    head: [0, s * 0.3, c * 0.15], lean: [0, s * 0.12 * amp], bob: Math.abs(c) * 0.4 * amp, face: 'smile', big: true, brows: 'up' });
  f.root.rotation.y += s * 0.25 * amp;
}
function figeAt(f, x, z, ry, i) { place(f, x, 0, z, ry); f.set(ANIMS.fige[i % 4]); }
function foulePlaza(t, opts = {}) {
  // foule figée / dansante disposée autour de la place
  const pos = [[-9, -4], [-4.5, -6], [4.5, -5], [10, -3], [-12, 1], [12, 2], [-7, 4.5], [7, 5]];
  foule.forEach((f, i) => {
    const [x, z] = pos[i];
    if (opts.danse) { place(f, x, 0, z, -x * 0.04); danse(f, t, i * 0.9, 1); }
    else figeAt(f, x, z, -x * 0.04, i);
    if (opts.manne && opts.manne(i)) mannequin(f, true);
  });
}
function standing(f, x, z, ry = 0, extra = {}) { place(f, x, 0, z, ry); f.set({ face: 'smile', ...extra }); }
// Bernard tient la main de Mamie-mannequin face caméra
function duo(t, { tremble = 0, knees = 0, sweat = false } = {}) {
  place(bernard, -1.3, 0, 2, 0.12); place(mamie, 1.7, 0, 2, -0.12);
  mannequin(mamie, true);
  const tr = Math.sin(t * 40) * 0.02 * tremble;
  bernard.set({ armR: [-0.25, 0.55], armL: [0, 0.05 + tr], legs: [knees, knees], lean: [knees * 0.3, tr], bob: -knees * 1.2, face: 'flat', brows: tremble > 0 ? 'worried' : 'neutral' });
  mamie.set({ armL: [-0.25, 0.5], armR: [0, 0.05], face: 'flat' });
  deamb.visible = true; deamb.position.set(1.7, 0, 4.2); deamb.rotation.y = 0; deamb.traverse(m => m.isMesh && (m.material = MANNE));
}

// ---------------------------------------------------------------- scènes
const S = {};
const day = (o = {}) => lights({ hemiI: 1.25, keyI: 2.4, keyPos: [14, 32, 22], bg: SKY, ...o });

S.s01_fige = (u, d, t) => {
  day();
  hook(u < 2.0 ? 'QUAND CETTE MUSIQUE PASSE…' : 'PLUS PERSONNE NE BOUGE');
  foulePlaza(t);
  place(gamin, -1.5, 0, 3, 0.3); gamin.set({ armL: [-2.6, 0.2], armR: [0.9, 0.3], legs: [-0.9, 0.6], lean: [0.2, 0], face: 'open', brows: 'up' });
  batte.visible = true; gamin.arms[0].userData.hand.add(batte); batte.position.set(0, -0.4, 0.8); batte.rotation.set(1.3, 0, 0.3);
  ballon.visible = true; ballon.position.set(2.2, 3.2, 5);
  place(mamie, 3.5, 0, 0.5, -0.4); mamie.set({ armL: [-1.1, 0.1], armR: [-1.1, 0.1], lean: [0.15, 0], face: 'o', brows: 'up' });
  deamb.visible = true; deamb.position.set(3.5, 0, 2.6); deamb.rotation.y = -0.4;
  place(boulanger, -5, 0, -1, 0.3); boulanger.set({ armL: [-1.5, 0.2], armR: [-2.8, 0.2], face: 'open', brows: 'up' });
  const k = keys(u, [[0, 0], [d, 1]]);
  cam([lerp(-2, 2.5, k), 8, lerp(23, 20, k)], [lerp(0, 1.5, k), 4.5, 0.5], 40, 0, t);
};
S.s02_boulanger = (u, d, t) => {
  day();
  place(boulanger, -18, 0, -6, 0.5);
  boulanger.set({ armL: [-1.5, 0.3], armR: [-0.4, 0.4], face: 'flat', brows: 'neutral', blink: true });
  // la baguette tombe et rebondit sur la toque
  const k = clamp((u - 0.05) / 0.3);
  baguette.visible = true;
  baguette.position.set(-18 + 0.5, lerp(18, 11.2, k * k), -6 + 0.3);
  baguette.rotation.set(0, 0.5, Math.PI / 2 + (u > 0.35 ? (u - 0.35) * 2 : 0));
  if (u > 0.35) baguette.position.y = 11.2 + Math.sin(Math.min(1, (u - 0.35) / 0.4) * Math.PI) * 1.5 - Math.max(0, u - 0.75) * 9;
  dom.fx.innerHTML = boomTxt('BONK', u - 0.35, 260, 6);
  cam([-14, 9.2, 6], [-18, 8.6, -6], 36, u > 0.35 && u < 0.5 ? 0.15 : 0, t);
};
S.s03_maire = (u, d, t) => {
  day();
  place(maire, -6, 0, -8, 0);
  maire.set({ armL: [-1.2, 0.2], armR: [-2.0, 0.5], face: 'open', brows: 'up', blink: true });
  pigeon.visible = true; maire.head.add(pigeon); pigeon.position.set(0, 2.1, 0); pigeon.scale.setScalar(0.8); pigeon.rotation.set(0, 0.6 + Math.sin(t * 3) * 0.2, 0);
  const k = keys(u, [[0, 0], [d, 1]]);
  cam([-6, 8.5, lerp(6, 4.5, k)], [-6, 8, -8], 38, 0, t);
};
S.s04_chien = (u, d, t) => {
  day();
  chien.visible = true; chien.position.set(16.3, 0, 2); chien.rotation.y = 0;
  chien.userData.legs[1].rotation.x = -1.3;
  chien.scale.setScalar(1.3);
  cam([16.6, 4.4, 15.5], [16.4, 2.8, 2], 36, 0, t);
};
S.s05_pouf = (u, d, t) => {
  day();
  foulePlaza(t);
  // le gamin vacille puis se transforme
  place(gamin, 0, 0, 2, 0);
  if (u < 0.55) {
    gamin.set({ armL: [-0.4 + Math.sin(u * 30) * 0.4, 0.5], armR: [-0.4 - Math.sin(u * 30) * 0.4, 0.5], legs: [Math.sin(u * 20) * 0.3, -Math.sin(u * 20) * 0.3], head: [0, Math.sin(u * 25) * 0.3, 0], face: 'o', brows: 'worried' });
    dom.fx.innerHTML = `<div class="drop" style="left:420px;top:330px">💦</div>`;
  } else {
    mannequin(gamin, true);
    gamin.set({ armL: [-0.6, 0.3], armR: [-0.2, 0.2], legs: [0.2, -0.2], face: 'flat' });
    if (u > 1.0) dom.fx.innerHTML = `<div class="tag" style="left:400px;top:${360}px;transform:rotate(-8deg) scale(${backOut((u - 1.0) / 0.3)})">39,99 €</div>`;
  }
  dom.fx.innerHTML += boomTxt('POUF', u - 0.55, 330, -8);
  poof(poofs[0], 0, 0, 2, (u - 0.5) / 0.8);
  cam([0, 6.5, 18], [0, 4.5, 2], 38 + punch(u - 0.55, 8), u > 0.55 && u < 0.75 ? 0.12 : 0, t);
};
function vitrineBase() {
  lights({ hemiI: 0.6, keyI: 0.4, keyPos: [0, 30, 20], bg: 0x15151a, exp: 1.05 });
}
S.s06_mamie = (u, d, t) => {
  vitrineBase();
  place(mamie, 1.8, 0.8, -3, -0.2); mannequin(mamie, true);
  mamie.set({ armL: [-1.1, 0.1], armR: [-1.1, 0.1], lean: [0.12, 0], face: 'o' });
  deamb.visible = true; deamb.position.set(1.8, 0.8, -1); deamb.rotation.y = -0.2; deamb.traverse(m => m.isMesh && (m.material = MANNE));
  place(leo, -3.2, 0.8, -3, 0.25);
  const pouce = u > 2.4;
  leo.set({ armR: [pouce ? -2.4 : -0.2, pouce ? 0.3 : 0.1], armL: [-0.2, 0.2], face: 'smile', big: true, brows: 'smug', blink: blink(t) });
  sets.tags[1].tex.redraw(['MAMIE', '19,99 €']); sets.tags[1].m.position.set(1.8, 12.2, -2); sets.tags[1].m.visible = true;
  sets.tags[0].m.visible = sets.tags[2].m.visible = false;
  if (u > 2.6) dom.fx.innerHTML = `<div class="drop" style="left:470px;top:270px;transform:scale(${backOut((u - 2.6) / 0.3)})"><div style="width:120px;height:120px;border-radius:60px;background:#ff4d6d;color:#fff;font:800 44px/120px Baloo;text-align:center;transform:rotate(12deg)">-50%</div></div>`;
  if (u > 0.55 && u < 1.2) dom.fx.innerHTML = `<div class="boom" style="top:280px;font-size:110px;transform:translateX(-50%) rotate(6deg)">ATCHOUM !</div>`;
  const k = keys(u, [[0, 0], [d, 1]]);
  cam([lerp(-1, 0, k), 9, lerp(20, 17, k)], [-0.5, 7.5, -3], 38, u > 0.55 && u < 0.8 ? 0.1 : 0, t);
};
S.s07_regle = (u, d, t) => {
  day();
  const L = linesOf('s07_regle'), sc = sceneOf('s07_regle');
  const tM = L[1].start - sc.start;
  if (u < tM - 0.1) {
    // gros plan sur le panneau
    const k = keys(u, [[0, 0], [tM, 1]]);
    cam([-7.8, 6.2, lerp(2, 0, k)], [-10, 6, -11], 38, 0, t);
    place(maire, 0.5, 0, -1, -0.3); maire.set({ face: 'smile' });
  } else {
    place(maire, -2, 0, 4, 0);
    const tk = talk('MAIRE', t);
    maire.set({ armR: [-1.6, -0.1], armL: [0, 0.1], head: [0.05, 0, Math.sin(t * 3) * 0.05], face: 'flat', brows: 'angry', talk: tk, blink: blink(t) });
    const uu = u - tM;
    cam([-2.6, 7.6, 15], [-2, 6.8, 4], 36 + punch(uu, 6), 0, t);
  }
};
S.s08_essais = (u, d, t) => {
  vitrineBase();
  dom.title.innerHTML = `<div class="big" style="top:140px;color:#fff;font-size:58px">ILS ONT ESSAYÉ…</div>`;
  const pairs = [[-7, 'ESSAI N°1', '0:04'], [0, 'ESSAI N°2', '1:12'], [7, 'ESSAI N°3', '2:59']];
  pairs.forEach(([x, a, b], i) => {
    const f1 = foule[i * 2], f2 = foule[i * 2 + 1];
    place(f1, x - 1.5, 0.8, -3, 0.1); place(f2, x + 1.5, 0.8, -3, -0.1);
    mannequin(f1, true); mannequin(f2, true);
    f1.set({ armR: [-0.2, 0.55], face: 'flat' }); f2.set({ armL: [-0.2, 0.55], face: 'flat' });
    sets.tags[i].tex.redraw([a, b]); sets.tags[i].m.visible = true; sets.tags[i].m.position.set(x, 12.2, -2);
  });
  const k = keys(u, [[0, 0], [d, 1]]);
  cam([lerp(-3, 3, k), 9, 24], [0, 7.5, -3], 40, 0, t);
};
S.s09_bernard = (u, d, t) => {
  day();
  place(bernard, 7, 0, 0, -0.15);
  const tk = talk('NARR', t);
  const L = linesOf('s09_bernard'), sc = sceneOf('s09_bernard');
  const second = u > L[1].start - sc.start;
  bernard.set({ armR: [second ? -1.3 : -0.9, second ? -0.6 : -0.2], armL: [-0.2, 0.15], head: [0, -0.1, second ? 0.1 : 0], face: second ? 'smile' : 'smile', big: second, brows: second ? 'smug' : 'neutral', talk: tk, blink: blink(t) });
  cam([6.2, 7.4, 8.8], [7, 7.0, 0], 34 + punch(u, 6), 0, t);
};
S.s10_depart = (u, d, t) => {
  day();
  foulePlaza(t, { manne: i => i === 2 || i === 5 });
  duo(t);
  place(maire, -6.5, 0, -2, 0.5);
  const tk = talk('MAIRE', t);
  maire.set({ armR: [-1.9, -0.2], face: 'smile', brows: 'smug', talk: tk, blink: blink(t) });
  place(leo, 6.5, 0, -1.5, -0.5); leo.set({ armR: [-1.3, 0.1], face: 'smile' }); phone.hold(leo, 1, { mode: 'tuto', t });
  chien.visible = true; chien.position.set(4, 0, 6); chien.rotation.y = -1.2;
  if (u > 1.6) timer(0);
  const k = keys(u, [[0, 0], [d, 1]]);
  cam([0, lerp(12, 9, k), lerp(30, 22, k)], [0, 5, 1], 40, 0, t);
};
S.s11_chrono = (u, d, t) => {
  day();
  const L = linesOf('s11_chrono'), sc = sceneOf('s11_chrono');
  const ls = L.map(l => l.start - sc.start);
  // valeur du chrono à chaque réplique
  const marks = [[0, 28], [ls[0], 30], [ls[1], 60], [ls[2], 61], [ls[3], 120], [ls[4], 121], [ls[5], 122], [ls[6], 170], [d, 172]];
  let sec = 0;
  for (let i = 0; i < marks.length - 1; i++) if (u >= marks[i][0]) sec = marks[i][1] + Math.min(u - marks[i][0], marks[i + 1][0] - marks[i][0]);
  sec = Math.min(sec, marks[marks.length - 1][1]);
  timer(sec, sec >= 150 ? 'red' : '');
  foulePlaza(t, { manne: i => i === 2 || i === 5 });
  duo(t, { tremble: sec > 150 ? 1 : 0 });
  place(leo, 6.5, 0, -1.5, -0.5); leo.set({ armR: [-1.3, 0.1], face: 'smile' }); phone.hold(leo, 1, { mode: 'tuto', t });
  const fly = u >= ls[2] - 0.1 && u < ls[3];
  const pig = u >= ls[4] - 0.1;
  if (fly) {
    // la mouche tourne autour du nez de Bernard : il louche
    mouche.visible = true;
    const a = t * 9;
    mouche.position.set(-1.3 + Math.cos(a) * 0.9, 7.2 + Math.sin(a * 1.3) * 0.4, 2 + 1.4 + Math.sin(a) * 0.4);
    bernard.eyes.forEach((e, i) => (e.position.x = (i ? 1 : -1) * 0.2));
    cam([-1.3, 7.1, 9], [-1.3, 6.8, 2], 32, 0, t);
  } else if (pig) {
    pigeon.visible = true; bernard.head.add(pigeon); pigeon.scale.setScalar(0.8);
    const land = clamp((u - ls[4] + 0.1) / 0.4);
    pigeon.position.set(0, 2.1 + (1 - land) * 4, (1 - land) * 2); pigeon.rotation.set(0, Math.sin(t * 2) * 0.5, 0);
    pigeon.userData['w-1'].rotation.z = land < 1 ? Math.sin(t * 40) : 0; pigeon.userData.w1.rotation.z = land < 1 ? -Math.sin(t * 40) : 0;
    if (u < ls[6]) cam([-1.3, 8.4, 12], [-1.3, 7.6, 2], 34, 0, t);
    else cam([0.2, 7, 21], [0.2, 4.8, 2], 38, 0, t);
  } else {
    const k = (u % 3) / 3;
    cam([lerp(-1, 1, k), 7, 22 - (u < ls[1] ? 0 : 2)], [0.2, 4.8, 2], 38, 0, t);
  }
};
S.s12_telephone = (u, d, t) => {
  day();
  const L = linesOf('s12_telephone'), sc = sceneOf('s12_telephone');
  const t2 = L[1].start - sc.start;
  timer(172 + Math.min(u, 2) * 0.5, 'red');
  if (u < t2 + 0.8) {
    const mode = u < 2.2 ? 'tuto' : 'banane';
    phone.closeup({ mode, t: u, glitch: u > 2.1 && u < 2.5 }, 3.4, -0.15, 0xf3cba6);
    phone.hero.rotation.z = Math.sin(u * 1.5) * 0.04;
    place(leo, 0, 0, -2, 0); leo.set({ face: 'smile' });
    cam([0, 7, 6], [0, 7, -2], 40, u > 2.1 && u < 2.5 ? 0.04 : 0, t);
    if (mode === 'banane') dom.fx.innerHTML = `<div class="big" style="top:150px;color:#ffe14a;transform:scale(${backOut((u - 2.2) / 0.3)}) rotate(-4deg)">BISOU BANANE ?!</div>`;
  } else {
    // la foule commence à se dandiner
    foulePlaza(t, { danse: true, manne: i => i === 2 || i === 5 });
    foule.forEach((f, i) => { if (i === 2 || i === 5) f.set({ face: 'flat' }); });
    duo(t, { tremble: 1 });
    cam([0, 9, 24], [0, 5, 0], 40, 0, t);
  }
};
S.s13_danse = (u, d, t) => {
  day();
  timer(175 + u * 0.4, 'red');
  // boulanger puis maire craquent -> POUF
  const tb = 1.1, tm = 2.45;
  if (u < tm - 0.15) {
    place(boulanger, 0, 0, 0, 0);
    if (u < tb) danse(boulanger, t, 0, 1.3); else { mannequin(boulanger, true); boulanger.set({ armL: [-2.4, 0.5], armR: [-0.6, 0.6], legs: [0.3, -0.3], face: 'flat' }); }
    poof(poofs[0], 0, 0, 0, (u - tb + 0.05) / 0.8);
    dom.fx.innerHTML = boomTxt('POUF', u - tb, 300, -6);
    cam([0, 7.5, 18], [0, 5.2, 0], 38, u > tb && u < tb + 0.2 ? 0.12 : 0, t);
  } else {
    place(maire, 0, 0, 0, 0);
    if (u < tm) danse(maire, t, 1, 1.3); else { mannequin(maire, true); maire.set({ armL: [-2.6, 0.4], armR: [-0.8, 0.8], legs: [-0.3, 0.3], face: 'flat' }); }
    poof(poofs[1], 0, 0, 0, (u - tm + 0.05) / 0.8);
    dom.fx.innerHTML = boomTxt('POUF', u - tm, 300, 6);
    cam([1, 7, 17], [0, 5.2, 0], 38, u > tm && u < tm + 0.2 ? 0.12 : 0, t);
  }
};
S.s14_genoux = (u, d, t) => {
  const L = linesOf('s14_genoux'), sc = sceneOf('s14_genoux');
  const t2 = L[1].start - sc.start;
  if (u < t2 - 0.1) {
    day();
    timer(176.5 + u * 0.3, 'red');
    foulePlaza(t, { danse: true, manne: i => i === 2 || i === 5 });
    const kn = keys(u, [[0, 0], [t2, -0.35]]);
    duo(t, { tremble: 1, knees: kn });
    bernard.set({ armR: [-0.25, 0.55], legs: [kn, kn], lean: [-kn * 0.5, Math.sin(t * 40) * 0.02], bob: kn * 0.4, face: 'flat', brows: 'worried', blink: false });
    dom.fx.innerHTML = `<div class="drop" style="left:250px;top:${330 + (u * 60) % 60}px">💦</div><div class="drop" style="left:430px;top:${350 + (u * 50) % 50}px">💦</div>`;
    cam([0, 5.5, 19], [0.2, 4.2, 2], 38, 0.02, t);
  } else {
    // flash-back : 30 jours attaché à une chaise (sépia)
    lights({ hemiI: 1.1, keyI: 1.6, bg: 0xe0c79c });
    renderer.domElement.style.filter = 'sepia(0.85) contrast(1.05)';
    dom.title.innerHTML = `<div class="big" style="top:130px;color:#fff;font-size:56px">ENTRAÎNEMENT : JOUR 30</div>`;
    place(bernard, 0, 0.05, 0.1, 0);
    bernard.set({ legs: [-Math.PI / 2, -Math.PI / 2], armL: [0, 0.05], armR: [0, 0.05], face: 'flat', brows: 'angry', blink: false });
    sets.cordes.forEach(c => (c.visible = true));
    const k = keys(u - t2, [[0, 0], [d - t2, 1]]);
    cam([0, 6.5, lerp(14, 11, k)], [0, 5.5, 0], 38, 0, t);
  }
};
S.s15_leo = (u, d, t) => {
  day();
  timer(178.5 + u * 0.3, 'red');
  const tp = 2.25;
  place(leo, 0, 0, 0, 0);
  if (u < tp) {
    danse(leo, t, 0, 1.4);
    leo.set({ ...{}, armL: [-2.5 + Math.sin(t * 9) * 0.4, 0.4], armR: [-1.3, 0.1], legs: [Math.sin(t * 9) * 0.5, -Math.sin(t * 9) * 0.5], head: [0, Math.sin(t * 9) * 0.4, 0], face: 'open', brows: 'worried', talk: talk('LEO', t), bob: Math.abs(Math.sin(t * 9)) * 0.5 });
    phone.hold(leo, 1, { mode: 'banane', t });
  } else {
    mannequin(leo, true); leo.set({ armL: [-2.4, 0.4], armR: [-1.3, 0.1], legs: [0.4, -0.4], face: 'flat' });
    phone.hold(leo, 1, { mode: 'banane', t });
  }
  poof(poofs[0], 0, 0, 0, (u - tp + 0.05) / 0.8);
  dom.fx.innerHTML = boomTxt('POUF', u - tp, 300, -6);
  cam([0.5, 7, 17], [0, 5.3, 0], 38, u > tp && u < tp + 0.2 ? 0.12 : 0, t);
};
S.s16_fin = (u, d, t) => {
  day();
  const L = linesOf('s16_fin'), sc = sceneOf('s16_fin');
  const tM = L[1].start - sc.start, tB = L[2].start - sc.start;
  timer(180, 'green');
  foulePlaza(t, { manne: () => true });
  foule.forEach(f => f.set({ armL: [-2.2, 0.5], armR: [-0.5, 0.6], legs: [0.3, -0.3], face: 'flat' }));
  place(maire, -6.5, 0, -1, 0.4); mannequin(maire, true); maire.set({ armL: [-2.6, 0.4], armR: [-0.8, 0.8], face: 'flat' });
  place(bernard, -1.3, 0, 2, 0.2); place(mamie, 1.7, 0, 2, -0.1);
  const libre = u > 1.0;
  mannequin(mamie, !libre);
  deamb.visible = true; deamb.position.set(1.9, 0, 4.2); deamb.rotation.y = -0.35;
  deamb.traverse(m => m.isMesh && (m.material = libre ? plastic(0xb9bec6, { metalness: 0.6 }) : MANNE));
  bernard.set({ armR: [-0.25, 0.55], face: u > tB ? 'smile' : 'smile', big: u > 0.3, brows: 'up', talk: talk('NARR', t), blink: blink(t) });
  mamie.set({ armL: [-0.25, 0.5], armR: [-0.6, 0.1], head: [0, -0.35, 0], face: libre ? 'smile' : 'flat', brows: u > tM ? 'worried' : 'up', talk: talk('MAMIE', t), blink: blink(t, 1) });
  if (u > 0.9 && u < 2.2) dom.fx.innerHTML = ['✨', '⭐', '✨', '⭐'].map((e, i) => `<div class="drop" style="left:${400 + Math.cos(i * 1.6 + u * 4) * 110}px;top:${420 + Math.sin(i * 1.6 + u * 4) * 70}px">${e}</div>`).join('');
  if (u < tM - 0.2) cam([0, 7.5, 21], [0.2, 4.8, 2], 38 + punch(u, 6), 0, t);
  else if (u < tB - 0.1) cam([1.2, 7.4, 12.5], [1.4, 6.6, 2], 34, 0, t);
  else cam([-1.2, 7.4, 13], [-1.2, 6.4, 2], 34 + punch(u - tB, 6), 0, t);
};
S.s17_312 = (u, d, t) => {
  day();
  const repasse = u > 3.6;
  // foule de mannequins
  manns.forEach((f, i) => {
    const row = Math.floor(i / 6), col = i % 6;
    place(f, -15 + col * 6 + (row % 2) * 3, 0, -2 - row * 5, ((i * 37) % 10 - 5) * 0.08);
    f.set(ANIMS.fige[i % 4]); f.set({ ...ANIMS.fige[i % 4], face: 'flat' });
  });
  foulePlaza(t, { manne: () => true });
  foule.forEach((f, i) => f.set({ ...ANIMS.fige[(i + 1) % 4], face: 'flat' }));
  place(bernard, -1.3, 0, 8, 0.2); place(mamie, 1.7, 0, 8, -0.2);
  mamie.set({ armL: [-0.25, 0.5], face: repasse ? 'o' : 'smile', brows: repasse ? 'worried' : 'up', blink: !repasse && blink(t) });
  bernard.set({ armR: [-0.25, 0.55], face: repasse ? 'o' : 'flat', brows: repasse ? 'worried' : 'neutral', talk: talk('NARR', t), head: [0, repasse ? 0.35 : 0, 0] });
  const k = keys(u, [[0, 0], [3.4, 1]]);
  if (u > 0.3) dom.title.innerHTML = `<div class="big" style="top:150px;transform:scale(${backOut((u - 0.3) / 0.3)}) rotate(-3deg)">MANNEQUINS : 312</div>`;
  if (repasse) {
    dom.title.innerHTML = `<div class="big" style="top:150px;color:#ff3b3b;transform:scale(${backOut((u - 3.6) / 0.3)})">LA MUSIQUE REPASSE…</div>`;
    sets.cones.forEach(c => c.scale.setScalar(1 + Math.max(0, Math.sin(t * 16)) * 0.08));
    cam([0, 8, 25], [0.2, 5.2, 8], 36 + punch(u - 3.6, 8), 0.03, t);
  } else cam([0, lerp(30, 14, k), lerp(40, 28, k)], [0, 3, -4], 42, 0, t);
  const fade = clamp((u - (d - 0.6)) / 0.5);
  dom.flash.style.background = '#000'; dom.flash.style.opacity = fade;
};

run(S, {
  reset: (t) => {
    renderer.domElement.style.filter = '';
    dom.flash.style.background = '#fff';
    dom.hook.textContent = '';
    allFig.concat(manns).forEach(f => { mannequin(f, false); f.eyes.forEach((e, i) => (e.position.x = (i ? 1 : -1) * 0.34)); });
    PROPS.forEach(p => { p.visible = false; scene.add(p); p.scale.setScalar(1); p.rotation.set(0, 0, 0); });
    deamb.traverse(m => m.isMesh && (m.material = plastic(0xb9bec6, { metalness: 0.6 })));
    chien.userData.legs.forEach(l => l.rotation.set(0, 0, 0));
    sets.cordes.forEach(c => (c.visible = false));
    sets.cones.forEach(c => c.scale.setScalar(1 + Math.max(0, Math.sin(t * 16.5)) * 0.04));
    phone.reset(); phone.hero.rotation.set(0, 0, 0);
    const sc = TL.scenes.find(s => t >= s.start && t < s.start + s.dur) || TL.scenes[TL.scenes.length - 1];
    const SET = { s06_mamie: 'vitrine', s08_essais: 'vitrine' };
    let name = SET[sc.id] || 'place';
    if (sc.id === 's14_genoux' && t - sc.start > linesOf('s14_genoux')[1].start - sc.start - 0.1) name = 'flashback';
    for (const k of ['place', 'vitrine', 'flashback']) sets[k].visible = k === name;
  },
});
