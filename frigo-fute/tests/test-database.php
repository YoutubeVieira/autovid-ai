<?php
/**
 * Test autonome du schéma : php tests/test-database.php
 * Utilise de faux $wpdb/dbDelta : vérifie la forme du SQL et l'idempotence, PAS l'exécution réelle sur MySQL.
 */
define( 'ABSPATH', sys_get_temp_dir() . '/ff-abspath/' );
@mkdir( ABSPATH . 'wp-admin/includes', 0777, true );
file_put_contents( ABSPATH . 'wp-admin/includes/upgrade.php', '<?php' );

class FakeWpdb {
	public $prefix = 'wp_'; public $rows = array(); public $dropped = array(); public $queries = array();
	public function get_charset_collate() { return 'DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_520_ci'; }
	public function prepare( $q, ...$a ) { return array( $q, $a ); }
	public function get_var( $p ) { return isset( $this->rows[ $p[1][0] ] ) ? 1 : null; }
	public function insert( $t, $d ) { $this->rows[ $d['slug'] ] = $d; return 1; }
	public function query( $q ) { $this->dropped[] = $q; }
}
$wpdb = new FakeWpdb(); $GLOBALS['opts'] = array(); $GLOBALS['ran'] = array();
function dbDelta( $sql ) { $GLOBALS['ran'][] = $sql; }
function update_option( $k, $v ) { $GLOBALS['opts'][ $k ] = $v; }
function get_option( $k, $d = false ) { return $GLOBALS['opts'][ $k ] ?? $d; }
function delete_option( $k ) { unset( $GLOBALS['opts'][ $k ] ); }
function current_time() { return '2026-01-01 00:00:00'; }

require __DIR__ . '/../includes/class-ff-database.php';
$fail = 0;
function check( $l, $c ) { global $fail; echo ( $c ? 'OK   ' : 'FAIL ' ) . $l . "\n"; if ( ! $c ) { $fail++; } }

$schema = FF_Database::schema( $wpdb->get_charset_collate() );
check( '5 tables définies', 5 === count( $schema ) );
foreach ( $schema as $name => $sql ) {
	check( "$name : préfixe dynamique wp_ff_$name", false !== strpos( $sql, "CREATE TABLE wp_ff_$name (" ) );
	check( "$name : clé primaire (2 espaces, requis par dbDelta)", false !== strpos( $sql, 'PRIMARY KEY  (' ) );
	check( "$name : charset utf8mb4", false !== strpos( $sql, 'utf8mb4' ) );
}
check( 'items : user_id obligatoire', (bool) preg_match( '/user_id bigint\(20\) unsigned NOT NULL,/', $schema['items'] ) );
check( 'items : index (user_id, location)', false !== strpos( $schema['items'], 'KEY user_location (user_id,location)' ) );
check( 'items : suppression douce deleted_at', false !== strpos( $schema['items'], 'deleted_at datetime NULL' ) );
check( 'preferences : une ligne par utilisateur (PK user_id)', false !== strpos( $schema['preferences'], 'PRIMARY KEY  (user_id)' ) );

FF_Database::maybe_upgrade();
check( 'maybe_upgrade installe 5 tables', 5 === count( $GLOBALS['ran'] ) );
check( 'version DB enregistrée', FF_Database::DB_VERSION === get_option( 'ff_db_version' ) );
check( '9 catégories système', 9 === count( $wpdb->rows ) );
FF_Database::maybe_upgrade();
check( 'idempotent : pas de 2e installation', 5 === count( $GLOBALS['ran'] ) );
FF_Database::seed_categories();
check( 'seed idempotent', 9 === count( $wpdb->rows ) );
FF_Database::drop_all();
check( 'drop_all : 5 DROP TABLE, version effacée', 5 === count( $wpdb->dropped ) && null === ( $GLOBALS['opts']['ff_db_version'] ?? null ) );
exit( $fail ? 1 : 0 );
