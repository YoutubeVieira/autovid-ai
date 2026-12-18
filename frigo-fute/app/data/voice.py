"""Réécrit les étapes en français parlé : phrases courtes, gestes précis, repères sensoriels, pas de formules toutes faites."""
import random, re
from engine import ING
FEM = {'tomate','carotte','courgette','aubergine','pomme de terre','patate douce','salade','betterave','banane','orange','poire','pomme','prune','pêche','fraise','framboise','figue','mangue','mozzarella','crème fraîche','farine de blé','farine de riz','farine de sarrasin','farine de pois chiche','maïzena','polenta','semoule','saucisse','sauce soja','moutarde','vanille','cannelle','levure chimique','huile d\'olive','huile de tournesol','confiture','poire','chapelure','tapioca','sardines en boîte','concentré de tomate','herbes de Provence','ciboulette','poudre'}
PLU = {'épinards','haricots verts','petits pois','pâtes','pâtes sans gluten','lentilles','pois chiches','haricots rouges','haricots blancs',"flocons d'avoine",'lardons','amandes','noix','noisettes','cacahuètes','raisins secs','olives','câpres','herbes de Provence','biscottes','sardines en boîte','graines de sésame','graines de courge','graines de tournesol'}
COUNT = {'tomate','carotte','courgette','aubergine','pomme de terre','patate douce','betterave','banane','poire','pomme','prune','pêche','fraise','framboise','figue','abricot','orange','kiwi','champignon','poivron','navet','radis','oeuf','saucisse','oignon','raisin'}
IRR = {'pomme de terre':'pommes de terre','patate douce':'patates douces','oeuf':'œufs','chou-fleur':'choux-fleurs','chou':'choux','radis':'radis'}
VOW = set('aeiouyéèêàâîïôûœh')
def fr(i): return ING[i]['fr']
def pl(n): return IRR.get(n) or (n if n.endswith(('s','x')) else n + 's')
def le(i):
    n = fr(i)
    if n in PLU: return 'les ' + n
    if n in COUNT: return 'les ' + pl(n)
    if n[0] in VOW and not n.startswith('haricot'): return "l'" + n
    return ('la ' if n in FEM else 'le ') + n
def du(i):
    n = fr(i)
    if n in PLU: return 'des ' + n
    if n[0] in VOW and not n.startswith('haricot'): return "de l'" + n
    return ('de la ' if n in FEM else 'du ') + n
def liste(xs): xs = list(xs); return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' et ' + xs[-1]
HARD = {'carotte','potiron','patate douce','navet','céleri-rave','betterave','chou','chou-fleur','poireau','pomme de terre','fenouil'}
def minutes(i): return 25 if fr(i) in HARD else 12
def has(r, name): return any(fr(i) == name for i, _ in r['ing'])
def ids(r): return [fr(i) for i, _ in r['ing']]
def first(r): return r['ing'][0][0]
BASES = {'riz','pâtes','semoule','quinoa','lentilles','pois chiches','haricots blancs','haricots rouges','pomme de terre'}
PROTS = {'poulet','boeuf haché','saucisse','saumon','thon en boîte','sardines en boîte','tofu','jambon','lardons'}
TIPS = {'soupe': ["Elle se garde trois jours au frigo et se congèle très bien.", "Un reste de riz ou de pâtes dans le frigo ? Jetez-le dedans, la soupe sera plus nourrissante.", "Les légumes un peu mous ne gênent pas ici, c'est même le bon moment de les utiliser.", ""],
        'gratin': ["Les restes de légumes cuits font très bien l'affaire : gagnez 10 minutes.", "Passez 2 minutes sous le gril à la fin si vous aimez croustillant.", "", ""],
        'poelee': ["Un légume un peu mou se poêle très bien, au contraire d'un légume cru.", "Ça réchauffe bien le lendemain, avec un œuf dessus.", "", ""],
        'salade': ["Mieux vaut l'assaisonner au dernier moment.", "", "", ""], 'plat': ["", "", "", ""]}
