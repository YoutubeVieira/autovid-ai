#!/usr/bin/env python3
"""Vérifie que les clés USDA, Pexels et Pixabay sont trouvées et acceptées, sans jamais afficher leur valeur.

  python outils/verifier-cles.py

Cherche dans : variables d'environnement Windows/système, puis .env de ce projet.
"""
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent


def trouver(nom):
    if os.environ.get(nom):
        return os.environ[nom], "variable d'environnement"
    env = ICI / ".env"
    if env.exists():
        for ligne in env.read_text(encoding="utf-8").splitlines():
            k, _, v = ligne.partition("=")
            v = v.split("#")[0].strip().strip('"').strip("'")
            if k.strip() == nom and v:
                return v, f"fichier {env}"
    return None, None


def tester(nom, url, entetes):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "autovid-facebook/1.0", **entetes})
        with urllib.request.urlopen(req, timeout=20) as r:
            json.load(r)
        return "✅ acceptée par le site"
    except urllib.error.HTTPError as e:
        return f"❌ refusée par le site (HTTP {e.code}) : clé fausse, expirée ou mal copiée"
    except Exception as e:
        return f"⚠ site injoignable ({e.__class__.__name__}) : vérifier Internet"


for nom, test in (("USDA_API_KEY", lambda k: tester("USDA", "https://api.nal.usda.gov/fdc/v1/foods/search?query=egg&pageSize=1", {"X-Api-Key": k})),
                  ("PEXELS_API_KEY", lambda k: tester("Pexels", "https://api.pexels.com/videos/search?query=meal%20prep&per_page=1", {"Authorization": k})),
                  ("PIXABAY_API_KEY", lambda k: tester("Pixabay", f"https://pixabay.com/api/videos/?key={k}&q=cooking&per_page=3", {}))):
    cle, ou = trouver(nom)
    if not cle:
        print(f"{nom} : ❌ introuvable (ni variable d'environnement, ni {ICI / '.env'})")
    else:
        print(f"{nom} : trouvée ({ou}, {len(cle)} caractères) → {test(cle)}")
