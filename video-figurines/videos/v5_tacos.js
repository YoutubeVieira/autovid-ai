// Vidéo v5 « Peut-on devenir gros dans un jeu ?? » – parodie originale en figurines
// Un streamer (médaillon facecam) fait manger des tacos à sa perso dans un jeu fictif en monde ouvert.
import {
  THREE, TL, W, H, clamp, lerp, ease, easeOut, backOut, keys, plastic, matte, glow, mesh, rbox, canvasTex, rr, wrap,
  sets, newSet, room, floorTex, windowNight, lamp, figure, makeFigure, place, SIT, cam, lights, talk, blink, punch,
  dom, capOpts, WHO, sceneOf, linesOf, run, scene, camera, renderer, makePhoneKit, showSet,
} from '../engine.js';

// ------------------------------------------------------------------ habillage (DOM)
capOpts.words = 4;
WHO.STREAMER = ['STREAMER', '#7b5cff'];
WHO.VENDEUSE = ['VENDEUSE', '#d8312f'];
const css = document.createElement('style');
css.textContent = `
#cap{top:860px;font-size:54px} #who{top:812px}
#v5ui{position:absolute;inset:0;pointer-events:none;font-family:Baloo,"Noto Color Emoji",sans-serif}
#v5title{position:absolute;left:50%;top:44px;transform:translateX(-50%);width:600px;text-align:center;background:#e8343a;color:#fff;
  font-weight:800;font-size:46px;line-height:1.02;padding:14px 10px 8px;border-radius:22px;box-shadow:0 8px 0 #9e1a1f,0 14px 30px rgba(0,0,0,.35)}
#v5legend{position:absolute;left:50%;top:1150px;transform:translateX(-50%);white-space:nowrap;background:#e8343a;color:#fff;
  font-weight:800;font-size:38px;padding:8px 26px 2px;border-radius:18px;box-shadow:0 6px 0 #9e1a1f}
#v5cam{position:absolute;border:6px solid #fff;border-radius:26px;box-shadow:0 10px 30px rgba(0,0,0,.45)}
#v5cam b{position:absolute;left:10px;top:8px;background:#e8343a;color:#fff;font-size:20px;font-weight:800;padding:2px 10px 0;border-radius:8px}
#v5count{position:absolute;right:26px;top:210px;background:#fff;color:#222;font-weight:800;font-size:40px;padding:6px 20px 0;border-radius:24px;
  box-shadow:0 6px 0 #c9c9c9}
.toast{position:absolute;right:24px;top:300px;width:400px;background:rgba(20,20,28,.88);color:#fff;border-left:10px solid #ffb02e;border-radius:16px;
  padding:14px 18px 8px;font-weight:800;font-size:30px;line-height:1.05;box-shadow:0 10px 30px rgba(0,0,0,.4)}
.toast small{display:block;font-size:22px;color:#ffd08a;font-weight:700;margin-top:4px}
.zz{position:absolute;font-weight:800;color:#fff;-webkit-text-stroke:6px #1c1240;paint-order:stroke fill}
.stat{position:absolute;left:50%;top:330px;transform:translateX(-50%);width:520px;background:rgba(255,255,255,.95);border-radius:26px;padding:20px 26px 14px;
  font-weight:800;color:#222;font-size:32px;box-shadow:0 12px 30px rgba(0,0,0,.35)}
.lab{position:absolute;font-weight:800;font-size:40px;color:#fff;padding:4px 18px 0;border-radius:14px}
#v5dark{position:absolute;inset:0;background:#0b0820;opacity:0}
`;
document.head.appendChild(css);
const ui = document.createElement('div'); ui.id = 'v5ui';
ui.innerHTML = `<div id="v5dark"></div><div id="v5fx"></div><div id="v5cam"><b>● LIVE</b></div><div id="v5count"></div>
<div id="v5title">Peut-on devenir gros<br>dans un jeu ??</div><div id="v5legend">Elle devient énorme 😭😭</div>`;
document.getElementById('stage').appendChild(ui);
const U = id => document.getElementById(id);

// ------------------------------------------------------------------ personnages
const perso = figure({ skin: 0xd9a27a, shirt: 0xff7a3d, pants: 0x4a78b8, hair: 0x2a1810, style: 'long', cheeks: true, shoes: 0xffffff });
const avant = figure({ skin: 0xd9a27a, shirt: 0xff7a3d, pants: 0x4a78b8, hair: 0x2a1810, style: 'long', cheeks: true, shoes: 0xffffff });
const vendeuse = figure({ skin: 0xf2c6a0, shirt: 0xd8312f, pants: 0x222222, hair: 0xe9c46a, style: 'bun', cheeks: true, shoes: 0x111111 });
{ // casquette de la vendeuse
  const capG = new THREE.Group(); capG.position.set(0, 2.05, 0); vendeuse.head.add(capG);
  const c = mesh(new THREE.SphereGeometry(1.15, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2.2), plastic(0xd8312f), 0, 0, 0, capG); c.scale.y = 0.7;
  mesh(rbox(1.5, 0.12, 1.0, 0.05), plastic(0xd8312f), 0, 0.05, 1.2, capG);
  mesh(rbox(1.3, 0.6, 0.08, 0.04), plastic(0xffd166), 0, 1.0, 0.0, vendeuse.body).position.set(0, 5.0, 0.62);
}
// ventre + double menton, pilotés par l'embonpoint
function addFat(f) {
  f.belly = mesh(new THREE.SphereGeometry(1.15, 28, 18), plastic(f.o.shirt), 0, 4.1, 0.25, f.body);
  f.belly2 = mesh(new THREE.SphereGeometry(1.0, 24, 16), plastic(f.o.skin), 0, 3.55, 0.55, f.body); // bourrelet sous le haut court
  f.chin = mesh(new THREE.SphereGeometry(0.62, 22, 14), plastic(f.o.skin), 0, 0.32, 0.38, f.head);
  f.thighs = [-1, 1].map(s => mesh(rbox(1.15, 1.6, 1.3, 0.4), plastic(f.o.pants), 0, -0.6, 0, f.legs[s < 0 ? 0 : 1]));
}
addFat(perso); addFat(avant);
function setFat(f, k) {
  k = clamp(k, 0, 1.2);
  const sx = 1 + 0.55 * k, sz = 1 + 0.75 * k;
  f.body.scale.set(sx, 1, sz);
  f.head.scale.set((1 + 0.12 * k) / sx, 1, (1 + 0.12 * k) / sz);
  f.belly.visible = k > 0.03; f.belly.scale.set(0.6 + 0.5 * k, 0.6 + 0.4 * k, 0.3 + 0.75 * k);
  f.belly2.visible = k > 0.25; f.belly2.scale.set(0.8 + 0.3 * k, 0.45 + 0.2 * k, 0.4 + 0.5 * k);
  f.chin.visible = k > 0.55; f.chin.scale.set(1 + 0.2 * k, 0.55 + 0.25 * k, 0.6 + 0.3 * k);
  f.thighs.forEach(m => { m.visible = k > 0.1; m.scale.set(0.9 + 0.25 * k, 1, 0.9 + 0.25 * k); });
}

