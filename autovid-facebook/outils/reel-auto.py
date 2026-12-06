#!/usr/bin/env python3
"""Reel 100 % automatique (mode « auto ») : clips Pexels/Pixabay jamais utilisés + textes à l'écran + voix Chatterbox.

  python3 outils/reel-auto.py reels/<slug>.json [--rechoisir]
  python3 outils/reel-auto.py reels/<slug>.json --remplacer N "nouvelle recherche"   # change le clip du plan N

1. choisit un clip vertical par plan (recherche du plan) en excluant tous ceux de donnees/stock-utilises.json ;
2. télécharge dans stock/<slug>/ (jamais committé) ;
3. chaque plan : recadrage 1080x1920, léger zoom/travelling, couleurs relevées, texte du plan (PNG) ;
4. assemble, pose la voix entrees/<slug>/voix.mp3, durée calée sur la voix → out/final/<slug>.mp4 ;
5. écrit les crédits dans donnees/stock-utilises.json.
"""
import json, os, re, subprocess, sys, tempfile, urllib.parse, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / 'fonts'
REG = ROOT / 'donnees' / 'stock-utilises.json'
JAUNE, NOIR, BLANC = (253, 208, 0, 255), (15, 15, 15, 255), (255, 255, 255, 255)
_CFG = json.load(open(ROOT / 'config' / 'page.json'))
if 'theme' in _CFG:  # couleurs propres à la page
    JAUNE, NOIR = tuple(_CFG['theme']['accent']) + (255,), tuple(_CFG['theme']['fond']) + (255,)
# registres d'autres pages : un clip n'est jamais réutilisé, quelle que soit la page
AUTRES_REG = [(ROOT / r).resolve() for r in _CFG.get('registres_exclus', [])]
W, H = 1080, 1920


def env():
    return dict(l.split('=', 1) for l in (ROOT / '.env').read_text().splitlines() if '=' in l and not l.startswith('#'))


def get(url, h=None):
    r = urllib.request.Request(url, headers={'User-Agent': 'autovid-facebook/1.0', **(h or {})})
    return json.load(urllib.request.urlopen(r, timeout=30))


def telecharger(url, dest):
    r = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (autovid-facebook)'})
    with urllib.request.urlopen(r, timeout=120) as f, open(dest, 'wb') as o:
        o.write(f.read())


def deja_utilises():
    u = set()
    for reg in [REG] + AUTRES_REG:
        if not reg.exists():
            continue
        for v in json.load(open(reg)).values():
            for c in v.get('clips', []):
                u.add((c['source'], int(c['id'])))
    return u


MOTS_SPORT = {'exercis', 'workout', 'fitness', 'stretch', 'training', 'yoga', 'gym', 'squat', 'chair', 'balance',
              'pilates', 'lunge', 'plank', 'push', 'dumbbell', 'cooking', 'kitchen', 'food', 'meal', 'recipe'}
MOTS_VIDES = {'a', 'an', 'the', 'of', 'on', 'in', 'with', 'and', 'to', 'for', 'at', 'up', 'from', 'senior', 'elderly',
              'older', 'adult', 'woman', 'man', 'person', 'people', 'home'}


MOTS_EXCLUS = {'pregnant','sad','frustrated','angry','crying','beer','wine','champagne','alcohol','cigarette','smoking','cat','dog','soldier','military','tattoo','funeral','hospital','sick','injured','pain','blindfold','gun','weapon'}


def score(titre, q):
    t = titre.lower().replace('-', ' ')
    if any(m in t.split() for m in MOTS_EXCLUS):
        return -100
    mots = [m for m in re.findall(r'[a-z]+', q.lower()) if m not in MOTS_VIDES]
    s = sum(2 for m in mots if m[:5] in t)
    s += sum(1 for m in MOTS_SPORT if m in t)
    if any(m in q.lower() for m in ('senior', 'elderly', 'older')) and any(m in t for m in ('senior', 'elderly', 'old', 'grand')):
        s += 2
    return s


def pexels(q, cle, exclus):
    d = get(f"https://api.pexels.com/videos/search?query={urllib.parse.quote(q)}&orientation=portrait&per_page=30", {'Authorization': cle})
    cands = []
    for rang, v in enumerate(d.get('videos', [])):
        if ('pexels', v['id']) in exclus or v['duration'] < 3:
            continue
        fs = [f for f in v['video_files'] if f.get('file_type') == 'video/mp4' and (f.get('height') or 0) > (f.get('width') or 0)]
        fs = sorted(fs, key=lambda f: abs((f.get('width') or 0) - 1080))
        if fs:
            titre = v['url'].rstrip('/').split('/')[-1]
            cands.append((score(titre, q), -rang, {'source': 'pexels', 'id': v['id'], 'page': v['url'], 'auteur': v['user']['name'],
                                                  'titre': titre, 'mp4': fs[0]['link'], 'duree': v['duration']}))
    if cands:
        return max(cands, key=lambda c: (c[0], c[1]))[2]


