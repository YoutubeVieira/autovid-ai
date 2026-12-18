<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

class FF_API {

	const NAMESPACE_V1 = 'frigo-fute/v1';

	public function register_routes() {
		( new FF_Auth() )->register_routes();
		( new FF_Items() )->register_routes();
		( new FF_Shopping() )->register_routes();
		( new FF_Expenses() )->register_routes();
		( new FF_Recipes() )->register_routes();
		( new FF_Privacy() )->register_routes();
		register_rest_route(
			self::NAMESPACE_V1,
			'/health',
			array(
				'methods'             => 'GET',
				'callback'            => array( $this, 'health' ),
				'permission_callback' => '__return_true', // Public : ne renvoie AUCUNE donnée personnelle.
			)
		);
	}

	public function health() {
		$response = new WP_REST_Response(
			array(
				'data' => array(
					'status'  => 'ok',
					'plugin'  => 'frigo-fute',
					'version' => FF_VERSION,
				),
			),
			200
		);
		$response->header( 'Cache-Control', 'no-store' );
		return $response;
	}
}
