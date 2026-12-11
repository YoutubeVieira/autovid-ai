<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Dépenses alimentaires saisies PAR L'UTILISATEUR (montants réels). Aucune économie estimée n'est présentée comme réelle.
 * Tout est filtré par user_id ; l'objet d'autrui = 404.
 */
class FF_Expenses {

	const CURRENCIES = array( 'EUR', 'USD', 'BRL' );

	public static function format( $r ) {
		return array(
			'id'         => (int) $r['id'],
			'amount'     => (float) $r['amount'],
			'currency'   => $r['currency'],
			'category'   => $r['category'],
			'store'      => $r['store'],
			'spent_on'   => $r['spent_on'],
			'note'       => $r['note'],
			'created_at' => $r['created_at'],
			'updated_at' => $r['updated_at'],
		);
	}

	private static function row( $id, $user_id ) {
		global $wpdb;
		$t = FF_Database::table( 'expenses' );
		return $wpdb->get_row( $wpdb->prepare( "SELECT * FROM {$t} WHERE id = %d AND user_id = %d AND deleted_at IS NULL", $id, $user_id ), ARRAY_A );
	}

	private static function valid_date( $d ) {
		if ( ! is_string( $d ) || ! preg_match( '/^(\d{4})-(\d{2})-(\d{2})$/', $d, $m ) || ! checkdate( (int) $m[2], (int) $m[3], (int) $m[1] ) ) {
			return false;
		}
		return $d >= '2000-01-01' && $d <= gmdate( 'Y-m-d', time() + 2 * DAY_IN_SECONDS );
	}

	public static function validate( $in, $partial ) {
		$out = array();
		$bad = function ( $f ) {
			return FF_Auth::error( 'ff_invalid_' . $f, 'Valeur invalide : ' . $f, 400 );
		};
		if ( ! $partial || array_key_exists( 'amount', $in ) ) {
			if ( ! isset( $in['amount'] ) || ! is_numeric( $in['amount'] ) || $in['amount'] <= 0 || $in['amount'] > 99999999 ) {
				return $bad( 'amount' );
			}
			$out['amount'] = round( (float) $in['amount'], 2 );
		}
		if ( array_key_exists( 'currency', $in ) ) {
			if ( ! in_array( $in['currency'], self::CURRENCIES, true ) ) {
				return $bad( 'currency' );
			}
			$out['currency'] = $in['currency'];
		}
		if ( array_key_exists( 'category', $in ) ) {
			if ( ! in_array( $in['category'], FF_Shopping::CATEGORIES, true ) ) {
				return $bad( 'category' );
			}
			$out['category'] = $in['category'];
		}
		foreach ( array( 'store' => 80, 'note' => 200 ) as $f => $max ) {
			if ( array_key_exists( $f, $in ) ) {
				$v = trim( wp_strip_all_tags( (string) $in[ $f ] ) );
				if ( mb_strlen( $v ) > $max ) {
					return $bad( $f );
				}
				$out[ $f ] = $v;
			}
		}
		if ( array_key_exists( 'spent_on', $in ) ) {
			if ( ! self::valid_date( $in['spent_on'] ) ) {
				return $bad( 'spent_on' );
			}
			$out['spent_on'] = $in['spent_on'];
		}
		return $out;
	}

	public static function create( $user_id, $in ) {
		global $wpdb;
		$clean = self::validate( $in, false );
		if ( is_wp_error( $clean ) ) {
			return $clean;
		}
		$now  = current_time( 'mysql', true );
		$data = array_merge( array( 'currency' => 'EUR', 'category' => 'other', 'store' => '', 'note' => '', 'spent_on' => gmdate( 'Y-m-d' ) ), $clean, array( 'user_id' => $user_id, 'created_at' => $now, 'updated_at' => $now ) );
		$wpdb->insert( FF_Database::table( 'expenses' ), $data );
		return self::format( self::row( (int) $wpdb->insert_id, $user_id ) );
	}

	public static function update( $user_id, $id, $in ) {
		global $wpdb;
		if ( ! self::row( (int) $id, $user_id ) ) {
			return FF_Auth::error( 'ff_not_found', 'Introuvable.', 404 );
		}
		$clean = self::validate( $in, true );
		if ( is_wp_error( $clean ) ) {
			return $clean;
		}
		$clean['updated_at'] = current_time( 'mysql', true );
		$wpdb->update( FF_Database::table( 'expenses' ), $clean, array( 'id' => (int) $id, 'user_id' => $user_id ) );
		return self::format( self::row( (int) $id, $user_id ) );
	}

	public static function delete( $user_id, $id ) {
		global $wpdb;
		if ( ! self::row( (int) $id, $user_id ) ) {
			return FF_Auth::error( 'ff_not_found', 'Introuvable.', 404 );
		}
		$now = current_time( 'mysql', true );
		$wpdb->update( FF_Database::table( 'expenses' ), array( 'deleted_at' => $now, 'updated_at' => $now ), array( 'id' => (int) $id, 'user_id' => $user_id ) );
		return array( 'deleted' => true );
	}

