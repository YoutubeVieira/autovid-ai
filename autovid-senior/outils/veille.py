#!/usr/bin/env python3
"""Veille virale : mots-clés Google + YouTube, vidéos les plus performantes, miniatures (façon vidIQ), thèmes.

Même fichier dans les dépôts autovid-shorts, autovid-senior et autovid-apps (outils/). Accès Internet requis :
suggestqueries.google.com, www.youtube.com, i.ytimg.com. Aucune clé.

  python3 outils/veille.py mots-cles "chair exercises" --langue en --pays US
  python3 outils/veille.py youtube "chair exercises for seniors" --periode mois --n 20
  python3 outils/veille.py miniatures "chair exercises for seniors" --n 20
  python3 outils/veille.py themes --projet senior          (lance les bots automatiques de veille/bots.json)

Résultats dans veille/<date>/ (ignoré par git) : .md lisibles + .json. Les chiffres YouTube sont ceux affichés
publiquement au moment de la recherche ; « vues/jour » est une moyenne depuis la publication (âge arrondi par YouTube).
"""
import argparse
import datetime as dt
import io
import json
import math
import re
import statistics
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
PERIODES = {"heure": "EgIIAQ%3D%3D", "jour": "EgIIAg%3D%3D", "semaine": "EgIIAw%3D%3D", "mois": "EgIIBA%3D%3D",
            "annee": "EgIIBQ%3D%3D", "tout": ""}
PREFIXES = {"en": ["how to", "best", "why", "what", "easy", "for"], "fr": ["comment", "pourquoi", "meilleur", "facile", "pour"],
            "pt": ["como", "melhor", "por que", "fácil", "para"]}


def get(url, binaire=False, essais=3):
    for i in range(essais):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.8"})
            with urllib.request.urlopen(req, timeout=25) as r:
                data = r.read()
            return data if binaire else data.decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (403, 404) or i == essais - 1:
                raise
        except urllib.error.URLError as e:
            if i == essais - 1:
                sys.exit(f"Internet injoignable pour {urllib.parse.urlsplit(url).netloc} ({e.reason}).")
        time.sleep(1.5 * (i + 1))


def dossier_sortie(nom):
    d = ICI / "veille" / f"{dt.date.today():%Y-%m-%d}" / nom
    d.mkdir(parents=True, exist_ok=True)
    return d


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:50] or "recherche"


# ---------------------------------------------------------------- mots-clés

def suggestions(q, langue, pays, youtube=False):
    url = ("https://suggestqueries.google.com/complete/search?client=firefox"
           f"&hl={langue}&gl={pays}&q={urllib.parse.quote(q)}" + ("&ds=yt" if youtube else ""))
    try:
        return json.loads(get(url))[1]
    except Exception:
        return []


def mots_cles(seed, langue="en", pays="US", lettres=True):
    """Expansion de l'autocomplétion Google et YouTube. Un mot-clé proposé par les deux, et souvent, est pertinent."""
    # Pas de préfixe déjà présent dans la requête (« best best app », « how to best app »).
    mots = set(seed.lower().split())
    requetes = [seed] + [f"{p} {seed}" for p in PREFIXES.get(langue, []) if not set(p.split()) & mots and not mots & {"best", "how", "meilleur", "melhor", "comment", "como"}]
    if lettres:
        requetes += [f"{seed} {c}" for c in "abcdefghijklmnopqrstuvwxyz"]
    score, sources = Counter(), {}
    for q in requetes:
        for src, yt in (("google", False), ("youtube", True)):
            for rang, s in enumerate(suggestions(q, langue, pays, yt)):
                s = s.strip().lower()
                score[s] += 10 - min(rang, 9)
                sources.setdefault(s, set()).add(src)
        time.sleep(0.15)
    lignes = []
    for s, sc in score.items():
        both = len(sources[s]) == 2
        lignes.append({"mot_cle": s, "score": sc + (25 if both else 0), "google": "google" in sources[s],
                       "youtube": "youtube" in sources[s]})
    lignes.sort(key=lambda x: -x["score"])
    return lignes


# ---------------------------------------------------------------- YouTube

