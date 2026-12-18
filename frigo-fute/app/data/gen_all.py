"""Génère ~900 recettes anti-gaspi par familles de plats. Chaque recette est recalculée (nutrition, coût, étiquettes) puis filtrée."""
import json, itertools, re, unicodedata
from engine import ING, BY_FR, tags, nutrition, labels
def I(k): return BY_FR[k]
def N(k, l): return ING[I(k)][l]
def up(s): return s[0].upper() + s[1:]
def slug(s):
    s = ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')
def de(k):
    n = N(k, 'fr'); return ("d'" + n) if (n[0] in 'aeiouyéèêàâîïôûœ' or (n[0] == 'h' and not n.startswith('haricot'))) else 'de ' + n
HARD = {'carotte','potiron','patate douce','navet','céleri-rave','betterave','chou','chou-fleur','poireau','pomme de terre','fenouil'}
def cook(k): return 25 if k in HARD else 12
OUT = []
def add(cat, fr, en, pt, serv, minutes, ing, steps):
    m = {}
    for a, g in ing: m[I(a)] = m.get(I(a), 0) + g
    ing = list(m.items()); rid = slug(fr); base = rid; c = 2
    while any(r['id'] == rid for r in OUT): rid = f'{base}-{c}'; c += 1
    r = dict(id=rid, cat=cat, n=dict(fr=fr, en=en, pt=pt), serv=serv, min=minutes, ing=ing, s={'fr': steps}, gen=True)
    r['tags'] = tags([i for i, _ in ing]); r['par_portion'] = nutrition(r); r['labels'] = labels(r['par_portion'])
    p = r['par_portion']
    if (45 if cat == 'salade' else 70) <= p['kcal'] <= 1100 and p['cout'] <= 3.2: OUT.append(r)
    else: DROPPED.append((rid, p['kcal'], p['cout']))
DROPPED = []

# 1. SOUPES ---------------------------------------------------------------
F = [("", "", "", [], ""),
     (" à la crème", " with cream", " com creme", [("crème fraîche", 80)], "Terminer avec la crème, hors du feu."),
     (" au lait de coco", " with coconut milk", " com leite de coco", [("lait de coco", 150)], "Ajouter le lait de coco en fin de cuisson."),
     (" au curry", " with curry", " ao curry", [("curry", 3)], "Parfumer au curry dès le début de la cuisson."),
     (" au cumin", " with cumin", " com cominho", [("cumin", 2)], "Relever de cumin."),
     (" au yaourt", " with yogurt", " com iogurte", [("yaourt nature", 125)], "Servir avec une cuillère de yaourt."),
     (" aux herbes", " with herbs", " com ervas", [("persil", 5), ("ciboulette", 4)], "Parsemer d'herbes fraîches.")]
SOUP = ['carotte','courgette','potiron','poireau','chou','chou-fleur','brocoli','champignon','tomate','betterave','navet','céleri-rave','épinards','patate douce','haricots verts','petits pois','fenouil','aubergine','poivron','maïs']
for i, m in enumerate(SOUP):
    for f in [F[0], F[1 + i % 6], F[1 + (i + 2) % 6], F[1 + (i + 4) % 6]]:
        base = [(m, 600 if m == 'patate douce' else 500), ('oignon', 80), ("huile d'olive", 10)] + ([('pomme de terre', 200)] if m != 'patate douce' else [])
        add('soupe', f"Soupe {de(m)}{f[0]}", f"{up(N(m,'en'))} soup{f[1]}", f"Sopa de {N(m,'pt')}{f[2]}", 4, 20 + cook(m),
            base + f[3], [f"Couper {N(m,'fr')}, les pommes de terre et l'oignon en morceaux.", f"Faire revenir l'oignon dans l'huile, couvrir d'eau, cuire {cook(m)+10} min.", "Mixer. " + f[4]])