	public static function list_all( $user_id, $args ) {
		global $wpdb;
		$t     = FF_Database::table( 'expenses' );
		$where = array( $wpdb->prepare( 'user_id = %d', $user_id ), 'deleted_at IS NULL' );
		if ( ! empty( $args['month'] ) ) {
			if ( ! preg_match( '/^\d{4}-(0[1-9]|1[0-2])$/', (string) $args['month'] ) ) {
				return FF_Auth::error( 'ff_invalid_month', 'Mois invalide (AAAA-MM).', 400 );
			}
			$where[] = $wpdb->prepare( 'spent_on >= %s AND spent_on <= %s', $args['month'] . '-01', $args['month'] . '-31' );
		}
		$per_page = max( 1, min( 100, (int) ( $args['per_page'] ?? 50 ) ) );
		$page     = max( 1, (int) ( $args['page'] ?? 1 ) );
		$w        = implode( ' AND ', $where );
		$total    = (int) $wpdb->get_var( "SELECT COUNT(*) FROM {$t} WHERE {$w}" );
		$rows     = $wpdb->get_results( $wpdb->prepare( "SELECT * FROM {$t} WHERE {$w} ORDER BY spent_on DESC, id DESC LIMIT %d OFFSET %d", $per_page, ( $page - 1 ) * $per_page ), ARRAY_A );
		return array( 'items' => array_map( array( __CLASS__, 'format' ), $rows ), 'meta' => array( 'total' => $total, 'page' => $page, 'per_page' => $per_page ) );
	}

	/** Totaux réels d'un mois, par devise (jamais de conversion ni de mélange de devises). */
	public static function summary( $user_id, $month ) {
		global $wpdb;
		if ( ! preg_match( '/^\d{4}-(0[1-9]|1[0-2])$/', (string) $month ) ) {
			return FF_Auth::error( 'ff_invalid_month', 'Mois invalide (AAAA-MM).', 400 );
		}
		$t    = FF_Database::table( 'expenses' );
		$rows = $wpdb->get_results( $wpdb->prepare( "SELECT currency, category, SUM(amount) AS total, COUNT(*) AS n FROM {$t} WHERE user_id = %d AND deleted_at IS NULL AND spent_on >= %s AND spent_on <= %s GROUP BY currency, category ORDER BY currency, category", $user_id, $month . '-01', $month . '-31' ), ARRAY_A );
		$by   = array();
		foreach ( $rows as $r ) {
			$c = $r['currency'];
			if ( ! isset( $by[ $c ] ) ) {
				$by[ $c ] = array( 'currency' => $c, 'total' => 0.0, 'count' => 0, 'by_category' => array() );
			}
			$by[ $c ]['total']                      += (float) $r['total'];
			$by[ $c ]['count']                      += (int) $r['n'];
			$by[ $c ]['by_category'][ $r['category'] ] = round( (float) $r['total'], 2 );
		}
		foreach ( $by as &$b ) {
			$b['total'] = round( $b['total'], 2 );
		}
		return array( 'month' => $month, 'real_spending' => array_values( $by ), 'note' => 'Montants saisis par vous. Aucune économie n\'est estimée ici.' );
	}

	private static function ok( $data, $meta = null, $status = 200 ) {
		$b = array( 'data' => $data );
		if ( $meta ) {
			$b['meta'] = $meta;
		}
		$r = new WP_REST_Response( $b, $status );
		$r->header( 'Cache-Control', 'private, no-store' );
		return $r;
	}

	private static function wrap( $res, $status = 200 ) {
		return is_wp_error( $res ) ? $res : self::ok( $res, null, $status );
	}

	private static function body( $request ) {
		$p = $request->get_json_params();
		return is_array( $p ) ? $p : (array) $request->get_params();
	}

	public function register_routes() {
		$ns   = FF_API::NAMESPACE_V1;
		$perm = array( 'FF_Auth', 'require_login' );
		$uid  = array( 'FF_Auth', 'current_user_id' );
		register_rest_route( $ns, '/expenses', array(
			array( 'methods' => 'GET', 'permission_callback' => $perm, 'callback' => function ( $r ) use ( $uid ) {
				$res = self::list_all( $uid(), $r->get_params() );
				return is_wp_error( $res ) ? $res : self::ok( $res['items'], $res['meta'] );
			} ),
			array( 'methods' => 'POST', 'permission_callback' => $perm, 'callback' => function ( $r ) use ( $uid ) {
				return self::wrap( self::create( $uid(), self::body( $r ) ), 201 );
			} ),
		) );
		register_rest_route( $ns, '/expenses/(?P<id>\d+)', array(
			array( 'methods' => 'PUT,PATCH', 'permission_callback' => $perm, 'callback' => function ( $r ) use ( $uid ) {
				return self::wrap( self::update( $uid(), $r['id'], self::body( $r ) ) );
			} ),
			array( 'methods' => 'DELETE', 'permission_callback' => $perm, 'callback' => function ( $r ) use ( $uid ) {
				return self::wrap( self::delete( $uid(), $r['id'] ) );
			} ),
		) );
		register_rest_route( $ns, '/budget/summary', array(
			array( 'methods' => 'GET', 'permission_callback' => $perm, 'callback' => function ( $r ) use ( $uid ) {
				return self::wrap( self::summary( $uid(), (string) ( $r->get_param( 'month' ) ?: gmdate( 'Y-m' ) ) ) );
			} ),
		) );
	}
}
