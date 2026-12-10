<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

class FF_Core {

	private static $instance = null;

	public static function instance() {
		if ( null === self::$instance ) {
			self::$instance = new self();
		}
		return self::$instance;
	}

	public function run() {
		add_action( 'plugins_loaded', array( 'FF_Database', 'maybe_upgrade' ) );
		add_action( 'init', array( $this, 'load_textdomain' ) );
		add_action( 'rest_api_init', array( new FF_API(), 'register_routes' ) );
	}

	public function load_textdomain() {
		load_plugin_textdomain( 'frigo-fute', false, dirname( plugin_basename( FF_FILE ) ) . '/languages' );
	}
}
