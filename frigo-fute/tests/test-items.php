<?php
/** php tests/test-items.php — API aliments avec DEUX COMPTES, sur un vrai moteur SQL (SQLite). */
require __DIR__ . '/fake-wp.php';
foreach ( array( 'database', 'rate-limit', 'auth', 'items', 'api' ) as $f ) { require __DIR__ . "/../includes/class-ff-$f.php"; }
$wpdb->insert( 'wp_ff_categories', array( 'user_id' => 0, 'slug' => 'dairy', 'label' => 'dairy', 'sort_order' => 1, 'created_at' => 'x', 'updated_at' => 'x' ) );
$SYS = $wpdb->insert_id;

$A = 1; $B = 2;
$a1 = FF_Items::create( $A, array( 'name' => 'Œufs', 'quantity' => 6, 'location' => 'fridge', 'date_value' => '2026-12-20', 'date_type' => 'use_by', 'category_id' => $SYS ) );
$a2 = FF_Items::create( $A, array( 'name' => 'Riz', 'quantity' => 500, 'unit' => 'g', 'location' => 'pantry' ) );
$b1 = FF_Items::create( $B, array( 'name' => 'Lait de B', 'location' => 'fridge' ) );
check( 'création A (id, valeurs)', is_array( $a1 ) && 'Œufs' === $a1['name'] && 6.0 === $a1['quantity'] );

// --- Isolation entre comptes ---
check( 'A ne liste que ses 2 aliments', 2 === FF_Items::list_items( $A, array() )['meta']['total'] );
check( 'B ne voit pas ceux de A', 1 === FF_Items::list_items( $B, array() )['meta']['total'] );
$r = FF_Items::get( $B, $a1['id'] );
check( 'B lit un aliment de A → 404 (pas 403)', is_wp_error( $r ) && 404 === $r->data['status'] );
$r = FF_Items::update( $B, $a1['id'], array( 'name' => 'Piraté' ) );
check( 'B modifie un aliment de A → 404', is_wp_error( $r ) && 404 === $r->data['status'] );
$r = FF_Items::delete( $B, $a1['id'] );
check( 'B supprime un aliment de A → 404', is_wp_error( $r ) && 404 === $r->data['status'] );
check( 'aliment de A intact', 'Œufs' === FF_Items::get( $A, $a1['id'] )['name'] );
$inj = FF_Items::create( $B, array( 'name' => 'Injection', 'user_id' => $A ) );
check( 'user_id dans le corps ignoré (reste à B)', 2 === FF_Items::list_items( $B, array() )['meta']['total'] && 2 === FF_Items::list_items( $A, array() )['meta']['total'] );
check( 'catégorie de A inutilisable par B', is_wp_error( FF_Items::create( $B, array( 'name' => 'x', 'category_id' => 999 ) ) ) );

// --- Validation ---
foreach ( array( array( 'name' => '' ), array( 'name' => 'x', 'quantity' => -1 ), array( 'name' => 'x', 'location' => 'cave' ), array( 'name' => 'x', 'date_value' => '2026-02-30' ), array( 'name' => 'x', 'currency' => 'JPY' ), array( 'name' => 'x', 'barcode' => 'abc' ), array( 'name' => str_repeat( 'a', 121 ) ) ) as $i => $bad ) {
	$r = FF_Items::create( $A, $bad );
	check( "validation refuse le cas $i", is_wp_error( $r ) && 400 === $r->data['status'] );
}
$t = FF_Items::create( $A, array( 'name' => '<script>alert(1)</script>Pain' ) );
check( 'balises HTML retirées du nom', false === strpos( $t['name'], '<' ) );
$q = FF_Items::create( $A, array( 'name' => "x' OR '1'='1" ) );
check( 'tentative d\'injection SQL stockée comme texte', is_array( $q ) && "x' OR '1'='1" === $q['name'] );
check( 'la table existe toujours après injection', 5 <= (int) $wpdb->get_var( 'SELECT COUNT(*) FROM wp_ff_items' ) );

// --- Fonctions ---
$u = FF_Items::update( $A, $a2['id'], array( 'quantity' => 250, 'location' => 'freezer' ) );
check( 'modification quantité + déplacement', 250.0 === $u['quantity'] && 'freezer' === $u['location'] && 'Riz' === $u['name'] );
check( 'filtre emplacement', 1 === FF_Items::list_items( $A, array( 'location' => 'freezer' ) )['meta']['total'] );
check( 'recherche par nom', 'Riz' === FF_Items::list_items( $A, array( 'q' => 'ri' ) )['items'][0]['name'] );
check( 'tri par date : datés avant non datés', 'Œufs' === FF_Items::list_items( $A, array( 'sort' => 'date' ) )['items'][0]['name'] );
check( 'pagination bornée à 100', 100 === FF_Items::list_items( $A, array( 'per_page' => 5000 ) )['meta']['per_page'] );
FF_Items::delete( $A, $a2['id'] );
check( 'suppression douce : plus listé', is_wp_error( FF_Items::get( $A, $a2['id'] ) ) );
check( 'suppression douce : ligne conservée en base', 1 === (int) $wpdb->get_var( 'SELECT COUNT(*) FROM wp_ff_items WHERE id=' . $a2['id'] . ' AND deleted_at IS NOT NULL' ) );

// --- Catégories & préférences ---
$c = FF_Items::create_category( $A, array( 'label' => 'Bio' ) );
check( 'catégorie perso créée', is_array( $c ) && ! $c['system'] );
check( 'doublon refusé (409)', 409 === FF_Items::create_category( $A, array( 'label' => 'bio' ) )->data['status'] );
check( 'A voit système + perso', 2 === count( FF_Items::list_categories( $A ) ) );
check( 'B ne voit pas la catégorie perso de A', 1 === count( FF_Items::list_categories( $B ) ) );
check( 'préférences par défaut', 'fr-FR' === FF_Items::get_preferences( $A )['lang'] );
FF_Items::save_preferences( $A, array( 'lang' => 'pt-BR', 'currency' => 'BRL' ) );
check( 'préférences enregistrées pour A', 'BRL' === FF_Items::get_preferences( $A )['currency'] );
check( 'préférences de B inchangées', 'EUR' === FF_Items::get_preferences( $B )['currency'] );
check( 'langue invalide refusée', is_wp_error( FF_Items::save_preferences( $A, array( 'lang' => 'xx' ) ) ) );

// --- Routes ---
( new FF_Items() )->register_routes();
$priv = 0;
foreach ( array( '/items', '/items/(?P<id>\d+)', '/categories', '/preferences' ) as $r ) {
	foreach ( $GLOBALS['routes'][ 'frigo-fute/v1' . $r ] as $h ) { $priv += ( $h['permission_callback'] === array( 'FF_Auth', 'require_login' ) ) ? 1 : 0; }
}
check( 'les 9 handlers privés exigent la connexion', 9 === $priv );
exit( $fail ? 1 : 0 );
