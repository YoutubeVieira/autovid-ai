// Vidéo « Quand une femme reste célibataire longtemps » – figurines, ambiance douce et nocturne
import {
  THREE, TL, clamp, lerp, ease, easeOut, backOut, keys, plastic, matte, glow, mesh, rbox, canvasTex, sets, newSet,
  floorTex, room, windowNight, book, lamp, fairyLights, figure, place, SIT, cam, lights, talk, blink, punch, dom, capOpts,
  sceneOf, run, scene, camera,
} from '../engine.js';

// ---------- style des sous-titres : majuscules, 4 mots, plus haut que d'habitude
capOpts.upper = true; capOpts.words = 4;
const st = document.createElement('style');
st.textContent = `#cap{top:250px;font-size:56px} #cap span.on{color:#ffd7e6}
#end{justify-content:center} #logo{margin-top:0;font-size:76px;-webkit-text-stroke:9px #1b1b2a}
#tag{background:#ffd7e6;color:#1b1b2a;font-size:40px}`;
document.head.appendChild(st);

// ---------- personnages
const elle = figure({ skin: 0xf3cfb0, shirt: 0xe9e2d6, pants: 0x5b6475, hair: 0x7a4a2a, style: 'pony', cheeks: true, shoes: 0xf5f5f5 });
const lui = figure({ skin: 0xe8be98, shirt: 0x5c7fa6, pants: 0x3a3f4a, hair: 0x2d2018, style: 'short', shoes: 0x2b2b2b });
const pyjama = plastic(0xbfd3ee);