// ------------------------------------------------------------------ taco
function makeTaco(spicy = false) {
  const g = new THREE.Group();
  const shell = new THREE.CylinderGeometry(0.85, 0.85, 0.5, 22, 1, false, 0, Math.PI);
  shell.rotateX(Math.PI / 2); shell.rotateZ(-Math.PI / 2);
  mesh(shell, plastic(spicy ? 0xe8682a : 0xf2c14e), 0, 0, 0, g);
  mesh(rbox(1.5, 0.22, 0.42, 0.1), plastic(0x5fbf3f), 0, 0.02, 0, g);
  [-0.5, 0, 0.5].forEach((x, i) => mesh(new THREE.SphereGeometry(0.13, 8, 6), plastic(i === 1 ? 0xffe9a8 : 0xd8312f), x, 0.16, 0.05, g));
  if (spicy) [-0.35, 0.35].forEach(x => { const p = mesh(new THREE.CapsuleGeometry(0.08, 0.35, 4, 8), plastic(0xc1121f), x, 0.25, 0, g); p.rotation.z = 1.3; });
  return g;
}
const handTaco = makeTaco(); scene.add(handTaco);

// ------------------------------------------------------------------ décors
// --- rue ensoleillée devant le Taco Boum
const rue = newSet('rue');
{
  const sol = mesh(new THREE.PlaneGeometry(400, 200), matte(0x5b5e66), 0, 0, 0, rue); sol.rotation.x = -Math.PI / 2;
  for (let x = -120; x < 120; x += 6) mesh(rbox(3, 0.05, 0.35, 0.02), matte(0xf2f2f2), x, 0.03, 7, rue);
  mesh(rbox(400, 0.4, 9, 0.1), matte(0xd9d4c7), 0, 0.2, -4.5, rue);
  mesh(rbox(400, 0.5, 0.6, 0.1), matte(0xbdb6a6), 0, 0.25, 0, rue);
  // façade
  mesh(rbox(22, 11, 4, 0.3), plastic(0xfff1d6), 0, 5.5, -14, rue);
  mesh(rbox(23.5, 1.6, 4.8, 0.4), plastic(0xe8343a), 0, 11.3, -14, rue);
  const sign = canvasTex(1024, 256, (g, w, h) => {
    g.fillStyle = '#e8343a'; rr(g, 6, 6, w - 12, h - 12, 60); g.fill();
    g.strokeStyle = '#ffd166'; g.lineWidth = 14; rr(g, 20, 20, w - 40, h - 40, 50); g.stroke();
    g.fillStyle = '#ffd166'; g.font = '800 150px Baloo'; g.textAlign = 'center'; g.fillText('TACO BOUM', w / 2 - 60, 185);
    g.font = '130px "Noto Color Emoji"'; g.fillText('🌮', w - 120, 180);
  });
  const sm = new THREE.Mesh(new THREE.PlaneGeometry(15, 3.75), new THREE.MeshBasicMaterial({ map: sign, toneMapped: false }));
  sm.position.set(0, 14.4, -13.5); rue.add(sm);
  [-1, 1].forEach(s => mesh(rbox(0.3, 2.5, 0.3, 0.1), plastic(0x333333), s * 5, 12.3, -13.6, rue));
  const door = new THREE.Mesh(new THREE.PlaneGeometry(4, 7), new THREE.MeshStandardMaterial({ color: 0x2b4a6b, roughness: 0.1, metalness: 0.3 }));
  door.position.set(0, 3.5, -11.95); rue.add(door);
  [-6.8, 6.8].forEach(x => { const w = new THREE.Mesh(new THREE.PlaneGeometry(6, 4.6), glow(0xffd9a0)); w.position.set(x, 5, -11.95); rue.add(w);
    mesh(rbox(6.6, 0.5, 0.6, 0.1), plastic(0xe8343a), x, 7.6, -11.8, rue); });
  // palmiers
  const palm = (x, z, h = 13) => {
    for (let i = 0; i < 6; i++) mesh(new THREE.CylinderGeometry(0.55 - i * 0.04, 0.6 - i * 0.04, h / 6, 12), plastic(i % 2 ? 0x9c6b3f : 0x8a5c33), x + Math.sin(i * 0.4) * 0.3, h / 12 + i * h / 6, z, rue);
    for (let i = 0; i < 7; i++) {
      const leaf = mesh(new THREE.ConeGeometry(0.9, 6, 6), plastic(0x3fa34d), 0, 0, 0, rue);
      leaf.position.set(x + Math.cos(i * 0.9) * 2.4, h + 0.3, z + Math.sin(i * 0.9) * 2.4);
      leaf.rotation.set(Math.sin(i * 0.9) * 1.25, 0, -Math.cos(i * 0.9) * 1.25);
    }
  };
  [-15, 15, -32, 32, -50, 50, 70, -70].forEach(x => palm(x, -7));
  // voiture rouge
  const car = new THREE.Group(); car.position.set(-9, 0, 3.2); rue.add(car);
  mesh(rbox(9, 1.8, 4, 0.7), plastic(0xd62828, { clearcoat: 1 }), 0, 1.6, 0, car);
  mesh(rbox(5, 1.6, 3.6, 0.6), plastic(0xd62828, { clearcoat: 1 }), -0.5, 3.2, 0, car);
  mesh(rbox(5.1, 1.1, 3.7, 0.4), plastic(0x1b2735, { roughness: 0.1 }), -0.5, 3.3, 0, car);
  [[-3, 2], [3, 2], [-3, -2], [3, -2]].forEach(([x, z]) => { const w = mesh(new THREE.CylinderGeometry(0.9, 0.9, 0.7, 20), plastic(0x161616), x, 0.9, z, car); w.rotation.x = Math.PI / 2; });
  // immeubles + collines au loin
  for (let i = 0; i < 16; i++) mesh(rbox(10, 14 + (i * 7) % 18, 8, 0.3), plastic([0xf4a261, 0xe9c46a, 0x90be6d, 0x8ecae6, 0xf7cad0][i % 5]), -80 + i * 11, (14 + (i * 7) % 18) / 2, -40, rue);
  for (let i = 0; i < 6; i++) { const hl = mesh(new THREE.SphereGeometry(30, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), matte(0x7fb069), -120 + i * 50, -6, -100, rue); hl.scale.y = 0.6; }
}
// --- intérieur du Taco Boum
const resto = room('resto', { wall: 0xf26b3a, wall2: 0xffb35c, floor: floorTex('#f4efe6', '#e2463d', 'tiles') });
{
  mesh(rbox(16, 4.4, 2.6, 0.2), plastic(0xffd166), 0, 2.2, -5, resto);
  mesh(rbox(16, 0.6, 2.7, 0.1), plastic(0xe8343a), 0, 3.2, -4.98, resto);
  mesh(rbox(16.4, 0.35, 3.0, 0.1), plastic(0xffffff), 0, 4.55, -5, resto);
  mesh(rbox(1.8, 1.2, 1.4, 0.15), plastic(0x2d2d35), 4.2, 5.3, -5.3, resto);
  mesh(rbox(1.4, 0.5, 0.2, 0.05), glow(0x7dffb0), 4.2, 5.9, -4.8, resto);
  const menu = canvasTex(1024, 360, (g, w, h) => {
    g.fillStyle = '#1f1f26'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#ffd166'; g.font = '800 64px Baloo'; g.textAlign = 'center'; g.fillText('🌮 MENU TACO BOUM 🌮', w / 2, 80);
    g.textAlign = 'left'; g.font = '700 46px Baloo'; g.fillStyle = '#fff';
    [['Taco classique', '3 $'], ['Taco super piquant 🌶️', '4 $'], ['Menu Boum (3 tacos)', '8 $']].forEach(([a, b], i) => {
      g.fillText(a, 60, 170 + i * 70); g.textAlign = 'right'; g.fillText(b, w - 60, 170 + i * 70); g.textAlign = 'left'; });
  });
  const mm = new THREE.Mesh(new THREE.PlaneGeometry(15, 5.3), new THREE.MeshBasicMaterial({ map: menu, toneMapped: false }));
  mm.position.set(0, 12.2, -9.9); resto.add(mm);
  mesh(rbox(12, 1.6, 3, 0.2), plastic(0xc9ccd2, { metalness: 0.6, roughness: 0.3 }), 0, 8.6, -8.3, resto);
  // plateau de tacos sur le comptoir
  const tray = new THREE.Group(); tray.position.set(-3.6, 4.85, -4.6); resto.add(tray); sets.tray = tray;
  mesh(rbox(3.6, 0.2, 2.2, 0.08), plastic(0xd8312f), 0, 0, 0, tray);
  sets.trayTacos = [-1, 0, 1].map(i => { const t = makeTaco(i === 1); t.position.set(i * 1.1, 0.75, 0); t.scale.setScalar(0.65); tray.add(t); return t; });
  // lampes suspendues
  [-6, 0, 6].forEach(x => { mesh(new THREE.CylinderGeometry(0.05, 0.05, 6), matte(0x222222), x, 17, -3, resto);
    mesh(new THREE.ConeGeometry(1.2, 1.2, 20, 1, true), plastic(0xffd166, { side: THREE.DoubleSide }), x, 13.7, -3, resto);
    const b = new THREE.Mesh(new THREE.SphereGeometry(0.35, 10, 8), glow(0xfff2c4)); b.position.set(x, 13.3, -3); resto.add(b); });
  const L = new THREE.PointLight(0xffe2b0, 60, 40, 1.4); L.position.set(0, 12, 0); resto.add(L);
  // tables
  [-1, 1].forEach(s => { mesh(new THREE.CylinderGeometry(2, 2, 0.25, 24), plastic(0xffffff), s * 10, 4.4, 4, resto);
    mesh(new THREE.CylinderGeometry(0.2, 0.2, 4.4, 10), plastic(0x999999), s * 10, 2.2, 4, resto); });
  const neon = canvasTex(512, 160, (g, w, h) => { g.fillStyle = '#00000000'; g.clearRect(0, 0, w, h); g.font = '800 110px Baloo'; g.textAlign = 'center';
    g.shadowColor = '#ff4fd8'; g.shadowBlur = 30; g.fillStyle = '#ffd1f5'; g.fillText('OPEN', w / 2, 120); });
  const nm = new THREE.Mesh(new THREE.PlaneGeometry(5, 1.6), new THREE.MeshBasicMaterial({ map: neon, transparent: true, toneMapped: false })); nm.position.set(-11, 10, -9.9); resto.add(nm);
}
// --- chambre (dodo)
const ch = room('chambre', { wall: 0x6fb7b0, wall2: 0x80c4bd, floor: floorTex('#c99a6b', '#b8895c', 'planks') });
{
  mesh(rbox(6.2, 1.6, 10.5, 0.3), plastic(0xffffff), 0, 0.8, -4.6, ch);
  mesh(rbox(6.0, 1.0, 10.2, 0.4), plastic(0xf6f6f6), 0, 2.1, -4.6, ch);
  mesh(rbox(4.2, 0.9, 1.9, 0.4), plastic(0xfff3f8), 0, 3.0, -8.6, ch);
  mesh(rbox(6.6, 5.5, 0.6, 0.25), plastic(0x2b4a6b), 0, 2.75, -9.9, ch);
  sets.duvet = mesh(rbox(6.3, 0.5, 6.4, 0.3), plastic(0x8ecae6), 0, 3.55, -2.2, ch);
  mesh(rbox(2.6, 3, 2.6, 0.2), plastic(0xffffff), 5.2, 1.5, -8.2, ch);
  sets.chLamp = lamp(ch, 5.2, 3, -8.4, 0xffc98a, 20);
  const nuit = new THREE.Group(); ch.add(nuit); windowNight(nuit, -8, 10, -9.9, 7, 6, false); sets.winNuit = nuit;
  const jour = new THREE.Group(); ch.add(jour); windowNight(jour, -8, 10, -9.85, 7, 6, true); sets.winJour = jour;
}

