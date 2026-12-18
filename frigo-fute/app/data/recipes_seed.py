import json
from engine import ING, BY_FR, tags, nutrition, labels
def I(fr): return BY_FR[fr]
R = [
 ("omelette-legumes","frigo",{'fr':"Omelette aux restes de légumes",'en':"Leftover vegetable omelette",'pt':"Omelete de sobras de legumes"},4,
  [("oeuf",240),("courgette",150),("oignon",60),("huile d'olive",10),("herbes de Provence",1)],10,["Faire revenir l'oignon et la courgette émincés dans l'huile.","Battre les œufs, verser, cuire 5 min à feu doux."]),
 ("riz-saute-legumes","placard",{'fr':"Riz sauté aux légumes",'en':"Vegetable fried rice",'pt':"Arroz salteado com legumes"},4,
  [("riz",240),("carotte",150),("petits pois",100),("oignon",80),("huile de tournesol",15),("curry",2)],25,["Cuire le riz.","Faire revenir légumes et curry, mélanger au riz."]),
 ("soupe-fond-de-frigo","soupe",{'fr':"Soupe de fond de frigo",'en':"Clear-the-fridge soup",'pt':"Sopa de legumes"},4,
  [("pomme de terre",400),("carotte",200),("poireau",150),("oignon",80),("huile d'olive",10),("persil",5)],35,["Couper les légumes, les couvrir d'eau.","Cuire 25 min, mixer, parsemer de persil."]),
 ("gratin-pates","frigo",{'fr':"Gratin de pâtes de la veille",'en':"Leftover pasta bake",'pt':"Gratinado de massa"},4,
  [("pâtes",280),("fromage râpé",80),("lait",200),("oeuf",110)],30,["Mélanger pâtes cuites, lait, œufs.","Couvrir de fromage, gratiner 20 min à 200 °C."]),
 ("pates-gf-tomate","plat rapide",{'fr':"Pâtes sans gluten tomate-ail",'en':"Gluten-free tomato garlic pasta",'pt':"Macarrão sem glúten ao tomate"},4,
  [("pâtes sans gluten",280),("tomate",400),("ail",8),("huile d'olive",15),("basilic",5)],20,["Cuire les pâtes.","Faire compoter tomates et ail, mélanger, ajouter le basilic."]),
 ("galettes-patate","frigo",{'fr':"Galettes de pommes de terre",'en':"Potato patties",'pt':"Bolinhos de batata"},4,
  [("pomme de terre",500),("oeuf",55),("farine de riz",30),("oignon",50),("huile de tournesol",20)],25,["Râper les pommes de terre, presser.","Mélanger avec œuf, farine, oignon. Dorer à la poêle."]),
 ("gateau-banane","gâteau",{'fr':"Gâteau aux bananes trop mûres (sans gluten, sans lactose, sans sucre ajouté)",'en':"Overripe banana cake (gluten-free, dairy-free, no added sugar)",'pt':"Bolo de banana madura sem glúten e sem lactose"},6,
  [("banane",300),("oeuf",165),("farine de riz",120),("huile de tournesol",40),("levure chimique",8),("cannelle",2)],45,["Écraser les bananes, mélanger aux autres ingrédients.","Cuire 35 min à 180 °C."]),
 ("compote-pomme-poire","dessert",{'fr':"Compote pomme-poire sans sucre",'en':"No-sugar apple pear compote",'pt':"Compota de maçã e pera sem açúcar"},4,
  [("pomme",500),("poire",300),("cannelle",2)],30,["Couper les fruits, cuire 20 min avec un peu d'eau.","Écraser, parfumer à la cannelle."]),
 ("crepes-sarrasin","plat rapide",{'fr':"Crêpes de sarrasin sans lactose",'en':"Dairy-free buckwheat crêpes",'pt':"Crepes de trigo-sarraceno sem lactose"},4,
  [("farine de sarrasin",150),("oeuf",110),("lait de riz",300),("huile de tournesol",10)],20,["Mélanger farine, œufs, lait de riz.","Cuire de fines crêpes à la poêle."]),
 ("salade-pois-chiches","placard",{'fr':"Salade de pois chiches",'en':"Chickpea salad",'pt':"Salada de grão-de-bico"},4,
  [("pois chiches",120),("concombre",200),("tomate",200),("oignon",40),("huile d'olive",20),("citron",30),("persil",5)],20,["Cuire les pois chiches (trempés la veille).","Mélanger aux légumes, huile et citron."]),
 ("quiche-sans-pate","frigo",{'fr':"Quiche sans pâte aux épinards",'en':"Crustless spinach quiche",'pt':"Quiche sem massa de espinafre"},4,
  [("oeuf",220),("épinards",300),("lait",200),("fromage râpé",60),("oignon",50)],40,["Faire tomber les épinards et l'oignon.","Verser l'appareil œufs-lait-fromage, cuire 30 min à 180 °C."]),
 ("tartines-gratinees","plat rapide",{'fr':"Tartines de pain rassis gratinées",'en':"Baked stale-bread toasts",'pt':"Torradas gratinadas"},4,
  [("pain",160),("mozzarella",120),("tomate",200),("basilic",4)],15,["Garnir le pain de tomate et mozzarella.","Gratiner 10 min."]),
 ("curry-lentilles","placard",{'fr':"Curry de lentilles au lait de coco",'en':"Coconut lentil curry",'pt':"Curry de lentilhas com leite de coco"},4,
  [("lentilles",200),("oignon",100),("carotte",150),("lait de coco",200),("curry",6),("ail",6),("huile de tournesol",10)],40,["Faire revenir oignon, ail, carotte, curry.","Ajouter lentilles, lait de coco, eau; cuire 25 min."]),
 ("riz-au-lait","dessert",{'fr':"Riz au lait sans sucre ajouté",'en':"No-added-sugar rice pudding",'pt':"Arroz-doce sem açúcar adicionado"},4,
  [("riz",120),("lait",600),("cannelle",1),("raisins secs",30)],40,["Cuire le riz dans le lait à feu doux 30 min.","Ajouter raisins secs et cannelle."]),
]
out = []
for rid, cat, names, serv, ing, minutes, steps in R:
    r = dict(id=rid, cat=cat, n=names, serv=serv, ing=[(I(a), g) for a, g in ing], min=minutes, s={'fr': steps})
    r['tags'] = tags([i for i, _ in r['ing']]); r['par_portion'] = nutrition(r); r['labels'] = labels(r['par_portion'])
    out.append(r)
json.dump(out, open('recipes.json', 'w'), ensure_ascii=False, indent=1)
for r in out: print(f"{r['id']:22} {r['par_portion']}  {r['labels']}  GF={r['tags']['sans_gluten']} LF={r['tags']['sans_lactose']}")
