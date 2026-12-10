<?php
if ( ! defined( 'WP_UNINSTALL_PLUGIN' ) ) {
	exit;
}
// Par sécurité, les données des utilisateurs sont CONSERVÉES à la suppression du plugin,
// sauf si l'administrateur a explicitement activé l'option « ff_delete_data_on_uninstall ».
if ( get_option( 'ff_delete_data_on_uninstall' ) ) {
	require_once plugin_dir_path( __FILE__ ) . 'includes/class-ff-database.php';
	FF_Database::drop_all();
	delete_option( 'ff_delete_data_on_uninstall' );
}
delete_option( 'ff_version' );
