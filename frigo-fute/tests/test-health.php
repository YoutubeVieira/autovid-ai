<?php
/**
 * Test autonome (sans WordPress) : php tests/test-health.php
 * Vérifie la route /health avec de petits doubles de WordPress.
 */
define( 'ABSPATH', __DIR__ );
define( 'FF_VERSION', '0.0.7' );

class WP_REST_Response {
	public $data; public $status; public $headers = array();
	public function __construct( $data, $status ) { $this->data = $data; $this->status = $status; }
	public function header( $k, $v ) { $this->headers[ $k ] = $v; }
}
$GLOBALS['routes'] = array();
function register_rest_route( $ns, $route, $args ) { $GLOBALS['routes'][ $ns . $route ] = $args; }

if ( ! defined( 'HOUR_IN_SECONDS' ) ) { define( 'HOUR_IN_SECONDS', 3600 ); }
class WP_Error { public $code; public $data; public function __construct( $c = '', $m = '', $d = '' ) { $this->code = $c; $this->data = $d; } }
function get_current_user_id() { return 0; }
require __DIR__ . '/../includes/class-ff-rate-limit.php';
require __DIR__ . '/../includes/class-ff-auth.php';
require __DIR__ . '/../includes/class-ff-database.php';
require __DIR__ . '/../includes/class-ff-items.php';
require __DIR__ . '/../includes/class-ff-shopping.php';
require __DIR__ . '/../includes/class-ff-expenses.php';
require __DIR__ . '/../includes/class-ff-recipes.php';
require __DIR__ . '/../includes/class-ff-privacy.php';
require __DIR__ . '/../includes/class-ff-api.php';

$fail = 0;
function check( $label, $cond ) { global $fail; echo ( $cond ? 'OK   ' : 'FAIL ' ) . $label . "\n"; if ( ! $cond ) { $fail++; } }

$api = new FF_API();
$api->register_routes();
check( 'routes auth enregistrées', isset( $GLOBALS['routes']['frigo-fute/v1/auth/login'], $GLOBALS['routes']['frigo-fute/v1/auth/me'] ) );
check( 'route /health enregistrée', isset( $GLOBALS['routes']['frigo-fute/v1/health'] ) );
$r = $api->health();
check( 'statut HTTP 200', 200 === $r->status );
check( 'status = ok', 'ok' === $r->data['data']['status'] );
check( 'version exposée', FF_VERSION === $r->data['data']['version'] );
check( 'Cache-Control no-store', 'no-store' === $r->headers['Cache-Control'] );
check( 'aucune donnée utilisateur', array( 'status', 'plugin', 'version' ) === array_keys( $r->data['data'] ) );
exit( $fail ? 1 : 0 );
