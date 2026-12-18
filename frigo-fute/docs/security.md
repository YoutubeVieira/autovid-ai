# Sécurité – état à l'étape 4 (v0.0.4)

## Comptes (routes `/wp-json/frigo-fute/v1/auth/…`)
| Route | Accès | Protections |
|---|---|---|
| POST /auth/register | public | Suit le réglage WordPress « Tout le monde peut s'inscrire » (fermé par défaut) ; 5 essais/h/IP ; e-mail valide ; mot de passe ≥ 10 car. ; message neutre si l'e-mail existe |
| POST /auth/login | public | 8 essais/15 min par IP+e-mail ; message d'erreur unique ; renvoie un nonce REST ; cookie sécurisé si HTTPS |
| POST /auth/forgot | public | 5 essais/h/IP ; réponse identique que le compte existe ou non ; e-mail envoyé par WordPress |
| POST /auth/logout, GET /auth/me | connecté | 401 si anonyme |

## Règles appliquées
- L'identité vient de `FF_Auth::current_user_id()` (WordPress), **jamais** d'un paramètre client.
- Routes privées : `permission_callback => FF_Auth::require_login`.
- Réponses d'authentification : `Cache-Control: no-store`.
- Limitation de débit : transients WordPress (`FF_Rate_Limit`). Derrière un proxy/CDN, l'IP vue peut être celle du proxy : à régler selon l'hébergement.

## Limites connues (à traiter avant la version 1.0)
- Pas encore d'e-mail de confirmation à l'inscription ni de captcha.
- Pas de rôle dédié « Frigo Futé » : les comptes sont des « abonnés » WordPress.
- Les tests utilisent de faux objets WordPress ; aucun test n'a tourné sur un vrai site.
- Test à faire à l'étape 5 avec deux comptes : chaque route d'aliments doit refuser l'accès croisé.
