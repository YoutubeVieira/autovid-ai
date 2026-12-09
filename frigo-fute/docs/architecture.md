# Frigo Futé – Smart Kitchen · ÉTAPE 1 : Analyse & architecture

> Statut : proposition à valider. Aucun code n'a été exécuté ni testé à ce stade.

## 0. Analyse des références (captures fournies)

| Référence | À retenir | À éviter |
|---|---|---|
| "My Fridge" (onglets Frigo / Congélateur / Placard) | Onglets par emplacement, pastille de péremption (⚠ 2j / ✓ 12j) | Afficher « ✓ » comme garantie de sécurité : écrire « date indiquée » |
| "Hi Jenkins" (catégories + détail Spinach "03 days left") | Accueil par catégories avec compteur, bouton « + » central | Illustrations trop lourdes (poids PWA) |
| Recettes (Top catégories, Recommandé, Nutrition/Ingrédients/Directions) | Filtres en puces, fiche recette en accordéons | Infos nutritionnelles inventées |
| Liste de courses (rayons Produce/Meat/Dairy/Other, initiales des membres) | Regroupement par rayon, liste partagée en famille | Rayons mal classés (ex. chips dans « Produce ») : catégorisation à valider |
| Budget (anneau dépensé/budget, « What you bought » par catégorie) | Anneau + barres par catégorie | Couleur rouge sans légende ; montants affichés comme « économies » |

Palette retenue : vert forêt #173F35, vert doux #C9E8B8, crème #FFF7E9, jaune #F4B942, anthracite #29343A, blanc.
Contraste à vérifier (WCAG AA) : texte anthracite sur crème OK ; jaune #F4B942 jamais pour du texte sur blanc.

## 1. Architecture technique

```
 PWA (HTML/CSS/JS)  ──┐                       ┌── Open Food Facts (phase 0.6, via proxy serveur)
 Flutter (phase 2)  ──┼──► REST /wp-json/frigo-fute/v1 ──► Plugin WP "frigo-fute" ──► MySQL (tables ff_*)
 Admin WP           ──┘        (cookie+nonce | Application Passwords/JWT pour Flutter)
```

Principes : WordPress = backend unique ; plugin indépendant (aucune modification du cœur, du thème, de WP Recipe Maker ni de Yoast) ; aucune dépendance premium ; zéro secret en dur (constantes dans `wp-config.php`).

### Modules (chaque module = une classe, activable)
```
Core ─ Activator/Database(migrations) ─ Auth ─ API (routeur, rate-limit, erreurs JSON)
  ├─ Items (inventaire)        ├─ Shopping (listes)
  ├─ Recipes (moteur + import WPRM lecture seule, plus tard)
  ├─ Budget                    ├─ Preferences
  ├─ Privacy (export/suppression/consentements)
  └─ Intégrations facultatives : OpenFoodFacts, OCR, Notifications
```

## 2. Schéma relationnel (MVP v0.1 puis progressif)

Préfixe `{$wpdb->prefix}ff_`. Toutes les tables privées ont `user_id` (FK logique vers `wp_users.ID`), `created_at`, `updated_at`.

- **ff_items** : id PK, user_id IDX, name, category_id, quantity DECIMAL(10,2), unit, location ENUM(fridge,freezer,pantry,other), date_value DATE NULL, date_type ENUM(use_by,best_before,unknown), price DECIMAL(10,2) NULL, currency CHAR(3), brand, barcode IDX, photo_id NULL, notes, deleted_at NULL (suppression douce pour la synchro), IDX(user_id, location), IDX(user_id, date_value)
- **ff_categories** : id, user_id NULL (NULL = catégorie système), slug, label_key
- **ff_recipes** : id, user_id NULL (NULL = officielle), source ENUM(own,wprm), title, servings, prep_min, cook_min, difficulty, est_cost, diet_flags (JSON), lang
- **ff_recipe_ingredients** : id, recipe_id FK, name_normalized IDX, quantity, unit, optional
- **ff_shopping_lists** : id, user_id, name, shared_with (plus tard)
- **ff_shopping_items** : id, list_id FK, user_id, name, quantity, unit, category_id, est_price, checked, source (manual/recipe/missing)
- **ff_expenses** : id, user_id, item_id NULL, amount, currency, spent_on DATE, store, kind ENUM(actual,estimated_saving)
- **ff_preferences** : user_id PK, lang, currency, units, diet_flags JSON, notif_consent JSON
- **ff_notifications** : id, user_id, type, payload, send_at, sent_at
- **ff_sync_logs** : id, user_id, device_id, entity, entity_id, action, client_ts, server_ts

Livraison : v0.1 = items, categories, preferences ; les autres tables arrivent avec leur module.

