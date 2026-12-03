// Vidéo « Les 7 niveaux de manipulation » (partie 1 : niveaux 1 à 4)
// Scène sombre bordeaux, projecteurs, escalier à 7 marches ; figurines plastique : la cible (menthe) et le manipulateur (sombre).
import {
  THREE, TL, clamp, lerp, ease, easeOut, backOut, keys, plastic, matte, glow, mesh, rbox, canvasTex, newSet,
  figure, place, cam, lights, talk, blink, dom, capOpts, sceneOf, linesOf, run, scene, camera, renderer,
} from '../engine.js';

renderer.shadowMap.enabled = false; // rendu léger : ombres « pastilles » à la place

// ------------------------------------------------------------------ style DOM
capOpts.words = 6;
const css = document.createElement('style');
css.textContent = `
#vignette{background:radial-gradient(ellipse at 50% 40%, rgba(0,0,0,0) 45%, rgba(0,0,0,.6) 100%)}
#cap{top:1150px;font-size:38px;-webkit-text-stroke:6px #12040a;line-height:1.1}
#cap span.on{color:#ff5a6e}
#title{top:95px;padding:0 44px;font:800 44px/1.08 Baloo,sans-serif;color:#fff;text-align:center}
#title small{display:block;font-size:30px;font-weight:700;color:#e9d6da;margin-top:6px}
#title r{color:#ff3b55} #title i{font-style:italic;font-weight:700;color:#f3dfe3}
#hook{top:330px;left:40px;right:auto;text-align:left;font:800 20px Baloo,sans-serif;color:#ff6b7e;letter-spacing:1px;-webkit-text-stroke:0}
#hook .dots{display:flex;gap:6px;margin-top:4px}
#hook .dots b{width:16px;height:6px;border-radius:3px;background:#4a2630}
#hook .dots b.on{background:#ff3b55}
#fx{top:0;height:100%;font-family:Baloo,sans-serif}
.lab{position:absolute;left:0;right:0;text-align:center;font:800 24px Baloo;color:#ffbe55;letter-spacing:1px}
.panel{position:absolute;border:3px solid #ff3b55;border-radius:22px;background:rgba(30,6,14,.75);box-shadow:0 0 30px rgba(255,59,85,.35)}
.tile{position:absolute;width:120px;height:100px;border-radius:18px;border:4px solid;display:flex;flex-direction:column;align-items:center;justify-content:center;font:800 50px Baloo;background:rgba(20,4,10,.8)}
.tile small{font-size:16px;letter-spacing:1px;color:#ddd}
.bub{position:absolute;padding:8px 20px 4px;border-radius:24px;background:#fff;color:#2a0a12;font:800 28px Baloo;box-shadow:0 6px 0 rgba(0,0,0,.35);white-space:nowrap}
.bar{position:absolute;bottom:0;width:130px;border-radius:12px 12px 0 0}
.barl{position:absolute;width:200px;text-align:center;font:800 22px Baloo;color:#ddd}
.stamp{position:absolute;border:6px solid #e0243c;color:#e0243c;font:800 46px Baloo;padding:4px 18px 0;border-radius:10px;transform:rotate(-12deg)}
#big{top:520px;left:0;right:0;font-size:260px;color:#ff3b55;text-shadow:0 0 40px #ff3b55,0 10px 0 #5a0c18}
#end{justify-content:flex-start;padding-top:200px;box-sizing:border-box}
#logo{margin-top:0;font-size:84px;line-height:1;-webkit-text-stroke:10px #12040a;text-shadow:0 10px 0 #12040a;color:#fff}
#logo i{color:#ff3b55}
#tag{background:#ff3b55;color:#fff;font-size:44px}
#sub{bottom:300px}
`;
document.head.appendChild(css);

// ------------------------------------------------------------------ décor : scène sombre
const stage = newSet('scene');
{
  const bg = canvasTex(512, 512, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#120307'); gr.addColorStop(0.55, '#3a0b18'); gr.addColorStop(1, '#1c050c');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = '#16040a';
    for (let i = 0; i < 30; i++) { const x = i * 18, bh = 50 + (i * 47) % 110; g.fillRect(x, h - 90 - bh, 16, bh + 90); }
    g.fillStyle = 'rgba(255,90,110,.08)'; for (let i = 0; i < 40; i++) g.fillRect((i * 97) % w, h - 140 - (i * 31) % 90, 3, 4);
  });
  const back = new THREE.Mesh(new THREE.PlaneGeometry(110, 80), new THREE.MeshBasicMaterial({ map: bg, toneMapped: false }));
  back.position.set(0, 22, -22); stage.add(back);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(120, 80), matte(0x1a070d, { roughness: 0.4, metalness: 0.2 }));
  fl.rotation.x = -Math.PI / 2; fl.position.z = 10; stage.add(fl);
  const coneMat = new THREE.MeshBasicMaterial({ color: 0xff2a4a, transparent: true, opacity: 0.09, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false });
  [[-9, -0.15], [0, 0], [9, 0.15]].forEach(([x, r]) => {
    const c = new THREE.Mesh(new THREE.ConeGeometry(8, 60, 32, 1, true), coneMat); c.position.set(x, 30, -4); c.rotation.z = r; stage.add(c);
    const pool = new THREE.Mesh(new THREE.CircleGeometry(7.5, 40), new THREE.MeshBasicMaterial({ color: 0xff3355, transparent: true, opacity: 0.16, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }));
    pool.rotation.x = -Math.PI / 2; pool.position.set(x - r * 50, 0.02, -4); stage.add(pool);
  });
  const rim = new THREE.PointLight(0xff3050, 60, 60, 1.2); rim.position.set(0, 18, -10); stage.add(rim);
}
// escalier à 7 marches
const STEP_W = 2.4, STEP_H = 1.5;
const stepX = i => -7.2 + (i - 1) * STEP_W;
const stairs = new THREE.Group(); stage.add(stairs);
const steps = [];
for (let i = 1; i <= 7; i++) {
  const h = STEP_H * i;
  const m = mesh(rbox(STEP_W - 0.15, h, 3, 0.12), plastic(0x2a1218), stepX(i), h / 2, -2, stairs);
  const num = canvasTex(64, 64, (g, w, hh, on = 0) => { g.clearRect(0, 0, w, hh); g.fillStyle = on ? '#2a0a12' : '#b88a92'; g.font = '800 44px Baloo'; g.textAlign = 'center'; g.fillText(String(i), w / 2, 48); });
  const p = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 1.1), new THREE.MeshBasicMaterial({ map: num, transparent: true, toneMapped: false }));
  p.position.set(stepX(i), 0.8, -0.48); stairs.add(p);
  steps.push({ m, num, on: -1 });
}
function setSteps(n, col = 0xf2b84b) {
  steps.forEach((s, k) => {
    const on = k + 1 <= n ? 1 : 0;
    s.m.material = plastic(k + 1 === n ? col : k + 1 < n ? 0x7a5a2a : 0x2a1218, k + 1 === n ? { emissive: col, emissiveIntensity: 0.25 } : {});
    if (s.on !== on) { s.num.redraw(on); s.on = on; }
  });
}
// accessoires
const can = new THREE.Group();
mesh(new THREE.CylinderGeometry(0.42, 0.42, 1.2, 18), plastic(0xd8202f), 0, 0, 0, can);
mesh(new THREE.CylinderGeometry(0.36, 0.42, 0.08, 18), plastic(0xc8ccd2, { metalness: 0.7 }), 0, 0.62, 0, can);
scene.add(can);
const cup = new THREE.Group();
mesh(new THREE.CylinderGeometry(0.45, 0.36, 0.9, 16), plastic(0xf4efe6), 0, 0, 0, cup);
mesh(new THREE.CylinderGeometry(0.47, 0.47, 0.15, 16), plastic(0x6b3e26), 0, 0.5, 0, cup);
scene.add(cup);
const bigBox = mesh(rbox(2.6, 2.0, 2.0, 0.12), plastic(0xa86f3a), 0, 0, 0); scene.add(bigBox);
const debts = []; for (let i = 0; i < 6; i++) { const b = mesh(rbox(2.2, 0.75, 1.6, 0.1), plastic(i % 2 ? 0xd9963a : 0xc4822c), 0, 0, 0); scene.add(b); debts.push(b); }
const bulb = new THREE.Group();
bulb.add(new THREE.Mesh(new THREE.SphereGeometry(0.75, 20, 14), glow(0xffd36b)));
mesh(new THREE.CylinderGeometry(0.35, 0.3, 0.5, 12), plastic(0x9a9a9a, { metalness: 0.6 }), 0, -0.8, 0, bulb);
const bulbLight = new THREE.PointLight(0xffc860, 0, 14, 1.5); bulb.add(bulbLight);
scene.add(bulb);
const strings = []; for (let i = 0; i < 3; i++) { const s = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 30, 5), glow(0xd9b8c0)); scene.add(s); strings.push(s); }
const blobs = [0, 1].map(() => { const b = new THREE.Mesh(new THREE.CircleGeometry(1.3, 24), new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.45, depthWrite: false })); b.rotation.x = -Math.PI / 2; scene.add(b); return b; });
const warm = new THREE.PointLight(0xff9a40, 0, 30, 1.3); warm.position.set(0, 9, 6); scene.add(warm);

