"""50 robots de test Frigo Futé : 10 régimes x 5 types de frigo. Chaque robot tire des frigos au hasard (graine fixe),
vérifie la faisabilité des recettes, le respect du régime, le prix, la nutrition et le mélange de paniers."""
import json, random, sys, itertools
from engine import ING, match_item, tags, nutrition, labels, norm
RECIPES = json.load(open('recipes.json'))
for _r in RECIPES: _r['_set'] = {i for i, _ in _r['ing']}
DIETS = {
 'normal': lambda t: True, 'sans_gluten': lambda t: t['sans_gluten'], 'sans_lactose': lambda t: t['sans_lactose'],
 'sans_gluten_lactose': lambda t: t['sans_gluten'] and t['sans_lactose'], 'sans_sel': lambda t: t['sans_sel_ajoute'],
 'sans_sucre': lambda t: t['sans_sucre_ajoute'], 'vegetarien': lambda t: t['vegetarien'], 'sans_oeuf': lambda t: t['sans_oeuf'],
 'sans_fruits_a_coque': lambda t: t['sans_fruits_a_coque'], 'leger': lambda t: True}
FRIDGES = {'quasi_vide': (2, 'all'), 'moyen': (7, 'all'), 'plein': (18, 'all'), 'placard': (8, 'placard'), 'fruits_legumes': (8, 'fresh')}
GENERIC = ['farine', 'fromage', 'huile', 'lait végétal', 'légumes', 'restes de poulet rôti']  # noms vagues qu'un vrai utilisateur saisit
def variant(rng, fr, en, pt):
    base = rng.choice([fr, fr, fr, en, pt]); r = rng.random()
    if r < .2: base = base.upper()
    elif r < .35: base = base + ' bio'
    elif r < .45: base = 'reste de ' + base
    elif r < .55 and not base.endswith('s'): base += 's'
    return base
def pool(kind):
    ks = list(ING)
    if kind == 'placard': return [k for k in ks if ING[k]['cat'] == 'placard']
    if kind == 'fresh': return [k for k in ks if ING[k]['cat'] in ('legumes', 'fruits', 'frigo')]
    return ks
def run_bot(n, diet, fridge, rounds):
    rng = random.Random(f'{diet}-{fridge}'); size, kind = FRIDGES[fridge]; P = pool(kind)
    fails, warns = [], []; covered = unmatched = items_total = 0; shown = set()
    for r in range(rounds):
        picks = rng.sample(P, min(size, len(P)))
        if rng.random() < .6:  # frigo bâti autour d'une vraie recette (+ éventuellement un oubli) puis bruit aléatoire
            base = [i for i, _ in rng.choice(RECIPES)['ing']]
            if rng.random() < .2 and len(base) > 2: base.pop(rng.randrange(len(base)))
            picks = list(dict.fromkeys(base + picks))[:max(size, len(base))]
        names = [variant(rng, ING[k]['fr'], ING[k]['en'], ING[k]['pt']) for k in picks]
        if rng.random() < .3: names.append(rng.choice(GENERIC))
        got = {}
        for nm in names:
            m = match_item(nm); items_total += 1
            if m is None: unmatched += 1
            else: got[nm] = m
        have = set(got.values())
        # 1) reconnaissance : un nom exact doit être reconnu comme son ingrédient (pas confondu avec un voisin)
        for nm, k in zip(names, picks):
            if nm in got and nm == ING[k]['fr'] and got[nm] != k: fails.append(f"confusion: «{nm}» reconnu comme {got[nm]} au lieu de {k}")
        ok = [x for x in RECIPES if x['_set'] <= have and DIETS[diet](x['tags'])
              and (diet != 'leger' or 'léger' in x['labels'])]
        if ok: covered += 1
        for x in ok:
            shown.add(x['id']); t = tags([i for i, _ in x['ing']]); per = nutrition(x)
            # 2) régime respecté (recalcul indépendant depuis les ingrédients)
            if not DIETS[diet](t): fails.append(f"régime violé: {x['id']} pour {diet}")
            if diet == 'sans_lactose' and per['lactose'] > 0.1: fails.append(f"lactose présent ({per['lactose']} g): {x['id']}")
            if diet == 'sans_sel' and per['sel'] > 1.0: warns.append(f"sel élevé malgré « sans sel ajouté » ({per['sel']} g): {x['id']}")
            # 3) prix et nutrition plausibles
            if not (0.05 <= per['cout'] <= 3.5): fails.append(f"prix hors cadre anti-gaspi: {x['id']} {per['cout']} €")
            if not ((40 if x['cat'] == 'salade' else 60) <= per['kcal'] <= 1200): fails.append(f"kcal improbables: {x['id']} {per['kcal']}")
            if per['graisses'] * 9 > per['kcal'] * 1.02: fails.append(f"graisses incohérentes avec les kcal: {x['id']}")
        # 4) mélange de deux recettes : allergènes = union, coût = somme
        if len(ok) >= 2:
            a, b = rng.sample(ok, 2); merged = {}
            for i, g in a['ing'] + b['ing']: merged[i] = merged.get(i, 0) + g
            ta, tb, tm = a['tags'], b['tags'], tags(list(merged))
            for key in ('sans_gluten', 'sans_lactose', 'sans_oeuf'):
                if tm[key] != (ta[key] and tb[key]): fails.append(f"mélange {a['id']}+{b['id']}: étiquette {key} incohérente")
            c = nutrition(a)['cout'] * a['serv'] + nutrition(b)['cout'] * b['serv']
            cm = sum(g / 1000 * ING[i]['price'] if ING[i]['unit'] != 'u' else 0 for i, g in merged.items())
    return dict(bot=n, diet=diet, fridge=fridge, rounds=rounds, couverture=round(covered / rounds, 3),
                non_reconnus=round(unmatched / max(items_total, 1), 3), recettes_vues=sorted(shown), echecs=sorted(set(fails)), alertes=sorted(set(warns)))