// ---------- décors
// chambre : grand lit double vu du dessus
const ch = room('chambre', { wall: 0x8e9bb5, wall2: 0x9aa6bf, floor: floorTex('#7d6a5a', '#73604f', 'planks') });
{
  mesh(rbox(12, 1.8, 15, 0.3), plastic(0xd9d2c5), 0, 0.9, -1.5, ch);
  mesh(rbox(11.6, 1.2, 14.6, 0.5), plastic(0xf4f1ec), 0, 2.4, -1.5, ch);
  const duvet = mesh(rbox(11.8, 0.6, 8.5, 0.4), plastic(0x9fb0cc), 0, 3.15, 1.5, ch); sets.duvet = duvet;
  [-3, 3].forEach(x => mesh(rbox(4.6, 0.9, 2.4, 0.45), plastic(0xfafafa), x, 3.3, -7.2, ch));
  mesh(rbox(12.6, 7, 0.7, 0.3), plastic(0xd9d2c5), 0, 3.5, -9.4, ch);
  [-8.5, 8.5].forEach((x, i) => {
    mesh(rbox(3.4, 3.2, 3, 0.2), plastic(0xd9d2c5), x, 1.6, -7.6, ch);
    sets['lampe' + i] = lamp(ch, x, 3.2, -7.8, 0xffc98a, 18);
  });
  windowNight(ch, 0, 12, -9.9, 8, 5);
  for (let i = 0; i < 2; i++) { const b = book(0x6c8fbf, 1.6, 0.3, 2.2); b.position.set(-3 + i * 6, 3.75, -1); ch.add(b); sets['livreLit' + i] = b; }
}
// salle de bain
const sdb = room('sdb', { wall: 0xa9c2c9, wall2: 0xb7ced4, floor: floorTex('#dfe6e8', '#c9d3d6', 'tiles') });
{
  mesh(rbox(13, 3.6, 6.5, 1.2), plastic(0xffffff), 0, 1.8, -4, sdb);
  const eau = mesh(rbox(11.6, 0.3, 5.2, 0.2), plastic(0xbfe3f2, { transparent: true, opacity: 0.9, roughness: 0.05 }), 0, 3.1, -4, sdb);
  for (let i = 0; i < 18; i++) { const m = mesh(new THREE.SphereGeometry(0.35 + (i % 3) * 0.12, 12, 8), plastic(0xffffff, { roughness: 0.6 }), -5 + (i * 0.73) % 10, 3.3, -6 + (i * 1.37) % 4, sdb); m.scale.y = 0.6; }
  [[-6.8, 4], [-6.3, 4.6], [6.8, 4]].forEach(([x, y]) => {
    mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.8, 14), plastic(0xfff3dc), x, y - 0.4, -0.9, sdb);
    const f = new THREE.Mesh(new THREE.SphereGeometry(0.14, 8, 8), glow(0xffc46b)); f.position.set(x, y + 0.15, -0.9); f.scale.y = 1.8; sdb.add(f);
  });
  const L = new THREE.PointLight(0xffb85c, 25, 20, 1.6); L.position.set(-6, 6, 0); sdb.add(L);
  const tl = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#c3d5da'; g.fillRect(0, 0, w, h); g.strokeStyle = '#9fb4ba'; g.lineWidth = 3; for (let i = 0; i <= 8; i++) { g.beginPath(); g.moveTo(i * 32, 0); g.lineTo(i * 32, h); g.stroke(); g.beginPath(); g.moveTo(0, i * 32); g.lineTo(w, i * 32); g.stroke(); } });
  tl.wrapS = tl.wrapT = THREE.RepeatWrapping; tl.repeat.set(6, 2);
  mesh(new THREE.PlaneGeometry(40, 8), new THREE.MeshStandardMaterial({ map: tl }), 0, 4, -9.95, sdb);
}
// balance (symbole de l'équilibre)
const bal = newSet('balance');
{
  const fl = mesh(new THREE.CircleGeometry(40, 48), matte(0x3a4152), 0, 0, 0, bal); fl.rotation.x = -Math.PI / 2;
  const bg = mesh(new THREE.PlaneGeometry(90, 60), matte(0x2c3242), 0, 25, -20, bal);
  const metal = plastic(0x4a4f5c, { metalness: 0.6, roughness: 0.3 });
  mesh(new THREE.CylinderGeometry(2.5, 3, 0.6, 32), metal, 0, 0.3, -2, bal);
  mesh(new THREE.CylinderGeometry(0.3, 0.3, 17, 16), metal, 0, 8.5, -2, bal);
  const beam = new THREE.Group(); beam.position.set(0, 16.5, -2); bal.add(beam); sets.beam = beam;
  mesh(rbox(12, 0.5, 0.5, 0.2), metal, 0, 0, 0, beam);
  mesh(new THREE.SphereGeometry(0.7, 20, 12), metal, 0, 0.3, 0, beam);
  sets.plates = [-1, 1].map(s => {
    const hang = new THREE.Group(); hang.position.set(s * 5.6, 0, 0); beam.add(hang);
    [[-1.6, -1], [1.6, -1], [0, 1.6]].forEach(([x, z]) => {
      const c = mesh(new THREE.CylinderGeometry(0.04, 0.04, 9.8, 6), metal, x / 2, -4.9, z / 2, hang); c.rotation.z = -x * 0.017; c.rotation.x = z * 0.017;
    });
    const plate = new THREE.Group(); plate.position.y = -9.8; hang.add(plate);
    mesh(new THREE.CylinderGeometry(3.2, 2.6, 0.5, 32), metal, 0, 0, 0, plate);
    return { hang, plate };
  });
  const coeur = new THREE.Shape(); coeur.moveTo(0, -1); coeur.bezierCurveTo(-2.2, 0.6, -1, 2.2, 0, 1); coeur.bezierCurveTo(1, 2.2, 2.2, 0.6, 0, -1);
  const cm = new THREE.Mesh(new THREE.ExtrudeGeometry(coeur, { depth: 0.6, bevelEnabled: true, bevelSize: 0.15, bevelThickness: 0.15 }), plastic(0xe85a7a));
  cm.position.set(0, 1.8, 0); cm.scale.setScalar(1.3); sets.plates[1].plate.add(cm); sets.coeur = cm;
  const spot = new THREE.SpotLight(0xfff0dd, 400, 60, 0.5, 0.6, 1.2); spot.position.set(0, 40, 10); spot.target.position.set(0, 6, -2); bal.add(spot, spot.target);
}
// café
const cafe = room('cafe', { wall: 0x6f6a66, wall2: 0x7c7672, floor: floorTex('#3f3a36', '#4a4440', 'tiles') });
{
  windowNight(cafe, 0, 10, -9.9, 14, 8, true);
  mesh(new THREE.CylinderGeometry(2.4, 2.4, 0.3, 32), plastic(0x2e2e33), 0, 4.8, -2, cafe);
  mesh(new THREE.CylinderGeometry(0.25, 0.25, 4.6, 12), plastic(0x2e2e33), 0, 2.4, -2, cafe);
  mesh(new THREE.CylinderGeometry(1.4, 1.6, 0.2, 24), plastic(0x2e2e33), 0, 0.1, -2, cafe);
  [-1, 1].forEach(s => {
    const c = new THREE.Group(); c.position.set(s * 3.9, 0, -2); cafe.add(c);
    mesh(new THREE.CylinderGeometry(1.6, 1.6, 0.3, 24), plastic(0x3b3330), 0, 2.85, 0, c);
    [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(([a, b]) => mesh(new THREE.CylinderGeometry(0.1, 0.1, 2.8, 8), plastic(0x3b3330), a, 1.4, b, c));
  });
  sets.tasses = [-1, 1].map(s => {
    const t = new THREE.Group(); t.position.set(s * 1.2, 4.95, -1.6); cafe.add(t);
    mesh(new THREE.CylinderGeometry(0.45, 0.38, 0.8, 18), plastic(0xffffff), 0, 0.4, 0, t);
    mesh(new THREE.CylinderGeometry(0.75, 0.75, 0.08, 18), plastic(0xffffff), 0, 0.02, 0, t);
    return t;
  });
}
// cuisine : évier ouvert + plaque de cuisson
const cui = room('cuisine', { wall: 0x7d8a8f, wall2: 0x8a979b, floor: floorTex('#5c5550', '#544e49', 'tiles') });
{
  mesh(rbox(24, 5, 4, 0.15), plastic(0x3d4248), 0, 2.5, -7.8, cui);
  mesh(rbox(24.2, 0.4, 4.3, 0.1), plastic(0xd9d6d0), 0, 5.2, -7.8, cui);
  mesh(rbox(5, 4, 0.2, 0.05), plastic(0x23272b), -5, 2.4, -5.7, cui);        // placard ouvert (noir)
  const porte = mesh(rbox(2.4, 4, 0.2, 0.1), plastic(0x3d4248), -8.2, 2.4, -4.6, cui); porte.rotation.y = -1.2;
  const tuyau = new THREE.Mesh(new THREE.TorusGeometry(0.9, 0.18, 10, 20, Math.PI), plastic(0xb5b9bf, { metalness: 0.7 })); tuyau.position.set(-5, 3.2, -6.4); tuyau.rotation.z = Math.PI; cui.add(tuyau);
  mesh(new THREE.CylinderGeometry(0.18, 0.18, 2, 10), plastic(0xb5b9bf, { metalness: 0.7 }), -4.1, 4.2, -6.4, cui);
  const rob = mesh(new THREE.CylinderGeometry(0.12, 0.12, 2.5, 8), plastic(0xc8ccd2, { metalness: 0.8 }), -5, 7.2, -9, cui); rob.rotation.x = 0.6;
  const plaque = mesh(rbox(4.4, 0.15, 3.2, 0.05), plastic(0x111111), 4.5, 5.45, -7.8, cui);
  const pot = new THREE.Group(); pot.position.set(4.5, 5.5, -7.6); cui.add(pot); sets.pot = pot;
  mesh(new THREE.CylinderGeometry(1.4, 1.3, 1.7, 24), plastic(0x1e1f22, { metalness: 0.4 }), 0, 0.85, 0, pot);
  [-1, 1].forEach(s => mesh(rbox(0.7, 0.18, 0.3, 0.08), plastic(0x1e1f22), s * 1.7, 1.5, 0, pot));
  sets.vapeur = [0, 1, 2].map(i => { const v = new THREE.Mesh(new THREE.SphereGeometry(0.5, 10, 8), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.3 })); pot.add(v); return v; });
  const verre = mesh(new THREE.CylinderGeometry(0.4, 0.35, 1.1, 14), plastic(0x9fb2c4, { transparent: true, opacity: 0.6 }), 9, 5.95, -7.6, cui);
  [0, 1].forEach(i => { const b = mesh(new THREE.CylinderGeometry(0.07, 0.07, 1.6, 6), plastic(i ? 0xff8fb2 : 0x8fd1ff), 8.85 + i * 0.25, 6.7, -7.6, cui); b.rotation.z = (i - 0.5) * 0.3; });
  sets.cuiLight = new THREE.PointLight(0xffd8a8, 40, 40, 1.4); sets.cuiLight.position.set(0, 13, 0); cui.add(sets.cuiLight);
}
// salon : mur en cours de peinture + échelle + fauteuil
const sal = room('salon', { wall: 0x7c8291, wall2: 0x868c9b, floor: floorTex('#6d5c4c', '#625243', 'planks') });
{
  const paint = canvasTex(512, 256, (g, w, h, k = 0) => {
    g.fillStyle = '#7c8291'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#e8dccb'; g.fillRect(0, 0, w * (0.35 + 0.4 * k), h);
    g.fillStyle = 'rgba(0,0,0,.05)'; for (let i = 0; i < 30; i++) g.fillRect(((i * 61) % (w * (0.35 + 0.4 * k))), 0, 6, h);
  });
  sets.paint = paint;
  mesh(new THREE.PlaneGeometry(40, 20), new THREE.MeshStandardMaterial({ map: paint, roughness: 0.9 }), 0, 10, -9.97, sal);
  windowNight(sal, -9, 10, -9.9, 6, 7, true);
  const ech = new THREE.Group(); ech.position.set(3, 0, -6); sal.add(ech);
  [-1, 1].forEach(s => { const m = mesh(rbox(0.3, 9, 0.3, 0.1), plastic(0x2c2c2c), s * 1.3, 4.5, 0, ech); m.rotation.x = 0.08; });
  for (let i = 1; i < 6; i++) mesh(rbox(2.6, 0.18, 0.5, 0.05), plastic(0x2c2c2c), 0, i * 1.5, -0.12 * i + 0.3, ech);
  const fau = new THREE.Group(); fau.position.set(-8, 0, -3); fau.rotation.y = 0.5; sal.add(fau);
  mesh(rbox(5, 2.2, 4.6, 0.6), plastic(0x3e4350), 0, 1.6, 0, fau);
  mesh(rbox(5, 4.2, 1.2, 0.6), plastic(0x3e4350), 0, 3.2, -1.8, fau);
  [-1, 1].forEach(s => mesh(rbox(1, 3, 4.6, 0.5), plastic(0x353945), s * 2.6, 2.4, 0, fau));
  const pot = mesh(new THREE.CylinderGeometry(1, 0.9, 1.4, 18), plastic(0x2a2a2a), 6, 0.7, -5.4, sal);
  mesh(rbox(2.8, 0.2, 1.6, 0.05), plastic(0x2a2a2a), 6.5, 0.1, -3.8, sal);
  const sofa = new THREE.Group(); sofa.position.set(8, 0, -6); sal.add(sofa);
  mesh(rbox(9, 2.2, 4, 0.6), plastic(0x40454f), 0, 1.6, 0, sofa); mesh(rbox(9, 3.6, 1.2, 0.6), plastic(0x40454f), 0, 3.4, -1.6, sofa);
}
// balcon au crépuscule
const bc = newSet('balcon');
{
  const sky = canvasTex(512, 512, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#5b6d93'); gr.addColorStop(0.6, '#d9a6a1'); gr.addColorStop(1, '#f4c89a');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 26; i++) { const x = i * 20 - 5, bh = 80 + (i * 53) % 160; g.fillStyle = i % 2 ? '#3d4660' : '#46506c'; g.fillRect(x, h - bh, 22, bh);
      g.fillStyle = '#ffd98a'; for (let j = 0; j < 6; j++) if ((i * 7 + j * 3) % 4 === 0) g.fillRect(x + 5 + (j % 2) * 8, h - bh + 10 + j * 18, 4, 6); }
    for (let i = 0; i < 8; i++) { g.fillStyle = '#6e5f5c'; g.fillRect(i * 70, h - 300 - (i % 3) * 10, 8, 30); }
  });
  const bgm = new THREE.Mesh(new THREE.PlaneGeometry(90, 90), new THREE.MeshBasicMaterial({ map: sky, toneMapped: false })); bgm.position.set(0, 20, -40); bc.add(bgm);
  mesh(rbox(30, 0.6, 14, 0.1), plastic(0x8d8a86), 0, -0.3, 0, bc);
  for (let i = -14; i <= 14; i += 1.2) mesh(new THREE.CylinderGeometry(0.09, 0.09, 4.5, 6), plastic(0x1f1f22), i, 2.25, -6, bc);
  mesh(rbox(30, 0.3, 0.4, 0.1), plastic(0x1f1f22), 0, 4.5, -6, bc);
  mesh(rbox(1.8, 12, 1.8, 0.1), plastic(0x55535a), 14, 6, -4, bc);
}

