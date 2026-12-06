#!/usr/bin/env python3
"""Paquet quotidien « exercice » : carrousel 5 slides 1080x1350 (muscles, technique, erreurs, programme + recette),
Story sondage 1080x1920, légendes et commentaire épinglé (séance complète + SEO + hashtags).

  python3 outils/exercices.py --semaine 3 [slug…]

Entrées : semaine/exercices-semaine-<n>.json, reels/<slug>.json, donnees/stock-utilises.json (images de fond tirées
des clips du Reel, dans stock/<slug>/), recettes/<recette>.json pour la recette associée.
Sorties : out/publications/<date>_<slug>/ (jamais committé), mêmes noms de fichiers que outils/publications.py.
"""
import datetime, importlib.util, json, re, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('pub', ROOT / 'outils' / 'publications.py')
pub = importlib.util.module_from_spec(spec); spec.loader.exec_module(pub)
police, fond_photo, degrade_bas, ecrire, badge, pied = pub.police, pub.fond_photo, pub.degrade_bas, pub.ecrire, pub.badge, pub.pied
JAUNE, NOIR, BLANC, GRIS, PAGE, CARTE = pub.JAUNE, pub.NOIR, pub.BLANC, pub.GRIS, pub.PAGE, pub.CARTE
OUT = ROOT / 'out' / 'publications'
W, H = 1080, 1350


def fond(slug, plan):
    reg = json.load(open(ROOT / 'donnees' / 'stock-utilises.json'))[slug]['clips']
    c = reg[plan - 1]; src = ROOT / 'stock' / slug / f"{plan}-{c['source']}-{c['id']}.mp4"
    dest = OUT / 'fonds' / f'{slug}-p{plan}.jpg'; dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '1.5', '-i', str(src), '-frames:v', '1', '-q:v', '2', str(dest)], check=True)
    return dest


