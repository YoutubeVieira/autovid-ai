#!/usr/bin/env python3
"""AutoVid Facebook — Reels 9:16 de recettes riches en protéines (page « 40g Protein Prep », public US).

Commandes :
  verifier reels/<slug>.json            durées, originalité, zone sûre, macros, mentions d'affiliation
  still    reels/<slug>.json --plan 2   image de contrôle d'un plan (texte compris)
  render   reels/<slug>.json [--preview] → out/<slug>/<slug>.mp4, couverture.png, facebook/ (légende, 1er commentaire)
  canva    reels/<slug>.json            → out/<slug>/canva/ : fiche de montage Canva Pro, textes en PNG, voix, durées
                                          calées sur la voix (Reels "mode": "canva", plans "type": "canva")

Plans : entrees/<slug>/plans/NN.(mp4|mov|jpg|png) (NN = numéro du plan), ou "source" dans le plan.
Sans fichier, un carton gris indique quoi filmer : le gabarit se rend avant le tournage.
Chiffres (protéines, calories) : uniquement ceux de outils/macros.py (« {macros} » dans un texte).
"""
import argparse
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
CFG = json.loads((ROOT / "config" / "page.json").read_text(encoding="utf-8"))
W, H = CFG["format"]["reel"]
FPS = CFG["format"]["fps"]
Z = CFG["zone_sure"]
VIDEO = {".mp4", ".mov", ".m4v", ".webm", ".mkv"}
IMAGE = {".jpg", ".jpeg", ".png", ".webp"}
_fonts = {}


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def police(role, taille):
    k = (role, taille)
    if k not in _fonts:
        chemin, graisse = CFG["polices"][role]
        f = ImageFont.truetype(str(ROOT / chemin), taille)
        try:
            f.set_variation_by_name(graisse)
        except (OSError, ValueError):
            pass
        _fonts[k] = f
    return _fonts[k]


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"Échec : {' '.join(map(str, cmd[:6]))}…\n{r.stderr[-1500:]}")
    return r


# ------------------------------------------------------------------ séance
def charger(chemin):
    reel = json.loads(Path(chemin).read_text(encoding="utf-8"))
    slug = reel["slug"]
    dossier = ROOT / "entrees" / slug
    macros = None
    if reel.get("recette"):
        mp = (ROOT / reel["recette"]).with_suffix(".macros.json")
        if mp.exists():
            macros = json.loads(mp.read_text(encoding="utf-8"))
    t = 0.0
    for i, p in enumerate(reel["plans"], 1):
        p["_nn"] = f"{i:02d}"
        p["_debut"] = t
        t += float(p["duree"])
        src = p.get("source")
        if src:
            p["_src"] = ROOT / src
        else:
            cands = sorted(f for f in (dossier / "plans").glob(f"{i:02d}.*") if f.suffix.lower() in VIDEO | IMAGE) \
                if (dossier / "plans").exists() else []
            p["_src"] = cands[0] if cands else None
        if p.get("texte") and "{macros}" in p["texte"]:
            if not macros:
                sys.exit(f"Plan {i} : « {{macros}} » sans {reel.get('recette')}.macros.json — lancer outils/macros.py d'abord.")
            e = macros["ecran"]
            p["texte"] = p["texte"].replace("{macros}", f"{e['proteines']}G PROTEIN • {e['calories']} CALORIES")
    reel["_total"] = t
    reel["_macros"] = macros
    reel["_dossier"] = dossier
    voix = sorted(dossier.glob("voix.*")) if dossier.exists() else []
    mus = sorted(dossier.glob("musique.*")) if dossier.exists() else []
    reel["_voix"] = ROOT / reel["voix"] if reel.get("voix") else (voix[0] if voix else None)
    reel["_musique"] = ROOT / reel["musique"] if reel.get("musique") else (mus[0] if mus else None)
    return reel


# ------------------------------------------------------------------ texte
STYLES = {
    # style : (rôle police, taille, couleur texte, contour, fond)
    "accroche": ("titre", 80, "jaune", 9, None),
    "macros": ("titre", 72, "blanc", 0, "noir"),
    "etape": ("texte", 60, "blanc", 0, "noir"),
    "cta": ("titre", 64, "jaune", 8, None),
}


