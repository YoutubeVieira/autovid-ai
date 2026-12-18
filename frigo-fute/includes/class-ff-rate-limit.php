<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/** Limitation de débit simple basée sur les transients (par clé : action + IP ou identifiant). */
class FF_Rate_Limit {

	/** Retourne true si la limite est dépassée ; sinon enregistre la tentative. */
	public static function hit( $action, $subject, $max, $window_seconds ) {
		$key   = 'ff_rl_' . md5( $action . '|' . $subject );
		$count = (int) get_transient( $key );
		if ( $count >= $max ) {
			return true;
		}
		set_transient( $key, $count + 1, $window_seconds );
		return false;
	}

	public static function client_ip() {
		$ip = isset( $_SERVER['REMOTE_ADDR'] ) ? wp_unslash( $_SERVER['REMOTE_ADDR'] ) : ''; // phpcs:ignore
		return filter_var( $ip, FILTER_VALIDATE_IP ) ? $ip : 'unknown';
	}
}