def nombre(txt):
    """'10,464,276 views' → 10464276 ; '1.2M views' → 1200000 ; 'No views' → 0."""
    if not txt:
        return 0
    t = txt.lower().replace(",", "").replace(" ", "").replace(" ", "")
    m = re.search(r"([\d.]+)([kmb]?)", t)
    if not m:
        return 0
    return int(float(m.group(1)) * {"": 1, "k": 1e3, "m": 1e6, "b": 1e9}[m.group(2)])


def age_jours(txt):
    """'3 weeks ago', '14y ago', 'Streamed 2 days ago' → jours (approximation de YouTube)."""
    if not txt:
        return None
    t = txt.lower()
    m = re.search(r"(\d+)\s*(second|minute|hour|day|week|month|year|y\b|mo\b|w\b|d\b|h\b)", t)
    if not m:
        return None
    n, u = int(m.group(1)), m.group(2)
    jours = {"second": 1 / 86400, "minute": 1 / 1440, "hour": 1 / 24, "h": 1 / 24, "day": 1, "d": 1, "week": 7, "w": 7,
             "month": 30.4, "mo": 30.4, "year": 365, "y": 365}[u]
    return max(n * jours, 0.5)


def recherche_youtube(q, periode="tout", n=20, langue="en", pays="US"):
    url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(q)}&hl={langue}&gl={pays}"
    if PERIODES.get(periode):
        url += f"&sp={PERIODES[periode]}"
    html = get(url)
    m = re.search(r"var ytInitialData = (\{.*?\});</script>", html, re.S)
    if not m:
        return []
    data, vids = json.loads(m.group(1)), []

    def walk(o):
        if isinstance(o, dict):
            if "videoRenderer" in o:
                vids.append(o["videoRenderer"])
            for x in o.values():
                walk(x)
        elif isinstance(o, list):
            for x in o:
                walk(x)
    walk(data)
    out = []
    for v in vids[:n]:
        titre = "".join(r.get("text", "") for r in v.get("title", {}).get("runs", []))
        vues = nombre(v.get("viewCountText", {}).get("simpleText") or "".join(r.get("text", "") for r in v.get("viewCountText", {}).get("runs", [])))
        age = age_jours(v.get("publishedTimeText", {}).get("simpleText"))
        out.append({"id": v["videoId"], "titre": titre, "chaine": "".join(r.get("text", "") for r in v.get("ownerText", {}).get("runs", [])),
                    "vues": vues, "publie": v.get("publishedTimeText", {}).get("simpleText", ""), "age_jours": age,
                    "vues_jour": round(vues / age) if age else None, "duree": v.get("lengthText", {}).get("simpleText", ""),
                    "url": f"https://www.youtube.com/watch?v={v['videoId']}"})
    vj = [x["vues_jour"] for x in out if x["vues_jour"]]
    med = statistics.median(vj) if vj else 0
    for x in out:
        x["ratio_mediane"] = round(x["vues_jour"] / med, 1) if med and x["vues_jour"] else None
        x["outlier"] = bool(x["ratio_mediane"] and x["ratio_mediane"] >= 3)
    return out


# ---------------------------------------------------------------- miniatures

def stats_miniature(img):
    """Mesures objectives d'une miniature (480×360)."""
    import numpy as np
    from PIL import ImageFilter
    rgb = img.convert("RGB").resize((320, 180))
    a = np.asarray(rgb, dtype=np.float32) / 255
    hsv = np.asarray(rgb.convert("HSV"), dtype=np.float32) / 255
    lum = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    h, s = hsv[..., 0], hsv[..., 1]
    chaud = ((h < 0.11) | (h > 0.93)) & (s > 0.35)
    bords = np.asarray(rgb.convert("L").filter(ImageFilter.FIND_EDGES), dtype=np.float32) / 255
    q = rgb.quantize(colors=5, method=1)
    pal = q.getpalette()[:15]
    compte = sorted(q.getcolors(), reverse=True)
    dom = ["#%02x%02x%02x" % tuple(pal[i * 3:i * 3 + 3]) for _, i in compte[:3]]
    return {"luminosite": round(float(lum.mean()) * 100), "contraste": round(float(lum.std()) * 100),
            "saturation": round(float(s.mean()) * 100), "part_chaude": round(float(chaud.mean()) * 100),
            "detail": round(float(bords.mean()) * 100, 1), "couleurs": dom}