def glyphes_absents(texte, role):
    """Caractères que la police ne sait pas dessiner (emojis…) : ils sortiraient en carrés vides."""
    f = police(role, 60)
    vide = bytes(f.getmask("\uffff"))
    return sorted({c for c in texte if not c.isspace() and bytes(f.getmask(c)) == vide})


def calque_texte(p):
    """PNG 1080×1920 transparent avec le texte du plan, dans la zone sûre (tiers supérieur par défaut)."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    texte = (p.get("texte") or "").strip()
    if not texte:
        return img, None
    role, taille, coul, contour, fond = STYLES[p.get("style", "etape")]
    f = police(role, taille)
    maxw = W - Z["gauche"] - Z["droite"] - 80
    lignes = []
    for mot in texte.split():
        if lignes and f.getlength(lignes[-1] + " " + mot) <= maxw:
            lignes[-1] += " " + mot
        else:
            lignes.append(mot)
    lh = int(taille * 1.18)
    bw = int(max(f.getlength(l) for l in lignes)) + 2 * contour
    bh = lh * len(lignes)
    cx = (Z["gauche"] + W - Z["droite"]) // 2
    y0 = int(p.get("y", 330 if p.get("style") != "cta" else 1250))
    pad = 28 if fond else 0
    x0 = cx - bw // 2
    d = ImageDraw.Draw(img)
    if fond:
        d.rounded_rectangle((x0 - pad, y0 - pad // 2, x0 + bw + pad, y0 + bh + pad // 2), radius=22,
                            fill=(*hexrgb(CFG["couleurs"][fond]), 205))
    else:  # petite ombre douce derrière le texte contouré
        ombre = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        do = ImageDraw.Draw(ombre)
        for i, l in enumerate(lignes):
            do.text((cx - f.getlength(l) / 2 + 6, y0 + i * lh + 8), l, font=f, fill=(0, 0, 0, 150))
        img.alpha_composite(ombre.filter(ImageFilter.GaussianBlur(10)))
        d = ImageDraw.Draw(img)
    for i, l in enumerate(lignes):
        d.text((cx - f.getlength(l) / 2, y0 + i * lh), l, font=f, fill=(*hexrgb(CFG["couleurs"][coul]), 255),
               stroke_width=contour, stroke_fill=(0, 0, 0, 255))
    boite = (x0 - pad, y0 - pad // 2, x0 + bw + pad, y0 + bh + pad // 2)
    return img, boite


def carton(p, chemin):
    """Carton d'emplacement : ce qu'il faut filmer (ou chercher) pour ce plan."""
    img = Image.new("RGB", (W, H), (58, 62, 66))
    d = ImageDraw.Draw(img)
    t1 = f"PLAN {p['_nn']} · {p.get('type', 'propre').upper()} · {p['duree']} s"
    t2 = p.get("filmer") or p.get("recherche") or p.get("mots_cles") or ""
    f1, f2 = police("titre", 54), police("petit", 40)
    d.text((W / 2 - f1.getlength(t1) / 2, 860), t1, font=f1, fill=(200, 205, 210))
    y = 950
    ligne = ""
    for mot in t2.split():
        if f2.getlength(ligne + " " + mot) > 860:
            d.text((W / 2 - f2.getlength(ligne) / 2, y), ligne, font=f2, fill=(170, 175, 180))
            y += 54
            ligne = mot
        else:
            ligne = (ligne + " " + mot).strip()
    d.text((W / 2 - f2.getlength(ligne) / 2, y), ligne, font=f2, fill=(170, 175, 180))
    img.save(chemin)
    return chemin


# ------------------------------------------------------------------ vérification
def verifier_reel(reel, dire=True):
    pb, info = [], []
    fm = CFG["format"]
    tot = reel["_total"]
    if not fm["duree_min"] <= tot <= fm["duree_max"]:
        pb.append(f"durée {tot:.1f} s hors limites ({fm['duree_min']}–{fm['duree_max']} s)")
    elif not fm["duree_cible"][0] <= tot <= fm["duree_cible"][1]:
        info.append(f"durée {tot:.1f} s (cible {fm['duree_cible'][0]}–{fm['duree_cible'][1]} s)")
    canva = reel.get("mode") == "canva"
    propre = sum(float(p["duree"]) for p in reel["plans"] if p.get("type", "propre") == "propre")
    part = propre / tot if tot else 0
    if canva:
        # Choix de l'utilisateur (4 décembre 2026) : vidéos Canva Pro + textes originaux + voix IA Chatterbox.
        info.append(f"mode Canva : {part:.0%} filmé par vous — risque Meta « contenu non original » (moins de diffusion, "
                    "pas de monétisation) ; la valeur ajoutée doit venir de la recette calculée, des textes et de la voix")
        if not reel.get("voix_texte"):
            pb.append("mode Canva sans \"voix_texte\" : la voix off est la principale valeur ajoutée")
        if not reel.get("voix_ia"):
            pb.append("mode Canva : indiquer \"voix_ia\" (ex. « Chatterbox ») pour l'étiquette IA")
        if not reel["_voix"]:
            info.append(f"voix pas encore générée : python3 outils/voix-chatterbox.py reels/{reel['slug']}.json")
        vues = {}
        for q in reel["plans"]:
            if q.get("type") == "canva":
                if not q.get("recherche"):
                    pb.append(f"plan {q['_nn']} : plan Canva sans \"recherche\" (mots à taper dans la bibliothèque Canva)")
                elif q["recherche"].lower() in vues:
                    pb.append(f"plan {q['_nn']} : même recherche Canva que le plan {vues[q['recherche'].lower()]} — varier les clips")
                else:
                    vues[q["recherche"].lower()] = q["_nn"]
    elif part < CFG["originalite"]["part_min_propre"]:
        pb.append(f"originalité : {part:.0%} de plans filmés par vous (règle ≥ {CFG['originalite']['part_min_propre']:.0%}) — "
                  "Meta moins diffuse et démonétise les assemblages de clips existants")
    registre = ROOT / "donnees" / "stock-utilises.json"
    deja = json.loads(registre.read_text(encoding="utf-8")) if registre.exists() else {}
    for p in reel["plans"]:
        nn, d = p["_nn"], float(p["duree"])
        if not fm["plan_min"] <= d <= fm["plan_max"] + 1e-6:
            info.append(f"plan {nn} : {d} s (rythme conseillé {fm['plan_min']}–{fm['plan_max']} s)")
        typ = p.get("type", "propre")
        if typ in ("stock", "ia") and d > CFG["originalite"]["stock_max_par_plan"]:
            pb.append(f"plan {nn} ({typ}) : {d} s > {CFG['originalite']['stock_max_par_plan']} s")
        if typ == "stock":
            if not p.get("credit"):
                pb.append(f"plan {nn} : clip de banque sans \"credit\" (auteur, site, lien)")
            k = p.get("credit") or str(p.get("_src"))
            if "À REMPLIR" not in k and k in deja and deja[k] != reel["slug"]:
                pb.append(f"plan {nn} : clip déjà utilisé dans « {deja[k]} » — ne jamais réutiliser un clip de banque")
            if float(p.get("zoom", 1.0)) < 1.08 and not p.get("miroir"):
                info.append(f"plan {nn} : clip de banque peu transformé (zoom ≥ 1,1, recadrage ou miroir conseillés)")
        if typ == "ia" and p.get("style") in ("macros", "cta"):
            pb.append(f"plan {nn} : image IA montrée comme le plat fini — le résultat doit être le vrai plat filmé")
        if p.get("texte"):
            mots = len(p["texte"].split())
            if mots > 8:
                pb.append(f"plan {nn} : {mots} mots à l'écran (≤ 8 : lu en moins de 2 s)")
            manq = glyphes_absents(p["texte"], STYLES[p.get("style", "etape")][0])
            if manq:
                pb.append(f"plan {nn} : caractère(s) non affichable(s) à l'écran {' '.join(manq)} (emojis : dans la légende seulement ; "
                          "flèche « ↓ » possible)")
            _, b = calque_texte(p)
            if b and (b[0] < Z["gauche"] or b[2] > W - Z["droite"] or b[1] < Z["haut"] or b[3] > H - Z["bas"]):
                pb.append(f"plan {nn} : texte hors de la zone sûre (interface Facebook) {tuple(int(v) for v in b)}")
        if p["_src"] is None:
            info.append(f"plan {nn} : pas encore de fichier (entrees/{reel['slug']}/plans/{nn}.mp4) — carton d'emplacement")
    m = reel.get("_macros")
    if reel.get("recette") and not m:
        pb.append(f"macros non calculées : python3 outils/macros.py {reel['recette']}")
    if m:
        e = m["ecran"]
        texte_tout = " ".join([reel.get("legende", "")] + [p.get("texte", "") for p in reel["plans"]]).upper()
        for n in re.findall(r"(\d+)\s*G\b(?:\s*OF)?\s*PROTEIN", texte_tout):
            if int(n) > e["proteines"]:
                pb.append(f"« {n}g protein » annoncé, calcul USDA : {m['par_portion']['proteines']} g")
        for n in re.findall(r"(\d+)\s*(?:CAL\b|CALORIES|KCAL)", texte_tout):
            if int(n) < e["calories"] - 4:
                pb.append(f"« {n} calories » annoncé, calcul USDA : {m['par_portion']['calories']} kcal")
    a_remplir = [k for k, v in [("credit plan " + p["_nn"], p.get("credit", "")) for p in reel["plans"]]
                 + [("lien " + l["nom"], l.get("url", "")) for l in reel.get("liens", [])] if "REMPLIR" in str(v)]
    if a_remplir:
        pb.append("à remplir avant publication : " + ", ".join(a_remplir))
    if reel.get("liens"):
        txt = (reel.get("legende", "") + " " + " ".join(reel.get("hashtags", []))).lower()
        if CFG["affiliation"]["mention_post"].lower() not in txt:
            pb.append(f"liens d'affiliation sans « {CFG['affiliation']['mention_post']} » dans la légende (FTC / Amazon)")
    if dire:
        for x in info:
            print("ℹ", x)
        for x in pb:
            print("⚠", x)
        print(f"\n{len(pb)} problème(s)." if pb else (f"✓ Reel conforme (mode Canva) : {tot:.1f} s." if canva else
              f"✓ Reel conforme : {tot:.1f} s, {part:.0%} de plans filmés par vous."))
    return pb


# ------------------------------------------------------------------ rendu
def filtre_plan(i, p, preview):
    w, h = (W // 2, H // 2) if preview else (W, H)
    v = float(p.get("vitesse", 1.0))
    zf = float(p.get("zoom", 1.0))
    n = max(1, int(float(p["duree"]) * FPS))
    f = f"[{2 * i}:v]setpts=(PTS-STARTPTS)/{v},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
    if p.get("miroir") and p.get("_src"):  # jamais le carton d'emplacement
        f += "hflip,"
    f += f"fps={FPS},setsar=1,"
    if zf > 1.0:  # poussée lente vers le zoom demandé (jamais brusque)
        de = max(1.0, zf - 0.05)
        f += (f"zoompan=z='{de}+({zf}-{de})*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={w}x{h}:fps={FPS},")
    f += f"format=yuv420p[b{i}];"
    f += f"[{2 * i + 1}:v]scale={w}:{h},format=rgba,fade=in:st=0:d=0.2:alpha=1[t{i}];"
    f += f"[b{i}][t{i}]overlay=0:0:shortest=1,trim=duration={p['duree']},setpts=PTS-STARTPTS,format=yuv420p[v{i}]"
    return f


def cmd_render(a):
    reel = charger(a.reel)
    pb = verifier_reel(reel, dire=False)
    if pb and not a.force:
        verifier_reel(reel)
        sys.exit("\nCorriger avant le rendu (ou --force pour un brouillon).")
    slug = reel["slug"]
    out = ROOT / "out" / slug
    work = out / "work"
    work.mkdir(parents=True, exist_ok=True)
    args, filt = [], []
    for i, p in enumerate(reel["plans"]):
        d, v = float(p["duree"]), float(p.get("vitesse", 1.0))
        src = p["_src"] or carton(p, work / f"carton_{p['_nn']}.png")
        if Path(src).suffix.lower() in IMAGE:
            args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{d * v + 0.1:.3f}", "-i", str(src)]
        else:
            args += ["-ss", str(p.get("debut", 0)), "-stream_loop", "-1", "-t", f"{d * v + 0.1:.3f}", "-i", str(src)]
        calque, _ = calque_texte(p)
        cp = work / f"texte_{p['_nn']}.png"
        calque.save(cp)
        args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{d:.3f}", "-i", str(cp)]
        filt.append(filtre_plan(i, p, a.preview))
    n = len(reel["plans"])
    filt.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[vout]")
    # Audio : voix (fichier IA ou enregistrée) + musique basse, normalisés -14 LUFS ; silence sinon.
    k = 2 * n
    audio = []
    if reel["_voix"]:
        args += ["-i", str(reel["_voix"])]
        audio.append(f"[{k}:a]aresample=48000[av]")
        k += 1
    if reel["_musique"]:
        args += ["-stream_loop", "-1", "-i", str(reel["_musique"])]
        audio.append(f"[{k}:a]volume={CFG['audio']['musique_volume']},aresample=48000[am]")
        k += 1
    tot = reel["_total"]
    if audio:
        lab = "".join(x for x, c in (("[av]", reel["_voix"]), ("[am]", reel["_musique"])) if c)
        mix = f"{lab}amix=inputs={len(audio)}:duration=longest:normalize=0," if len(audio) > 1 else f"{lab}"
        filt += audio
        filt.append(f"{mix}{'' if len(audio) > 1 else 'anull,'}atrim=duration={tot:.3f},afade=t=out:st={max(0, tot - 0.6):.3f}:d=0.6,"
                    f"loudnorm={CFG['audio']['loudnorm']},aresample=48000[aout]")
    else:
        args += ["-f", "lavfi", "-t", f"{tot:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
        filt.append(f"[{k}:a]anull[aout]")
    mp4 = out / f"{slug}.mp4"
    print(f"Rendu de {n} plans ({tot:.1f} s)…")
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *args, "-filter_complex", ";".join(filt),
         "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "veryfast" if a.preview else "medium",
         "-crf", "23" if a.preview else "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         "-movflags", "+faststart", "-t", f"{tot:.3f}", str(mp4)])
    # Couverture : image du plan « macros » (ou du 2e plan), texte compris.
    pc = next((p for p in reel["plans"] if p.get("style") == "macros"), reel["plans"][min(1, n - 1)])
    t = pc["_debut"] + float(pc["duree"]) * 0.6
    run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(mp4), "-frames:v", "1", "-vf", f"scale={W}:{H}",
         str(out / "couverture.png")])
    ecrire_facebook(reel, out)
    registre = ROOT / "donnees" / "stock-utilises.json"
    deja = json.loads(registre.read_text(encoding="utf-8")) if registre.exists() else {}
    for p in reel["plans"]:
        if p.get("type") == "stock" and p.get("credit") and "À REMPLIR" not in p["credit"]:
            deja.setdefault(p["credit"], slug)
    registre.write_text(json.dumps(deja, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"✔ {mp4.relative_to(ROOT)}\n✔ {(out / 'couverture.png').relative_to(ROOT)}\n✔ {(out / 'facebook').relative_to(ROOT)}/")
    if pb:
        print("⚠ brouillon rendu malgré des problèmes (--force) : ne pas publier en l'état.")


def ecrire_facebook(reel, out):
    fb = out / "facebook"
    fb.mkdir(exist_ok=True)
    leg = reel.get("legende", "").strip()
    if reel.get("hashtags"):
        leg += "\n\n" + " ".join(reel["hashtags"])
    (fb / "legende.txt").write_text(leg + "\n", encoding="utf-8")
    c = []
    if reel.get("recette"):
        r = json.loads((ROOT / reel["recette"]).read_text(encoding="utf-8"))
        m = reel["_macros"]["par_portion"]
        e = reel["_macros"]["ecran"]  # mêmes chiffres qu'à l'écran (protéines arrondies vers le bas, calories vers le haut)
        portions = r.get("portions", 1)
        c += [f"FULL RECIPE ({portions:g} serving{'s' if portions > 1 else ''})",
              f"Macros per serving: {e['calories']} Cal | {e['proteines']}g Protein | {m['glucides']:.0f}g Carbs | "
              f"{m['lipides']:.0f}g Fat", "", "Ingredients:"]
        c += [f"• {i.get('us', '')} ({i['g']}g) {i['nom']}".replace("  ", " ") for i in r["ingredients"]]
        if r.get("epices"):
            c.append(f"• {r['epices']}")
        c += ["", "Steps:"] + [f"{k}. {e}" for k, e in enumerate(r["etapes"], 1)]
        c += ["", "Macros calculated with USDA FoodData Central; brands vary, check your labels."]
        if reel.get("mode") == "canva":
            c.append("Video: stock footage for illustration. Recipe, macros and tips are ours. Voiceover: AI-generated.")
    if reel.get("liens"):
        c += ["", f"My meal prep essentials {CFG['affiliation']['mention_lien']}:"]
        c += [f"• {l['nom']}: {l['url']}" for l in reel["liens"]]
        c += [CFG["affiliation"]["mention_page"]]
    (fb / "premier-commentaire.txt").write_text("\n".join(c) + "\n", encoding="utf-8")
    credits = [p["credit"] for p in reel["plans"] if p.get("credit")]
    ia = [p["_nn"] for p in reel["plans"] if p.get("type") == "ia"]
    notes = []
    if credits:
        notes += ["Clips de banque :"] + [f"- {x}" for x in credits]
    if ia:
        notes += ["", f"Plans générés par IA : {', '.join(ia)}. Vidéo photoréaliste générée par IA → activer l'étiquette "
                  "« AI info » / contenu IA à la publication (règle Meta)."]
    if reel.get("mode") == "canva":
        notes += ["Vidéos : bibliothèque Canva Pro, montées dans Canva. Conditions d'usage : accord de licence de contenu "
                  "Canva (https://www.canva.com/policies/content-license-agreement/).",
                  "", f"Voix off générée par IA ({reel.get('voix_ia', 'IA')}, filigrane audio Perth intégré) : voix réaliste → "
                  "activer l'étiquette « AI info » / contenu IA à la publication si Facebook le propose.",
                  "Le 1er commentaire précise « stock footage for illustration » : les clips ne montrent pas exactement ce plat."]
    (fb / "credits-et-ia.txt").write_text("\n".join(notes) + "\n", encoding="utf-8")


def cmd_still(a):
    reel = charger(a.reel)
    p = reel["plans"][a.plan - 1]
    work = ROOT / "out" / reel["slug"] / "work"
    work.mkdir(parents=True, exist_ok=True)
    src = p["_src"] or carton(p, work / f"carton_{p['_nn']}.png")
    if Path(src).suffix.lower() in VIDEO:
        fr = work / "still_src.png"
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(float(p.get("debut", 0)) + float(p["duree"]) / 2), "-i", str(src),
             "-frames:v", "1", str(fr)])
        src = fr
    im = Image.open(src).convert("RGB")
    k = max(W / im.width, H / im.height)
    im = im.resize((math.ceil(im.width * k), math.ceil(im.height * k)))
    im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))
    if p.get("miroir") and p.get("_src"):
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    calque, _ = calque_texte(p)
    im = Image.alpha_composite(im.convert("RGBA"), calque)
    if a.zones:  # zones masquées par l'interface Facebook, en rouge
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for box in ((0, 0, W, Z["haut"]), (0, H - Z["bas"], W, H), (W - Z["droite"], 0, W, H), (0, 0, Z["gauche"], H)):
            d.rectangle(box, fill=(255, 0, 0, 70))
        im = Image.alpha_composite(im, ov)
    sortie = Path(a.out) if a.out else work / f"still_plan{p['_nn']}.png"
    im.convert("RGB").save(sortie)
    print(sortie)


def srt_temps(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def cmd_canva(a):
    """Dossier de montage Canva Pro : fiche plan par plan, textes en PNG transparents, voix, sous-titres indicatifs."""
    reel = charger(a.reel)
    pb = verifier_reel(reel)
    if pb and not a.force:
        sys.exit("\nCorriger avant (ou --force pour un brouillon).")
    slug = reel["slug"]
    out = ROOT / "out" / slug
    dos = out / "canva"
    if dos.exists():
        shutil.rmtree(dos)
    (dos / "textes").mkdir(parents=True)
    voix_d = None
    if reel["_voix"]:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                            str(reel["_voix"])], capture_output=True, text=True)
        voix_d = float(r.stdout.strip() or 0)
        shutil.copy(reel["_voix"], dos / f"voix{reel['_voix'].suffix}")
    tot = reel["_total"]
    k = (voix_d + 0.8) / tot if voix_d else 1.0  # plans étirés ou resserrés pour finir 0,8 s après la voix
    t = 0.0
    lignes = [f"# Montage Canva Pro — {reel['titre']}", "",
              f"Durée : **{tot * k:.1f} s**" + (f" (voix {voix_d:.1f} s)." if voix_d else " (pas encore de voix : durées du gabarit)."),
              "", "Étapes (aide officielle Canva ; noms de l'interface anglaise, mêmes icônes en français) :", "",
              "1. **File → Create new design → Custom size** : 1080 × 1920 px.",
              "2. **Uploads → Upload files** : `voix" + (reel["_voix"].suffix if reel["_voix"] else ".mp3") + "` et les PNG de "
              "`textes/`.",
              "3. Pour chaque plan : **Elements** → barre de recherche → taper la recherche du tableau, choisir un clip "
              "**différent des autres jours**, le poser en plein cadre, régler sa durée dans la timeline.",
              "4. Poser le PNG du plan **par-dessus, en plein cadre** (le texte est déjà placé dans la zone sûre de Facebook).",
              "5. **Add Audio** dans la timeline → la voix, sur toute la durée ; musique Canva très basse si vous en ajoutez une.",
              "6. Coupes sèches entre les plans. **Share → Download → MP4**.", "",
              "| Plan | De → à | Recherche Canva (Elements) | Texte à l'écran | PNG |", "|---|---|---|---|---|"]
    for p in reel["plans"]:
        d = float(p["duree"]) * k
        calque, _ = calque_texte(p)
        png = f"textes/plan{p['_nn']}.png"
        if p.get("texte"):
            calque.save(dos / png)
        quoi = p.get("recherche") or p.get("filmer") or p.get("mots_cles") or ""
        lignes.append(f"| {p['_nn']} | {t:.1f} → {t + d:.1f} s | {quoi} | {p.get('texte', '')} | "
                      f"{'`' + png + '`' if p.get('texte') else '—'} |")
        t += d
    # sous-titres indicatifs : répartis au prorata des caractères (Canva propose aussi des sous-titres automatiques)
    if reel.get("voix_texte"):
        mots, groupes = reel["voix_texte"].split(), []
        while mots:
            groupes.append(" ".join(mots[:6]))
            mots = mots[6:]
        fin = voix_d or tot
        nb = sum(len(g) for g in groupes)
        t, srt = 0.0, []
        for i, g in enumerate(groupes, 1):
            d = fin * len(g) / nb
            srt += [str(i), f"{srt_temps(t)} --> {srt_temps(t + d)}", g, ""]
            t += d
        (dos / "soustitres-indicatifs.srt").write_text("\n".join(srt), encoding="utf-8")
        lignes += ["", "Voix off (texte) :", "", "> " + reel["voix_texte"]]
    lignes += ["", "Avant publication : `out/" + slug + "/facebook/` (légende, 1er commentaire, crédits et IA) ; "
               "étiquette « AI info » pour la voix ; feu vert de `controleur-conformite`."]
    (dos / "MONTAGE-CANVA.md").write_text("\n".join(lignes) + "\n", encoding="utf-8")
    ecrire_facebook(reel, out)
    print(f"✔ {dos.relative_to(ROOT)}/ (MONTAGE-CANVA.md, textes/, " + ("voix, " if voix_d else "") + "sous-titres)")
    print(f"✔ {(out / 'facebook').relative_to(ROOT)}/")


def cmd_verifier(a):
    return 1 if verifier_reel(charger(a.reel)) else 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    v = s.add_parser("verifier")
    v.add_argument("reel")
    st = s.add_parser("still")
    st.add_argument("reel")
    st.add_argument("--plan", type=int, required=True)
    st.add_argument("--zones", action="store_true", help="montrer en rouge les zones cachées par l'interface")
    st.add_argument("--out")
    r = s.add_parser("render")
    r.add_argument("reel")
    r.add_argument("--preview", action="store_true", help="540×960, rapide")
    r.add_argument("--force", action="store_true", help="rendre un brouillon malgré les problèmes")
    c = s.add_parser("canva")
    c.add_argument("reel")
    c.add_argument("--force", action="store_true", help="préparer un brouillon malgré les problèmes")
    a = p.parse_args()
    if not shutil.which("ffmpeg"):
        sys.exit("FFmpeg introuvable (installer.bat l'installe).")
    return {"verifier": cmd_verifier, "still": cmd_still, "render": cmd_render, "canva": cmd_canva}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main() or 0)