# 2. GRATINS -------------------------------------------------------------
GR = ['courgette','chou-fleur','brocoli','poireau','potiron','aubergine','épinards','champignon','carotte','navet','céleri-rave','fenouil','chou','patate douce','pomme de terre','haricots verts']
SAU = [(" à la béchamel", " with béchamel", " com molho branco", [("lait",250),("farine de blé",25),("beurre",25),("fromage râpé",60)], "Préparer une béchamel avec farine, beurre et lait, la verser sur les légumes, ajouter le fromage."),
       (" à la crème", " with cream", " com creme", [("crème fraîche",100),("oeuf",110),("fromage râpé",50)], "Mélanger crème et œufs, verser sur les légumes, parsemer de fromage."),
       (" à la tomate et à la mozzarella", " with tomato and mozzarella", " com tomate e mussarela", [("tomate",200),("mozzarella",120)], "Couvrir de tomates en rondelles et de mozzarella."),
       (" sans lactose", " dairy-free", " sem lactose", [("lait de riz",250),("maïzena",25),("huile de tournesol",20)], "Délayer la maïzena dans le lait de riz chaud, épaissir 3 min, verser sur les légumes.")]
for g in GR:
    q = 700 if g == 'pomme de terre' else 600
    for s in SAU: add('frigo', f"Gratin {de(g)}{s[0]}", f"{up(N(g,'en'))} gratin{s[1]}", f"Gratinado de {N(g,'pt')}{s[2]}", 4, 55,
                      [(g, q)] + s[3], [f"Cuire {N(g,'fr')} en morceaux {cook(g)} min à l'eau ou à la vapeur, égoutter, disposer dans un plat.", s[4], "Gratiner 25 min à 190 °C."])
for g in ['chou-fleur','poireau','brocoli','pomme de terre','courgette','haricots verts']:
    add('frigo', f"Gratin {de(g)} au jambon", f"{up(N(g,'en'))} and ham gratin", f"Gratinado de {N(g,'pt')} e presunto", 4, 55,
        [(g, 700 if g == 'pomme de terre' else 600), ('jambon',120), ('lait',250), ('farine de blé',25), ('beurre',25)],
        [f"Cuire {N(g,'fr')} {cook(g)} min, disposer avec le jambon en dés.", "Napper d'une béchamel (farine, beurre, lait).", "Gratiner 25 min à 190 °C."])

# 3. POÊLÉES -------------------------------------------------------------
PV = ['courgette','poivron','aubergine','champignon','carotte','brocoli','chou-fleur','haricots verts','tomate','pomme de terre','patate douce','petits pois']
SE = [(" au paprika"," with paprika"," com páprica",[("paprika",3)],""), (" au curry"," with curry"," ao curry",[("curry",3)],""),
      (" au cumin"," with cumin"," com cominho",[("cumin",2)],""), (" aux herbes de Provence"," with Provence herbs"," com ervas de Provença",[("herbes de Provence",2)],""),
      (" à l'asiatique"," Asian-style"," ao estilo asiático",[("gingembre",5),("sauce soja",20)],"")]
for k, (a, b) in enumerate(itertools.combinations(PV, 2)):
    s = SE[k % 5]; t = max(cook(a), cook(b))
    add('frigo', f"Poêlée {de(a)} et {N(b,'fr')}{s[0]}", f"{up(N(a,'en'))} and {N(b,'en')} sauté{s[1]}", f"Refogado de {N(a,'pt')} e {N(b,'pt')}{s[2]}", 4, 15 + t,
        [(a, 300), (b, 300), ('ail', 6), ("huile d'olive", 20)] + s[3],
        [f"Couper {N(a,'fr')} et {N(b,'fr')} en dés.", f"Les faire dorer à l'huile avec l'ail, à feu moyen, {t} min.", "Assaisonner avec l'épice et servir chaud."])

# 4. SALADES -------------------------------------------------------------
RAW = ['concombre','tomate','carotte','radis','betterave','chou','salade','fenouil','poivron','maïs','champignon','courgette']
DR = [(" au citron"," with lemon"," com limão",[("citron",30),("huile d'olive",20)]), (" à la moutarde"," with mustard dressing"," com molho de mostarda",[("vinaigre",15),("moutarde",10),("huile de tournesol",20)]),
      (" au yaourt"," with yogurt dressing"," com molho de iogurte",[("yaourt nature",125),("citron",20),("ciboulette",4)])]