def steps(r):
    rng = random.Random(r['id']); c = lambda *x: rng.choice(x); n = r['n']['fr']; I = ids(r); f = I[0]
    tip = lambda fam: (c(*TIPS.get(fam, ['']))) or None
    out = []
    if n.startswith('Soupe'):
        m = first(r); veg = [i for i, _ in r['ing'] if fr(i) in ('pomme de terre',)]; t = minutes(m)
        out += [c(f"Pelez et coupez en gros morceaux {le(m)}{', les pommes de terre' if veg else ''} et l'oignon. Pas besoin que ce soit joli, tout sera mixé.",
                  f"Épluchez {le(m)}{' et les pommes de terre' if veg else ''}, émincez l'oignon. Gardez des morceaux de taille à peu près égale pour qu'ils cuisent en même temps.",
                  f"Coupez {le(m)}{', les pommes de terre' if veg else ''} et l'oignon en dés. Les chutes et les bouts fatigués vont aussi dans la marmite."),
                f"Faites chauffer l'huile dans une grande casserole et laissez blondir l'oignon 3 minutes. Ajoutez le reste, couvrez d'eau à hauteur et laissez frémir {t + 5} minutes, jusqu'à ce que la pointe d'un couteau entre sans résistance."]
        if has(r, 'crème fraîche'): out.append("Mixez, puis versez la crème et remuez sans faire bouillir.")
        elif has(r, 'lait de coco'): out.append("Mixez avec le lait de coco jusqu'à ce que ce soit bien lisse.")
        elif has(r, 'curry'): out.append("Mixez, ajoutez le curry et laissez frémir 5 minutes de plus pour qu'il se fonde dans la soupe.")
        elif has(r, 'cumin'): out.append("Mixez et relevez d'une bonne pincée de cumin.")
        elif has(r, 'yaourt nature'): out.append("Mixez, puis servez avec une cuillerée de yaourt au centre de chaque bol.")
        elif has(r, 'persil'): out.append("Mixez, puis parsemez de persil et de ciboulette ciselés.")
        else: out.append("Mixez, goûtez, et allongez avec un peu d'eau si c'est trop épais.")
        out.append(tip('soupe'))
    elif n.startswith('Gratin'):
        m = first(r); fm = fr(m)
        if fm == 'pomme de terre': out.append("Épluchez les pommes de terre et coupez-les en tranches fines, environ 3 mm. Un économe ou une mandoline va vite.")
        elif fm == 'épinards': out.append("Faites tomber les épinards à la poêle jusqu'à ce qu'ils aient rendu leur eau, puis pressez-les dans les mains pour ne pas détremper le gratin.")
        elif fm in ('aubergine', 'courgette', 'champignon'): out.append(f"Coupez {le(m)} en rondelles et faites-les dorer à la poêle : elles rendront moins d'eau dans le plat.")
        else: out.append(f"Cuisez {le(m)} en morceaux {'12 à 15' if fm in HARD else '6 à 8'} minutes à la vapeur ou à l'eau bouillante. Ils doivent rester un peu fermes, ils finiront de cuire au four. Égouttez bien et étalez-les dans un plat.")
        if has(r, 'jambon'): out.append("Coupez le jambon en lanières et glissez-le entre les légumes.")
        if has(r, 'farine de blé'): out.append("Faites fondre le beurre, ajoutez la farine et remuez 1 minute. Versez le lait peu à peu en fouettant, jusqu'à ce que la sauce nappe la cuillère. Versez sur les légumes" + (", puis le fromage râpé." if has(r, 'fromage râpé') else "."))
        elif has(r, 'maïzena'): out.append("Délayez la maïzena dans un peu de lait de riz froid, versez le reste du lait chaud et remuez 3 minutes jusqu'à ce que ça épaississe. Ajoutez l'huile et versez sur les légumes.")
        elif has(r, 'crème fraîche'): out.append("Fouettez la crème avec les œufs, versez sur les légumes et couvrez de fromage râpé.")
        elif has(r, 'mozzarella'): out.append("Posez les rondelles de tomate puis la mozzarella en tranches par-dessus.")
        out.append(c("Enfournez 25 minutes à 190 °C. C'est prêt quand ça bulle sur les bords et que le dessus est bien doré.", "Cuisez 25 minutes à 190 °C, jusqu'à ce que le dessus prenne une jolie couleur."))
        out.append(tip('gratin'))
    elif n.startswith('Poêlée'):
        a, b = r['ing'][0][0], r['ing'][1][0]; hard = [x for x in (a, b) if fr(x) in HARD]; soft = [x for x in (a, b) if fr(x) not in HARD]
        out.append(f"Coupez {le(a)} et {le(b)} en morceaux d'environ 2 cm, pour qu'ils cuisent à la même vitesse.")
        if hard and soft: out.append(f"Faites chauffer l'huile et mettez d'abord {le(hard[0])} à feu moyen : 10 minutes, en remuant de temps en temps. Ajoutez ensuite {le(soft[0])} et l'ail écrasé pour 8 à 10 minutes.")
        elif len(hard) == 2: out.append("Faites chauffer l'huile, mettez tous les légumes avec l'ail écrasé et laissez dorer 15 à 18 minutes à feu moyen, couvert au début, en remuant souvent.")
        else: out.append("Faites chauffer l'huile à feu assez vif, jetez les légumes avec l'ail écrasé et laissez dorer 10 minutes en remuant.")
        if has(r, 'paprika'): out.append("Poudrez de paprika à la fin, sinon il brûle et devient amer.")
        elif has(r, 'curry'): out.append("Ajoutez le curry dans la dernière minute, juste le temps qu'il sente bon.")
        elif has(r, 'cumin'): out.append("Saupoudrez de cumin et mélangez, une minute de plus.")
        elif has(r, 'gingembre'): out.append("Arrosez de sauce soja, ajoutez le gingembre râpé et laissez une minute sur le feu.")
        else: out.append("Finissez avec les herbes de Provence, hors du feu.")
        out.append(tip('poelee'))
    elif n.startswith('Salade') and not any(fr(first(r)) == b for b in BASES):
        a, b = r['ing'][0][0], r['ing'][1][0]
        out.append(c(f"Lavez {le(a)} et {le(b)}, puis coupez-les en fines rondelles, en dés ou en bâtonnets, comme vous voulez.", f"Coupez {le(a)} et {le(b)} en petits morceaux, assez fins pour qu'on en ait un peu à chaque bouchée."))
        if has(r, 'moutarde'): out.append("Fouettez la moutarde avec le vinaigre, puis versez l'huile en filet.")
        elif has(r, 'yaourt nature'): out.append("Mélangez le yaourt avec le jus du citron et la ciboulette ciselée.")
        else: out.append("Pressez le citron et mélangez son jus avec l'huile d'olive.")
        out.append("Versez la sauce sur les légumes et remuez juste avant de servir, pour que ça reste croquant.")
    elif n.startswith('Salade'):
        b = first(r); fb = fr(b)
        out.append({'riz': "Cuisez le riz 12 minutes dans l'eau bouillante, égouttez-le et passez-le sous l'eau froide.", 'pâtes': "Cuisez les pâtes comme d'habitude, égouttez et passez-les sous l'eau froide pour stopper la cuisson.",
                    'semoule': "Mettez la semoule dans un saladier, couvrez-la d'eau bouillante à peine à hauteur, laissez gonfler 5 minutes et égrenez à la fourchette.", 'quinoa': "Rincez le quinoa, cuisez-le 12 minutes et laissez-le tiédir.",
                    'lentilles': "Cuisez les lentilles 20 à 25 minutes, sans les faire éclater, puis égouttez-les.", 'pois chiches': "Trempez les pois chiches la veille, puis cuisez-les 1 h à 1 h 30. Cuisez-en plus : ça se congèle bien.",
                    'haricots blancs': "Trempez les haricots la veille et cuisez-les environ 1 heure, jusqu'à ce qu'ils soient fondants.", 'haricots rouges': "Trempez les haricots la veille et cuisez-les 1 heure, en gardant 10 minutes d'ébullition franche au début.",
                    'pomme de terre': "Cuisez les pommes de terre avec leur peau 20 minutes, pelez-les encore tièdes et coupez-les en dés."}[fb])
        add = [le(i) for i, _ in r['ing'][1:] if fr(i) not in ("huile d'olive", 'vinaigre')]
        out.append(f"Ajoutez {liste(add)}, coupés en petits dés." if len(add) > 1 else f"Ajoutez {add[0]}, coupé en petits dés.")
        out.append("Arrosez d'huile d'olive et de vinaigre, mélangez et laissez reposer 10 minutes : la salade n'en sera que meilleure.")
    elif n.startswith(('Omelette', 'Frittata', 'Quiche')):
        v = [i for i, _ in r['ing'] if fr(i) not in ('oeuf', 'huile d\'olive', 'lait', 'fromage râpé', 'oignon', 'lardons', 'pomme de terre')]; v = v[0] if v else r['ing'][1][0]
        if n.startswith('Omelette'): out += [f"Émincez {le(v)} et faites-{'le' if fr(v) not in COUNT else 'les'} revenir 5 minutes dans l'huile.", "Battez les œufs dans un bol, versez-les dans la poêle et remuez 30 secondes, puis laissez prendre à feu doux.", "Pliez l'omelette quand le dessous est doré et le dessus encore un peu baveux."]
        elif n.startswith('Frittata'): out += ["Coupez les pommes de terre en rondelles fines et faites-les dorer avec l'oignon 10 minutes dans l'huile.", f"Ajoutez {le(v)} et laissez cuire 5 minutes.", "Versez les œufs battus, couvrez et laissez prendre 10 minutes à feu doux. Si le dessus est encore liquide, 3 minutes sous le gril."]
        else:
            lard = has(r, 'lardons')
            out += [("Faites dorer les lardons sans matière grasse, ils en rendent assez. Ajoutez " if lard else "Faites revenir ") + f"{le(v)} quelques minutes à la poêle.", f"Battez les œufs avec le lait{'' if lard else ' et le fromage râpé'}, versez sur les légumes dans un plat huilé.", "Cuisez 30 minutes à 180 °C : c'est prêt quand ça a gonflé et que le dessus est doré."]
    elif n.startswith(('Pâtes', 'Riz')):
        pasta = n.startswith('Pâtes'); v = r['ing'][1][0]; t = minutes(v)
        if pasta:
            out.append(f"Mettez l'eau à bouillir pour les pâtes. Pendant ce temps, coupez {le(v)} en petits morceaux.")
            if has(r, 'crème fraîche'): out.append(f"À la poêle, cuisez {le(v)} {t} minutes, ajoutez l'ail et la crème, puis laissez réduire 2 minutes.")
            elif has(r, 'lardons'): out.append(f"Faites dorer les lardons 5 minutes, sans matière grasse, puis ajoutez {le(v)} pour {t} minutes.")
            elif has(r, 'thon en boîte'): out.append(f"Cuisez {le(v)} {t} minutes à l'huile, puis émiettez le thon égoutté dans la poêle.")
            elif has(r, 'jambon'): out.append(f"Cuisez {le(v)} {t} minutes à l'huile, puis ajoutez le jambon coupé en lanières pour 2 minutes.")
            elif has(r, 'fromage râpé'): out.append(f"Cuisez {le(v)} {t} minutes dans l'huile, en remuant de temps en temps.")
            else: out.append(f"Faites chauffer l'huile avec l'ail 1 minute, sans le brûler, puis ajoutez {le(v)} et laissez cuire {t} minutes.")
            if has(r, 'pâtes sans gluten'): out.insert(0, "Les pâtes sans gluten passent de fermes à pâteuses en une minute : goûtez-les 2 minutes avant la fin indiquée sur le paquet.")
            out.append("Égouttez les pâtes en gardant un demi-verre d'eau de cuisson. Mélangez tout dans la poêle" + (" et ajoutez le fromage râpé" if has(r, 'fromage râpé') else "") + " : un peu d'eau de cuisson rend la sauce onctueuse.")
        else:
            out.append(f"Coupez {le(v)} en morceaux. Faites-les revenir avec l'oignon haché dans l'huile, 5 minutes.")
            if has(r, 'poulet'): out.append("Ajoutez le poulet en dés avec le curry et laissez-le dorer 5 minutes.")
            elif has(r, 'oeuf'): out.append("Poussez les légumes sur le côté, brouillez les œufs dans le creux, puis mélangez et arrosez de sauce soja.")
            out.append("Versez le riz, remuez 1 minute pour l'enrober, puis ajoutez deux fois son volume d'eau" + (" avec les tomates et le paprika" if has(r, 'paprika') else " avec le curry et le lait de coco" if has(r, 'lait de coco') else "") + ".")
            out.append("Couvrez et laissez cuire 15 minutes à feu doux, sans soulever le couvercle. " + ("Hors du feu, émiettez le thon et pressez le citron. " if has(r, 'thon en boîte') else "Ajoutez la crème en fin de cuisson. " if has(r, 'crème fraîche') else "") + "Laissez reposer 5 minutes avant de servir.")
    elif first(r) and fr(first(r)) in ('lentilles', 'pois chiches', 'haricots blancs', 'haricots rouges') and ('façon' in n or ', à la' in n):
        l = first(r); v = r['ing'][1][0]
        out.append(f"Faites tremper {le(l)} la veille dans un grand volume d'eau." if fr(l) != 'lentilles' else "")
        out.append(f"Cuisez {le(l)} {'25 à 30' if fr(l) == 'lentilles' else '1 heure à 1 h 15'} minutes dans de l'eau non salée, puis égouttez-{'les' if fr(l) in PLU else 'le'}.".replace('minutes', 'minutes') if fr(l) == 'lentilles' else f"Cuisez {le(l)} environ 1 heure, jusqu'à ce qu'ils soient fondants, et égouttez-les.")
        out.append(f"Dans une grande poêle, faites revenir l'oignon et l'ail, puis {le(v)} en morceaux, 5 minutes. Ajoutez " + ("le curry et le lait de coco" if has(r, 'curry') else "la tomate et les herbes de Provence" if has(r, 'herbes de Provence') else "le paprika, le cumin et la tomate") + ".")
        out.append(f"Ajoutez {le(l)} et laissez mijoter 15 minutes à feu doux. Goûtez et rectifiez les épices.")
    elif n.startswith(('Gâteau', 'Muffins', 'Cake')) and 'sans gluten' not in n and not has(r, 'farine de riz'):
        fruit = r['ing'][-1][0] if not has(r, 'yaourt nature') else r['ing'][-1][0]
        out += [c("Préchauffez le four à 180 °C et huilez un moule.", "Allumez le four à 180 °C, huilez le moule."),
                "Dans un saladier, fouettez" + (" le yaourt, le sucre, les œufs et l'huile, puis ajoutez la farine et la levure." if has(r, 'yaourt nature') else " les œufs, le sucre et l'huile, puis ajoutez la farine et la levure."),
                f"Incorporez {le(r['ing'][0][0]) if n.startswith('Cake') else le(fruit)} en morceaux, versez dans le moule et enfournez {'40' if not n.startswith('Muffins') else '22'} minutes. La lame d'un couteau doit ressortir sèche."]
    elif n.startswith(('Gâteau', 'Muffins', 'Cake')):
        f2 = r['ing'][0][0] if n.startswith(('Cake', 'Muffins')) and not has(r, 'banane') and fr(r['ing'][0][0]) not in ('farine de riz',) else None
        fruit = [i for i, _ in r['ing'] if fr(i) not in ('farine de riz', 'oeuf', 'huile de tournesol', 'levure chimique', 'cannelle')][0]
        out += ["Préchauffez le four à 180 °C. Râpez ou écrasez " + le(fruit) + ".", "Mélangez avec les œufs, l'huile et la farine de riz, puis la levure et la cannelle. La pâte est plus épaisse qu'avec du blé, c'est normal.", "Versez dans un moule huilé et cuisez " + ("25" if n.startswith('Muffins') else "40") + " minutes. Laissez tiédir avant de démouler."]
    elif n.startswith('Clafoutis'): fr_ = r['ing'][0][0]; out += ["Préchauffez le four à 180 °C. Coupez " + le(fr_) + " et disposez-" + ("les" if fr(fr_) in COUNT or fr(fr_) in PLU else "le") + " au fond d'un plat beurré.", "Fouettez les œufs avec le sucre, ajoutez la farine puis le lait peu à peu pour éviter les grumeaux.", "Versez sur les fruits et cuisez 35 minutes : le dessus doit être doré et le centre ferme."]
    elif n.startswith('Crumble'): fr_ = r['ing'][0][0]; out += ["Préchauffez le four à 180 °C. Coupez " + le(fr_) + " en morceaux et étalez-" + ("les" if fr(fr_) in COUNT or fr(fr_) in PLU else "le") + " dans un plat.", "Du bout des doigts, mélangez les flocons d'avoine, le beurre, le sucre et la cannelle jusqu'à obtenir des miettes grossières.", "Répartissez les miettes sur les fruits et cuisez 30 minutes, jusqu'à ce que le dessus soit croustillant."]
    elif n.startswith('Compote'): fr_ = r['ing'][0][0]; out += ["Épluchez " + le(fr_) + " et coupez-" + ("les" if fr(fr_) in COUNT or fr(fr_) in PLU else "le") + " en morceaux.", "Mettez-" + ("les" if fr(fr_) in COUNT or fr(fr_) in PLU else "le") + " dans une casserole avec un petit verre d'eau et la cannelle, couvrez et laissez compoter 20 minutes à feu doux.", "Écrasez à la fourchette pour garder des morceaux, ou mixez pour une texture lisse. Pas besoin de sucre si les fruits sont bien mûrs."]
    elif n.startswith('Porridge'): fr_ = r['ing'][2][0]; out += ["Versez les flocons et le " + ("lait de riz" if has(r, 'lait de riz') else "lait") + " dans une casserole et chauffez 8 minutes à feu doux en remuant.", "Ajoutez " + le(fr_) + " en morceaux et la cannelle pour les 2 dernières minutes.", "Versez dans les bols. Il épaissit en refroidissant, ajoutez un peu de liquide si besoin."]
    elif n.startswith('Pancakes'):
        fx = [i for i, _ in r['ing'] if fr(i) not in ('banane', 'oeuf', "flocons d'avoine", 'huile de tournesol')]
        out += [("Écrasez la banane et " + le(fx[0]) + " dans un saladier." if fx else "Écrasez la banane dans un saladier.") + " Ajoutez les œufs et les flocons d'avoine, mélangez.", "Laissez reposer 5 minutes, le temps que les flocons gonflent.", "Faites cuire de petits tas dans une poêle légèrement huilée, 2 minutes de chaque côté, quand des bulles apparaissent."]
    elif n.startswith('Smoothie'): out += [f"Épluchez {le(r['ing'][0][0])} et {le(r['ing'][1][0])}, puis coupez-les en morceaux.", "Mixez avec le " + ("lait de riz" if has(r, 'lait de riz') else "yaourt" if has(r, 'yaourt nature') else "lait") + " jusqu'à ce que ce soit lisse. Des fruits très mûrs ou congelés donnent un smoothie plus onctueux."]
    elif n.startswith(('Tartines', 'Pizza')):
        garn = liste(le(i) for i, _ in r['ing'][1:] if fr(i) not in ('herbes de Provence', 'concentré de tomate'))
        if n.startswith('Pizza'): out += ["Préchauffez le four à 200 °C. Tranchez le pain et tartinez-le de concentré de tomate.", f"Garnissez avec {garn}, puis ajoutez un peu d'herbes de Provence.", "Enfournez 12 minutes, jusqu'à ce que le bord soit croustillant."]
        else: out += ["Préchauffez le four à 200 °C et disposez les tranches de pain rassis sur une plaque.", f"Garnissez avec {garn}.", "Enfournez 10 minutes : le pain doit être doré sur les bords, le fromage fondu."]
    elif any(fr(i) in PROTS for i, _ in r['ing'][:1]):
        p = r['ing'][0][0]; v = r['ing'][1][0]; fe = r['ing'][2][0]; fp = fr(p)
        out.append({'riz': "Mettez le riz à cuire dans deux fois son volume d'eau, 12 minutes.", 'pomme de terre': "Coupez les pommes de terre en dés de 2 cm et cuisez-les 12 minutes à l'eau bouillante.", 'pâtes': "Mettez les pâtes à cuire comme d'habitude."}[fr(fe)])
        out.append(f"Pendant ce temps, coupez {le(v)} en morceaux." if fp in ('thon en boîte', 'sardines en boîte', 'lardons') else f"Pendant ce temps, coupez {le(v)} et {le(p)} en morceaux.")
        out.append(f"Dans une poêle, faites chauffer l'huile et saisissez {le(p)} 5 minutes à feu vif, puis ajoutez {le(v)} et poursuivez 8 à 10 minutes, avec les herbes de Provence." if fp not in ('thon en boîte', 'sardines en boîte') else f"Faites revenir {le(v)} à l'huile 8 à 10 minutes, ajoutez {le(p)} et les herbes de Provence pour 2 minutes.")
        out.append(f"Servez avec {le(fe)} bien égoutté{'es' if fr(fe) in PLU else ''}. ".replace('égoutté ', 'égoutté ') + (c("La sauce de la poêle suffit à napper l'ensemble.", "Un filet d'huile d'olive crue, et c'est prêt.")))
    else:
        return None
    return [s for s in out if s]
if __name__ == '__main__':
    import json
    R = json.load(open('recipes.json')); n = 0; miss = []
    for r in R:
        if r.get('gen'):
            s = steps(r)
            if s: r['s']['fr'] = s; n += 1
            else: miss.append(r['n']['fr'])
    json.dump(R, open('recipes.json', 'w'), ensure_ascii=False)
    print(n, 'recettes réécrites ; sans modèle :', len(miss), miss[:6])