// personnages
const cible = figure({ skin: 0xf2cdb0, shirt: 0x3fe3a4, pants: 0x25a877, hair: 0x2a1c16, style: 'pony', cheeks: true, shoes: 0x1d6e52 });
const manip = figure({ skin: 0xd9ad8c, shirt: 0x3b2a40, pants: 0x231a29, hair: 0x0e0a0c, style: 'short', shoes: 0x111111 });

// ------------------------------------------------------------------ outils
const R = (id, i) => linesOf(id)[i].start - sceneOf(id).start; // début de la réplique i (temps local)
function lineIdx(id, u) { const L = linesOf(id), s0 = sceneOf(id).start; let k = 0; L.forEach((l, i) => { if (u >= l.start - s0 - 0.05) k = i; }); return k; }
function title(id, u, arr) { // arr[i] = html affiché à partir de la réplique i (null = garder le précédent)
  const k = lineIdx(id, u); let h = '', from = 0;
  for (let i = 0; i <= k; i++) if (arr[i] != null) { h = arr[i]; from = i; }
  const st = from === 0 ? 0 : R(id, from);
  const a = clamp((u - st) / 0.25);
  dom.title.innerHTML = `<div style="opacity:${a};transform:translateY(${(1 - easeOut(a)) * 20}px)">${h}</div>`;
}
function banner(n) {
  dom.hook.innerHTML = `NIVEAU ${n}<div class="dots">${[1, 2, 3, 4, 5, 6, 7].map(i => `<b class="${i <= n ? 'on' : ''}"></b>`).join('')}</div>`;
}
const fx = [];
const add = h => fx.push(h);
const pop = (u, s, d = 0.35) => backOut((u - s) / d);
function at(x, y, inner, sc = 1, extra = '') { return `<div style="position:absolute;left:${x}px;top:${y}px;transform:translate(-50%,-50%) scale(${sc});${extra}">${inner}</div>`; }
function bars(u, s0, items, H0 = 260, y0 = 800) { // items: [label, value(0..1), color, top-label]
  const n = items.length, gap = 220, x0 = 360 - (n - 1) * gap / 2;
  return items.map(([lab, v, col, tl], i) => {
    const k = easeOut((u - s0 - i * 0.25) / 0.9);
    const h = Math.max(0, k) * v * H0, x = x0 + i * gap;
    return `<div class="bar" style="left:${x - 65}px;top:${y0 - h}px;height:${h}px;background:${col}"></div>
      <div class="barl" style="left:${x - 100}px;top:${y0 + 10}px">${lab}</div>
      <div class="barl" style="left:${x - 100}px;top:${y0 - h - 44}px;color:${col};font-size:30px;opacity:${clamp(k * 2 - 1)}">${tl}</div>`;
  }).join('') + `<div style="position:absolute;left:120px;right:120px;top:${y0}px;height:3px;background:#5a2a34"></div>`;
}
function stdCam(t, z = 44, ly = 11, x = 0) { cam([x, 4.5, z], [x, ly, 0], 40, 0, t); }
function onStep(f, n, u, from = n - 1, hopAt = 0.2) {
  const k = clamp((u - hopAt) / 0.5);
  const x = lerp(from > 0 ? stepX(from) : stepX(1) - 3, stepX(n), ease(k));
  const y0 = from > 0 ? STEP_H * from : 0, y1 = STEP_H * n;
  const y = lerp(y0, y1, k) + Math.sin(Math.PI * k) * 2.2;
  place(f, x, y, -1.6, 0); f.root.scale.setScalar(0.55);
  f.set({ armL: [k > 0 && k < 1 ? -2.4 : 0, 0.2], armR: [k > 0 && k < 1 ? -2.4 : 0, 0.2], face: 'smile', blink: false });
}
function duo(t, { mx = -3.4, cx = 3.4, mry = 0.55, cry = -0.55 } = {}) {
  place(manip, mx, 0, 0, mry); place(cible, cx, 0, 0, cry);
  blobs[0].visible = blobs[1].visible = true;
  blobs[0].position.set(mx, 0.03, 0); blobs[1].position.set(cx, 0.03, 0);
}
function solo(f, x = 0, ry = 0) { place(f, x, 0, 0, ry); blobs[0].visible = true; blobs[0].position.set(x, 0.03, 0); }
function hand(f, side, obj, pos = [0, -0.55, 0.45]) { f.arms[side].userData.hand.add(obj); obj.visible = true; obj.position.set(...pos); obj.rotation.set(0, 0, 0); }
function lvlTitle(n, name) {
  return (u, d, t) => {
    const id = ['', 'n1_titre', 'n2_titre', 'n3_titre', 'n4_titre'][n];
    stairs.visible = true; setSteps(n);
    onStep(cible, n, u, n - 1, 0.25);
    dom.title.innerHTML = `<div style="transform:scale(${backOut(u / 0.4)});font-size:76px;line-height:1"><r>NIVEAU ${n} :</r><br>${name}</div>`;
    banner(n);
    stdCam(t, lerp(46, 43, u / d), 9.5);
    dom.flash.style.opacity = u < 0.15 ? 0.5 * (1 - u / 0.15) : 0;
  };
}
const talkFace = (t) => ({ talk: talk('MANIP', t) });

