/* Outils communs : texte échappé, stockage local, appels au serveur, messages. */
(function (g) {
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  var store = {
    get: function (k, d) { try { var v = localStorage.getItem("cv." + k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem("cv." + k, JSON.stringify(v)); } catch (e) { /* stockage indisponible */ } },
    del: function (k) { try { localStorage.removeItem("cv." + k); } catch (e) { /* stockage indisponible */ } }
  };

  function headers(extra) {
    return Object.assign({ "x-code-acces": store.get("code", ""), "x-cle": store.get("cle", "") }, extra || {});
  }

  async function request(method, service, body, type, retried) {
    var res;
    var init = { method: method, headers: headers(type ? { "Content-Type": type } : {}) };
    if (body !== undefined) init.body = body;
    try {
      res = await fetch("api/" + service, init);
    } catch (e) {
      throw new Error("Pas de connexion au serveur. Vérifiez votre réseau.");
    }
    var data = {};
    try { data = await res.json(); } catch (e) { /* réponse vide */ }
    if (res.status === 402 && g.CV && g.CV.subscribe) g.CV.subscribe();
    /* Code d'accès manquant ou faux : on le demande tout de suite, puis on réessaie une fois. */
    if (res.status === 401 && data.code_requis && !retried) {
      var code = g.prompt("Code d'accès : il est affiché dans la fenêtre « Coach Viral » sur votre PC.", store.get("code", ""));
      if (code && code.trim()) { store.set("code", code.trim()); return request(method, service, body, type, true); }
    }
    if (!res.ok) throw new Error(data.erreur || "Erreur " + res.status);
    return data;
  }

  function api(service, body) {
    return request("POST", service, JSON.stringify(Object.assign({ langue: store.get("langue", "fr") }, body)), "application/json");
  }
  function get(service) { return request("GET", service); }
  function del(service) { return request("DELETE", service); }
  function upload(file) {
    return request("POST", "fichier", file, file.type || "application/octet-stream");
  }

  /* Suit une fabrication jusqu'à la fin. */
  async function waitJob(id, onStep) {
    for (;;) {
      var j = await get("travaux/" + id);
      if (onStep) onStep(j.etape);
      if (j.etat === "termine") return j.resultat;
      if (j.etat === "erreur") throw new Error(j.erreur);
      await new Promise(function (r) { setTimeout(r, 1500); });
    }
  }

  /* Adresse d'un fichier produit (les en-têtes ne passent pas dans <video src>, d'où le passage par un blob). */
  async function fileUrl(name) {
    var res = await fetch("api/fichiers/" + name, { headers: headers() });
    if (!res.ok) throw new Error("Fichier indisponible.");
    return URL.createObjectURL(await res.blob());
  }

  var toastTimer;
  function toast(msg) {
    var t = document.querySelector(".toast");
    if (!t) { t = document.createElement("div"); t.className = "toast"; t.setAttribute("role", "status"); document.body.appendChild(t); }
    t.textContent = msg;
    t.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { t.hidden = true; }, 2400);
  }

  async function copy(text) {
    try { await navigator.clipboard.writeText(text); toast("Copié !"); }
    catch (e) { toast("Copie impossible : sélectionnez le texte à la main."); }
  }

  function level(note, max) {
    var r = note / max;
    return r >= 0.7 ? "good" : r >= 0.45 ? "mid" : "bad";
  }

  function loading(msg) {
    return '<div class="card loading"><div class="spin"></div><span>' + esc(msg) + "</span></div>";
  }

  /* Bouton « Signaler » sous un contenu produit par l'IA. */
  function reportButton(type, contenu, video) {
    return '<button class="ghost signaler" type="button" data-type="' + esc(type) + '" data-contenu="' + esc(String(contenu || "").slice(0, 1500)) + '"' +
      (video ? ' data-video="' + esc(video) + '"' : "") + ' title="Signaler un contenu choquant, faux ou inapproprié">⚑ Signaler</button>';
  }
  document.addEventListener("click", async function (ev) {
    var b = ev.target.closest && ev.target.closest(".signaler");
    if (!b) return;
    var raison = g.prompt("Qu'est-ce qui ne va pas dans ce contenu ? (choquant, faux, dangereux, droits d'auteur…)");
    if (!raison || !raison.trim()) return;
    try {
      await api("signaler", { type: b.dataset.type, contenu: b.dataset.contenu, video: b.dataset.video || null, raison: raison.trim() });
      toast("Merci, le signalement est enregistré.");
    } catch (e) { toast(e.message); }
  });

  g.UI = { esc: esc, store: store, api: api, get: get, del: del, upload: upload, waitJob: waitJob, fileUrl: fileUrl, toast: toast, copy: copy, level: level, loading: loading, reportButton: reportButton };
})(window);
