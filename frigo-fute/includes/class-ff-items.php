<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Aliments, catégories et préférences. Chaque requête est filtrée par user_id (identité WordPress).
 * Un objet d'un autre utilisateur est traité comme inexistant (404), jamais 403.
 */
class FF_Items {

	const LOCATIONS  = array( 'fridge', 'freezer', 'pantry', 'other' );
	const DATE_TYPES = array( 'use_by', 'best_before', 'unknown' );
	const CURRENCIES = array( 'EUR', 'USD', 'BRL' );
	const LANGS      = array( 'fr-FR', 'en-US', 'pt-BR' );
	const SORTS      = array( 'date' => 'date_value IS NULL, date_value ASC, id ASC', 'name' => 'name ASC, id ASC', 'created' => 'created_at DESC, id DESC' );

	/* ---------- Validation ---------- */

	/** Retourne array(champs nettoyés) ou WP_Error. $partial = true pour une mise à jour. */
	public static function validate( $in, $user_id, $partial = false ) {
		$out = array();
		$bad = function ( $field ) {
			return FF_Auth::error( 'ff_invalid_' . $field, 'Valeur invalide : ' . $field, 400 );
		};
		if ( ! $partial || array_key_exists( 'name', $in ) ) {
			$name = trim( wp_strip_all_tags( (string) ( $in['name'] ?? '' ) ) );
			if ( '' === $name || mb_strlen( $name ) > 120 ) {
				return $bad( 'name' );
			}
			$out['name'] = $name;
		}
		if ( array_key_exists( 'quantity', $in ) ) {
			if ( ! is_numeric( $in['quantity'] ) || $in['quantity'] < 0 || $in['quantity'] > 99999999 ) {
				return $bad( 'quantity' );
			}
			$out['quantity'] = round( (float) $in['quantity'], 2 );
		}
		if ( array_key_exists( 'unit', $in ) ) {
			$unit = trim( wp_strip_all_tags( (string) $in['unit'] ) );
			if ( mb_strlen( $unit ) > 20 ) {
				return $bad( 'unit' );
			}
			$out['unit'] = $unit;
		}
		if ( array_key_exists( 'location', $in ) ) {
			if ( ! in_array( $in['location'], self::LOCATIONS, true ) ) {
				return $bad( 'location' );
			}
			$out['location'] = $in['location'];
		}
		if ( array_key_exists( 'date_type', $in ) ) {
			if ( ! in_array( $in['date_type'], self::DATE_TYPES, true ) ) {
				return $bad( 'date_type' );
			}
			$out['date_type'] = $in['date_type'];
		}
		if ( array_key_exists( 'date_value', $in ) ) {
			if ( null === $in['date_value'] || '' === $in['date_value'] ) {
				$out['date_value'] = null;
			} else {
				$d = DateTime::createFromFormat( 'Y-m-d', (string) $in['date_value'] );
				if ( ! $d || $d->format( 'Y-m-d' ) !== $in['date_value'] ) {
					return $bad( 'date_value' );
				}
				$out['date_value'] = $in['date_value'];
			}
		}
		if ( array_key_exists( 'price', $in ) ) {
			if ( null === $in['price'] || '' === $in['price'] ) {
				$out['price'] = null;
			} elseif ( ! is_numeric( $in['price'] ) || $in['price'] < 0 || $in['price'] > 99999999 ) {
				return $bad( 'price' );
			} else {
				$out['price'] = round( (float) $in['price'], 2 );
			}
		}
		if ( array_key_exists( 'currency', $in ) ) {
			if ( ! in_array( $in['currency'], self::CURRENCIES, true ) ) {
				return $bad( 'currency' );
			}
			$out['currency'] = $in['currency'];
		}
		if ( array_key_exists( 'brand', $in ) ) {
			$brand = trim( wp_strip_all_tags( (string) $in['brand'] ) );
			if ( mb_strlen( $brand ) > 100 ) {
				return $bad( 'brand' );
			}
			$out['brand'] = $brand;
		}
		if ( array_key_exists( 'barcode', $in ) ) {
			if ( '' !== (string) $in['barcode'] && ! preg_match( '/^[0-9]{6,32}$/', (string) $in['barcode'] ) ) {
				return $bad( 'barcode' );
			}
			$out['barcode'] = (string) $in['barcode'];
		}
		if ( array_key_exists( 'notes', $in ) ) {
			$notes = trim( wp_strip_all_tags( (string) $in['notes'] ) );
			if ( mb_strlen( $notes ) > 1000 ) {
				return $bad( 'notes' );
			}
			$out['notes'] = $notes;
		}
		if ( array_key_exists( 'category_id', $in ) ) {
			if ( null === $in['category_id'] || '' === $in['category_id'] ) {
				$out['category_id'] = null;
			} else {
				$cid = (int) $in['category_id'];
				if ( $cid < 1 || ! self::category_visible( $cid, $user_id ) ) {
					return $bad( 'category_id' );
				}
				$out['category_id'] = $cid;
			}
		}
		return $out;
	}

