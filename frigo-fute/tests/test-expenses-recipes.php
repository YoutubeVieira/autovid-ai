<?php
/** php tests/test-expenses-recipes.php — dépenses, recettes, RGPD ; deux comptes ; SQL réel (SQLite). */
require __DIR__ . '/fake-wp.php';
foreach ( array( 'database', 'rate-limit', 'auth', 'items', 'shopping', 'expenses', 'recipes', 'privacy', 'api' ) as $f ) { require __DIR__ . "/../includes/class-ff-$f.php"; }
define( 'FF_VERSION', 't' );
$A = 1; $B = 2;
// --- Dépenses
$e1 = FF_Expenses::create( $A, array( 'amount' => 42.5, 'category' => 'produce', 'store' => 'Marché', 'spent_on' => gmdate( 'Y-m-d' ) ) );
$e2 = FF_Expenses::create( $A, array( 'amount' => '10', 'currency' => 'USD', 'category' => 'dairy' ) );
$eb = FF_Expenses::create( $B, array( 'amount' => 999 ) );
check( 'dépense créée', 42.5 === $e1['amount'] && 'EUR' === $e1['currency'] );
foreach ( array( 'montant 0' => array( 'amount' => 0 ), 'montant négatif' => array( 'amount' => -5 ), 'montant texte' => array( 'amount' => 'abc' ), 'devise inconnue' => array( 'amount' => 1, 'currency' => 'XXX' ), 'catégorie inconnue' => array( 'amount' => 1, 'category' => 'x' ), 'date impossible' => array( 'amount' => 1, 'spent_on' => '2026-02-31' ), 'date future lointaine' => array( 'amount' => 1, 'spent_on' => '2999-01-01' ), 'note trop longue' => array( 'amount' => 1, 'note' => str_repeat( 'a', 201 ) ) ) as $k => $in ) {
	check( "refusé : $k", is_wp_error( FF_Expenses::create( $A, $in ) ) );
}
check( 'A voit 2 dépenses, B 1', 2 === FF_Expenses::list_all( $A, array() )['meta']['total'] && 1 === FF_Expenses::list_all( $B, array() )['meta']['total'] );
foreach ( array( 'update' => FF_Expenses::update( $B, $e1['id'], array( 'amount' => 1 ) ), 'delete' => FF_Expenses::delete( $B, $e1['id'] ) ) as $k => $r ) { check( "B ne peut pas $k la dépense de A (404)", is_wp_error( $r ) && 404 === $r->data['status'] ); }
$s = FF_Expenses::summary( $A, gmdate( 'Y-m' ) );
$tot = array(); foreach ( $s['real_spending'] as $x ) { $tot[ $x['currency'] ] = $x['total']; }
check( 'résumé par devise, sans mélange ni conversion', 42.5 === $tot['EUR'] && 10.0 === $tot['USD'] && 2 === count( $tot ) );
check( 'le résumé de A ignore les dépenses de B', ! in_array( 999.0, $tot, true ) );
check( 'mois invalide refusé', is_wp_error( FF_Expenses::summary( $A, '2026-13' ) ) && is_wp_error( FF_Expenses::list_all( $A, array( 'month' => 'x' ) ) ) );
check( 'le résumé ne contient aucune « économie » estimée', false === strpos( json_encode( array_keys( $s ) ), 'saving' ) );
FF_Expenses::delete( $A, $e2['id'] );
check( 'suppression douce de dépense', 1 === FF_Expenses::list_all( $A, array() )['meta']['total'] && 1 === (int) $wpdb->get_var( 'SELECT COUNT(*) FROM wp_ff_expenses WHERE id=' . $e2['id'] . ' AND deleted_at IS NOT NULL' ) );
// --- Recettes
$r1 = FF_Recipes::create( $A, array( 'title' => 'Omelette', 'servings' => 2, 'minutes' => 10, 'ingredients' => array( array( 'name' => 'Œufs', 'quantity' => 4 ), array( 'name' => 'Fromage' ) ), 'steps' => array( 'Battre', 'Cuire', '' ) ) );
$r2 = FF_Recipes::create( $A, array( 'title' => 'Gâteau', 'ingredients' => array( array( 'name' => 'Farine' ), array( 'name' => 'Sucre' ) ) ) );
$rb = FF_Recipes::create( $B, array( 'title' => 'Secret de B', 'ingredients' => array( array( 'name' => 'Truffe' ) ) ) );
check( 'recette créée, étapes vides retirées', 'Omelette' === $r1['title'] && 2 === count( $r1['steps'] ) && 'Œufs' === $r1['ingredients'][0]['name'] );
foreach ( array( 'sans titre' => array( 'title' => ' ', 'ingredients' => array( array( 'name' => 'a' ) ) ), 'sans ingrédient' => array( 'title' => 'x', 'ingredients' => array() ), 'ingrédient sans nom' => array( 'title' => 'x', 'ingredients' => array( array( 'name' => '' ) ) ), 'portions 0' => array( 'title' => 'x', 'servings' => 0, 'ingredients' => array( array( 'name' => 'a' ) ) ), '61 ingrédients' => array( 'title' => 'x', 'ingredients' => array_fill( 0, 61, array( 'name' => 'a' ) ) ) ) as $k => $in ) { check( "recette refusée : $k", is_wp_error( FF_Recipes::create( $A, $in ) ) ); }
check( 'HTML retiré du titre', 'alert(1)Pizza' === FF_Recipes::create( $A, array( 'title' => '<script>alert(1)</script>Pizza', 'ingredients' => array( array( 'name' => 'a' ) ) ) )['title'] );
foreach ( array( 'get' => FF_Recipes::get( $B, $r1['id'] ), 'update' => FF_Recipes::update( $B, $r1['id'], array( 'title' => 'pirate' ) ), 'delete' => FF_Recipes::delete( $B, $r1['id'] ) ) as $k => $r ) { check( "B ne peut pas $k la recette de A (404)", is_wp_error( $r ) && 404 === $r->data['status'] ); }
$wpdb->insert( 'wp_ff_items', array( 'user_id' => $A, 'name' => 'Oeufs frais', 'quantity' => 6, 'unit' => '', 'location' => 'fridge', 'date_type' => 'best_before', 'currency' => 'EUR', 'brand' => '', 'barcode' => '', 'created_at' => 'x', 'updated_at' => 'x' ) );
$wpdb->insert( 'wp_ff_items', array( 'user_id' => $B, 'name' => 'Farine', 'quantity' => 1, 'unit' => '', 'location' => 'pantry', 'date_type' => 'best_before', 'currency' => 'EUR', 'brand' => '', 'barcode' => '', 'created_at' => 'x', 'updated_at' => 'x' ) );
$m = FF_Recipes::match( $A )['matches'];
$om = null; $pz = null; foreach ( $m as $x ) { if ( 'Omelette' === $x['recipe']['title'] ) { $om = $x; } if ( 'alert(1)Pizza' === $x['recipe']['title'] ) { $pz = $x; } }
check( 'match : « Œufs » reconnu dans « Oeufs frais », fromage manquant', $om['have'] === array( 'Œufs' ) && $om['missing'] === array( 'Fromage' ) );
check( 'match par mots entiers : « a » ne correspond pas à « Oeufs frais »', $pz['missing'] === array( 'a' ) );
$gat = null; foreach ( $m as $x ) { if ( 'Gâteau' === $x['recipe']['title'] ) { $gat = $x; } }
check( 'match : la farine de B n\'aide pas A', 2 === count( $gat['missing'] ) );
check( 'match : avertissement allergènes présent', false !== strpos( FF_Recipes::match( $A )['note'], 'allergènes' ) );
$u = FF_Recipes::update( $A, $r2['id'], array( 'favorite' => true ) );
check( 'favori + les recettes favorites en premier', true === $u['favorite'] && 'Gâteau' === FF_Recipes::list_all( $A, array() )['items'][0]['title'] );
// --- RGPD
$ex = FF_Privacy::export( $A );
check( 'export : seulement les données de A', 2 === count( array_filter( $ex['expenses'], function ( $x ) { return 1 === (int) $x['user_id']; } ) ) && 0 === count( array_filter( $ex['recipes'], function ( $x ) { return 2 === (int) $x['user_id']; } ) ) );
check( 'effacement refusé sans confirmation', is_wp_error( FF_Privacy::erase( $A, array() ) ) && is_wp_error( FF_Privacy::erase( $A, array( 'confirm' => 'true' ) ) ) );
$er = FF_Privacy::erase( $A, array( 'confirm' => true ) );
check( 'effacement définitif des données de A', true === $er['erased'] && 0 === (int) $wpdb->get_var( 'SELECT COUNT(*) FROM wp_ff_expenses WHERE user_id=1' ) && 0 === (int) $wpdb->get_var( 'SELECT COUNT(*) FROM wp_ff_recipes WHERE user_id=1' ) );
check( 'les données de B sont intactes', 1 === (int) $wpdb->get_var( 'SELECT COUNT(*) FROM wp_ff_expenses WHERE user_id=2' ) && 1 === (int) $wpdb->get_var( 'SELECT COUNT(*) FROM wp_ff_recipes WHERE user_id=2' ) );
// --- Routes : toutes protégées
( new FF_Expenses() )->register_routes(); ( new FF_Recipes() )->register_routes(); ( new FF_Privacy() )->register_routes();
$n = 0; $p = 0;
foreach ( $GLOBALS['routes'] as $k => $hs ) { if ( preg_match( '#/(expenses|budget|recipes|privacy)#', $k ) ) { foreach ( isset( $hs['methods'] ) ? array( $hs ) : $hs as $h ) { $n++; $p += ( $h['permission_callback'] === array( 'FF_Auth', 'require_login' ) ) ? 1 : 0; } } }
check( "les $n handlers des nouvelles routes exigent la connexion", $n >= 12 && $n === $p );
exit( $fail ? 1 : 0 );
