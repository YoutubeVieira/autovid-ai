"""Fabrique le preset de montage d'un episode a partir de monde_tiktok.json (pastille, carton de fin, hook ecrit, compteur).
    python3 preset_ep.py --episode 2 --titre "Les premiers habitants" [--cta "COMMENTE TON PRENOM ET TON METIER"] [--objectif 10000 --label AMIS]
Les textes sont sans accent (la police pixel n'a pas toutes les majuscules accentuees)."""
import argparse
import json
import os
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
def sa(t):
    return "".join(c for c in unicodedata.normalize("NFKD", t.upper()) if not unicodedata.combining(c)) if POLICE == "pixel" else t.upper()

ap = argparse.ArgumentParser()
ap.add_argument("--police", choices=["poppins", "lilita", "pixel"], default="poppins", help="lilita = police ronde lisible avec accents (defaut) ; pixel = Press Start 2P")
ap.add_argument("--episode", type=int, required=True)
ap.add_argument("--titre", required=True)
ap.add_argument("--cta", default="COMMENTE TON PRENOM ET TON METIER")
ap.add_argument("--objectif", type=int)
ap.add_argument("--label")
ap.add_argument("--grade", action="store_true", help="etalonnage plus contraste/sature (look des references)")
ap.add_argument("--hook-secondes", type=float, default=2.8)
a = ap.parse_args()
POLICE = a.police
p = json.load(open(os.path.join(HERE, "..", "editor", "presets", "monde_tiktok.json"), encoding="utf-8"))
if a.police == "poppins":                    # mise en page aérée: zones séparées, textes plus petits (HUD en haut, hook sous le HUD, badge au tiers, sous-titres bas)
    p["captions"].update(font="Poppins ExtraBold", size=56, outline=7, margin_v=470, uppercase=False)
    p["hook"].update(size=40, margin_v=330, seconds=2.4)
    p["hud"].update(title_size=32, counter_size=40, bar_height=130)
    p["badge"].update(size=36, seconds=1.5, y=700)
    p["outro"].update(title_size=58, subtitle_size=32)
    p["episode"].update(size=34)
elif a.police == "lilita":                     # typographie lisible: grosse, ronde, accentuee
    p["captions"].update(font="Lilita One", size=84, outline=9, margin_v=430)
    p["hook"].update(size=62, margin_v=330)
    p["hud"].update(title_size=44, counter_size=54, bar_height=160)
    p["outro"].update(title_size=84, subtitle_size=46)
    p["episode"].update(size=46)
p["episode"]["label"] = sa(f"EPISODE {a.episode}")
p["outro"]["subtitle"] = "|".join([sa(f"EPISODE {a.episode}"), sa(a.titre), sa(a.cta)])
p["hook"]["seconds"] = a.hook_secondes
p["episode"]["seconds"] = 0     # le HUD affiche deja « EPISODE N » ; la pastille masquerait le hook
if a.objectif:
    p["hud"].update(counter_max=a.objectif, counter_label=sa(a.label or "AMIS"), default_sub=sa(f"OBJECTIF {a.objectif:,}".replace(",", " ")))
_etat = os.path.join(HERE, "etat.json")
if os.path.exists(_etat):
    p["captions"]["noms"] = [h["prenom"] for h in json.load(open(_etat, encoding="utf-8"))["habitants"]]   # prenoms mis en valeur
    p["captions"]["couleur_noms"] = "00E5FF"
if a.grade:
    p["fx"]["grade"] = {"saturation": 1.28, "contrast": 1.1, "gamma": 0.93, "vignette": True}
out = os.path.join(HERE, "..", "editor", "presets", f"monde_ep{a.episode:02d}.json")
json.dump(p, open(out, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print(out)
