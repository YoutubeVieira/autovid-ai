/* Variantes d'une même vidéo (accroche et mise en scène différentes, même message),
   panel de spectateurs virtuels (simulation par l'IA, aucune vue réelle sur les plateformes),
   et référencement (mots-clés, titres et descriptions pour Google et YouTube). */
import * as z from "zod/v4";
import { mkdir, rm } from "node:fs/promises";
import path from "node:path";
import { ask, CoachError } from "./coach.mjs";
import { produce, newId, DATA } from "./studio.mjs";
import { webResearch, youtubeSignals } from "./radar.mjs";

export const MAX_VARIANTES = 30;
const HOOK_TYPES = ["question", "chiffre", "erreur", "histoire", "choc", "défi", "avant-après", "secret", "liste", "contre-intuitif"];

/* ---------- Variantes ---------- */

export const VariantesSchema = z.object({
  variantes: z.array(z.object({
    nom: z.string().describe("Short label, e.g. 'Question directe'"),
    type_accroche: z.string().describe("One of: " + HOOK_TYPES.join(", ")),
    accroche: z.object({
      haut: z.string().describe("New text above the image for the FIRST scene (max ~90 characters)"),
      bas: z.string().describe("New text below the image for the first scene, can be empty"),
      voix: z.string().describe("New spoken hook for the first scene, natural, under 2.5 s to say if possible")
    }),
    mise_en_scene: z.object({
      zoom: z.enum(["in", "out"]),
      couleur_texte: z.string().describe("#RRGGBB, readable on a dark image"),
      taille_texte: z.number().describe("44 to 66"),
      ordre_scenes: z.array(z.number()).describe("Order of the ORIGINAL scene indexes after the hook; must contain each of the other indexes once")
    }),
    legende: z.string(),
    hashtags: z.array(z.string())
  }))
});

export function variants(client, { version, nombre, langue }) {
  const n = Math.min(Math.max(parseInt(nombre, 10) || 5, 2), MAX_VARIANTES);
  const text = [
    `Here is a short vertical video (scenes in order, index: text above / text below / voice-over):`,
    JSON.stringify(version.scenes.map((s, i) => ({ index: i, haut: s.haut, bas: s.bas, voix: s.voix }))),
    `Write ${n} variants of THE SAME video for A/B testing: same message and same scenes after the hook,`,
    "but each variant has a DIFFERENT hook (first scene: text above, text below, spoken line) and a different staging",
    "(zoom direction, text colour, text size, order of the remaining scenes when it still makes sense).",
    `Use varied hook types (${HOOK_TYPES.join(", ")}); no two variants may share the same hook wording.`,
    "Hooks must stay honest: no false promise, no clickbait that the video does not deliver.",
    "In ordre_scenes, list the original indexes of scenes 1..N (never 0) in the new order."
  ].join("\n");
  return ask(client, { lang: langue, content: text, schema: VariantesSchema, effort: "medium" });
}

/* Applique une variante à la version d'origine : nouvelle 1re scène, ordre et style. */
export function applyVariant(version, v) {
  const rest = version.scenes.slice(1);
  const order = (v.mise_en_scene?.ordre_scenes || []).filter((i) => Number.isInteger(i) && i >= 1 && i <= rest.length);
  const valid = order.length === rest.length && new Set(order).size === rest.length;
  const others = valid ? order.map((i) => version.scenes[i]) : rest;
  const first = { ...version.scenes[0], haut: v.accroche.haut, bas: v.accroche.bas, voix: v.accroche.voix || version.scenes[0].voix };
  const couleur = /^#[0-9a-f]{6}$/i.test(v.mise_en_scene?.couleur_texte || "") ? v.mise_en_scene.couleur_texte : undefined;
  const taille = Math.min(66, Math.max(44, Number(v.mise_en_scene?.taille_texte) || 54));
  return {
    version: { ...version, titre: (version.titre || "") + " — " + v.nom, scenes: [first, ...others], legende: v.legende || version.legende, hashtags: v.hashtags?.length ? v.hashtags : version.hashtags },
    style: { couleur, taille, zoom: v.mise_en_scene?.zoom === "out" ? "out" : "in" }
  };
}

/* ---------- Panel de spectateurs virtuels ---------- */

export const PanelSchema = z.object({
  resultats: z.array(z.object({
    index: z.number(),
    retention_2s: z.number().describe("Estimated % of the panel that keeps watching after 2 seconds"),
    note: z.number().describe("0-10"),
    points_forts: z.string(),
    risques: z.string()
  })),
  spectateurs: z.array(z.object({
    profil: z.string().describe("e.g. '17 ans, TikTok, débute la capoeira'"),
    variante_preferee: z.number(),
    reaction: z.string().describe("One short sentence in their own words")
  })),
  synthese: z.string()
});

