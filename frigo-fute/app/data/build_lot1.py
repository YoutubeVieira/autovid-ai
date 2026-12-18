import json, sys
from engine import ING, BY_FR, tags, nutrition, labels
rec = {r['id']: r for r in json.load(open('recipes.json'))}
n = 0
for line in open('lot1.txt', encoding='utf-8'):
    line = line.strip()
    if not line: continue
    rid, cat, fr, en, pt, serv, minutes, ing, steps = line.split('|')
    r = dict(id=rid, cat=cat, n=dict(fr=fr, en=en, pt=pt), serv=int(serv), min=int(minutes),
             ing=[(BY_FR[a.rsplit(':', 1)[0]], int(a.rsplit(':', 1)[1])) for a in ing.split(',')], s={'fr': [x.strip() for x in steps.split(' / ')]})
    r['tags'] = tags([i for i, _ in r['ing']]); r['par_portion'] = nutrition(r); r['labels'] = labels(r['par_portion'])
    rec[rid] = r; n += 1
json.dump(list(rec.values()), open('recipes.json', 'w'), ensure_ascii=False, indent=1)
print(n, 'recettes du lot 1 ajoutées ; total', len(rec))
