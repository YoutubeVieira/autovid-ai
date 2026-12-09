<?php
if ( ! defined( 'WP_UNINSTALL_PLUGIN' ) ) {
	exit;
}
// Étape 2 : seule l'option de version existe. Les tables seront traitées à l'étape 3.
delete_option( 'ff_version' );