for k, (a, b) in enumerate(itertools.combinations(RAW, 2)):
    d = DR[k % 3]
    add('salade', f"Salade {de(a)} et {N(b,'fr')}{d[0]}", f"{up(N(a,'en'))} and {N(b,'en')} salad{d[1]}", f"Salada de {N(a,'pt')} e {N(b,'pt')}{d[2]}", 4, 15,
        [(a, 300), (b, 300)] + d[3], [f"Laver et couper {N(a,'fr')} et {N(b,'fr')}.", "Préparer la sauce, mélanger et servir frais."])
BASE = [('riz',200,'Cuire et refroidir le riz.'),('pâtes',240,'Cuire et refroidir les pâtes.'),('semoule',200,'Gonfler la semoule à l\'eau chaude.'),('quinoa',200,'Cuire le quinoa et le refroidir.'),
        ('lentilles',200,'Cuire les lentilles 25 min et les refroidir.'),('pois chiches',120,'Cuire les pois chiches (trempés la veille).'),('haricots blancs',150,'Cuire les haricots blancs (trempés la veille).'),
        ('haricots rouges',150,'Cuire les haricots rouges (trempés la veille).'),('pomme de terre',600,'Cuire les pommes de terre et les couper en dés.')]
ADD = [("au thon et à la tomate","with tuna and tomato","ao atum e tomate",[("thon en boîte",160),("tomate",200)]),
       ("à la mozzarella et au basilic","with mozzarella and basil","com mussarela e manjericão",[("mozzarella",100),("tomate",200),("basilic",4)]),
       ("aux œufs durs et au concombre","with boiled eggs and cucumber","com ovos cozidos e pepino",[("oeuf",165),("concombre",150)]),
       ("au jambon et au maïs","with ham and corn","com presunto e milho",[("jambon",100),("maïs",100)]),
       ("au poulet et aux poivrons","with chicken and peppers","com frango e pimentão",[("poulet",200),("poivron",150)]),
       ("aux sardines et au citron","with sardines and lemon","com sardinha e limão",[("sardines en boîte",160),("citron",30),("persil",5)])]
for (b, q, st), a in itertools.product(BASE, ADD):
    add('salade', f"Salade {de(b)} {a[0]}", f"{up(N(b,'en'))} salad {a[1]}", f"Salada de {N(b,'pt')} {a[2]}", 4, 30,
        [(b, q)] + a[3] + [("huile d'olive", 20), ('vinaigre', 10)], [st, "Ajouter les autres ingrédients coupés en dés.", "Assaisonner d'huile et de vinaigre, servir frais."])

# 5. OEUFS ---------------------------------------------------------------
EV = ['courgette','champignon','épinards','tomate','poivron','aubergine','brocoli','poireau','carotte','petits pois','chou-fleur','haricots verts','oignon','pomme de terre']
for v in EV:
    add('plat rapide', f"Omelette {de(v)}", f"{up(N(v,'en'))} omelette", f"Omelete de {N(v,'pt')}", 4, 15, [('oeuf',220),(v,200),("huile d'olive",10)],
        [f"Faire revenir {N(v,'fr')} émincé dans l'huile.", "Verser les œufs battus, cuire 5 min, plier."])
    if v != 'pomme de terre':
        add('frigo', f"Frittata {de(v)} et pommes de terre", f"{up(N(v,'en'))} and potato frittata", f"Frittata de {N(v,'pt')} e batata", 4, 35,
            [('oeuf',220),('pomme de terre',200),(v,200),('oignon',50),("huile d'olive",15)], ["Dorer pommes de terre en rondelles, oignon et légumes.", "Verser les œufs battus, cuire à couvert 10 min."])
    add('frigo', f"Quiche sans pâte {de(v)}", f"Crustless {N(v,'en')} quiche", f"Quiche sem massa de {N(v,'pt')}", 4, 45,
        [('oeuf',220),('lait',200),('fromage râpé',50),(v,300)], [f"Faire revenir {N(v,'fr')} à la poêle.", "Mélanger œufs, lait et fromage, verser sur les légumes.", "Cuire 30 min à 180 °C."])