def pixabay(q, cle, exclus):
    d = get(f"https://pixabay.com/api/videos/?key={cle}&q={urllib.parse.quote(q)}&per_page=30&safesearch=true")
    for v in d.get('hits', []):
        if ('pixabay', v['id']) in exclus or v['duration'] < 3:
            continue
        for t in ('large', 'medium'):
            f = v['videos'].get(t) or {}
            if f.get('url') and f.get('height', 0) > f.get('width', 1):
                return {'source': 'pixabay', 'id': v['id'], 'page': v['pageURL'], 'auteur': v['user'],
                        'titre': v['pageURL'].rstrip('/').split('/')[-1], 'mp4': f['url'], 'duree': v['duration']}


def choisir(reel):
    e = env(); exclus = deja_utilises(); out = []
    for i, p in enumerate(reel['plans'], 1):
        q = p['recherche']; c = None
        for qq in (q, ' '.join(q.split()[:2]), q.split()[0] + ' cooking', 'healthy cooking kitchen'):
            c = pexels(qq, e['PEXELS_API_KEY'].strip(), exclus) or pixabay(qq, e['PIXABAY_API_KEY'].strip(), exclus)
            if c:
                c['requete'] = qq; break
        if not c:
            sys.exit(f'Aucun clip libre pour le plan {i} « {q} »')
        exclus.add((c['source'], c['id'])); c['page_canva'] = i; out.append(c)
        print(f"  plan {i}: {c['source']} {c['id']} ({c['requete']}) {c['duree']} s")
    return out


def police(taille, poids=800):
    f = ImageFont.truetype(str(FONTS / 'Montserrat.ttf'), taille)
    try:
        f.set_variation_by_axes([poids])
    except Exception:
        pass
    return f


def lignes(d, texte, f, largeur):
    out, l = [], ''
    for m in texte.split():
        e = (l + ' ' + m).strip()
        if d.textlength(e, font=f) <= largeur:
            l = e
        else:
            out.append(l); l = m
    return out + [l]


def calque(p, macros, chemin):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    style, texte = p['style'], p['texte']
    if style == 'accroche':
        f = police(96, 900); ls = lignes(d, texte.upper(), f, W - 140); y = 520
        for l in ls:
            w = d.textlength(l, font=f)
            d.rectangle(((W - w) / 2 - 24, y - 10, (W + w) / 2 + 24, y + 112), fill=NOIR)
            d.text((W / 2, y), l, font=f, fill=BLANC, anchor='ma'); y += 122
    elif style == 'macros':
        f = police(84, 900); ls = [f"{macros['proteines']}g PROTEIN", f"{macros['calories']} CALORIES"]; y = 760
        for l in ls:
            w = d.textlength(l, font=f)
            d.rounded_rectangle(((W - w) / 2 - 36, y - 18, (W + w) / 2 + 36, y + 100), radius=24, fill=JAUNE)
            d.text((W / 2, y), l, font=f, fill=NOIR, anchor='ma'); y += 128
        d.text((W / 2, y + 10), 'per serving • USDA data', font=police(40, 600), fill=BLANC, anchor='ma',
               stroke_width=4, stroke_fill=NOIR)
    elif style == 'cta':
        f = police(72, 900); ls = lignes(d, texte, f, W - 200); y = 1050
        for l in ls:
            w = d.textlength(l, font=f)
            d.rounded_rectangle(((W - w) / 2 - 36, y - 16, (W + w) / 2 + 36, y + 92), radius=22, fill=JAUNE)
            d.text((W / 2, y), l, font=f, fill=NOIR, anchor='ma'); y += 120
    elif style == 'muscles':
        noms = [m.strip() for m in texte.split(':', 1)[-1].split('•')]
        d.rounded_rectangle((W / 2 - 330, 640, W / 2 + 330, 740), radius=22, fill=JAUNE)
        d.text((W / 2, 660), 'MUSCLES WORKED', font=police(60, 900), fill=NOIR, anchor='ma')
        y = 790; f = police(66, 800)
        for nm in noms:
            w = d.textlength(nm.upper(), font=f)
            d.rounded_rectangle(((W - w) / 2 - 30, y - 14, (W + w) / 2 + 30, y + 86), radius=20, fill=(0, 0, 0, 200))
            d.text((W / 2, y), nm.upper(), font=f, fill=BLANC, anchor='ma'); y += 118
    else:  # étape
        f = police(70, 800); ls = lignes(d, texte, f, W - 200); y = 1180
        hb = len(ls) * 90 + 40
        larg = max(d.textlength(l, font=f) for l in ls)
        d.rounded_rectangle(((W - larg) / 2 - 40, y - 24, (W + larg) / 2 + 40, y - 24 + hb), radius=24, fill=(0, 0, 0, 200))
        for l in ls:
            d.text((W / 2, y), l, font=f, fill=BLANC, anchor='ma'); y += 90
    img.save(chemin)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-1500:])
    return r.stdout