export function panel(client, { version, variantes, taille = 30, public: audience, langue }) {
  const n = Math.min(Math.max(parseInt(taille, 10) || 30, 5), 30);
  const text = [
    `Simulate a panel of ${n} diverse target viewers scrolling a short-video feed${audience ? ` (target audience: ${audience})` : ""}.`,
    "This is an AI simulation to compare hooks before posting; be realistic and critical, not flattering.",
    "Video (after the hook):", JSON.stringify(version.scenes.slice(1).map((s) => s.voix || s.haut)),
    "Hook variants to compare (index: type / text / spoken line):",
    JSON.stringify(variantes.map((v, i) => ({ index: i, type: v.type_accroche, texte: v.accroche.haut, voix: v.accroche.voix }))),
    `For EVERY variant give the estimated retention after 2 s, a 0-10 score, strengths and risks.`,
    `Then list the ${n} viewers (varied ages, platforms, expertise) with their preferred variant and a one-sentence reaction.`
  ].join("\n");
  return ask(client, { lang: langue, content: text, schema: PanelSchema, effort: "medium" });
}

/* Classement : meilleure note pondérée par la rétention. */
export function ranking(panelResult) {
  return [...panelResult.resultats].sort((a, b) => (b.retention_2s * b.note) - (a.retention_2s * a.note)).map((r) => r.index);
}

/* ---------- Fabrication de plusieurs variantes ---------- */

export async function produceVariants(version, chosen, options, outDir, onStep = () => {}) {
  const cache = path.join(DATA, "travail", "cache-" + newId());
  await mkdir(cache, { recursive: true });
  const videos = [];
  try {
    for (let k = 0; k < chosen.length; k++) {
      const { version: v, style } = applyVariant(version, chosen[k]);
      const r = await produce(v, { ...options, cache, style: { ...options.style, ...style } }, outDir,
        (etape) => onStep(`Variante ${k + 1}/${chosen.length} : ${etape}`));
      videos.push({ nom: chosen[k].nom, type: chosen[k].type_accroche, accroche: chosen[k].accroche.haut, video: r.video, voix: r.voix, duree: r.duree, legende: v.legende, hashtags: v.hashtags });
    }
  } finally {
    await rm(cache, { recursive: true, force: true });
  }
  return { variantes: videos, ...Object.fromEntries(videos.flatMap((x, i) => [["v" + i, x.video], ["a" + i, x.voix]].filter(([, f]) => f))) };
}

/* ---------- Référencement (Google et YouTube) ---------- */

export const SeoSchema = z.object({
  mots_cles: z.array(z.object({
    mot: z.string(),
    intention: z.string().describe("What the person searching wants"),
    volume: z.enum(["faible", "moyen", "fort", "inconnu"]).describe("Only from the signals; 'inconnu' when not evidenced"),
    concurrence: z.enum(["faible", "moyenne", "forte", "inconnue"])
  })),
  youtube: z.object({
    titre: z.string().describe("Under 100 characters, main keyword first"),
    description: z.string().describe("First 2 lines carry the keywords; natural, no keyword stuffing"),
    tags: z.array(z.string())
  }),
  page_web: z.object({
    titre: z.string().describe("SEO title under 60 characters for a page that embeds the video"),
    meta_description: z.string().describe("Under 155 characters"),
    titres_h2: z.array(z.string()).describe("Sections that answer the searchers' questions"),
    questions_faq: z.array(z.string())
  }),
  hashtags: z.object({ tiktok: z.array(z.string()), instagram: z.array(z.string()), youtube: z.array(z.string()) }),
  conseils: z.array(z.string()).describe("Concrete, legitimate actions: what to film, publish, link; no manipulation"),
  sources: z.array(z.string()).describe("Only URLs present in the signals")
});

export async function seo(client, { sujet, version, langue = "fr", youtubeKey, fetchImpl }) {
  const theme = sujet || version?.titre || "";
  if (!theme) throw new CoachError("entree", "Indiquez le sujet de la vidéo.");
  const [web, yt] = await Promise.all([
    webResearch(client, `${theme} — search keywords people type on Google and YouTube, related questions (People also ask), top-ranking videos and pages`, langue).catch(() => ""),
    youtubeSignals(theme, langue, youtubeKey, fetchImpl).catch(() => [])
  ]);
  const text = [
    `Topic of the video: ${theme}.`,
    version && `Script: ${version.scenes.map((s) => s.voix || s.haut).join(" ")}`,
    "Build a search-optimisation pack so this video and a page embedding it can rank on Google (video results and web) and YouTube.",
    "Only legitimate SEO: useful content, accurate titles and descriptions, structured page, questions people really ask.",
    "Never suggest fake views, bots, keyword stuffing or misleading titles.",
    "Use only volumes/competition evidenced by the signals; otherwise write 'inconnu'/'inconnue'.",
    "\n# Web research\n" + (web || "(none)"),
    "\n# Top YouTube videos this week\n" + (yt.slice(0, 12).map((v) => `- ${v.titre} (${v.vues} vues) ${v.url}`).join("\n") || "(none)")
  ].filter(Boolean).join("\n");
  const out = await ask(client, { lang: langue, content: text, schema: SeoSchema, effort: "medium" });
  return { ...out, signaux: { web: Boolean(web), youtube: yt.length } };
}