for v in EV[:12]:
    add('frigo', f"Quiche sans pâte aux lardons et {N(v,'fr')}", f"Crustless bacon and {N(v,'en')} quiche", f"Quiche sem massa de bacon e {N(v,'pt')}", 4, 45,
        [('oeuf',220),('lait',200),('lardons',100),(v,250)], ["Dorer lardons et légumes.", "Verser l'appareil œufs-lait, cuire 30 min à 180 °C."])

# 6. PÂTES ---------------------------------------------------------------
PA = ['courgette','brocoli','tomate','champignon','épinards','poivron','aubergine','potiron','chou-fleur','poireau','petits pois','haricots verts','carotte','maïs','oignon','patate douce']
PF = [("à l'ail","with garlic","ao alho",[("ail",8),("huile d'olive",25)]),("à la crème","in cream sauce","ao creme",[("crème fraîche",80),("ail",4)]),
      ("au fromage","with cheese","com queijo",[("fromage râpé",50),("huile d'olive",15)]),("au thon","with tuna","com atum",[("thon en boîte",160),("huile d'olive",10)]),
      ("aux lardons","with bacon","com bacon",[("lardons",100)]),("au jambon","with ham","com presunto",[("jambon",100),("huile d'olive",10)])]
for i, v in enumerate(PA):
    for j in range(4):
        f = PF[(i + j) % 6]
        add('plat rapide', f"Pâtes et {N(v,'fr')} {f[0]}", f"Pasta and {N(v,'en')} {f[1]}", f"Macarrão com {N(v,'pt')} {f[2]}", 4, 15 + cook(v),
            [('pâtes',320),(v,400)] + f[3], [f"Cuire les pâtes. Cuire {N(v,'fr')} en morceaux {cook(v)} min.", "Mélanger avec la garniture et un peu d'eau de cuisson."])
        if i < 8:
            add('plat rapide', f"Pâtes sans gluten et {N(v,'fr')} {f[0]}", f"Gluten-free pasta and {N(v,'en')} {f[1]}", f"Macarrão sem glúten com {N(v,'pt')} {f[2]}", 4, 15 + cook(v),
                [('pâtes sans gluten',320),(v,400)] + f[3], [f"Cuire les pâtes sans gluten. Cuire {N(v,'fr')} en morceaux {cook(v)} min.", "Mélanger avec la garniture et un peu d'eau de cuisson."])

# 7. RIZ -----------------------------------------------------------------
RF = [("au curry et au lait de coco","with curry and coconut milk","ao curry e leite de coco",[("curry",4),("lait de coco",150)]),
      ("à la tomate","with tomato","ao tomate",[("tomate",300),("paprika",2)]),
      ("à la sauce soja et à l'œuf","with soy sauce and egg","com molho de soja e ovo",[("sauce soja",20),("oeuf",110)]),
      ("au poulet","with chicken","com frango",[("poulet",300),("curry",2)]),
      ("crémeux","in a creamy sauce","cremoso",[("crème fraîche",80)]),("au thon et au citron","with tuna and lemon","com atum e limão",[("thon en boîte",160),("citron",20)])]
for i, v in enumerate(PA):
    for j in range(4):
        f = RF[(i + 2 * j) % 6]
        add('placard', f"Riz et {N(v,'fr')} {f[0]}", f"Rice and {N(v,'en')} {f[1]}", f"Arroz com {N(v,'pt')} {f[2]}", 4, 20 + cook(v),
            [('riz',240),(v,300),('oignon',80),("huile d'olive",15)] + f[3], [f"Faire revenir l'oignon et {N(v,'fr')} en morceaux.", "Ajouter le riz, la garniture et 2 volumes d'eau.", "Cuire 15 min à couvert."])

