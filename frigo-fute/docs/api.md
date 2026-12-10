# API REST v1 – `/wp-json/frigo-fute/v1` (v0.0.5)
Toutes les routes sauf `/health`, `/auth/register|login|forgot` exigent une session (cookie) + en-tête `X-WP-Nonce`. Réponses : `{"data":…,"meta":…}` ou erreur WordPress `{code,message,data:{status}}`. Aucune réponse privée n'est mise en cache (`private, no-store`).

| Route | Description |
|---|---|
| GET /items | Filtres : `location`, `q`, `expiring_days`, `sort` (date\|name\|created), `page`, `per_page` (≤100) |
| POST /items | Champs : name*, quantity, unit, location (fridge\|freezer\|pantry\|other), date_value (YYYY-MM-DD), date_type (use_by\|best_before\|unknown), price, currency (EUR\|USD\|BRL), brand, barcode (chiffres), notes, category_id |
| GET/PUT/DELETE /items/{id} | PUT = mise à jour partielle ; DELETE = suppression douce |
| GET/POST /categories | Catégories système + les vôtres |
| GET/POST /preferences | lang (fr-FR\|en-US\|pt-BR), currency, units (metric\|imperial) |

Règles : `user_id` n'est jamais lu depuis la requête ; l'objet d'un autre utilisateur répond 404.
Restent à faire : recettes, courses, dépenses, synchronisation `GET /sync?since=`.
