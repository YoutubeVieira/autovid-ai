<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/** Listes et articles de courses. Même règle que FF_Items : tout est filtré par user_id, l'objet d'autrui = 404. */
class FF_Shopping {

	const CATEGORIES = array( 'produce', 'meat', 'dairy', 'grocery', 'frozen', 'drinks', 'hygiene', 'cleaning', 'other' );
	const SOURCES    = array( 'manual', 'recipe', 'missing' );

	/* ---------- Listes ---------- */

	public static function ensure_default_list( $user_id ) {
		global $wpdb;
		$t  = FF_Database::table( 'shopping_lists' );
		$id = $wpdb->get_var( $wpdb->prepare( "SELECT id FROM {$t} WHERE user_id = %d AND is_default = 1 AND deleted_at IS NULL", $user_id ) );
		if ( $id ) {
			return (int) $id;
		}
		$now = current_time( 'mysql', true );
		$wpdb->insert( $t, array( 'user_id' => $user_id, 'name' => 'Courses', 'is_default' => 1, 'created_at' => $now, 'updated_at' => $now ) );
		return (int) $wpdb->insert_id;
	}

	public static function list_lists( $user_id ) {
		global $wpdb;
		self::ensure_default_list( $user_id );
		$t    = FF_Database::table( 'shopping_lists' );
		$rows = $wpdb->get_results( $wpdb->prepare( "SELECT id, name, is_default FROM {$t} WHERE user_id = %d AND deleted_at IS NULL ORDER BY is_default DESC, id ASC", $user_id ), ARRAY_A );
		return array_map( function ( $r ) {
			return array( 'id' => (int) $r['id'], 'name' => $r['name'], 'is_default' => (bool) $r['is_default'] );
		}, $rows );
	}

	public static function create_list( $user_id, $in ) {
		global $wpdb;
		$name = trim( wp_strip_all_tags( (string) ( $in['name'] ?? '' ) ) );
		if ( '' === $name || mb_strlen( $name ) > 100 ) {
			return FF_Auth::error( 'ff_invalid_name', 'Nom invalide.', 400 );
		}
		$now = current_time( 'mysql', true );
		$wpdb->insert( FF_Database::table( 'shopping_lists' ), array( 'user_id' => $user_id, 'name' => $name, 'is_default' => 0, 'created_at' => $now, 'updated_at' => $now ) );
		return array( 'id' => (int) $wpdb->insert_id, 'name' => $name, 'is_default' => false );
	}

	private static function list_owned( $list_id, $user_id ) {
		global $wpdb;
		$t = FF_Database::table( 'shopping_lists' );
		return (bool) $wpdb->get_var( $wpdb->prepare( "SELECT id FROM {$t} WHERE id = %d AND user_id = %d AND deleted_at IS NULL", $list_id, $user_id ) );
	}

	/* ---------- Articles ---------- */

	public static function format( $r ) {
		return array(
			'id'         => (int) $r['id'],
			'list_id'    => (int) $r['list_id'],
			'name'       => $r['name'],
			'quantity'   => (float) $r['quantity'],
			'unit'       => $r['unit'],
			'category'   => $r['category'],
			'est_price'  => null === $r['est_price'] ? null : (float) $r['est_price'],
			'checked'    => (bool) $r['checked'],
			'source'     => $r['source'],
			'created_at' => $r['created_at'],
			'updated_at' => $r['updated_at'],
		);
	}

	private static function row( $id, $user_id ) {
		global $wpdb;
		$t = FF_Database::table( 'shopping_items' );
		return $wpdb->get_row( $wpdb->prepare( "SELECT * FROM {$t} WHERE id = %d AND user_id = %d AND deleted_at IS NULL", $id, $user_id ), ARRAY_A );
	}

	public static function validate( $in, $user_id, $partial ) {
		$out = array();
		$bad = function ( $f ) {
			return FF_Auth::error( 'ff_invalid_' . $f, 'Valeur invalide : ' . $f, 400 );
		};
		if ( ! $partial || array_key_exists( 'name', $in ) ) {
			$n = trim( wp_strip_all_tags( (string) ( $in['name'] ?? '' ) ) );
			if ( '' === $n || mb_strlen( $n ) > 120 ) {
				return $bad( 'name' );
			}
			$out['name'] = $n;
		}
		if ( array_key_exists( 'quantity', $in ) ) {
			if ( ! is_numeric( $in['quantity'] ) || $in['quantity'] < 0 || $in['quantity'] > 99999999 ) {
				return $bad( 'quantity' );
			}
			$out['quantity'] = round( (float) $in['quantity'], 2 );
		}
		if ( array_key_exists( 'unit', $in ) ) {
			$u = trim( wp_strip_all_tags( (string) $in['unit'] ) );
			if ( mb_strlen( $u ) > 20 ) {
				return $bad( 'unit' );
			}
			$out['unit'] = $u;
		}
		if ( array_key_exists( 'category', $in ) ) {
			if ( ! in_array( $in['category'], self::CATEGORIES, true ) ) {
				return $bad( 'category' );
			}
			$out['category'] = $in['category'];
		}
		if ( array_key_exists( 'est_price', $in ) ) {
			if ( null === $in['est_price'] || '' === $in['est_price'] ) {
				$out['est_price'] = null;
			} elseif ( ! is_numeric( $in['est_price'] ) || $in['est_price'] < 0 || $in['est_price'] > 99999999 ) {
				return $bad( 'est_price' );
			} else {
				$out['est_price'] = round( (float) $in['est_price'], 2 );
			}
		}
		if ( array_key_exists( 'checked', $in ) ) {
			$out['checked'] = filter_var( $in['checked'], FILTER_VALIDATE_BOOLEAN ) ? 1 : 0;
		}
		if ( array_key_exists( 'source', $in ) ) {
			if ( ! in_array( $in['source'], self::SOURCES, true ) ) {
				return $bad( 'source' );
			}
			$out['source'] = $in['source'];
		}
		if ( array_key_exists( 'list_id', $in ) && null !== $in['list_id'] ) {
			if ( ! self::list_owned( (int) $in['list_id'], $user_id ) ) {
				return $bad( 'list_id' );
			}
			$out['list_id'] = (int) $in['list_id'];
		}
		return $out;
	}