// ------------------------------------------------------------------ scènes
const S = {};
S.intro1 = (u, d, t) => {
  stairs.visible = true;
  const n = u < R('intro1', 1) ? 1 : 2;
  setSteps(n);
  onStep(cible, n, u, n === 1 ? 0 : 1, n === 1 ? 0.2 : R('intro1', 1) + 0.3);
  title('intro1', u, ['Il existe <r>7 NIVEAUX</r><br>de manipulation', 'Il existe <r>7 NIVEAUX</r><br>de manipulation<small>…et on n\'en repère que les 2 premiers</small>']);
  add(`<div class="lab" style="top:470px">LES 7 NIVEAUX DE MANIPULATION</div>`);
  // points d'interrogation sur les marches 3 à 7
  if (u > R('intro1', 1) + 0.6) for (let i = 3; i <= 7; i++) add(at(360 + (stepX(i) / 9) * 360, 1000 - i * 52, `<span style="font:800 40px Baloo;color:#ff3b55;opacity:.8">?</span>`, pop(u, R('intro1', 1) + 0.6 + i * 0.08)));
  stdCam(t, lerp(48, 44, u / d), 9.5);
};
S.intro2 = (u, d, t) => {
  const k = lineIdx('intro2', u);
  title('intro2', u, ['Au-delà, ça ne ressemble<br>même plus <r>à de la manipulation</r>', '<i>On dirait de l\'amitié…<br>on dirait de l\'amour…</i>', '…ou même<br><r>TA PROPRE IDÉE.</r>']);
  if (k === 0) { solo(cible, 0); cible.set({ face: 'smile', head: [0, 0.2, 0], blink: blink(t) }); manip.root.visible = false; }
  else if (k === 1) {
    duo(t, { mx: -1.8, cx: 1.8, mry: 0.4, cry: -0.4 });
    manip.set({ armR: [-0.4, 1.6], face: 'smile', big: true, brows: 'smug', blink: blink(t) });
    cible.set({ armL: [-0.3, 1.2], face: 'smile', big: true, blink: blink(t, 1) });
    for (let i = 0; i < 4; i++) { const s = R('intro2', 1) + i * 0.35; const k2 = (u - s) % 2.2; if (u > s) add(at(260 + i * 70, 760 - k2 * 120, '<span style="font-size:54px">❤️</span>', backOut(k2 * 3), `opacity:${1 - k2 / 2.2}`)); }
  } else {
    solo(cible, 0);
    cible.set({ face: 'smile', big: true, brows: 'up', armR: [-2.6, 0.3], head: [-0.15, 0, 0], blink: blink(t) });
    bulb.visible = true; const s = pop(u, R('intro2', 2), 0.4);
    bulb.position.set(0, 10.2 + Math.sin(t * 3) * 0.15, 0); bulb.scale.setScalar(Math.max(0.01, s)); bulbLight.intensity = 30 * clamp(s);
    add(`<div class="lab" style="top:560px;opacity:${clamp(s)}">TA PROPRE IDÉE ?</div>`);
  }
  stdCam(t, 40, 9.5);
};
S.intro3 = (u, d, t) => {
  const k = lineIdx('intro3', u);
  title('intro3', u, ['C\'est pour ça que les niveaux du haut sont <r>si dangereux</r>', 'Le jour où tu t\'en rends compte, ça dure<br><r>DEPUIS DES MOIS.</r>']);
  solo(cible, 1.5);
  const sway = Math.sin(t * 2) * 0.25;
  cible.set({ armL: [-0.4 + sway, 0.6], armR: [-0.4 - sway, 0.6], head: [0, sway * 0.5, sway * 0.3], legs: [sway * 0.3, -sway * 0.3], face: k ? 'o' : 'flat', brows: 'worried', blink: blink(t) });
  // fils de marionnette
  const tops = [[1.5 - 2.2, 7.0], [1.5, 9.6], [1.5 + 2.2, 7.0]];
  strings.forEach((s, i) => { s.visible = true; s.position.set(tops[i][0], tops[i][1] + 15, 0.3); });
  if (k >= 1) {
    const m = Math.min(4, 1 + Math.floor((u - R('intro3', 1)) / 0.6));
    add(at(190, 660, `<div style="width:150px;border-radius:18px;overflow:hidden;background:#fff;box-shadow:0 10px 30px rgba(0,0,0,.5)"><div style="background:#e0243c;color:#fff;font:800 22px Baloo;padding:4px 0 0">MOIS</div><div style="font:800 96px/1.1 Baloo;color:#2a0a12">${m}</div></div>`, pop(u, R('intro3', 1))));
  }
  stdCam(t, 40, 9.5);
};
S.intro4 = (u, d, t) => {
  const k = lineIdx('intro4', u);
  title('intro4', u, ['Tu vas apprendre à reconnaître<br><r>LES 7 NIVEAUX</r>', 'et <r>L\'UNIQUE QUESTION</r><br>qui te protège de chacun', 'On commence par<br>le plus facile à repérer.']);
  const cols = ['#ffbe55', '#ffbe55', '#ffbe55', '#3fe3a4', '#6a8cff', '#b07bff', '#ff3b55'];
  if (k < 2) for (let i = 0; i < 7; i++) {
    const x = i < 4 ? 150 + i * 140 : 220 + (i - 4) * 140, y = i < 4 ? 520 : 650;
    add(`<div class="tile" style="left:${x - 60}px;top:${y - 50}px;border-color:${cols[i]};color:${cols[i]};transform:scale(${pop(u, 0.2 + i * 0.12)})">${i + 1}<small>NIVEAU</small></div>`);
  }
  if (k === 1) add(at(360, 840, `<svg width="150" height="170" viewBox="0 0 150 170"><path d="M75 8 L140 32 L132 100 Q110 150 75 165 Q40 150 18 100 L10 32 Z" fill="#2a0a12" stroke="#ffbe55" stroke-width="8"/><text x="75" y="112" text-anchor="middle" font-family="Baloo" font-weight="800" font-size="80" fill="#ffbe55">?</text></svg>`, pop(u, R('intro4', 1))));
  if (k === 2) { stairs.visible = true; setSteps(1); onStep(cible, 1, u - R('intro4', 2), 0, 0.2); }
  if (k < 2) { solo(cible, 0); cible.set({ face: 'smile', brows: 'up', blink: blink(t) }); cible.root.position.x = 3.5; blobs[0].position.x = 3.5; }
  stdCam(t, 42, k === 2 ? 9.5 : 10);
};

