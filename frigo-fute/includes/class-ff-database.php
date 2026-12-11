<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Schéma MySQL/MariaDB et migrations.
 * Étape 3 : ff_categories, ff_items, ff_preferences. Les autres tables arrivent avec leurs modules.
 * Les relations sont logiques (dbDelta ne gère pas les clés étrangères) et vérifiées côté PHP.
 */
class FF_Database {

	const DB_VERSION = 3;
	const OPTION     = 'ff_db_version';

	/** Noms de tables sans préfixe, dans l'ordre de création. */
	public static function table_names() {
		return array( 'categories', 'items', 'preferences', 'shopping_lists', 'shopping_items', 'expenses', 'recipes' );
	}

	public static function table( $short ) {
		global $wpdb;
		return $wpdb->prefix . 'ff_' . $short;
	}

	/** SQL de chaque table (format exigé par dbDelta : un champ par ligne, deux espaces après PRIMARY KEY). */
	public static function schema( $charset_collate ) {
		$cat   = self::table( 'categories' );
		$items = self::table( 'items' );
		$pref  = self::table( 'preferences' );
		$sl    = self::table( 'shopping_lists' );
		$si    = self::table( 'shopping_items' );
		$ex    = self::table( 'expenses' );
		$rc    = self::table( 'recipes' );

		return array(
			'categories'  => "CREATE TABLE {$cat} (
  id bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  user_id bigint(20) unsigned NOT NULL DEFAULT 0,
  slug varchar(60) NOT NULL,
  label varchar(100) NOT NULL,
  sort_order smallint(6) NOT NULL DEFAULT 0,
  created_at datetime NOT NULL,
  updated_at datetime NOT NULL,
  PRIMARY KEY  (id),
  UNIQUE KEY user_slug (user_id,slug)
) {$charset_collate};",
			'items'       => "CREATE TABLE {$items} (
  id bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  user_id bigint(20) unsigned NOT NULL,
  name varchar(120) NOT NULL,
  category_id bigint(20) unsigned NULL,
  quantity decimal(10,2) NOT NULL DEFAULT 1.00,
  unit varchar(20) NOT NULL DEFAULT '',
  location varchar(20) NOT NULL DEFAULT 'fridge',
  date_value date NULL,
  date_type varchar(12) NOT NULL DEFAULT 'unknown',
  price decimal(10,2) NULL,
  currency char(3) NOT NULL DEFAULT 'EUR',
  brand varchar(100) NOT NULL DEFAULT '',
  barcode varchar(32) NOT NULL DEFAULT '',
  photo_id bigint(20) unsigned NULL,
  notes text NULL,
  created_at datetime NOT NULL,
  updated_at datetime NOT NULL,
  deleted_at datetime NULL,
  PRIMARY KEY  (id),
  KEY user_location (user_id,location),
  KEY user_date (user_id,date_value),
  KEY user_updated (user_id,updated_at),
  KEY barcode (barcode)
) {$charset_collate};",
			'preferences' => "CREATE TABLE {$pref} (
  user_id bigint(20) unsigned NOT NULL,
  lang varchar(5) NOT NULL DEFAULT 'fr-FR',
  currency char(3) NOT NULL DEFAULT 'EUR',
  units varchar(10) NOT NULL DEFAULT 'metric',
  diet_flags text NULL,
  consents text NULL,
  updated_at datetime NOT NULL,
  PRIMARY KEY  (user_id)
) {$charset_collate};",
			'shopping_lists' => "CREATE TABLE {$sl} (
  id bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  user_id bigint(20) unsigned NOT NULL,
  name varchar(100) NOT NULL,
  is_default tinyint(1) NOT NULL DEFAULT 0,
  created_at datetime NOT NULL,
  updated_at datetime NOT NULL,
  deleted_at datetime NULL,
  PRIMARY KEY  (id),
  KEY user_id (user_id)
) {$charset_collate};",
			'shopping_items' => "CREATE TABLE {$si} (
  id bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  user_id bigint(20) unsigned NOT NULL,
  list_id bigint(20) unsigned NOT NULL,
  name varchar(120) NOT NULL,
  quantity decimal(10,2) NOT NULL DEFAULT 1.00,
  unit varchar(20) NOT NULL DEFAULT '',
  category varchar(20) NOT NULL DEFAULT 'other',
  est_price decimal(10,2) NULL,
  checked tinyint(1) NOT NULL DEFAULT 0,
  source varchar(12) NOT NULL DEFAULT 'manual',
  created_at datetime NOT NULL,
  updated_at datetime NOT NULL,
  deleted_at datetime NULL,
  PRIMARY KEY  (id),
  KEY user_list (user_id,list_id),
  KEY user_updated (user_id,updated_at)
) {$charset_collate};",
			'expenses'    => "CREATE TABLE {$ex} (
  id bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  user_id bigint(20) unsigned NOT NULL,
  amount decimal(10,2) NOT NULL,
  currency varchar(3) NOT NULL DEFAULT 'EUR',
  category varchar(20) NOT NULL DEFAULT 'other',
  store varchar(80) NOT NULL DEFAULT '',
  spent_on date NOT NULL,
  note varchar(200) NOT NULL DEFAULT '',
  created_at datetime NOT NULL,
  updated_at datetime NOT NULL,
  deleted_at datetime NULL,
  PRIMARY KEY  (id),
  KEY user_date (user_id,spent_on),
  KEY user_updated (user_id,updated_at)
) {$charset_collate};",
			'recipes'     => "CREATE TABLE {$rc} (
  id bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  user_id bigint(20) unsigned NOT NULL,
  title varchar(120) NOT NULL,
  servings smallint(5) unsigned NOT NULL DEFAULT 2,
  minutes smallint(5) unsigned NOT NULL DEFAULT 0,
  ingredients longtext NOT NULL,
  steps longtext NOT NULL,
  favorite tinyint(1) NOT NULL DEFAULT 0,
  created_at datetime NOT NULL,
  updated_at datetime NOT NULL,
  deleted_at datetime NULL,
  PRIMARY KEY  (id),
  KEY user_updated (user_id,updated_at)
) {$charset_collate};",
		);
	}

	/** Crée ou met à jour les tables (idempotent). */
	public static function install() {
		global $wpdb;
		require_once ABSPATH . 'wp-admin/includes/upgrade.php';
		foreach ( self::schema( $wpdb->get_charset_collate() ) as $sql ) {
			dbDelta( $sql );
		}
		self::seed_categories();
		update_option( self::OPTION, self::DB_VERSION, false );
	}

	/** À appeler à chaque chargement : ne fait rien si la base est déjà à jour. */
	public static function maybe_upgrade() {
		if ( (int) get_option( self::OPTION, 0 ) < self::DB_VERSION ) {
			self::install();
		}
	}

	/** Catégories système (user_id = 0), insérées une seule fois. */
	public static function seed_categories() {
		global $wpdb;
		$table = self::table( 'categories' );
		$now   = current_time( 'mysql', true );
		$slugs = array( 'produce', 'meat', 'dairy', 'grocery', 'frozen', 'drinks', 'hygiene', 'cleaning', 'other' );
		foreach ( $slugs as $i => $slug ) {
			$exists = $wpdb->get_var( $wpdb->prepare( "SELECT id FROM {$table} WHERE user_id = 0 AND slug = %s", $slug ) );
			if ( ! $exists ) {
				$wpdb->insert(
					$table,
					array(
						'user_id'    => 0,
						'slug'       => $slug,
						'label'      => $slug, // Libellé traduit côté interface via le slug.
						'sort_order' => $i,
						'created_at' => $now,
						'updated_at' => $now,
					),
					array( '%d', '%s', '%s', '%d', '%s', '%s' )
				);
			}
		}
	}

	/** Suppression complète (désinstallation explicite uniquement). */
	public static function drop_all() {
		global $wpdb;
		foreach ( array_reverse( self::table_names() ) as $short ) {
			$wpdb->query( 'DROP TABLE IF EXISTS ' . self::table( $short ) ); // phpcs:ignore WordPress.DB.PreparedSQL
		}
		delete_option( self::OPTION );
	}
}