	/** Une catégorie est utilisable si elle est système (user_id 0) ou appartient à l'utilisateur. */
	public static function category_visible( $cid, $user_id ) {
		global $wpdb;
		$t = FF_Database::table( 'categories' );
		return (bool) $wpdb->get_var( $wpdb->prepare( "SELECT id FROM {$t} WHERE id = %d AND (user_id = 0 OR user_id = %d)", $cid, $user_id ) );
	}

	/* ---------- Aliments ---------- */

	public static function format_item( $r ) {
		return array(
			'id'          => (int) $r['id'],
			'name'        => $r['name'],
			'category_id' => null === $r['category_id'] ? null : (int) $r['category_id'],
			'quantity'    => (float) $r['quantity'],
			'unit'        => $r['unit'],
			'location'    => $r['location'],
			'date_value'  => $r['date_value'],
			'date_type'   => $r['date_type'],
			'price'       => null === $r['price'] ? null : (float) $r['price'],
			'currency'    => $r['currency'],
			'brand'       => $r['brand'],
			'barcode'     => $r['barcode'],
			'notes'       => $r['notes'],
			'created_at'  => $r['created_at'],
			'updated_at'  => $r['updated_at'],
		);
	}

	private static function row( $id, $user_id ) {
		global $wpdb;
		$t = FF_Database::table( 'items' );
		return $wpdb->get_row( $wpdb->prepare( "SELECT * FROM {$t} WHERE id = %d AND user_id = %d AND deleted_at IS NULL", $id, $user_id ), ARRAY_A );
	}

	public static function create( $user_id, $in ) {
		global $wpdb;
		$clean = self::validate( $in, $user_id, false );
		if ( is_wp_error( $clean ) ) {
			return $clean;
		}
		$now  = current_time( 'mysql', true );
		$data = array_merge(
			array( 'quantity' => 1, 'unit' => '', 'location' => 'fridge', 'date_type' => 'unknown', 'currency' => 'EUR', 'brand' => '', 'barcode' => '', 'notes' => '' ),
			$clean,
			array( 'user_id' => $user_id, 'created_at' => $now, 'updated_at' => $now )
		);
		$wpdb->insert( FF_Database::table( 'items' ), $data );
		return self::format_item( self::row( (int) $wpdb->insert_id, $user_id ) );
	}

	public static function get( $user_id, $id ) {
		$r = self::row( (int) $id, $user_id );
		return $r ? self::format_item( $r ) : FF_Auth::error( 'ff_not_found', 'Introuvable.', 404 );
	}

	public static function update( $user_id, $id, $in ) {
		global $wpdb;
		if ( ! self::row( (int) $id, $user_id ) ) {
			return FF_Auth::error( 'ff_not_found', 'Introuvable.', 404 );
		}
		$clean = self::validate( $in, $user_id, true );
		if ( is_wp_error( $clean ) ) {
			return $clean;
		}
		$clean['updated_at'] = current_time( 'mysql', true );
		$wpdb->update( FF_Database::table( 'items' ), $clean, array( 'id' => (int) $id, 'user_id' => $user_id ) );
		return self::get( $user_id, $id );
	}

	/** Suppression douce (conservée pour la synchronisation entre appareils). */
	public static function delete( $user_id, $id ) {
		global $wpdb;
		if ( ! self::row( (int) $id, $user_id ) ) {
			return FF_Auth::error( 'ff_not_found', 'Introuvable.', 404 );
		}
		$now = current_time( 'mysql', true );
		$wpdb->update( FF_Database::table( 'items' ), array( 'deleted_at' => $now, 'updated_at' => $now ), array( 'id' => (int) $id, 'user_id' => $user_id ) );
		return array( 'deleted' => true );
	}