// ---- niveau 1
S.n1_titre = lvlTitle(1, 'LA FLATTERIE');
S.n1_ex = (u, d, t) => {
  banner(1);
  const k = lineIdx('n1_ex', u);
  title('n1_ex', u, ['<i>« Tu es tellement intelligent… »</i>', '<i>« Il n\'y a qu\'à toi que je peux en parler… »</i>', '<i>« Quelqu\'un d\'aussi doué que toi… »</i>']);
  duo(t);
  manip.set({ armR: [-1.0 + Math.sin(t * 5) * 0.2 * (talk('MANIP', t) > 0.1), -0.3], armL: [-0.2, 0.1], face: 'smile', brows: 'smug', ...talkFace(t), blink: blink(t) });
  cible.set({ face: 'smile', big: k > 0, brows: 'up', head: [0, 0, 0.1 * k], blink: blink(t, 1) });
  const quotes = ['« T\'es tellement intelligent »', '« Y\'a qu\'à toi que j\'en parle »', '« Toi, tu règles ça en 5 min »'];
  for (let i = 0; i <= k; i++) add(at(300, 520 + i * 80, `<div class="bub" style="position:static">${quotes[i]}</div>`, pop(u, R('n1_ex', i)), `opacity:${i === k ? 1 : 0.45}`));
  stdCam(t, 40, 10);
};
S.n1_def = (u, d, t) => {
  banner(1);
  const k = lineIdx('n1_def', u);
  title('n1_def', u, ['La manipulation<br>par <r>les compliments</r>', 'La plus vieille ruse du monde…<small>et tout le monde s\'en croit immunisé</small>', 'Compliment trop gros ?<br><r>Tu lèves les yeux au ciel.</r> 🙄']);
  if (k < 2) add(`<div class="panel" style="left:110px;top:520px;width:500px;height:160px;transform:scale(${pop(u, 0.2)})"><div style="display:flex;height:100%;align-items:center;justify-content:center;gap:24px;font:800 30px Baloo;color:#ffbe55">COMPLIMENTS <span style="color:#fff">→</span> <span style="color:#ff3b55">MANIPULATION</span></div></div>`);
  duo(t);
  const roll = k === 2 ? clamp((u - R('n1_def', 2)) / 0.4) : 0;
  manip.set({ armR: [-1.1, -0.2], face: 'smile', brows: 'smug', blink: blink(t) });
  cible.set({ face: k === 2 ? 'flat' : 'smile', brows: k === 2 ? 'smug' : 'neutral', head: [-0.45 * roll, 0, 0.15 * roll], armL: [0, 0.5 * roll], armR: [0, 0.5 * roll], blink: false });
  if (k === 2 && u > R('n1_def', 2) + 1.8) { const w = clamp((u - R('n1_def', 2) - 1.8) / 1.2); cible.root.rotation.y = -Math.PI / 2; cible.root.position.x = 3.4 + w * 6; blobs[1].position.x = 3.4 + w * 6; cible.legs[0].rotation.x = Math.sin(u * 12) * 0.5; cible.legs[1].rotation.x = -Math.sin(u * 12) * 0.5; }
  stdCam(t, 42, 10);
};
S.n1_etude = (u, d, t) => {
  banner(1);
  const k = lineIdx('n1_etude', u);
  title('n1_etude', u, ['Une <r>ÉTUDE DE 2010</r><br>a révélé un truc troublant', 'Des compliments clairement<br><r>NON SINCÈRES</r>', null]);
  const card = `<div style="width:300px;background:#f6ece8;border-radius:18px;overflow:hidden;box-shadow:0 12px 40px rgba(0,0,0,.6);text-align:center">
    <div style="background:#e0243c;color:#fff;font:800 20px Baloo;padding:6px 0 2px">OFFRE SPÉCIALE (ÉTUDE 2010)</div>
    <div style="font:800 26px/1.15 Baloo;color:#2a0a12;padding:18px 16px 70px">« Un client au goût aussi exquis que le vôtre… »</div></div>`;
  add(at(360, 620, card, pop(u, 0.3)));
  if (k >= 2) add(`<div class="stamp" style="left:300px;top:665px;transform:rotate(-12deg) scale(${lerp(2.2, 1, clamp((u - R('n1_etude', 2) - 0.8) / 0.25))});opacity:${clamp((u - R('n1_etude', 2) - 0.8) / 0.1)}">NON SINCÈRE</div>`);
  solo(cible, 4.5, -0.3);
  cible.set({ face: 'flat', brows: k >= 2 ? 'smug' : 'up', head: [-0.2, -0.4, 0], blink: blink(t) });
  stdCam(t, 42, 10);
};
S.n1_res = (u, d, t) => {
  banner(1);
  const k = lineIdx('n1_res', u);
  title('n1_res', u, ['Consciemment, les gens<br><r>les rejetaient.</r>', 'Mais en profondeur, leur attitude<br><r>ÉVOLUAIT POSITIVEMENT</r>', 'Et cet <r>effet caché</r><br>durait plus longtemps']);
  if (k < 2) {
    const g = clamp((u - (R('n1_res', 1) + 0.3)) / 1.5);
    add(`<div class="lab" style="top:520px;color:#ff3b55">CONSCIENT : REJET ✕</div>
      <div style="position:absolute;left:160px;top:560px;width:400px;height:14px;border-radius:7px;background:#3a1a22"><div style="width:12%;height:100%;border-radius:7px;background:#ff3b55"></div></div>
      <div class="lab" style="top:620px;color:#3fe3a4;opacity:${k ? 1 : .35}">ATTITUDE PROFONDE</div>
      <div style="position:absolute;left:160px;top:660px;width:400px;height:14px;border-radius:7px;background:#3a1a22;opacity:${k ? 1 : .35}"><div style="width:${12 + 66 * g}%;height:100%;border-radius:7px;background:#3fe3a4;box-shadow:0 0 14px #3fe3a4"></div></div>`);
  } else {
    const p = clamp((u - R('n1_res', 2)) / 2.5);
    const W0 = 440, X0 = 140;
    const path = (f) => { let s = ''; for (let i = 0; i <= 40 * p; i++) { const x = i / 40; s += `${i ? 'L' : 'M'}${(X0 + x * W0).toFixed(1)} ${(780 - 220 * f(x)).toFixed(1)} `; } return s; };
    add(`<svg width="720" height="1280" style="position:absolute;left:0;top:0"><line x1="${X0}" y1="780" x2="${X0 + W0}" y2="780" stroke="#5a2a34" stroke-width="3"/><line x1="${X0}" y1="540" x2="${X0}" y2="780" stroke="#5a2a34" stroke-width="3"/>
      <path d="${path(x => Math.exp(-x * 6))}" stroke="#ff3b55" stroke-width="6" fill="none"/>
      <path d="${path(x => 0.75 * Math.exp(-x * 0.6))}" stroke="#3fe3a4" stroke-width="6" fill="none"/>
      <text x="${X0 + 230}" y="590" fill="#3fe3a4" font-family="Baloo" font-weight="800" font-size="22">EFFET CACHÉ (DURE LONGTEMPS)</text>
      <text x="${X0 + 20}" y="770" fill="#ff3b55" font-family="Baloo" font-weight="800" font-size="22">REJET CONSCIENT</text></svg>`);
  }
  solo(cible, 4.6, -0.3);
  cible.set({ face: k ? 'smile' : 'flat', brows: k ? 'up' : 'smug', blink: blink(t) });
  stdCam(t, 42, 10);
};
function gate(u, drop, extra = '') {
  const bars2 = [0, 1, 2, 3, 4, 5, 6].map(i => `<line x1="${50 + i * 33}" y1="20" x2="${50 + i * 33}" y2="${150 + drop}" stroke="#d9c2c8" stroke-width="7"/>`).join('');
  return at(360, 650, `<svg width="320" height="260" viewBox="0 0 300 260"><path d="M30 230 L30 90 Q150 -10 270 90 L270 230" fill="none" stroke="#d9c2c8" stroke-width="8"/>
    <clipPath id="cl"><path d="M34 230 L34 92 Q150 -4 266 92 L266 230 Z"/></clipPath><g clip-path="url(#cl)">${bars2}
    <line x1="30" y1="${70 + drop}" x2="270" y2="${70 + drop}" stroke="#d9c2c8" stroke-width="6"/><line x1="30" y1="${120 + drop}" x2="270" y2="${120 + drop}" stroke="#d9c2c8" stroke-width="6"/></g>${extra}</svg>`, 1);
}
S.n1_concl = (u, d, t) => {
  banner(1);
  const k = lineIdx('n1_concl', u);
  title('n1_concl', u, ['Tu peux voir clair dans son jeu…<br><r>et être influencé quand même.</r>', 'Niveau 1 : plutôt <r>inoffensif.</r>', 'La flatterie fait juste<br><r>BAISSER TA GARDE</r> d\'un cran']);
  if (k < 2) {
    duo(t);
    manip.set({ armR: [-1.0, -0.2], face: 'smile', brows: 'smug', blink: blink(t) });
    cible.set({ face: k ? 'smile' : 'flat', brows: k ? 'up' : 'smug', head: [0, 0, k ? 0.12 : 0], blink: blink(t, 1) });
  } else {
    solo(cible, 4.6, -0.3); cible.set({ face: 'smile', blink: blink(t) });
    const drop = 60 * easeOut((u - R('n1_concl', 2) - 0.8) / 0.4);
    add(`<div class="lab" style="top:500px">TA GARDE BAISSE D'UN CRAN</div>` + gate(u, drop));
  }
  stdCam(t, 42, 10);
};
S.n1_trans = (u, d, t) => {
  banner(1);
  title('n1_trans', u, ['C\'est exactement ce dont<br><r>le niveau 2</r> a besoin']);
  add(`<div class="lab" style="top:500px">TA GARDE BAISSE D'UN CRAN</div>` + gate(u, 60, `<rect x="70" y="150" width="160" height="44" rx="12" fill="#e0243c" opacity="${clamp((u - 0.8) / 0.3)}"/><text x="150" y="182" text-anchor="middle" font-family="Baloo" font-weight="800" font-size="26" fill="#fff" opacity="${clamp((u - 0.8) / 0.3)}">→ NIVEAU 2</text>`));
  duo(t, { mx: 6.5, cx: 3.2, mry: -0.9, cry: -0.3 });
  manip.set({ face: 'smile', brows: 'smug', blink: blink(t) });
  cible.set({ face: 'smile', blink: blink(t) });
  stdCam(t, 42, 10);
};

