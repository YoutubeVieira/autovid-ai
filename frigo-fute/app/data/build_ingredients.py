# Base d'ingrédients Frigo Futé. Drapeaux : G gluten, L lactose/lait, E oeuf, N fruits à coque, P arachide,
# S soja, F poisson, C crustacé, M moutarde, K céleri, W sésame, U sucre ajouté, T sel (salé en soi).
# Prix = ordre de grandeur INDICATIF en euros (à vérifier), pour 1 kg, 1 L ou 1 pièce (u).
import json
RAW = """
tomate|tomato|tomate|legumes||3.5|kg
oignon|onion|cebola|legumes||1.8|kg
ail|garlic|alho|legumes||9|kg
carotte|carrot|cenoura|legumes||1.5|kg
pomme de terre|potato|batata|legumes||1.6|kg
patate douce|sweet potato|batata-doce|legumes||3.2|kg
courgette|zucchini|abobrinha|legumes||2.8|kg
aubergine|eggplant|berinjela|legumes||3.2|kg
poivron|bell pepper|pimentão|legumes||4|kg
champignon|mushroom|cogumelo|legumes||5|kg
épinards|spinach|espinafre|legumes||4.5|kg
poireau|leek|alho-poró|legumes||3|kg
chou|cabbage|repolho|legumes||1.8|kg
chou-fleur|cauliflower|couve-flor|legumes||2.8|kg
brocoli|broccoli|brócolis|legumes||3.5|kg
potiron|pumpkin|abóbora|legumes||1.8|kg
concombre|cucumber|pepino|legumes||2|kg
salade|lettuce|alface|legumes||1.2|u
haricots verts|green beans|vagem|legumes||4|kg
petits pois|peas|ervilha|legumes||3|kg
betterave|beetroot|beterraba|legumes||2.5|kg
navet|turnip|nabo|legumes||2.2|kg
céleri-rave|celeriac|aipo-rábano|legumes|K|2.5|kg
fenouil|fennel|funcho|legumes||3|kg
maïs|corn|milho|legumes||3|kg
radis|radish|rabanete|legumes||3|kg
pomme|apple|maçã|fruits||2.5|kg
poire|pear|pera|fruits||2.8|kg
banane|banana|banana|fruits||1.9|kg
orange|orange|laranja|fruits||2.2|kg
citron|lemon|limão|fruits||3|kg
fraise|strawberry|morango|fruits||8|kg
raisin|grapes|uva|fruits||4|kg
pêche|peach|pêssego|fruits||4|kg
abricot|apricot|damasco|fruits||5|kg
prune|plum|ameixa|fruits||4|kg
kiwi|kiwi|kiwi|fruits||4|kg
ananas|pineapple|abacaxi|fruits||2|u
mangue|mango|manga|fruits||2|u
framboise|raspberry|framboesa|fruits||14|kg
figue|fig|figo|fruits||7|kg
riz|rice|arroz|placard||2.2|kg
riz complet|brown rice|arroz integral|placard||2.8|kg
pâtes|pasta|macarrão|placard|G|1.5|kg
pâtes sans gluten|gluten-free pasta|macarrão sem glúten|placard||4.5|kg
semoule|semolina|sêmola|placard|G|1.8|kg
pain|bread|pão|placard|G|3.5|kg
pain sans gluten|gluten-free bread|pão sem glúten|placard||9|kg
farine de blé|wheat flour|farinha de trigo|placard|G|1.2|kg
farine de riz|rice flour|farinha de arroz|placard||3.5|kg
farine de sarrasin|buckwheat flour|farinha de trigo-sarraceno|placard||4.5|kg
farine de pois chiche|chickpea flour|farinha de grão-de-bico|placard||4.5|kg
maïzena|cornstarch|amido de milho|placard||3|kg
polenta|polenta|polenta|placard||2.5|kg
lentilles|lentils|lentilhas|placard||3|kg
pois chiches|chickpeas|grão-de-bico|placard||2.8|kg
haricots rouges|kidney beans|feijão vermelho|placard||3|kg
haricots blancs|white beans|feijão branco|placard||3|kg
flocons d'avoine|rolled oats|aveia em flocos|placard|G|2.5|kg
quinoa|quinoa|quinoa|placard||7|kg
chapelure|breadcrumbs|farinha de rosca|placard|G|3.5|kg
biscottes|rusks|torradas|placard|G|4|kg
tapioca|tapioca|tapioca|placard||5|kg
oeuf|egg|ovo|frigo|E|0.35|u
lait|milk|leite|frigo|L|1.1|L
yaourt nature|plain yogurt|iogurte natural|frigo|L|0.4|u
fromage blanc|fromage blanc|queijo fresco|frigo|L|2.8|kg
fromage râpé|grated cheese|queijo ralado|frigo|LT|9|kg
mozzarella|mozzarella|mussarela|frigo|LT|8|kg
beurre|butter|manteiga|frigo|L|9|kg
crème fraîche|crème fraîche|creme de leite fresco|frigo|L|5|kg
jambon|ham|presunto|frigo|T|12|kg
lardons|bacon bits|bacon em cubos|frigo|T|10|kg
saucisse|sausage|salsicha|frigo|T|9|kg
poulet|chicken|frango|frigo||8|kg
boeuf haché|ground beef|carne moída|frigo||12|kg
saumon|salmon|salmão|frigo|F|20|kg
thon en boîte|canned tuna|atum em lata|placard|FT|9|kg
sardines en boîte|canned sardines|sardinha em lata|placard|FT|10|kg
tofu|tofu|tofu|frigo|S|8|kg
lait d'avoine|oat drink|bebida de aveia|placard|G|1.4|L
lait de coco|coconut milk|leite de coco|placard||3.5|L
lait de riz|rice drink|bebida de arroz|placard||1.6|L
huile d'olive|olive oil|azeite|placard||9|L
huile de tournesol|sunflower oil|óleo de girassol|placard||2.8|L
amandes|almonds|amêndoas|placard|N|14|kg
noix|walnuts|nozes|placard|N|13|kg
noisettes|hazelnuts|avelãs|placard|N|14|kg
cacahuètes|peanuts|amendoim|placard|P|6|kg
raisins secs|raisins|uvas-passas|placard||6|kg
graines de sésame|sesame seeds|sementes de gergelim|placard|W|9|kg
graines de courge|pumpkin seeds|sementes de abóbora|placard||12|kg
graines de tournesol|sunflower seeds|sementes de girassol|placard||6|kg
sel|salt|sal|placard|T|0.8|kg
sucre|sugar|açúcar|placard|U|1.2|kg
miel|honey|mel|placard|U|10|kg
moutarde|mustard|mostarda|placard|MT|5|kg
vinaigre|vinegar|vinagre|placard||2|L
sauce soja|soy sauce|molho de soja|placard|SGT|6|L
concentré de tomate|tomato paste|extrato de tomate|placard|T|4.5|kg
bouillon cube|stock cube|caldo em cubo|placard|TK|10|kg
levure chimique|baking powder|fermento em pó|placard||8|kg
cannelle|cinnamon|canela|placard||30|kg
curry|curry powder|curry|placard||25|kg
paprika|paprika|páprica|placard||25|kg
herbes de Provence|herbes de Provence|ervas de Provença|placard||30|kg
persil|parsley|salsa|legumes||20|kg
basilic|basil|manjericão|legumes||25|kg
ciboulette|chives|cebolinha|legumes||25|kg
gingembre|ginger|gengibre|legumes||8|kg
cumin|cumin|cominho|placard||30|kg
poivre|pepper|pimenta-do-reino|placard||40|kg
vanille|vanilla|baunilha|placard|U|400|kg
chocolat noir|dark chocolate|chocolate amargo|placard|U|9|kg
cacao en poudre|cocoa powder|cacau em pó|placard||12|kg
confiture|jam|geleia|placard|U|5|kg
olives|olives|azeitonas|placard|T|9|kg
câpres|capers|alcaparras|placard|T|18|kg
"""
ING = {}
for line in RAW.strip().splitlines():
    fr, en, pt, cat, flags, price, unit = line.split('|')
    iid = (fr.lower().replace("'", '').replace(' ', '_').replace('é','e').replace('è','e').replace('ê','e').replace('â','a').replace('î','i').replace('ç','c').replace('ï','i').replace('ô','o').replace('œ','oe').replace('-','_'))
    ING[iid] = dict(id=iid, fr=fr, en=en, pt=pt, cat=cat, flags=flags, price=float(price), unit=unit)