	public static function list_items( $user_id, $args ) {
		global $wpdb;
		$t     = FF_Database::table( 'items' );
		$where = array( $wpdb->prepare( 'user_id = %d', $user_id ), 'deleted_at IS NULL' );
		if ( ! empty( $args['location'] ) && in_array( $args['location'], self::LOCATIONS, true ) ) {
			$where[] = $wpdb->prepare( 'location = %s', $args['location'] );
		}
		if ( isset( $args['q'] ) && '' !== trim( (string) $args['q'] ) ) {
			$where[] = $wpdb->prepare( 'name LIKE %s', '%' . $wpdb->esc_like( trim( (string) $args['q'] ) ) . '%' );
		}
		if ( ! empty( $args['expiring_days'] ) && is_numeric( $args['expiring_days'] ) ) {
			$where[] = $wpdb->prepare( 'date_value IS NOT NULL AND date_value <= %s', gmdate( 'Y-m-d', time() + 86400 * (int) $args['expiring_days'] ) );
		}
		$order    = self::SORTS[ $args['sort'] ?? 'date' ] ?? self::SORTS['date'];
		$per_page = max( 1, min( 100, (int) ( $args['per_page'] ?? 50 ) ) );
		$page     = max( 1, (int) ( $args['page'] ?? 1 ) );
		$w        = implode( ' AND ', $where );
		$total    = (int) $wpdb->get_var( "SELECT COUNT(*) FROM {$t} WHERE {$w}" );
		$rows     = $wpdb->get_results( $wpdb->prepare( "SELECT * FROM {$t} WHERE {$w} ORDER BY {$order} LIMIT %d OFFSET %d", $per_page, ( $page - 1 ) * $per_page ), ARRAY_A );
		return array( 'items' => array_map( array( __CLASS__, 'format_item' ), $rows ), 'meta' => array( 'total' => $total, 'page' => $page, 'per_page' => $per_page ) );
	}

	/* ---------- Catégories ---------- */

	public static function list_categories( $user_id ) {
		global $wpdb;
		$t    = FF_Database::table( 'categories' );
		$rows = $wpdb->get_results( $wpdb->prepare( "SELECT id, user_id, slug, label FROM {$t} WHERE user_id = 0 OR user_id = %d ORDER BY sort_order ASC, id ASC", $user_id ), ARRAY_A );
		return array_map( function ( $r ) {
			return array( 'id' => (int) $r['id'], 'slug' => $r['slug'], 'label' => $r['label'], 'system' => 0 === (int) $r['user_id'] );
		}, $rows );
	}

	public static function create_category( $user_id, $in ) {
		global $wpdb;
		$label = trim( wp_strip_all_tags( (string) ( $in['label'] ?? '' ) ) );
		if ( '' === $label || mb_strlen( $label ) > 100 ) {
			return FF_Auth::error( 'ff_invalid_label', 'Libellé invalide.', 400 );
		}
		$slug = 'u-' . substr( md5( mb_strtolower( $label ) ), 0, 12 );
		$t    = FF_Database::table( 'categories' );
		if ( $wpdb->get_var( $wpdb->prepare( "SELECT id FROM {$t} WHERE user_id = %d AND slug = %s", $user_id, $slug ) ) ) {
			return FF_Auth::error( 'ff_duplicate', 'Cette catégorie existe déjà.', 409 );
		}
		$now = current_time( 'mysql', true );
		$wpdb->insert( $t, array( 'user_id' => $user_id, 'slug' => $slug, 'label' => $label, 'sort_order' => 100, 'created_at' => $now, 'updated_at' => $now ) );
		return array( 'id' => (int) $wpdb->insert_id, 'slug' => $slug, 'label' => $label, 'system' => false );
	}

	/* ---------- Préférences ---------- */

	public static function get_preferences( $user_id ) {
		global $wpdb;
		$t = FF_Database::table( 'preferences' );
		$r = $wpdb->get_row( $wpdb->prepare( "SELECT * FROM {$t} WHERE user_id = %d", $user_id ), ARRAY_A );
		return array(
			'lang'     => $r['lang'] ?? 'fr-FR',
			'currency' => $r['currency'] ?? 'EUR',
			'units'    => $r['units'] ?? 'metric',
		);
	}

