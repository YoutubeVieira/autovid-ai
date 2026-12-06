"""Kit de création de la page Facebook : photo de profil 720×720 et couverture 1640×856.
Usage : python3 outils/kit-page.py   → out/PAGE-KIT/"""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
cfg = json.load(open(ROOT / 'config' / 'page.json'))
T = cfg['theme']; ACC, FOND, GRIS = tuple(T['accent']), tuple(T['fond']), tuple(T['gris'])
OUT = ROOT / 'out' / 'PAGE-KIT'; OUT.mkdir(parents=True, exist_ok=True)


def police(t, w=800, nom='Montserrat'):
    f = ImageFont.truetype(str(ROOT / 'fonts' / f'{nom}.ttf'), t)
    try:
        f.set_variation_by_axes([w])
    except Exception:
        pass
    return f


def centre(d, y, txt, f, W, fill):
    d.text(((W - d.textlength(txt, font=f)) / 2, y), txt, font=f, fill=fill)


# Photo de profil : affichée en cercle, donc contenu dans le disque central
P = 720
im = Image.new('RGB', (P, P), FOND); d = ImageDraw.Draw(im)
d.ellipse((24, 24, P - 24, P - 24), outline=ACC, width=14)
centre(d, 196, 'GENTLE', police(112), P, (255, 255, 255))
centre(d, 318, 'SENIOR', police(112), P, ACC)
centre(d, 440, 'FITNESS', police(92), P, (255, 255, 255))
im.save(OUT / 'photo-de-profil-720x720.png')

# Couverture : 1640×856 (mobile) ; bande centrale 1640×624 visible sur ordinateur (y 116–740)
W, H = 1640, 856
cov = Image.new('RGB', (W, H), FOND)
photos = ['s01-sit-to-stand-p5', 's03-heel-raises-p1', 's10-seated-overhead-press-p1', 's11-supported-mini-squats-p5']
x0, pw = 860, 195
for i, p in enumerate(photos):
    ph = ImageOps.fit(Image.open(ROOT / 'out' / 'publications' / 'fonds' / f'{p}.jpg').convert('RGB'), (pw - 8, H))
    cov.paste(ph, (x0 + i * pw + 4, 0))
d = ImageDraw.Draw(cov)
x = 70
d.rectangle((x, 190, x + 12, 650), fill=ACC)
d.text((x + 40, 180), 'GENTLE SENIOR', font=police(66), fill=(255, 255, 255))
d.text((x + 40, 258), 'FITNESS', font=police(66), fill=ACC)
d.text((x + 40, 370), 'Move today,', font=police(40, 700), fill=(255, 255, 255))
d.text((x + 40, 420), 'stay independent tomorrow!', font=police(40, 700), fill=(255, 255, 255))
d.text((x + 40, 540), 'A new chair-friendly workout every day', font=police(28, 500, 'Inter'), fill=GRIS)
d.text((x + 40, 584), 'Balance • Mobility • Strength • Ages 60+', font=police(28, 500, 'Inter'), fill=GRIS)
cov.save(OUT / 'couverture-1640x856.png')
print('ok', OUT)

# Couverture simple : fond uni, texte centré (lisible mobile + ordinateur)
cs = Image.new('RGB', (W, H), FOND); d = ImageDraw.Draw(cs)
centre(d, 290, 'GENTLE SENIOR FITNESS', police(84), W, (255, 255, 255))
d.rectangle((W // 2 - 90, 412, W // 2 + 90, 420), fill=ACC)
centre(d, 450, 'Move today, stay independent tomorrow!', police(48, 700), W, ACC)
centre(d, 540, 'Gentle chair-friendly workouts for ages 60+', police(32, 500, 'Inter'), W, GRIS)
cs.save(OUT / 'couverture-simple-1640x856.png')
