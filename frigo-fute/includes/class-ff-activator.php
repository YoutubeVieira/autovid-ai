<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

class FF_Activator {

	/** Vérifie les prérequis puis enregistre la version installée. */
	public static function activate() {
		if ( version_compare( PHP_VERSION, FF_MIN_PHP, '<' ) ) {
			deactivate_plugins( plugin_basename( FF_FILE ) );
			wp_die(
				esc_html( sprintf( 'Frigo Futé nécessite PHP %s ou supérieur (version actuelle : %s).', FF_MIN_PHP, PHP_VERSION ) ),
				'',
				array( 'back_link' => true )
			);
		}
		FF_Database::install();
		update_option( 'ff_version', FF_VERSION, false );
	}
}
