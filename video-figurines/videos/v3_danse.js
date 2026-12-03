// Vidéo v3 « Dans ma ville, tout le monde danse » – Bernard cherche quelqu'un qui ne danse pas.
// Personnages fictifs, chanson inventée (« Papadou »), musique générée.
import {
  THREE, TL, clamp, lerp, keys, backOut, easeOut, plastic, matte, glow, mesh, rbox, canvasTex, sets, newSet, room,
  floorTex, windowNight, lamp, figure, place, SIT, cam, lights, talk, blink, punch, dom, WHO, sceneOf, linesOf, run,
  scene, camera, showSet, rnd,
} from '../engine.js';

// ------------------------------------------------------------------ style
const st = document.createElement('style');
st.textContent = `
#title,#fx{top:0;height:1280px}
#hook{top:110px;font-size:58px} #hook b{color:#ffe14a}
#title .tag{position:absolute;left:50%;transform:translateX(-50%);padding:8px 26px 2px;border:5px solid #111;border-radius:16px;
  background:#ffe14a;color:#111;font:800 44px/1 Baloo,sans-serif;white-space:nowrap;box-shadow:0 8px 0 #111}
#title .tag small{display:block;font-size:26px;letter-spacing:3px}
#title .live{position:absolute;left:28px;top:200px;padding:6px 16px 0;border-radius:10px;background:#e0263b;color:#fff;font:800 28px Baloo,sans-serif}
#title .live i{font-style:normal;color:#ffd0d6;margin-left:10px}
#title .quote{position:absolute;left:0;right:0;top:185px;text-align:center;font:800 40px Baloo,sans-serif;color:#fff;-webkit-text-stroke:6px #111;paint-order:stroke fill}
#fx .note{position:absolute;font:800 54px "DejaVu Sans",sans-serif;-webkit-text-stroke:3px #111;paint-order:stroke fill}
#big.hit{top:430px;left:0;right:0;text-align:center;font-size:160px;color:#fff;-webkit-text-stroke:14px #111;paint-order:stroke fill;
  text-shadow:0 12px 0 #111}
`;
document.head.appendChild(st);
WHO.BERNARD = ['BERNARD', '#c62828'];
WHO.FOOT = ['LE FOOTBALLEUR', '#1e3a8a'];
WHO.BANQUIER = ['LE BANQUIER', '#1c2340'];
WHO.CANDIDATE = ['LA CANDIDATE', '#7b5cff'];
WHO.RAPPEUR = ['LE RAPPEUR', '#111111'];

const L = id => linesOf(id);          // répliques d'une scène (temps absolus)
const BEAT = 124 / 60;                 // temps par seconde de la musique « dance »

// ------------------------------------------------------------------ personnages
const bernard = figure({ skin: 0xf2c9a0, shirt: 0xffffff, pants: 0x55585f, hair: 0x5a3820, style: 'short', tie: 0xd32f2f, glasses: true, shoes: 0x2b1a10 });
if (bernard.mustache) bernard.mustache.visible = false;
const foot = figure({ skin: 0x8a5a3c, shirt: 0x1e3a8a, pants: 0x1e3a8a, hair: 0x111111, style: 'short', shoes: 0xffffff });
if (foot.mustache) foot.mustache.visible = false;
const banquier = figure({ skin: 0xf0c8a4, shirt: 0x1c2340, pants: 0x1c2340, hair: 0x6b4a2e, style: 'short', tie: 0x2a6fdb, shoes: 0x111111 });
if (banquier.mustache) banquier.mustache.visible = false;
const candidate = figure({ skin: 0xf3d0b2, shirt: 0xf4f1ea, pants: 0xf4f1ea, hair: 0xd9b26b, style: 'bun', blazer: 0x2a2f45, cheeks: true, shoes: 0x1a1a1a });
const rappeur = figure({ skin: 0x6b4128, shirt: 0x161616, pants: 0x161616, hair: 0x0d0d0d, style: 'short', hoodie: true, shoes: 0xd32f2f });
const judoka = figure({ skin: 0x7a4b30, shirt: 0xfafafa, pants: 0xfafafa, hair: 0x111111, style: 'short', shoes: 0xf2c9a0 });
const presentatrice = figure({ skin: 0xc98d63, shirt: 0xe85a7a, pants: 0x2a2a2a, hair: 0x2b1b12, style: 'long', cheeks: true, shoes: 0x222222 });
// lunettes noires du rappeur, ceinture du judoka, masque des moustaches inutiles
[rappeur, judoka, presentatrice].forEach(f => f.mustache && (f.mustache.visible = false));
{
  const g = new THREE.Group(); g.position.set(0, 1.22, 0.95); rappeur.head.add(g);
  [-1, 1].forEach(s => mesh(rbox(0.62, 0.36, 0.08, 0.08), plastic(0x0a0a0a, { clearcoat: 1 }), s * 0.36, 0, 0, g));
  mesh(rbox(0.3, 0.08, 0.06, 0.03), plastic(0x0a0a0a), 0, 0.08, 0, g);
  rappeur.torso.add(mesh(rbox(2.3, 0.35, 1.4, 0.1), plastic(0x111111), 0, 0.5, 0));
  judoka.torso.add(mesh(rbox(2.35, 0.32, 1.45, 0.1), plastic(0x111111), 0, 0.45, 0));
  const knot = mesh(rbox(0.4, 0.3, 0.2, 0.08), plastic(0x111111), 0.4, 0.4, 0.7); judoka.torso.add(knot);
  [-1, 1].forEach(s => { const r = mesh(new THREE.BoxGeometry(0.16, 0.7, 0.08), plastic(0x111111), 0.4 + s * 0.1, 0.0, 0.72); r.rotation.z = s * 0.3; judoka.torso.add(r); });
  // col du kimono
  const col = new THREE.Shape(); col.moveTo(-0.55, 2.55); col.lineTo(0, 1.3); col.lineTo(0.55, 2.55); col.lineTo(0.35, 2.55); col.lineTo(0, 1.7); col.lineTo(-0.35, 2.55);
  const cm = mesh(new THREE.ExtrudeGeometry(col, { depth: 0.06, bevelEnabled: false }), plastic(0xe7e7e7), 0, 0, 0.6); judoka.torso.add(cm);
}
// foule : boulanger, mamie, enfants, voisins…
function hat(f, color = 0xffffff) {
  const g = new THREE.Group(); g.position.set(0, 1.95, 0); f.head.add(g);
  mesh(new THREE.CylinderGeometry(0.95, 0.9, 1.1, 20), plastic(color), 0, 0.5, 0, g);
  mesh(new THREE.SphereGeometry(1.15, 20, 12), plastic(color), 0, 1.2, 0, g).scale.set(1, 0.55, 1);
}
const CROWD_DEF = [
  { skin: 0xf2c9a0, shirt: 0xffffff, pants: 0xffffff, hair: 0x3a2a1a, style: 'short', hat: true },      // boulanger
  { skin: 0xf6d7bd, shirt: 0x8e5bd6, pants: 0x55585f, hair: 0xcfcfcf, style: 'bun', glasses: true },    // mamie
  { skin: 0xc98d63, shirt: 0xffd23f, pants: 0x2b4c8c, hair: 0x111111, style: 'short' },
  { skin: 0xf6cda6, shirt: 0x2ec27e, pants: 0x333333, hair: 0xd9a441, style: 'pony' },
  { skin: 0x8a5a3c, shirt: 0xff7a2f, pants: 0x3c4a6b, hair: 0x111111, style: 'bun' },
  { skin: 0xf2c9a0, shirt: 0x3fa7ff, pants: 0x2a2a2a, hair: 0xe8c55a, style: 'short' },
  { skin: 0xf6cda6, shirt: 0xff5c8a, pants: 0x4d6fae, hair: 0x6b3a1f, style: 'long' },
  { skin: 0x9a6443, shirt: 0xb0b0b0, pants: 0x333333, hair: 0x111111, style: 'short', glasses: true },
  { skin: 0xf2c9a0, shirt: 0xd32f2f, pants: 0x2b2b2b, hair: 0x7a3b1a, style: 'pony' },
  { skin: 0xc98d63, shirt: 0x6cc4a1, pants: 0x3c4a6b, hair: 0x2b1b12, style: 'short' },
  { skin: 0xf6d7bd, shirt: 0xffd166, pants: 0x55585f, hair: 0xaaaaaa, style: 'short' },
  { skin: 0x8a5a3c, shirt: 0x9b59b6, pants: 0x222222, hair: 0x111111, style: 'long' },
];
const crowd = CROWD_DEF.map(o => {
  const f = figure({ cheeks: o.style !== 'short', shoes: 0x2b2b2b, ...o });
  if (f.mustache && !o.hat) f.mustache.visible = false;
  if (o.hat) hat(f);
  return f;
});
const ALL = [bernard, foot, banquier, candidate, rappeur, judoka, ...crowd];

