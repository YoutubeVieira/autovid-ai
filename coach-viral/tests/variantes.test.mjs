import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtemp } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { applyVariant, ranking, variants, panel, seo, VariantesSchema, PanelSchema, SeoSchema, MAX_VARIANTES } from "../lib/variantes.mjs";
import { jsonSchemaOf } from "../lib/gemini.mjs";
import { createServer } from "../server.mjs";

const VERSION = {
  titre: "La patience de la roda", legende: "L", hashtags: ["capoeira"], ambiance_musique: "", pourquoi_mieux: "",
  scenes: [
    { haut: "Accroche d'origine", bas: "", voix: "Accroche d'origine.", prompt_image: "", duree: 3 },
    { haut: "Scène 1", bas: "", voix: "Un.", prompt_image: "", duree: 3 },
    { haut: "Scène 2", bas: "", voix: "Deux.", prompt_image: "", duree: 3 }
  ]
};
const V = (i, extra = {}) => ({
  nom: "Variante " + i, type_accroche: ["question", "chiffre", "erreur"][i % 3],
  accroche: { haut: "Accroche " + i, bas: "", voix: "Accroche numéro " + i + "." },
  mise_en_scene: { zoom: i % 2 ? "out" : "in", couleur_texte: "#FFD400", taille_texte: 60, ordre_scenes: [2, 1] },
  legende: "Légende " + i, hashtags: ["capoeira", "v" + i], ...extra
});

test("variante appliquée : nouvelle accroche, ordre des scènes, style borné", () => {
  const { version, style } = applyVariant(VERSION, V(1));
  assert.deepEqual(version.scenes.map((s) => s.haut), ["Accroche 1", "Scène 2", "Scène 1"]);
  assert.equal(version.scenes[0].voix, "Accroche numéro 1.");
  assert.deepEqual(style, { couleur: "#FFD400", taille: 60, zoom: "out" });
  assert.equal(version.legende, "Légende 1");
  /* Ordre invalide ou couleur invalide : on garde l'ordre d'origine, pas de couleur forcée, taille bornée. */
  const bad = applyVariant(VERSION, V(2, { mise_en_scene: { zoom: "in", couleur_texte: "rouge", taille_texte: 200, ordre_scenes: [0, 1, 1] } }));
  assert.deepEqual(bad.version.scenes.map((s) => s.haut), ["Accroche 2", "Scène 1", "Scène 2"]);
  assert.equal(bad.style.couleur, undefined);
  assert.equal(bad.style.taille, 66);
});

test("classement par note × rétention", () => {
  assert.deepEqual(ranking({ resultats: [{ index: 0, retention_2s: 40, note: 6 }, { index: 1, retention_2s: 70, note: 7 }, { index: 2, retention_2s: 80, note: 4 }] }), [1, 2, 0]);
});

test("formats de réponse acceptés aussi par Gemini", () => {
  for (const s of [VariantesSchema, PanelSchema, SeoSchema]) assert.equal(jsonSchemaOf(s).type, "object");
});

function fakeClient(outputs) {
  const calls = [];
  return {
    calls,
    beta: { messages: {
      async create() { return { stop_reason: "end_turn", content: [{ type: "text", text: "Signal : ginga débutant https://exemple.fr" }] }; },
      async parse(p) { calls.push(p); const t = JSON.stringify(p.messages[0].content); const k = Object.keys(outputs).find((m) => t.includes(m)); return { stop_reason: "end_turn", parsed_output: outputs[k] }; }
    } }
  };
}