# 8. LÉGUMINEUSES --------------------------------------------------------
LG = [('lentilles',200,30),('pois chiches',120,60),('haricots blancs',160,50),('haricots rouges',160,50)]
LV = ['épinards','carotte','courgette','tomate','poivron','potiron','chou','champignon','aubergine','poireau']
LS = [("façon curry coco","curry-coconut style","ao estilo curry e coco",[('curry',5),('lait de coco',150),('oignon',80),('ail',6)]),
      ("à la tomate et aux herbes","in tomato and herbs","ao tomate e ervas",[('tomate',300),('oignon',80),('ail',6),('herbes de Provence',2)]),
      ("façon paprika-cumin","paprika-cumin style","ao estilo páprica e cominho",[('paprika',3),('cumin',2),('oignon',80),('ail',6),('tomate',200)])]
for i, (l, q, t) in enumerate(LG):
    for j, v in enumerate(LV):
        for s in (LS[(i + j) % 3], LS[(i + j + 1) % 3]):
            soak = "Faire tremper la veille. " if l != 'lentilles' else ""
            add('placard', f"{up(N(l,'fr'))} et {N(v,'fr')}, {s[0]}", f"{up(N(l,'en'))} and {N(v,'en')}, {s[1]}", f"{up(N(l,'pt'))} e {N(v,'pt')}, {s[2]}", 4, t + 15,
                [(l, q), (v, 300), ("huile d'olive", 15)] + s[3], [soak + f"Cuire {N(l,'fr')} {t} min.", f"Faire revenir {N(v,'fr')} avec la garniture, mijoter 15 min.", "Mélanger et rectifier l'assaisonnement."])

# 9. FRUITS : gâteaux, clafoutis, crumbles, compotes -----------------------
FR = {'pomme':'à la pomme','poire':'à la poire','banane':'à la banane','prune':'aux prunes','abricot':"à l'abricot",'pêche':'à la pêche','orange':"à l'orange",
      'fraise':'aux fraises','framboise':'aux framboises','raisin':'au raisin','figue':'aux figues','mangue':'à la mangue','ananas':"à l'ananas",'kiwi':'au kiwi'}
for f, ph in FR.items():
    e, p = up(N(f,'en')), N(f,'pt')
    add('gâteau', f"Gâteau {ph}", f"{e} cake", f"Bolo de {p}", 8, 55, [('yaourt nature',125),('farine de blé',250),('sucre',120),('oeuf',165),('huile de tournesol',100),('levure chimique',10),(f,300)],
        ["Mélanger yaourt, sucre, œufs et huile, puis farine et levure.", "Ajouter le fruit en morceaux, cuire 40 min à 180 °C."])
    add('gâteau', f"Gâteau {ph} sans gluten ni lactose, sans sucre ajouté", f"{e} cake, gluten-free, dairy-free, no added sugar", f"Bolo de {p} sem glúten, sem lactose e sem açúcar", 8, 55,
        [('farine de riz',150),('oeuf',165),('huile de tournesol',60),('levure chimique',8),(f,400),('cannelle',2)], ["Écraser ou râper le fruit, mélanger aux œufs, huile et farine de riz.", "Ajouter levure et cannelle, cuire 40 min à 180 °C."])
    add('gâteau', f"Muffins {ph}", f"{e} muffins", f"Muffins de {p}", 8, 40, [('farine de blé',200),('oeuf',110),('huile de tournesol',60),('sucre',80),('levure chimique',8),(f,250)],
        ["Mélanger les ingrédients secs puis les humides.", "Ajouter le fruit, remplir les moules, cuire 22 min à 180 °C."])
    add('dessert', f"Clafoutis {ph}", f"{e} clafoutis", f"Clafouti de {p}", 4, 50, [(f,500),('oeuf',165),('lait',250),('farine de blé',80),('sucre',50)],
        ["Disposer le fruit dans un plat beurré.", "Verser la pâte œufs-lait-farine-sucre, cuire 35 min à 180 °C."])
    add('dessert', f"Crumble {ph}", f"{e} crumble", f"Crumble de {p}", 4, 45, [(f,600),("flocons d'avoine",80),('beurre',40),('sucre',30),('cannelle',2)],
        ["Disposer le fruit en morceaux.", "Émietter flocons, beurre, sucre et cannelle dessus, cuire 30 min à 180 °C."])
    add('fruits', f"Compote {de(f)} sans sucre", f"No-sugar {N(f,'en')} compote", f"Compota de {p} sem açúcar", 4, 25, [(f,800),('cannelle',1)],
        ["Couper le fruit, cuire à feu doux 20 min avec un peu d'eau.", "Écraser à la fourchette."])
    add('petit-déjeuner', f"Porridge {ph}", f"{e} porridge", f"Mingau de {p}", 4, 15, [("flocons d'avoine",120),('lait',500),(f,200),('cannelle',2)],
        ["Chauffer flocons et lait 8 min en remuant.", "Ajouter le fruit en morceaux et la cannelle."])
    add('petit-déjeuner', f"Porridge {ph} sans lactose", f"Dairy-free {N(f,'en')} porridge", f"Mingau de {p} sem lactose", 4, 15, [("flocons d'avoine",120),('lait de riz',500),(f,200),('cannelle',2)],
        ["Chauffer flocons et lait de riz 8 min en remuant.", "Ajouter le fruit et la cannelle."])
    add('petit-déjeuner', f"Pancakes {ph}", f"{e} pancakes", f"Panquecas de {p}", 4, 20, [('banane',150),('oeuf',110),("flocons d'avoine",100),(f,150),('huile de tournesol',10)],
        ["Écraser banane et fruit, mélanger aux œufs et aux flocons.", "Cuire de petits pancakes à la poêle huilée."])