// ------------------------------------------------------------------ téléphone « Forme & Nutrition »
const STATES = {
  mince: { sil: 'Mince', mus: 'Faible', gr: 'Faible', grk: 0.15, st: 'Normal', col: '#4caf50' },
  surplus: { sil: 'Mince', mus: 'Faible', gr: 'Faible', grk: 0.2, st: 'Surplus calorique', sub: 'Vous allez prendre du poids', col: '#ff9f1c' },
  equilibre: { sil: 'Mince', mus: 'Faible', gr: 'Faible', grk: 0.25, st: 'Équilibre calorique', sub: 'Poids stable', col: '#2ec4b6' },
  surpoids: { sil: 'SURPOIDS', mus: 'Faible', gr: 'MAX', grk: 1, st: 'Surplus calorique', sub: 'Poids pris !', col: '#e8343a' },
};
const phone0 = makePhoneKit((g, w, h, s) => {
  const S = STATES[s.state];
  g.fillStyle = '#14161f'; g.fillRect(0, 0, w, h);
  g.fillStyle = '#fff'; g.font = '700 24px Baloo'; g.textAlign = 'left'; g.fillText('14:32', 30, 46); g.textAlign = 'right'; g.fillText('▮▮▮ 64%', w - 26, 46);
  g.fillStyle = '#ff7a3d'; rr(g, 24, 80, w - 48, 92, 22); g.fill();
  g.fillStyle = '#fff'; g.font = '800 40px Baloo'; g.textAlign = 'center'; g.fillText('💪 Forme & Nutrition', w / 2, 140);
  // silhouette
  const fat = S.grk;
  g.fillStyle = '#3a3f55'; rr(g, 24, 196, w - 48, 300, 24); g.fill();
  g.fillStyle = '#ffb703';
  g.beginPath(); g.arc(w / 2, 260, 34, 0, 7); g.fill();
  rr(g, w / 2 - 40 - 50 * fat, 300, 80 + 100 * fat, 120, 30 + 20 * fat); g.fill();
  rr(g, w / 2 - 34 - 20 * fat, 410, 28 + 12 * fat, 70, 12); g.fill(); rr(g, w / 2 + 6 + 8 * fat, 410, 28 + 12 * fat, 70, 12); g.fill();
  const row = (y, a, b, k, c) => {
    g.textAlign = 'left'; g.fillStyle = '#c9cde0'; g.font = '700 30px Baloo'; g.fillText(a, 34, y);
    g.textAlign = 'right'; g.fillStyle = c || '#fff'; g.font = '800 32px Baloo'; g.fillText(b, w - 34, y);
    g.fillStyle = '#2a2e40'; rr(g, 34, y + 14, w - 68, 16, 8); g.fill();
    g.fillStyle = c || '#7b5cff'; rr(g, 34, y + 14, (w - 68) * k, 16, 8); g.fill();
  };
  row(560, 'Silhouette', S.sil, 0.2 + 0.8 * fat, fat > 0.9 ? '#e8343a' : '#7b5cff');
  row(640, 'Masse musculaire', S.mus, 0.2, '#7b5cff');
  row(720, 'Masse graisseuse', S.gr, fat, fat > 0.9 ? '#e8343a' : '#ffb703');
  g.fillStyle = S.col; rr(g, 24, 780, w - 48, 110, 24); g.fill();
  g.fillStyle = '#fff'; g.textAlign = 'center'; g.font = '800 36px Baloo'; g.fillText(S.st, w / 2, 826);
  if (S.sub) { g.font = '700 26px Baloo'; g.fillText(S.sub, w / 2, 866); }
});

