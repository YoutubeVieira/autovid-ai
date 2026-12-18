"""Moteur commun : calculs nutrition/prix/étiquettes et correspondance frigo -> ingrédients (miroir de matchKey de l'appli)."""
import json, re, unicodedata
from nutrition import NUT, GRAMS_PER_UNIT
ING = json.load(open('ingredients.json'))
BY_FR = {v['fr']: k for k, v in ING.items()}
ANIMAL = {'jambon','lardons','saucisse','poulet','boeuf_hache','saumon','thon_en_boite','sardines_en_boite'}
FLAG_NAMES = dict(G='gluten', L='lait', E='œuf', N='fruits à coque', P='arachide', S='soja', F='poisson', C='crustacés', M='moutarde', K='céleri', W='sésame')

def norm(s):
    s = unicodedata.normalize('NFD', s.lower()); s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()
STOP = {'de','d','du','des','la','le','les','en','a','au','aux','et'}
def stem(t): return t[:-1] if len(t) > 3 and t[-1] in 'sx' else t
def tokens(s): return frozenset(stem(t) for t in norm(s).split() if t not in STOP)
NAMESETS = {k: [tokens(v[l]) for l in ('fr','en','pt')] for k, v in ING.items()}

def match_item(name):
    """Renvoie l'id d'ingrédient reconnu (le plus précis) ou None."""
    it = tokens(name); best = None; size = 0
    for k, sets in NAMESETS.items():
        for s in sets:
            if s and s <= it and len(s) > size: best, size = k, len(s)
    return best

def tags(ids):
    flags = set(); [flags.update(ING[i]['flags']) for i in ids]
    return dict(sans_gluten='G' not in flags, sans_lactose='L' not in flags, sans_oeuf='E' not in flags,
                sans_fruits_a_coque=not (flags & {'N','P'}), sans_sucre_ajoute='U' not in flags, sans_sel_ajoute='T' not in flags,
                vegetarien=not (set(ids) & ANIMAL), allergenes=[FLAG_NAMES[f] for f in sorted(flags) if f in FLAG_NAMES])

def nutrition(recipe):
    """Totaux puis par portion : kcal, graisses, sucres, sel, lactose (g) + coût (€)."""
    t = dict(kcal=0., graisses=0., sucres=0., sel=0., lactose=0., cout=0.)
    for i, g in recipe['ing']:
        k, f, s, sel, lac = NUT[ING[i]['fr']]; q = g / 100
        t['kcal'] += k*q; t['graisses'] += f*q; t['sucres'] += s*q; t['sel'] += sel*q; t['lactose'] += lac*q
        p = ING[i]; t['cout'] += (g/GRAMS_PER_UNIT[p['fr']]*p['price']) if p['unit']=='u' else g/1000*p['price']
    n = recipe['serv']
    return {k: round(v/n, 2) for k, v in t.items()}

def labels(per):
    """Étiquettes « régime » indicatives, par portion (ce ne sont pas des allégations réglementaires)."""
    L = []
    if per['kcal'] <= 450: L.append('léger')
    if per['graisses'] <= 10: L.append('peu gras')
    if per['sucres'] <= 8: L.append('peu sucré')
    if per['sel'] <= 0.5: L.append('peu salé')
    return L
