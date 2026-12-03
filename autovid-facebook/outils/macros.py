#!/usr/bin/env python3
"""Macros réelles d'une recette, calculées depuis la base officielle USDA FoodData Central.

  python3 outils/macros.py recettes/<slug>.json            calcule, compare à l'annonce, écrit <slug>.macros.json
  python3 outils/macros.py chercher "chicken breast raw"   liste les aliments USDA (fdcId) pour choisir

Règle du projet : un chiffre de protéines ou de calories n'apparaît à l'écran que s'il sort de cet outil.
Clé : USDA_API_KEY dans .env (gratuite, https://api.data.gov/signup/) ; sans clé, DEMO_KEY (vite limitée).
Les valeurs USDA sont pour 100 g ; « g » dans la recette = poids de l'ingrédient tel qu'il est pesé (cru ou cuit, selon l'aliment choisi).
"""
import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
CACHE = ICI / "donnees" / "usda-cache.json"
API = "https://api.nal.usda.gov/fdc/v1"
# numéros de nutriments USDA : énergie (208, ou Atwater 958/957 pour les aliments « Foundation »), protéines, lipides, glucides
ENERGIE = ("208", "958", "957")
NUM = {"proteines": "203", "lipides": "204", "glucides": "205"}


def cle():
    k = os.environ.get("USDA_API_KEY")
    env = ICI / ".env"
    if not k and env.exists():
        for l in env.read_text(encoding="utf-8").splitlines():
            if l.startswith("USDA_API_KEY="):
                k = l.split("=", 1)[1].split("#")[0].strip()
    return k or "DEMO_KEY"


def get(chemin, **params):
    params = {k: v for k, v in params.items() if v is not None}
    k = cle()
    req = urllib.request.Request(f"{API}{chemin}?{urllib.parse.urlencode(params, doseq=True)}",
                                 headers={"X-Api-Key": k, "User-Agent": "autovid-facebook"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 429:
            sys.exit("USDA : limite de requêtes atteinte (DEMO_KEY ?). Créez une clé gratuite sur https://api.data.gov/signup/ "
                     "et écrivez-la vous-même dans .env (USDA_API_KEY=…). Ne la collez jamais dans le chat.")
        raise


def chercher(q, n=8):
    d = get("/foods/search", query=q, dataType=["Foundation", "SR Legacy"], pageSize=n)
    return d.get("foods", [])


def valeurs(aliment):
    v = {}
    nuts = {n.get("nutrientNumber"): n.get("value") for n in aliment.get("foodNutrients", [])}
    for e in ENERGIE:
        if nuts.get(e) is not None:
            v["calories"] = float(nuts[e])
            break
    for k, num in NUM.items():
        v[k] = max(0.0, float(nuts.get(num) or 0.0))
    return v


def aliment(ing, cache):
    """Choisit l'aliment USDA : fdcId donné, sinon premier résultat de la recherche (noté pour relecture)."""
    q = ing.get("usda") or ing["nom"]
    cle_c = str(ing.get("fdc") or q)
    if cle_c not in cache:
        if ing.get("fdc"):
            f = get(f"/food/{ing['fdc']}")
            nuts = [{"nutrientNumber": n["nutrient"]["number"], "value": n.get("amount")} for n in f.get("foodNutrients", [])
                    if "nutrient" in n]
            f = {"fdcId": f["fdcId"], "description": f["description"], "dataType": f.get("dataType"), "foodNutrients": nuts}
        else:
            res = chercher(q, 5)
            if not res:
                sys.exit(f"Aucun aliment USDA pour « {q} » : préciser \"usda\" ou \"fdc\".")
            f = res[0]
        cache[cle_c] = {"fdcId": f["fdcId"], "description": f["description"], "dataType": f.get("dataType"),
                        "pour_100g": valeurs(f)}
    return cache[cle_c]


def calculer(chemin):
    r = json.loads(Path(chemin).read_text(encoding="utf-8"))
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    portions = float(r.get("portions", 1))
    tot = {"calories": 0.0, "proteines": 0.0, "glucides": 0.0, "lipides": 0.0}
    lignes = []
    for ing in r["ingredients"]:
        a = aliment(ing, cache)
        k = float(ing["g"]) / 100.0
        p = {x: a["pour_100g"].get(x, 0.0) * k for x in tot}
        for x in tot:
            tot[x] += p[x]
        lignes.append((ing, a, p))
    CACHE.parent.mkdir(exist_ok=True)
    CACHE.write_text(json.dumps(cache, indent=1, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    par = {x: tot[x] / portions for x in tot}
    print(f"{r.get('titre', chemin)} — {portions:g} portion(s)\n")
    print(f"{'ingrédient':<34} {'g':>5} {'kcal':>6} {'prot':>6} {'gluc':>6} {'lip':>6}   aliment USDA (fdcId)")
    for ing, a, p in lignes:
        print(f"{ing['nom'][:34]:<34} {ing['g']:>5} {p['calories']:>6.0f} {p['proteines']:>6.1f} {p['glucides']:>6.1f} "
              f"{p['lipides']:>6.1f}   {a['description'][:48]} ({a['fdcId']})")
    print(f"\nPAR PORTION : {par['calories']:.0f} kcal · {par['proteines']:.1f} g protéines · {par['glucides']:.1f} g glucides · "
          f"{par['lipides']:.1f} g lipides")
    # Arrondis honnêtes pour l'écran : protéines arrondies vers le bas, calories vers le haut (à 5 près).
    ecran = {"proteines": int(par["proteines"]), "calories": int(-(-par["calories"] // 5) * 5)}
    print(f"À L'ÉCRAN : {ecran['proteines']}g PROTEIN • {ecran['calories']} CALORIES")
    probleme = []
    ann = r.get("annonce", {})
    if ann.get("proteines") and ann["proteines"] > ecran["proteines"]:
        probleme.append(f"annonce {ann['proteines']} g de protéines > calcul {par['proteines']:.1f} g")
    if ann.get("calories") and ann["calories"] < ecran["calories"]:
        probleme.append(f"annonce {ann['calories']} kcal < calcul {par['calories']:.0f} kcal")
    for x in probleme:
        print("⚠", x, "— corriger l'annonce (titre, texte à l'écran, légende) ou la recette")
    out = Path(chemin).with_suffix(".macros.json")
    out.write_text(json.dumps({"par_portion": {k: round(v, 1) for k, v in par.items()}, "ecran": ecran,
                               "source": "USDA FoodData Central",
                               "aliments": [{"nom": i["nom"], "g": i["g"], "fdcId": a["fdcId"], "description": a["description"]}
                                            for i, a, _ in lignes]}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n✔ {out}")
    return 1 if probleme else 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cible", help="recettes/<slug>.json, ou « chercher »")
    p.add_argument("requete", nargs="?")
    a = p.parse_args()
    if a.cible == "chercher":
        for f in chercher(a.requete):
            v = valeurs(f)
            print(f"{f['fdcId']:>8}  {f.get('dataType',''):<11} {f['description'][:60]:<60} "
                  f"{v.get('calories', 0):>4.0f} kcal {v['proteines']:>5.1f} g prot /100 g")
        return 0
    return calculer(a.cible)


if __name__ == "__main__":
    sys.exit(main())
