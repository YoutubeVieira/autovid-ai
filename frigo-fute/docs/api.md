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

## Applications mobiles : POST /auth/app-token (v0.0.6)
Corps `{email, password, device}` → `{data:{user_id, username, app_password}}` (HTTPS obligatoire, 8 essais/15 min). Le `app_password` est un « mot de passe d'application » WordPress, affiché une seule fois et révocable dans Utilisateurs > Profil. L'application l'envoie ensuite en `Authorization: Basic base64(username:app_password)`. Prérequis : site en HTTPS, mots de passe d'application activés (par défaut dans WordPress 5.6+).

## Synchronisation de l'application Android
`app/www/sync.js` : le plus récent gagne, aliment par aliment ; suppressions propagées dans les deux sens. Limite connue : l'heure du téléphone et celle du serveur sont comparées, un téléphone très décalé peut perdre une modification récente. Seuls les aliments sont synchronisés (courses, budget : plus tard). Tests : `node app/tools/test-sync.js`.

## Courses (v0.0.7)
GET/POST `/shopping-lists` · GET/POST `/shopping-items` (`list_id`, `page`, `per_page`) · PUT/DELETE `/shopping-items/{id}`.
Article : name*, quantity, unit, category (produce|meat|dairy|grocery|frozen|drinks|hygiene|cleaning|other), est_price, checked, source (manual|recipe|missing), list_id (sinon liste par défaut créée automatiquement). Même isolation que les aliments (404 pour l'objet d'autrui). Les courses sont aussi synchronisées par l’appli Android.

## Dépenses, budget, recettes, vie privée (v0.0.8)

Toutes ces routes exigent la connexion (`401` sinon) ; l'objet d'un autre utilisateur répond `404`.

| Route | Rôle |
|---|---|
| `GET/POST /expenses` | liste (`?month=AAAA-MM`, pagination) / ajout (`amount` > 0, `currency` EUR/USD/BRL, `category`, `store`, `spent_on`, `note`) |
| `PUT/PATCH/DELETE /expenses/{id}` | modifier / supprimer (suppression douce) |
| `GET /budget/summary?month=AAAA-MM` | totaux RÉELS saisis par l'utilisateur, par devise et par catégorie. Aucune conversion de devise, aucune économie estimée. |
| `GET/POST /recipes`, `GET/PUT/PATCH/DELETE /recipes/{id}` | recettes personnelles (titre, portions, minutes, ingrédients, étapes, favori ; 500 maximum) |
| `GET /recipes/match` | classe ses recettes selon les ingrédients déjà dans SON inventaire (comparaison par mots entiers sur les noms ; ne juge ni la sécurité ni les allergènes) |
| `GET /privacy/export` | export JSON de toutes ses données (5 par heure) |
| `DELETE /privacy/data` avec `{"confirm": true}` | effacement DÉFINITIF de toutes ses données Frigo Futé (ne supprime pas le compte WordPress) |
