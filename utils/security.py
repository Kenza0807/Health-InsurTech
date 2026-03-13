"""
Sécurité & Authentification — Health InsurTech
Gestion des utilisateurs avec hachage SHA-256 des mots de passe.
"""
import hashlib
import hmac
import streamlit as st
from utils.logger import log_access, log_event


# ---------------------------------------------------------------------------
# Base utilisateurs (en production : base de données ou secrets manager)
# ---------------------------------------------------------------------------
USERS: dict[str, dict] = {
    "admin": {
        "password_hash": hashlib.sha256("admin".encode()).hexdigest(),
        "role": "admin",
        "display_name": "Kenza",
    },
    "demo": {
        "password_hash": hashlib.sha256("demo".encode()).hexdigest(),
        "role": "user",
        "display_name": "Kenza DEMO",
    },
}

def _hash(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def authenticate(username: str, password: str) -> bool:
    """Vérifie les credentials et initialise la session."""
    user = USERS.get(username.lower())
    if user and hmac.compare_digest(user["password_hash"], _hash(password)):
        st.session_state["authenticated"] = True
        st.session_state["username"] = username.lower()
        st.session_state["role"] = user["role"]
        st.session_state["display_name"] = user["display_name"]
        log_access(username, "LOGIN", "Authentification réussie")
        log_event(f"Connexion réussie pour '{username}'")
        return True
    log_event(f"Échec de connexion pour '{username}'", "warning")
    return False


def logout():
    """Déconnecte l'utilisateur et vide la session."""
    username = st.session_state.get("username", "inconnu")
    log_access(username, "LOGOUT")
    for key in ["authenticated", "username", "role", "display_name", "rgpd_consent"]:
        st.session_state.pop(key, None)
    st.rerun()


def require_auth():
    """Bloque l'accès à la page si l'utilisateur n'est pas connecté."""
    if not st.session_state.get("authenticated"):
        st.error("🔒 Accès restreint — veuillez vous connecter.")
        st.stop()


def is_admin() -> bool:
    return st.session_state.get("role") == "admin"


def get_display_name() -> str:
    return st.session_state.get("display_name", "Utilisateur")