// ---- niveau 2
S.n2_titre = lvlTitle(2, 'LA FAVEUR');
S.n2_ex = (u, d, t) => {
  banner(2);
  const k = lineIdx('n2_ex', u);
  title('n2_ex', u, ['Un geste sympa…<br><r>SANS RIEN DEMANDER</r>', 'Un café, un coup de main,<br>un petit cadeau…', 'Quelques jours plus tard :<br><r>UN BIEN PLUS GROS SERVICE</r>']);
  duo(t);
  manip.set({ armR: [k === 0 ? -1.3 : -0.2, -0.2], face: 'smile', big: true, brows: 'up', blink: blink(t) });
  cible.set({ face: 'smile', big: true, blink: blink(t, 1), armL: [k === 0 ? -1.2 : 0, -0.2] });
  if (k === 0) { const g = clamp((u - 1.2) / 1.0); hand(manip, 1, cup, [0, -0.55, 0.45]); if (g >= 1) hand(cible, 0, cup, [0, -0.55, 0.45]); }
  if (k === 1) {
    const items = [['☕', 'UN CAFÉ'], ['📦', 'UN CARTON'], ['🎁', 'UN CADEAU']];
    items.forEach(([e, l], i) => add(`<div class="tile" style="width:170px;height:130px;left:${55 + i * 210}px;top:560px;border-color:#ffbe55;color:#ffbe55;transform:scale(${pop(u, R('n2_ex', 1) + 0.6 + i * 1.0)})"><span style="font-size:52px">${e}</span><small style="font-size:20px">${l}</small></div>`));
  }
  if (k === 2) {
    add(`<div class="lab" style="top:520px;color:#fff;opacity:${clamp((u - R('n2_ex', 2)) / 0.3)}">… QUELQUES JOURS PLUS TARD …</div>`);
    bigBox.visible = true; const g = backOut((u - R('n2_ex', 2) - 1.5) / 0.4);
    bigBox.position.set(0.8, 4.6, 1.2); bigBox.scale.setScalar(Math.max(0.01, g));
    add(at(360, 820, `<div style="background:#a86f3a;color:#fff;font:800 30px Baloo;padding:6px 18px 2px;border-radius:12px;border:4px solid #fff">GROS SERVICE</div>`, g));
    manip.set({ armR: [-1.4, -0.4], armL: [-1.4, 0.4], face: 'smile', big: true, brows: 'up', blink: blink(t) });
    cible.set({ face: 'o', brows: 'worried', blink: blink(t, 1) });
  }
  stdCam(t, 42, 10);
};
S.n2_regan = (u, d, t) => {
  banner(2);
  const k = lineIdx('n2_regan', u);
  title('n2_regan', u, ['En <r>1971, DENNIS REGAN</r><br>monte une expérience simple', 'Un participant + <r>un complice secret</r>', 'Le complice revient avec<br><r>un Coca offert</r>', 'Puis il vend des<br><r>BILLETS DE TOMBOLA</r> 🎟️']);
  add(`<div class="lab" style="top:470px">EXPÉRIENCE DENNIS REGAN (1971)</div>`);
  // chaises
  place(cible, -3.6, 0, 0, 0.5); cible.set({ legs: [-Math.PI / 2, -Math.PI / 2], face: 'smile', blink: blink(t) }); cible.root.position.y = 0.4;
  blobs[1].visible = true; blobs[1].position.set(-3.6, 0.03, 0);
  if (!S._chair) { S._chair = mesh(rbox(3, 3.0, 2.6, 0.2), plastic(0x3a2228), -3.6, 1.5, -0.3); scene.add(S._chair); }
  S._chair.visible = true;
  let mx = 3.6, mry = -0.5;
  if (k === 2) { const s = u - R('n2_regan', 2); if (s < 1.5) { mx = lerp(12, 3.6, ease(s / 1.5)); mry = -Math.PI / 2; } }
  if (k === 0 || k === 1) mx = 3.6;
  place(manip, mx, 0, 0, mry); blobs[0].visible = true; blobs[0].position.set(mx, 0.03, 0);
  const walking = mry === -Math.PI / 2;
  manip.set({ armR: [k >= 2 ? -1.3 : 0, -0.2], legs: walking ? [Math.sin(u * 12) * 0.5, -Math.sin(u * 12) * 0.5] : [0, 0], face: 'smile', big: true, brows: k === 1 ? 'smug' : 'up', blink: blink(t) });
  if (k === 1) add(at(520, 700, `<div class="bub" style="background:#3b2a40;color:#ffbe55">🤫 COMPLICE</div>`, pop(u, R('n2_regan', 1) + 0.5)));
  if (k === 2) {
    const s = u - R('n2_regan', 2);
    if (s < 3.2) hand(manip, 1, can); else hand(cible, 0, can);
    if (s > 3.2) cible.set({ legs: [-Math.PI / 2, -Math.PI / 2], armL: [-1.3, -0.1], face: 'smile', big: true, blink: blink(t) });
  }
  if (k === 3) {
    hand(cible, 0, can); cible.set({ legs: [-Math.PI / 2, -Math.PI / 2], armL: [-1.3, -0.1], face: 'smile', blink: blink(t) });
    for (let i = 0; i < 3; i++) add(at(470 + i * 40, 640 - i * 30, `<div style="background:#ffbe55;color:#2a0a12;font:800 24px Baloo;padding:6px 14px 2px;border-radius:8px;border:3px dashed #2a0a12">🎟️ TOMBOLA</div>`, pop(u, R('n2_regan', 3) + 0.5 + i * 0.3), 'rotate:' + (i * 8 - 8) + 'deg'));
  }
  stdCam(t, 40, 10);
};
S.n2_res = (u, d, t) => {
  banner(2);
  const k = lineIdx('n2_res', u);
  title('n2_res', u, ['Ceux qui avaient reçu le Coca<br><r>en ont acheté 2 FOIS PLUS.</r>', 'L\'apprécier ou non ?<br><r>PRESQUE AUCUNE DIFFÉRENCE.</r>']);
  if (k === 0) add(bars(u, 0.3, [['SANS COCA', 0.45, '#6a5058', '1×'], ['AVEC COCA', 0.9, '#ffbe55', '≈ 2× PLUS']]));
  else add(bars(u, R('n2_res', 1) + 0.2, [['👍 SYMPA', 0.85, '#ffbe55', '2×'], ['👎 PAS SYMPA', 0.8, '#ffbe55', '≈ 2×']]));
  stairs.visible = false;
  stdCam(t, 42, 10);
};
S.n2_recip = (u, d, t) => {
  banner(2);
  const k = lineIdx('n2_recip', u);
  title('n2_recip', u, ['C\'est <r>LA RÉCIPROCITÉ</r>', 'Une petite faveur crée<br><r>un sentiment de dette</r>', '…même si l\'échange<br><r>n\'a rien d\'équitable</r>']);
  const tilt = (k >= 1 ? 14 : 4) * easeOut((u - 0.3) / 1.2) + Math.sin(t * 2) * 1.2;
  add(`<div class="lab" style="top:480px">LA RÉCIPROCITÉ</div>` + at(360, 680, `<svg width="460" height="300" viewBox="0 0 460 300">
    <rect x="222" y="60" width="16" height="200" fill="#ffbe55"/><rect x="150" y="255" width="160" height="16" rx="8" fill="#ffbe55"/>
    <g transform="rotate(${-tilt} 230 60)"><rect x="30" y="54" width="400" height="12" rx="6" fill="#ffbe55"/>
      <g transform="rotate(${tilt} 50 60)"><line x1="50" y1="60" x2="50" y2="120" stroke="#ffbe55" stroke-width="4"/><rect x="0" y="120" width="100" height="10" rx="5" fill="#ffbe55"/>
        <text x="50" y="112" text-anchor="middle" font-family="Baloo" font-weight="800" font-size="22" fill="#fff">☕ 1 CAFÉ</text></g>
      <g transform="rotate(${tilt} 410 60)"><line x1="410" y1="60" x2="410" y2="120" stroke="#ffbe55" stroke-width="4"/><rect x="360" y="120" width="100" height="10" rx="5" fill="#ffbe55"/>
        ${[0, 1, 2, 3].map(i => `<rect x="375" y="${96 - i * 22}" width="70" height="20" rx="4" fill="#d9963a" opacity="${k >= 1 ? clamp((u - R('n2_recip', 1) - i * 0.3) / 0.2) : (i ? 0 : 1)}"/>`).join('')}
        <text x="410" y="152" text-anchor="middle" font-family="Baloo" font-weight="800" font-size="20" fill="#ff3b55">DETTE ×${k >= 1 ? 4 : 1}</text></g></g></svg>`));
  stdCam(t, 42, 10);
};
S.n2_concl = (u, d, t) => {
  banner(2);
  const k = lineIdx('n2_concl', u);
  title('n2_concl', u, ['On te fait sentir que<br><r>TU DOIS QUELQUE CHOSE.</r>', 'Puis on demande<br><r>davantage.</r>']);
  solo(cible, 1.5);
  const n = k === 0 ? 2 : 2 + Math.min(4, Math.floor((u - R('n2_concl', 1)) / 0.7));
  const wob = Math.sin(t * 3) * 0.05 * n;
  cible.set({ armL: [-1.45, -0.15], armR: [-1.45, 0.15], lean: [0.05 * n, wob], face: n > 3 ? 'o' : 'flat', brows: 'worried', blink: blink(t) });
  debts.forEach((b, i) => { b.visible = i < n; b.position.set(1.5 + Math.sin(i * 1.7) * 0.15 + wob * i * 1.5, 5.0 + i * 0.8, 2.4); b.rotation.y = Math.sin(i * 2.3) * 0.15; });
  add(at(170, 820, `<div style="background:#ffbe55;color:#2a0a12;font:800 30px Baloo;padding:6px 18px 2px;border-radius:10px">DETTE</div>`, pop(u, 0.3)));
  if (k === 1) { duo(t, { mx: -4.5, cx: 1.5, mry: 0.6, cry: 0 }); manip.set({ armR: [-1.6, -0.2], face: 'smile', big: true, brows: 'smug', blink: blink(t) }); cible.root.rotation.y = 0; }
  stdCam(t, 40, 10);
};

