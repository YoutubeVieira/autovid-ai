/* Écrans Studio (analyser une vidéo, créer une version améliorée, fabriquer) et Voix (essai, clonage). */
(function (g) {
  const { esc, store } = UI;
  const st = { sante: null, analyse: null, version: null, style: {}, sceneImages: {}, faceStyle: null, resultat: null, enreg: null };

  async function sante() {
    if (!st.sante) st.sante = await UI.get("sante");
    return st.sante;
  }
  const $ = (id) => document.getElementById(id);
  const ENGINE_NAMES = { kokoro: "Kokoro (gratuit)", chatterbox: "Ma voix clonée (Chatterbox)", fal: "Ma voix clonée (fal.ai)", edge: "Edge (gratuit, usage perso)", test: "Son de test" };

  function engineOptions(s, selected) {
    const list = s.moteurs_voix.map((m) => `<option value="${m}"${m === selected ? " selected" : ""}>${ENGINE_NAMES[m] || m}</option>`);
    return list.join("") + `<option value="aucune"${selected === "aucune" ? " selected" : ""}>Sans voix off</option>`;
  }
  function voiceOptions(s, engine) {
    const lang = store.get("langue", "fr");
    const list = (s.voix[engine] && s.voix[engine][lang]) || [];
    if (!list.length) return `<option value="">${s.clonage.includes(engine) ? "Votre voix enregistrée" : "Voix par défaut"}</option>`;
    return list.map((v) => `<option value="${v.id}">${esc(v.nom)}</option>`).join("");
  }
  function bindVoicePickers(s, engineId, voiceId) {
    const e = $(engineId), v = $(voiceId);
    const refresh = () => { v.innerHTML = voiceOptions(s, e.value); v.disabled = e.value === "aucune"; store.set("moteur", e.value); };
    e.onchange = refresh;
    refresh();
  }

  /* ---------------- Studio ---------------- */

  async function viewStudio(vue) {
    vue.innerHTML = UI.loading("Chargement du studio…");
    let s;
    try { s = await sante(); } catch (e) { vue.innerHTML = `<div class="card err">${esc(e.message)}</div>`; return; }
    const mode = store.get("studio.mode", "lien");
    vue.innerHTML = `
      <h1>Studio vidéo</h1>
      <p class="lead">Collez le lien d'une vidéo qui marche : le coach analyse son style et écrit une nouvelle version, originale et améliorée. Ensuite, le studio fabrique la vidéo avec images et voix off.</p>
      <div class="chips" role="radiogroup" aria-label="Point de départ">
        ${[["lien", "🔗 Lien"], ["fichier", "🎞️ Fichier"], ["sujet", "✍️ Sujet"], ["face", "🎤 Face caméra"], ["clips", "✂️ Clips"]].map(([k, t]) =>
          `<label class="chip"><input type="radio" name="mode" value="${k}"${k === mode ? " checked" : ""}> ${t}</label>`).join("")}
      </div>
      <details class="card" id="mes-videos"><summary><strong>🎞️ Mes vidéos</strong> <span class="note" id="mv-nb"></span></summary><div id="mv-list"></div></details>
      <form class="card" id="f-studio"></form>
      <details class="card" id="ref-style"><summary><strong>🎨 Copier un style à partir d'images de référence</strong></summary>
        <p class="note">Ajoutez 1 à 4 captures d'écran d'une vidéo dont vous aimez la mise en page. L'IA mesure les couleurs, tailles et positions, et règle le modèle pour vous.</p>
        <label class="drop" for="ref-img"><strong>📸 Images de référence</strong><input type="file" id="ref-img" accept="image/*" multiple></label>
        <div class="thumbs" id="ref-thumbs"></div><div id="ref-res"></div>
      </details>
      <div id="r-studio"></div>`;
    document.querySelectorAll('input[name="mode"]').forEach((r) => (r.onchange = () => { store.set("studio.mode", r.value); renderForm(s, r.value); }));
    $("ref-img").onchange = (ev) => refStyle(ev.target.files);
    $("mes-videos").addEventListener("toggle", () => { if ($("mes-videos").open) myVideos(); });
    myVideos(true);
    renderForm(s, mode);
    if (st.version) renderVersion(s);
  }

  function renderForm(s, mode) {
    const f = $("f-studio");
    const consigne = `<label for="consigne">Ce que vous voulez changer <small>(facultatif)</small></label>
      <input type="text" id="consigne" placeholder="ex. sujet capoeira, ton plus drôle, en 3 scènes">`;
    if (mode === "lien") {
      f.innerHTML = `<label for="lien">Lien de la vidéo (TikTok, Instagram, YouTube…)</label>
        <input type="text" id="lien" inputmode="url" placeholder="https://www.tiktok.com/@…/video/…">
        ${consigne}
        <p class="note">Utilisez vos propres vidéos ou des vidéos dont vous avez le droit de vous inspirer. Le studio ne recopie ni les images, ni les textes, ni la marque : il écrit une version originale dans le même style.</p>
        <button class="primary" type="submit">Analyser et améliorer</button>`;
    } else if (mode === "fichier") {
      f.innerHTML = `<label class="drop" for="src-file"><strong>🎞️ Choisir la vidéo</strong><span id="src-name">MP4, MOV ou WebM, 150 Mo au maximum</span><input type="file" id="src-file" accept="video/*"></label>
        ${consigne}<button class="primary" type="submit">Analyser et améliorer</button>`;
      $("src-file").onchange = (e) => ($("src-name").textContent = e.target.files[0] ? e.target.files[0].name : "");
    } else if (mode === "sujet") {
      f.innerHTML = `<label for="sujet">Sujet de la vidéo</label>
        <input type="text" id="sujet" placeholder="ex. ce que la capoeira m'a appris sur la patience" value="${esc(st.sujetPrefill || "")}">
        ${consigne}<button class="primary" type="submit">Écrire la vidéo</button>`;
    } else if (mode === "clips") {
      f.innerHTML = `<p class="note">Envoyez une vidéo longue (live, podcast, cours, interview) : le coach repère les meilleurs moments et en fait des clips verticaux avec sous-titres et titre.</p>
        <label class="drop" for="clips-file"><strong>✂️ Votre vidéo longue</strong><span id="clips-name">150 Mo au maximum</span><input type="file" id="clips-file" accept="video/*"></label>
        <label for="clips-n">Nombre de clips</label><select id="clips-n"><option>2</option><option selected>3</option><option>5</option></select>
        <button class="primary" type="submit">Trouver les meilleurs moments</button>`;
      $("clips-file").onchange = (e) => ($("clips-name").textContent = e.target.files[0] ? e.target.files[0].name : "");
    } else {
      f.innerHTML = `<p class="note">Votre vidéo face caméra reçoit des sous-titres mot à mot et des titres en boîte aux moments clés, comme les créateurs tech et éducatifs.</p>
        <label class="drop" for="face-file"><strong>🎤 Votre vidéo face caméra</strong><span id="face-name">Choisir un fichier</span><input type="file" id="face-file" accept="video/*"></label>
        <label class="chip" style="margin-top:12px"><input type="checkbox" id="face-titres" checked> Ajouter des titres en boîte</label>
        <div id="face-style-info" class="note">${st.faceStyle ? "Style de référence appliqué ✓" : "Style par défaut : texte blanc contour noir, mot en cours en jaune."}</div>
        <button class="primary" type="submit">Fabriquer avec sous-titres</button>`;
      $("face-file").onchange = (e) => ($("face-name").textContent = e.target.files[0] ? e.target.files[0].name : "");
    }
    f.onsubmit = (ev) => { ev.preventDefault(); submit(s, mode, f.querySelector("button[type=submit]")); };
  }

  async function submit(s, mode, btn) {
    const box = $("r-studio");
    btn.disabled = true;
    try {
      const consigne = $("consigne") ? $("consigne").value : "";
      if (mode === "face") {
        const file = $("face-file").files[0];
        if (!file) throw new Error("Choisissez votre vidéo.");
        box.innerHTML = UI.loading("Envoi de la vidéo…");
        const up = await UI.upload(file);
        const job = await UI.api("studio/fabriquer", { gabarit: "face_camera", video: up.id, style: st.faceStyle || {}, titres: $("face-titres").checked });
        return showResult(await follow(job.travail, box), s);
      }
      if (mode === "clips") {
        const file = $("clips-file").files[0];
        if (!file) throw new Error("Choisissez votre vidéo.");
        box.innerHTML = UI.loading("Envoi de la vidéo…");
        const up = await UI.upload(file);
        const job = await UI.api("studio/fabriquer", { gabarit: "clips", video: up.id, nombre: $("clips-n").value, style: st.faceStyle || {} });
        return showClips(await follow(job.travail, box), box);
      }
      if (mode === "sujet") {
        const sujet = $("sujet").value.trim();
        if (!sujet) throw new Error("Indiquez un sujet.");
        box.innerHTML = UI.loading("Le coach écrit votre vidéo…");
        st.analyse = null;
        st.version = await UI.api("studio/creer", { sujet, consigne });
      } else {
        let body = { consigne };
        if (mode === "lien") {
          const lien = $("lien").value.trim();
          if (!/^https:\/\//.test(lien)) throw new Error("Collez un lien qui commence par https://");
          body.lien = lien;
          box.innerHTML = UI.loading("Récupération et analyse de la vidéo (30 à 60 s)…");
        } else {
          const file = $("src-file").files[0];
          if (!file) throw new Error("Choisissez une vidéo.");
          box.innerHTML = UI.loading("Envoi de la vidéo…");
          body.fichier = (await UI.upload(file)).id;
          box.innerHTML = UI.loading("Analyse du style (30 à 60 s)…");
        }
        st.analyse = await UI.api("studio/analyser", body);
        st.version = st.analyse.nouvelle_version;
      }
      st.sceneImages = {};
      renderVersion(s);
    } catch (e) {
      box.innerHTML = `<div class="card err" role="alert">${esc(e.message)}</div>`;
    } finally {
      btn.disabled = false;
    }
  }

  function renderVersion(s) {
    const v = st.version, a = st.analyse;
    const list = (arr) => `<ul class="clean">${arr.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>`;
    $("r-studio").innerHTML = (a ? `<section class="card"><h2>Le style analysé</h2>
        <p><strong>${esc(a.style.format)}</strong> · ${Math.round(a.style.duree_secondes)} s · ${esc(a.style.rythme)}</p>
        <p class="note">🎨 ${esc(a.style.visuel)}<br>🔤 ${esc(a.style.texte)}<br>🎙️ ${esc(a.style.voix)}</p>
        <h3>Pourquoi ça marche</h3>${list(a.pourquoi_ca_marche)}<h3>À améliorer</h3>${list(a.a_ameliorer)}</section>` : "") +
      `<section class="card"><h2>Nouvelle version : ${esc(v.titre)}</h2><p class="note">💡 ${esc(v.pourquoi_mieux)}</p>
        <p class="note">Modifiez les textes si besoin. Ajoutez votre propre image à une scène, sinon le studio en génère une.</p>
        ${v.scenes.map((sc, i) => `<div class="scene">
          <h3>Scène ${i + 1}</h3>
          <label for="sc-h-${i}">Texte du haut</label><input type="text" id="sc-h-${i}" value="${esc(sc.haut)}">
          <label for="sc-b-${i}">Texte du bas</label><input type="text" id="sc-b-${i}" value="${esc(sc.bas)}">
          <label for="sc-v-${i}">Voix off</label><textarea id="sc-v-${i}" rows="2">${esc(sc.voix)}</textarea>
          <label class="drop small" for="sc-i-${i}"><span id="sc-in-${i}">🖼️ ${st.sceneImages[i] ? "Image ajoutée ✓" : "Ma propre image (facultatif)"}</span><input type="file" id="sc-i-${i}" accept="image/*" data-scene="${i}"></label>
        </div>`).join("")}
        <h3>Voix off</h3>
        <div class="row"><div><label for="st-moteur">Moteur</label><select id="st-moteur">${engineOptions(s, store.get("moteur", s.moteurs_voix[0]))}</select></div>
        <div><label for="st-voix">Voix</label><select id="st-voix"></select></div></div>
        <label class="drop small" for="st-musique"><span id="st-mus-nom">🎵 Musique de fond libre de droits (facultatif) — ambiance conseillée : ${esc(v.ambiance_musique)}</span><input type="file" id="st-musique" accept="audio/*"></label>
        <button class="primary" id="btn-fab">🎬 Fabriquer la vidéo</button>
        <div class="actions"><button class="secondary" id="btn-var">🎲 Tester plusieurs accroches</button><button class="secondary" id="btn-seo">🔎 Référencement Google / YouTube</button>${UI.reportButton("studio", v.titre + " — " + v.scenes.map((x) => x.voix).join(" "))}</div>
      </section><div id="r-fab"></div>`;
    bindVoicePickers(s, "st-moteur", "st-voix");
    document.querySelectorAll("input[data-scene]").forEach((inp) => (inp.onchange = async () => {
      const i = inp.dataset.scene, f = inp.files[0];
      if (!f) return;
      $("sc-in-" + i).textContent = "Envoi…";
      try { st.sceneImages[i] = (await UI.upload(f)).id; $("sc-in-" + i).textContent = "🖼️ " + f.name + " ✓"; }
      catch (e) { $("sc-in-" + i).textContent = e.message; }
    }));
    $("st-musique").onchange = async (e) => {
      const f = e.target.files[0];
      if (!f) return;
      $("st-mus-nom").textContent = "Envoi…";
      try { st.musique = (await UI.upload(f)).id; $("st-mus-nom").textContent = "🎵 " + f.name + " ✓"; } catch (err) { $("st-mus-nom").textContent = err.message; }
    };
    $("btn-fab").onclick = () => fabricate(s);
    $("btn-var").onclick = () => variantsForm(s);
    $("btn-seo").onclick = () => seoPack();
  }

  async function fabricate(s) {
    const btn = $("btn-fab"), box = $("r-fab");
    const v = JSON.parse(JSON.stringify(st.version));
    v.scenes.forEach((sc, i) => { sc.haut = $("sc-h-" + i).value; sc.bas = $("sc-b-" + i).value; sc.voix = $("sc-v-" + i).value; });
    st.version = v;
    btn.disabled = true;
    try {
      box.innerHTML = UI.loading("Mise en file d'attente…");
      const job = await UI.api("studio/fabriquer", {
        gabarit: "citation", version: v, moteur: $("st-moteur").value, voix: $("st-voix").value,
        images: st.sceneImages, musique: st.musique || null, style: st.style
      });
      showResult(await follow(job.travail, box), s, box);
    } catch (e) {
      box.innerHTML = `<div class="card err" role="alert">${esc(e.message)}</div>`;
    } finally {
      btn.disabled = false;
    }
  }

  async function follow(id, box) {
    return UI.waitJob(id, (etape) => (box.innerHTML = UI.loading("Fabrication : " + (etape || "…"))));
  }

  async function showResult(r, s, box) {
    box = box || $("r-studio");
    myVideos(true);
    const url = await UI.fileUrl(r.video);
    const voixUrl = r.voix ? await UI.fileUrl(r.voix) : null;
    const v = st.version;
    box.innerHTML = `<section class="card"><h2>✅ Votre vidéo est prête</h2>
      <video class="result" src="${url}" controls playsinline></video>
      <div class="actions">
        <a class="secondary" href="${url}" download="coach-viral.mp4">⬇️ Télécharger la vidéo</a>
        ${voixUrl ? `<a class="secondary" href="${voixUrl}" download="voix-off.mp3">🎙️ Exporter la voix off</a>` : ""}
        ${v ? `<button class="secondary" id="btn-pub">🚀 Préparer la publication</button>` : ""}
        ${UI.reportButton("video", v ? v.titre : "vidéo", r.video)}
      </div>
      ${v ? `<h3>Légende</h3><div class="pre">${esc(v.legende)}\n\n${esc((v.hashtags || []).map((h) => (h[0] === "#" ? h : "#" + h)).join(" "))}</div>` : ""}
    </section>`;
    if (v) $("btn-pub").onclick = () => g.CV.show("publier", v.titre + "\n" + v.scenes.map((x) => x.voix).join(" "));
  }

  async function refStyle(files) {
    const list = Array.prototype.slice.call(files, 0, 4);
    if (!list.length) return;
    const res = $("ref-res");
    try {
      const imgs = await Promise.all(list.map(Media.shrinkImage));
      $("ref-thumbs").innerHTML = imgs.map((src) => `<img alt="" src="${src}">`).join("");
      res.innerHTML = UI.loading("L'IA mesure le style…");
      const d = await UI.api("studio/style", { images: imgs.map(Media.base64) });
      st.style = d.citation;
      st.faceStyle = d.face_camera;
      const c = d.face_camera;
      res.innerHTML = `<p><strong>Modèle détecté : ${d.gabarit === "face_camera" ? "face caméra" : "citation"}</strong></p><p class="note">${esc(d.description)}</p>
        <div class="chips">${[c.couleur_texte, c.couleur_mot_actif, c.couleur_contour, c.titre_couleur_boite, c.titre_couleur_bordure, d.citation.couleur]
          .map((col) => `<span class="chip"><i class="swatch" style="background:${/^#[0-9a-f]{6}$/i.test(col) ? col : "#000"}"></i>${esc(col)}</span>`).join("")}</div>
        <p class="note">Ce style sera utilisé pour vos prochaines vidéos.</p>`;
      if (d.gabarit === "face_camera") { store.set("studio.mode", "face"); const r = document.querySelector('input[value="face"]'); if (r) { r.checked = true; renderForm(await sante(), "face"); } }
    } catch (e) {
      res.innerHTML = `<p class="err">${esc(e.message)}</p>`;
    }
  }

  async function showClips(r, box) {
    myVideos(true);
    const items = await Promise.all(r.clips.map(async (c) => ({ ...c, url: await UI.fileUrl(c.video) })));
    box.innerHTML = items.map((c, i) => `<section class="card"><h2>Clip ${i + 1} · ${esc(c.titre)}</h2>
      <p class="note">Potentiel ${c.score}/100 · de ${Math.floor(c.debut / 60)}:${String(Math.round(c.debut % 60)).padStart(2, "0")} à ${Math.floor(c.fin / 60)}:${String(Math.round(c.fin % 60)).padStart(2, "0")} — ${esc(c.pourquoi)}</p>
      <video class="result" src="${c.url}" controls playsinline></video>
      <div class="actions"><a class="secondary" href="${c.url}" download="clip-${i + 1}.mp4">⬇️ Télécharger</a></div></section>`).join("");
  }

  /* ---------------- Variantes d'accroche + panel de spectateurs virtuels ---------------- */

  /* Lit les textes modifiés à la main dans l'éditeur de scènes. */
  function currentVersion() {
    const v = JSON.parse(JSON.stringify(st.version));
    v.scenes.forEach((sc, i) => { if ($("sc-h-" + i)) { sc.haut = $("sc-h-" + i).value; sc.bas = $("sc-b-" + i).value; sc.voix = $("sc-v-" + i).value; } });
    return v;
  }

  function variantsForm(s) {
    const box = $("r-fab");
    box.innerHTML = `<section class="card"><h2>🎲 Même vidéo, accroches différentes</h2>
      <p class="note">Le coach écrit plusieurs accroches et mises en scène pour la même vidéo. Un panel de 30 spectateurs virtuels (simulés par l'IA, aucune vue réelle) les compare avant que vous publiiez.</p>
      <div class="row"><div><label for="var-n">Nombre de variantes</label><select id="var-n"><option>5</option><option selected>10</option><option>20</option><option>30</option></select></div>
      <div><label for="var-public">Public visé <small>(facultatif)</small></label><input type="text" id="var-public" placeholder="ex. adultes débutants"></div></div>
      <button class="primary" id="var-go">Générer et faire tester</button></section><div id="var-res"></div>`;
    $("var-go").onclick = async () => {
      const b = $("var-go"), res = $("var-res");
      b.disabled = true;
      res.innerHTML = UI.loading("Le coach écrit les accroches, puis le panel les teste…");
      try {
        st.var = await UI.api("studio/variantes", { version: currentVersion(), nombre: $("var-n").value, public: $("var-public").value });
        renderVariants(s);
      } catch (e) { res.innerHTML = `<div class="card err">${esc(e.message)}</div>`; }
      finally { b.disabled = false; }
    };
  }

  function renderVariants(s) {
    const d = st.var, byIdx = Object.fromEntries(d.panel.resultats.map((r) => [r.index, r]));
    const top = new Set(d.classement.slice(0, 5));
    $("var-res").innerHTML = `<section class="card"><h2>Résultat du panel</h2><p>${esc(d.panel.synthese)}</p>
      <p class="note">Estimations d'une simulation : à confirmer avec vos vraies statistiques.</p>
      ${d.classement.map((i, rang) => {
        const v = d.variantes[i], r = byIdx[i] || { retention_2s: 0, note: 0, points_forts: "", risques: "" };
        return `<div class="theme"><label class="theme-top" style="font-weight:400"><span><input type="checkbox" class="var-ok" value="${i}"${top.has(i) ? " checked" : ""}>
          <strong>#${rang + 1} ${esc(v.nom)}</strong> <span class="tag">${esc(v.type_accroche)}</span></span>
          <strong class="n-${UI.level(r.note, 10)}">${Math.round(r.retention_2s)} %</strong></label>
          <div class="pre">« ${esc(v.accroche.haut)} »${v.accroche.voix ? `<br><span class="note">🎙️ ${esc(v.accroche.voix)}</span>` : ""}</div>
          <p class="note">Note ${Math.round(r.note)}/10 · ✅ ${esc(r.points_forts)} · ⚠️ ${esc(r.risques)}</p></div>`;
      }).join("")}
      <details><summary><strong>Les ${d.panel.spectateurs.length} spectateurs virtuels</strong></summary><ul class="clean">
        ${d.panel.spectateurs.map((p) => `<li><strong>${esc(p.profil)}</strong> → variante ${esc(d.variantes[p.variante_preferee]?.nom || "?")} : « ${esc(p.reaction)} »</li>`).join("")}</ul></details>
      <button class="primary" id="var-fab">🎬 Fabriquer les variantes cochées</button>
      <p class="note">Conseil : publiez les meilleures à quelques jours d'écart plutôt que toutes d'un coup ; les plateformes pénalisent les publications en double.</p></section>
      <div id="var-out"></div>`;
    $("var-fab").onclick = async () => {
      const chosen = [...document.querySelectorAll(".var-ok:checked")].map((x) => d.variantes[+x.value]);
      if (!chosen.length) return UI.toast("Cochez au moins une variante.");
      const b = $("var-fab"), out = $("var-out");
      b.disabled = true;
      try {
        const job = await UI.api("studio/fabriquer-variantes", {
          version: currentVersion(), variantes: chosen, moteur: $("st-moteur").value, voix: $("st-voix").value, images: st.sceneImages, musique: st.musique || null
        });
        const r = await UI.waitJob(job.travail, (etape) => (out.innerHTML = UI.loading(etape || "…")));
        const items = await Promise.all(r.variantes.map(async (v) => ({ ...v, url: await UI.fileUrl(v.video) })));
        out.innerHTML = items.map((v, i) => `<section class="card"><h2>${esc(v.nom)}</h2><p class="pre">« ${esc(v.accroche)} »</p>
          <video class="result" src="${v.url}" controls playsinline preload="metadata"></video>
          <div class="actions"><a class="secondary" href="${v.url}" download="variante-${i + 1}.mp4">⬇️ Télécharger</a></div>
          <div class="pre">${esc(v.legende)}\n\n${esc((v.hashtags || []).map((h) => (h[0] === "#" ? h : "#" + h)).join(" "))}</div></section>`).join("");
        myVideos(true);
      } catch (e) { out.innerHTML = `<div class="card err">${esc(e.message)}</div>`; }
      finally { b.disabled = false; }
    };
  }

  /* ---------------- Référencement Google / YouTube ---------------- */

  async function seoPack() {
    const box = $("r-fab");
    box.innerHTML = UI.loading("Recherche des mots-clés et des vidéos qui se classent (30 à 60 s)…");
    try {
      const d = await UI.api("studio/referencement", { version: currentVersion() });
      const tags = (a) => esc(a.map((h) => (h[0] === "#" ? h : "#" + h)).join(" "));
      const copy = (txt) => `<button class="secondary seo-copy" data-t="${esc(txt)}">Copier</button>`;
      box.innerHTML = `<section class="card"><h2>🔎 Mots-clés</h2>
        <table class="script"><tbody>${d.mots_cles.map((k) => `<tr><td>${esc(k.mot)}</td><td>${esc(k.intention)}<div class="vis">volume ${esc(k.volume)} · concurrence ${esc(k.concurrence)}</div></td></tr>`).join("")}</tbody></table>
        <p class="note">Signaux utilisés : ${d.signaux.web ? "recherche web" : "pas de recherche web"}, ${d.signaux.youtube} vidéos YouTube.${d.signaux.youtube ? "" : " (Ajoutez une clé YOUTUBE_API_KEY pour plus de précision.)"}</p></section>
        <section class="card"><h2>▶️ YouTube</h2><h3>Titre</h3><div class="pre">${esc(d.youtube.titre)}</div>${copy(d.youtube.titre)}
        <h3>Description</h3><div class="pre">${esc(d.youtube.description)}</div>${copy(d.youtube.description)}
        <h3>Tags</h3><p class="hashtags">${esc(d.youtube.tags.join(", "))}</p></section>
        <section class="card"><h2>🌐 Page web pour Google</h2><p class="note">Une page de votre site qui contient la vidéo et répond aux questions des internautes : c'est ce qui permet d'apparaître sur Google.</p>
        <h3>Titre (balise title)</h3><div class="pre">${esc(d.page_web.titre)}</div>${copy(d.page_web.titre)}
        <h3>Meta description</h3><div class="pre">${esc(d.page_web.meta_description)}</div>${copy(d.page_web.meta_description)}
        <h3>Sections</h3><ul class="clean">${d.page_web.titres_h2.map((h) => `<li>${esc(h)}</li>`).join("")}</ul>
        <h3>Questions fréquentes</h3><ul class="clean">${d.page_web.questions_faq.map((h) => `<li>${esc(h)}</li>`).join("")}</ul></section>
        <section class="card"><h2>#️⃣ Hashtags</h2><p><strong>TikTok</strong> <span class="hashtags">${tags(d.hashtags.tiktok)}</span></p>
        <p><strong>Instagram</strong> <span class="hashtags">${tags(d.hashtags.instagram)}</span></p><p><strong>YouTube</strong> <span class="hashtags">${tags(d.hashtags.youtube)}</span></p>
        <h3>Conseils</h3><ul class="clean">${d.conseils.map((c) => `<li>${esc(c)}</li>`).join("")}</ul>
        ${d.sources.length ? `<p class="note">${d.sources.slice(0, 5).map((u, k) => /^https:\/\//.test(u) ? `<a href="${esc(u)}" target="_blank" rel="noopener">source ${k + 1}</a>` : "").join(" · ")}</p>` : ""}</section>`;
      box.querySelectorAll(".seo-copy").forEach((b) => (b.onclick = () => UI.copy(b.dataset.t)));
    } catch (e) { box.innerHTML = `<div class="card err">${esc(e.message)}</div>`; }
  }

  /* ---------------- Mes vidéos ---------------- */

  const TYPES = { citation: "Citation", face_camera: "Face caméra", clips: "Clips", variantes: "Variantes" };
  async function myVideos(countOnly) {
    const list = $("mv-list"), nb = $("mv-nb");
    if (!list) return;
    let d;
    try { d = await UI.get("videos"); } catch (e) { list.innerHTML = `<p class="err">${esc(e.message)}</p>`; return; }
    nb.textContent = d.videos.length ? `(${d.videos.length})` : "";
    if (countOnly && !$("mes-videos").open) return;
    if (!d.videos.length) { list.innerHTML = `<p class="note">Aucune vidéo pour l'instant. Elles sont gardées ${d.conservation_jours} jours.</p>`; return; }
    list.innerHTML = `<p class="note">Gardées ${d.conservation_jours} jours.</p>` + d.videos.map((v) => {
      const videos = v.fichiers.filter((f) => f.endsWith(".mp4"));
      return `<div class="theme" data-id="${v.id}"><div class="theme-top"><strong>${esc(v.titre || TYPES[v.type] || "Vidéo")}</strong>
        <span class="note">${esc(TYPES[v.type] || "")} · ${new Date(v.date).toLocaleDateString("fr-FR")}</span></div>
        <div class="mv-player"></div>
        <div class="actions">${videos.map((f, i) => `<button class="secondary mv-voir" data-f="${f}">▶️ ${videos.length > 1 ? "Clip " + (i + 1) : "Voir"}</button>`).join("")}
        <button class="secondary mv-suppr">🗑️ Supprimer</button></div></div>`;
    }).join("");
    list.querySelectorAll(".mv-voir").forEach((b) => (b.onclick = async () => {
      const box = b.closest(".theme").querySelector(".mv-player");
      try {
        const url = await UI.fileUrl(b.dataset.f);
        box.innerHTML = `<video class="result" src="${url}" controls playsinline autoplay></video><a class="secondary" href="${url}" download="coach-viral.mp4">⬇️ Télécharger</a>`;
      } catch (e) { UI.toast(e.message); }
    }));
    list.querySelectorAll(".mv-suppr").forEach((b) => (b.onclick = async () => {
      if (!confirm("Supprimer cette vidéo ?")) return;
      try { await UI.del("videos/" + b.closest(".theme").dataset.id); myVideos(); } catch (e) { UI.toast(e.message); }
    }));
  }

  /* ---------------- Radar de tendances ---------------- */

  async function radar(el) {
    let d;
    try { d = await UI.get("radar"); } catch (e) { el.innerHTML = ""; return; }
    const niches = d.niches;
    const potColor = (p) => "n-" + UI.level(p, 100);
    el.innerHTML = `<section class="card radar"><h2>📡 Radar de tendances</h2>
      <p class="note">Un bot cherche ce qui monte cette semaine dans vos niches (web, YouTube Shorts, Reddit) et propose des thèmes à filmer.${d.planifie ? " Il tourne aussi tout seul chaque jour." : ""}</p>
      <details${niches.length ? "" : " open"}><summary><strong>Mes niches (${niches.length}/5)</strong></summary>
        <div id="rd-list">${(niches.length ? niches : [{ nom: "", subreddits: [] }]).map((n, i) => nicheRow(n, i)).join("")}</div>
        <div class="actions"><button class="secondary" id="rd-add" type="button">＋ Ajouter une niche</button><button class="secondary" id="rd-save" type="button">Enregistrer</button></div>
      </details>
      <button class="primary" id="rd-go">${d.en_cours ? "Recherche en cours…" : "🔎 Chercher les tendances maintenant"}</button>
      <div id="rd-res">${niches.map((n) => results(n.nom, d.resultats[n.nom])).join("")}</div></section>`;
    function nicheRow(n, i) {
      return `<div class="niche" data-i="${i}"><div class="row"><div><label>Niche</label><input type="text" class="rd-nom" value="${esc(n.nom)}" placeholder="ex. capoeira débutants"></div>
        <div><label>Langue</label><select class="rd-langue">${["fr", "pt", "en"].map((l) => `<option${l === (n.langue || "fr") ? " selected" : ""}>${l}</option>`).join("")}</select></div></div>
        <label>Public <small>(facultatif)</small></label><input type="text" class="rd-public" value="${esc(n.public || "")}">
        <label>Subreddits <small>(facultatif, ex. capoeira fitness)</small></label><input type="text" class="rd-subs" value="${esc((n.subreddits || []).join(" "))}"></div>`;
    }
    function results(nom, r) {
      if (!r) return `<h3>${esc(nom)}</h3><p class="note">Pas encore de résultat.</p>`;
      return `<h3>${esc(nom)} <span class="note">· ${new Date(r.date).toLocaleDateString("fr-FR")} · ${r.signaux.youtube} vidéos YouTube, ${r.signaux.reddit} posts Reddit${r.signaux.web ? ", recherche web" : ""}</span></h3>` +
        r.themes.map((t) => `<div class="theme"><div class="theme-top"><strong>${esc(t.theme)}</strong><strong class="${potColor(t.potentiel)}">${Math.round(t.potentiel)}</strong></div>
          <p class="note">${esc(t.pourquoi_maintenant)} · concurrence ${esc(t.concurrence)} · ${esc(t.format)}</p>
          <ul class="clean">${t.accroches.map((a) => `<li>« ${esc(a)} »</li>`).join("")}</ul>
          ${t.sources.length ? `<p class="note">${t.sources.slice(0, 3).map((u, k) => /^https:\/\//.test(u) ? `<a href="${esc(u)}" target="_blank" rel="noopener">source ${k + 1}</a>` : "").join(" · ")}</p>` : ""}
          <div class="actions"><button class="secondary rd-film" data-sujet="${esc(t.theme + " — " + t.accroches[0])}">🎬 Créer la vidéo</button>${UI.reportButton("radar", t.theme)}</div></div>`).join("");
    }
    const collect = () => [...el.querySelectorAll(".niche")].map((row) => ({
      nom: row.querySelector(".rd-nom").value.trim(), langue: row.querySelector(".rd-langue").value,
      public: row.querySelector(".rd-public").value.trim(), subreddits: row.querySelector(".rd-subs").value.trim()
    })).filter((n) => n.nom);
    $("rd-add").onclick = () => {
      const list = $("rd-list");
      if (list.children.length >= 5) return UI.toast("5 niches au maximum.");
      list.insertAdjacentHTML("beforeend", nicheRow({ nom: "", subreddits: [] }, list.children.length));
    };
    $("rd-save").onclick = async () => {
      try { await UI.api("radar/niches", { niches: collect() }); UI.toast("Niches enregistrées"); radar(el); } catch (e) { UI.toast(e.message); }
    };
    $("rd-go").onclick = async () => {
      const b = $("rd-go");
      b.disabled = true;
      try {
        await UI.api("radar/niches", { niches: collect() });
        await UI.api("radar/lancer", {});
        b.textContent = "Recherche en cours… (1 à 2 min par niche)";
        for (;;) {
          await new Promise((r) => setTimeout(r, 4000));
          const s = await UI.get("radar");
          if (!s.en_cours) break;
        }
        radar(el);
      } catch (e) { UI.toast(e.message); b.disabled = false; }
    };
    el.querySelectorAll(".rd-film").forEach((b) => (b.onclick = () => {
      st.sujetPrefill = b.dataset.sujet;
      store.set("studio.mode", "sujet");
      g.CV.show("studio");
    }));
  }

  /* ---------------- Voix ---------------- */

  async function viewVoix(vue) {
    vue.innerHTML = UI.loading("Chargement…");
    let s, ech;
    try { s = await sante(); ech = await UI.get("voix/echantillon"); } catch (e) { vue.innerHTML = `<div class="card err">${esc(e.message)}</div>`; return; }
    const canClone = s.clonage.length > 0;
    vue.innerHTML = `
      <h1>Voix off</h1>
      <p class="lead">Testez les voix, ou clonez la vôtre pour que vos vidéos parlent avec votre voix.</p>
      <section class="card"><h2>Essayer une voix</h2>
        <label for="vx-texte">Texte</label><textarea id="vx-texte" rows="3">Le pire bruit dans un couple, ce n'est pas les cris. C'est le silence.</textarea>
        <div class="row"><div><label for="vx-moteur">Moteur</label><select id="vx-moteur">${engineOptions(s, store.get("moteur", s.moteurs_voix[0])).replace(/<option value="aucune".*$/, "")}</select></div>
        <div><label for="vx-voix">Voix</label><select id="vx-voix"></select></div></div>
        <button class="primary" id="vx-go">▶️ Générer</button><div id="vx-res"></div>
      </section>
      <section class="card"><h2>🧬 Cloner ma voix</h2>
        ${canClone ? `<p>État : <strong id="vx-etat">${ech.enregistre ? "voix enregistrée ✓" : "aucune voix enregistrée"}</strong></p>
        <p class="note">Lisez la phrase ci-dessous à voix haute, dans un endroit calme, pendant 10 à 30 secondes (ajoutez quelques phrases de votre choix). Seule votre propre voix est autorisée.</p>
        <div class="pre" id="vx-phrase">…</div>
        <div class="actions"><button class="secondary" id="vx-rec">⏺️ Enregistrer</button>
          <label class="secondary" for="vx-file" style="cursor:pointer">📁 Ou choisir un fichier audio</label><input type="file" id="vx-file" accept="audio/*" hidden></div>
        <audio id="vx-ecoute" controls hidden></audio>
        <label class="chip" style="margin-top:12px"><input type="checkbox" id="vx-ok"> Je confirme que c'est ma propre voix et j'accepte qu'elle soit reproduite pour mes vidéos.</label>
        <div class="actions"><button class="primary" id="vx-send" disabled>Enregistrer ma voix</button></div>
        ${ech.enregistre ? `<button class="secondary" id="vx-del">🗑️ Supprimer ma voix</button>` : ""}
        <p class="note">Les voix clonées contiennent un filigrane inaudible qui indique qu'elles sont générées par IA.</p>`
        : `<p class="note">Le clonage n'est pas activé sur ce serveur : il faut Chatterbox (gratuit, avec une carte graphique) ou une clé fal.ai. Voir le guide d'installation.</p>`}
      </section>`;
    bindVoicePickers(s, "vx-moteur", "vx-voix");
    $("vx-go").onclick = async () => {
      const btn = $("vx-go"), res = $("vx-res");
      btn.disabled = true;
      res.innerHTML = UI.loading("Génération de la voix…");
      try {
        const job = await UI.api("voix/essai", { texte: $("vx-texte").value, moteur: $("vx-moteur").value, voix: $("vx-voix").value });
        const r = await UI.waitJob(job.travail);
        const url = await UI.fileUrl(r.voix);
        const wav = await UI.fileUrl(r.wav);
        res.innerHTML = `<audio src="${url}" controls autoplay></audio><div class="actions"><a class="secondary" href="${url}" download="voix.mp3">⬇️ MP3</a><a class="secondary" href="${wav}" download="voix.wav">⬇️ WAV</a></div>`;
      } catch (e) {
        res.innerHTML = `<p class="err">${esc(e.message)}</p>`;
      } finally { btn.disabled = false; }
    };
    if (!canClone) return;
    UI.get("voix/phrase?langue=" + store.get("langue", "fr")).then((p) => ($("vx-phrase").textContent = p.phrase)).catch(() => {});
    const ready = () => ($("vx-send").disabled = !(st.enreg && $("vx-ok").checked));
    $("vx-ok").onchange = ready;
    $("vx-file").onchange = (e) => { if (e.target.files[0]) { st.enreg = e.target.files[0]; preview(); ready(); } };
    function preview() { const a = $("vx-ecoute"); a.src = URL.createObjectURL(st.enreg); a.hidden = false; }
    let rec = null;
    $("vx-rec").onclick = async () => {
      const b = $("vx-rec");
      if (rec) { rec.stop(); return; }
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true } });
        const chunks = [];
        rec = new MediaRecorder(stream);
        rec.ondataavailable = (e) => chunks.push(e.data);
        rec.onstop = () => {
          stream.getTracks().forEach((t) => t.stop());
          const type = (rec.mimeType || "audio/webm").split(";")[0];
          st.enreg = new File(chunks, "voix." + (type.includes("mp4") ? "m4a" : type.includes("ogg") ? "ogg" : "webm"), { type });
          rec = null; b.textContent = "⏺️ Recommencer"; preview(); ready();
        };
        rec.start();
        b.textContent = "⏹️ Arrêter";
      } catch (e) { UI.toast("Micro inaccessible : autorisez-le, ou choisissez un fichier."); }
    };
    $("vx-send").onclick = async () => {
      const btn = $("vx-send");
      btn.disabled = true;
      try {
        const up = await UI.upload(st.enreg);
        const r = await UI.api("voix/echantillon", { fichier: up.id, consentement: true });
        $("vx-etat").textContent = `voix enregistrée ✓ (${Math.round(r.duree)} s)`;
        UI.toast("Votre voix est enregistrée");
      } catch (e) { UI.toast(e.message); }
      finally { ready(); }
    };
    if ($("vx-del")) $("vx-del").onclick = async () => { await UI.del("voix/echantillon"); $("vx-etat").textContent = "aucune voix enregistrée"; UI.toast("Voix supprimée"); };
  }

  g.StudioViews = { studio: viewStudio, voix: viewVoix, radar, sante };
})(window);
