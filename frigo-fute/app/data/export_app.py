"""Exporte la base (ingrédients + recettes) vers app/www/recipes.js, au format attendu par l'appli."""
import json
from engine import ING
R = json.load(open('recipes.json'))
CATS = {'frigo': ('Restes du frigo','Fridge leftovers','Sobras da geladeira'), 'placard': ('Placard','Pantry','Despensa'), 'soupe': ('Soupes','Soups','Sopas'),
        'plat rapide': ('Plats rapides','Quick meals','Pratos rápidos'), 'gâteau': ('Gâteaux','Cakes','Bolos'), 'dessert': ('Desserts','Desserts','Sobremesas'),
        'salade': ('Salades','Salads','Saladas'), 'fruits': ('Fruits','Fruit','Frutas'), 'petit-déjeuner': ('Petit-déjeuner','Breakfast','Café da manhã')}
AL = {'G': ('gluten','gluten','glúten'), 'L': ('lait','milk','leite'), 'E': ('œuf','egg','ovo'), 'N': ('fruits à coque','tree nuts','castanhas'), 'P': ('arachide','peanut','amendoim'),
      'S': ('soja','soy','soja'), 'F': ('poisson','fish','peixe'), 'C': ('crustacés','shellfish','crustáceos'), 'M': ('moutarde','mustard','mostarda'), 'K': ('céleri','celery','aipo'), 'W': ('sésame','sesame','gergelim')}
def mask(r):
    t = r['tags']; m = 0
    for bit, k in ((1,'sans_gluten'),(2,'sans_lactose'),(4,'sans_oeuf'),(8,'sans_fruits_a_coque'),(16,'sans_sucre_ajoute'),(32,'sans_sel_ajoute'),(64,'vegetarien')):
        if t[k]: m |= bit
    if 'léger' in r['labels']: m |= 128
    return m
used = sorted({i for r in R for i, _ in r['ing']})
ing = {k: dict(fr=ING[k]['fr'], en=ING[k]['en'], pt=ING[k]['pt']) for k in used}
out = []
for r in R:
    p = r['par_portion']
    al = ''.join(sorted({f for i, _ in r['ing'] for f in ING[i]['flags'] if f in AL}))
    out.append(dict(id=r['id'], c=r['cat'], n=r['n'], ing=[i for i, _ in r['ing']], q=[g for _, g in r['ing']], serv=r['serv'], min=r['min'], s={'fr': r['s']['fr']},
                    k=[round(p['kcal']), round(p['graisses'], 1), round(p['sucres'], 1), round(p['sel'], 2), round(p['lactose'], 1)], cost=round(p['cout'], 2), tg=mask(r), al=al))
js = ("// Généré par app/data/export_app.py : ne pas modifier à la main.\n"
      "// Valeurs nutritionnelles et prix : estimations indicatives par personne.\n"
      f"const ING={json.dumps(ing, ensure_ascii=False, separators=(',', ':'))};\n"
      f"const AL={json.dumps({k: dict(zip(('fr','en','pt'), v)) for k, v in AL.items()}, ensure_ascii=False, separators=(',', ':'))};\n"
      f"const RCAT={json.dumps({k: dict(zip(('fr','en','pt'), v)) for k, v in CATS.items()}, ensure_ascii=False, separators=(',', ':'))};\n"
      f"const RECIPES={json.dumps(out, ensure_ascii=False, separators=(',', ':'))};\n")
open('../www/recipes.js', 'w', encoding='utf-8').write(js)
print(len(out), 'recettes,', len(ing), 'ingrédients ->', round(len(js) / 1024), 'Ko')
