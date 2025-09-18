import base64
import json
import os
from typing import Optional

import extra_streamlit_components as stx
import firebase_admin
from firebase_admin import auth as fb_auth, credentials
import streamlit as st
from dotenv import load_dotenv
from pathlib import Path


# Load environment variables from .env when running locally
load_dotenv(override=False)


def initialize_firebase_admin() -> None:
	"""Initialize Firebase Admin SDK once per process."""
	if firebase_admin._apps:  # type: ignore[attr-defined]
		return

	project_id = os.getenv("FIREBASE_PROJECT_ID")
	service_account_b64 = os.getenv("FIREBASE_SERVICE_ACCOUNT_BASE64")

	if not project_id:
		raise RuntimeError("Missing env var FIREBASE_PROJECT_ID")
	if not service_account_b64:
		raise RuntimeError("Missing env var FIREBASE_SERVICE_ACCOUNT_BASE64 (base64-encoded service account JSON)")

	try:
		service_account_json = json.loads(base64.b64decode(service_account_b64).decode("utf-8"))
	except Exception as exc:
		raise RuntimeError("Failed to decode FIREBASE_SERVICE_ACCOUNT_BASE64. Ensure it's base64 of the service account JSON.") from exc

	cred = credentials.Certificate(service_account_json)
	firebase_admin.initialize_app(cred, {
		"projectId": project_id,
	})


def get_cookie_manager() -> stx.CookieManager:
	return stx.CookieManager()


def get_firebase_web_config() -> dict:
	return {
		"apiKey": os.getenv("FIREBASE_API_KEY", ""),
		"authDomain": os.getenv("FIREBASE_AUTH_DOMAIN", ""),
		"projectId": os.getenv("FIREBASE_PROJECT_ID", ""),
		"storageBucket": os.getenv("FIREBASE_STORAGE_BUCKET", ""),
		"messagingSenderId": os.getenv("FIREBASE_MESSAGING_SENDER_ID", ""),
		"appId": os.getenv("FIREBASE_APP_ID", ""),
		"measurementId": os.getenv("FIREBASE_MEASUREMENT_ID", ""),
	}


def render_login_ui() -> None:
	"""Render FirebaseUI in an iframe and set token cookie on success."""
	web_cfg = get_firebase_web_config()
	static_html_path = Path(__file__).parent / "static" / "firebase_login.html"
	html = static_html_path.read_text(encoding="utf-8")
	for key, value in web_cfg.items():
		html = html.replace(f"__{key}__", (value or ""))
	st.components.v1.html(html, height=650)


def render_logout_script() -> None:
	"""Render a tiny HTML that signs out the Firebase web client and clears cookie."""
	web_cfg = get_firebase_web_config()
	static_html_path = Path(__file__).parent / "static" / "firebase_logout.html"
	html = static_html_path.read_text(encoding="utf-8")
	for key, value in web_cfg.items():
		html = html.replace(f"__{key}__", (value or ""))
	st.components.v1.html(html, height=10)


def verify_token_from_cookie(cookie_manager: stx.CookieManager) -> Optional[dict]:
	"""Return verified Firebase user claims if cookie contains a valid ID token."""
	# Ensure the cookie manager is ready before accessing cookies
	if not cookie_manager.ready():
		st.stop()

	token = cookie_manager.get("fb_token")
	if not token:
		return None

	try:
		claims = fb_auth.verify_id_token(token)
		return claims
	except Exception:
		# Clear the invalid token cookie
		cookie_manager.delete("fb_token")
		return None


def main() -> None:
	st.set_page_config(page_title="Auth App", page_icon="🔐", layout="centered")
	st.title("🔐 Demo de Autenticación con Firebase")

	initialize_firebase_admin()
	cookie_manager = get_cookie_manager()

	# Opción de logout vía query param para forzar el signout del cliente web
	params = st.query_params
	if params.get("logout") == "1":
		# Renderizamos el script de logout del cliente
		render_logout_script()
		st.success("Sesión cerrada. Puedes volver a iniciar sesión.")
		st.query_params.clear()

	claims = verify_token_from_cookie(cookie_manager)

	if not claims:
		st.info("Inicia sesión para continuar")
		render_login_ui()
		st.markdown(
			"""
			- Email/Contraseña
			- Google
			- Microsoft
			"""
		)
		return

	# Usuario autenticado
	user_email = claims.get("email", "(sin email)")
	user_name = claims.get("name", user_email)
	st.success(f"Sesión iniciada como {user_name}")

	with st.expander("Ver detalles del token verificado"):
		st.json(claims)

	col1, col2 = st.columns(2)
	with col1:
		if st.button("Cerrar sesión"):
			# Borramos cookie y forzamos al cliente web a hacer signOut
			cookie_manager.delete("fb_token")
			st.query_params["logout"] = "1"
			st.rerun()
	with col2:
		st.write("")

	st.header("Contenido protegido")
	st.write("Si ves esto, es porque estás autenticado correctamente.")


if __name__ == "__main__":
	main()