for v in ['courgette','carotte','potiron','betterave','patate douce']:
    add('gâteau', f"Cake {de(v)}", f"{up(N(v,'en'))} loaf cake", f"Bolo de {N(v,'pt')}", 8, 55, [(v,300),('farine de blé',200),('oeuf',110),('huile de tournesol',60),('sucre',80),('levure chimique',10)],
        ["Râper le légume, mélanger aux autres ingrédients.", "Cuire 40 min à 180 °C."])
    add('gâteau', f"Muffins {de(v)} sans gluten, sans lactose", f"Gluten-free dairy-free {N(v,'en')} muffins", f"Muffins de {N(v,'pt')} sem glúten e sem lactose", 6, 40,
        [(v,250),('farine de riz',150),('oeuf',110),('huile de tournesol',50),('levure chimique',8),('cannelle',2)], ["Râper le légume, mélanger aux autres ingrédients.", "Cuire 25 min à 180 °C."])

# 10. SMOOTHIES ----------------------------------------------------------
FL = list(FR)
LQ = [(" au lait"," with milk"," com leite",('lait',200)),(" au lait de riz"," with rice drink"," com bebida de arroz",('lait de riz',200)),(" au yaourt"," with yogurt"," com iogurte",('yaourt nature',250))]
for k, (a, b) in enumerate(itertools.combinations(FL, 2)):
    if k % 4 == 3: continue
    q = LQ[k % 3]
    add('petit-déjeuner', f"Smoothie {N(a,'fr')}-{N(b,'fr')}{q[0]}", f"{up(N(a,'en'))}-{N(b,'en')} smoothie{q[1]}", f"Vitamina de {N(a,'pt')} e {N(b,'pt')}{q[2]}", 2, 5, [(a,200),(b,200),q[3]], ["Éplucher et couper les fruits.", "Mixer avec le liquide jusqu'à texture lisse."])

# 11. PLATS PROTÉINÉS ------------------------------------------------------
PR = [('poulet',400,'Poulet','Chicken','Frango'),('boeuf haché',400,'Bœuf haché','Ground beef','Carne moída'),('saucisse',300,'Saucisses','Sausages','Salsichas'),('saumon',300,'Saumon','Salmon','Salmão'),
      ('thon en boîte',160,'Thon','Tuna','Atum'),('sardines en boîte',200,'Sardines','Sardines','Sardinha'),('tofu',300,'Tofu','Tofu','Tofu'),('jambon',150,'Jambon','Ham','Presunto'),('lardons',120,'Lardons','Bacon','Bacon')]
