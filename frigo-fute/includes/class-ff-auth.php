<?php
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Comptes et contrôle d'accès.
 * Règle d'or : l'identité vient TOUJOURS de WordPress (get_current_user_id), jamais du client.
 */
class FF_Auth {

	const MIN_PASSWORD = 10;

	/** Seule source d'identité utilisée par les modules (aliments, courses, budget…). */
	public static function current_user_id() {
		return (int) get_current_user_id();
	}

	/** permission_callback des routes privées. */
	public static function require_login() {
		if ( self::current_user_id() > 0 ) {
			return true;
		}
		return new WP_Error( 'ff_not_logged_in', 'Authentification requise.', array( 'status' => 401 ) );
	}

	public static function error( $code, $message, $status ) {
		return new WP_Error( $code, $message, array( 'status' => $status ) );
	}

	public static function registration_allowed() {
		return (bool) get_option( 'users_can_register' );
	}

	/** Valide les champs d'inscription. Retourne WP_Error ou tableau nettoyé. */
	public static function validate_registration( $email, $password ) {
		$email = sanitize_email( (string) $email );
		if ( ! is_email( $email ) ) {
			return self::error( 'ff_bad_email', 'Adresse e-mail invalide.', 400 );
		}
		if ( strlen( (string) $password ) < self::MIN_PASSWORD || strlen( (string) $password ) > 200 ) {
			return self::error( 'ff_bad_password', 'Le mot de passe doit contenir au moins ' . self::MIN_PASSWORD . ' caractères.', 400 );
		}
		return array( 'email' => $email, 'password' => (string) $password );
	}

	public function register_routes() {
		$ns = FF_API::NAMESPACE_V1;
		register_rest_route( $ns, '/auth/register', array( 'methods' => 'POST', 'callback' => array( $this, 'register' ), 'permission_callback' => '__return_true' ) );
		register_rest_route( $ns, '/auth/login', array( 'methods' => 'POST', 'callback' => array( $this, 'login' ), 'permission_callback' => '__return_true' ) );
		register_rest_route( $ns, '/auth/app-token', array( 'methods' => 'POST', 'callback' => array( $this, 'app_token' ), 'permission_callback' => '__return_true' ) );
		register_rest_route( $ns, '/auth/forgot', array( 'methods' => 'POST', 'callback' => array( $this, 'forgot' ), 'permission_callback' => '__return_true' ) );
		register_rest_route( $ns, '/auth/logout', array( 'methods' => 'POST', 'callback' => array( $this, 'logout' ), 'permission_callback' => array( __CLASS__, 'require_login' ) ) );
		register_rest_route( $ns, '/auth/me', array( 'methods' => 'GET', 'callback' => array( $this, 'me' ), 'permission_callback' => array( __CLASS__, 'require_login' ) ) );
	}

	private function reply( $data, $status = 200 ) {
		$r = new WP_REST_Response( array( 'data' => $data ), $status );
		$r->header( 'Cache-Control', 'no-store' );
		return $r;
	}

	public function register( $request ) {
		if ( ! self::registration_allowed() ) {
			return self::error( 'ff_registration_closed', 'Les inscriptions sont fermées.', 403 );
		}
		if ( FF_Rate_Limit::hit( 'register', FF_Rate_Limit::client_ip(), 5, HOUR_IN_SECONDS ) ) {
			return self::error( 'ff_rate_limited', 'Trop de tentatives. Réessayez plus tard.', 429 );
		}
		$v = self::validate_registration( $request->get_param( 'email' ), $request->get_param( 'password' ) );
		if ( is_wp_error( $v ) ) {
			return $v;
		}
		if ( email_exists( $v['email'] ) ) {
			// Message volontairement neutre : ne confirme pas qu'un compte existe.
			return self::error( 'ff_register_failed', 'Inscription impossible avec ces informations.', 400 );
		}
		$id = wp_insert_user( array( 'user_login' => $v['email'], 'user_email' => $v['email'], 'user_pass' => $v['password'], 'role' => 'subscriber' ) );
		if ( is_wp_error( $id ) ) {
			return self::error( 'ff_register_failed', 'Inscription impossible avec ces informations.', 400 );
		}
		return $this->reply( array( 'registered' => true ), 201 );
	}