// gros plan téléphone sans les mains (elles masquaient l'écran dans le cadre 9:16)
const phone = { ...phone0, hero: phone0.hero, closeup(st, d, y, sk) { phone0.closeup(st, d, y, sk); phone0.hero.children.slice(1).forEach(m => (m.visible = false)); } };

// ------------------------------------------------------------------ facecam du streamer (2e scène rendue dans un médaillon)
const fcScene = new THREE.Scene();
fcScene.background = new THREE.Color(0x24183f);
fcScene.environment = scene.environment;
fcScene.add(new THREE.HemisphereLight(0xffffff, 0x5a3d8a, 1.6));
const fcKey = new THREE.DirectionalLight(0xffe6f5, 2.0); fcKey.position.set(4, 10, 10); fcScene.add(fcKey);
const fcRim = new THREE.PointLight(0xff4fd8, 30, 20, 1.5); fcRim.position.set(-3, 9, -2); fcScene.add(fcRim);
const ring = new THREE.Mesh(new THREE.TorusGeometry(2.6, 0.16, 12, 48), glow(0xff6fe0)); ring.position.set(-2.6, 8.4, -4); fcScene.add(ring);
const shelf = new THREE.Mesh(rbox(4, 0.2, 1, 0.05), plastic(0x3b2a63)); shelf.position.set(3.2, 7.2, -4); fcScene.add(shelf);
[0xffd166, 0x06d6a0, 0xef476f].forEach((c, i) => { const m = new THREE.Mesh(rbox(0.5, 0.9 + i * 0.2, 0.5, 0.1), plastic(c)); m.position.set(2.2 + i * 0.9, 7.8 + i * 0.1, -4); fcScene.add(m); });
const streamer = makeFigure({ skin: 0xe8b98f, shirt: 0xd9dbe3, pants: 0x333333, hair: 0x1a1210, style: 'short', hoodie: true, shoes: 0x222222 });
fcScene.add(streamer.root);
{ // casque gamer + micro
  const hs = new THREE.Mesh(new THREE.TorusGeometry(1.22, 0.11, 10, 30, Math.PI), plastic(0x111111)); hs.position.set(0, 1.15, 0); streamer.head.add(hs);
  [-1, 1].forEach(s => { const e = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.35, 20), plastic(0x111111)); e.rotation.z = Math.PI / 2; e.position.set(s * 1.1, 1.1, 0); streamer.head.add(e);
    const led = new THREE.Mesh(new THREE.CircleGeometry(0.25, 16), glow(0x7b5cff)); led.position.set(s * 1.29, 1.1, 0); led.rotation.y = s * Math.PI / 2; streamer.head.add(led); });
  const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 1.2, 6), plastic(0x111111)); boom.position.set(-0.85, 0.55, 0.55); boom.rotation.set(0.9, 0, 0.6); streamer.head.add(boom);
  const mic = new THREE.Mesh(new THREE.SphereGeometry(0.14, 10, 8), plastic(0x333333)); mic.position.set(-0.45, 0.72, 0.95); streamer.head.add(mic);
}
const fcCam = new THREE.PerspectiveCamera(30, 1, 0.1, 100);
let fcRect = { x: 24, y: 200, w: 230, h: 230 };
let fcState = { mood: 'smile' };
const renderMain = renderer.render.bind(renderer);
renderer.render = (s, c) => {
  renderMain(s, c);
  if (s !== scene) return;
  const { x, y, w, h } = fcRect, b = 6;
  const vx = x + b, vy = H - (y + b) - (h - 2 * b), vw = w - 2 * b, vh = h - 2 * b;
  fcCam.aspect = vw / vh; fcCam.updateProjectionMatrix();
  renderer.setScissorTest(true); renderer.setScissor(vx, vy, vw, vh); renderer.setViewport(vx, vy, vw, vh);
  renderMain(fcScene, fcCam);
  renderer.setScissorTest(false); renderer.setViewport(0, 0, W, H); renderer.setScissor(0, 0, W, H);
};
function updateStreamer(t) {
  const tk = talk('STREAMER', t);
  const m = fcState.mood;
  streamer.set({
    armR: [-0.9 - (tk > 0.2 ? Math.sin(t * 7) * 0.3 : 0), 0.2], armL: [-0.7, 0.1],
    head: [Math.sin(t * 2.1) * 0.05 + (m === 'rire' ? -0.15 : 0), Math.sin(t * 1.3) * 0.12, Math.sin(t * 1.7) * 0.05 + (m === 'rire' ? Math.sin(t * 20) * 0.06 : 0)],
    face: m === 'choc' ? 'open' : 'smile', big: m !== 'neutre', brows: m === 'choc' ? 'up' : m === 'malin' ? 'smug' : 'neutral', talk: tk, blink: blink(t, 0.7),
  });
  streamer.root.position.set(0, m === 'rire' ? Math.abs(Math.sin(t * 10)) * 0.08 : 0, 0);
  const d = fcRect.w > 300 ? 8.2 : 9.2;
  fcCam.position.set(0, 7.3, d); fcCam.lookAt(0, 7.0, 0);
  const box = U('v5cam'); Object.assign(box.style, { left: fcRect.x + 'px', top: fcRect.y + 'px', width: (fcRect.w - 12) + 'px', height: (fcRect.h - 12) + 'px' });
}