	public static function create_item( $user_id, $in ) {
		global $wpdb;
		$clean = self::validate( $in, $user_id, false );
		if ( is_wp_error( $clean ) ) {
			return $clean;
		}
		if ( empty( $clean['list_id'] ) ) {
			$clean['list_id'] = self::ensure_default_list( $user_id );
		}
		$now  = current_time( 'mysql', true );
		$data = array_merge( array( 'quantity' => 1, 'unit' => '', 'category' => 'other', 'checked' => 0, 'source' => 'manual' ), $clean, array( 'user_id' => $user_id, 'created_at' => $now, 'updated_at' => $now ) );
		$wpdb->insert( FF_Database::table( 'shopping_items' ), $data );
		return self::format( self::row( (int) $wpdb->insert_id, $user_id ) );
	}

	public static function update_item( $user_id, $id, $in ) {
		global $wpdb;
		if ( ! self::row( (int) $id, $user_id ) ) {
			return FF_Auth::error( 'ff_not_found', 'Introuvable.', 404 );
		}
		$clean = self::validate( $in, $user_id, true );
		if ( is_wp_error( $clean ) ) {
			return $clean;
		}
		$clean['updated_at'] = current_time( 'mysql', true );
		$wpdb->update( FF_Database::table( 'shopping_items' ), $clean, array( 'id' => (int) $id, 'user_id' => $user_id ) );
		return self::format( self::row( (int) $id, $user_id ) );
	}

	public static function delete_item( $user_id, $id ) {
		global $wpdb;
		if ( ! self::row( (int) $id, $user_id ) ) {
			return FF_Auth::error( 'ff_not_found', 'Introuvable.', 404 );
		}
		$now = current_time( 'mysql', true );
		$wpdb->update( FF_Database::table( 'shopping_items' ), array( 'deleted_at' => $now, 'updated_at' => $now ), array( 'id' => (int) $id, 'user_id' => $user_id ) );
		return array( 'deleted' => true );
	}

	public static function list_items( $user_id, $args ) {
		global $wpdb;
		$t     = FF_Database::table( 'shopping_items' );
		$where = array( $wpdb->prepare( 'user_id = %d', $user_id ), 'deleted_at IS NULL' );
		if ( ! empty( $args['list_id'] ) ) {
			$where[] = $wpdb->prepare( 'list_id = %d', (int) $args['list_id'] );
		}
		$per_page = max( 1, min( 100, (int) ( $args['per_page'] ?? 50 ) ) );
		$page     = max( 1, (int) ( $args['page'] ?? 1 ) );
		$w        = implode( ' AND ', $where );
		$total    = (int) $wpdb->get_var( "SELECT COUNT(*) FROM {$t} WHERE {$w}" );
		$rows     = $wpdb->get_results( $wpdb->prepare( "SELECT * FROM {$t} WHERE {$w} ORDER BY id ASC LIMIT %d OFFSET %d", $per_page, ( $page - 1 ) * $per_page ), ARRAY_A );
		return array( 'items' => array_map( array( __CLASS__, 'format' ), $rows ), 'meta' => array( 'total' => $total, 'page' => $page, 'per_page' => $per_page ) );
	}

	/* ---------- Routes ---------- */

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
		register_rest_route( $ns, '/shopping-lists', array(
			array( 'methods' => 'GET', 'permission_callback' => $perm, 'callback' => function () use ( $uid ) {
				return self::ok( self::list_lists( $uid() ) );
			} ),
			array( 'methods' => 'POST', 'permission_callback' => $perm, 'callback' => function ( $r ) use ( $uid ) {
				return self::wrap( self::create_list( $uid(), self::body( $r ) ), 201 );
			} ),
		) );
		register_rest_route( $ns, '/shopping-items', array(
			array( 'methods' => 'GET', 'permission_callback' => $perm, 'callback' => function ( $r ) use ( $uid ) {
				$res = self::list_items( $uid(), $r->get_params() );
				return self::ok( $res['items'], $res['meta'] );
			} ),
			array( 'methods' => 'POST', 'permission_callback' => $perm, 'callback' => function ( $r ) use ( $uid ) {
				return self::wrap( self::create_item( $uid(), self::body( $r ) ), 201 );
			} ),
		) );
		register_rest_route( $ns, '/shopping-items/(?P<id>\d+)', array(
			array( 'methods' => 'PUT,PATCH', 'permission_callback' => $perm, 'callback' => function ( $r ) use ( $uid ) {
				return self::wrap( self::update_item( $uid(), $r['id'], self::body( $r ) ) );
			} ),
			array( 'methods' => 'DELETE', 'permission_callback' => $perm, 'callback' => function ( $r ) use ( $uid ) {
				return self::wrap( self::delete_item( $uid(), $r['id'] ) );
			} ),
		) );
	}
}