// ---- niveau 3
S.n3_titre = lvlTitle(3, 'LE PETIT « OUI »');
S.n3_ex = (u, d, t) => {
  banner(3);
  const k = lineIdx('n3_ex', u);
  title('n3_ex', u, ['Personne ne demande l\'énorme.<br><r>Juste un tout petit truc.</r>', '<i>« Juste cette fois. »</i>', '<i>« Juste une petite exception. »</i>']);
  duo(t);
  manip.set({ armR: [-0.9, -0.3], armL: [k ? -0.6 : 0, 0.3], face: 'smile', brows: 'up', ...talkFace(t), blink: blink(t) });
  cible.set({ face: 'flat', brows: k ? 'worried' : 'neutral', blink: blink(t, 1) });
  if (k >= 1) add(at(230, 640, `<div class="bub">« Juste cette fois »</div>`, pop(u, R('n3_ex', 1))));
  if (k >= 2) add(at(420, 730, `<div class="bub">« Petite exception »</div>`, pop(u, R('n3_ex', 2))));
  if (k === 0) add(`<div class="tile" style="left:300px;top:560px;width:120px;height:90px;border-color:#3fe3a4;color:#3fe3a4;font-size:26px;transform:scale(${pop(u, 1.5)})">tout petit</div>`);
  stdCam(t, 40, 10);
};
function house(signScale, signHtml = 'CONDUISEZ<br>PRUDEMMENT', extra = '') {
  return at(360, 690, `<div style="position:relative;width:520px;height:300px">
    <svg width="520" height="300" style="position:absolute;left:0;top:0"><path d="M250 30 L460 150 L460 300 L40 300 L40 150 Z" fill="#2c0d16" stroke="#5a2a34" stroke-width="4"/>
      <rect x="300" y="190" width="70" height="60" fill="#4a1c26" stroke="#7a3a46" stroke-width="4"/>${extra}</svg>
    <div style="position:absolute;left:30px;top:150px;transform:scale(${signScale});transform-origin:50% 100%;background:#fff;border:6px solid #e0243c;border-radius:6px;padding:10px 16px 4px;font:800 30px/1.05 Baloo;color:#e0243c;text-align:center">${signHtml}</div></div>`);
}
S.n3_etude = (u, d, t) => {
  banner(3);
  const k = lineIdx('n3_etude', u);
  title('n3_etude', u, ['<r>1966</r> — Freedman & Fraser<small>des propriétaires en Californie</small>', 'Un énorme panneau moche :<br><r>« Conduisez prudemment »</r>', '<r>MASSIVEMENT REFUSÉ.</r>']);
  add(`<div class="lab" style="top:470px">CALIFORNIE — 1966</div>`);
  add(house(k >= 1 ? backOut((u - R('n3_etude', 1)) / 0.4) : 0.001));
  if (k === 2) add(`<div class="stamp" style="left:250px;top:700px;font-size:64px;transform:rotate(-12deg) scale(${lerp(2.2, 1, clamp((u - R('n3_etude', 2)) / 0.25))});opacity:${clamp((u - R('n3_etude', 2)) / 0.1)}">REFUSÉ</div>`);
  stdCam(t, 42, 10);
};
S.n3_etude2 = (u, d, t) => {
  banner(3);
  const k = lineIdx('n3_etude2', u);
  title('n3_etude2', u, ['Un autre groupe :<br><r>2 semaines plus tôt…</r>', 'un <r>TOUT PETIT AUTOCOLLANT</r><br>sur la fenêtre. Accepté ✔', 'Résultat pour le grand panneau ?<br><r>UNE LARGE MAJORITÉ A DIT OUI.</r>']);
  if (k < 2) {
    const sticker = k >= 1 ? `<rect x="318" y="208" width="22" height="16" rx="3" fill="#ffbe55" opacity="${clamp((u - R('n3_etude2', 1) - 0.5) / 0.2)}"/>` : '';
    add(`<div class="lab" style="top:470px">-2 SEMAINES : UN AUTOCOLLANT MINUSCULE</div>` + house(0.001, '', sticker));
    if (k === 1) add(at(560, 620, `<div style="font:800 40px Baloo;color:#3fe3a4">✔ OUI</div>`, pop(u, R('n3_etude2', 1) + 3)));
  } else add(bars(u, R('n3_etude2', 2) + 0.3, [['À FROID', 0.17 / 0.76 * 0.9, '#6a5058', '17 %'], ['APRÈS 1 « OUI »', 0.9, '#ffbe55', '76 %']]));
  stdCam(t, 42, 10);
};
S.n3_pied = (u, d, t) => {
  banner(3);
  const k = lineIdx('n3_pied', u);
  title('n3_pied', u, ['La technique du<br><r>PIED-DANS-LA-PORTE</r>', 'Tu deviens <r>quelqu\'un qui dit oui</r>', 'Refuser = <r>aller contre toi-même</r>']);
  add(`<div class="lab" style="top:470px">PIED-DANS-LA-PORTE</div>`);
  add(`<div class="panel" style="left:200px;top:540px;width:320px;height:480px;border-color:#3fe3a4;box-shadow:0 0 30px rgba(63,227,164,.4);background:rgba(10,30,22,.35);transform:scale(${pop(u, 0.2)})"></div>`);
  if (k >= 1) add(at(360, 590, `<div style="background:#3fe3a4;color:#0c3a28;font:800 28px Baloo;padding:4px 18px 0;border-radius:12px">« JE DIS OUI »</div>`, pop(u, R('n3_pied', 1))));
  solo(cible, 0);
  cible.set({ face: k === 2 ? 'flat' : 'smile', brows: k === 2 ? 'worried' : 'up', armR: [k === 1 ? -2.6 : 0, 0.2], blink: blink(t) });
  stdCam(t, 42, 10);
};
S.n3_direction = (u, d, t) => {
  banner(3);
  const k = lineIdx('n3_direction', u);
  title('n3_direction', u, ['Un moment →<br><r>UNE DIRECTION</r>', 'Chaque petit « oui »<br><r>repousse ta limite</r>', '…sans que tu la voies<br><r>jamais bouger.</r>', '<r>ICI COMMENCENT<br>LES NIVEAUX DANGEREUX.</r>']);
  add(`<div class="lab" style="top:470px">UN MOMENT → UNE DIRECTION</div>`);
  const nYes = Math.max(0, Math.floor((u - 1.0) / 1.6));
  const x = -6 + Math.min(nYes, 7) * 1.7 + clamp(((u - 1.0) % 1.6) / 0.5) * (nYes < 7 ? 1.7 : 0) * 0;
  const sx = -6 + Math.min(nYes, 7) * 1.7;
  const step = clamp((((u - 1.0) % 1.6)) / 0.5);
  const cx = nYes < 7 ? sx + 1.7 * step : sx;
  solo(cible, cx, Math.PI / 2 * 0.6);
  const walk = step < 1 && nYes < 7;
  cible.set({ legs: walk ? [Math.sin(u * 14) * 0.5, -Math.sin(u * 14) * 0.5] : [0, 0], armR: [-2.5, 0.2], face: 'smile', blink: blink(t) });
  const sxp = 360 + (cx / 9) * 360;
  add(at(sxp, 830, `<div style="background:#3fe3a4;color:#0c3a28;font:800 22px Baloo;padding:2px 12px 0;border-radius:10px">OUI</div>`, 1));
  const lim = 360 + ((cx + 1.5) / 9) * 360;
  add(`<div style="position:absolute;left:${lim}px;top:760px;height:330px;border-left:4px dashed #ff3b55"></div><div style="position:absolute;left:${lim - 60}px;top:1095px;width:120px;text-align:center;font:800 18px Baloo;color:#ff3b55">TA LIMITE</div>`);
  if (k === 3) { dom.flash.style.background = '#ff0022'; dom.flash.style.opacity = 0.18 * (1 - clamp((u - R('n3_direction', 3)) / 0.6)); }
  stdCam(t, 42, 10);
};