// ------------------------------------------------------------------ chronologie des tacos
const sc = id => sceneOf(id).start;
const LN = id => linesOf(id);
const TACOS = [ // instants (absolus) où un taco est fini
  sc('s03_taco1') + 2.6, sc('s04_taco23') + 1.6, sc('s04_taco23') + 4.4, sc('s05_taco4') + 1.2,
  sc('s07_dodo') + 4.4, sc('s07_dodo') + 5.6, sc('s10_tournee') + 1.0, sc('s10_tournee') + 2.6,
];
const nbTacos = t => TACOS.filter(x => t >= x).length;
// embonpoint de la perso au fil du temps
function fatAt(t) {
  return keys(t, [[0, 0], [sc('s08_reveil'), 0], [sc('s08_reveil') + 0.5, 0.06], [sc('s09_compare'), 0.12],
    [sc('s10_tournee'), 0.18], [sc('s10_tournee') + 2.8, 0.5], [sc('s11_obese') + 0.1, 0.6], [sc('s11_obese') + 0.45, 1.0], [999, 1.0]]);
}
// bouchée : bras à la bouche pendant ~1 s avant chaque fin de taco
function biteAt(t) {
  for (const x of TACOS) if (t > x - 1.3 && t < x + 0.1) return { k: clamp((t - (x - 1.3)) / 1.3), spicy: x === TACOS[7] };
  return null;
}