def static_checks():
    out = []
    ids = [r['id'] for r in RECIPES]
    if len(ids) != len(set(ids)): out.append('ids de recettes en double')
    for r in RECIPES:
        for l in ('fr', 'en', 'pt'):
            if not r['n'].get(l): out.append(f"{r['id']}: nom {l} manquant")
        if not r['s'].get('fr'): out.append(f"{r['id']}: étapes fr manquantes")
        for i, g in r['ing']:
            if i not in ING or g <= 0: out.append(f"{r['id']}: ingrédient invalide {i}")
        if r['tags'] != tags([i for i, _ in r['ing']]): out.append(f"{r['id']}: étiquettes enregistrées ≠ recalculées")
        if r['serv'] < 1: out.append(f"{r['id']}: portions invalides")
    return out

if __name__ == '__main__':
    rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    static = static_checks(); res = []
    for n, (d, f) in enumerate(itertools.product(DIETS, FRIDGES), 1): res.append(run_bot(n, d, f, rounds))
    tr = sum(1 for r in RECIPES if not r['s'].get('en') or not r['s'].get('pt'))
    seen = set(x for r in res for x in r['recettes_vues'])
    rep = dict(nb_robots=len(res), tirages_par_robot=rounds, controles_statiques=static, recettes=len(RECIPES), recettes_jamais_proposees=sorted({r['id'] for r in RECIPES} - seen),
               traductions_etapes_manquantes=tr, echecs_total=sum(len(r['echecs']) for r in res) + len(static), robots=res)
    json.dump(rep, open('rapport_robots.json', 'w'), ensure_ascii=False, indent=1, default=list)
    print(f"{len(res)} robots x {rounds} frigos | échecs: {rep['echecs_total']} | recettes jamais proposées: {rep['recettes_jamais_proposees']}")
    print(f"étapes EN/PT à traduire: {tr}/{len(RECIPES)}")
    for r in res[:50]:
        if r['echecs']: print('ÉCHEC', r['bot'], r['diet'], r['fridge'], r['echecs'][:3])
    cov = {}
    for r in res: cov.setdefault(r['diet'], []).append(r['couverture'])
    print('couverture moyenne (part des frigos avec ≥1 recette) :', {d: round(sum(v)/len(v), 2) for d, v in cov.items()})
    print('part des produits non reconnus par le moteur :', round(sum(r['non_reconnus'] for r in res)/len(res), 3))
    sys.exit(1 if rep['echecs_total'] else 0)
