<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/** RGPD : export de SES données et effacement de SES données (jamais celles d'un autre). */
class FF_Privacy {

	const TABLES = array( 'items', 'shopping_items', 'shopping_lists', 'expenses', 'recipes', 'preferences' );

	public static function export( $user_id ) {
		global $wpdb;
		$out = array( 'exported_at' => current_time( 'mysql', true ), 'user_id' => (int) $user_id );
		foreach ( self::TABLES as $short ) {
			$t               = FF_Database::table( $short );
			$out[ $short ] = $wpdb->get_results( $wpdb->prepare( "SELECT * FROM {$t} WHERE user_id = %d", $user_id ), ARRAY_A );
		}
		return $out;
	}

	/** Suppression définitive (pas douce) de toutes les données Frigo Futé de cet utilisateur. Ne touche pas au compte WordPress. */
	public static function erase( $user_id, $in ) {
		global $wpdb;
		if ( true !== ( $in['confirm'] ?? null ) ) {
			return FF_Auth::error( 'ff_confirm_required', 'Envoyez {"confirm": true} pour confirmer la suppression définitive.', 400 );
		}
		$counts = array();
		foreach ( self::TABLES as $short ) {
			$t               = FF_Database::table( $short );
			$counts[ $short ] = (int) $wpdb->query( $wpdb->prepare( "DELETE FROM {$t} WHERE user_id = %d", $user_id ) );
		}
		return array( 'erased' => true, 'rows' => $counts );
	}

	public function register_routes() {
		$ns   = FF_API::NAMESPACE_V1;
		$perm = array( 'FF_Auth', 'require_login' );
		register_rest_route( ( $ns ), '/privacy/export', array( 'methods' => 'GET', 'permission_callback' => $perm, 'callback' => function () {
			$uid = FF_Auth::current_user_id();
			if ( FF_Rate_Limit::hit( 'export', (string) $uid, 5, HOUR_IN_SECONDS ) ) {
				return FF_Auth::error( 'ff_rate_limited', 'Trop de demandes, réessayez plus tard.', 429 );
			}
			$r = new WP_REST_Response( array( 'data' => self::export( $uid ) ), 200 );
			$r->header( 'Cache-Control', 'private, no-store' );
			return $r;
		} ) );
		register_rest_route( $ns, '/privacy/data', array( 'methods' => 'DELETE', 'permission_callback' => $perm, 'callback' => function ( $req ) {
			$p   = $req->get_json_params();
			$res = self::erase( FF_Auth::current_user_id(), is_array( $p ) ? $p : array() );
			if ( is_wp_error( $res ) ) {
				return $res;
			}
			$r = new WP_REST_Response( array( 'data' => $res ), 200 );
			$r->header( 'Cache-Control', 'private, no-store' );
			return $r;
		} ) );
	}
}