// ------------------------------------------------------------------ danse
// style 0 : bras en l'air ; 1 : bras qui balancent ; 2 : disco ; 3 : genoux + mains sur hanches
function dance(t, ph = 0, style = 0, amp = 1) {
  const b = t * Math.PI * BEAT + ph;
  const s = Math.sin(b), c = Math.cos(b), beat = Math.abs(Math.sin(b));
  const p = { bob: beat * 0.35 * amp, lean: [0, 0.12 * c * amp], head: [0, 0.15 * s * amp, 0.18 * s * amp], face: 'open', big: true };
  if (style === 0) Object.assign(p, { armL: [-2.6 - 0.35 * s, 0.35 + 0.3 * c], armR: [-2.6 + 0.35 * s, 0.35 - 0.3 * c], legs: [0.25 * s, -0.25 * s] });
  if (style === 1) Object.assign(p, { armL: [-1.1 + 0.9 * s, 0.45], armR: [-1.1 - 0.9 * s, 0.45], legs: [0.45 * s, -0.45 * s] });
  if (style === 2) { const up = s > 0; Object.assign(p, { armR: [up ? -2.9 : -0.3, up ? 0.25 : 0.7], armL: [up ? -0.3 : -2.9, up ? 0.7 : 0.25], legs: [up ? -0.4 : 0, up ? 0 : -0.4] }); }
  if (style === 3) Object.assign(p, { armL: [-0.4, 1.2 + 0.3 * s], armR: [-0.4, 1.2 - 0.3 * s], legs: [-0.5 * beat, -0.5 * beat], lean: [0.25 * beat, 0.15 * c] });
  return p;
}
const frozen = (ph, style) => ({ ...dance(ph * 0.31, ph, style), bob: 0, face: 'o', brows: 'up' });