// ------------------------------------------------------------------ aides de mise en scène
function toast(t) {
  const n = TL.lines.filter(l => l.who === 'NOTIF' && t >= l.start - 0.1 && t < l.start + 2.6)[0];
  if (!n) return '';
  const k = backOut((t - n.start + 0.1) / 0.3);
  const [main, sub] = n.cap.split(' — ');
  const col = /Poids|Surplus/.test(main) ? '#ff9f1c' : '#4caf50';
  return `<div class="toast" style="border-left-color:${col};transform:translateX(${(1 - k) * 460}px)">${main}${sub ? `<small>${sub}</small>` : ''}</div>`;
}
function eatShot(t, u, { camZoom = 0 } = {}) {
  showSet('resto'); lights({ hemiI: 1.2, keyI: 1.8, keyPos: [6, 26, 18] });
  place(perso, 1.7, 0, -1.0, -0.35);
  place(vendeuse, -2.0, 0, -7.2, 0.25);
  const b = biteAt(t);
  const fat = fatAt(t);
  setFat(perso, fat);
  let armR = [-0.5, 0.1], face = 'smile', tk = 0;
  if (b) {
    armR = [keys(b.k, [[0, -0.5], [0.35, -2.35], [1, -2.35]]), 0.35];
    face = b.k > 0.35 ? 'open' : 'smile';
    tk = b.k > 0.35 ? 0.3 + 0.5 * Math.abs(Math.sin(t * 16)) : 0;
    perso.arms[1].userData.hand.add(handTaco); handTaco.visible = true;
    handTaco.position.set(0, -0.55, 0.55); handTaco.rotation.set(0.4, 0, 0);
    handTaco.scale.setScalar(0.75 * (1 - 0.8 * clamp((b.k - 0.45) / 0.55)));
    handTaco.children[0].material.color.set(b.spicy ? 0xe8682a : 0xf2c14e);
  }
  perso.set({ armR, armL: [-0.2, 0.15], head: [0.02, 0.05, Math.sin(t * 2) * 0.04], face, big: true, brows: 'up', talk: tk, blink: blink(t) });
  vendeuse.set({ armL: [-0.6, 0.2], armR: [-0.6, 0.2], head: [0, 0.1 * Math.sin(t * 0.7), 0], face: 'flat', brows: 'neutral', talk: talk('VENDEUSE', t), blink: blink(t, 1.3) });
  cam([0.6, lerp(8.2, 8.0, camZoom), lerp(21, 14, camZoom)], [0.2, lerp(6.0, 6.6, camZoom), -3.5], 38 + punch(u, 4), 0, t);
}