def duree(f):
    return float(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)]))


def main():
    chemin = Path(sys.argv[1]); reel = json.load(open(chemin)); slug = reel['slug']
    macros = json.load(open(ROOT / reel['recette']))['annonce'] if reel.get('recette') else {}
    voix = ROOT / 'entrees' / slug / 'voix.mp3'
    if not voix.exists():
        sys.exit(f'Voix absente : {voix} (python outils/voix-chatterbox.py {chemin})')
    reg = json.load(open(REG)) if REG.exists() else {}
    if '--remplacer' in sys.argv and slug in reg:
        i = sys.argv.index('--remplacer'); n = int(sys.argv[i + 1]); q = sys.argv[i + 2]; e = env()
        c = pexels(q, e['PEXELS_API_KEY'].strip(), deja_utilises()) or pixabay(q, e['PIXABAY_API_KEY'].strip(), deja_utilises())
        if not c:
            sys.exit(f'Aucun clip libre pour « {q} »')
        c['requete'] = q; c['page_canva'] = n; reg[slug]['clips'][n - 1] = c
        json.dump(reg, open(REG, 'w'), indent=1, ensure_ascii=False)
        print(f"  plan {n} remplacé : {c['source']} {c['id']} ({q})")
    if slug in reg and '--rechoisir' not in sys.argv:
        clips = reg[slug]['clips']; print('clips déjà choisis (registre)')
    else:
        reg.pop(slug, None); json.dump(reg, open(REG, 'w'), indent=1, ensure_ascii=False)
        clips = choisir(reel)
    stock = ROOT / 'stock' / slug; stock.mkdir(parents=True, exist_ok=True)
    dv = duree(voix); plans = reel['plans']
    cible = dv + 1.0
    if reel.get('type_contenu') == 'exercice':
        cible = max(cible, 30.0)  # format exercice : 30 s minimum
    k = cible / sum(p['duree'] for p in plans)
    tmp = Path(tempfile.mkdtemp())
    segs = []
    for i, (p, c) in enumerate(zip(plans, clips), 1):
        src = stock / f"{i}-{c['source']}-{c['id']}.mp4"
        if not src.exists():
            telecharger(c['mp4'], src)
        d = round(p['duree'] * k, 2)
        png = tmp / f'{i}.png'; calque(p, macros, png)
        sens = 1 if i % 2 else -1
        SW, SH = 1210, 2150
        vf = (f"[0:v]scale={SW}:{SH}:force_original_aspect_ratio=increase,"
              f"crop={SW}:{SH},"
              f"crop={W}:{H}:(iw-{W})/2+{sens}*(iw-{W})/2*(t/{d}-0.5):(ih-{H})/2,"
              f"eq=saturation=1.15:contrast=1.05,fps=30,setsar=1[v];[v][1:v]overlay=0:0,format=yuv420p")
        seg = tmp / f'{i}.mp4'
        run(['ffmpeg', '-y', '-v', 'error', '-stream_loop', '-1', '-ss', '0.3', '-i', str(src), '-i', str(png),
             '-t', str(d), '-filter_complex', vf, '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', str(seg)])
        segs.append(seg)
    (tmp / 'liste.txt').write_text(''.join(f"file '{s}'\n" for s in segs))
    out = ROOT / 'out' / 'final' / f'{slug}.mp4'; out.parent.mkdir(parents=True, exist_ok=True)
    total = sum(round(p['duree'] * k, 2) for p in plans)
    run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', str(tmp / 'liste.txt'), '-i', str(voix),
         '-filter_complex', f'[1:a]apad,afade=t=out:st={total - 0.6}:d=0.6[a]', '-map', '0:v', '-map', '[a]',
         '-t', str(total), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', str(out)])
    reg = json.load(open(REG)) if REG.exists() else {}
    reg[slug] = {'mode': 'auto', 'clips': [{kk: c[kk] for kk in ('page_canva', 'source', 'id', 'auteur', 'page', 'titre', 'mp4', 'duree') if kk in c} for c in clips]}
    json.dump(reg, open(REG, 'w'), indent=1, ensure_ascii=False)
    print(f'✔ {out.relative_to(ROOT)} — {total:.1f} s, voix {dv:.1f} s')


if __name__ == '__main__':
    main()