def spearman(x, y):
    def rangs(v):
        o = sorted(range(len(v)), key=lambda i: v[i])
        r = [0] * len(v)
        for k, i in enumerate(o):
            r[i] = k
        return r
    if len(x) < 4:
        return None
    rx, ry = rangs(x), rangs(y)
    mx, my = statistics.mean(rx), statistics.mean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return round(num / den, 2) if den else None


def analyser_miniatures(videos, d):
    from PIL import Image, ImageDraw
    vignettes = []
    for v in videos:
        try:
            img = Image.open(io.BytesIO(get(f"https://i.ytimg.com/vi/{v['id']}/hqdefault.jpg", binaire=True)))
        except Exception:
            continue
        # hqdefault est en 4:3 avec bandes noires : on garde le 16:9 central.
        w, h = img.size
        img = img.crop((0, int(h * 0.125), w, int(h * 0.875)))
        v["miniature"] = stats_miniature(img)
        vignettes.append((v, img))
    # Planche classée par vues/jour, à regarder pour juger visages, texte, émotion.
    tri = sorted(vignettes, key=lambda x: -(x[0]["vues_jour"] or 0))
    if tri:
        W, H, cols = 320, 180, 5
        rows = math.ceil(len(tri) / cols)
        planche = Image.new("RGB", (W * cols, (H + 22) * rows), "white")
        dr = ImageDraw.Draw(planche)
        for k, (v, img) in enumerate(tri):
            x, y = (k % cols) * W, (k // cols) * (H + 22)
            planche.paste(img.convert("RGB").resize((W, H)), (x, y))
            dr.text((x + 4, y + H + 4), f"#{k + 1}  {v['vues_jour'] or 0:,} vues/j".replace(",", " "), fill="black")
        planche.save(d / "miniatures.jpg", quality=85)
    mesures = ["luminosite", "contraste", "saturation", "part_chaude", "detail"]
    perf = [math.log10((v["vues_jour"] or 0) + 1) for v, _ in vignettes]
    correl = {m: spearman([v["miniature"][m] for v, _ in vignettes], perf) for m in mesures}
    return tri, correl


# ---------------------------------------------------------------- rapports

def md_videos(videos):
    L = ["| # | Vues/jour | × médiane | Vues | Publiée | Durée | Titre | Chaîne |", "|---|---|---|---|---|---|---|---|"]
    for i, v in enumerate(sorted(videos, key=lambda x: -(x["vues_jour"] or 0)), 1):
        L.append(f"| {i}{' 🔥' if v['outlier'] else ''} | {v['vues_jour'] or '?':,} | {v['ratio_mediane'] or '?'} | {v['vues']:,} | {v['publie']} | "
                 f"{v['duree']} | [{v['titre'][:70]}]({v['url']}) | {v['chaine'][:25]} |".replace(",", " "))
    return L


def mots_titres(videos, n=12):
    vides = set("the a an and or of to for in on with your you my is are this that how what why best de la le les et des du en pour un une com como para por".split())
    c = Counter()
    for v in videos:
        poids = math.log10((v["vues_jour"] or 0) + 10)
        toks = [t for t in re.findall(r"[\w']+", v["titre"].lower()) if len(t) > 2 and t not in vides and not t.isdigit()]
        for t in set(toks):
            c[t] += poids
        for a, b in set(zip(toks, toks[1:])):
            c[f"{a} {b}"] += poids * 1.3
    return [(k, round(s, 1)) for k, s in c.most_common(n)]


def cmd_mots_cles(a):
    d = dossier_sortie(f"mots-cles-{slug(a.requete)}")
    res = mots_cles(a.requete, a.langue, a.pays, not a.rapide)
    (d / "mots-cles.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    L = [f"# Mots-clés — « {a.requete} » ({a.langue}-{a.pays})", "",
         "Source : autocomplétion Google et YouTube (ce que les gens tapent vraiment). Score = fréquence × position ; +25 si proposé par les deux.", "",
         "| # | Mot-clé | Score | Google | YouTube |", "|---|---|---|---|---|"]
    L += [f"| {i} | {x['mot_cle']} | {x['score']} | {'✓' if x['google'] else ''} | {'✓' if x['youtube'] else ''} |" for i, x in enumerate(res[:a.n], 1)]
    (d / "mots-cles.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:a.n + 6]))
    print(f"\n✔ {d / 'mots-cles.md'}")
    return res


def cmd_youtube(a):
    d = dossier_sortie(f"youtube-{slug(a.requete)}-{a.periode}")
    vids = recherche_youtube(a.requete, a.periode, a.n, a.langue, a.pays)
    if not vids:
        sys.exit("Aucune vidéo trouvée (ou page YouTube non lisible).")
    (d / "videos.json").write_text(json.dumps(vids, indent=2, ensure_ascii=False), encoding="utf-8")
    L = [f"# Vidéos YouTube — « {a.requete} » (période : {a.periode})", "", "🔥 = au moins 3× la médiane des vues/jour de cette recherche.", ""]
    L += md_videos(vids) + ["", "Mots des titres qui portent les vues : " + ", ".join(f"{k} ({s})" for k, s in mots_titres(vids))]
    (d / "videos.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    print(f"\n✔ {d / 'videos.md'}")
    return vids


def cmd_miniatures(a):
    d = dossier_sortie(f"miniatures-{slug(a.requete)}")
    vids = recherche_youtube(a.requete, a.periode, a.n, a.langue, a.pays)
    tri, correl = analyser_miniatures(vids, d)
    (d / "miniatures.json").write_text(json.dumps([v for v, _ in tri], indent=2, ensure_ascii=False), encoding="utf-8")
    noms = {"luminosite": "luminosité", "contraste": "contraste", "saturation": "saturation", "part_chaude": "part de rouge/orange/jaune",
            "detail": "quantité de détails"}
    L = [f"# Miniatures — « {a.requete} »", "", f"{len(tri)} miniatures, classées par vues/jour. Planche : `miniatures.jpg`.", "",
         "## Ce qui distingue les miniatures qui marchent (corrélation de rang avec les vues/jour, -1 à +1)", ""]
    for m, r in sorted(correl.items(), key=lambda x: -abs(x[1] or 0)):
        if r is None:
            continue
        sens = "plus c'est élevé, mieux ça marche" if r > 0.2 else "plus c'est bas, mieux ça marche" if r < -0.2 else "pas d'effet net"
        L.append(f"- **{noms[m]}** : {r:+.2f} → {sens}")
    L += ["", "_Échantillon petit : une tendance, pas une loi. Regarder la planche pour juger ce qu'une mesure ne voit pas : visage, émotion, texte (≤ 4 mots), contraste du sujet._", "",
          "| # | Vues/jour | Lum. | Contr. | Satur. | Chaud % | Détail | Couleurs | Titre |", "|---|---|---|---|---|---|---|---|---|"]
    for i, (v, _) in enumerate(tri, 1):
        s = v["miniature"]
        L.append(f"| {i} | {v['vues_jour'] or 0:,} | {s['luminosite']} | {s['contraste']} | {s['saturation']} | {s['part_chaude']} | {s['detail']} | "
                 f"{' '.join(s['couleurs'])} | [{v['titre'][:50]}]({v['url']}) |".replace(",", " "))
    (d / "miniatures.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:12]))
    print(f"\n✔ {d / 'miniatures.md'}  (+ miniatures.jpg)")


def cmd_themes(a):
    bots = json.loads((ICI / "veille" / "bots.json").read_text(encoding="utf-8"))["bots"]
    choisis = [b for b in bots if (a.projet == "tous" or b["projet"] == a.projet) and b["source"] in ("google", "youtube")]
    if not choisis:
        sys.exit(f"Aucun bot automatique pour « {a.projet} ».")
    d = dossier_sortie(f"themes-{a.projet}")
    rapport = {"bots": [], "videos": [], "mots_cles": []}
    for b in choisis:
        print(f"  bot {b['id']} · {b['nom']}")
        for q in b["requetes"]:
            if b["source"] == "google":
                kw = mots_cles(q, b.get("langue", "en"), b.get("pays", "US"), lettres=False)[:15]
                rapport["mots_cles"] += [dict(k, bot=b["id"], requete=q) for k in kw]
            else:
                vids = recherche_youtube(q, b.get("periode", "mois"), 20, b.get("langue", "en"), b.get("pays", "US"))
                rapport["videos"] += [dict(v, bot=b["id"], requete=q) for v in vids]
            time.sleep(0.5)
        rapport["bots"].append(b["id"])
    # Dédoublonne les vidéos, garde les plus fortes.
    vus, vids = set(), []
    for v in sorted(rapport["videos"], key=lambda x: -(x["vues_jour"] or 0)):
        if v["id"] not in vus:
            vus.add(v["id"])
            vids.append(v)
    # Ratio recalculé sur l'ensemble des vidéos trouvées (comparable d'une recherche à l'autre).
    med = statistics.median([v["vues_jour"] for v in vids if v["vues_jour"]] or [0])
    for v in vids:
        v["ratio_mediane"] = round(v["vues_jour"] / med, 1) if med and v["vues_jour"] else None
        v["outlier"] = bool(v["ratio_mediane"] and v["ratio_mediane"] >= 3)
    kw = {}
    for k in rapport["mots_cles"]:
        if k["mot_cle"] not in kw or k["score"] > kw[k["mot_cle"]]["score"]:
            kw[k["mot_cle"]] = k
    kw = sorted(kw.values(), key=lambda x: -x["score"])
    (d / "themes.json").write_text(json.dumps({"videos": vids, "mots_cles": kw}, indent=2, ensure_ascii=False), encoding="utf-8")
    L = [f"# Veille virale — {a.projet} — {dt.date.today()}", "", f"Bots automatiques lancés : {', '.join(rapport['bots'])}. "
         "Les bots « web » (TikTok, Reddit, Product Hunt…) sont lancés par l'agent `chef-veille`.", "",
         "## Vidéos les plus fortes (toutes recherches, vues/jour)"] + md_videos(vids[:25]) + \
        ["", "## Mots qui portent les vues dans les titres", ", ".join(f"{k} ({s})" for k, s in mots_titres(vids, 20)), "",
         "## Mots-clés recherchés (Google + YouTube)", "| Mot-clé | Score | Google | YouTube | Bot |", "|---|---|---|---|---|"]
    L += [f"| {k['mot_cle']} | {k['score']} | {'✓' if k['google'] else ''} | {'✓' if k['youtube'] else ''} | {k['bot']} |" for k in kw[:30]]
    L += ["", "## À compléter par `chef-veille`", "- 5 thèmes viraux retenus (preuve : vidéos 🔥 + mots-clés communs Google/YouTube).",
          "- Pour chaque thème : 5 versions (angle, hook, titre, miniature, format) — voir `veille/bots.json` → `regles`."]
    (d / "themes.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"\n✔ {d / 'themes.md'}  ({len(vids)} vidéos, {len(kw)} mots-clés)")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for nom in ("mots-cles", "youtube", "miniatures"):
        s = sub.add_parser(nom)
        s.add_argument("requete")
        s.add_argument("--langue", default="en")
        s.add_argument("--pays", default="US")
        s.add_argument("--n", type=int, default=20)
        s.add_argument("--periode", choices=list(PERIODES), default="tout" if nom != "youtube" else "mois")
        if nom == "mots-cles":
            s.add_argument("--rapide", action="store_true", help="sans l'expansion a–z")
    t = sub.add_parser("themes")
    t.add_argument("--projet", choices=["shorts", "senior", "apps", "facebook", "tous"], required=True)
    a = p.parse_args()
    {"mots-cles": cmd_mots_cles, "youtube": cmd_youtube, "miniatures": cmd_miniatures, "themes": cmd_themes}[a.cmd](a)


if __name__ == "__main__":
    main()
