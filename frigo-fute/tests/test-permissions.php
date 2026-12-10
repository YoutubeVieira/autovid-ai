<?php
/** php tests/test-permissions.php — permissions, validation, limitation de débit (faux WordPress). */
define( 'ABSPATH', __DIR__ );
define( 'HOUR_IN_SECONDS', 3600 ); define( 'MINUTE_IN_SECONDS', 60 );
class WP_Error { public $code; public $data; public function __construct( $c = '', $m = '', $d = '' ) { $this->code = $c; $this->data = $d; } }
function is_wp_error( $x ) { return $x instanceof WP_Error; }
$GLOBALS['uid'] = 0; $GLOBALS['tr'] = array();
function get_current_user_id() { return $GLOBALS['uid']; }
function sanitize_email( $e ) { return trim( strtolower( $e ) ); }
function is_email( $e ) { return (bool) filter_var( $e, FILTER_VALIDATE_EMAIL ); }
function get_transient( $k ) { return $GLOBALS['tr'][ $k ] ?? false; }
function set_transient( $k, $v ) { $GLOBALS['tr'][ $k ] = $v; }
function wp_unslash( $v ) { return $v; }
require __DIR__ . '/../includes/class-ff-rate-limit.php';
require __DIR__ . '/../includes/class-ff-auth.php';

$fail = 0;
function check( $l, $c ) { global $fail; echo ( $c ? 'OK   ' : 'FAIL ' ) . $l . "\n"; if ( ! $c ) { $fail++; } }

$r = FF_Auth::require_login();
check( 'visiteur anonyme : 401', is_wp_error( $r ) && 401 === $r->data['status'] );
$GLOBALS['uid'] = 7;
check( 'utilisateur connecté : accès accordé', true === FF_Auth::require_login() );
check( 'identité = get_current_user_id()', 7 === FF_Auth::current_user_id() );

check( 'e-mail invalide refusé', is_wp_error( FF_Auth::validate_registration( 'pas-un-email', 'motdepasse123' ) ) );
check( 'mot de passe trop court refusé', is_wp_error( FF_Auth::validate_registration( 'a@b.fr', 'court' ) ) );
check( 'mot de passe trop long refusé', is_wp_error( FF_Auth::validate_registration( 'a@b.fr', str_repeat( 'x', 201 ) ) ) );
$ok = FF_Auth::validate_registration( ' A@B.fr ', 'motdepasse123' );
check( 'entrée valide acceptée et nettoyée', is_array( $ok ) && 'a@b.fr' === $ok['email'] );

$limited = false;
for ( $i = 0; $i < 6; $i++ ) { $limited = FF_Rate_Limit::hit( 'login', 'ip1', 5, 900 ); }
check( 'limite atteinte à la 6e tentative', true === $limited );
check( 'autre IP non bloquée', false === FF_Rate_Limit::hit( 'login', 'ip2', 5, 900 ) );
$_SERVER['REMOTE_ADDR'] = 'pas une ip';
check( 'IP invalide → unknown', 'unknown' === FF_Rate_Limit::client_ip() );
exit( $fail ? 1 : 0 );