	public function login( $request ) {
		$email = sanitize_email( (string) $request->get_param( 'email' ) );
		$ip    = FF_Rate_Limit::client_ip();
		if ( FF_Rate_Limit::hit( 'login', $ip . '|' . strtolower( $email ), 8, 15 * MINUTE_IN_SECONDS ) ) {
			return self::error( 'ff_rate_limited', 'Trop de tentatives. Réessayez plus tard.', 429 );
		}
		$user = wp_signon( array( 'user_login' => $email, 'user_password' => (string) $request->get_param( 'password' ), 'remember' => true ), is_ssl() );
		if ( is_wp_error( $user ) ) {
			return self::error( 'ff_bad_credentials', 'Identifiants incorrects.', 401 ); // Message unique.
		}
		wp_set_current_user( $user->ID );
		return $this->reply( array( 'user_id' => (int) $user->ID, 'nonce' => wp_create_nonce( 'wp_rest' ) ) );
	}

	/**
	 * Pour les applications mobiles : échange e-mail + mot de passe contre un « mot de passe d'application »
	 * WordPress (révocable dans Profil > Mots de passe d'application). Affiché une seule fois. HTTPS requis.
	 */
	public function app_token( $request ) {
		if ( ! is_ssl() && ! apply_filters( 'ff_allow_insecure_app_token', false ) ) {
			return self::error( 'ff_https_required', 'HTTPS est requis.', 403 );
		}
		$email = sanitize_email( (string) $request->get_param( 'email' ) );
		if ( FF_Rate_Limit::hit( 'apptoken', FF_Rate_Limit::client_ip() . '|' . strtolower( $email ), 8, 15 * MINUTE_IN_SECONDS ) ) {
			return self::error( 'ff_rate_limited', 'Trop de tentatives. Réessayez plus tard.', 429 );
		}
		$user = wp_authenticate( $email, (string) $request->get_param( 'password' ) );
		if ( is_wp_error( $user ) ) {
			return self::error( 'ff_bad_credentials', 'Identifiants incorrects.', 401 );
		}
		if ( ! class_exists( 'WP_Application_Passwords' ) || ! wp_is_application_passwords_available_for_user( $user ) ) {
			return self::error( 'ff_app_passwords_unavailable', 'Les mots de passe d\'application sont indisponibles sur ce site.', 501 );
		}
		$device  = substr( sanitize_text_field( (string) $request->get_param( 'device' ) ), 0, 60 );
		$created = WP_Application_Passwords::create_new_application_password( $user->ID, array( 'name' => 'Frigo Futé – ' . ( '' !== $device ? $device : 'mobile' ) ) );
		if ( is_wp_error( $created ) ) {
			return self::error( 'ff_token_failed', 'Impossible de créer la connexion.', 500 );
		}
		return $this->reply( array( 'user_id' => (int) $user->ID, 'username' => $user->user_login, 'app_password' => $created[0] ), 201 );
	}

	public function forgot( $request ) {
		if ( FF_Rate_Limit::hit( 'forgot', FF_Rate_Limit::client_ip(), 5, HOUR_IN_SECONDS ) ) {
			return self::error( 'ff_rate_limited', 'Trop de tentatives. Réessayez plus tard.', 429 );
		}
		$email = sanitize_email( (string) $request->get_param( 'email' ) );
		if ( is_email( $email ) && email_exists( $email ) ) {
			retrieve_password( $email );
		}
		return $this->reply( array( 'sent' => true ) ); // Même réponse dans tous les cas.
	}

	public function logout() {
		wp_logout();
		return $this->reply( array( 'logged_out' => true ) );
	}

	public function me() {
		$u = wp_get_current_user();
		return $this->reply( array( 'user_id' => (int) $u->ID, 'email' => $u->user_email ) );
	}
}