// ------------------------------------------------------------------ scènes
const S = {};
S.s01_intro = (u, d, t) => {
  showSet('rue'); lights({ hemiI: 1.4, keyI: 2.6, keyPos: [-20, 40, 30], bg: 0x9fd8ff, exp: 1.05 });
  place(perso, 2.2, 0.4, -2.5, -0.3);
  const wave = u > 4.2 && u < 6;
  perso.set({ armR: wave ? [-2.7 + Math.sin(t * 12) * 0.3, 0.4] : [0, 0.05], armL: [0, 0.05], head: [0, -0.2, 0], face: 'smile', big: true, brows: 'up', blink: blink(t) });
  const ty = keys(u, [[0, 12.5], [1.8, 12.5], [3.6, 5.8], [d, 5.8]]);
  const cz = keys(u, [[0, 22], [d, 17]]);
  cam([1.5, 6.5, cz], [1.0, ty, -6], 40, 0, t);
};
S.s02_commande = (u, d, t) => {
  showSet('resto'); lights({ hemiI: 1.2, keyI: 1.8, keyPos: [6, 26, 18] });
  place(perso, 2.0, 0, -1.0, -0.9);
  place(vendeuse, -0.6, 0, -7.2, 0.15);
  perso.set({ armR: [-0.4, 0.1], armL: [-0.2, 0.1], head: [0, -0.2, 0], face: 'smile', blink: blink(t) });
  const tv = talk('VENDEUSE', t);
  vendeuse.set({ armR: [tv > 0 ? -1.7 : -0.6, 0.2], armL: [-0.6, 0.2], face: 'smile', big: true, talk: tv, blink: blink(t, 1) });
  sets.trayTacos.forEach(x => (x.visible = true));
  const ln = LN('s02_commande')[1];
  if (t >= ln.start) { // la vendeuse pose le taco
    vendeuse.arms[1].userData.hand.add(handTaco); handTaco.visible = true; handTaco.position.set(0, -0.55, 0.5); handTaco.rotation.set(0, 0, 0); handTaco.scale.setScalar(0.8);
  }
  cam([3.5, 8.4, 19], [0.0, 6.4, -4], 38 + punch(u, 4), 0, t);
};
S.s03_taco1 = (u, d, t) => {
  eatShot(t, u);
  const pr = LN('s03_taco1')[0];
  if (t > pr.start + 1.8 && t < pr.start + 6.2) { // sondage pronostics
    const k = backOut((t - pr.start - 1.8) / 0.35);
    U('v5fx').innerHTML += `<div class="stat" style="top:400px;transform:translateX(-50%) scale(${k})">🗳️ Pronostics : combien de tacos ?<br>
      <span style="color:#7b5cff">3 🌮 — 12 %</span><br><span style="color:#7b5cff">5 🌮 — 31 %</span><br><span style="color:#e8343a">8 🌮 — 57 % ✅</span></div>`;
  }
};
S.s04_taco23 = (u, d, t) => {
  eatShot(t, u, { camZoom: keys(u, [[0, 0], [2.2, 0.6], [4.6, 0], [d, 0.2]]) });
  const l = LN('s04_taco23')[2];
  if (t > l.start) U('v5fx').innerHTML += `<div class="lab" style="left:200px;top:420px;background:#ffb703;transform:rotate(-6deg) scale(${backOut((t - l.start) / 0.3)})">🏆 FOOD CHALLENGE</div>`;
};
S.s05_taco4 = (u, d, t) => {
  eatShot(t, u);
  const l = LN('s05_taco4')[0];
  // zoom sur la vendeuse impassible
  if (t > l.start + 0.9 && t < l.start + l.dur + 0.4) {
    cam([-1.6, 8.8, 4.5], [-2.0, 8.0, -7.2], 30, 0, t);
    U('v5fx').innerHTML += `<div class="lab" style="left:230px;top:430px;background:#1c1240">😐 même pas choquée</div>`;
  }
};
S.s06_menu = (u, d, t) => {
  eatShot(t, u);
  phone.closeup({ state: 'surplus' }, 4.6, 0.1, 0xd9a27a);
  phone.hero.rotation.z = Math.sin(u * 1.2) * 0.03;
};
S.s07_dodo = (u, d, t) => {
  const l2 = LN('s07_dodo')[1];
  if (t < l2.start) { // elle se couche
    showSet('chambre'); lights({ hemiI: 0.5, keyI: 0.5, hemiCol: 0x9fb0ff, exp: 1.1 });
    sets.winNuit.visible = true; sets.winJour.visible = false;
    place(perso, 0, 3.15, 0.2); perso.root.rotation.x = -Math.PI / 2;
    perso.set({ face: 'smile', blink: true });
    cam([10, 13, 9], [0, 3.2, -4.5], 40, 0, t);
    const zz = (u * 1.2) % 1;
    U('v5fx').innerHTML += `<div class="zz" style="left:${300 + zz * 80}px;top:${520 - zz * 140}px;font-size:${50 + zz * 40}px;opacity:${1 - zz}">Z z z</div>`;
  } else { // montage manger / dormir
    const k = Math.floor((t - l2.start) / 0.62);
    if (k % 2 === 0) {
      eatShot(t, u);
      U('v5fx').innerHTML += `<div class="lab" style="left:250px;top:430px;background:#e8343a;font-size:64px">MANGER 🌮</div>`;
    } else {
      showSet('chambre'); lights({ hemiI: 0.5, keyI: 0.5, hemiCol: 0x9fb0ff, exp: 1.1 });
      sets.winNuit.visible = true; sets.winJour.visible = false;
      place(perso, 0, 3.15, 0.2); perso.root.rotation.x = -Math.PI / 2; perso.set({ face: 'smile', blink: true });
      cam([9, 10, 3], [0, 3.6, -4.5], 36, 0, t);
      U('v5fx').innerHTML += `<div class="lab" style="left:250px;top:430px;background:#1c1240;font-size:64px">DORMIR 😴</div>`;
    }
  }
};
S.s08_reveil = (u, d, t) => {
  const [l1, l2] = LN('s08_reveil');
  setFat(perso, fatAt(t));
  showSet('chambre');
  if (t < l1.start + 1.2) {
    lights({ hemiI: 1.2, keyI: 1.8, keyPos: [-10, 20, 10] });
    sets.winNuit.visible = false; sets.winJour.visible = true;
    place(perso, 4.2, 0, 1.5, -0.4);
    perso.set({ armL: [-2.8 + Math.sin(t * 6) * 0.1, 0.3], armR: [-2.8, 0.3], head: [-0.2, 0, 0], face: 'o', brows: 'neutral', blink: blink(t) });
    cam([2.0, 7.5, 21], [3.4, 5.6, 1], 38 + punch(u, 4), 0, t);
  } else if (t < l2.start) {
    lights({ hemiI: 1.2, keyI: 1.8 });
    sets.winNuit.visible = false; sets.winJour.visible = true;
    phone.closeup({ state: 'surplus' }, 4.6, 0.1, 0xd9a27a);
    cam([2.0, 7.5, 21], [3.4, 5.6, 1], 38, 0, t);
  } else if (t < l2.start + 2.3) { // accéléré : nuits qui défilent
    const k = (t - l2.start) / 0.45;
    const nuitOn = Math.floor(k) % 2 === 0;
    lights(nuitOn ? { hemiI: 0.5, keyI: 0.5, hemiCol: 0x9fb0ff, exp: 1.1 } : { hemiI: 1.2, keyI: 1.8 });
    sets.winNuit.visible = nuitOn; sets.winJour.visible = !nuitOn;
    place(perso, 0, 3.15, 0.2); perso.root.rotation.x = -Math.PI / 2; perso.set({ face: 'smile', blink: true });
    cam([9, 10, 3], [0, 3.6, -4.5], 36, 0, t);
    const days = 1 + Math.floor(k / 2);
    U('v5fx').innerHTML += `<div class="lab" style="left:220px;top:420px;background:#1c1240;font-size:70px;transform:rotate(${(k % 1) * 360}deg)">🕐</div>
      <div class="lab" style="left:330px;top:440px;background:#7b5cff;font-size:52px">+${days * 8} h</div>`;
  } else {
    lights({ hemiI: 1.2, keyI: 1.8 });
    sets.winNuit.visible = false; sets.winJour.visible = true;
    phone.closeup({ state: 'equilibre' }, 4.6, 0.1, 0xd9a27a);
    cam([2.0, 7.5, 21], [3.4, 5.6, 1], 38, 0, t);
  }
};
S.s09_compare = (u, d, t) => {
  showSet('rue'); lights({ hemiI: 1.4, keyI: 2.6, keyPos: [-20, 40, 30], bg: 0x9fd8ff });
  const l2 = LN('s09_compare')[1];
  setFat(perso, fatAt(t));
  if (t < l2.start) { // avant / maintenant
    place(avant, -2.2, 0.4, -2.5, 0.15); setFat(avant, 0);
    place(perso, 2.2, 0.4, -2.5, -0.15);
    avant.set({ face: 'smile', blink: blink(t, 2) });
    perso.set({ face: 'smile', brows: 'up', armL: [0, 0.4], armR: [0, 0.4], blink: blink(t) });
    cam([0, 6.5, 22], [0, 5, -2.5], 38 + punch(u, 4), 0, t);
    U('v5fx').innerHTML += `<div class="lab" style="left:120px;top:960px;background:#555">AVANT</div><div class="lab" style="left:430px;top:960px;background:#e8343a">MAINTENANT</div>`;
  } else { // elle repart vers le Taco Boum
    const w = t - l2.start;
    place(perso, 2.2 - w * 0.4, 0.4, -2.5 - w * 2.2, Math.PI - 0.15);
    const s = Math.sin(t * 10);
    perso.set({ legs: [s * 0.5, -s * 0.5], armL: [-s * 0.5, 0.1], armR: [s * 0.5, 0.1], face: 'smile', blink: blink(t) });
    cam([3, 8, 18], [0, 6, -8], 40, 0, t);
  }
};
S.s10_tournee = (u, d, t) => {
  eatShot(t, u, { camZoom: keys(u, [[0, 0], [3, 0.3]]) });
  sets.trayTacos[1].visible = t < TACOS[7] - 1.3;
  const l4 = LN('s10_tournee')[3];
  if (t > l4.start - 0.2) { // facecam en grand pour l'anecdote « vraie vie »
    const k = backOut((t - l4.start + 0.2) / 0.4);
    const e = t > l4.start + l4.dur ? 1 - clamp((t - l4.start - l4.dur) / 0.3) : 1;
    const kk = k * e;
    fcRect = { x: lerp(24, 80, kk), y: lerp(200, 300, kk), w: lerp(230, 560, kk), h: lerp(230, 560, kk) };
    fcState.mood = 'malin';
    if (kk > 0.5) U('v5fx').innerHTML += `<div class="lab" style="left:175px;top:880px;background:#06d6a0;font-size:44px">🏃 10 km dans la vraie vie</div>`;
  }
  if (t > TACOS[7] && t < TACOS[7] + 1.6) U('v5fx').innerHTML += `<div class="lab" style="left:170px;top:440px;background:#06d6a0;transform:scale(${backOut((t - TACOS[7]) / 0.3)})">8 TACOS ✅ pronostic validé</div>`;
};
S.s11_obese = (u, d, t) => {
  const [n, l1, l2] = LN('s11_obese');
  fcState.mood = 'rire';
  if (t < l1.start + 0.4) {
    eatShot(t, u);
    const k = backOut((t - n.start) / 0.4);
    perso.root.scale.set(1 + 0.08 * Math.sin(k * 6) * (1 - k), 1, 1);
  } else if (t < l2.start) {
    eatShot(t, u);
    phone.closeup({ state: 'surpoids' }, 4.6, 0.1, 0xd9a27a);
    U('v5fx').innerHTML += `<div class="lab" style="left:200px;top:390px;background:#e8343a;font-size:56px;transform:rotate(-5deg) scale(${backOut((t - l1.start - 0.4) / 0.3)})">⚠️ SURPOIDS</div>`;
  } else { // gros plan double menton
    eatShot(t, u);
    cam([1.4, 8.4, 12.5], [1.4, 6.8, -1.0], 32, 0, t);
    perso.set({ head: [-0.3, -0.1, 0], face: 'smile', big: true, armL: [-0.2, 0.15], armR: [-0.5, 0.1], blink: blink(t) });
    if (t > l2.start + 1.6) U('v5fx').innerHTML += `<div class="lab" style="left:360px;top:690px;background:#ff006e;font-size:40px">← double menton 😂</div>`;
  }
};
S.s12_course = (u, d, t) => {
  showSet('rue'); lights({ hemiI: 1.4, keyI: 2.6, keyPos: [-20, 40, 30], bg: 0x9fd8ff });
  setFat(perso, 1);
  fcState.mood = 'choc';
  const [l1, l2] = LN('s12_course');
  const run = clamp((t - l1.start - 1.2) / 0.4);
  const x = keys(u, [[0, -6], [1.4, -6], [d, 60]]);
  place(perso, x, 0, 3.5, Math.PI / 2);
  const s = Math.sin(t * (run > 0 ? 22 : 4));
  perso.set({ legs: [s * 0.9 * run, -s * 0.9 * run], armL: [-s * 0.9 * run, 0.1], armR: [s * 0.9 * run, 0.1], lean: [0.15 * run, 0], face: run > 0 ? 'open' : 'smile', big: true, blink: blink(t) });
  perso.root.position.y = Math.abs(s) * 0.4 * run;
  cam([x + 2, 6.5, 27], [x + 1, 5, 2], 38, 0.02 * run, t);
  if (run > 0) U('v5fx').innerHTML += [0, 1, 2, 3, 4].map(i => `<div style="position:absolute;left:${(i * 173 + t * 1900) % 900 - 150}px;top:${600 + i * 70}px;width:140px;height:8px;border-radius:4px;background:rgba(255,255,255,.8)"></div>`).join('')
    + (t > l2.start + 0.3 ? `<div class="lab" style="left:170px;top:430px;background:#06d6a0;font-size:52px;transform:scale(${backOut((t - l2.start - 0.3) / 0.3)})">💨 TOUJOURS AUSSI RAPIDE</div>` : '');
  if (u > d - 1.6) {
    const k = backOut((u - d + 1.6) / 0.4);
    U('v5fx').innerHTML += `<div class="stat" style="top:420px;text-align:center;font-size:44px;transform:translateX(-50%) scale(${k})">Partie 2 :<br>peut-on devenir <span style="color:#e8343a">TRÈS musclé</span> ? 💪<br><small style="font-size:28px;color:#7b5cff">Abonne-toi 🔔</small></div>`;
  }
};