// ------------------------------------------------------------------ décors
// --- rue
const rue = newSet('rue');
{
  const road = mesh(new THREE.PlaneGeometry(14, 260), matte(0x5d6470), 0, 0.01, -100, rue); road.rotation.x = -Math.PI / 2;
  for (let z = 15; z > -230; z -= 8) { const d = mesh(new THREE.PlaneGeometry(0.5, 3.5), matte(0xf5f5f5), 0, 0.03, z, rue); d.rotation.x = -Math.PI / 2; }
  [-1, 1].forEach(s => {
    mesh(rbox(5, 0.5, 260, 0.1), plastic(0xd6d2c8), s * 9.5, 0.25, -100, rue);
    mesh(rbox(0.35, 0.55, 260, 0.1), plastic(0xbdb7ab), s * 7.1, 0.27, -100, rue);
  });
  const ground = mesh(new THREE.PlaneGeometry(400, 400), matte(0x8fc46a), 0, -0.02, -100, rue); ground.rotation.x = -Math.PI / 2;
  const facade = canvasTex(256, 512, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    for (let r = 0; r < 4; r++) for (let c = 0; c < 2; c++) {
      const x = 40 + c * 110, y = 50 + r * 110;
      g.fillStyle = '#ffffff'; g.fillRect(x - 6, y - 6, 78, 90);
      g.fillStyle = '#7fb8e6'; g.fillRect(x, y, 66, 78);
      g.fillStyle = '#ffffff'; g.fillRect(x + 31, y, 4, 78); g.fillRect(x, y + 36, 66, 4);
    }
  });
  const door = canvasTex(128, 200, (g, w, h) => { g.fillStyle = '#5a3a22'; g.fillRect(0, 0, w, h); g.fillStyle = '#e8c55a'; g.beginPath(); g.arc(100, 110, 7, 0, 7); g.fill(); });
  const COLS = [0xd94a3a, 0x3a6fd9, 0xf1c40f, 0x2e9e5a, 0x8b2b2b, 0xff8a3a, 0x1d3f7a, 0xe0a8c0];
  [-1, 1].forEach(s => {
    for (let k = 0, z = 12; z > -200; z -= 9, k++) {
      const hh = 11 + ((k * 7 + (s > 0 ? 3 : 0)) % 4) * 2.2, w = 9, x = s * (12 + w / 2);
      mesh(new THREE.BoxGeometry(w, hh, 8.4), plastic(COLS[(k * 3 + (s > 0 ? 1 : 0)) % COLS.length], { clearcoat: 0.3 }), x, hh / 2, z, rue);
      mesh(new THREE.BoxGeometry(w + 0.6, 0.6, 9), plastic(0x2b2b33), x, hh + 0.3, z, rue);
      const fp = new THREE.Mesh(new THREE.PlaneGeometry(7.6, hh - 1), new THREE.MeshStandardMaterial({ map: facade, transparent: true, roughness: 0.6 }));
      fp.position.set(x - s * (w / 2 + 0.02), hh / 2 + 0.6, z); fp.rotation.y = -s * Math.PI / 2; rue.add(fp);
      if (k % 2 === 0) { const dp = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 3.6), new THREE.MeshStandardMaterial({ map: door })); dp.position.set(x - s * (w / 2 + 0.03), 1.8, z + 2.6); dp.rotation.y = -s * Math.PI / 2; rue.add(dp); }
    }
    for (let z = 10; z > -200; z -= 14) {
      mesh(new THREE.CylinderGeometry(0.18, 0.25, 9, 10), plastic(0x1f2430), s * 8, 4.5, z, rue);
      mesh(new THREE.CylinderGeometry(0.5, 0.8, 0.7, 12), plastic(0x1f2430), s * 8, 9.1, z, rue);
      const b = new THREE.Mesh(new THREE.SphereGeometry(0.45, 12, 8), glow(0xfff2c4)); b.position.set(s * 8, 8.6, z); rue.add(b);
    }
  });
  // montagnes enneigées au fond
  for (let i = 0; i < 9; i++) {
    const x = -90 + i * 22 + (i % 2) * 6, hgt = 50 + (i * 37) % 40, r = 28 + (i % 3) * 6;
    mesh(new THREE.ConeGeometry(r, hgt, 6), matte(0x8a97b5), x, hgt / 2 - 2, -240 - (i % 3) * 20, rue).castShadow = false;
    mesh(new THREE.ConeGeometry(r * 0.36, hgt * 0.36, 6), matte(0xffffff), x, hgt - 2 - hgt * 0.18, -240 - (i % 3) * 20 + 0.5, rue).castShadow = false;
  }
  // grand écran (affichage « en direct » dans la rue)
}

// --- plateau TV
const tv = newSet('tv');
{
  const fl = mesh(new THREE.CircleGeometry(30, 48), matte(0x1b2850), 0, 0, 0, tv); fl.rotation.x = -Math.PI / 2;
  const back = canvasTex(1024, 640, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#0d1b4a'); gr.addColorStop(1, '#2a4ab8');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.strokeStyle = 'rgba(255,255,255,.12)'; g.lineWidth = 3;
    for (let i = 0; i < 14; i++) { g.beginPath(); g.moveTo(i * 80, 0); g.lineTo(i * 80 - 200, h); g.stroke(); }
    g.fillStyle = '#ffffff'; g.font = '800 70px Baloo'; g.textAlign = 'center'; g.fillText('TÉLÉ-VILLE', w / 2, 150);
    g.fillStyle = '#ffe14a'; g.font = '800 34px Baloo'; g.fillText('LE GRAND ENTRETIEN', w / 2, 205);
    g.fillStyle = 'rgba(120,180,255,.35)'; for (let i = 0; i < 6; i++) g.fillRect(90 + i * 150, 300, 90, 260);
  });
  sets.tvBack = mesh(new THREE.PlaneGeometry(34, 21), new THREE.MeshBasicMaterial({ map: back, toneMapped: false }), 0, 10, -7, tv);
  const pink = canvasTex(1024, 640, (g, w, h) => {
    g.fillStyle = '#ffb3d1'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 70; i++) {
      const x = (i * 157) % w, y = (i * 89) % h, r = 16 + (i % 3) * 6;
      g.fillStyle = i % 2 ? '#ff6fa8' : '#ffffff';
      for (let p = 0; p < 5; p++) { g.beginPath(); g.arc(x + Math.cos(p * 1.256) * r, y + Math.sin(p * 1.256) * r, r * 0.7, 0, 7); g.fill(); }
      g.fillStyle = '#ffe14a'; g.beginPath(); g.arc(x, y, r * 0.55, 0, 7); g.fill();
    }
  });
  sets.tvPink = mesh(new THREE.PlaneGeometry(34, 21), new THREE.MeshBasicMaterial({ map: pink, toneMapped: false }), 0, 10, -6.9, tv);
  const chair = (x, ry) => {
    const g = new THREE.Group(); g.position.set(x, 0, -1); g.rotation.y = ry; tv.add(g);
    mesh(rbox(4.2, 2.4, 4, 0.6), plastic(0xf2f2f2), 0, 1.7, 0, g);
    mesh(rbox(4.2, 4.4, 1.0, 0.5), plastic(0xf2f2f2), 0, 3.6, -1.7, g);
    [-1, 1].forEach(s => mesh(rbox(0.9, 3, 4, 0.4), plastic(0xe6e6e6), s * 2.3, 2.6, 0, g));
  };
  chair(2.2, -0.35); chair(-4.2, 0.6);
  mesh(new THREE.CylinderGeometry(1.2, 1.2, 0.2, 24), plastic(0xffffff), -0.9, 3.2, 0.8, tv);
  mesh(new THREE.CylinderGeometry(0.15, 0.15, 3.1, 10), plastic(0xcccccc), -0.9, 1.6, 0.8, tv);
  [-1.3, -0.5].forEach(x => mesh(new THREE.CylinderGeometry(0.22, 0.18, 0.6, 12), plastic(0xbfe3f2, { transparent: true, opacity: 0.7 }), x, 3.6, 0.8, tv));
}