	public static function save_preferences( $user_id, $in ) {
		global $wpdb;
		$cur = self::get_preferences( $user_id );
		if ( isset( $in['lang'] ) ) {
			if ( ! in_array( $in['lang'], self::LANGS, true ) ) {
				return FF_Auth::error( 'ff_invalid_lang', 'Langue invalide.', 400 );
			}
			$cur['lang'] = $in['lang'];
		}
		if ( isset( $in['currency'] ) ) {
			if ( ! in_array( $in['currency'], self::CURRENCIES, true ) ) {
				return FF_Auth::error( 'ff_invalid_currency', 'Devise invalide.', 400 );
			}
			$cur['currency'] = $in['currency'];
		}
		if ( isset( $in['units'] ) ) {
			if ( ! in_array( $in['units'], array( 'metric', 'imperial' ), true ) ) {
				return FF_Auth::error( 'ff_invalid_units', 'Unités invalides.', 400 );
			}
			$cur['units'] = $in['units'];
		}
		$t   = FF_Database::table( 'preferences' );
		$row = array_merge( $cur, array( 'updated_at' => current_time( 'mysql', true ) ) );
		if ( $wpdb->get_var( $wpdb->prepare( "SELECT user_id FROM {$t} WHERE user_id = %d", $user_id ) ) ) {
			$wpdb->update( $t, $row, array( 'user_id' => $user_id ) );
		} else {
			$wpdb->insert( $t, array_merge( $row, array( 'user_id' => $user_id ) ) );
		}
		return $cur;
	}

	/* ---------- Routes ---------- */

	private static function ok( $data, $meta = null, $status = 200 ) {
		$body = array( 'data' => $data );
		if ( $meta ) {
			$body['meta'] = $meta;
		}
		$r = new WP_REST_Response( $body, $status );
		$r->header( 'Cache-Control', 'private, no-store' );
		return $r;
	}

	private static function wrap( $result, $status = 200 ) {
		return is_wp_error( $result ) ? $result : self::ok( $result, null, $status );
	}

	/** Corps JSON si présent, sinon paramètres. L'id utilisateur n'est jamais lu ici. */
	private static function body( $request ) {
		$p = $request->get_json_params();
		return is_array( $p ) ? $p : (array) $request->get_params();
	}

	public function register_routes() {
		$ns   = FF_API::NAMESPACE_V1;
		$perm = array( 'FF_Auth', 'require_login' );
		$uid  = array( 'FF_Auth', 'current_user_id' );
		register_rest_route( $ns, '/items', array(
			array( 'methods' => 'GET', 'permission_callback' => $perm, 'callback' => function ( $r ) use ( $uid ) {
				$res = self::list_items( $uid(), $r->get_params() );
				return self::ok( $res['items'], $res['meta'] );
			} ),
			array( 'methods' => 'POST', 'permission_callback' => $perm, 'callback' => function ( $r ) use ( $uid ) {
				return self::wrap( self::create( $uid(), self::body( $r ) ), 201 );
			} ),
		) );
		register_rest_route( $ns, '/items/(?P<id>\d+)', array(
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
		register_rest_route( $ns, '/categories', array(
			array( 'methods' => 'GET', 'permission_callback' => $perm, 'callback' => function () use ( $uid ) {
				return self::ok( self::list_categories( $uid() ) );
			} ),
			array( 'methods' => 'POST', 'permission_callback' => $perm, 'callback' => function ( $r ) use ( $uid ) {
				return self::wrap( self::create_category( $uid(), self::body( $r ) ), 201 );
			} ),
		) );
		register_rest_route( $ns, '/preferences', array(
			array( 'methods' => 'GET', 'permission_callback' => $perm, 'callback' => function () use ( $uid ) {
				return self::ok( self::get_preferences( $uid() ) );
			} ),
			array( 'methods' => 'POST', 'permission_callback' => $perm, 'callback' => function ( $r ) use ( $uid ) {
				return self::wrap( self::save_preferences( $uid(), self::body( $r ) ) );
			} ),
		) );
	}
}
