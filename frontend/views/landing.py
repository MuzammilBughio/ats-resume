import html
import requests
import streamlit as st

from frontend.components.ui import ICONS, render_section_header, render_topbar
from frontend.services import api_client


def render() -> None:
    access_token = st.session_state.get("access_token")
    if not access_token:
        st.warning("Authentication required.")
        return

    username = st.session_state.get("username") or "there"
    render_topbar(
        title=f"Welcome, @{username}",
        subtitle="Overview of your ATS resume evaluations, recent scores, and quick actions.",
        breadcrumb="Workspace / Overview",
        status_label="Authenticated",
        status_tone="success",
    )

    # Fetch real user history for activity metrics
    history = []
    history_error = None
    try:
        history = api_client.get_history(access_token)
    except requests.RequestException:
        history_error = "Unable to reach the backend to load recent activity."

    total_count = len(history)
    scores = [float(item.get("ats_score", 0)) for item in history]
    avg_score = (sum(scores) / len(scores)) if scores else 0.0
    latest_score = scores[0] if scores else 0.0

    k1, k2, k3 = st.columns(3)
    k1.metric("Total Resumes Analyzed", total_count)
    k2.metric("Average ATS Score", f"{avg_score:.0f}/100" if total_count else "—")
    k3.metric("Latest ATS Score", f"{latest_score:.0f}/100" if total_count else "—")

    if history_error:
        st.warning(history_error)

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
    col_cta, col_secondary, _ = st.columns([1.4, 1.2, 2.4])
    with col_cta:
        if st.button("Launch ATS Scorer", use_container_width=True, type="primary"):
            st.session_state.current_view = "scorer"
            st.rerun()
    with col_secondary:
        if st.button("View Full History", use_container_width=True, type="secondary"):
            st.session_state.current_view = "history"
            st.rerun()

    st.markdown("---")
    render_section_header("Recent Activity", "Your latest saved resume analyses")

    if not history:
        st.markdown(
            """
            <div class="ui-card" style="padding: 24px;">
                <div class="ui-card-title">No analyses yet</div>
                <p class="ui-card-desc">
                    Upload your first resume on the ATS Scorer page to see scores and detailed feedback here.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        rows_html = []
        for item in history[:5]:
            fname = html.escape(str(item.get("filename", "resume")))
            score = float(item.get("ats_score", 0))
            created = html.escape(str(item.get("created_at", ""))[:19].replace("T", " "))
            rows_html.append(
                f"""
                <div style="display: flex; align-items: center; justify-content: space-between; padding: 12px 0; border-bottom: 1px solid #EEF0F3;">
                    <div>
                        <div style="font-size: 14px; font-weight: 600; color: #17181C;">{fname}</div>
                        <div class="mono" style="font-size: 12px; color: #98A2B3;">{created}</div>
                    </div>
                    <div class="mono" style="font-size: 14px; font-weight: 600; color: #17181C;">{score:.0f}/100</div>
                </div>
                """
            )
        st.markdown(
            f'<div class="ui-card" style="padding: 8px 20px;">{"".join(rows_html)}</div>',
            unsafe_allow_html=True,
        )

    st.markdown("---")
    render_section_header("Core Capabilities", "Five weighted evaluation dimensions")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(
            f"""
            <div class="ui-card" style="height: 100%;">
                <div class="ui-icon-box ui-icon-box-blue">{ICONS["activity"]}</div>
                <div class="ui-card-title">Weighted Scoring</div>
                <p class="ui-card-desc">
                    Evaluates Formatting (20%), Keywords &amp; Skills (25%), Content Quality (25%),
                    Skill Validation (15%), and ATS Compatibility (15%).
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"""
            <div class="ui-card" style="height: 100%;">
                <div class="ui-icon-box ui-icon-box-pink">{ICONS["check"]}</div>
                <div class="ui-card-title">Skill Validation</div>
                <p class="ui-card-desc">
                    Cross-checks claimed skills against concrete project and experience descriptions
                    to surface unverified claims.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            f"""
            <div class="ui-card" style="height: 100%;">
                <div class="ui-icon-box">{ICONS["shield"]}</div>
                <div class="ui-card-title">JD Alignment</div>
                <p class="ui-card-desc">
                    Combines exact keyword matching with semantic similarity to pinpoint missing
                    requirements and skills gaps.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