// --- bureau de la candidate
const bur = room('bureau', { wall: 0x7a2d2d, wall2: 0x8a3a3a, floor: floorTex('#8a5a36', '#7a4e2e', 'planks') });
{
  const shelves = canvasTex(1024, 768, (g, w, h) => {
    g.fillStyle = '#4a2a16'; g.fillRect(0, 0, w, h);
    const C = ['#8e1b1b', '#1d3f7a', '#2e6b3a', '#c9a227', '#5a2a6e', '#b85c1e', '#ecdcb8', '#222'];
    for (let r = 0; r < 6; r++) {
      const y0 = 20 + r * 125;
      g.fillStyle = '#2d180b'; g.fillRect(0, y0 + 105, w, 18);
      let x = 18, i = r * 7;
      while (x < w - 30) { const bw = 14 + (i * 7) % 16, bh = 70 + (i * 13) % 30; g.fillStyle = C[i % 8]; g.fillRect(x, y0 + 105 - bh, bw, bh); g.fillStyle = 'rgba(255,230,150,.5)'; g.fillRect(x + 2, y0 + 105 - bh + 10, bw - 4, 4); x += bw + 2; i++; }
    }
  });
  mesh(new THREE.PlaneGeometry(22, 16.5), new THREE.MeshStandardMaterial({ map: shelves, roughness: 0.8 }), 0, 8.5, -9.9, bur);
  mesh(rbox(23, 0.8, 1.4, 0.2), plastic(0x3b200f), 0, 16.9, -9.4, bur);
  [-1, 1].forEach(s => mesh(rbox(0.8, 17, 1.4, 0.2), plastic(0x3b200f), s * 11.2, 8.5, -9.4, bur));
  mesh(rbox(11, 0.5, 4.6, 0.15), plastic(0x6a3a1c), 0, 4.6, -2, bur);
  mesh(rbox(10.6, 4.3, 0.4, 0.15), plastic(0x5a3016), 0, 2.2, -0.0, bur);
  [-1, 1].forEach(s => mesh(rbox(0.5, 4.3, 4.4, 0.15), plastic(0x5a3016), s * 5.2, 2.2, -2, bur));
  // rideaux (sans drapeau réel)
  [-1, 1].forEach(s => { const c = mesh(rbox(3.2, 17, 0.6, 0.6), plastic(s < 0 ? 0x2a4ab8 : 0xf2f2f2, { roughness: 0.8 }), s * 13.6, 8.5, -8.8, bur); });
  const pl = mesh(rbox(1.4, 0.9, 0.8, 0.2), plastic(0xc9a227), -3.5, 5.3, -1.5, bur);
  sets.burLamp = lamp(bur, 3.8, 4.85, -3, 0xffd59a, 25);
}

// --- plateau néon du rappeur
const neon = newSet('neon');
{
  const fl = mesh(new THREE.CircleGeometry(30, 48), matte(0x1a0d1f), 0, 0, 0, neon); fl.rotation.x = -Math.PI / 2;
  mesh(new THREE.PlaneGeometry(60, 40), matte(0x2a0f2e), 0, 20, -8, neon);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(5.5, 0.25, 12, 64), glow(0xff3fa4)); ring.position.set(0, 7.2, -7.5); neon.add(ring);
  const ring2 = new THREE.Mesh(new THREE.TorusGeometry(4.6, 0.12, 12, 64), glow(0x8b5cff)); ring2.position.set(0, 7.2, -7.4); neon.add(ring2);
  const pl = new THREE.PointLight(0xff3fa4, 60, 30, 1.5); pl.position.set(0, 8, -4); neon.add(pl);
  mesh(new THREE.CylinderGeometry(0.08, 0.08, 6, 8), plastic(0x222222, { metalness: 0.8 }), 2.2, 3, 1.5, neon);
  mesh(new THREE.CylinderGeometry(0.9, 1.0, 0.15, 16), plastic(0x222222), 2.2, 0.08, 1.5, neon);
  mesh(new THREE.CapsuleGeometry(0.28, 0.6, 6, 12), plastic(0x333333, { metalness: 0.6 }), 2.0, 6.3, 1.7, neon).rotation.z = 0.5;
}

// --- salon de Bernard
const sal = room('salon', { wall: 0xe8cfa6, wall2: 0xdcc296, floor: floorTex('#9a6b45', '#8a5e3b', 'planks') });
{
  const cs = new THREE.Group(); cs.position.set(0, 0, -6.2); sal.add(cs);
  mesh(rbox(12, 3, 4.6, 0.6), plastic(0xc0392b), 0, 1.9, 0, cs);
  mesh(rbox(12, 4.6, 1.6, 0.7), plastic(0xc0392b), 0, 4.1, -2, cs);
  [-1, 1].forEach(s => mesh(rbox(1.6, 4, 4.8, 0.7), plastic(0xa93226), s * 6.4, 2.6, 0, cs));
  const pic = canvasTex(320, 220, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#9fd3ff'); gr.addColorStop(1, '#e8f6ff'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = '#ffd23f'; g.beginPath(); g.arc(240, 60, 26, 0, 7); g.fill();
    g.fillStyle = '#6cbf5a'; g.fillRect(0, 150, w, 70); g.fillStyle = '#4e9a43'; g.beginPath(); g.moveTo(0, 160); g.quadraticCurveTo(120, 110, 320, 165); g.lineTo(320, 220); g.lineTo(0, 220); g.fill();
  });
  mesh(rbox(9.4, 6.6, 0.4, 0.15), plastic(0x2b2b2b), 0, 11.5, -9.7, sal);
  mesh(new THREE.PlaneGeometry(8.6, 5.8), new THREE.MeshStandardMaterial({ map: pic }), 0, 11.5, -9.45, sal);
  windowNight(sal, 10, 10, -9.9, 6, 6);
  sets.salLamp = lamp(sal, -8.5, 0, -6, 0xffc98a, 40);
}