json.dump(ING, open('ingredients.json', 'w'), ensure_ascii=False, indent=1)

ALLERGEN_NAMES = dict(G='gluten', L='lait (lactose)', E='œuf', N='fruits à coque', P='arachide', S='soja', F='poisson', C='crustacés', M='moutarde', K='céleri', W='sésame')

def tags(ingredient_ids):
    """Étiquettes calculées à partir des ingrédients (jamais saisies à la main)."""
    flags = set()
    for i in ingredient_ids:
        flags |= set(ING[i]['flags'])
    return dict(
        sans_gluten='G' not in flags, sans_lactose='L' not in flags, sans_oeuf='E' not in flags,
        sans_fruits_a_coque='N' not in flags and 'P' not in flags,
        sans_sucre_ajoute='U' not in flags, sans_sel_ajoute='T' not in flags,
        vegetarien=not (set(ingredient_ids) & {'jambon','lardons','saucisse','poulet','boeuf_hache','saumon','thon_en_boite','sardines_en_boite'}),
        allergenes=[ALLERGEN_NAMES[f] for f in sorted(flags) if f in ALLERGEN_NAMES])
if __name__ == '__main__':
    print(len(ING), 'ingrédients')
    print(tags(['oeuf','tomate','oignon','huile_dolive']))
    print(tags(['pates','fromage_rape']))
