#!/usr/bin/env python3
"""Paquet quotidien : carrousel (5 slides 1080x1350), Story (1080x1920), légende du carrousel
et commentaire épinglé (recette complète + SEO + hashtags) pour chaque jour de la semaine.

  python3 outils/publications.py [--semaine 2]    # les 7 jours (semaine 1 par défaut)
  python3 outils/publications.py jour1-tuscan-chicken

Entrées : semaine/publications-semaine-1.json, recettes/<slug>.json, recettes/<slug>.macros.json,
reels/<slug>.json, images de fond dans out/publications/fonds/<slug>-N.jpg (image tirée des clips
de banque déjà crédités du Reel du jour).
Sorties : out/publications/<date>_<slug>/ (jamais committé).
"""
import json, re, sys, datetime
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / 'fonts'
OUT = ROOT / 'out' / 'publications'
JAUNE, NOIR, BLANC, GRIS = (253, 208, 0), (15, 15, 15), (255, 255, 255), (200, 200, 200)
_CFG = json.load(open(ROOT / 'config' / 'page.json'))
PAGE = _CFG['page']
_TH = _CFG.get('theme', {})  # couleurs de la page (par défaut : jaune et noir de 40g Protein Prep)
JAUNE, NOIR, GRIS = tuple(_TH.get('accent', JAUNE)), tuple(_TH.get('fond', NOIR)), tuple(_TH.get('gris', GRIS))
CARTE = tuple(_TH.get('carte', (36, 36, 36)))
SECURITE = _CFG.get('securite', "Stop if you feel pain. This is general fitness information, not medical advice; "
                                "check with a health professional if you have an injury or a medical condition.")


def police(taille, poids=800, famille='Montserrat'):
    f = ImageFont.truetype(str(FONTS / f'{famille}.ttf'), taille)
    try:
        f.set_variation_by_axes([poids])
    except Exception:
        pass
    return f


def fond_photo(chemin, w, h, sombre=0.55):
    img = Image.open(chemin).convert('RGB')
    r = max(w / img.width, h / img.height)
    img = img.resize((int(img.width * r) + 1, int(img.height * r) + 1), Image.LANCZOS)
    x, y = (img.width - w) // 2, (img.height - h) // 2
    img = img.crop((x, y, x + w, y + h))
    voile = Image.new('RGB', (w, h), NOIR)
    return Image.blend(img, voile, sombre)


def degrade_bas(img, debut=0.45):
    w, h = img.size
    masque = Image.new('L', (1, h))
    for y in range(h):
        t = max(0.0, (y / h - debut) / (1 - debut))
        masque.putpixel((0, y), int(235 * t))
    masque = masque.resize((w, h))
    img.paste(Image.new('RGB', (w, h), NOIR), (0, 0), masque)
    return img


def ecrire(d, xy, texte, f, couleur=BLANC, largeur=None, interligne=1.18, ancre='la'):
    x, y = xy
    lignes = []
    for para in texte.split('\n'):
        if largeur:
            mots, ligne = para.split(), ''
            for m in mots:
                essai = (ligne + ' ' + m).strip()
                if d.textlength(essai, font=f) <= largeur:
                    ligne = essai
                else:
                    lignes.append(ligne); ligne = m
            lignes.append(ligne)
        else:
            lignes.append(para)
    for l in lignes:
        d.text((x, y), l, font=f, fill=couleur, anchor=ancre)
        y += int(f.size * interligne)
    return y


def badge(d, x, y, texte, f, fond=JAUNE, couleur=NOIR, pad=(28, 16)):
    w = d.textlength(texte, font=f)
    d.rounded_rectangle((x, y, x + w + 2 * pad[0], y + f.size + 2 * pad[1]), radius=18, fill=fond)
    d.text((x + pad[0], y + pad[1] - 2), texte, font=f, fill=couleur)
    return y + f.size + 2 * pad[1]


def tags3(liste):
    """Analyse 2026 : 1 à 3 hashtags par post (>10 hashtags ≈ 3× moins d'interactions). 2 spécifiques + celui de la page."""
    l = [h if h.startswith('#') else '#' + h for h in liste]
    return ' '.join(l[:2] + l[-1:]) if len(l) > 3 else ' '.join(l)


def pied(d, w, h, n, total):
    f = police(30, 600, 'Inter')
    d.text((60, h - 70), PAGE, font=f, fill=JAUNE)
    d.text((w - 60, h - 70), f'{n}/{total}', font=f, fill=GRIS, anchor='ra')


