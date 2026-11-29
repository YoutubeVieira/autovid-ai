"""Données de la carte (monde -> pays -> village) à partir de etat.json + lieux.json. Utilisé par blender/blocky/episode_carte.py.
    python3 carte.py            # écrit monde/carte/spec.json et affiche le résumé (qui, où, combien)"""
import json
import os
HERE = os.path.dirname(os.path.abspath(__file__))
etat = json.load(open(os.path.join(HERE, "etat.json"), encoding="utf-8"))
lieux = json.load(open(os.path.join(HERE, "lieux.json"), encoding="utf-8"))
pins, sans = [], []
for h in etat["habitants"]:
    l = lieux.get(h["prenom"])
    (pins if l else sans).append({"nom": h["prenom"], "metier": h["metier_dit"], **(l or {})})
# personnages originaux (pas des habitants): affichés d'une autre couleur
perso = [{"nom": "La star", "metier": "personnage", "ville": "Orlando", "pays": "États-Unis", "lat": 28.54, "lon": -81.38, "type": "personnage"}]
par_pays = {}
for p in pins:
    par_pays[p["pays"]] = par_pays.get(p["pays"], 0) + 1
spec = {"total": len(etat["habitants"]), "places": len(pins), "sans_lieu": [s["nom"] for s in sans], "par_pays": par_pays, "pins": pins, "personnages": perso}
os.makedirs(os.path.join(HERE, "carte"), exist_ok=True)
json.dump(spec, open(os.path.join(HERE, "carte", "spec.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{spec['total']} habitants, {spec['places']} placés sur la carte, sans lieu: {', '.join(spec['sans_lieu']) or 'aucun'} | par pays: {par_pays}")
