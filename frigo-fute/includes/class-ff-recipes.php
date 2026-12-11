<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Recettes personnelles de l'utilisateur (ses propres recettes, jamais copiées d'un autre site).
 * Le « match » compare uniquement les NOMS d'ingrédients à l'inventaire : il ne juge ni la sécurité d'un aliment ni les allergènes.
 */
class FF_Recipes {

	public static function norm( $s ) {
		$s = mb_strtolower( (string) $s );
		$s = str_replace( array( 'œ', 'æ' ), array( 'oe', 'ae' ), $s );
		$t = function_exists( 'iconv' ) ? @iconv( 'UTF-8', 'ASCII//TRANSLIT//IGNORE', $s ) : false;
		return trim( preg_replace( '/[^a-z0-9 ]+/', '', false === $t ? $s : $t ) );
	}

	public static function format( $r ) {
		return array(
			'id'          => (int) $r['id'],
			'title'       => $r['title'],
			'servings'    => (int) $r['servings'],
			'minutes'     => (int) $r['minutes'],
			'ingredients' => json_decode( $r['ingredients'], true ) ?: array(),
			'steps'       => json_decode( $r['steps'], true ) ?: array(),
			'favorite'    => (bool) $r['favorite'],
			'created_at'  => $r['created_at'],
			'updated_at'  => $r['updated_at'],
		);
	}

	private static function row( $id, $user_id ) {
		global $wpdb;
		$t = FF_Database::table( 'recipes' );
		return $wpdb->get_row( $wpdb->prepare( "SELECT * FROM {$t} WHERE id = %d AND user_id = %d AND deleted_at IS NULL", $id, $user_id ), ARRAY_A );
	}

	public static function validate( $in, $partial ) {
		$out = array();
		$bad = function ( $f ) {
			return FF_Auth::error( 'ff_invalid_' . $f, 'Valeur invalide : ' . $f, 400 );
		};
		if ( ! $partial || array_key_exists( 'title', $in ) ) {
			$v = trim( wp_strip_all_tags( (string) ( $in['title'] ?? '' ) ) );
			if ( '' === $v || mb_strlen( $v ) > 120 ) {
				return $bad( 'title' );
			}
			$out['title'] = $v;
		}
		foreach ( array( 'servings' => array( 1, 100 ), 'minutes' => array( 0, 1440 ) ) as $f => $rg ) {
			if ( array_key_exists( $f, $in ) ) {
				if ( ! is_numeric( $in[ $f ] ) || $in[ $f ] < $rg[0] || $in[ $f ] > $rg[1] ) {
					return $bad( $f );
				}
				$out[ $f ] = (int) $in[ $f ];
			}
		}
		if ( ! $partial || array_key_exists( 'ingredients', $in ) ) {
			$ing = $in['ingredients'] ?? null;
			if ( ! is_array( $ing ) || count( $ing ) < 1 || count( $ing ) > 60 ) {
				return $bad( 'ingredients' );
			}
			$clean = array();
			foreach ( $ing as $x ) {
				$n = is_array( $x ) ? trim( wp_strip_all_tags( (string) ( $x['name'] ?? '' ) ) ) : '';
				if ( '' === $n || mb_strlen( $n ) > 80 ) {
					return $bad( 'ingredients' );
				}
				$q = $x['quantity'] ?? null;
				if ( null !== $q && ( ! is_numeric( $q ) || $q < 0 || $q > 99999 ) ) {
					return $bad( 'ingredients' );
				}
				$clean[] = array( 'name' => $n, 'quantity' => null === $q ? null : (float) $q, 'unit' => mb_substr( trim( wp_strip_all_tags( (string) ( $x['unit'] ?? '' ) ) ), 0, 20 ) );
			}
			$out['ingredients'] = json_encode( $clean, JSON_UNESCAPED_UNICODE );
		}
		if ( ! $partial || array_key_exists( 'steps', $in ) ) {
			$st = $in['steps'] ?? array();
			if ( ! is_array( $st ) || count( $st ) > 40 ) {
				return $bad( 'steps' );
			}
			$clean = array();
			foreach ( $st as $s ) {
				$s = trim( wp_strip_all_tags( (string) $s ) );
				if ( mb_strlen( $s ) > 1000 ) {
					return $bad( 'steps' );
				}
				if ( '' !== $s ) {
					$clean[] = $s;
				}
			}
			$out['steps'] = json_encode( $clean, JSON_UNESCAPED_UNICODE );
		}
		if ( array_key_exists( 'favorite', $in ) ) {
			$out['favorite'] = filter_var( $in['favorite'], FILTER_VALIDATE_BOOLEAN ) ? 1 : 0;
		}
		return $out;
	}

	public static function create( $user_id, $in ) {
		global $wpdb;
		if ( (int) $wpdb->get_var( $wpdb->prepare( 'SELECT COUNT(*) FROM ' . FF_Database::table( 'recipes' ) . ' WHERE user_id = %d AND deleted_at IS NULL', $user_id ) ) >= 500 ) {
			return FF_Auth::error( 'ff_quota', 'Limite de 500 recettes atteinte.', 400 );
		}
		$clean = self::validate( $in, false );
		if ( is_wp_error( $clean ) ) {
			return $clean;
		}
		$now  = current_time( 'mysql', true );
		$data = array_merge( array( 'servings' => 2, 'minutes' => 0, 'favorite' => 0 ), $clean, array( 'user_id' => $user_id, 'created_at' => $now, 'updated_at' => $now ) );
		$wpdb->insert( FF_Database::table( 'recipes' ), $data );
		return self::format( self::row( (int) $wpdb->insert_id, $user_id ) );
	}