def carrousel(slug, rec, mac, jour, fonds, dossier):
    W, H, N = 1080, 1350, 5
    p = mac['par_portion']; e = mac['ecran']
    titre = rec['titre']

    # 1. Couverture
    img = degrade_bas(fond_photo(fonds[1], W, H, 0.15), 0.35); d = ImageDraw.Draw(img)
    y = badge(d, 60, 70, f"{e['proteines']}g PROTEIN • {e['calories']} CAL", police(44, 800))
    y = ecrire(d, (60, 760), titre.upper(), police(92, 900), largeur=W - 120, interligne=1.05)
    ecrire(d, (60, y + 20), 'Meal prep • 1 serving • macros from USDA', police(36, 500, 'Inter'), GRIS)
    d.text((W - 60, H - 70), 'SWIPE →', font=police(40, 800), fill=JAUNE, anchor='ra')
    d.text((60, H - 70), PAGE, font=police(30, 600, 'Inter'), fill=BLANC)
    img.save(dossier / 'carrousel-1.png')

    # 2. Ingrédients
    img = Image.new('RGB', (W, H), NOIR); d = ImageDraw.Draw(img)
    d.text((60, 80), 'INGREDIENTS', font=police(72, 900), fill=JAUNE)
    d.text((60, 170), '1 serving • US measures (grams)', font=police(34, 500, 'Inter'), fill=GRIS)
    y = 260; fi, fq = police(40, 500, 'Inter'), police(40, 800)
    for ing in rec['ingredients']:
        q = f"{ing['us']} ({ing['g']} g)"
        d.ellipse((60, y + 14, 76, y + 30), fill=JAUNE)
        d.text((100, y), q, font=fq, fill=BLANC)
        y = ecrire(d, (100, y + 52), ing['nom'], fi, GRIS, largeur=W - 160) + 22
    d.text((60, y + 10), 'SPICES', font=police(40, 800), fill=JAUNE)
    ecrire(d, (60, y + 64), rec['epices'], fi, BLANC, largeur=W - 120)
    pied(d, W, H, 2, N); img.save(dossier / 'carrousel-2.png')

    # 3. Étapes
    img = Image.new('RGB', (W, H), NOIR); d = ImageDraw.Draw(img)
    d.text((60, 80), 'HOW TO MAKE IT', font=police(72, 900), fill=JAUNE)
    y = 230; fe = police(44, 500, 'Inter')
    for i, et in enumerate(rec['etapes'], 1):
        d.ellipse((60, y, 140, y + 80), fill=JAUNE)
        d.text((100, y + 40), str(i), font=police(48, 900), fill=NOIR, anchor='mm')
        y = max(ecrire(d, (170, y + 8), et, fe, BLANC, largeur=W - 230, interligne=1.3), y + 90) + 50
    pied(d, W, H, 3, N); img.save(dossier / 'carrousel-3.png')

    # 4. Macros
    img = Image.new('RGB', (W, H), NOIR); d = ImageDraw.Draw(img)
    d.text((60, 80), 'MACROS PER SERVING', font=police(64, 900), fill=JAUNE)
    cases = [('PROTEIN', f"{e['proteines']} g"), ('CALORIES', f"{e['calories']}"),
             ('CARBS', f"{p['glucides']:.0f} g"), ('FAT', f"{p['lipides']:.0f} g")]
    for i, (k, v) in enumerate(cases):
        x = 60 + (i % 2) * 495; y = 210 + (i // 2) * 300
        fond = JAUNE if i == 0 else CARTE
        coul = NOIR if i == 0 else BLANC
        d.rounded_rectangle((x, y, x + 465, y + 270), radius=28, fill=fond)
        d.text((x + 232, y + 120), v, font=police(96, 900), fill=coul, anchor='mm')
        d.text((x + 232, y + 210), k, font=police(36, 700), fill=coul, anchor='mm')
    y = 850; fi = police(38, 500, 'Inter')
    d.text((60, y), 'STORAGE', font=police(38, 800), fill=JAUNE)
    y = ecrire(d, (60, y + 52), rec['conservation'], fi, BLANC, largeur=W - 120) + 24
    d.text((60, y), 'ALLERGENS', font=police(38, 800), fill=JAUNE)
    y = ecrire(d, (60, y + 52), rec['allergenes'], fi, BLANC, largeur=W - 120) + 24
    ecrire(d, (60, y + 6), 'Calculated from USDA FoodData Central.', police(30, 500, 'Inter'), GRIS)
    pied(d, W, H, 4, N); img.save(dossier / 'carrousel-4.png')

    # 5. Appel à l'action
    img = fond_photo(fonds[0], W, H, 0.72); d = ImageDraw.Draw(img)
    y = ecrire(d, (W // 2, 360), 'SAVE THIS\nFOR SUNDAY\nPREP', police(110, 900), JAUNE, interligne=1.05, ancre='ma')
    y = ecrire(d, (W // 2, y + 50), 'Full recipe & macros in the pinned comment', police(42, 600, 'Inter'), BLANC,
               largeur=W - 160, ancre='ma')
    y = badge(d, W // 2 - 290, y + 60, f'FOLLOW {PAGE.upper()}', police(42, 800))
    ecrire(d, (W // 2, y + 40), 'A new 40g+ protein meal prep every day', police(34, 500, 'Inter'), GRIS, ancre='ma')
    pied(d, W, H, 5, N); img.save(dossier / 'carrousel-5.png')


def story(slug, rec, mac, jour, fonds, dossier, heure_reel):
    W, H = 1080, 1920
    e = mac['ecran']
    img = degrade_bas(fond_photo(fonds[-1], W, H, 0.2), 0.3); d = ImageDraw.Draw(img)
    # zone sûre : 250 px en haut et en bas
    badge(d, 70, 280, 'NEW REEL TODAY', police(46, 800))
    y = ecrire(d, (70, 1050), jour['story'], police(64, 800), BLANC, largeur=W - 140, interligne=1.12)
    y = ecrire(d, (70, y + 30), rec['titre'], police(44, 600, 'Inter'), JAUNE, largeur=W - 140)
    y = badge(d, 70, y + 40, f"{e['proteines']}g PROTEIN • {e['calories']} CAL", police(42, 800),
              fond=BLANC, couleur=NOIR)
    ecrire(d, (70, y + 40), f'Watch the Reel on {PAGE} 👉'.replace(' 👉', ''), police(40, 600, 'Inter'), BLANC)
    img.save(dossier / 'story.png')


def textes(slug, rec, mac, reel, jour, dossier):
    p = mac['par_portion']; e = mac['ecran']
    ing = '\n'.join(f"• {i['us']} ({i['g']} g) {i['nom']}" for i in rec['ingredients'])
    etapes = '\n'.join(f"{n}. {s}" for n, s in enumerate(rec['etapes'], 1))
    vrais = [l for l in reel.get('liens', []) if l.get('url', '').startswith('http')]
    liens = '\n'.join(f"🛒 {l['nom']}: {l['url']} (paid link)" for l in vrais)
    if vrais:
        liens += '\nAs an Amazon Associate I earn from qualifying purchases.\n'
    tags = tags3(jour['hashtags'])
    nb_mots = len(jour['seo'].split())
    commentaire = f"""📌 {rec['titre'].upper()} — FULL RECIPE (1 serving)
{e['proteines']}g protein • {e['calories']} calories

🛒 INGREDIENTS
{ing}
🧂 Spices: {rec['epices']}

👩‍🍳 STEPS
{etapes}

📊 MACROS PER SERVING (exact, USDA FoodData Central)
Calories {p['calories']:.0f} • Protein {p['proteines']:.1f} g • Carbs {p['glucides']:.0f} g • Fat {p['lipides']:.0f} g

🧊 Storage: {rec['conservation']}
⚠️ Allergens: {rec['allergenes']}

{jour['seo']}

{liens}
ℹ️ Video: stock footage for illustration. Voice-over generated with AI.

{tags}
"""
    (dossier / 'commentaire-epingle.txt').write_text(re.sub(r'\n{3,}', '\n\n', commentaire))
    legende = (f"{rec['titre']} — swipe for the full recipe 👉\n"
               f"{e['proteines']}g protein • {e['calories']} calories per serving, macros calculated from USDA data.\n"
               f"Save it for your next meal prep 📌 Full recipe in the pinned comment.\n"
               + ('#ad ' if vrais else '') + tags3(reel.get('hashtags', [])))
    (dossier / 'legende-carrousel.txt').write_text(legende + '\n')
    leg = reel['legende'] if vrais else reel['legende'].replace(' #ad', '')
    (dossier / 'legende-reel.txt').write_text(leg + '\n' + tags3(reel.get('hashtags', [])) + '\n')
    (dossier / 'story-texte.txt').write_text(
        f"{jour['story']}\nAutocollant lien : vers le Reel du jour (ajouter dans Meta Business Suite).\n")
    return nb_mots, len(jour['hashtags'])


def main():
    n = '1'
    if '--semaine' in sys.argv:
        i = sys.argv.index('--semaine'); n = sys.argv[i + 1]; del sys.argv[i:i + 2]
    sem = json.load(open(ROOT / 'semaine' / f'publications-semaine-{n}.json'))
    debut = datetime.date.fromisoformat(sem['calendrier']['debut'])
    voulus = sys.argv[1:]
    for k, jour in enumerate(sem['jours']):
        slug = jour['slug']
        if voulus and slug not in voulus:
            continue
        date = debut + datetime.timedelta(days=k)
        rec = json.load(open(ROOT / 'recettes' / f'{slug}.json'))
        mac = json.load(open(ROOT / 'recettes' / f'{slug}.macros.json'))
        reel = json.load(open(ROOT / 'reels' / f'{slug}.json'))
        fonds = sorted((OUT / 'fonds').glob(f'{slug}-*.jpg'))
        if not fonds:
            sys.exit(f'Aucune image de fond pour {slug} dans {OUT / "fonds"}')
        dossier = OUT / f'{date.isoformat()}_{slug}'
        dossier.mkdir(parents=True, exist_ok=True)
        carrousel(slug, rec, mac, jour, fonds, dossier)
        story(slug, rec, mac, jour, fonds, dossier, sem['calendrier']['reel'])
        mots, nh = textes(slug, rec, mac, reel, jour, dossier)
        alerte = '' if 130 <= mots <= 170 and 30 <= nh <= 50 else '  ⚠'
        print(f'{date} {slug}: SEO {mots} mots, {nh} hashtags{alerte} → {dossier.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