// ------------------------------------------------------------------ boucle
run(S, {
  reset: (t) => {
    U('v5fx').innerHTML = '';
    perso.body.scale.set(1, 1, 1); perso.head.scale.set(1, 1, 1);
    setFat(perso, 0); setFat(avant, 0);
    perso.root.scale.set(1, 1, 1);
    handTaco.visible = false; phone.reset();
    sets.trayTacos.forEach(x => (x.visible = true));
    fcRect = { x: 24, y: 200, w: 230, h: 230 };
    const sid = (TL.scenes.find(s => t >= s.start && t < s.start + s.dur) || {}).id;
    fcState.mood = { s05_taco4: 'choc', s08_reveil: 'neutre', s09_compare: 'malin' }[sid] || 'smile';
    updateStreamer(t);
    const n = nbTacos(t);
    U('v5count').innerHTML = `🌮 × ${n}`;
    U('v5count').style.opacity = n > 0 ? 1 : 0;
    U('v5fx').innerHTML = toast(t);
  },
});
// la facecam doit suivre l'état fixé par la scène : on remet à jour après la scène (avant le rendu)
const renderAt0 = window.renderAt;
window.renderAt = (t) => {
  const orig = renderer.render;
  renderer.render = (s, c) => { updateStreamer(t); orig(s, c); };
  renderAt0(t);
  renderer.render = orig;
};
