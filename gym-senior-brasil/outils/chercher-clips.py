#!/usr/bin/env python3
"""Cherche des clips libres 16:9 (Pexels puis Pixabay) pour une liste de requêtes, en excluant tous les clips
déjà utilisés (registres de toutes les chaînes), et fait une planche de vignettes par requête.

  python3 outils/chercher-clips.py videos/<slug>/recherches.json   → videos/<slug>/candidats/<n>.jpg + candidats.json
"""
import json, sys, urllib.parse, urllib.request, io
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.parent
ENV = REPO / 'autovid-senior' / 'facebook' / '.env'
REGISTRES = [ROOT / 'donnees' / 'clips-utilises.json',
             REPO / 'autovid-senior' / 'facebook' / 'donnees' / 'stock-utilises.json',
             REPO / 'autovid-facebook' / 'donnees' / 'stock-utilises.json']


def env():
    return dict(l.split('=', 1) for l in ENV.read_text().splitlines() if '=' in l and not l.startswith('#'))


def get(url, h=None, brut=False):
    r = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (gym-senior-brasil)', **(h or {})})
    d = urllib.request.urlopen(r, timeout=40).read()
    return d if brut else json.loads(d)


def utilises():
    u = set()
    for reg in REGISTRES:
        if reg.exists():
            for v in json.load(open(reg)).values():
                for c in v.get('clips', []):
                    u.add((c['source'], int(c['id'])))
    return u


def pexels(q, cle, n):
    d = get(f"https://api.pexels.com/videos/search?query={urllib.parse.quote(q)}&orientation=landscape&per_page={n}", {'Authorization': cle})
    out = []
    for v in d.get('videos', []):
        fs = sorted([f for f in v['video_files'] if f.get('file_type') == 'video/mp4' and (f.get('width') or 0) >= 1280],
                    key=lambda f: abs((f.get('width') or 0) - 1920))
        if fs:
            out.append({'source': 'pexels', 'id': v['id'], 'page': v['url'], 'auteur': v['user']['name'],
                        'titre': v['url'].rstrip('/').split('/')[-1], 'mp4': fs[0]['link'], 'duree': v['duration'],
                        'vignettes': [p['picture'] for p in v.get('video_pictures', [])][::3][:4]})
    return out


def pixabay(q, cle, n):
    d = get(f"https://pixabay.com/api/videos/?key={cle}&q={urllib.parse.quote(q)}&per_page={max(n,3)}&safesearch=true")
    out = []
    for v in d.get('hits', []):
        f = v['videos'].get('large') or v['videos'].get('medium') or {}
        if f.get('url') and f.get('width', 0) > f.get('height', 1):
            out.append({'source': 'pixabay', 'id': v['id'], 'page': v['pageURL'], 'auteur': v['user'],
                        'titre': v['pageURL'].rstrip('/').split('/')[-2] if v['pageURL'].endswith('/') else v['pageURL'].split('/')[-1],
                        'mp4': f['url'], 'duree': v['duration'], 'vignettes': [f.get('thumbnail')] if f.get('thumbnail') else []})
    return out


def planche(cands, chemin):
    W, h = 4 * 240, 135
    img = Image.new('RGB', (W, max(1, len(cands)) * (h + 22)), 'white'); d = ImageDraw.Draw(img)
    for i, c in enumerate(cands):
        y = i * (h + 22)
        d.text((4, y + 2), f"#{i} {c['source']} {c['id']} {c['duree']}s {c['titre'][:90]}", fill='black')
        for j, u in enumerate(c['vignettes'][:4]):
            try:
                im = Image.open(io.BytesIO(get(u, brut=True))).convert('RGB'); im.thumbnail((240, h))
                img.paste(im, (j * 240, y + 20))
            except Exception:
                pass
    img.save(chemin, quality=80)


def main():
    f = Path(sys.argv[1]); spec = json.load(open(f)); e = env(); deja = utilises()
    dos = f.parent / 'candidats'; dos.mkdir(exist_ok=True); tout = {}
    for cle_req, qs in spec.items():
        cands, vus = [], set()
        for q in qs:
            for c in pexels(q, e['PEXELS_API_KEY'].strip(), 12) + pixabay(q, e['PIXABAY_API_KEY'].strip(), 6):
                k = (c['source'], int(c['id']))
                if k in deja or k in vus:
                    continue
                vus.add(k); c['requete'] = q; cands.append(c)
        cands = cands[:14]; tout[cle_req] = cands
        planche(cands, dos / f'{cle_req}.jpg')
        print(f'{cle_req}: {len(cands)} candidats')
    json.dump(tout, open(f.parent / 'candidats.json', 'w'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    main()