	public static function get( $user_id, $id ) {
		$r = self::row( (int) $id, $user_id );
		return $r ? self::format( $r ) : FF_Auth::error( 'ff_not_found', 'Introuvable.', 404 );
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
		$wpdb->update( FF_Database::table( 'recipes' ), $clean, array( 'id' => (int) $id, 'user_id' => $user_id ) );
		return self::format( self::row( (int) $id, $user_id ) );
	}

	public static function delete( $user_id, $id ) {
		global $wpdb;
		if ( ! self::row( (int) $id, $user_id ) ) {
			return FF_Auth::error( 'ff_not_found', 'Introuvable.', 404 );
		}
		$now = current_time( 'mysql', true );
		$wpdb->update( FF_Database::table( 'recipes' ), array( 'deleted_at' => $now, 'updated_at' => $now ), array( 'id' => (int) $id, 'user_id' => $user_id ) );
		return array( 'deleted' => true );
	}

	public static function list_all( $user_id, $args ) {
		global $wpdb;
		$t        = FF_Database::table( 'recipes' );
		$per_page = max( 1, min( 100, (int) ( $args['per_page'] ?? 50 ) ) );
		$page     = max( 1, (int) ( $args['page'] ?? 1 ) );
		$total    = (int) $wpdb->get_var( $wpdb->prepare( "SELECT COUNT(*) FROM {$t} WHERE user_id = %d AND deleted_at IS NULL", $user_id ) );
		$rows     = $wpdb->get_results( $wpdb->prepare( "SELECT * FROM {$t} WHERE user_id = %d AND deleted_at IS NULL ORDER BY favorite DESC, id DESC LIMIT %d OFFSET %d", $user_id, $per_page, ( $page - 1 ) * $per_page ), ARRAY_A );
		return array( 'items' => array_map( array( __CLASS__, 'format' ), $rows ), 'meta' => array( 'total' => $total, 'page' => $page, 'per_page' => $per_page ) );
	}

	/** Recettes de l'utilisateur classées selon les ingrédients (par nom) déjà présents dans SON inventaire. */
	public static function match( $user_id ) {
		global $wpdb;
		$it    = FF_Database::table( 'items' );
		$rows  = $wpdb->get_results( $wpdb->prepare( "SELECT name FROM {$it} WHERE user_id = %d AND deleted_at IS NULL AND quantity > 0", $user_id ), ARRAY_A );
		$names = array_map( array( __CLASS__, 'norm' ), array_column( $rows, 'name' ) );
		// Comparaison par MOTS entiers : « oeufs » correspond à « oeufs frais », mais « a » ne correspond à rien par hasard.
		$have = function ( $ing ) use ( $names ) {
			$w = array_filter( explode( ' ', self::norm( $ing ) ) );
			if ( ! $w ) {
				return false;
			}
			foreach ( $names as $h ) {
				$hw = array_filter( explode( ' ', $h ) );
				if ( $hw && ( ! array_diff( $w, $hw ) || ! array_diff( $hw, $w ) ) ) {
					return true;
				}
			}
			return false;
		};
		$out = array();
		foreach ( self::list_all( $user_id, array( 'per_page' => 100 ) )['items'] as $r ) {
			$have_l = array();
			$miss_l = array();
			foreach ( $r['ingredients'] as $i ) {
				if ( $have( $i['name'] ) ) {
					$have_l[] = $i['name'];
				} else {
					$miss_l[] = $i['name'];
				}
			}
			$out[] = array( 'recipe' => $r, 'have' => $have_l, 'missing' => $miss_l, 'complete' => ! $miss_l );
		}
		usort( $out, function ( $a, $b ) {
			return count( $a['missing'] ) <=> count( $b['missing'] );
		} );
		return array( 'matches' => $out, 'note' => 'Comparaison par nom uniquement : vérifiez les allergènes et l\'état des aliments vous-même.' );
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
		register_rest_route( $ns, '/recipes', array(
			array( 'methods' => 'GET', 'permission_callback' => $perm, 'callback' => function ( $r ) use ( $uid ) {
				$res = self::list_all( $uid(), $r->get_params() );
				return self::ok( $res['items'], $res['meta'] );
			} ),
			array( 'methods' => 'POST', 'permission_callback' => $perm, 'callback' => function ( $r ) use ( $uid ) {
				return self::wrap( self::create( $uid(), self::body( $r ) ), 201 );
			} ),
		) );
		register_rest_route( $ns, '/recipes/match', array(
			array( 'methods' => 'GET', 'permission_callback' => $perm, 'callback' => function () use ( $uid ) {
				return self::ok( self::match( $uid() ) );
			} ),
		) );
		register_rest_route( $ns, '/recipes/(?P<id>\d+)', array(
			array( 'methods' => 'GET', 'permission_callback' => $perm, 'callback' => function ( $r ) use ( $uid ) {
				return self::wrap( self::get( $uid(), $r['id'] ) );
			} ),
			array( 'methods' => 'PUT,PATCH', 'permission_callback' => $perm, 'callback' => function ( $r ) use ( $uid ) {
				return self::wrap( self::update( $uid(), $r['id'], self::body( $r ) ) );
			} ),
			array( 'methods' => 'DELETE', 'permission_callback' => $perm, 'callback' => function ( $r ) use ( $uid ) {
				return self::wrap( self::delete( $uid(), $r['id'] ) );
			} ),
		) );
	}
}