const PANEL = {
  resultats: [0, 1, 2].map((i) => ({ index: i, retention_2s: 50 + i * 10, note: 5 + i, points_forts: "x", risques: "y" })),
  spectateurs: [{ profil: "17 ans, TikTok", variante_preferee: 2, reaction: "Je regarde la suite." }],
  synthese: "La variante 2 accroche le mieux."
};
const SEO = {
  mots_cles: [{ mot: "capoeira débutant", intention: "apprendre", volume: "inconnu", concurrence: "moyenne" }],
  youtube: { titre: "Capoeira débutant : 3 erreurs", description: "…", tags: ["capoeira"] },
  page_web: { titre: "Capoeira débutant", meta_description: "…", titres_h2: ["La ginga"], questions_faq: ["Par où commencer ?"] },
  hashtags: { tiktok: ["capoeira"], instagram: ["capoeira"], youtube: ["shorts"] }, conseils: ["Publier une page avec la vidéo"], sources: []
};

test("demandes à l'IA : nombre de variantes borné, panel de 30, référencement sans manipulation", async () => {
  const c = fakeClient({ "variants of THE SAME video": { variantes: [V(0)] }, "Simulate a panel": PANEL, "search-optimisation pack": SEO });
  await variants(c, { version: VERSION, nombre: 99 });
  assert.match(c.calls[0].messages[0].content, new RegExp(`Write ${MAX_VARIANTES} variants`));
  await panel(c, { version: VERSION, variantes: [V(0), V(1)] });
  assert.match(c.calls[1].messages[0].content, /panel of 30 diverse/);
  const r = await seo(c, { sujet: "capoeira débutant" });
  assert.match(c.calls[2].messages[0].content, /Never suggest fake views, bots/);
  assert.equal(r.signaux.web, true);
  await assert.rejects(seo(c, {}), /sujet/);
});

async function withServer(opts, fn) {
  const srv = createServer(opts).listen(0);
  await new Promise((r) => srv.once("listening", r));
  try { await fn(`http://127.0.0.1:${srv.address().port}`); } finally { srv.close(); }
}
const post = (base, p, body) => fetch(base + p, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });

test("serveur : variantes + panel, puis fabrication de 3 vidéos et galerie", { timeout: 300_000 }, async () => {
  process.env.IMAGES = "aucun";
  const dataDir = await mkdtemp(path.join(tmpdir(), "t-var-"));
  const client = fakeClient({ "variants of THE SAME video": { variantes: [V(0), V(1), V(2)] }, "Simulate a panel": PANEL });
  await withServer({ client, dataDir, env: { VOIX_MOTEURS: "test" } }, async (base) => {
    const r = await post(base, "/api/studio/variantes", { version: VERSION, nombre: 3 });
    assert.equal(r.status, 200);
    const d = await r.json();
    assert.equal(d.variantes.length, 3);
    assert.deepEqual(d.classement, [2, 1, 0]);
    assert.equal((await post(base, "/api/studio/fabriquer-variantes", { version: VERSION, variantes: [] })).status, 400);
    const f = await post(base, "/api/studio/fabriquer-variantes", { version: VERSION, variantes: d.variantes, moteur: "test" });
    assert.equal(f.status, 202);
    const id = (await f.json()).travail;
    let j;
    for (let i = 0; i < 400; i++) {
      j = await (await fetch(`${base}/api/travaux/${id}`)).json();
      if (j.etat === "termine" || j.etat === "erreur") break;
      await new Promise((ok) => setTimeout(ok, 500));
    }
    assert.equal(j.etat, "termine", j.erreur);
    assert.equal(j.resultat.variantes.length, 3);
    assert.deepEqual(j.resultat.variantes.map((v) => v.accroche), ["Accroche 0", "Accroche 1", "Accroche 2"]);
    for (const v of j.resultat.variantes) {
      assert.equal((await fetch(`${base}/api/fichiers/${v.video}`)).status, 200);
      assert.equal((await fetch(`${base}/api/fichiers/${v.voix}`)).status, 200);
    }
    const g = await (await fetch(base + "/api/videos")).json();
    assert.equal(g.videos[0].type, "variantes");
    assert.equal(g.videos[0].fichiers.filter((x) => x.endsWith(".mp4")).length, 3);
  });
});