def carrousel(e, rec, dossier):
    slug = e['slug']; N = 5
    # 1. Couverture
    img = degrade_bas(fond_photo(fond(slug, 5), W, H, 0.12), 0.35); d = ImageDraw.Draw(img)
    badge(d, 60, 70, 'MUSCLES WORKED • HOW TO', police(42, 800))
    y = ecrire(d, (60, 800), e['titre'].upper(), police(104, 900), largeur=W - 120, interligne=1.02)
    ecrire(d, (60, y + 16), e['accroche'], police(40, 600, 'Inter'), BLANC, largeur=W - 120)
    d.text((W - 60, H - 70), 'SWIPE →', font=police(40, 800), fill=JAUNE, anchor='ra')
    d.text((60, H - 70), PAGE, font=police(30, 600, 'Inter'), fill=BLANC)
    img.save(dossier / 'carrousel-1.png')

    # 2. Muscles sollicités
    img = Image.new('RGB', (W, H), NOIR); d = ImageDraw.Draw(img)
    d.text((60, 80), 'MUSCLES WORKED', font=police(72, 900), fill=JAUNE)
    d.text((60, 170), 'What each muscle does in this move', font=police(34, 500, 'Inter'), fill=GRIS)
    y = 270
    for i, (nom, role) in enumerate(e['muscles'], 1):
        d.rounded_rectangle((60, y, W - 60, y + 220), radius=26, fill=CARTE)
        d.ellipse((90, y + 30, 160, y + 100), fill=JAUNE)
        d.text((125, y + 65), str(i), font=police(40, 900), fill=NOIR, anchor='mm')
        d.text((190, y + 34), nom.upper(), font=police(48, 900), fill=BLANC)
        ecrire(d, (190, y + 100), role[0].upper() + role[1:], police(34, 500, 'Inter'), GRIS, largeur=W - 290, interligne=1.25)
        y += 245
    pied(d, W, H, 2, N); img.save(dossier / 'carrousel-2.png')

    # 3. Technique
    img = Image.new('RGB', (W, H), NOIR); d = ImageDraw.Draw(img)
    d.text((60, 80), 'HOW TO DO IT', font=police(72, 900), fill=JAUNE)
    y = 230; fe = police(46, 500, 'Inter')
    for i, et in enumerate(e['etapes'], 1):
        d.ellipse((60, y, 140, y + 80), fill=JAUNE)
        d.text((100, y + 40), str(i), font=police(48, 900), fill=NOIR, anchor='mm')
        y = max(ecrire(d, (170, y + 10), et, fe, BLANC, largeur=W - 230, interligne=1.28), y + 90) + 56
    pied(d, W, H, 3, N); img.save(dossier / 'carrousel-3.png')

    # 4. Erreurs + versions
    img = Image.new('RGB', (W, H), NOIR); d = ImageDraw.Draw(img)
    d.text((60, 80), 'COMMON MISTAKES', font=police(68, 900), fill=JAUNE)
    y = 200; fm = police(38, 500, 'Inter')
    for m in e['erreurs']:
        faute, corr = [x.strip() for x in m.split('→')]
        d.ellipse((60, y + 4, 104, y + 48), fill=(235, 80, 70))
        d.text((82, y + 26), 'X', font=police(30, 900), fill=BLANC, anchor='mm')
        y = ecrire(d, (120, y + 4), faute, police(40, 800), BLANC, largeur=W - 180)
        y = ecrire(d, (120, y + 2), '✓ ' + corr, fm, GRIS, largeur=W - 180) + 30
    for lib, txt in (('BEGINNER', e['debutant']), ('HARDER', e['avance'])):
        d.rounded_rectangle((60, y, W - 60, y + 150), radius=24, fill=CARTE)
        d.text((90, y + 22), lib, font=police(34, 900), fill=JAUNE)
        ecrire(d, (90, y + 70), txt, police(36, 500, 'Inter'), BLANC, largeur=W - 180)
        y += 172
    pied(d, W, H, 4, N); img.save(dossier / 'carrousel-4.png')

    # 5. Programme + recette
    img = fond_photo(fond(slug, 9), W, H, 0.74); d = ImageDraw.Draw(img)
    d.text((W // 2, 120), 'YOUR WORKOUT', font=police(56, 900), fill=JAUNE, anchor='ma')
    series, repos = (e['programme'].split(',') + [''])[:2]
    y = ecrire(d, (W // 2, 210), series.strip().upper(), police(84, 900), BLANC, largeur=W - 140, interligne=1.05, ancre='ma')
    y = ecrire(d, (W // 2, y + 10), repos.strip(), police(42, 600, 'Inter'), GRIS, ancre='ma')
    if rec:
        m = rec['annonce']
        d.rounded_rectangle((70, y + 50, W - 70, y + 330), radius=28, fill=JAUNE)
        d.text((W // 2, y + 80), 'REFUEL WITH', font=police(36, 800), fill=NOIR, anchor='ma')
        yy = ecrire(d, (W // 2, y + 130), rec['titre'], police(50, 900), NOIR, largeur=W - 220, interligne=1.05, ancre='ma')
        d.text((W // 2, yy + 10), f"{m['proteines']}g protein • {m['calories']} cal", font=police(38, 700), fill=NOIR, anchor='ma')
    else:
        d.rounded_rectangle((70, y + 50, W - 70, y + 330), radius=28, fill=JAUNE)
        d.text((W // 2, y + 80), 'TIP', font=police(36, 800), fill=NOIR, anchor='ma')
        ecrire(d, (W // 2, y + 130), e['astuce'], police(44, 800), NOIR, largeur=W - 220, interligne=1.1, ancre='ma')
    fb = police(42, 800); tf = f'FOLLOW {PAGE.upper()}'
    yb = badge(d, int(W // 2 - d.textlength(tf, font=fb) / 2 - 28), y + 380, tf, fb)
    ecrire(d, (W // 2, yb + 30), 'Full workout in the pinned comment. Stop if you feel pain.', police(32, 500, 'Inter'), GRIS,
           largeur=W - 160, ancre='ma')
    pied(d, W, H, 5, N); img.save(dossier / 'carrousel-5.png')


def story(e, dossier):
    Ws, Hs = 1080, 1920
    img = fond_photo(fond(e['slug'], 1), Ws, Hs, 0.55); d = ImageDraw.Draw(img)
    genre, question, options = e['story']
    badge(d, 70, 280, genre, police(48, 900))
    y = ecrire(d, (70, 420), question, police(84, 900), BLANC, largeur=Ws - 140, interligne=1.1)
    # zone libre (≈ y+60 → 1300) pour l'autocollant Sondage / Question ajouté dans Meta Business Suite
    badge(d, 70, 1480, f"NEW REEL TODAY: {e['titre'].upper()}", police(38, 800), fond=BLANC, couleur=NOIR)
    d.text((70, 1580), PAGE, font=police(36, 600, 'Inter'), fill=JAUNE)
    img.save(dossier / 'story.png')
    (dossier / 'story-texte.txt').write_text(
        f"Autocollant à ajouter dans Meta Business Suite (zone vide au milieu de l'image) :\n"
        f"{'Sondage' if genre == 'POLL' else 'Question / Sondage'} — « {question} »\n"
        + ''.join(f"  • {o}\n" for o in options))


def textes(e, rec, reel, dossier):
    tags = pub.tags3(e['hashtags'])
    if rec:
        m = rec['annonce']
        ligne_rec = (f"🍽️ Refuel: {rec['titre']} — {m['proteines']}g protein, {m['calories']} calories "
                     "(macros from USDA data). Recipe on our page.")
    else:
        ligne_rec = f"💡 Tip: {e['astuce']}"
    mus = '\n'.join(f"• {n}: {r}" for n, r in e['muscles'])
    et = '\n'.join(f"{i}. {s}" for i, s in enumerate(e['etapes'], 1))
    err = '\n'.join(f"✗ {x.split('→')[0].strip()} → {x.split('→')[1].strip()}" for x in e['erreurs'])
    c = f"""📌 {e['titre'].upper()} — FULL GUIDE

💪 MUSCLES WORKED
{mus}

👟 HOW TO
{et}

⚠️ COMMON MISTAKES
{err}

🟢 Beginner: {e['debutant']}
🔥 Harder: {e['avance']}
📋 Workout: {e['programme']}

{ligne_rec}

{e['seo']}

{pub.SECURITE}
ℹ️ Video: stock footage for illustration. Voice-over generated with AI.

{tags}
"""
    (dossier / 'commentaire-epingle.txt').write_text(re.sub(r'\n{3,}', '\n\n', c))
    (dossier / 'legende-carrousel.txt').write_text(
        f"{e['titre']}: muscles worked, how to do it and the mistakes to avoid 👉 swipe\n"
        f"Save it for your next workout 📌 Full guide in the pinned comment.\n"
        + pub.tags3(reel['hashtags']) + '\n')
    (dossier / 'legende-reel.txt').write_text(reel['legende'] + '\n' + pub.tags3(reel['hashtags']) + '\n')
    return len(e['seo'].split()), len(e['hashtags'])


def main():
    n = '3'
    if '--semaine' in sys.argv:
        i = sys.argv.index('--semaine'); n = sys.argv[i + 1]; del sys.argv[i:i + 2]
    sem = json.load(open(ROOT / 'semaine' / f'exercices-semaine-{n}.json'))
    d0 = datetime.date.fromisoformat(sem['calendrier']['debut'])
    for k, e in enumerate(sem['jours']):
        if sys.argv[1:] and e['slug'] not in sys.argv[1:]:
            continue
        date = d0 + datetime.timedelta(days=k)
        rec = json.load(open(ROOT / 'recettes' / f"{e['recette']}.json")) if e.get('recette') else None
        reel = json.load(open(ROOT / 'reels' / f"{e['slug']}.json"))
        dossier = OUT / f"{date}_{e['slug']}"; dossier.mkdir(parents=True, exist_ok=True)
        carrousel(e, rec, dossier); story(e, dossier)
        mots, nh = textes(e, rec, reel, dossier)
        print(f"{date} {e['slug']}: SEO {mots} mots, {nh} hashtags → {dossier.relative_to(ROOT)}")


if __name__ == '__main__':
    main()
