#!/usr/bin/env python3
"""Auto Video Senior (US) — générateur de séances de gym douce pour YouTube.

Commandes :
  plan    --minutes 10|20|30 --focus balance|strength|mobility --out sessions/x.json
  check   sessions/x.json              timeline, durée totale, avertissements
  still   sessions/x.json --at 12.5    image de contrôle (coach + habillage)
  verifier sessions/x.json             marges, chevauchements, tailles, contraste (WCAG)
  render  sessions/x.json [--preview] [--alpha] [--until S]
          → out/<slug>/<slug>.mp4, youtube/, capcut/

Style (kit « Gym Douce Senior ») : coach plein écran, textes posés sur la vidéo avec
un halo doux, sans cadre ; chronomètre calculé depuis les heures de début/fin de chaque
segment, jamais par un minuteur indépendant.
"""
import argparse
import csv
import hashlib
import json
import math
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent


# ---------------------------------------------------------------- configuration

def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


class Brand:
    def __init__(self, path=ROOT / "config" / "brand.json"):
        self.cfg = load_json(path)
        self.W, self.H = self.cfg["resolution"]
        self.fps = self.cfg["fps"]
        self.c = {k: hex_rgb(v) for k, v in self.cfg["colors"].items()}
        self.copy = self.cfg["copy"]
        self.anim = self.cfg["animation"]
        self.layout = self.cfg["layout"]
        self._fonts = {}

    def font(self, role, size):
        key = (role, size)
        if key not in self._fonts:
            path, weight = self.cfg["fonts"][role]
            f = ImageFont.truetype(str(ROOT / path), size)
            try:
                f.set_variation_by_name(weight)
            except (OSError, ValueError):
                pass  # police statique : la graisse est celle du fichier
            self._fonts[key] = f
        return self._fonts[key]


# ---------------------------------------------------------------- timeline

def build_timeline(session, brand):
    """Ajoute start/end, numéro d'exercice et exercice suivant à chaque segment."""
    t = 0.0
    segs = []
    total_ex = sum(1 for s in session["segments"] if s["type"] == "exercise")
    n = 0
    for s in session["segments"]:
        s = dict(s)
        if s["type"] == "exercise":
            n += 1
        s["index"] = n
        s["total"] = total_ex
        s["start"], s["end"] = t, t + float(s["duration"])
        t = s["end"]
        segs.append(s)
    for i, s in enumerate(segs):
        s["next"] = next((x for x in segs[i + 1:] if x["type"] == "exercise"), None)
    return segs, t


def say_lines(seg, brand):
    """Lignes de voix off d'un segment : [(début absolu, texte)]."""
    off = brand.cfg["voice"]["offset"]
    say = seg.get("say")
    if seg["type"] == "intro" and not say:
        c = brand.copy
        say = [{"at": 0.2, "text": " ".join(c["intro_lines"])}, {"at": 4.5, "text": c["intro_chair"]}]
    if seg["type"] == "outro" and not say:
        c = brand.copy
        say = [{"at": 0.3, "text": f'{c["outro_title"]} {c["outro_line"]}'}]
    if not say:
        return []
    if isinstance(say, str):
        say = [{"at": off, "text": say}]
    return [(seg["start"] + float(x.get("at", off)), x["text"]) for x in say]


def fmt_ts(t, srt=False):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}" if srt else (f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}")


# ---------------------------------------------------------------- éléments graphiques

class Element:
    """Image RGBA (float32, alpha non prémultiplié) + position du coin haut-gauche."""

    def __init__(self, arr, x, y, meta=None):
        self.arr, self.x, self.y = arr, int(round(x)), int(round(y))
        # meta : {"texte", "taille", "couleur", "fond", "pad"} pour la vérification de placement et de contraste.
        self.meta = meta


def glisse(e, a, dx=0, dy=40, entree=True):
    """Le texte arrive en glissant pendant son fondu d'entrée (dy px vers le haut, dx vers la gauche) ;
    il sort en fondu sur place (entree=False)."""
    if not entree:
        return e
    return Element(e.arr, e.x + (1 - a) * dx, e.y + (1 - a) * dy, e.meta)


_cache = {}


def text_block(brand, text, role, size, color, max_w=None, halo=True, line_gap=1.18, align="center"):
    key = ("txt", text, role, size, color, max_w, halo, align)
    if key in _cache:
        return _cache[key]
    font = brand.font(role, size)
    words, lines = text.split(), []
    for w in words:
        if lines and max_w and font.getlength(lines[-1] + " " + w) <= max_w:
            lines[-1] += " " + w
        elif lines and not max_w:
            lines[-1] += " " + w
        else:
            lines.append(w)
    asc, desc = font.getmetrics()
    lh = int((asc + desc) * line_gap)
    tw = int(max(font.getlength(l) for l in lines)) if lines else 1
    pad = 30 if halo else 4
    W, H = tw + 2 * pad, lh * len(lines) + 2 * pad
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask)
    for i, l in enumerate(lines):
        lw = font.getlength(l)
        x = pad + {"center": (tw - lw) / 2, "left": 0, "right": tw - lw}[align]
        d.text((x, pad + i * lh), l, font=font, fill=255)
    out = np.zeros((H, W, 4), np.float32)
    m = np.asarray(mask, np.float32) / 255.0
    if halo:
        # Halo doux couleur beige au lieu d'un rectangle (règle 6 du kit).
        h = np.asarray(mask.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(14)), np.float32) / 255.0
        h = np.clip(h * 0.75, 0, 0.75)
        # Texte clair (sur fond sombre) : halo sombre ; texte olive : halo beige.
        light = color == brand.c["white"]
        out[..., :3] = np.array((36, 48, 40) if light else brand.c["beige"], np.float32) / 255.0
        out[..., 3] = h * (0.8 if light else 1.0)
    col = np.array(color, np.float32) / 255.0
    a = m + out[..., 3] * (1 - m)
    safe = np.where(a > 0, a, 1)
    out[..., :3] = (col * m[..., None] + out[..., :3] * (out[..., 3] * (1 - m))[..., None]) / safe[..., None]
    out[..., 3] = a
    _cache[key] = (out, pad)
    return out, pad


def place(arr, pad, x, y, anchor):
    """anchor : 'tl' (haut-gauche), 'tr', 'tc' — coordonnées du texte, sans la marge du halo."""
    h, w = arr.shape[:2]
    tw = w - 2 * pad
    if anchor == "tc":
        x -= tw / 2
    elif anchor == "tr":
        x -= tw
    return Element(arr, x - pad, y - pad)