// ------------------------------------------------------------------ positions de la foule dans la rue
const SPOTS = [[-2.6, 1.5], [2.6, -0.5], [-0.8, -4.5], [3.4, -7.5], [-3.8, -9.5], [0.6, -12.5], [-2.8, -16], [3.6, -18.5], [0.8, -22.5], [-3.4, -26], [3.2, -30], [-0.6, -34]];
function streetCrowd(t, mode = 'dance', skip = []) {
  crowd.forEach((f, i) => {
    if (skip.includes(i)) return;
    const [x, z] = SPOTS[i];
    place(f, x, 0.5, z, Math.sin(i * 1.7) * 0.25);
    f.set(mode === 'dance' ? { ...dance(t, i * 0.9, i % 4), blink: blink(t, i) } : frozen(i, i % 4));
  });
}
function streetLights(extra = {}) { lights({ hemiI: 1.25, keyI: 2.5, keyPos: [14, 30, 20], bg: 0x9fd3ff, ...extra }); scene.fog = new THREE.Fog(0x9fd3ff, 70, 230); }
function notes(t, n = 6, x0 = 60, w = 600) {
  let h = '';
  for (let i = 0; i < n; i++) {
    const k = ((t * 0.5 + i / n) % 1);
    h += `<div class="note" style="left:${x0 + ((i * 137) % w)}px;top:${980 - k * 520}px;color:${['#ffe14a', '#5ee36a', '#7fd0ff', '#ff7eb6'][i % 4]};opacity:${Math.sin(k * Math.PI)};transform:rotate(${Math.sin(t * 3 + i) * 20}deg)">${i % 2 ? '♫' : '♪'}</div>`;
  }
  dom.fx.innerHTML += h;
}
const chorusOn = t => TL.lines.some(l => l.who === 'CHOEUR' && t >= l.start - 0.05 && t < l.start + l.dur + 0.5);
function banner(t) { dom.hook.innerHTML = `<b>♪ PAPADOU ♪</b>`; dom.hook.style.transform = `scale(${1 + 0.06 * Math.abs(Math.sin(t * Math.PI * BEAT))})`; }
function bigHit(txt, e, rot = -6) {
  if (e < 0 || e > 1.3) return;
  dom.big.className = 'ov hit';
  dom.big.textContent = txt;
  dom.big.style.transform = `scale(${backOut(e / 0.25)}) rotate(${rot}deg)`;
  dom.big.style.opacity = 1 - clamp((e - 1.0) / 0.3);
}
const shake = (e, a = 0.25) => (e > 0 && e < 0.45 ? a * (1 - e / 0.45) : 0);