// ---------- outils de pose
function couchee(f, x, y, z, ry = 0) { place(f, x, y, z, ry); f.root.rotation.x = -Math.PI / 2; }

function figuresLegsReset() { [elle, lui].forEach(f => f.legs.forEach(l => (l.rotation.z = 0))); }

// ---------- scènes
const S = {};
S.a_lit_seule = (u, d, t) => {
  lights({ hemiI: 0.7, keyI: 1.1, hemiCol: 0xc9d4ff, keyPos: [6, 30, 10], exp: 1.0 });
  sets.duvet.visible = false; sets.livreLit0.visible = sets.livreLit1.visible = false;
  // en étoile sur le lit, vue du dessus
  couchee(elle, 0, 3.0, 4.2);
  const s = Math.sin(t * 1.5) * 0.04;
  elle.set({ armL: [0, 1.9 + s], armR: [0, 1.9 - s], legs: [0, 0], face: 'smile', brows: 'neutral', blink: t % 3 < 0.15 });
  elle.legs[0].rotation.z = -0.35; elle.legs[1].rotation.z = 0.35;
  const z = keys(u, [[0, 0], [d, 1]]);
  cam([0, lerp(30, 24, z), -1.5 + 0.01], [0, 3, -1.5], 36, 0, t);
  camera.up.set(0, 0, -1); camera.lookAt(0, 3, -1.5);
};
S.b_lit_deux = (u, d, t) => {
  lights({ hemiI: 0.45, keyI: 0.5, hemiCol: 0x9fb0ff, exp: 1.1 });
  sets.duvet.visible = true; sets.livreLit0.visible = sets.livreLit1.visible = false;
  couchee(elle, -2.0, 2.6, 2.6); couchee(lui, 2.2, 2.6, 2.6);
  const turn = keys(u, [[0, 0], [1.2, 1]]);
  elle.root.rotation.z = turn * 0.45; // se détourne
  elle.set({ head: [0, 0, turn * -0.6], face: 'flat', brows: 'worried', blink: blink(t) });
  lui.set({ head: [0, 0, 0.3], face: 'smile', blink: true });
  cam([0, 25, 11], [0, 3, -3.5], 38, 0, t);
};
S.c_bain = (u, d, t) => {
  lights({ hemiI: 0.55, keyI: 0.5, hemiCol: 0xffd9b0, exp: 1.05 });
  place(elle, 0.5, 0.5, -4.8, 0);
  elle.set({ ...SIT, armL: [-1.1, -0.2], armR: [-1.1, 0.2], head: [0.3, 0, 0.1], face: 'smile', blink: blink(t) });
  const b = sets.livreBain || (sets.livreBain = (() => { const g = book(0x2b2b33, 1.6, 0.3, 2.2); scene.add(g); return g; })());
  b.visible = true; b.position.set(0.5, 5.3, -2.6); b.rotation.set(1.45, 0, 0);
  const z = keys(u, [[0, 0], [d, 1]]);
  cam([lerp(5, 3, z), lerp(10, 9, z), lerp(10, 8, z)], [0.5, 5.2, -3.8], 36, 0, t);
};
S.d_balance = (u, d, t) => {
  lights({ hemiI: 0.4, keyI: 0.6, exp: 1.1, env: 0.3 });
  const tilt = Math.sin(u * 2.2) * 0.12 * Math.exp(-u * 0.4);
  sets.beam.rotation.z = tilt;
  sets.plates.forEach(p => (p.hang.rotation.z = -tilt));
  const pl = sets.plates[0].plate;
  const wp = new THREE.Vector3(); pl.getWorldPosition(wp);
  scene.updateMatrixWorld(true); pl.getWorldPosition(wp);
  place(elle, wp.x, wp.y - 2.55, wp.z - 0.3, 0.4);
  elle.set({ ...SIT, armL: [-0.3, 0.2], armR: [-0.3, 0.2], head: [0.1, 0.5, 0], face: 'smile', blink: blink(t) });
  cam([0, 10, 34], [0, 9, -2], 40, 0, t);
};
S.e_cafe_seule = (u, d, t) => {
  lights({ hemiI: 0.9, keyI: 1.1, keyPos: [0, 25, -20], exp: 1.0 });
  place(elle, -3.9, 0.05, -2, Math.PI / 2 - 0.45);
  elle.set({ ...SIT, armR: [-1.4 + Math.max(0, Math.sin(u * 2)) * -0.4, 0.3], armL: [-1.2, 0.1], head: [0.05, 0.2, 0], face: 'smile', blink: blink(t) });
  sets.tasses[1].visible = false;
  cam([1.5, 7.6, 10], [-3.2, 6.2, -2], 36 + punch(u, 4), 0, t);
};
S.f_evier = (u, d, t) => {
  lights({ hemiI: 0.75, keyI: 1.0, exp: 1.05 });
  place(elle, -4.6, 0, -2.4, Math.PI);
  elle.legs[0].rotation.x = -1.4; // à genoux
  elle.root.position.y = -0.4;
  const tourne = Math.sin(u * 9) * 0.25;
  elle.set({ legs: [-1.5, 0.1], armR: [-1.7 + tourne, 0.0], armL: [-0.9, 0.1], head: [0.1, 0, 0], face: 'flat', brows: 'neutral', blink: blink(t) });
  if (!sets.cle) { const c = new THREE.Group(); mesh(rbox(0.25, 1.8, 0.15, 0.05), plastic(0xc8ccd2, { metalness: 0.8 }), 0, 0, 0, c); mesh(new THREE.TorusGeometry(0.35, 0.12, 8, 16, 4.5), plastic(0xc8ccd2, { metalness: 0.8 }), 0, 1.0, 0, c); sets.cle = c; }
  elle.arms[1].userData.hand.add(sets.cle); sets.cle.position.set(0, -0.4, 0.5); sets.cle.rotation.set(1.2, 0, 0);
  cam([2.5, 6.5, 6.5], [-4.8, 4, -3.6], 36, 0, t);
};
S.g_peinture = (u, d, t) => {
  lights({ hemiI: 0.95, keyI: 1.4, keyPos: [-20, 24, 10] });
  sets.paint.redraw(clamp(u / d));
  place(elle, 3, 3.0, -5.2, Math.PI);
  const roll = Math.sin(u * 4);
  elle.set({ legs: [0, -0.5], armR: [-2.8 + roll * 0.35, -0.1], armL: [-0.3, 0.3], head: [-0.3, 0, 0], face: 'smile', blink: blink(t) });
  if (!sets.rouleau) { const r = new THREE.Group(); mesh(new THREE.CylinderGeometry(0.06, 0.06, 2.2, 6), plastic(0x222222), 0, 0, 0, r); const c = mesh(new THREE.CylinderGeometry(0.4, 0.4, 1.6, 14), plastic(0xe8dccb), 0, 1.3, 0, r); c.rotation.z = Math.PI / 2; sets.rouleau = r; }
  elle.arms[1].userData.hand.add(sets.rouleau); sets.rouleau.position.set(0, -0.3, 0.3); sets.rouleau.rotation.set(1.4, 0, 0);
  cam([lerp(-2, 1, u / d), 9, 14], [1, 8, -6], 38, 0, t);
};
S.h_main_vide = (u, d, t) => {
  lights({ hemiI: 0.35, keyI: 0.35, hemiCol: 0x8fa2ff, exp: 1.15 });
  sets.lampe0.intensity = 6; sets.lampe1.intensity = 0;
  sets.duvet.visible = true; sets.livreLit0.visible = sets.livreLit1.visible = false;
  couchee(elle, -2.8, 2.6, 2.6);
  elle.root.rotation.z = -0.4;
  const reach = keys(u, [[0, 0], [1.2, 1]]);
  elle.set({ armL: [0, lerp(0.2, 1.4, reach)], head: [0, 0, 0.4], face: 'sad', brows: 'sad', blink: blink(t) });
  cam([2, 16, 7], [-1.2, 3.2, -4.5], 36, 0, t);
};
S.i_liberte = (u, d, t) => {
  lights({ hemiI: 1.0, keyI: 1.5, keyPos: [-20, 24, 10], exp: 1.1 });
  sets.paint.redraw(1);
  place(elle, 0, Math.max(0, Math.sin(u * 3)) * 0.25, 0, Math.sin(u * 1.5) * 0.5);
  const up = keys(u, [[0, 0], [0.8, 1]]);
  elle.set({ armL: [-lerp(0.2, 2.9, up), 0.3 + Math.sin(u * 3) * 0.2], armR: [-lerp(0.2, 2.9, up), 0.3 + Math.cos(u * 3) * 0.2], head: [-0.3 * up, 0, Math.sin(u * 2) * 0.1], legs: [Math.sin(u * 3) * 0.2, -Math.sin(u * 3) * 0.2], face: 'smile', big: true, blink: true });
  const k = keys(u, [[0, 0], [d, 1]]);
  cam([lerp(6, 2, k), lerp(5, 6, k), lerp(20, 15, k)], [0, 5, 0], 38, 0, t);
};
S.j_cafe_rencontre = (u, d, t) => {
  lights({ hemiI: 0.9, keyI: 1.1, keyPos: [0, 25, -20] });
  sets.tasses[1].visible = true;
  place(elle, -3.9, 0.05, -2, Math.PI / 2 - 0.35); place(lui, 3.9, 0.05, -2, -Math.PI / 2 + 0.35);
  const hes = u > 1.4;
  elle.set({ ...SIT, armL: [-1.2, 0.1], armR: [hes ? -1.0 : -1.3, 0.1], head: [hes ? 0.25 : 0, hes ? 0.4 : 0, 0], face: hes ? 'flat' : 'smile', brows: hes ? 'worried' : 'up', blink: blink(t) });
  lui.set({ ...SIT, armL: [-1.25, 0.1], armR: [-1.25, 0.1], head: [0, -0.1, 0.08], face: 'smile', big: true, blink: blink(t, 1) });
  dom.fx.innerHTML = u > 1.6 && u < 3.2 ? `<div style="position:absolute;left:330px;top:420px;font-size:${80 + 20 * Math.abs(Math.sin(t * 8))}px">🤍</div>` : '';
  if (u < 3.2) cam([0, 8.5, 21], [0, 6, -2], 36 + punch(u, 4), 0, t);
  else cam([2.5, 7.4, 7.5], [-3.9, 7.0, -2], 32, 0, t);
};
S.k_brosse = (u, d, t) => {
  lights({ hemiI: 0.7, keyI: 0.9, exp: 1.05 });
  place(elle, 6, 0, -3.2, 0.2);
  elle.set({ armR: [-2.0, 0.25], armL: [-0.2, 0.1], head: [0.2, 0.1, 0], face: 'flat', brows: 'sad', blink: blink(t) });
  cam([4.5, 7.8, 8.5], [6, 7.0, -3.2], 34, 0, t);
  if (!sets.brosse) { sets.brosse = mesh(new THREE.CylinderGeometry(0.08, 0.08, 1.8, 6), plastic(0x8fd1ff), 0, 0, 0); }
  elle.arms[1].userData.hand.add(sets.brosse); sets.brosse.visible = true; sets.brosse.position.set(0, -0.6, 0.4); sets.brosse.rotation.set(0.3, 0, 0);
};
S.l_balcon = (u, d, t) => {
  lights({ hemiI: 0.9, keyI: 1.3, keyCol: 0xffc9a0, keyPos: [-10, 10, -30], hemiCol: 0xffd8c8, exp: 1.05 });
  place(elle, 2, 0, -3.5, Math.PI - 1.0);
  elle.set({ armL: [-1.5, -0.2], armR: [-1.5, 0.2], head: [-0.15, 0.4, 0], face: 'smile', blink: blink(t) });
  if (!sets.plaid) { sets.plaid = mesh(new THREE.CylinderGeometry(1.7, 2.0, 4.0, 20, 1, true, 0, Math.PI * 1.6), plastic(0x8c8f99, { side: THREE.DoubleSide, roughness: 0.8 }), 0, 0, 0); scene.add(sets.plaid); }
  sets.plaid.visible = false;
  if (!sets.mug) { const m = new THREE.Group(); mesh(new THREE.CylinderGeometry(0.45, 0.4, 0.9, 16), plastic(0xd9c9b0), 0, 0, 0, m); sets.mug = m; }
  elle.arms[1].userData.hand.add(sets.mug); sets.mug.visible = true; sets.mug.position.set(0, -0.5, 0.5);
  const k = keys(u, [[0, 0], [d, 1]]);
  cam([lerp(9, 7, k), 7.6, lerp(6, 4.5, k)], [1.5, 6.8, -4.5], 36, 0, t);
};
S.m_cuisine_deux = (u, d, t) => {
  lights({ hemiI: 1.0, keyI: 1.2 });
  sets.vapeur.forEach((v, i) => { const k = ((u * 0.6 + i / 3) % 1); v.position.set(Math.sin(i * 2 + u) * 0.4, 2 + k * 3, 0); v.material.opacity = 0.35 * (1 - k); v.scale.setScalar(0.6 + k); });
  place(elle, 2.6, 0, -4.4, 0.25); place(lui, 6.4, 0, -4.4, -0.25);
  elle.set({ armR: [-1.0, -0.4], armL: [-0.3, 0.1], head: [0.1, -0.5, 0], face: 'smile', big: true, blink: blink(t) });
  lui.set({ armL: [-1.0, -0.4], armR: [-0.3, 0.1], head: [0.1, 0.5, 0], face: 'smile', big: true, blink: blink(t, 1) });
  elle.root.rotation.y = Math.PI + 0.25; lui.root.rotation.y = Math.PI - 0.25;
  cam([4.5, 9, 6.5], [4.5, 6.5, -5.5], 38, 0, t);
  elle.root.rotation.y = 0.35; lui.root.rotation.y = -0.35;
};
S.n_lit_lecture = (u, d, t) => {
  lights({ hemiI: 0.6, keyI: 0.7, hemiCol: 0xffe1c4, exp: 1.05 });
  sets.lampe0.intensity = 22; sets.lampe1.intensity = 22;
  sets.duvet.visible = true;
  place(elle, -2.8, 0.75, -6.2, 0); place(lui, 2.8, 0.75, -6.2, 0);
  elle.set({ ...SIT, armL: [-1.3, -0.1], armR: [-1.3, 0.1], head: [0.3, 0.1, 0], face: 'smile', blink: blink(t) });
  lui.set({ ...SIT, armL: [-1.3, -0.1], armR: [-1.3, 0.1], head: [0.3, -0.1, 0], face: 'smile', blink: blink(t, 1) });
  [elle, lui].forEach((f, i) => { const b = sets['livreLit' + i]; b.visible = true; f.arms[1].userData.hand.add(b); b.position.set(-0.7, -0.4, 0.9); b.rotation.set(0.9, 0, 0); });
  cam([0, 12, 10], [0, 6, -4], 38, 0, t);
  // fin : petit carton
  const e = u - (d - 1.6);
  if (e > 0) {
    dom.end.style.display = 'flex';
    document.getElementById('logo').innerHTML = 'Et toi, tu te<br>reconnais ? 🤍';
    document.getElementById('tag').textContent = 'Psycho en 1 minute';
    document.getElementById('sub').textContent = 'Abonne-toi pour la suite';
    document.getElementById('logo').style.transform = `scale(${backOut(e / 0.4)})`;
    document.getElementById('tag').style.transform = `scale(${backOut((e - 0.2) / 0.4)}) rotate(-3deg)`;
    dom.vig.style.opacity = 1;
  }
};

