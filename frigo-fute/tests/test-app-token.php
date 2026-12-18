<?php
/** php tests/test-app-token.php — route /auth/app-token (faux WordPress). */
require __DIR__ . '/fake-wp.php';
$GLOBALS['ssl'] = true; $GLOBALS['good'] = true;
function is_ssl() { return $GLOBALS['ssl']; }
function apply_filters( $t, $v ) { return $v; }
function sanitize_text_field( $s ) { return trim( strip_tags( $s ) ); }
function wp_authenticate( $e, $p ) { return ( $GLOBALS['good'] && 'secret-long-1' === $p ) ? (object) array( 'ID' => 5, 'user_login' => $e ) : new WP_Error( 'bad' ); }
function wp_is_application_passwords_available_for_user() { return true; }
class WP_Application_Passwords { public static $last; public static function create_new_application_password( $id, $a ) { self::$last = $a; return array( 'abcd efgh ijkl', array() ); } }
class Req { public $p; function __construct( $p ) { $this->p = $p; } function get_param( $k ) { return $this->p[ $k ] ?? null; } }
require __DIR__ . '/../includes/class-ff-rate-limit.php';
require __DIR__ . '/../includes/class-ff-auth.php';
$a = new FF_Auth();
$r = $a->app_token( new Req( array( 'email' => 'a@b.fr', 'password' => 'secret-long-1', 'device' => 'Pixel <b>7</b>' ) ) );
check( 'identifiants valides → 201 + mot de passe d\'application', 201 === $r->status && 'abcd efgh ijkl' === $r->data['data']['app_password'] );
check( 'nom d\'appareil nettoyé', 'Frigo Futé – Pixel 7' === WP_Application_Passwords::$last['name'] );
check( 'réponse non cachable', 'no-store' === $r->headers['Cache-Control'] );
$r = $a->app_token( new Req( array( 'email' => 'a@b.fr', 'password' => 'faux' ) ) );
check( 'mauvais mot de passe → 401', is_wp_error( $r ) && 401 === $r->data['status'] );
$GLOBALS['ssl'] = false;
$r = $a->app_token( new Req( array( 'email' => 'c@d.fr', 'password' => 'secret-long-1' ) ) );
check( 'sans HTTPS → 403', is_wp_error( $r ) && 403 === $r->data['status'] );
$GLOBALS['ssl'] = true; $c = 0;
for ( $i = 0; $i < 10; $i++ ) { $r = $a->app_token( new Req( array( 'email' => 'x@y.fr', 'password' => 'faux' ) ) ); if ( is_wp_error( $r ) && 429 === $r->data['status'] ) { $c++; } }
check( 'limitation de débit (429 après 8 essais)', 2 === $c );
exit( $fail ? 1 : 0 );