## 3. Endpoints REST (`/wp-json/frigo-fute/v1`)

| Méthode | Route | Accès |
|---|---|---|
| GET | /health | public (version uniquement, aucune donnée) |
| GET/POST | /items · GET/PUT/DELETE /items/{id} | connecté, propriétaire |
| GET/POST | /categories | connecté |
| GET/POST | /recipes · GET /recipes/{id} | connecté |
| GET/POST | /shopping-lists · POST /shopping-items · DELETE /shopping-items/{id} | connecté, propriétaire |
| GET/POST | /expenses | connecté |
| GET/POST | /preferences | connecté |
| GET | /privacy/export · DELETE /privacy/account | connecté + confirmation |
| GET | /sync?since=ts · POST /sync | connecté (v0.2) |

Chaque route : `permission_callback`, `args` avec `validate_callback`/`sanitize_callback`, `$wpdb->prepare`, réponse `{data, meta}` ou `{error:{code,message}}`, filtre systématique `WHERE user_id = get_current_user_id()`. Un objet d'un autre utilisateur renvoie 404 (pas 403) pour ne pas révéler son existence.

## 4. Règles de sécurité
1. Identité vérifiée sur chaque requête ; `user_id` jamais lu depuis le client.
2. Nonce REST (`X-WP-Nonce`) pour la PWA ; Application Passwords pour Flutter (HTTPS obligatoire).
3. Validation entrée / échappement sortie ; SQL préparé exclusivement.
4. Limitation de débit (transients) sur login, inscription, mot de passe oublié, OFF.
5. Service Worker : ne jamais mettre en cache `/wp-json/` privé ni les pages connectées.
6. Photos : types MIME contrôlés, dossier non listable, noms aléatoires.
7. RGPD/LGPD/CCPA : export JSON, suppression complète (hooks `wp_privacy_*` de WordPress), consentements séparés (notifications, publicité), politique de conservation, mentions allergènes/contamination croisée, avertissement « date ≠ garantie de sécurité ».
8. Tests obligatoires : deux comptes, accès croisé refusé sur chaque route.

## 5. Synchronisation
- Serveur = source de vérité ; chaque entité a `updated_at` serveur et `deleted_at` (tombstone).
- v0.1–0.2 : lecture hors-ligne de l'interface statique seulement ; modifications **en ligne uniquement** (conformément au cahier des charges).
- Plus tard : file d'actions locale (IndexedDB), rejeu à la reconnexion, résolution « dernière écriture gagne » par champ, journal `ff_sync_logs`.

## 6. Structure définitive du plugin
Conforme au §20 du cahier des charges (frigo-fute.php, includes/, admin/, public/, pwa/, languages/, integrations/, tests/, docs/). Ajouts : `includes/class-ff-rate-limit.php`, `includes/class-ff-i18n.php`. `frigo-fute-flutter/` reste vide jusqu'à validation PWA.
Point d'attention : le manifest et le service worker doivent être servis à la racine du scope (`/frigo-fute/`) via règle de réécriture WP, pas par copie dans le thème.

## 7. Plan par versions
0.1 comptes+inventaire · 0.2 sync+PWA · 0.3 courses · 0.4 recettes · 0.5 budget · 0.6 code-barres (OFF) · 0.7 OCR · 1.0 publique (audit sécurité/RGPD) · 2.0 Flutter.

## 8. Risques techniques
| Risque | Mitigation |
|---|---|
| Fuite inter-comptes | Filtre user_id centralisé + tests automatisés |
| Hébergement mutualisé (PHP < 8.1, limites mémoire) | Vérification à l'activation, code compatible PHP 7.4+ si possible |
| Cache de page/CDN qui met en cache l'API | En-têtes `Cache-Control: private, no-store` sur les routes privées |
| Conflits avec Yoast / WPRM / thème | Tests sur staging, pas de balisage Schema, assets chargés uniquement sur la page de l'app |
| Allergènes / sécurité alimentaire | Avertissements, aucune promesse « sans allergène » |
| Qualité Open Food Facts | Confirmation manuelle, attribution ODbL, User-Agent générique |
| Inscriptions ouvertes → spam | Rate-limit, captcha facultatif, validation e-mail |
| Publication sans conformité | Checklist RGPD bloquante avant 1.0 |

## 9. Démarrage de l'ÉTAPE 2
1. Créer un WordPress de **staging** (jamais le site Mamie Fait Maison public).
2. Fournir : version WP, version PHP, thème actif, URL staging, 3 langues confirmées.
3. Livrable étape 2 : `frigo-fute.php`, `class-ff-core.php`, `class-ff-activator.php`, route `/health`, test d'activation, ZIP installable.
