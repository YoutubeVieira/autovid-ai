<?php
/** Faux WordPress pour les tests : $wpdb réel adossé à SQLite (les vraies requêtes SQL sont exécutées). */
define( 'ABSPATH', sys_get_temp_dir() . '/ff-abspath/' );
define( 'ARRAY_A', 'ARRAY_A' ); define( 'HOUR_IN_SECONDS', 3600 ); define( 'DAY_IN_SECONDS', 86400 ); define( 'MINUTE_IN_SECONDS', 60 );
class WP_Error { public $code; public $message; public $data; public function __construct( $c = '', $m = '', $d = '' ) { $this->code = $c; $this->message = $m; $this->data = $d; } }
class WP_REST_Response { public $data; public $status; public $headers = array(); public function __construct( $d, $s ) { $this->data = $d; $this->status = $s; } public function header( $k, $v ) { $this->headers[ $k ] = $v; } }
$GLOBALS['routes'] = array(); $GLOBALS['uid'] = 0; $GLOBALS['tr'] = array();
function register_rest_route( $ns, $r, $a ) { $GLOBALS['routes'][ $ns . $r ] = $a; }
function is_wp_error( $x ) { return $x instanceof WP_Error; }
function get_current_user_id() { return $GLOBALS['uid']; }
function wp_strip_all_tags( $s ) { return strip_tags( $s ); }
function current_time() { return gmdate( 'Y-m-d H:i:s' ); }
function sanitize_email( $e ) { return trim( strtolower( $e ) ); }
function is_email( $e ) { return (bool) filter_var( $e, FILTER_VALIDATE_EMAIL ); }
function get_transient( $k ) { return $GLOBALS['tr'][ $k ] ?? false; }
function set_transient( $k, $v ) { $GLOBALS['tr'][ $k ] = $v; }
function wp_unslash( $v ) { return $v; }
function get_option( $k, $d = false ) { return $d; }
function update_option() {} function delete_option() {}

class FakeWpdb {
	public $prefix = 'wp_'; public $insert_id = 0; public $pdo;
	public function __construct() {
		$this->pdo = new PDO( 'sqlite::memory:' ); $this->pdo->setAttribute( PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION );
		$this->pdo->exec( 'CREATE TABLE wp_ff_categories (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INT, slug TEXT, label TEXT, sort_order INT, created_at TEXT, updated_at TEXT)' );
		$this->pdo->exec( 'CREATE TABLE wp_ff_items (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INT, name TEXT, category_id INT NULL, quantity REAL, unit TEXT, location TEXT, date_value TEXT NULL, date_type TEXT, price REAL NULL, currency TEXT, brand TEXT, barcode TEXT, photo_id INT NULL, notes TEXT NULL, created_at TEXT, updated_at TEXT, deleted_at TEXT NULL)' );
		$this->pdo->exec( 'CREATE TABLE wp_ff_preferences (user_id INT PRIMARY KEY, lang TEXT, currency TEXT, units TEXT, diet_flags TEXT NULL, consents TEXT NULL, updated_at TEXT)' );
		$this->pdo->exec( 'CREATE TABLE wp_ff_shopping_lists (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INT, name TEXT, is_default INT, created_at TEXT, updated_at TEXT, deleted_at TEXT NULL)' );
		$this->pdo->exec( 'CREATE TABLE wp_ff_shopping_items (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INT, list_id INT, name TEXT, quantity REAL, unit TEXT, category TEXT, est_price REAL NULL, checked INT, source TEXT, created_at TEXT, updated_at TEXT, deleted_at TEXT NULL)' );
		$this->pdo->exec( 'CREATE TABLE wp_ff_expenses (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INT, amount REAL, currency TEXT, category TEXT, store TEXT, spent_on TEXT, note TEXT, created_at TEXT, updated_at TEXT, deleted_at TEXT NULL)' );
		$this->pdo->exec( 'CREATE TABLE wp_ff_recipes (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INT, title TEXT, servings INT, minutes INT, ingredients TEXT, steps TEXT, favorite INT, created_at TEXT, updated_at TEXT, deleted_at TEXT NULL)' );
	}
	public function esc_like( $s ) { return addcslashes( $s, '_%\\' ); }
	public function prepare( $q, ...$a ) {
		$i = 0; $q = str_replace( '%%', '%%', $q );
		return preg_replace_callback( '/%([dsf])/', function ( $m ) use ( &$a, &$i ) { $v = $a[ $i++ ]; return 'd' === $m[1] ? (string) (int) $v : ( 'f' === $m[1] ? (string) (float) $v : $this->pdo->quote( (string) $v ) ); }, $q );
	}
	public function query( $q ) { return $this->pdo->exec( $q ); }
	public function get_var( $q ) { $r = $this->pdo->query( $q )->fetch( PDO::FETCH_NUM ); return $r ? $r[0] : null; }
	public function get_row( $q, $m = null ) { $r = $this->pdo->query( $q )->fetch( PDO::FETCH_ASSOC ); return $r ?: null; }
	public function get_results( $q, $m = null ) { return $this->pdo->query( $q )->fetchAll( PDO::FETCH_ASSOC ); }
	private function bind( $data ) { $o = array(); foreach ( $data as $k => $v ) { $o[ $k ] = null === $v ? 'NULL' : $this->pdo->quote( (string) $v ); } return $o; }
	public function insert( $t, $d ) { $b = $this->bind( $d ); $this->pdo->exec( "INSERT INTO $t (" . implode( ',', array_keys( $b ) ) . ') VALUES (' . implode( ',', $b ) . ')' ); $this->insert_id = (int) $this->pdo->lastInsertId(); return 1; }
	public function update( $t, $d, $w ) { $s = array(); foreach ( $this->bind( $d ) as $k => $v ) { $s[] = "$k = $v"; } $c = array(); foreach ( $this->bind( $w ) as $k => $v ) { $c[] = "$k = $v"; } return $this->pdo->exec( "UPDATE $t SET " . implode( ',', $s ) . ' WHERE ' . implode( ' AND ', $c ) ); }
}
$GLOBALS['wpdb'] = $wpdb = new FakeWpdb();
$fail = 0;
function check( $l, $c ) { global $fail; echo ( $c ? 'OK   ' : 'FAIL ' ) . $l . "\n"; if ( ! $c ) { $fail++; } }