def bar_element(brand, x_center, y, width, progress):
    h = 7
    fw = int(width * max(0.0, min(1.0, progress)))
    key = ("bar", width, fw)  # mis en cache par largeur remplie : images identiques réutilisées
    if key not in _cache:
        img = Image.new("RGBA", (width + 8, h + 8), (*brand.c["white"], 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((4, 4, 4 + width, 4 + h), radius=h // 2, fill=(*brand.c["white"], 150))
        if fw > h:
            d.rounded_rectangle((4, 4, 4 + fw, 4 + h), radius=h // 2, fill=(*brand.c["sage"], 255))
        _cache[key] = np.asarray(img, np.float32) / 255.0
    return Element(_cache[key], x_center - width / 2 - 4, y - 4)


def leaf_icon(brand, size=30):
    key = ("leaf", size)
    if key not in _cache:
        s = size * 4
        img = Image.new("RGBA", (s, s), (*brand.c["sage"], 0))
        d = ImageDraw.Draw(img)
        d.ellipse((s * 0.15, s * 0.05, s * 0.85, s * 0.75), fill=(*brand.c["sage"], 255))
        d.ellipse((s * 0.40, s * -0.20, s * 1.25, s * 0.55), fill=(*brand.c["sage"], 0))
        d.line((s * 0.2, s * 0.95, s * 0.6, s * 0.35), fill=(*brand.c["olive"], 255), width=int(s * 0.06))
        img = img.resize((size, size), Image.LANCZOS)
        _cache[key] = np.asarray(img, np.float32) / 255.0
    return _cache[key]


def dot_icon(color, size=18):
    key = ("dot", color, size)
    if key not in _cache:
        img = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
        ImageDraw.Draw(img).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=(*color, 255))
        _cache[key] = np.asarray(img.resize((size, size), Image.LANCZOS), np.float32) / 255.0
    return _cache[key]


def arrow_element(brand, W, H, spec):
    key = ("arrow", spec["dir"])
    if key not in _cache:
        L, th = 150, 16
        img = Image.new("RGBA", (L + 40, L + 40), (*brand.c["sage"], 0))  # fond transparent de même teinte : pas de liseré sombre au flou
        d = ImageDraw.Draw(img)
        c = (*brand.c["sage"], 235)
        m = (L + 40) // 2
        # Flèche vers le haut, tournée ensuite selon la direction.
        d.line((m, L + 10, m, 50), fill=c, width=th)
        d.polygon([(m, 10), (m - 38, 62), (m + 38, 62)], fill=c)
        rot = {"up": 0, "left": 90, "down": 180, "right": -90}[spec["dir"]]
        img = img.rotate(rot, resample=Image.BICUBIC)
        img = img.filter(ImageFilter.GaussianBlur(0.6))
        _cache[key] = np.asarray(img, np.float32) / 255.0
    arr = _cache[key]
    h, w = arr.shape[:2]
    return Element(arr, spec["x"] * W - w / 2, spec["y"] * H - h / 2, {"fleche": True})  # sur le coach, voulu


def pastel(brand, nom):
    return hex_rgb(brand.cfg.get("pastels", {}).get(nom, "#CDEBD9"))


def ombre_douce(img, decalage=10, flou=22, opacite=0.45):
    """Ajoute une petite ombre floue derrière une image RGBA (comme l'effet « Ombre » de Canva)."""
    m = 2 * flou + decalage
    fond = Image.new("RGBA", (img.width + 2 * m, img.height + 2 * m), (0, 0, 0, 0))
    a = img.split()[3].point(lambda v: int(v * opacite))
    ombre = Image.new("RGBA", img.size, (20, 30, 40, 255))
    ombre.putalpha(a)
    fond.alpha_composite(ombre, (m + decalage, m + decalage))
    fond = fond.filter(ImageFilter.GaussianBlur(flou))
    fond.alpha_composite(img, (m, m))
    return fond, m


def chiffre_element(brand, texte, cx, y, couleur):
    """Gros chiffre style affiche (« 1 IN 4 », « 23% ») : pastel, contour olive fin, ombre douce."""
    key = ("chiffre", texte, couleur)
    if key not in _cache:
        taille = 150
        while taille > 90 and brand.font("title", taille).getlength(texte) > brand.layout["column_width"] + 60:
            taille -= 6  # un chiffre long (« −23% falls ») rétrécit pour rester dans la colonne de texte
        font = brand.font("title", taille)
        w = int(font.getlength(texte)) + 40
        w += 16
        img = Image.new("RGBA", (w, int(taille * 1.4)), (*couleur, 0))
        ImageDraw.Draw(img).text((20, 10), texte, font=font, fill=(*couleur, 255), stroke_width=8,
                                 stroke_fill=(*brand.c["olive_fonce"], 255))
        img, m = ombre_douce(img, 12, 18, 0.5)
        _cache[key] = (np.asarray(img, np.float32) / 255.0, m)
    arr, m = _cache[key]
    w = arr.shape[1] - 2 * m
    M = brand.layout["safe_margin"]
    x = min(max(cx - w / 2, M), brand.W - M - w)  # reste dans la marge de sécurité
    return Element(arr, x - m, y - m, {"texte": texte, "taille": 150, "couleur": couleur,
                                       "fond_fixe": brand.c["olive_fonce"], "pad": m})


def encart_element(brand, texte, source, position, couleur):
    """Encart de donnée temporaire : carte pastel arrondie, texte olive, source en petit, ombre douce."""
    key = ("encart", texte, source, couleur)
    if key not in _cache:
        f1, f2 = brand.font("instruction", 38), brand.font("instruction", 26)
        lignes, maxw = [], 620
        for mot in texte.split():
            if lignes and f1.getlength(lignes[-1] + " " + mot) <= maxw:
                lignes[-1] += " " + mot
            else:
                lignes.append(mot)
        lh = 50
        w = int(max([f1.getlength(l) for l in lignes] + [f2.getlength(source)])) + 64
        h = lh * len(lignes) + (44 if source else 0) + 48
        img = Image.new("RGBA", (w, h), (*couleur, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((0, 0, w - 1, h - 1), radius=26, fill=(*couleur, 242))
        for i, l in enumerate(lignes):
            d.text((32, 24 + i * lh), l, font=f1, fill=(*brand.c["olive_fonce"], 255))
        if source:
            d.text((32, 24 + len(lignes) * lh + 8), source, font=f2, fill=(*brand.c["olive_fonce"], 255))
        img, m = ombre_douce(img, 8, 20, 0.35)
        _cache[key] = (np.asarray(img, np.float32) / 255.0, m, w, h)
    arr, m, w, h = _cache[key]
    M = brand.layout["safe_margin"]
    x = {"bas-gauche": M, "haut-gauche": M, "bas-droite": brand.W - M - w, "haut-droite": brand.W - M - w}[position]
    y = brand.H - M - h - 60 if position.startswith("bas") else M + 60
    return Element(arr, x - m, y - m, {"texte": texte, "taille": 38, "couleur": brand.c["olive_fonce"], "fond_fixe": couleur, "pad": m})


def anatomie_element(brand, spec):
    """Visuel d'anatomie (image Flow/Canva) en incrustation : coins arrondis, ombre douce, côté opposé au coach."""
    key = ("anatomie", spec["image"], spec.get("hauteur", 0.55))
    if key not in _cache:
        src = Image.open(ROOT / spec["image"]).convert("RGBA")
        h = int(brand.H * float(spec.get("hauteur", 0.55)))
        img = src.resize((int(src.width * h / src.height), h), Image.LANCZOS)
        masque = Image.new("L", img.size, 0)
        ImageDraw.Draw(masque).rounded_rectangle((0, 0, img.width - 1, img.height - 1), radius=28, fill=255)
        img.putalpha(masque)
        img, m = ombre_douce(img, 10, 24, 0.45)
        _cache[key] = (np.asarray(img, np.float32) / 255.0, m)
    arr, m = _cache[key]
    w, h = arr.shape[1] - 2 * m, arr.shape[0] - 2 * m
    M = brand.layout["safe_margin"]
    x = M if spec.get("cote", "gauche") == "gauche" else brand.W - M - w
    y = (brand.H - h) // 2
    return Element(arr, x - m, y - m, {"image": spec["image"], "pad": m})


def fade(t, t0, t1, fin, fout):
    """Opacité : fondu d'entrée sur fin s après t0, de sortie sur fout s avant t1."""
    if t < t0 or t >= t1:
        return 0.0
    a = 1.0
    if fin > 0:
        a = min(a, (t - t0) / fin)
    if fout > 0:
        a = min(a, (t1 - t) / fout)
    return max(0.0, min(1.0, a))


# ---------------------------------------------------------------- habillage d'une image

LUMA_W, LUMA_H = 96, 54  # carte de luminosité du décor, une par segment
DARK_BG = 135


def overlay_elements(t, segs, brand, total):
    """Liste (Element, opacité) à l'instant t. Tout est dérivé de start/end des segments."""
    seg = next((s for s in segs if s["start"] <= t < s["end"]), segs[-1])
    W, H = brand.W, brand.H
    M = brand.layout["safe_margin"]
    side = seg.get("text_side", brand.layout["text_side"])
    cx = brand.layout["column_center_x"] if side == "right" else W - brand.layout["column_center_x"]
    colw = brand.layout["column_width"]
    an = brand.anim
    els = []
    s0, s1 = seg["start"], seg["end"]
    loc = t - s0
    luma = seg.get("_luma")

    def T(text, role, size, x, y, anchor, max_w=None, grey=False):
        """Texte posé sur la vidéo : olive sur décor clair, blanc sur décor sombre (règle du kit).

        Le ton est choisi pour chaque texte d'après le décor juste derrière lui ;
        "text_tone": "light" | "dark" sur un segment force le choix.
        """
        dark = (brand.c["warm_grey"] if grey else brand.c[brand.layout.get("couleur_texte_sur_clair", "olive")])
        light = ((226, 232, 226) if grey else brand.c["white"])
        e = place(*text_block(brand, text, role, size, dark, max_w=max_w), x, y, anchor)
        tone = seg.get("text_tone")
        if tone is None and luma is not None:
            h, w = e.arr.shape[:2]
            x0, y0 = max(0, e.x * LUMA_W // W), max(0, e.y * LUMA_H // H)
            x1, y1 = min(LUMA_W, (e.x + w) * LUMA_W // W + 1), min(LUMA_H, (e.y + h) * LUMA_H // H + 1)
            tone = "light" if luma[y0:y1, x0:x1].mean() < DARK_BG else "dark"
        couleur = dark
        if tone == "light":
            e = place(*text_block(brand, text, role, size, light, max_w=max_w), x, y, anchor)
            couleur = light
        e.meta = {"texte": text, "taille": size, "couleur": couleur, "halo": (36, 48, 40) if couleur == brand.c["white"] else brand.c["beige"],
                  "pad": 30}
        return e

    def extras():
        """Éléments ajoutés à n'importe quel segment : textes animés, encarts de données, anatomie."""
        out = []
        for k, tx in enumerate(seg.get("textes", [])):
            at, du = s0 + float(tx.get("at", 0)), float(tx.get("duree", 2.5))
            a = fade(t, at, at + du, 0.45, 0.4)
            if a <= 0:
                continue
            style = tx.get("style", "ligne")
            taille = {"titre": 72, "chiffre": 150, "ligne": 50, "petit": 38}[style]
            role = "timer" if style == "chiffre" else ("title" if style == "titre" else "instruction")
            y = tx.get("y", {"chiffre": 250, "titre": 330, "ligne": 470, "petit": 560}[style])
            if style == "chiffre":
                out.append((chiffre_element(brand, tx["texte"], cx, y, pastel(brand, tx.get("couleur", "vanille"))), a))
            else:
                out.append((glisse(T(tx["texte"], role, taille, cx, y, "tc", colw), a, entree=t < at + du / 2), a))
        for f in seg.get("faits", []):
            at, du = s0 + float(f.get("at", 0.5)), float(f.get("duree", 3.0))
            a = fade(t, at, at + du, 0.45, 0.4)
            if a > 0:
                out.append((glisse(encart_element(brand, f["texte"], f.get("source", ""), f.get("position", "bas-gauche"),
                                                  pastel(brand, f.get("couleur", "menthe"))), a, dx=-60, dy=0, entree=t < at + du / 2), a))
        an_ = seg.get("anatomie")
        if an_:
            at, du = s0 + float(an_.get("at", 0.5)), float(an_.get("duree", 4.0))
            a = fade(t, at, at + du, 0.5, 0.5)
            if a > 0:
                out.append((glisse(anatomie_element(brand, an_), a, dy=0, dx=50 if an_.get("cote", "gauche") == "droite" else -50,
                                   entree=t < at + du / 2), a))
        return out

    if seg["type"] == "intro":
        if seg.get("textes") or seg.get("faits") or seg.get("anatomie"):
            return extras()  # intro écrite par monteur-intro : peur → données → solution
        f = an["intro_fade"]
        a = fade(t, s0, s0 + 1.9, f, f)
        els.append((glisse(T(brand.cfg["name"], "title", 74, cx, 300, "tc", colw), a), a))
        promise = seg.get("promise") or ""
        if promise:
            a = fade(t, s0 + 1.5, s0 + 4.6, f, f)
            els.append((glisse(T(promise, "title", 60, cx, 360, "tc", colw), a), a))
        chair = seg.get("chair_line", brand.copy["intro_chair"])
        a = fade(t, s0 + 4.5, s1, f, f)
        els.append((glisse(T(chair, "instruction", 44, cx, 400, "tc", colw), a), a))
        return els

    if seg["type"] == "outro":
        f = an["intro_fade"]
        a = fade(t, s0, s1, f, 0.8)
        els.append((T(brand.copy["outro_title"], "title", 80, cx, 330, "tc"), a))
        els.append((T(brand.copy["outro_line"], "instruction", 46, cx, 440, "tc", colw), a))
        els.append((T(brand.copy["subscribe"], "instruction", 38, W - M, H - M - 46, "tr"), fade(t, s0 + 1.5, s1, f, 0.8)))
        return els + extras()

    # Repères discrets permanents pendant la séance (pas de cadre).
    marque = T(brand.cfg["name"].upper(), "title", 28, M, M, "tl")
    marque.meta["marque"] = True  # petit nom de chaîne (charte) : exempté de la taille minimale
    els.append((marque, 0.9))
    num = seg["index"] if seg["type"] == "exercise" else (seg["next"]["index"] if seg["next"] else seg["index"])
    els.append((T(f'{num:02d} / {seg["total"]:02d}', "timer", 38, W - M, M, "tr"), 0.85))

    rest = seg["type"] == "rest"
    f = an["rest_fade"] if rest else an["title_fade"]
    a = fade(t, s0, s1, f, f)
    title = brand.copy["rest_title"] if rest else seg["name"].upper()
    els.append((T(title, "title", 54, cx, 300, "tc", colw), a))

    if seg.get("reps"):
        k = min(seg["reps"], int(loc / seg["duration"] * seg["reps"]) + 1)
        counter, csize = f'{k:02d}/{seg["reps"]:02d}', 130  # plus large que mm:ss : police réduite
    else:
        remaining = max(0, math.ceil(s1 - t - 1e-6))
        counter, csize = f"{remaining // 60:02d}:{remaining % 60:02d}", 150
    els.append((T(counter, "timer", csize, cx, 370 + (150 - csize) // 2, "tc"), a))
    els.append((bar_element(brand, cx, 560, 400, loc / seg["duration"]), a))
    if seg.get("instruction"):
        els.append((T(seg["instruction"], "instruction", 42, cx, 600, "tc", colw), a))
    if rest and seg["next"]:
        nxt = brand.copy["next"].format(name=seg["next"]["name"])
        els.append((T(nxt, "instruction", 38, cx, 730, "tc", colw, grey=True), fade(t, s0 + 1.0, s1, f, f)))

    # Encouragement / conseil en bas, sans bandeau.
    cue = seg.get("cue")
    if seg.get("safety"):
        e = T(brand.copy["safety"], "instruction", 38, W - M, H - M - 100, "tr", 720)
        ca = fade(t, s0 + (1.0 if rest else 2.0), s1, 0.5, 0.5)
        els.append((e, ca))
        els.append((Element(dot_icon(brand.c["soft_yellow"], 18), e.x - 6, e.y + 41), ca))
    elif cue:
        e = T(cue, "instruction", 38, W - M, H - M - 46, "tr", 720)
        ca = fade(t, s0 + 2.0, s1, 0.5, 0.5)
        els.append((e, ca))
        els.append((Element(leaf_icon(brand, 32), e.x - 14, e.y + 34), ca))

    arrow = seg.get("arrow")
    if arrow:
        at = s0 + float(arrow.get("at", 2.0))
        els.append((arrow_element(brand, W, H, arrow), fade(t, at, at + an["arrow_seconds"], 0.25, 0.25)))
    return els + extras()


def attach_luma(seg, gray_small):
    """gray_small : image en niveaux de gris LUMA_W×LUMA_H du décor au milieu du segment."""
    seg["_luma"] = np.asarray(gray_small, np.float32).reshape(LUMA_H, LUMA_W)


def compose(els, W, H):
    """Superpose les éléments (alpha 'over') sur un calque transparent → uint8 RGBA.

    Le calcul flottant ne porte que sur la zone de chaque élément, pas sur l'image entière.
    """
    canvas = np.zeros((H, W, 4), np.uint8)
    for e, op in els:
        if op <= 0:
            continue
        h, w = e.arr.shape[:2]
        x0, y0 = max(e.x, 0), max(e.y, 0)
        x1, y1 = min(e.x + w, W), min(e.y + h, H)
        if x1 <= x0 or y1 <= y0:
            continue
        src = e.arr[y0 - e.y:y1 - e.y, x0 - e.x:x1 - e.x]
        dst = canvas[y0:y1, x0:x1].astype(np.float32) / 255.0
        sa = src[..., 3:4] * op
        da = dst[..., 3:4]
        oa = sa + da * (1 - sa)
        safe = np.where(oa > 0, oa, 1)
        rgb = (src[..., :3] * sa + dst[..., :3] * da * (1 - sa)) / safe
        canvas[y0:y1, x0:x1] = (np.concatenate([rgb, oa], axis=-1) * 255 + 0.5).astype(np.uint8)
    return canvas


# ---------------------------------------------------------------- coach, audio

def placeholder_coach(brand, path):
    """Fond doux + silhouette, quand aucune vidéo du coach n'est fournie."""
    W, H = brand.W, brand.H
    img = Image.new("RGB", (W, H), brand.c["beige"])
    d = ImageDraw.Draw(img)
    top, bottom = np.array((252, 251, 247)), np.array(brand.c["beige"]) * 0.97
    for y in range(H):
        d.line((0, y, W, y), fill=tuple(int(v) for v in top + (bottom - top) * (y / H)))
    d.rectangle((0, int(H * 0.82), W, H), fill=(226, 214, 196))
    x = int(W * 0.36)
    sil = (*brand.c["warm_grey"],)
    d.ellipse((x - 55, 170, x + 55, 290), fill=sil)
    d.rounded_rectangle((x - 95, 300, x + 95, 610), radius=60, fill=sil)
    d.rounded_rectangle((x - 80, 590, x - 15, 900), radius=30, fill=sil)
    d.rounded_rectangle((x + 15, 590, x + 80, 900), radius=30, fill=sil)
    d.text((x - 90, 940), "COACH", font=brand.font("instruction", 34), fill=brand.c["warm_grey"])
    img.save(path)
    return path


def is_image(p):
    return Path(p).suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}


# ---------------------------------------------------------------- corps complet
# Règle : le coach est TOUJOURS visible en entier (de la tête aux pieds).
#  - cadrage « complet » (défaut) : une vidéo qui n'est pas en 16:9 est posée entière sur une copie floutée
#    d'elle-même, jamais recadrée ; « remplir » (recadrage) seulement si "cadrage": "remplir" est demandé ;
#  - le zoom est limité automatiquement pour que le corps reste entier dans l'image ;
#  - verifier signale un corps qui touche le bord de l'image (tête, pieds ou bras coupés).

def dims(src):
    if is_image(src):
        with Image.open(src) as im:
            return im.size
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0:s=x", str(src)], capture_output=True, text=True, check=True)
    w, h = r.stdout.strip().splitlines()[0].split("x")
    return int(w), int(h)


def cadrage(seg, session, brand, src):
    c = seg.get("cadrage") or session.get("cadrage") or brand.layout.get("cadrage", "complet")
    if c == "complet":
        w, h = dims(src)
        if abs(w / h - brand.W / brand.H) < 0.02:
            return "remplir"  # déjà en 16:9 : rien n'est coupé
    return c


def filtre_cadre(i, brand, mode):
    W, H = brand.W, brand.H
    if mode == "remplir":
        return f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
    return (f"[{i}:v]split[f{i}][b{i}];[b{i}]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"gblur=sigma=40,eq=brightness=-0.04[bb{i}];[f{i}]scale={W}:{H}:force_original_aspect_ratio=decrease[ff{i}];"
            f"[bb{i}][ff{i}]overlay=(W-w)/2:(H-h)/2,")


def cadre_image(im, brand, mode):
    """Même cadrage que le rendu, pour les images de contrôle."""
    W, H = brand.W, brand.H
    im = im.convert("RGB")
    k = max(W / im.width, H / im.height)
    fond = im.resize((math.ceil(im.width * k), math.ceil(im.height * k)))
    fond = fond.crop(((fond.width - W) // 2, (fond.height - H) // 2, (fond.width - W) // 2 + W, (fond.height - H) // 2 + H))
    if mode == "remplir":
        return fond
    fond = fond.filter(ImageFilter.GaussianBlur(40)).point(lambda v: int(v * 0.92))
    k = min(W / im.width, H / im.height)
    fg = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    fond.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
    return fond


_corps = {}


def boite_corps(seg, session, brand, work):
    """Boîte du corps entier [x0, y0, x1, y1] en fractions de l'image 16:9, et sa provenance.

    Ordre : "zone_coach" de la séance ou du segment → détection du mouvement dans la vidéo du coach
    (caméra fixe : ce qui bouge = le coach) → valeur par défaut (moitié opposée au texte)."""
    z = seg.get("zone_coach") or session.get("zone_coach")
    if z:
        return list(map(float, z)), "déclarée"
    src = seg.get("_coach")
    if src and not is_image(src):
        mode = cadrage(seg, session, brand, src)
        key = (str(src), Path(src).stat().st_mtime, mode)
        if key not in _corps:
            _corps[key] = detecter_corps(src, mode, seg["duration"])
        if _corps[key]:
            return _corps[key], "détectée"
    cote = seg.get("text_side", brand.layout["text_side"])
    return ([0.12, 0.06, 0.50, 0.97] if cote == "right" else [0.50, 0.06, 0.88, 0.97]), "par défaut"


def detecter_corps(src, mode, duree):
    """Ce qui bouge pendant le plan (caméra fixe) = le coach. None si la caméra bouge ou rien ne bouge."""
    w, h = 160, 90
    vf = (f"fps=2,scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},format=gray" if mode == "remplir" else
          f"fps=2,scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,format=gray")
    r = subprocess.run(["ffmpeg", "-v", "error", "-t", f"{min(duree, 40):.1f}", "-i", str(src), "-vf", vf, "-f", "rawvideo", "-"],
                       capture_output=True)
    n = len(r.stdout) // (w * h)
    if n < 4:
        return None
    fr = np.frombuffer(r.stdout[: n * w * h], np.uint8).reshape(n, h, w).astype(np.float32)
    sd = fr.std(0)
    m = sd > max(6.0, 0.25 * sd.max())
    if m.mean() > 0.6 or m.sum() < 20:
        return None  # caméra mobile ou plan fixe : on ne devine pas
    cols, rows = m.sum(0), m.sum(1)

    def bornes(v, n_):
        c = np.cumsum(v) / v.sum()
        return np.searchsorted(c, 0.005) / n_, (np.searchsorted(c, 0.995) + 1) / n_
    x0, x1 = bornes(cols, w)
    y0, y1 = bornes(rows, h)
    return [round(max(0.0, x0 - 0.02), 3), round(max(0.0, y0 - 0.02), 3), round(min(1.0, x1 + 0.02), 3), round(min(1.0, y1 + 0.02), 3)]


def zoom_max(box, vers):
    """Plus fort zoom qui garde la boîte du corps entière dans l'image."""
    vx, vy = vers
    f = 1.0
    while f < 1.5:
        g = f + 0.005
        k = 1 - 1 / g
        if not (box[0] >= k * vx and box[2] <= k * vx + 1 / g and box[1] >= k * vy and box[3] <= k * vy + 1 / g):
            break
        f = g
    return round(f, 3)


def zoom_effectif(seg, session, brand, work, dire=False):
    z = seg.get("zoom")
    if not z:
        return None
    z = dict(z)
    box, origine = boite_corps(seg, session, brand, work)
    fmax = zoom_max(box, z.get("vers", [0.5, 0.5]))
    a = max(float(z.get("de", 1.0)), float(z.get("a", 1.08)))
    if a > fmax:
        if dire:
            print(f"  corps complet : zoom de « {seg.get('name') or seg['type']} » limité à {fmax:.3f} (au lieu de {a}), "
                  f"boîte du corps {origine} {box}")
        z["a"] = min(float(z.get("a", 1.08)), fmax)
        z["de"] = min(float(z.get("de", 1.0)), fmax)
    return z if max(z["a"], z.get("de", 1.0)) > 1.0005 else None


def zoom_filtre(z, dur, brand):
    """Zoom lent (effet Ken Burns) : de z["de"] à z["a"] sur la durée du plan, centré ou vers z["vers"] (x, y en 0–1)."""
    de, a = float(z.get("de", 1.0)), float(z.get("a", 1.08))
    n = max(1, int(dur * brand.fps))
    vx, vy = z.get("vers", [0.5, 0.5])
    return (f"zoompan=z='{de}+({a}-{de})*on/{n}':x='(iw-iw/zoom)*{vx}':y='(ih-ih/zoom)*{vy}'"
            f":d=1:s={brand.W}x{brand.H}:fps={brand.fps},")


def build_coach(segs, session, brand, work, until=None):
    """Concatène les plans du coach (vidéo ou image) en coach.mp4 sans son."""
    placeholder = None
    groups = []  # (source, durée) en regroupant les segments consécutifs de même source
    for s in segs:
        if until is not None and s["start"] >= until:
            break
        dur = s["duration"] if until is None else min(s["end"], until) - s["start"]
        src = s["_coach"]
        if not src:
            placeholder = placeholder or str(placeholder_coach(brand, work / "coach_placeholder.png"))
            src = placeholder
        zo = zoom_effectif(s, session, brand, work, dire=True)
        mode = cadrage(s, session, brand, src)
        src = str(src)
        zoom = json.dumps(zo) if zo else None
        if groups and groups[-1][0] == src and groups[-1][2] == zoom and groups[-1][3] == mode:
            groups[-1][1] += dur
        else:
            groups.append([src, dur, zoom, mode])
    args, filt = [], []
    for i, (src, dur, zoom, mode) in enumerate(groups):
        if is_image(src):
            args += ["-loop", "1", "-framerate", str(brand.fps), "-t", f"{dur:.3f}", "-i", src]
        else:
            args += ["-stream_loop", "-1", "-t", f"{dur:.3f}", "-i", src]
        filt.append(
            filtre_cadre(i, brand, mode)
            + f"fps={brand.fps},setsar=1,"
            + (zoom_filtre(json.loads(zoom), dur, brand) if zoom else "")
            + f"format=yuv420p,trim=duration={dur:.3f},setpts=PTS-STARTPTS[v{i}]"
        )
    filt.append("".join(f"[v{i}]" for i in range(len(groups))) + f"concat=n={len(groups)}:v=1:a=0[out]")
    out = work / "coach.mp4"
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *args, "-filter_complex", ";".join(filt),
         "-map", "[out]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-an", str(out)])
    return out


def probe_duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def tts_file(text, brand, work):
    cmd = brand.cfg["tts"].get("command")
    if not cmd:
        return None
    out = work / "tts" / (hashlib.sha1(text.encode()).hexdigest()[:16] + ".mp3")
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        parts = [p.replace("{text}", text).replace("{out}", str(out)) for p in shlex.split(cmd)]
        run(parts)
    return out


def voice_plan(segs, brand, work, use_tts=True, full_voice=False):
    """[(début, fin, texte, fichier audio ou None)] — sert à la fois à l'audio et au SRT."""
    wps = brand.cfg["voice"]["words_per_second"]
    plan = []
    for s in segs:
        lines = say_lines(s, brand)
        for i, (t0, text) in enumerate(lines):
            audio = None
            if s["_voice"] or full_voice:
                # Voix fournie (un fichier par segment, ou une piste complète) : elle couvre
                # tout le segment ; le texte ne sert plus qu'aux sous-titres.
                audio = s["_voice"] if i == 0 else None
            elif use_tts:
                audio = tts_file(text, brand, work)
            dur = len(text.split()) / wps + 0.4
            if audio and len(lines) == 1:
                dur = probe_duration(audio)
            limit = lines[i + 1][0] if i + 1 < len(lines) else s["end"]
            plan.append((t0, min(t0 + dur, limit), text, audio))
    return plan


SFX_EVENTS = ("exercise_start", "rest_start", "outro")


def sfx_plan(session, segs, brand, end):
    """Effets sonores doux, placés d'après la timeline : jamais de bip à chaque seconde.

    exercise_start : souffle léger au début de chaque exercice (sauf le 1er, qui suit l'intro)
    rest_start     : petite cloche au début d'un repos
    outro          : cloche de fin de séance
    Un fichier entrees/<slug>/sons/<événement>.* remplace le son par défaut ;
    "sfx": false (séance ou segment) coupe, "sfx": "chemin" impose un son sur un segment.
    """
    cfg = brand.cfg.get("sfx", {})
    if not cfg.get("enabled") or session.get("sfx") is False:
        return []
    inbox = session["_inbox"] / "sons"
    sound = {ev: find_media(inbox, ev) or (ROOT / cfg["events"][ev] if cfg["events"].get(ev) else None) for ev in SFX_EVENTS}
    out, first_ex = [], True
    for seg in segs:
        if seg["start"] >= end or seg.get("sfx") is False:
            continue
        ev = {"exercise": "exercise_start", "rest": "rest_start", "outro": "outro"}.get(seg["type"])
        if ev == "exercise_start" and first_ex:
            first_ex = False
            continue
        f = (ROOT / seg["sfx"]) if isinstance(seg.get("sfx"), str) else sound.get(ev)
        if f and Path(f).exists():
            out.append((seg["start"], Path(f), float(cfg.get("volume", 0.35))))
    return out


def build_audio(plan, total, brand, work, full_voice=None, music_file=None, sfx=()):
    args = ["-f", "lavfi", "-t", f"{total:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
    filt, labels, n = [], ["[0:a]"], 1
    for t0, _, _, audio in plan:
        if not audio:
            continue
        args += ["-i", str(audio)]
        ms = int(t0 * 1000)
        filt.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[a{n}]")
        labels.append(f"[a{n}]")
        n += 1
    if full_voice:
        args += ["-i", str(full_voice)]
        filt.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo[a{n}]")
        labels.append(f"[a{n}]")
        n += 1
    for t0, f, vol in sfx:
        args += ["-i", str(f)]
        ms = int(t0 * 1000)
        filt.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol},adelay={ms}|{ms}[a{n}]")
        labels.append(f"[a{n}]")
        n += 1
    music = brand.cfg["music"]
    if music_file:
        args += ["-stream_loop", "-1", "-t", f"{total:.3f}", "-i", str(music_file)]
        filt.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={music['volume']},"
                    f"afade=t=in:d=2,afade=t=out:st={max(0, total - 3):.3f}:d=3[m]")
        labels.append("[m]")
    # Fondu final : la cloche de fin (≈ 4 s) dépasse souvent la dernière image ; pas de coupure sèche.
    fade_end = f"afade=t=out:st={max(0.0, total - 0.8):.3f}:d=0.8"
    # Volume perçu normalisé à -14 LUFS (cible de YouTube), crête ≤ -1,5 dBTP.
    filt.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=first,{fade_end},"
                f"loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=0.89[out]")
    out = work / "audio.m4a"
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *args, "-filter_complex", ";".join(filt),
         "-map", "[out]", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(out)])
    return out


# ---------------------------------------------------------------- sorties YouTube / CapCut

def write_srt(plan, path):
    with open(path, "w", encoding="utf-8") as f:
        for i, (t0, t1, text, _) in enumerate(plan, 1):
            f.write(f"{i}\n{fmt_ts(t0, True)} --> {fmt_ts(t1, True)}\n{text}\n\n")


def chapters(segs, brand):
    """Chapitres YouTube : un par exercice, repos rattachés à l'exercice précédent."""
    out = []
    for s in segs:
        if s["type"] == "intro":
            out.append((0.0, "Welcome"))
        elif s["type"] == "exercise":
            out.append((s["start"], s["name"]))
        elif s["type"] == "outro":
            out.append((s["start"], "Well Done!"))
    # YouTube : premier chapitre à 00:00, chacun d'au moins 10 s. Un chapitre trop court
    # est fusionné avec le suivant (« Welcome & March in Place »), pas supprimé.
    merged = []
    for i, (t, name) in enumerate(out):
        nxt = out[i + 1][0] if i + 1 < len(out) else None
        if merged and merged[-1][2]:
            merged[-1] = (merged[-1][0], f"{merged[-1][1]} & {name}", False)
            continue
        merged.append((t, name, nxt is not None and nxt - t < 10))
    return [(0.0 if i == 0 else t, n) for i, (t, n, _) in enumerate(merged)]


def sound_credits(files):
    """Crédits des sons utilisés : fichier <son>.txt écrit par outils/chercher-sons.py (licences CC-BY…)."""
    seen, out = set(), []
    for f in files:
        txt = Path(f).with_suffix(".txt")
        if f and txt.exists() and txt not in seen:
            seen.add(txt)
            out.append(txt.read_text(encoding="utf-8").strip())
    return out


def write_youtube(session, segs, total, brand, ydir, used_files=()):
    ydir.mkdir(parents=True, exist_ok=True)
    chap = chapters(segs, brand)
    lines = [session.get("title", ""), "", session.get("description", session.get("promise", "")), ""]
    if len(chap) >= 3:
        lines += [f"{fmt_ts(t)} {n}" for t, n in chap] + [""]
    if session.get("sources"):  # chiffres montrés à l'écran : sources obligatoires (agent monteur-intro)
        lines += ["Sources:"] + [f"- {x}" for x in session["sources"]] + [""]
    credits = sound_credits(used_files)
    if credits:
        lines += ["Sounds:"] + [f"- {c}" for c in credits] + [""]
    lines += ["⚠️ " + brand.copy["disclaimer"], "", " ".join(session.get("hashtags", ["#seniorfitness", "#chairexercise", "#gentleworkout"]))]
    (ydir / "description.txt").write_text("\n".join(lines), encoding="utf-8")
    (ydir / "title.txt").write_text(session.get("title", "") + "\n", encoding="utf-8")


def write_capcut_readme(cdir, slug, alpha):
    txt = f"""# Import into CapCut (desktop or web)

CapCut has no public upload API: this folder is prepared so you can drag it into CapCut
(or into CapCut Cloud space) and fine-tune by hand.

| File | Use in CapCut |
|------|---------------|
| `{slug}_final.mp4` | Finished video, ready for YouTube. Import only this if no changes are needed. |
| `{slug}_clean.mp4` | Coach + voice + music, **without** on-screen text. Main track for re-editing. |
| `captions.en.srt` | Captions → *Captions / Text → Import captions* (desktop/web only, UTF-8). You can also run CapCut *Text to speech* on these captions to get a voice-over. |
| `stills/*.png` | Transparent PNG of each segment's text (reference or overlay track). |
| `timeline.csv` | Start/end of every segment, to line up PNGs or cuts. |
"""
    if alpha:
        txt += f"| `{slug}_overlay_alpha.mov` | All text + timers with an alpha channel (QuickTime Animation or ProRes 4444). Place above `{slug}_clean.mp4`. Check transparency with a short test: if the background turns black in your CapCut version, use `{slug}_final.mp4` instead. |\n"
    txt += """
Steps:
1. New project → 16:9 (1920×1080), 30 fps.
2. Import `*_clean.mp4` to the main track (or `*_final.mp4` if you only want to add music/intro).
3. Import `captions.en.srt` (optional — YouTube also accepts the same file as closed captions).
4. Export 1080p, 30 fps, H.264.
"""
    (cdir / "IMPORT_CAPCUT.md").write_text(txt, encoding="utf-8")


# ---------------------------------------------------------------- commandes

def run(cmd, **kw):
    try:
        return subprocess.run(cmd, check=True, **kw)
    except subprocess.CalledProcessError as e:
        sys.exit(f"Échec : {' '.join(map(str, cmd[:6]))}… (code {e.returncode})")


MEDIA = {".mp4", ".mov", ".m4v", ".webm", ".mkv", ".png", ".jpg", ".jpeg", ".webp",
         ".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac"}


def find_media(folder, stem):
    """Premier fichier média de `folder` nommé `stem` (03.mp4, 03.MP3…), sinon None."""
    if folder.is_dir():
        for f in sorted(folder.iterdir()):
            if f.stem.lower() == stem and f.suffix.lower() in MEDIA:
                return f
    return None


def resolve_media(session, segs, brand):
    """Associe à chaque segment son clip du coach et sa voix off.

    Ordre de priorité : chemin écrit dans la séance > dossier d'entrée
    entrees/<slug>/coach|voix/<NN>.* (NN = numéro du segment, 01 = intro)
    > entrees/<slug>/coach/defaut.* > "coach_default" de la séance > silhouette.
    """
    inbox = ROOT / "entrees" / session["slug"]
    default = (ROOT / session["coach_default"]) if session.get("coach_default") else None
    default = find_media(inbox / "coach", "defaut") or default
    for i, seg in enumerate(segs, 1):
        nn = f"{i:02d}"
        seg["_nn"] = nn
        seg["_coach"] = (ROOT / seg["coach"]) if seg.get("coach") else (find_media(inbox / "coach", nn) or default)
        seg["_voice"] = (ROOT / seg["voice"]) if seg.get("voice") else find_media(inbox / "voix", nn)
    session["_voice_full"] = find_media(inbox / "voix", "complete")
    music = find_media(inbox, "musique") or (ROOT / brand.cfg["music"]["file"] if brand.cfg["music"].get("file") else None)
    session["_music"] = music
    session["_inbox"] = inbox


def load_session(path, brand):
    session = load_json(path)
    segs, total = build_timeline(session, brand)
    for s in segs:
        if s["type"] == "intro":
            s.setdefault("promise", session.get("promise"))
    resolve_media(session, segs, brand)
    return session, segs, total


def cmd_check(a):
    brand = Brand()
    session, segs, total = load_session(a.session, brand)
    warn = []
    print(f'{session.get("title", "")}\n')
    for s in segs:
        label = s.get("name") or s["type"]
        print(f'{fmt_ts(s["start"])}–{fmt_ts(s["end"])}  {s["type"]:<8} {label}')
        hi = 120 if s.get("section") == "cooldown" else 60  # étirements tenus plus longtemps
        if s["type"] == "exercise" and not 20 <= s["duration"] <= hi:
            warn.append(f'{label} : {s["duration"]} s (kit : 30–45 s, étirements ≤ 120 s)')
        if s["type"] == "rest" and s["duration"] < 15:
            warn.append(f'repos de {s["duration"]} s avant {s["next"]["name"] if s["next"] else "la fin"} (kit : ≥ 15 s)')
        if len(s.get("instruction", "")) > 48:
            warn.append(f'{label} : consigne longue ({len(s["instruction"])} car.) — une consigne courte à la fois')
    if segs[0]["type"] != "intro":
        warn.append("pas d'intro")
    if not any(s.get("safety") for s in segs):
        warn.append("aucun rappel de sécurité à l'écran (ajouter \"safety\": true à un segment)")
    # Médias trouvés pour chaque segment (dossier entrees/<slug>/ ou chemins de la séance).
    rel = lambda f: str(f.relative_to(ROOT)) if f and f.is_relative_to(ROOT) else (str(f) if f else "—")
    print(f'\nMédias (dossier d\'entrée : {rel(session["_inbox"])}/)')
    print(f'{"NN":<3} {"segment":<22} {"coach":<40} voix')
    for x in segs:
        print(f'{x["_nn"]:<3} {(x.get("name") or x["type"])[:22]:<22} {rel(x["_coach"])[:40]:<40} {rel(x["_voice"])}')
        if x["_voice"]:
            d = probe_duration(x["_voice"])
            if d > x["duration"] - 0.4:
                warn.append(f'voix {x["_nn"]} ({d:.1f} s) plus longue que le segment ({x["duration"]} s)')
    if session["_voice_full"]:
        d = probe_duration(session["_voice_full"])
        print(f'voix complète : {rel(session["_voice_full"])} ({d:.1f} s)')
        if abs(d - total) > 1:
            warn.append(f"voix complète de {d:.1f} s pour une séance de {total:.1f} s")
    print(f'musique : {rel(session["_music"])}')
    sfx = sfx_plan(session, segs, brand, total)
    print("effets sonores : " + (", ".join(f'{fmt_ts(t)} {f.stem}' for t, f, _ in sfx) or "aucun"))
    if not any(x["_coach"] for x in segs):
        warn.append("aucune vidéo du coach : la silhouette d'emplacement sera utilisée")
    target = session.get("target_minutes")
    print(f"\nDurée totale : {fmt_ts(total)}" + (f" (cible {target} min)" if target else ""))
    if target and abs(total - target * 60) > 5:
        warn.append(f"écart à la cible : {total - target * 60:+.0f} s")
    for w in warn:
        print("⚠", w)
    return 0


def fond_a(seg, at, brand, work, session=None):
    """Image du décor (coach) à l'instant at, en 1920×1080, cadrage et zoom du segment compris."""
    session = session or {}
    src = seg["_coach"]
    if src and not is_image(src):
        frame = work / "still_bg.png"
        frame.unlink(missing_ok=True)
        pos = max(0.0, at - seg["start"]) % max(0.1, probe_duration(src) - 0.05)  # le plan boucle, comme au rendu
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{pos:.3f}", "-i", str(src), "-frames:v", "1", str(frame)])
        bg = Image.open(frame)
    else:
        bg = Image.open(src) if src else Image.open(placeholder_coach(brand, work / "coach_placeholder.png"))
    bg = cadre_image(bg, brand, cadrage(seg, session, brand, src) if src else "remplir")
    z = zoom_effectif(seg, session, brand, work)
    if z:  # même zoom que le rendu (approximation au plan près)
        de, a_ = float(z.get("de", 1.0)), float(z.get("a", 1.08))
        f = de + (a_ - de) * min(1.0, max(0.0, (at - seg["start"]) / seg["duration"]))
        vx, vy = z.get("vers", [0.5, 0.5])
        w, h = brand.W / f, brand.H / f
        x0, y0 = (brand.W - w) * vx, (brand.H - h) * vy
        bg = bg.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((brand.W, brand.H), Image.LANCZOS)
    attach_luma(seg, bg.convert("L").resize((LUMA_W, LUMA_H), Image.BOX))
    return bg


def lum_rel(c):
    v = [x / 255 for x in c[:3]]
    v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def contraste(c1, c2):
    a, b = sorted((lum_rel(c1), lum_rel(c2)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def boite_visible(e, seuil=0.5):
    """Boîte des pixels réellement opaques d'un élément (sans l'ombre ni la marge)."""
    al = e.arr[..., 3]
    ys, xs = np.where(al > seuil)
    if len(xs) == 0:
        return None
    return (e.x + xs.min(), e.y + ys.min(), e.x + xs.max() + 1, e.y + ys.max() + 1)


def cmd_verifier(a):
    """Vérifie le placement et la lisibilité de chaque texte, minuteur, compteur, encart et visuel."""
    brand = Brand()
    session, segs, total = load_session(a.session, brand)
    work = ROOT / "out" / session["slug"] / "work"
    work.mkdir(parents=True, exist_ok=True)
    W, H, M = brand.W, brand.H, brand.layout["safe_margin"]
    cmin = brand.cfg.get("contraste_min", {"texte": 4.5, "grand_texte": 3.0, "taille_grand_texte": 48})
    pb, vus = [], set()
    pas = a.pas

    def zone_coach(seg):
        """Boîte du corps entier à ne jamais couvrir (déclarée, détectée ou par défaut), en pixels."""
        z, _ = boite_corps(seg, session, brand, work)
        return (z[0] * W, z[1] * H, z[2] * W, z[3] * H)

    # Corps complet : ni coupé par le cadre de la vidéo, ni par le zoom.
    for seg in segs:
        nom = seg.get("name") or seg["type"]
        box, origine = boite_corps(seg, session, brand, work)
        if origine == "détectée":
            bords = [n for n, c in (("la tête", box[1] <= 0.012), ("les pieds", box[3] >= 0.988),
                                    ("un bras (gauche)", box[0] <= 0.012), ("un bras (droite)", box[2] >= 0.988)) if c]
            if bords:
                pb.append(f"{fmt_ts(seg['start'])} « {nom} » : corps incomplet, il touche le bord de l'image ({', '.join(bords)}) "
                          "— refilmer plus large, ou préciser \"zone_coach\" si c'est faux")
        elif seg.get("_coach") and not is_image(seg["_coach"]):
            print(f"ℹ « {nom} » : corps non détecté (caméra mobile ?) ; préciser \"zone_coach\" pour vérifier le cadre")
        if seg.get("zoom"):
            fmax = zoom_max(box, seg["zoom"].get("vers", [0.5, 0.5]))
            a_ = max(float(seg["zoom"].get("de", 1.0)), float(seg["zoom"].get("a", 1.08)))
            if a_ > fmax + 1e-6:
                print(f"ℹ « {nom} » : zoom {a_} réduit automatiquement à {fmax:.3f} pour garder le corps entier "
                      f"(boîte {origine} {box})")
    for seg in segs:
        t = seg["start"] + 0.05
        while t < seg["end"]:
            els = [(e, op) for e, op in overlay_elements(t, segs, brand, total) if op >= 0.8]
            if els:
                bg = np.asarray(fond_a(seg, t, brand, work, session), np.float32)
                els = [(e, op) for e, op in overlay_elements(t, segs, brand, total) if op >= 0.8]
                img = bg.copy()
                for e, _ in els:  # image composée (halos et encarts compris)
                    h, w = e.arr.shape[:2]
                    x0, y0, x1, y1 = max(e.x, 0), max(e.y, 0), min(e.x + w, W), min(e.y + h, H)
                    if x1 <= x0 or y1 <= y0:
                        continue
                    src = e.arr[y0 - e.y:y1 - e.y, x0 - e.x:x1 - e.x]
                    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - src[..., 3:]) + src[..., :3] * 255 * src[..., 3:]
                boites = []
                zc = zone_coach(seg)
                for e, _ in els:
                    m = e.meta or {}
                    b = boite_visible(e)
                    if b is None:
                        continue
                    nom = (m.get("texte") or m.get("image") or "élément")[:40]
                    cle = lambda k: (k, nom)
                    x0, y0, x1, y1 = b
                    if not (m.get("marque") or m.get("fleche")) and x0 < zc[2] and zc[0] < x1 and y0 < zc[3] and zc[1] < y1 and cle("coach") not in vus:
                        vus.add(cle("coach"))
                        pb.append(f"{fmt_ts(t)} « {nom} » couvre la zone du coach — déplacer (cote, position, y) "
                                  "ou préciser \"zone_coach\"")
                    if (x0 < M or y0 < M or x1 > W - M or y1 > H - M) and cle("marge") not in vus:
                        vus.add(cle("marge"))
                        pb.append(f"{fmt_ts(t)} « {nom} » sort de la marge de sécurité ({M} px) : x {x0}–{x1}, y {y0}–{y1}")
                    if m.get("texte"):
                        boites.append((nom, b))
                        if m.get("taille", 99) < 38 and not m.get("marque") and cle("taille") not in vus:
                            vus.add(cle("taille"))
                            pb.append(f"{fmt_ts(t)} « {nom} » : {m['taille']} px, trop petit pour un public senior (≥ 38 px)")
                        fond = m.get("fond_fixe")
                        if fond is None:  # couleur moyenne derrière le texte, hors lettres (halo compris)
                            al = np.zeros((H, W), bool)
                            h, w = e.arr.shape[:2]
                            sub = e.arr[max(0, -e.y):H - e.y, max(0, -e.x):W - e.x, 3]
                            al[max(e.y, 0):max(e.y, 0) + sub.shape[0], max(e.x, 0):max(e.x, 0) + sub.shape[1]] = sub > 0.02
                            zone = np.zeros((H, W), bool)
                            zone[y0:y1, x0:x1] = True
                            lettres = np.zeros((H, W), bool)
                            col = np.array(m["couleur"], np.float32)
                            diff = np.abs(img[y0:y1, x0:x1] - col).sum(-1) < 60
                            for _ in range(3):  # élargit le masque des lettres : les bords lissés ne comptent pas comme fond
                                d2 = diff.copy()
                                d2[1:] |= diff[:-1]; d2[:-1] |= diff[1:]; d2[:, 1:] |= diff[:, :-1]; d2[:, :-1] |= diff[:, 1:]
                                diff = d2
                            lettres[y0:y1, x0:x1] = diff
                            autour = zone & ~lettres
                            if autour.sum() < 50:
                                continue
                            fond = tuple(img[autour].mean(0))
                        r = contraste(m["couleur"], fond)
                        seuil = cmin["grand_texte"] if m.get("taille", 0) >= cmin["taille_grand_texte"] else cmin["texte"]
                        if r < seuil and cle("contraste") not in vus:
                            vus.add(cle("contraste"))
                            pb.append(f"{fmt_ts(t)} « {nom} » : contraste {r:.1f}:1 (minimum {seuil}:1) — changer de couleur, "
                                      "de côté (text_side) ou forcer text_tone")
                    else:
                        boites.append((nom, b))
                for i in range(len(boites)):
                    for j in range(i + 1, len(boites)):
                        (n1, a1), (n2, b2) = boites[i], boites[j]
                        if a1[0] < b2[2] and b2[0] < a1[2] and a1[1] < b2[3] and b2[1] < a1[3]:
                            k = ("chevauche", n1, n2)
                            if k not in vus:
                                vus.add(k)
                                pb.append(f"{fmt_ts(t)} « {n1} » chevauche « {n2} »")
            t += pas
    for x in pb:
        print("⚠", x)
    print(f"\n{len(pb)} problème(s) de placement ou de lisibilité." if pb else "✓ Placement, tailles, marges et contrastes : OK.")
    return 1 if pb else 0


def cmd_still(a):
    brand = Brand()
    session, segs, total = load_session(a.session, brand)
    work = ROOT / "out" / session["slug"] / "work"
    work.mkdir(parents=True, exist_ok=True)
    seg = next(s for s in segs if s["start"] <= a.at < s["end"])
    bg = fond_a(seg, a.at, brand, work, session)
    ov = Image.fromarray(compose(overlay_elements(a.at, segs, brand, total), brand.W, brand.H), "RGBA")
    out = Path(a.out or work / f"still_{a.at:.1f}.png")
    Image.alpha_composite(bg.convert("RGBA"), ov).convert("RGB").save(out)
    print(out)


def cmd_render(a):
    brand = Brand()
    session, segs, total = load_session(a.session, brand)
    slug = session["slug"]
    base = ROOT / "out" / slug
    work, cdir, ydir = base / "work", base / "capcut", base / "youtube"
    for d in (work, cdir / "stills", ydir):
        d.mkdir(parents=True, exist_ok=True)
    end = min(total, a.until) if a.until else total
    W, H, fps = brand.W, brand.H, brand.fps

    print("1/4 coach…")
    coach = build_coach(segs, session, brand, work, until=end if a.until else None)

    for seg in segs:
        mid = (seg["start"] + seg["end"]) / 2
        if mid < end:
            r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{mid:.3f}", "-i", str(coach), "-frames:v", "1",
                                "-vf", f"scale={LUMA_W}:{LUMA_H}:flags=area", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                               capture_output=True)
            if len(r.stdout) == LUMA_W * LUMA_H:
                attach_luma(seg, np.frombuffer(r.stdout, np.uint8))
    print("2/4 voix off, sous-titres, musique…")
    plan = voice_plan(segs, brand, work, use_tts=not a.no_tts, full_voice=bool(session["_voice_full"]))
    plan = [p for p in plan if p[0] < end]
    write_srt(plan, ydir / "captions.en.srt")
    shutil.copy(ydir / "captions.en.srt", cdir / "captions.en.srt")
    sfx = sfx_plan(session, segs, brand, end)
    audio = build_audio(plan, end, brand, work, full_voice=session["_voice_full"], music_file=session["_music"], sfx=sfx)

    print("3/4 habillage + encodage…")
    final = cdir / f"{slug}_final.mp4"
    scale = ",scale=960:540" if a.preview else ""
    filt = "[0:v][1:v]overlay=0:0:format=auto" + scale + ",format=yuv420p[v]"
    outs = ["-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-preset", "veryfast" if a.preview else "medium",
            "-crf", "23" if a.preview else "18", "-r", str(fps), "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
            "-movflags", "+faststart", "-t", f"{end:.3f}", str(final)]
    if a.alpha:
        # qtrle (« Animation ») : sans perte, ~7× plus léger que ProRes 4444 sur un calque surtout vide.
        codec = (["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le"] if a.alpha == "prores"
                 else ["-c:v", "qtrle", "-pix_fmt", "argb"])
        filt = "[1:v]split[o1][o2];[0:v][o1]overlay=0:0:format=auto" + scale + ",format=yuv420p[v]"
        outs += ["-map", "[o2]", *codec, "-t", f"{end:.3f}", str(cdir / f"{slug}_overlay_alpha.mov")]
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(coach),
         "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(fps), "-i", "pipe:0",
         "-i", str(audio), "-filter_complex", filt, *outs],
        stdin=subprocess.PIPE,
    )
    frames = int(round(end * fps))
    prev_key, prev = None, None
    for i in range(frames):
        t = i / fps
        els = overlay_elements(t, segs, brand, total)
        # Images identiques (aucun fondu en cours, même seconde, même barre) : on réutilise.
        key = tuple((id(e.arr), e.x, e.y, round(op, 3)) for e, op in els)
        if key != prev_key:
            prev, prev_key = compose(els, W, H).tobytes(), key
        proc.stdin.write(prev)
        if i % (fps * 30) == 0:
            print(f"   {fmt_ts(t)} / {fmt_ts(end)}", flush=True)
    proc.stdin.close()
    if proc.wait() != 0:
        sys.exit("Échec de l'encodage FFmpeg")

    print("4/4 dossiers YouTube et CapCut…")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(coach), "-i", str(audio), "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "copy", "-t", f"{end:.3f}", str(cdir / f"{slug}_clean.mp4")])
    with open(cdir / "timeline.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["start", "end", "type", "name", "instruction"])
        for s in segs:
            if s["start"] < end:
                wr.writerow([fmt_ts(s["start"]), fmt_ts(min(s["end"], end)), s["type"], s.get("name", ""), s.get("instruction", "")])
                mid = s["start"] + min(s["duration"], end - s["start"]) / 2
                Image.fromarray(compose(overlay_elements(mid, segs, brand, total), W, H), "RGBA").save(
                    cdir / "stills" / f'{fmt_ts(s["start"]).replace(":", "-")}_{s["type"]}.png')
    write_capcut_readme(cdir, slug, a.alpha)
    used = [f for _, f, _ in sfx] + ([session["_music"]] if session["_music"] else [])
    write_youtube(session, segs, total, brand, ydir, used)
    shutil.copy(final, base / f"{slug}.mp4")
    print(f"\n✔ {base / (slug + '.mp4')}  ({fmt_ts(end)})\n✔ {ydir}/\n✔ {cdir}/")


def cmd_plan(a):
    """Construit une séance 10/20/30 min à partir de la bibliothèque d'exercices."""
    brand = Brand()
    lib = load_json(ROOT / "config" / "exercises.json")
    pick = lambda sec: [e for e in lib if e["section"] == sec and a.focus in e["focus"]] or [e for e in lib if e["section"] == sec]
    budget = {10: (120, 345), 20: (180, 870), 30: (270, 1305)}[a.minutes]  # échauffement, bloc principal (s)
    effort, rest_s = (35, 18) if a.minutes == 10 else (40, 20)
    segs = [{"type": "intro", "duration": 7}]

    def exercise(e, duration, rnd):
        seg = {k: e[k] for k in ("name", "instruction", "cue", "say") if k in e}
        seg.update(type="exercise", duration=duration, section=e["section"])
        if rnd > 1:
            seg["name"] += f" (Round {rnd})"
        if "arrow" in e:
            seg["arrow"] = e["arrow"]
        return seg

    def add(pool, seconds, eff, with_rest):
        """k exercices (+ repos entre chacun) ; on reprend la liste en « Round 2 » si elle est trop courte."""
        step = eff + (rest_s if with_rest else 0)
        k = max(1, (seconds + (rest_s if with_rest else 0)) // step)
        if not with_rest:
            # Échauffement : un passage par exercice, durées allongées plutôt que répétées (max 45 s).
            k = min(k, len(pool))
            eff = min(45, seconds // k)
        for i in range(k):
            segs.append(exercise(pool[i % len(pool)], eff, i // len(pool) + 1))
            if with_rest and i < k - 1:
                segs.append({"type": "rest", "duration": rest_s, "instruction": "Relax your shoulders and breathe",
                             "say": "Take a short rest. Relax your shoulders, and breathe."})
        return k * eff + (k - 1) * rest_s if with_rest else k * eff

    w = add(pick("warmup"), budget[0], 30, False)
    m = add(pick("main"), budget[1], effort, True)
    cool_total = a.minutes * 60 - 7 - w - m - 8
    cool = pick("cooldown")
    n = max(1, min(len(cool), round(cool_total / 35)))
    for i, e in enumerate(cool[:n]):
        d = cool_total // n + (cool_total % n if i == n - 1 else 0)
        segs.append({"type": "exercise", "section": "cooldown", "duration": d,
                     **{k: e[k] for k in ("name", "instruction", "cue", "say")}})
    segs.append({"type": "outro", "duration": 8})
    first_rest = next((s for s in segs if s["type"] == "rest"), None)
    if first_rest:
        first_rest["safety"] = True
    focus_word = {"balance": "Balance", "strength": "Strength", "mobility": "Mobility"}[a.focus]
    session = {
        "slug": f"{a.focus}-{a.minutes}min",
        "title": f"{a.minutes}-Minute Gentle {focus_word} Workout for Seniors | Chair Support Option",
        "promise": f"{a.minutes} minutes to work on your {a.focus}",
        "description": f"A gentle {a.minutes}-minute {a.focus} routine for seniors. Follow along at your own pace — a sturdy chair is all you need.",
        "target_minutes": a.minutes,
        "coach_default": None,
        "hashtags": ["#seniorfitness", f"#{a.focus}exercises", "#chairexercise", "#over60"],
        "segments": segs,
    }
    out = Path(a.out or ROOT / "sessions" / f"{session['slug']}.json")
    out.write_text(json.dumps(session, indent=2, ensure_ascii=False), encoding="utf-8")
    print(out)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    pl = sub.add_parser("plan")
    pl.add_argument("--minutes", type=int, choices=[10, 20, 30], default=10)
    pl.add_argument("--focus", choices=["balance", "strength", "mobility"], default="balance")
    pl.add_argument("--out")
    ck = sub.add_parser("check")
    ck.add_argument("session")
    st = sub.add_parser("still")
    st.add_argument("session")
    st.add_argument("--at", type=float, required=True)
    st.add_argument("--out")
    vf = sub.add_parser("verifier", help="placement, marges, chevauchements, tailles, contraste des textes")
    vf.add_argument("session")
    vf.add_argument("--pas", type=float, default=0.5, help="intervalle d'échantillonnage en secondes")
    rd = sub.add_parser("render")
    rd.add_argument("session")
    rd.add_argument("--preview", action="store_true", help="960×540, encodage rapide")
    rd.add_argument("--alpha", nargs="?", const="qtrle", choices=["qtrle", "prores"],
                    help="habillage seul avec transparence pour CapCut (qtrle par défaut, ou prores 4444)")
    rd.add_argument("--until", type=float, help="ne rendre que les N premières secondes")
    rd.add_argument("--no-tts", action="store_true")
    a = p.parse_args()
    return {"plan": cmd_plan, "check": cmd_check, "still": cmd_still, "render": cmd_render, "verifier": cmd_verifier}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main() or 0)
