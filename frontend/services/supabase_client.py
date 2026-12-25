import os
import re
import logging
from pathlib import Path
from typing import Any, Dict, Optional, Tuple
import streamlit as st
from supabase import Client, create_client

logger = logging.getLogger('ats_resume_scorer')


try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parents[2] / '.env')
except ImportError:
    pass


def _secret(key: str, section: str = 'supabase') -> str:
    """Read from env first, then fall back to st.secrets[section][key]."""
    val = os.getenv(key, '')
    if val:
        return val
    try:
        return st.secrets[section][key]
    except (KeyError, FileNotFoundError, AttributeError):
        return ''


SUPABASE_URL = _secret('SUPABASE_URL')
SUPABASE_ANON_KEY = _secret('SUPABASE_ANON_KEY')

OAUTH_REDIRECT_URL = (
    os.getenv('AUTH_REDIRECT_URL')
    or _secret('redirect_uri', 'google_oauth')
    or 'http://localhost:8501'
)

USERNAME_RE = re.compile(r'^[A-Za-z0-9_]{3,24}$')


def validate_username(username: str) -> Tuple[bool, str, str]:
    """Validate and normalize username. Returns (is_valid, cleaned, error_message)."""
    cleaned = (username or '').strip()
    if not cleaned:
        return False, '', 'Username is required.'
    if len(cleaned) < 3 or len(cleaned) > 24:
        return False, cleaned, 'Username must be between 3 and 24 characters.'
    if not USERNAME_RE.match(cleaned):
        return False, cleaned, 'Username may only contain letters, numbers, and underscores.'
    return True, cleaned, ''


def _missing_config() -> str | None:
    if not SUPABASE_URL or not SUPABASE_ANON_KEY:
        return 'Supabase is not configured — set SUPABASE_URL and SUPABASE_ANON_KEY in .env or .streamlit/secrets.toml'
    return None


@st.cache_resource
def get_client() -> Client | None:
    """Cached singleton — preserves PKCE state across Streamlit reruns."""
    if _missing_config():
        return None
    return create_client(SUPABASE_URL, SUPABASE_ANON_KEY)


def _session_dict(session, user) -> Dict[str, Any]:
    return {
        'access_token':  session.access_token,
        'refresh_token': session.refresh_token,
        'user_id':       user.id,
        'email':         user.email,
        'user_metadata': getattr(user, 'user_metadata', None) or {},
    }


def restore_session(access_token: str, refresh_token: str) -> Optional[Dict[str, Any]]:
    """Restore or refresh an existing Supabase session. Returns updated session dict or None."""
    if _missing_config() or not access_token or not refresh_token:
        return None
    client = get_client()
    try:
        resp = client.auth.set_session(access_token, refresh_token)
        if resp and resp.session and resp.user:
            return _session_dict(resp.session, resp.user)
    except Exception as exc:
        logger.info(f'set_session failed, attempting refresh_session: {exc}')
    try:
        resp = client.auth.refresh_session(refresh_token)
        if resp and resp.session and resp.user:
            return _session_dict(resp.session, resp.user)
    except Exception as exc:
        logger.warning(f'refresh_session failed: {exc}')
    return None


def sign_in_with_password(email: str, password: str) -> Dict[str, Any]:
    err = _missing_config()
    if err:
        return {'error': err}
    try:
        resp = get_client().auth.sign_in_with_password(
            {'email': (email or '').strip(), 'password': password}
        )
        if not resp.session or not resp.user:
            return {'error': 'Invalid credentials'}
        return _session_dict(resp.session, resp.user)
    except Exception as exc:
        logger.warning(f'sign_in_with_password failed: {exc}')
        return {'error': _humanize(exc)}


def sign_up_with_password(
    email: str,
    password: str,
    username: Optional[str] = None,
) -> Dict[str, Any]:
    err = _missing_config()
    if err:
        return {'error': err}
    try:
        payload: Dict[str, Any] = {
            'email': (email or '').strip(),
            'password': password,
        }
        if username:
            payload['options'] = {'data': {'username': username.strip()}}
        resp = get_client().auth.sign_up(payload)
        if resp.session and resp.user:
            return _session_dict(resp.session, resp.user)
        if resp.user:
            return {'pending_confirmation': True, 'email': (email or '').strip()}
        return {'error': 'Sign-up failed'}
    except Exception as exc:
        logger.warning(f'sign_up failed: {exc}')
        return {'error': _humanize(exc)}


def reset_password_for_email(email: str) -> Dict[str, Any]:
    err = _missing_config()
    if err:
        return {'error': err}
    cleaned_email = (email or '').strip()
    if not cleaned_email:
        return {'error': 'Please enter your email address.'}
    try:
        get_client().auth.reset_password_for_email(
            cleaned_email,
            {'redirect_to': OAUTH_REDIRECT_URL},
        )
        return {'ok': True}
    except Exception as exc:
        logger.warning(f'reset_password_for_email failed: {exc}')
        return {'error': _humanize(exc)}


def check_username_available_rpc(username: str) -> Tuple[bool, str]:
    """Fallback username availability check via Supabase SECURITY DEFINER RPC."""
    if _missing_config():
        return False, 'Supabase is not configured.'
    try:
        resp = get_client().rpc('is_username_available', {'candidate': username}).execute()
        if isinstance(resp.data, bool):
            return (True, '') if resp.data else (False, 'This username is already taken.')
        return False, 'Could not verify username availability.'
    except Exception as exc:
        logger.warning(f'is_username_available RPC failed: {exc}')
        return False, 'Could not verify username availability.'


def google_oauth_url() -> Dict[str, Any]:
    err = _missing_config()
    if err:
        return {'error': err}
    try:
        resp = get_client().auth.sign_in_with_oauth({
            'provider': 'google',
            'options': {'redirect_to': OAUTH_REDIRECT_URL},
        })
        return {'url': resp.url}
    except Exception as exc:
        logger.warning(f'oauth url generation failed: {exc}')
        return {'error': _humanize(exc)}


def exchange_code_for_session(auth_code: str) -> Dict[str, Any]:
    """Called once after the OAuth provider redirects back with `?code=...`."""
    err = _missing_config()
    if err:
        return {'error': err}
    client = get_client()
    try:
        storage_key = f'{client.auth._storage_key}-code-verifier'
        code_verifier = client.auth._storage.get_item(storage_key) or ''
        resp = client.auth.exchange_code_for_session({
            'auth_code': auth_code,
            'code_verifier': code_verifier,
            'redirect_to': OAUTH_REDIRECT_URL,
        })
        if not resp.session or not resp.user:
            return {'error': 'OAuth exchange returned no session'}
        return _session_dict(resp.session, resp.user)
    except Exception as exc:
        logger.warning(f'exchange_code_for_session failed: {exc}')
        return {'error': _humanize(exc)}


def sign_out() -> None:
    if _missing_config():
        return
    try:
        get_client().auth.sign_out()
    except Exception as exc:
        logger.warning(f'sign_out failed: {exc}')


def _humanize(exc: Exception) -> str:
    msg = str(exc)
    if 'invalid_grant' in msg.lower() or 'invalid login' in msg.lower():
        return 'Wrong email or password'
    if 'user already registered' in msg.lower() or 'already been registered' in msg.lower():
        return 'An account with this email already exists — try signing in'
    if 'password should be at least' in msg.lower():
        return 'Password too short (Supabase default is 6 characters)'
    return msg