run(S, {
  reset: (t) => {
    camera.up.set(0, 1, 0);
    figuresLegsReset();
    sets.lampe0.intensity = 18; sets.lampe1.intensity = 18;
    ['livreBain', 'plaid', 'brosse', 'mug'].forEach(k => sets[k] && (sets[k].visible = false));
    if (sets.livreLit0) [0, 1].forEach(i => { ch.add(sets['livreLit' + i]); sets['livreLit' + i].position.set(-3 + i * 6, 3.75, -1); sets['livreLit' + i].rotation.set(0, 0, 0); });
    const sc = TL.scenes.find(s => t >= s.start && t < s.start + s.dur) || TL.scenes[TL.scenes.length - 1];
    const SETOF = { a_lit_seule: 'chambre', b_lit_deux: 'chambre', c_bain: 'sdb', d_balance: 'balance', e_cafe_seule: 'cafe', f_evier: 'cuisine', g_peinture: 'salon',
      h_main_vide: 'chambre', i_liberte: 'salon', j_cafe_rencontre: 'cafe', k_brosse: 'cuisine', l_balcon: 'balcon', m_cuisine_deux: 'cuisine', n_lit_lecture: 'chambre' };
    for (const k of ['chambre', 'sdb', 'balance', 'cafe', 'cuisine', 'salon', 'balcon']) sets[k].visible = k === SETOF[sc.id];
  },
});