PV2 = ['courgette','poivron','champignon','brocoli','carotte','tomate','haricots verts','épinards']
FE = [('riz',200,'Cuire le riz.'),('pomme de terre',500,'Cuire les pommes de terre en dés.'),('pâtes',240,'Cuire les pâtes.')]
for i, (p, q, pf, pe, pp) in enumerate(PR):
    for j, v in enumerate(PV2):
        fe = FE[(i + j) % 3]
        add('plat rapide', f"{pf}, {N(v,'fr')} et {N(fe[0],'fr')}", f"{pe}, {N(v,'en')} and {N(fe[0],'en')}", f"{pp}, {N(v,'pt')} e {N(fe[0],'pt')}", 4, 30,
            [(p,q),(v,300),fe[:2],("huile d'olive",15),('herbes de Provence',1)], [fe[2], f"Dorer {N(p,'fr')} avec {N(v,'fr')} à l'huile 10 min.", "Servir avec le féculent, relever d'herbes."])

# 12. TARTINES ET PIZZAS SUR PAIN ----------------------------------------
TP = [("tomate et mozzarella","tomato and mozzarella","tomate e mussarela",[('tomate',200),('mozzarella',120)]),("thon et tomate","tuna and tomato","atum e tomate",[('thon en boîte',160),('tomate',200)]),
      ("jambon et fromage","ham and cheese","presunto e queijo",[('jambon',100),('fromage râpé',80)]),("champignons et fromage","mushroom and cheese","cogumelo e queijo",[('champignon',200),('fromage râpé',80)]),
      ("sardines et citron","sardines and lemon","sardinha e limão",[('sardines en boîte',200),('citron',20)]),("œuf et épinards","egg and spinach","ovo e espinafre",[('oeuf',110),('épinards',150)]),
      ("poivron et mozzarella","pepper and mozzarella","pimentão e mussarela",[('poivron',200),('mozzarella',120)]),("courgette et fromage","zucchini and cheese","abobrinha e queijo",[('courgette',200),('fromage râpé',80)]),
      ("aubergine et mozzarella","eggplant and mozzarella","berinjela e mussarela",[('aubergine',200),('mozzarella',120)]),("poulet et oignon","chicken and onion","frango e cebola",[('poulet',200),('oignon',80)])]
for t in TP:
    add('plat rapide', f"Tartines gratinées {t[0]}", f"Baked toasts with {t[1]}", f"Torradas gratinadas de {t[2]}", 4, 20, [('pain',200)] + t[3], ["Garnir le pain rassis tranché.", "Gratiner 10 min à 200 °C."])
    add('plat rapide', f"Pizza sur pain de la veille {t[0]}", f"Stale-bread pizza with {t[1]}", f"Pizza de pão com {t[2]}", 4, 25, [('pain',200),('concentré de tomate',30)] + t[3] + [('herbes de Provence',1)],
        ["Tartiner le pain de concentré de tomate.", "Garnir, cuire 12 min à 200 °C."])

keep = [r for r in json.load(open('recipes.json')) if not r.get('gen')]
seen = {r['n']['fr'].lower() for r in keep}; _o = []
for r in OUT:
    if r['n']['fr'].lower() in seen: DROPPED.append((r['id'], 'nom déjà pris', 0)); continue
    seen.add(r['n']['fr'].lower()); _o.append(r)
OUT[:] = _o
json.dump(keep + OUT, open('recipes.json', 'w'), ensure_ascii=False)
import collections
print(len(OUT), 'générées,', len(DROPPED), 'écartées (kcal/prix) ; total', len(keep) + len(OUT))
print(dict(collections.Counter(r['cat'] for r in OUT)))
if DROPPED: print('écartées:', DROPPED[:8])
