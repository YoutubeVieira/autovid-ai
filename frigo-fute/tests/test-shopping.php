<?php
/** php tests/test-shopping.php — courses, deux comptes, SQL réel (SQLite). */
require __DIR__ . '/fake-wp.php';
foreach ( array( 'database', 'rate-limit', 'auth', 'items', 'shopping', 'api' ) as $f ) { require __DIR__ . "/../includes/class-ff-$f.php"; }
$A = 1; $B = 2;
$l = FF_Shopping::list_lists( $A );
check( 'liste par défaut créée automatiquement', 1 === count( $l ) && $l[0]['is_default'] );
check( 'liste par défaut non dupliquée', 1 === count( FF_Shopping::list_lists( $A ) ) );
$i1 = FF_Shopping::create_item( $A, array( 'name' => 'Lait', 'category' => 'dairy' ) );
$i2 = FF_Shopping::create_item( $A, array( 'name' => 'Pommes', 'quantity' => 6, 'category' => 'produce', 'source' => 'missing' ) );
$j1 = FF_Shopping::create_item( $B, array( 'name' => 'Secret de B' ) );
check( 'article créé dans la liste par défaut', $i1['list_id'] === $l[0]['id'] && ! $i1['checked'] );
check( 'A voit 2 articles, B 1', 2 === FF_Shopping::list_items( $A, array() )['meta']['total'] && 1 === FF_Shopping::list_items( $B, array() )['meta']['total'] );
foreach ( array( 'update' => FF_Shopping::update_item( $B, $i1['id'], array( 'checked' => true ) ), 'delete' => FF_Shopping::delete_item( $B, $i1['id'] ) ) as $k => $r ) {
	check( "B ne peut pas $k l'article de A (404)", is_wp_error( $r ) && 404 === $r->data['status'] );
}
$other = FF_Shopping::list_lists( $B )[0]['id'];
check( 'A ne peut pas ranger un article dans la liste de B', is_wp_error( FF_Shopping::create_item( $A, array( 'name' => 'x', 'list_id' => $other ) ) ) );
$u = FF_Shopping::update_item( $A, $i1['id'], array( 'checked' => true ) );
check( 'cocher un article', true === $u['checked'] && 'Lait' === $u['name'] );
check( 'catégorie invalide refusée', is_wp_error( FF_Shopping::create_item( $A, array( 'name' => 'x', 'category' => 'pirate' ) ) ) );
check( 'nom vide refusé', is_wp_error( FF_Shopping::create_item( $A, array( 'name' => ' ' ) ) ) );
FF_Shopping::delete_item( $A, $i2['id'] );
check( 'suppression douce', 1 === FF_Shopping::list_items( $A, array() )['meta']['total'] && 1 === (int) $wpdb->get_var( 'SELECT COUNT(*) FROM wp_ff_shopping_items WHERE id=' . $i2['id'] . ' AND deleted_at IS NOT NULL' ) );
$n = FF_Shopping::create_list( $A, array( 'name' => 'Marché' ) );
check( 'seconde liste', 2 === count( FF_Shopping::list_lists( $A ) ) && 1 === count( FF_Shopping::list_lists( $B ) ) );
( new FF_Shopping() )->register_routes();
$p = 0; foreach ( array( '/shopping-lists', '/shopping-items', '/shopping-items/(?P<id>\d+)' ) as $r ) { foreach ( $GLOBALS['routes'][ 'frigo-fute/v1' . $r ] as $h ) { $p += ( $h['permission_callback'] === array( 'FF_Auth', 'require_login' ) ) ? 1 : 0; } }
check( 'les 6 handlers exigent la connexion', 6 === $p );
exit( $fail ? 1 : 0 );
