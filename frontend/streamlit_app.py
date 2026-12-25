import sys
from pathlib import Path

import requests
import streamlit as st

# Put the repo root on sys.path so `from frontend.views import ...` resolves
# regardless of the directory streamlit was launched from.
sys.path.insert(0, str(Path(__file__).parent.parent))

st.set_page_config(
    page_title="ATS Resume Scorer",
    page_icon="▪",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Auth & session state initialization
for key, default in [
    ("access_token", None),
    ("refresh_token", None),
    ("user_id", None),
    ("user_email", None),
    ("user_metadata", {}),
    ("username", None),
    ("auth_error", None),
    ("auth_info", None),
    ("current_view", "landing"),
]:
    if key not in st.session_state:
        st.session_state[key] = default


def load_css() -> str:
    try:
        css_path = Path(__file__).parent / "assets" / "styles.css"
        with open(css_path, "r", encoding="utf-8") as f:
            return f"<style>{f.read()}</style>"
    except FileNotFoundError:
        return ""


st.markdown(load_css(), unsafe_allow_html=True)

from frontend.services import api_client, supabase_client
from frontend.views.auth import _clear_session, render_auth_page, render_username_setup

# 1. Handle Google OAuth callback (?code=...)
if not st.session_state.access_token and "code" in st.query_params:
    result = supabase_client.exchange_code_for_session(st.query_params["code"])
    st.query_params.clear()
    if "error" in result:
        st.session_state.auth_error = f"Google sign-in failed: {result['error']}"
    else:
        st.session_state.access_token = result["access_token"]
        st.session_state.refresh_token = result["refresh_token"]
        st.session_state.user_id = result["user_id"]
        st.session_state.user_email = result["email"]
        st.session_state.user_metadata = result.get("user_metadata") or {}
        st.rerun()

# 2. Restore / refresh session on rerun or page refresh if tokens are present
if st.session_state.access_token and st.session_state.refresh_token and not st.session_state.get("_session_verified"):
    refreshed = supabase_client.restore_session(
        st.session_state.access_token,
        st.session_state.refresh_token,
    )
    if refreshed:
        st.session_state.access_token = refreshed["access_token"]
        st.session_state.refresh_token = refreshed["refresh_token"]
        st.session_state.user_id = refreshed["user_id"]
        st.session_state.user_email = refreshed["email"]
        st.session_state.user_metadata = refreshed.get("user_metadata") or {}
        st.session_state["_session_verified"] = True
    else:
        _clear_session()
        st.session_state.auth_info = "Your session has expired. Please sign in again."
        st.rerun()

# 3. STATE A: Unauthenticated visitor -> standalone auth page only
if not st.session_state.access_token:
    render_auth_page()
    st.stop()

# 4. Resolve username profile for authenticated user
if not st.session_state.username:
    try:
        profile = api_client.get_profile(st.session_state.access_token)
        if profile and profile.get("username"):
            st.session_state.username = profile["username"]
        else:
            # Auto-complete profile if email sign-up stored username in user_metadata
            pending_username = (st.session_state.get("user_metadata") or {}).get("username")
            if pending_username:
                try:
                    created = api_client.save_profile(st.session_state.access_token, pending_username)
                    st.session_state.username = created["username"]
                except requests.HTTPError:
                    pass
    except requests.HTTPError as exc:
        if exc.response is not None and exc.response.status_code == 401:
            _clear_session()
            st.session_state.auth_error = "Session expired or invalid. Please sign in again."
            st.rerun()
    except requests.RequestException:
        st.error("Could not reach the backend on port 8000 to load your profile.")
        st.stop()

if not st.session_state.username:
    render_username_setup()
    st.stop()

# 5. STATE B: Authenticated user with profile -> Main ATS Application
with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-brand">
            <div class="sidebar-brand-icon">
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <polygon points="12 2 2 7 12 12 22 7 12 2"/>
                    <polyline points="2 17 12 22 22 17"/>
                    <polyline points="2 12 12 17 22 12"/>
                </svg>
            </div>
            <div>
                <div class="sidebar-brand-title">ATS Resume Scorer</div>
                <div class="sidebar-brand-sub">Resume Intelligence</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="sidebar-section-label">Workspace</div>', unsafe_allow_html=True)

    
    nav_items = [
        ("landing", "Overview"),
        ("scorer", "ATS Scorer"),
        ("history", "History"),
        ("resources", "Resources"),
    ]


    def change_view(view_key):
        st.session_state.current_view = view_key


    for view_key, label in nav_items:
        is_active = st.session_state.current_view == view_key

        st.button(
            label,
            key=f"nav_{view_key}",
            use_container_width=True,
            type="primary" if is_active else "secondary",
            on_click=change_view,
            args=(view_key,),
        )


    st.markdown('<div class="sidebar-section-label">Account</div>', unsafe_allow_html=True)
    st.markdown(
        f"""
        <div style="background:#F7F8FA; border:1px solid #E4E7EC; border-radius:8px; padding:10px 12px; margin-bottom:10px;">
            <div style="font-size:13px; color:#17181C; font-weight:600;">@{st.session_state.username}</div>
            <div style="font-size:12px; color:#667085; margin-top:2px; overflow:hidden; text-overflow:ellipsis;">{st.session_state.user_email}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Sign out", use_container_width=True, key="btn_signout"):
        supabase_client.sign_out()
        _clear_session()
        st.session_state.pop("_session_verified", None)
        st.session_state.current_view = "landing"
        st.rerun()

# Render active protected view
if st.session_state.current_view == "landing":
    from frontend.views import landing
    landing.render()

elif st.session_state.current_view == "scorer":
    from frontend.views import scorer
    scorer.render()

elif st.session_state.current_view == "history":
    from frontend.views import history
    history.render()

elif st.session_state.current_view == "resources":
    from frontend.views import resources
    resources.render()
