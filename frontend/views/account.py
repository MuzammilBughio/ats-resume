import requests
import streamlit as st

from frontend.components.ui import render_html, render_section_header, render_topbar
from frontend.services import api_client, supabase_client


def render() -> None:
    access_token = st.session_state.get("access_token")
    if not access_token:
        st.warning("Authentication required.")
        return

    username = st.session_state.get("username") or ""
    email = st.session_state.get("user_email") or ""
    user_id = st.session_state.get("user_id") or ""

    render_topbar(
        title="Account",
        subtitle="Manage your profile username and authentication settings.",
        breadcrumb="Account / Profile",
        status_label="Active Session",
        status_tone="success",
    )

    profile = None
    try:
        profile = api_client.get_profile(access_token)
    except requests.RequestException:
        pass

    created_at = (profile or {}).get("created_at", "—")
    if created_at and created_at != "—":
        created_at = str(created_at)[:19].replace("T", " ")

    left, right = st.columns(2)

    with left:
        render_section_header("Identity", "Authenticated Supabase profile")
        render_html(
            f"""
            <div class="ui-card">
                <div style="margin-bottom: 14px;">
                    <div style="font-size: 12px; color: #98A2B3; text-transform: uppercase; letter-spacing: 0.05em;">Username</div>
                    <div style="font-size: 16px; font-weight: 600; color: #17181C; margin-top: 2px;">@{username}</div>
                </div>
                <div style="margin-bottom: 14px;">
                    <div style="font-size: 12px; color: #98A2B3; text-transform: uppercase; letter-spacing: 0.05em;">Email</div>
                    <div style="font-size: 14px; color: #17181C; margin-top: 2px;">{email}</div>
                </div>
                <div style="margin-bottom: 14px;">
                    <div style="font-size: 12px; color: #98A2B3; text-transform: uppercase; letter-spacing: 0.05em;">User ID</div>
                    <div class="mono" style="font-size: 12px; color: #667085; margin-top: 2px; word-break: break-all;">{user_id}</div>
                </div>
                <div>
                    <div style="font-size: 12px; color: #98A2B3; text-transform: uppercase; letter-spacing: 0.05em;">Profile Created</div>
                    <div class="mono" style="font-size: 12px; color: #667085; margin-top: 2px;">{created_at}</div>
                </div>
            </div>
            """
        )

    with right:
        render_section_header("Update Username", "Must be unique (3–24 characters)")
        with st.form("account_update_username", clear_on_submit=False):
            new_username = st.text_input(
                "New username",
                value=username,
                placeholder="Enter username",
                help="Letters, numbers, and underscores only.",
            )
            save_btn = st.form_submit_button("Save Username", use_container_width=True, type="primary")

        if save_btn:
            ok, cleaned, err = supabase_client.validate_username(new_username)
            if not ok:
                st.error(err)
            elif cleaned.lower() == username.lower():
                st.info("Username is unchanged.")
            else:
                try:
                    updated = api_client.save_profile(access_token, cleaned)
                    st.session_state.username = updated["username"]
                    st.success(f"Username updated to @{updated['username']}.")
                    st.rerun()
                except requests.HTTPError as exc:
                    detail = exc.response.json().get("detail", str(exc)) if exc.response is not None else str(exc)
                    st.error(detail)
                except requests.RequestException:
                    st.error("Could not reach the backend to update your username.")

        st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
        render_section_header("Security", "Password management")
        if st.button("Send Password Reset Email", use_container_width=True, type="secondary"):
            res = supabase_client.reset_password_for_email(email)
            if "error" in res:
                st.error(res["error"])
            else:
                st.success(f"Password reset link sent to {email}.")
