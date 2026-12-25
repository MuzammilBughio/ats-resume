import requests
import streamlit as st

from frontend.services import api_client, supabase_client


def _hide_sidebar_css() -> None:
    st.markdown(
        """
        <style>
            [data-testid="stSidebar"],
            [data-testid="collapsedControl"] {
                display: none !important;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _check_username_availability(username: str) -> tuple[bool, str, str]:
    """Validate format and check case-insensitive availability via backend (or Supabase RPC fallback)."""
    ok, cleaned, err = supabase_client.validate_username(username)
    if not ok:
        return False, cleaned, err

    try:
        res = api_client.check_username_available(cleaned)
        return bool(res.get("available")), res.get("username", cleaned), res.get("reason", "")
    except requests.RequestException:
        available, reason = supabase_client.check_username_available_rpc(cleaned)
        return available, cleaned, reason


def _apply_session(result: dict) -> None:
    st.session_state.access_token = result["access_token"]
    st.session_state.refresh_token = result["refresh_token"]
    st.session_state.user_id = result["user_id"]
    st.session_state.user_email = result["email"]
    st.session_state.user_metadata = result.get("user_metadata") or {}


def _clear_session() -> None:
    for k in (
        "access_token",
        "refresh_token",
        "user_id",
        "user_email",
        "user_metadata",
        "username",
        "scorer_analysis",
        "scorer_pdf_bytes",
    ):
        st.session_state.pop(k, None)
    st.session_state.access_token = None
    st.session_state.refresh_token = None
    st.session_state.user_id = None
    st.session_state.user_email = None
    st.session_state.username = None


def _render_google_button() -> None:
    st.markdown(
        "<div style='text-align:center; margin: 12px 0; font-size:12px; color:#98A2B3;'>or</div>",
        unsafe_allow_html=True,
    )
    oauth = supabase_client.google_oauth_url()
    if "error" in oauth:
        st.caption(f"Google sign-in unavailable: {oauth['error']}")
    else:
        st.link_button("Continue with Google", url=oauth["url"], use_container_width=True)


def render_auth_page() -> None:
    """Standalone authentication page shown to unauthenticated visitors."""
    _hide_sidebar_css()

    if "auth_mode" not in st.session_state:
        st.session_state.auth_mode = "signin"

    _, center, _ = st.columns([1, 1.35, 1])
    with center:
        st.markdown(
            """
            <div style="text-align:center; margin-bottom: 20px;">
                <div style="font-family: var(--font-mono); font-size: 12px; color: #98A2B3; margin-bottom: 6px;">
                    ATS RESUME SCORER
                </div>
                <h1 style="font-size: 28px; font-weight: 600; margin: 0 0 6px 0; color: #17181C;">
                    Welcome back
                </h1>
                <p style="font-size: 14px; color: #667085; margin: 0;">
                    Sign in or create an account to access your ATS workspace.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.session_state.get("auth_error"):
            st.error(st.session_state.auth_error)
            st.session_state.auth_error = None
        if st.session_state.get("auth_info"):
            st.info(st.session_state.auth_info)
            st.session_state.auth_info = None

        mode = st.session_state.auth_mode

        with st.container(border=True):
            if mode == "signin":
                with st.form("standalone_signin_form", clear_on_submit=False):
                    email = st.text_input("Email address", key="signin_email", placeholder="you@company.com")
                    password = st.text_input("Password", type="password", key="signin_pw", placeholder="••••••••")
                    submitted = st.form_submit_button("Sign in", use_container_width=True, type="primary")

                if submitted:
                    if not email.strip() or not password:
                        st.session_state.auth_error = "Email and password are required."
                    else:
                        result = supabase_client.sign_in_with_password(email, password)
                        if "error" in result:
                            st.session_state.auth_error = result["error"]
                        else:
                            _apply_session(result)
                    st.rerun()

                c_forgot, c_signup = st.columns(2)
                with c_forgot:
                    if st.button("Forgot password?", use_container_width=True, type="secondary"):
                        st.session_state.auth_mode = "forgot"
                        st.rerun()
                with c_signup:
                    if st.button("Create an account", use_container_width=True, type="secondary"):
                        st.session_state.auth_mode = "signup"
                        st.rerun()

                _render_google_button()

            elif mode == "forgot":
                st.markdown("#### Reset password")
                st.caption("Enter your account email and we will send a password reset link.")
                with st.form("standalone_forgot_form", clear_on_submit=False):
                    reset_email = st.text_input("Email address", key="reset_email", placeholder="you@company.com")
                    sent = st.form_submit_button("Send reset link", use_container_width=True, type="primary")

                if sent:
                    res = supabase_client.reset_password_for_email(reset_email)
                    if "error" in res:
                        st.session_state.auth_error = res["error"]
                    else:
                        st.session_state.auth_info = (
                            f"If an account exists for {reset_email.strip()}, a password reset link has been sent."
                        )
                        st.session_state.auth_mode = "signin"
                    st.rerun()

                if st.button("Back to Sign in", use_container_width=True, type="secondary"):
                    st.session_state.auth_mode = "signin"
                    st.rerun()

            else:  # signup
                with st.form("standalone_signup_form", clear_on_submit=False):
                    username = st.text_input(
                        "Username",
                        key="signup_username",
                        placeholder="alex_dev",
                        help="3–24 characters: letters, numbers, and underscores only.",
                    )
                    email_up = st.text_input("Email address", key="signup_email", placeholder="you@company.com")
                    password_up = st.text_input("Password", type="password", key="signup_pw", placeholder="Min 6 characters")
                    confirm_up = st.text_input("Confirm password", type="password", key="signup_pw_confirm", placeholder="Re-enter password")
                    submitted_up = st.form_submit_button("Create account", use_container_width=True, type="primary")

                if submitted_up:
                    available, cleaned_username, reason = _check_username_availability(username)
                    if not available:
                        st.session_state.auth_error = reason
                    elif not email_up.strip():
                        st.session_state.auth_error = "Email address is required."
                    elif len(password_up) < 6:
                        st.session_state.auth_error = "Password must be at least 6 characters."
                    elif password_up != confirm_up:
                        st.session_state.auth_error = "Passwords do not match."
                    else:
                        result = supabase_client.sign_up_with_password(
                            email_up,
                            password_up,
                            username=cleaned_username,
                        )
                        if "error" in result:
                            st.session_state.auth_error = result["error"]
                        elif result.get("pending_confirmation"):
                            st.session_state.auth_info = (
                                f"Account created! Check {result['email']} to confirm your email, then sign in."
                            )
                            st.session_state.auth_mode = "signin"
                        else:
                            _apply_session(result)
                            try:
                                profile = api_client.save_profile(result["access_token"], cleaned_username)
                                st.session_state.username = profile["username"]
                            except requests.HTTPError as exc:
                                detail = exc.response.json().get("detail", str(exc)) if exc.response is not None else str(exc)
                                st.session_state.auth_error = f"Account created, but profile setup needs attention: {detail}"
                            except requests.RequestException:
                                st.session_state.auth_error = "Account created, but backend is unreachable to save your username. Complete setup below."
                    st.rerun()

                if st.button("Back to Sign in", use_container_width=True, type="secondary"):
                    st.session_state.auth_mode = "signin"
                    st.rerun()

                _render_google_button()


def render_username_setup() -> None:
    """Shown to authenticated users (e.g. Google OAuth) who do not yet have a username profile."""
    _hide_sidebar_css()

    _, center, _ = st.columns([1, 1.35, 1])
    with center:
        st.markdown(
            f"""
            <div style="text-align:center; margin-bottom: 20px;">
                <div style="font-family: var(--font-mono); font-size: 12px; color: #98A2B3; margin-bottom: 6px;">
                    COMPLETE PROFILE
                </div>
                <h1 style="font-size: 26px; font-weight: 600; margin: 0 0 6px 0; color: #17181C;">
                    Choose your username
                </h1>
                <p style="font-size: 14px; color: #667085; margin: 0;">
                    Signed in as <strong>{st.session_state.get("user_email", "")}</strong>. Pick a unique username to continue.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.session_state.get("auth_error"):
            st.error(st.session_state.auth_error)
            st.session_state.auth_error = None

        with st.form("username_setup_form", clear_on_submit=False):
            username = st.text_input(
                "Username",
                key="setup_username",
                placeholder="alex_dev",
                help="3–24 characters: letters, numbers, and underscores only.",
            )
            saved = st.form_submit_button("Save Username & Continue", use_container_width=True, type="primary")

        if saved:
            available, cleaned_username, reason = _check_username_availability(username)
            if not available:
                st.session_state.auth_error = reason
                st.rerun()
            try:
                profile = api_client.save_profile(st.session_state["access_token"], cleaned_username)
                st.session_state.username = profile["username"]
                st.rerun()
            except requests.HTTPError as exc:
                detail = exc.response.json().get("detail", str(exc)) if exc.response is not None else str(exc)
                st.session_state.auth_error = detail
                st.rerun()
            except requests.RequestException:
                st.session_state.auth_error = "Could not reach the backend to save your username. Is uvicorn running on port 8000?"
                st.rerun()

        if st.button("Sign out", use_container_width=True, type="secondary"):
            supabase_client.sign_out()
            _clear_session()
            st.rerun()
