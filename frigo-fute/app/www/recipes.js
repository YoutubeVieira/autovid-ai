// k = clé d'ingrédient ; w = mots reconnus dans le nom d'un aliment (toutes langues, sans accents).
const ING={
egg:{w:['oeuf','egg','ovo'],fr:'œufs',en:'eggs',pt:'ovos'},tomato:{w:['tomate','tomato'],fr:'tomates',en:'tomatoes',pt:'tomates'},
onion:{w:['oignon','onion','cebola'],fr:'oignon',en:'onion',pt:'cebola'},rice:{w:['riz','rice','arroz'],fr:'riz',en:'rice',pt:'arroz'},
pasta:{w:['pate','pasta','macarr','spaghetti','massa'],fr:'pâtes',en:'pasta',pt:'massa'},cheese:{w:['fromage','cheese','queijo','cheddar','gruy'],fr:'fromage',en:'cheese',pt:'queijo'},
potato:{w:['pomme de terre','potato','batata'],fr:'pommes de terre',en:'potatoes',pt:'batatas'},milk:{w:['lait','milk','leite'],fr:'lait',en:'milk',pt:'leite'},
spinach:{w:['epinard','spinach','espinafre'],fr:'épinards',en:'spinach',pt:'espinafre'},bread:{w:['pain','bread','pao'],fr:'pain',en:'bread',pt:'pão'},
yogurt:{w:['yaourt','yogurt','iogurte'],fr:'yaourt',en:'yogurt',pt:'iogurte'},carrot:{w:['carotte','carrot','cenoura'],fr:'carottes',en:'carrots',pt:'cenouras'},
chicken:{w:['poulet','chicken','frango'],fr:'poulet',en:'chicken',pt:'frango'},flour:{w:['farine','flour','farinha'],fr:'farine',en:'flour',pt:'farinha'}};
const RECIPES=[
{id:'omelette',n:{fr:'Omelette au fromage',en:'Cheese omelette',pt:'Omelete de queijo'},ing:['egg','cheese'],serv:2,prep:5,cook:5,
 s:{fr:['Battre les œufs.','Cuire à la poêle.','Ajouter le fromage et plier.'],en:['Beat the eggs.','Cook in a pan.','Add cheese and fold.'],pt:['Bata os ovos.','Cozinhe na frigideira.','Adicione o queijo e dobre.']}},
{id:'tomrice',n:{fr:'Riz à la tomate',en:'Tomato rice',pt:'Arroz com tomate'},ing:['rice','tomato','onion'],serv:3,prep:10,cook:20,
 s:{fr:['Faire revenir l’oignon.','Ajouter les tomates puis le riz.','Couvrir d’eau et cuire 15 min.'],en:['Soften the onion.','Add tomatoes then rice.','Cover with water, cook 15 min.'],pt:['Refogue a cebola.','Adicione tomates e o arroz.','Cubra com água e cozinhe 15 min.']}},
{id:'shak',n:{fr:'Œufs à la tomate',en:'Eggs in tomato',pt:'Ovos com tomate'},ing:['egg','tomato','onion'],serv:2,prep:10,cook:15,
 s:{fr:['Cuire oignon et tomates.','Casser les œufs dessus.','Couvrir jusqu’à cuisson.'],en:['Cook onion and tomatoes.','Crack eggs on top.','Cover until set.'],pt:['Cozinhe cebola e tomates.','Quebre os ovos por cima.','Tampe até firmar.']}},
{id:'pastach',n:{fr:'Pâtes au fromage',en:'Cheesy pasta',pt:'Massa ao queijo'},ing:['pasta','cheese'],serv:2,prep:5,cook:12,
 s:{fr:['Cuire les pâtes.','Égoutter, ajouter le fromage.','Mélanger.'],en:['Boil pasta.','Drain, stir in cheese.','Mix.'],pt:['Cozinhe a massa.','Escorra e misture o queijo.','Mexa.']}},
{id:'gratin',n:{fr:'Gratin de pommes de terre',en:'Potato gratin',pt:'Gratinado de batata'},ing:['potato','milk','cheese'],serv:4,prep:15,cook:45,
 s:{fr:['Trancher les pommes de terre.','Couvrir de lait et de fromage.','Cuire 45 min à 180 °C.'],en:['Slice potatoes.','Cover with milk and cheese.','Bake 45 min at 180 °C.'],pt:['Fatie as batatas.','Cubra com leite e queijo.','Asse 45 min a 180 °C.']}},
{id:'spomel',n:{fr:'Omelette aux épinards',en:'Spinach omelette',pt:'Omelete de espinafre'},ing:['egg','spinach'],serv:2,prep:5,cook:8,
 s:{fr:['Faire tomber les épinards.','Ajouter les œufs battus.','Cuire des deux côtés.'],en:['Wilt the spinach.','Add beaten eggs.','Cook both sides.'],pt:['Murche o espinafre.','Adicione os ovos batidos.','Doure dos dois lados.']}},
{id:'tartine',n:{fr:'Tartine gratinée',en:'Cheese toast',pt:'Torrada de queijo'},ing:['bread','cheese'],serv:1,prep:2,cook:5,
 s:{fr:['Poser le fromage sur le pain.','Gratiner 5 min.'],en:['Top bread with cheese.','Grill 5 min.'],pt:['Cubra o pão com queijo.','Grelhe 5 min.']}},
{id:'pouletriz',n:{fr:'Poulet aux carottes et riz',en:'Chicken, carrots and rice',pt:'Frango com cenoura e arroz'},ing:['chicken','carrot','rice'],serv:4,prep:15,cook:30,
 s:{fr:['Dorer le poulet.','Ajouter carottes et riz.','Couvrir d’eau, cuire 20 min.'],en:['Brown the chicken.','Add carrots and rice.','Cover with water, cook 20 min.'],pt:['Doure o frango.','Adicione cenouras e arroz.','Cubra com água, cozinhe 20 min.']}}];
