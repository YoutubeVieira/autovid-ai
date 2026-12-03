#!/usr/bin/env python3
"""Cherche et télécharge des vidéos libres (Pexels, Pixabay) pour les hooks et les plans du coach.

  python3 outils/stock-videos.py "senior woman chair exercise" --liste
  python3 outils/stock-videos.py "senior woman chair exercise" --choix 3 --vers entrees/hook-balance/coach/01.mp4

Clés gratuites (jamais dans git ni dans le chat) dans les variables d'environnement ou le fichier .env du projet :
  PEXELS_API_KEY=…    (https://www.pexels.com/api/)
  PIXABAY_API_KEY=…   (https://pixabay.com/api/docs/)
Licences : Pexels et Pixabay autorisent l'usage commercial gratuit, sans attribution obligatoire (le crédit est
quand même écrit dans <fichier>.txt et repris dans la description YouTube). Interdit : revendre la vidéo telle
quelle, ou laisser croire qu'une personne filmée recommande la chaîne ou un produit.
"""
import argparse
import json
import os
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent


def cle(nom):
    if os.environ.get(nom):
        return os.environ[nom]
    env = ICI / ".env"
    if env.exists():
        for ligne in env.read_text(encoding="utf-8").splitlines():
            k, _, v = ligne.partition("=")
            if k.strip() == nom and v.split("#")[0].strip():
                return v.split("#")[0].strip()
    return None


def get_json(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "autovid-senior/1.0", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def meilleur_fichier(fichiers, largeur_min):
    """Le plus petit fichier ≥ largeur_min en 16:9 horizontal ; sinon le plus large."""
    hor = [f for f in fichiers if f["w"] >= f["h"]]
    ok = sorted((f for f in hor if f["w"] >= largeur_min), key=lambda f: f["w"])
    return ok[0] if ok else (max(hor or fichiers, key=lambda f: f["w"]) if fichiers else None)


def pexels(q, n, largeur_min):
    k = cle("PEXELS_API_KEY")
    if not k:
        return [], "PEXELS_API_KEY absente"
    url = f"https://api.pexels.com/videos/search?query={urllib.parse.quote(q)}&orientation=landscape&per_page={n}"
    data = get_json(url, {"Authorization": k})
    out = []
    for v in data.get("videos", []):
        f = meilleur_fichier([{"url": x["link"], "w": x.get("width") or 0, "h": x.get("height") or 0}
                              for x in v.get("video_files", []) if x.get("file_type") == "video/mp4"], largeur_min)
        if f:
            out.append({"source": "Pexels", "id": v["id"], "duree": v.get("duration"), "largeur": f["w"], "hauteur": f["h"],
                        "fichier": f["url"], "page": v.get("url"), "auteur": (v.get("user") or {}).get("name", "?"),
                        "description": v.get("url", "").rstrip("/").split("/")[-1].rsplit("-", 1)[0].replace("-", " ")})
    return out, None


def pixabay(q, n, largeur_min):
    k = cle("PIXABAY_API_KEY")
    if not k:
        return [], "PIXABAY_API_KEY absente"
    url = f"https://pixabay.com/api/videos/?key={k}&q={urllib.parse.quote(q)}&per_page={max(3, n)}&safesearch=true"
    data = get_json(url)
    out = []
    for v in data.get("hits", []):
        f = meilleur_fichier([{"url": x["url"], "w": x.get("width") or 0, "h": x.get("height") or 0}
                              for x in (v.get("videos") or {}).values() if x.get("url")], largeur_min)
        if f:
            out.append({"source": "Pixabay", "id": v["id"], "duree": v.get("duration"), "largeur": f["w"], "hauteur": f["h"],
                        "fichier": f["url"], "page": v.get("pageURL"), "auteur": v.get("user", "?"), "description": v.get("tags", "")})
    return out, None


def chercher(q, n=10, largeur_min=1920, duree_min=4, duree_max=40):
    res, notes = [], []
    for nom, fn in (("Pexels", pexels), ("Pixabay", pixabay)):
        try:
            r, note = fn(q, n, largeur_min)
        except Exception as e:
            r, note = [], f"erreur {e}"
        res += r
        if note:
            notes.append(f"{nom} : {note}")
    res = [r for r in res if r["duree"] is None or duree_min <= r["duree"] <= duree_max]
    res.sort(key=lambda r: (r["largeur"] < largeur_min, abs((r["duree"] or 10) - 10)))
    return res, notes


def telecharger(r, dest):
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".download")
    req = urllib.request.Request(r["fichier"], headers={"User-Agent": "autovid-senior/1.0"})
    with urllib.request.urlopen(req, timeout=120) as src, open(tmp, "wb") as f:
        while bloc := src.read(1 << 20):
            f.write(bloc)
    # Normalisé : 1920×1080 max, 30 i/s, H.264, sans son (la voix et la musique viennent d'ailleurs).
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-an", "-vf",
                    "scale='min(1920,iw)':-2,fps=30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", str(dest)], check=True)
    tmp.unlink()
    dest.with_suffix(".txt").write_text(f'Video: "{r["description"]}" by {r["auteur"]} ({r["source"]} License) — {r["page"]}\n', encoding="utf-8")
    return dest


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("recherche", help='en anglais, concret : "senior woman stretching living room", "older man walking park"')
    p.add_argument("--n", type=int, default=10)
    p.add_argument("--largeur-min", type=int, default=1920)
    p.add_argument("--liste", action="store_true")
    p.add_argument("--choix", type=int)
    p.add_argument("--vers", help="fichier de destination, ex. entrees/<slug>/coach/01.mp4")
    a = p.parse_args()
    res, notes = chercher(a.recherche, a.n, a.largeur_min)
    for nt in notes:
        print("⚠", nt)
    if not res:
        sys.exit("Aucune vidéo trouvée (clés absentes, ou essayer d'autres mots en anglais).")
    for i, r in enumerate(res, 1):
        print(f'{i:2d}. {r["source"]:<7} {r["duree"] or "?":>3} s  {r["largeur"]}×{r["hauteur"]}  {r["description"][:55]:<55}  {r["page"]}')
    if a.liste or not a.choix:
        print("\nRegardez sur la page, puis relancez avec --choix N --vers entrees/<slug>/coach/NN.mp4")
        return
    if not a.vers:
        sys.exit("Indiquez --vers (ex. entrees/hook-balance/coach/01.mp4)")
    out = telecharger(res[a.choix - 1], a.vers)
    print(f"\n✔ {out}  (crédit : {out.with_suffix('.txt')})")


if __name__ == "__main__":
    main()
