<?php
/**
 * Plugin Name:       Frigo Futé – Smart Kitchen
 * Description:       Assistant alimentaire : inventaire, recettes, courses, budget. Backend REST pour PWA et Flutter.
 * Version:           0.0.7
 * Requires at least: 6.0
 * Requires PHP:      7.4
 * Author:            Frigo Futé
 * License:           GPL-2.0-or-later
 * Text Domain:       frigo-fute
 * Domain Path:       /languages
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

define( 'FF_VERSION', '0.0.7' );
define( 'FF_MIN_PHP', '7.4' );
define( 'FF_FILE', __FILE__ );
define( 'FF_DIR', plugin_dir_path( __FILE__ ) );

require_once FF_DIR . 'includes/class-ff-database.php';
require_once FF_DIR . 'includes/class-ff-activator.php';
require_once FF_DIR . 'includes/class-ff-rate-limit.php';
require_once FF_DIR . 'includes/class-ff-auth.php';
require_once FF_DIR . 'includes/class-ff-items.php';
require_once FF_DIR . 'includes/class-ff-shopping.php';
require_once FF_DIR . 'includes/class-ff-expenses.php';
require_once FF_DIR . 'includes/class-ff-recipes.php';
require_once FF_DIR . 'includes/class-ff-privacy.php';
require_once FF_DIR . 'includes/class-ff-api.php';
require_once FF_DIR . 'includes/class-ff-core.php';

register_activation_hook( __FILE__, array( 'FF_Activator', 'activate' ) );

FF_Core::instance()->run();