// ---- niveau 4
S.n4_titre = (u, d, t) => { lvlTitle(4, 'LE LOVE BOMBING')(u, d, t); setSteps(4, 0x3fe3a4); };
S.n4_reve = (u, d, t) => {
  banner(4);
  const k = lineIdx('n4_reve', u);
  title('n4_reve', u, ['Au début, <r>c\'est un rêve.</r>', 'Quelqu\'un semble<br><r>COMPLÈTEMENT OBSÉDÉ PAR TOI.</r>', 'Messages, compliments,<br><r>projets d\'avenir en 2 semaines…</r>', 'Tu ne t\'es jamais senti<br><r>aussi compris.</r>']);
  add(`<div class="lab" style="top:470px">OBSESSION TOTALE</div>`);
  duo(t, { mx: -2.4, cx: 2.4, mry: 0.5, cry: -0.5 });
  manip.set({ armR: [-1.2, -0.3], armL: [-1.2, 0.3], face: 'smile', big: true, brows: 'up', blink: blink(t) });
  cible.set({ face: 'smile', big: true, brows: 'up', head: [0, 0, 0.12], blink: blink(t, 1) });
  for (let i = 0; i < 6; i++) { const ph = (u * 0.6 + i / 6) % 1; add(at(300 + Math.sin(i * 2.1 + u) * 90, 800 - ph * 260, '<span style="font-size:46px">❤️</span>', 0.6 + ph * 0.6, `opacity:${Math.sin(Math.PI * ph)}`)); }
  if (k >= 2) {
    const msgs = ['💬 Tu me manques déjà', '😍😍😍', '💬 On part en vacances cet été ?', '💬 T\'es la personne de ma vie'];
    msgs.forEach((m, i) => add(`<div style="position:absolute;left:60px;right:60px;top:${520 + i * 62}px;background:rgba(255,255,255,.95);border-radius:18px;padding:8px 18px 2px;font:800 24px Baloo;color:#2a0a12;transform:scale(${pop(u, R('n4_reve', 2) + 1.0 + i * 0.4)});transform-origin:0 50%">${m}</div>`));
  }
  warm.intensity = 30;
  stdCam(t, 40, 10);
};
S.n4_froid = (u, d, t) => {
  banner(4);
  const k = lineIdx('n4_froid', u);
  title('n4_froid', u, ['Puis, <r>tout bascule.</r>', 'La personne devient<br><r>FROIDE ET DISTANTE.</r>', 'Tu ne sais pas<br><r>ce que tu as fait de mal.</r>']);
  lights({ hemiI: 0.35, keyI: 0.9, hemiCol: 0x8fb0ff, keyCol: 0xb8d0ff, keyPos: [0, 20, 40], exp: 1.0, env: 0.2 });
  const away = clamp((u - 0.3) / 0.6);
  duo(t, { mx: -2.4 - away * 2.5, cx: 2.4, mry: lerp(0.5, Math.PI, away), cry: -0.5 });
  manip.set({ armL: [-1.4, -0.9], armR: [-1.4, -0.9], face: 'flat', brows: 'angry', blink: blink(t) });
  cible.set({ face: 'sad', brows: 'sad', armR: [k === 2 ? -0.6 : 0, 0.3], blink: blink(t, 1) });
  if (k >= 1) add(at(200, 640, `<div style="border:4px solid #6a9cff;color:#9fc0ff;font:800 26px Baloo;padding:6px 16px 2px;border-radius:12px;background:rgba(10,20,40,.6)">❄️ FROID & DISTANT</div>`, pop(u, R('n4_froid', 1))));
  if (k === 2) add(at(500, 700, '<span style="font:800 90px Baloo;color:#fff">?</span>', pop(u, R('n4_froid', 2))));
  stdCam(t, 40, 10);
};
S.n4_retour = (u, d, t) => {
  banner(4);
  title('n4_retour', u, ['Puis la chaleur revient…', 'et le soulagement est<br><r>INCROYABLE.</r>']);
  const back = clamp((u - 0.2) / 0.6);
  duo(t, { mx: lerp(-4.9, -1.9, back), cx: 1.9, mry: lerp(Math.PI, 0.5, back), cry: -0.5 });
  manip.set({ armR: [-0.6, 1.3 * back], armL: [-0.6, 1.3 * back], face: 'smile', big: true, blink: blink(t) });
  cible.set({ face: 'smile', big: true, brows: 'up', armL: [-0.6, 1.2 * back], blink: blink(t, 1) });
  warm.intensity = 80 * back;
  add(`<div class="lab" style="top:520px;opacity:${clamp((u - 1.0) / 0.4)}">SOULAGEMENT INCROYABLE</div>`);
  add(at(360, 690, `<div style="width:260px;height:260px;border-radius:50%;background:radial-gradient(circle,rgba(255,170,80,.55),rgba(255,120,40,0) 70%)"></div>`, 0.6 + back * 0.6));
  stdCam(t, 40, 10);
};
S.n4_meca = (u, d, t) => {
  banner(4);
  title('n4_meca', u, ['C\'est le niveau 4.<br>Il repose sur l\'un des mécanismes<br><r>LES PLUS PUISSANTS</r> de la psychologie']);
  stairs.visible = true; setSteps(4, 0x3fe3a4);
  onStep(cible, 4, 10, 4); onStep(manip, 5, 10, 5);
  manip.set({ face: 'smile', brows: 'smug', armR: [-1.2, -0.4], blink: blink(t) });
  stdCam(t, lerp(46, 42, u / d), 9.5);
};
function skinnerBox(label, col, sub, inner) {
  return `<div class="lab" style="top:470px">B. F. SKINNER — ANNÉES 50</div><div class="panel" style="left:110px;top:520px;width:500px;height:280px;border-color:${col};box-shadow:0 0 30px ${col}55">
    <div style="text-align:center;font:800 22px Baloo;color:${col};margin-top:16px">${label}</div><div style="text-align:center;font:800 20px Baloo;color:#ff3b55">${sub}</div>${inner}</div>`;
}
function leverSvg(press, pellet) {
  return `<svg width="500" height="200" style="position:absolute;left:0;top:70px"><line x1="330" y1="${120 + press * 12}" x2="430" y2="${100 - press * 6}" stroke="#ffbe55" stroke-width="10" stroke-linecap="round"/>
    <ellipse cx="300" cy="150" rx="40" ry="22" fill="#f2efe8"/><circle cx="335" cy="140" r="5" fill="#222"/><path d="M262 150 q-30 0 -40 -20" stroke="#f2efe8" stroke-width="5" fill="none"/>
    ${pellet ? `<circle cx="380" cy="${150 - pellet * 0}" r="9" fill="#ffbe55"/>` : ''}</svg>`;
}
S.n4_skinner = (u, d, t) => {
  banner(4);
  const k = lineIdx('n4_skinner', u);
  title('n4_skinner', u, ['Années 50 : <r>B. F. SKINNER</r><br>étudie l\'apprentissage', 'Récompense constante :<br><r>on apprend vite…</r>', '…<r>on abandonne vite.</r>']);
  const press = Math.max(0, Math.sin(u * 5));
  add(skinnerBox('RÉCOMPENSE CONSTANTE', '#d9c2c8', k === 2 ? 'ABANDONNE VITE' : '', leverSvg(k === 2 ? 0 : press, k === 1 && press > 0.6)));
  stdCam(t, 42, 10);
};
S.n4_skinner2 = (u, d, t) => {
  banner(4);
  const k = lineIdx('n4_skinner2', u);
  title('n4_skinner2', u, ['Mais si la récompense est<br><r>IMPRÉVISIBLE…</r>', 'le comportement devient<br><r>OBSESSIONNEL.</r>']);
  const n = Math.floor(2554 * Math.pow(clamp(u / (d - 0.4)), 1.6));
  const press = Math.max(0, Math.sin(u * 14));
  add(skinnerBox('IMPRÉVISIBLE (OUI / NON)', '#3fe3a4', '', `<div style="position:absolute;left:30px;top:90px;font:800 40px Baloo;color:#fff">${n.toLocaleString('fr-FR')} PRESSIONS !</div>` + leverSvg(press, Math.sin(u * 3.7) > 0.95)));
  stdCam(t, 42, 10);
};
S.n4_slot = (u, d, t) => {
  banner(4);
  const k = lineIdx('n4_slot', u);
  title('n4_slot', u, ['C\'est le principe des<br><r>MACHINES À SOUS.</r>', 'L\'affection devient<br><r>la récompense…</r>', '…et <r>C\'EST LUI QUI CONTRÔLE</r><br>quand elle tombe.']);
  const sym = ['❤️', '✖️', '❤️', '💔', '❤️', '✖️'];
  const reel = (i) => {
    if (k >= 1 && u > R('n4_slot', 1) + 0.6 + i * 0.3) return '❤️';
    if (k === 0 && u > 1.2 + i * 0.3) return i === 1 ? '✖️' : '❤️';
    return sym[Math.floor(u * 14 + i * 2) % sym.length];
  };
  const lever = Math.max(0, Math.sin(Math.min(u, 1.0) * Math.PI));
  add(`<div class="lab" style="top:470px">AFFECTION = RÉCOMPENSE</div>` + at(330, 650, `<div style="position:relative;width:340px;height:250px;border:6px solid #ff3b55;border-radius:28px;background:#2a0a12;box-shadow:0 0 40px rgba(255,59,85,.5)">
    <div style="position:absolute;left:100px;top:-30px;width:140px;height:50px;border-radius:12px;background:#ffbe55;font:800 34px/56px Baloo;color:#2a0a12;text-align:center">777</div>
    <div style="display:flex;gap:14px;justify-content:center;margin-top:60px">${[0, 1, 2].map(i => `<div style="width:84px;height:110px;border-radius:12px;background:#fff;font-size:52px;line-height:110px;text-align:center">${reel(i)}</div>`).join('')}</div>
    <div style="position:absolute;right:-60px;top:${30 + lever * 60}px;width:14px;height:${110 - lever * 60}px;background:#ccc;border-radius:7px"></div>
    <div style="position:absolute;right:-70px;top:${10 + lever * 60}px;width:34px;height:34px;border-radius:50%;background:#ff3b55"></div></div>`, 1));
  if (k === 2) { solo(manip, 4.6, -0.4); manip.set({ armR: [-2.4, -0.2], face: 'smile', big: true, brows: 'smug', blink: blink(t) }); }
  stdCam(t, 42, 10);
};
S.outro = (u, d, t) => {
  const k = lineIdx('outro', u);
  stairs.visible = true; setSteps(4, 0x3fe3a4);
  onStep(cible, 4, 10, 4);
  for (let i = 5; i <= 7; i++) steps[i - 1].m.material = plastic(0x6a1020, { emissive: 0xff2040, emissiveIntensity: 0.3 + 0.2 * Math.sin(t * 4 + i) });
  if (k === 0) title('outro', u, ['Niveaux <r>5, 6 et 7</r><br>+ <r>la question</r> qui te protège']);
  if (k >= 1 || u > R('outro', 1) - 0.1) {
    dom.title.innerHTML = '';
    dom.end.style.display = 'flex';
    const lg = document.getElementById('logo'), tg = document.getElementById('tag'), sb = document.getElementById('sub');
    lg.innerHTML = 'PARTIE <i>2</i><br>➜ niveaux 5 à 7';
    tg.textContent = 'Abonne-toi pour la suite 🔔';
    sb.textContent = '';
    lg.style.transform = `scale(${backOut((u - R('outro', 1) + 0.1) / 0.45)})`;
    tg.style.transform = `scale(${backOut((u - R('outro', 1) - 0.3) / 0.4)}) rotate(-3deg)`;
  }
  stdCam(t, lerp(44, 48, u / d), 9.5);
};

run(S, {
  reset: () => {
    lights({ hemiI: 0.55, keyI: 1.8, hemiCol: 0xffd6dc, keyCol: 0xfff0f0, keyPos: [0, 22, 40], exp: 1.05, env: 0.35 });
    stairs.visible = false;
    [can, cup, bigBox, bulb, ...debts, ...strings, ...blobs].forEach(o => (o.visible = false));
    [can, cup].forEach(o => scene.add(o));
    if (S._chair) S._chair.visible = false;
    bulbLight.intensity = 0; warm.intensity = 0;
    [cible, manip].forEach(f => f.legs.forEach(l => (l.rotation.z = 0)));
    dom.flash.style.background = '#fff';
    fx.length = 0;
    // le titre/fx sont posés par la scène ; on assemble fx après coup via un hook
  },
});
// assemble le calque fx juste avant le rendu : on enveloppe renderAt
const base = window.renderAt;
window.renderAt = (t) => {
  fx.length = 0;
  const origAdd = fx;
  base(t);
  dom.fx.innerHTML = origAdd.join('');
};