// ------------------------------------------------------------------ scènes
const S = {};
S.s1_intro = (u, d, t) => {
  showSet('rue'); streetLights();
  const ls = L('s1_intro'); const tAll = ls[4].start, tBref = ls[5].start;
  const go = chorusOn(t) || (t >= tAll - 0.4 && t < tBref - 0.1);
  if (t < tBref - 0.15) {
    streetCrowd(t, go ? 'dance' : 'freeze');
    if (go) { banner(t); notes(t); }
    // plan large, puis travelling entre les danseurs
    if (t < tAll - 0.4) cam([0, 7.5, 22], [0, 4.5, -10], 40 + (go ? punch((t % 1.6), 3) : 0), 0, t);
    else {
      const k = keys(t, [[tAll - 0.4, 0], [tBref - 0.15, 1]]);
      cam([lerp(-3, 3, k), lerp(9, 7.5, k), lerp(20, 15, k)], [0, 4.8, -6], 40, shake(t - 5.2, 0.3), t);
    }
  } else {
    streetCrowd(t, 'dance'); banner(t);
    place(bernard, 0, 0.5, 6);
    bernard.set({ face: 'flat', brows: 'neutral', talk: talk('BERNARD', t), blink: blink(t) });
    cam([0, 7.4, 19], [0, 5.9, 5], 34 + punch(t - tBref + 0.15, 6), 0, t);
  }
};
S.s2_bernard = (u, d, t) => {
  showSet('rue'); streetLights(); streetCrowd(t, 'dance');
  const ls = L('s2_bernard');
  place(bernard, 0, 0.5, 6);
  const search = t > ls[1].start;
  bernard.set({ armL: [0, 0.05], armR: search ? [-1.6, -0.3] : [0, 0.05], head: [0, search ? Math.sin((t - ls[1].start) * 2.5) * 0.5 : 0, 0],
    face: 'smile', brows: search ? 'up' : 'neutral', talk: talk('BERNARD', t), blink: blink(t) });
  const e = u - 0.1;
  dom.title.innerHTML = `<div class="tag" style="top:200px;transform:translateX(-50%) scale(${backOut(e / 0.35)}) rotate(-3deg)">BERNARD<small>COMPTABLE</small></div>`;
  cam([0, 7.4, 18.5], [0, 6.0, 5], 34 + punch(u, 6), 0, t);
};
S.s3_foot = (u, d, t) => {
  showSet('rue'); streetLights();
  const ls = L('s3_foot');
  const tFoot = ls[1].start - 0.15, tCh = ls[4].start, tBon = ls[5].start - 0.35;
  if (t < tFoot) {
    streetCrowd(t, 'dance');
    place(bernard, -1.2, 0.5, 6, 0.15);
    bernard.set({ armR: [-1.5, -0.55], head: [0, 0.5, 0], face: 'smile', brows: 'up', talk: talk('BERNARD', t), blink: blink(t) });
    place(foot, 4.5, 0.5, -2, -0.4); foot.set({ face: 'flat', brows: 'angry' });
    cam([-0.6, 7.6, 19], [1.2, 5.6, 2], 38, 0, t);
  } else if (t < tBon) {
    // le footballeur face caméra, très sérieux… jusqu'au refrain
    streetCrowd(t, 'dance', [0, 1, 2]);
    place(foot, 0, 0.5, 2);
    const dn = t >= tCh;
    foot.set(dn ? { ...dance(t, 0, 2, 1.3), blink: false } : { armL: [-0.3, 0.1], armR: [-0.8 + Math.sin(t * 3) * 0.2, 0.1], head: [0, Math.sin(t * 1.5) * 0.08, 0], face: 'flat', brows: 'neutral', talk: talk('FOOT', t), blink: blink(t) });
    if (!dn) dom.title.innerHTML = `<div class="quote">« LE BALLON ROND A CHANGÉ »</div>`;
    else { banner(t); notes(t); }
    cam([0, 7.4, dn ? 14 : 10.5], [0, 6.6, 2], 32 + (dn ? punch(t - tCh, 8) : 0), 0, t);
  } else {
    streetCrowd(t, 'dance'); banner(t);
    place(foot, 3.2, 0.5, -1, -0.3); foot.set({ ...dance(t, 0, 2), blink: false });
    place(bernard, -0.5, 0.5, 6, 0);
    bernard.set({ face: 'flat', brows: 'neutral', talk: talk('BERNARD', t), blink: blink(t) });
    cam([-0.5, 7.4, 18], [-0.5, 6.0, 5], 34 + punch(t - tBon, 6), 0, t);
  }
};
function tvShot(t, who, f, tCh, extra = {}) {
  showSet('tv'); lights({ hemiI: 1.1, keyI: 2.0, keyPos: [6, 26, 22], bg: 0x0d1b4a }); scene.fog = null;
  const dn = tCh !== undefined && t >= tCh;
  sets.tvPink.visible = dn; sets.tvBack.visible = !dn;
  place(presentatrice, -4.2, 0.4, -0.6, 0.6);
  presentatrice.set({ ...SIT, armL: [-1.2, 0.1], armR: [-1.2, 0.1], head: [0, 0.3, 0], face: 'smile', blink: blink(t, 2) });
  if (!dn) {
    place(f, 2.2, 0.4, -1, -0.35);
    f.set({ ...SIT, armL: [-1.25, 0.1], armR: [-1.0 + Math.sin(t * 2.2) * 0.25, 0.25], head: [0, -0.2, 0], face: 'flat', brows: 'neutral', talk: talk(who, t), blink: blink(t) });
    dom.title.innerHTML = `<div class="live">● EN DIRECT<i>TÉLÉ-VILLE</i></div>`;
    cam([1.0, 7.6, 11.5], [2.0, 6.3, -1], 34, 0, t);
  } else {
    presentatrice.root.visible = false;
    place(f, 0, 0, 1.5); f.set({ ...dance(t, 0.5, 3, 1.2), blink: false });
    banner(t); notes(t, 8);
    cam([0, 6.5, 14], [0, 5.6, 1.5], 36 + punch(t - tCh, 8), 0, t);
  }
}
S.s4_banquier = (u, d, t) => {
  const ls = L('s4_banquier');
  if (t < ls[1].start - 0.2) {
    showSet('rue'); streetLights(); streetCrowd(t, 'dance');
    place(bernard, 0, 0.5, 6, -0.25);
    bernard.set({ armR: [-2.0, 0.6], armL: [0, 0.05], head: [-0.1, -0.3, 0.15], face: 'smile', brows: 'up', talk: talk('BERNARD', t), blink: blink(t) });
    cam([1.5, 7.4, 18.5], [0, 6.0, 5], 34 + punch(u, 6), 0, t);
  } else tvShot(t, 'BANQUIER', banquier, ls[3].start);
};
S.s5_candidate = (u, d, t) => {
  const ls = L('s5_candidate');
  const tB = ls[0].start - 0.15, tC = ls[1].start - 0.2, tCh = ls[3].start;
  if (t < tB) { tvShot(t, 'BANQUIER', banquier, -1); return; }
  if (t < tC) {
    showSet('rue'); streetLights(); streetCrowd(t, 'dance');
    place(bernard, 0, 0.5, 6, 0);
    bernard.set({ armL: [-0.5, 1.1], armR: [-0.5, 1.1], head: [0, 0, 0.1], face: 'smile', brows: 'smug', talk: talk('BERNARD', t), blink: blink(t) });
    cam([0, 7.4, 18.5], [0, 6.0, 5], 34 + punch(t - tB, 6), 0, t);
    return;
  }
  candidateShot(t, tCh);
};
function candidateShot(t, tCh) {
  showSet('bureau'); lights({ hemiI: 0.9, keyI: 1.6, keyPos: [-8, 24, 20] }); scene.fog = null;
  const dn = t >= tCh;
  if (!dn) {
    place(candidate, 0, 0, -4.6);
    candidate.set({ armL: [-1.2, 0.15], armR: [-1.0 + Math.sin(t * 2) * 0.2, 0.2], face: 'flat', brows: 'neutral', talk: talk('CANDIDATE', t), blink: blink(t) });
    dom.title.innerHTML = `<div class="live">● EN DIRECT<i>ALLOCUTION</i></div>`;
    cam([0, 7.6, 8.5], [0, 6.8, -4.6], 34, 0, t);
  } else {
    // elle saute sur le bureau et danse
    const e = t - tCh;
    const y = e < 0.35 ? 4.85 * Math.sin((e / 0.35) * Math.PI / 2) + Math.sin(e / 0.35 * Math.PI) * 1.5 : 4.85;
    place(candidate, 0, y, lerp(-4.6, -2, clamp(e / 0.35)));
    candidate.set({ ...dance(t, 0.2, 0, 1.2), blink: false });
    banner(t); notes(t, 8);
    cam([0, 9.5, 14], [0, 8.6, -2], 38 + punch(e, 8), 0, t);
  }
}
S.s6_rappeur = (u, d, t) => {
  const ls = L('s6_rappeur');
  const tR = ls[0].start - 0.2, tCh = ls[1].start;
  if (t < tR) { candidateShot(t, L('s5_candidate')[3].start); return; }
  showSet('neon'); lights({ hemiI: 0.5, keyI: 0.9, hemiCol: 0xff9ad5, keyPos: [-10, 20, 20], bg: 0x1a0d1f }); scene.fog = null;
  place(rappeur, 0, 0, 0, 0);
  const dn = t >= tCh;
  rappeur.set(dn ? { ...dance(t, 0, 1, 1.3), blink: false } : { armR: [-1.9, 0.3], armL: [-0.3, 0.6], head: [0.05, 0, -0.15], lean: [0, -0.08], face: 'flat', brows: 'angry', talk: talk('RAPPEUR', t) });
  if (dn) { banner(t); notes(t); }
  cam([0, 7.4, dn ? 14 : 10.5], [0, 6.4, 0], 34 + punch(t - (dn ? tCh : tR), 7), 0, t);
};
S.s7_personne = (u, d, t) => {
  showSet('rue'); streetLights();
  const ls = L('s7_personne');
  const tP = ls[0].start - 0.1, tAbs = ls[1].start - 0.1, tAlors = ls[2].start - 0.1, tCh = ls[3].start;
  // tout le monde danse (y compris les « sérieux ») autour de Bernard immobile
  streetCrowd(t, 'dance', [0, 1]);
  place(foot, -2.8, 0.5, 1.5, 0.3); foot.set({ ...dance(t, 1, 2), blink: false });
  place(banquier, 2.8, 0.5, 0.5, -0.3); banquier.set({ ...dance(t, 2, 3), blink: false });
  place(candidate, -3.6, 0.5, -3.5, 0.3); candidate.set({ ...dance(t, 3, 0), blink: false });
  place(rappeur, 3.8, 0.5, -4.5, -0.3); rappeur.set({ ...dance(t, 4, 1), blink: false });
  place(bernard, 0, 0.5, 5);
  banner(t);
  if (t < tCh) {
    const sad = t >= tP;
    bernard.set({ armL: [0, 0.05], armR: [0, 0.05], head: [sad ? 0.15 : 0, 0, 0], face: sad ? 'sad' : 'flat', brows: sad ? 'sad' : 'neutral', talk: talk('BERNARD', t), blink: blink(t) });
    if (t >= tAlors) bernard.set({ armL: [-0.6, 0.8], armR: [-0.6, 0.8], head: [0, 0, 0.2], face: 'flat', brows: 'up', talk: talk('BERNARD', t) });
    if (t < tP) cam([0, 8.5, 26], [0, 5, -4], 40, 0, t);
    else if (t < tAbs) cam([0, 7.4, 19], [0, 6.0, 4], 34 + punch(t - tP, 5), 0, t);
    else if (t < tAlors) cam([0, 7.5, 15], [0, 6.6, 4], 32 + punch(t - tAbs, 6), 0, t);
    else cam([0, 7.4, 19], [0, 6.0, 4], 34, 0, t);
  } else {
    // d'abord raide, puis il se lâche
    const e = t - tCh;
    const p = dance(t, 0, e < 0.9 ? 1 : 0, e < 0.9 ? 0.35 : 1.3);
    bernard.set({ ...p, face: e < 0.9 ? 'flat' : 'open', blink: false });
    notes(t, 8);
    cam([0, 7.8, 19], [0, 5.8, 3], 38 + punch(e, 6), 0, t);
  }
};
S.s8_ippon = (u, d, t) => {
  showSet('rue'); streetLights();
  const ls = L('s8_ippon');
  const tThrow = sceneOf('s8_ippon').start + 1.9, tHit = sceneOf('s8_ippon').start + 2.35, tLie = ls[1].start - 0.4, tCh = ls[2].start;
  streetCrowd(t, 'dance', [0, 1, 2]);
  banner(t);
  if (t < tLie) {
    place(bernard, 0.6, 0.5, 4.5, 0);
    place(judoka, -2.6, 0.5, 4.0, 0.9);
    if (t < tThrow) {
      bernard.set({ ...dance(t, 0, 2, 1.1), talk: talk('BERNARD', t), blink: false });
      judoka.set({ armL: [-1.1, -0.9], armR: [-1.1, -0.9], head: [0.1, 0.4, 0], face: 'flat', brows: 'angry', blink: blink(t) });
      cam([-0.8, 8, 22], [-0.9, 5.4, 4], 38, 0, t);
    } else {
      // projection par-dessus l'épaule
      const k = clamp((t - tThrow) / (tHit - tThrow));
      bernard.root.position.set(lerp(0.6, -3.4, k), 0.5 + Math.sin(k * Math.PI) * 5, lerp(4.5, 4.0, k));
      bernard.root.rotation.set(0, 0, k * Math.PI * 0.5 + (k < 1 ? k * Math.PI * 0.9 : 0));
      if (k >= 1) bernard.root.rotation.set(0, Math.PI / 2, Math.PI / 2);
      bernard.set({ armL: [-2.4, 0.6], armR: [-2.4, 0.6], legs: [0.4, -0.3], face: 'o', brows: 'worried' });
      judoka.set({ armL: [-2.2, 0.2], armR: [-2.5, -0.2], lean: [0.3, 0], head: [0.2, 0.4, 0], face: 'open', brows: 'angry' });
      const e = t - tHit;
      bigHit('IPPON !', e, -8);
      if (e > 0 && e < 0.12) dom.flash.style.opacity = 0.7 * (1 - e / 0.12);
      cam([-0.8, 8, 22.5], [-1.4, 4.6, 4], 40 + punch(Math.max(0, e), 6), shake(e, 0.35), t);
    }
  } else {
    // Bernard au sol, vu du dessus, impassible
    place(bernard, 0, 0.6, 4);
    bernard.root.rotation.x = -Math.PI / 2;
    bernard.set({ armL: [0, 0.2], armR: [0, 0.2], face: 'flat', brows: 'neutral', talk: talk('BERNARD', t), blink: blink(t) });
    place(judoka, 2.4, 0.5, -1.0, -0.5);
    judoka.set(t >= tCh ? { ...dance(t, 0.4, 1, 1.2), blink: false } : { armL: [-1.1, -0.9], armR: [-1.1, -0.9], face: 'smile', brows: 'smug' });
    if (t >= tCh) notes(t, 6);
    camera.up.set(0, 0, -1);
    cam([0.6, 15, -1.5], [0.6, 0.6, -1.7], 42, 0, t);
  }
};
S.s9_boum = (u, d, t) => {
  showSet('rue'); streetLights();
  streetCrowd(t, 'dance', [0]);
  banner(t);
  // le boulanger saute… et retombe
  const f = crowd[0];
  const jump = clamp(u / 0.25);
  place(f, -1.2, 0.5 + (u < 0.25 ? Math.sin(jump * Math.PI) * 3 : 0), 1.0, 0.2);
  f.set({ ...dance(t, 0, 0, 1.4), legs: u < 0.25 ? [-0.6, -0.6] : [0.3, -0.3], blink: false });
  place(bernard, 2.0, 0.6, 6.5, 0); bernard.root.rotation.x = -Math.PI / 2;
  bernard.set({ face: 'o', brows: 'worried' });
  place(judoka, 3.5, 0.5, -1.5, -0.4); judoka.set({ ...dance(t, 0.4, 1), blink: false });
  const e = u - 0.25;
  bigHit('BOUM !', e, 6);
  notes(t, 6);
  cam([0, 6.5, 20], [0, 4.6, 1], 40 + punch(Math.max(0, e), 6), shake(e, 0.4), t);
};
S.s10_maison = (u, d, t) => {
  showSet('salon'); lights({ hemiI: 0.75, keyI: 0.9, keyCol: 0xffd2a0, keyPos: [-8, 22, 20], bg: 0x222222 }); scene.fog = null;
  const ls = L('s10_maison');
  const tPire = ls[1].start - 0.15, tAdore = ls[2].start - 0.1, tCh = ls[3].start;
  if (t < tCh) {
    place(bernard, 0, 0.6, -6.6, 0);
    const tired = t < tPire;
    bernard.set({ ...SIT, armL: [-0.2, 0.5], armR: [-0.2, 0.5], head: [tired ? 0.25 : 0, 0, tired ? 0.12 : 0], lean: [tired ? -0.15 : 0, 0],
      face: t >= tAdore ? 'open' : (tired ? 'flat' : 'sad'), brows: t >= tAdore ? 'worried' : (tired ? 'neutral' : 'sad'), talk: talk('BERNARD', t), blink: blink(t) });
    if (t < tPire) cam([0, 8, 5], [0, 5.6, -6.6], 38, 0, t);
    else if (t < tAdore) cam([0, 7.6, 3.5], [0, 7.2, -6.6], 32 + punch(t - tPire, 5), 0, t);
    else cam([0, 7.4, 0.5], [0, 7.3, -6.6], 30 + punch(t - tAdore, 6), 0, t);
  } else {
    place(bernard, 0, 0, -1.5, 0);
    bernard.set({ ...dance(t, 0, 2, 1.3), blink: false });
    sets.salLamp.intensity = 40 + 30 * Math.abs(Math.sin(t * Math.PI * BEAT));
    banner(t); notes(t, 8);
    cam([0, 7.5, 13], [0, 5.8, -1.5], 36 + punch(t - tCh, 7), 0, t);
  }
};
S.s11_final = (u, d, t) => {
  showSet('rue'); streetLights({ hemiI: 1.1, keyI: 2.0, keyPos: [-20, 30, 10], keyCol: 0xffd2a0, bg: 0xffb98a });
  scene.fog = new THREE.Fog(0xffb98a, 80, 240);
  // tout le monde danse en rangs dans la rue
  ALL.forEach((f, i) => {
    const col = i % 3, row = Math.floor(i / 3);
    place(f, (col - 1) * 4.2, 0.5, 6 - row * 5.5, 0);
    f.set({ ...dance(t, (row % 2) * 0.5, (row + col) % 4 === 3 ? 0 : (row + col) % 3, 1.1), blink: false });
  });
  banner(t); notes(t, 10);
  const k = keys(u, [[0, 0], [d, 1]]);
  cam([0, lerp(14, 34, k), lerp(26, 34, k)], [0, 2, lerp(-6, -12, k)], 42, 0, t);
  const e = u - (d - 2.0);
  if (e > 0) {
    dom.end.style.display = 'flex';
    const lg = document.getElementById('logo'), tg = document.getElementById('tag'), sb = document.getElementById('sub');
    lg.innerHTML = '♪ Papa<i>dou</i> ♪'; lg.style.fontSize = '100px'; lg.style.marginTop = '360px';
    lg.style.transform = `scale(${backOut(e / 0.4)}) rotate(-4deg)`;
    tg.textContent = 'Et toi, tu danses ? 🕺'; tg.style.transform = `scale(${backOut((e - 0.25) / 0.4)}) rotate(-3deg)`;
    sb.textContent = 'Abonne-toi pour la suite 👀'; sb.style.opacity = clamp((e - 0.5) / 0.3);
    dom.hook.innerHTML = '';
  }
};

run(S, {
  reset: () => {
    camera.up.set(0, 1, 0);
    dom.big.className = 'ov'; dom.big.style.cssText = '';
    dom.hook.style.transform = '';
    sets.tvPink.visible = false; sets.tvBack.visible = true;
    sets.salLamp.intensity = 40;
  },
  captions: id => id !== 's9_boum',
});
