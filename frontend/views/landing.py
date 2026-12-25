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

    
    if history_error:
        st.warning("Recent activity could not be loaded. Please refresh.")

    elif not history:
        with st.container(border=True):
            st.markdown("**No analyses yet**")
            st.write(
                "Upload your first resume on the ATS Scorer page "
                "to see scores and detailed feedback here."
            )
    else:
        for item in history[:5]:
            fname = str(item.get("filename", "resume"))
            score = float(item.get("ats_score", 0))
            created = str(item.get("created_at", ""))[:19].replace("T", " ")

            with st.container(border=True):
                col1, col2 = st.columns([4, 1])

                with col1:
                    st.markdown(f"**{fname}**")
                    st.caption(created)

                with col2:
                    st.markdown(f"**{score:.0f}/100**")


    st.markdown("---")
    render_section_header("Core Capabilities", "Five weighted evaluation dimensions")

    c1, c2, c3 = st.columns(3)

    with c1:
        with st.container(border=True):
            st.markdown("### 📊 Weighted Scoring")
            st.write(
                "Evaluates Formatting (20%), Keywords & Skills (25%), "
                "Content Quality (25%), Skill Validation (15%), "
                "and ATS Compatibility (15%)."
            )

    with c2:
        with st.container(border=True):
            st.markdown("### ✓ Skill Validation")
            st.write(
                "Cross-checks claimed skills against concrete project "
                "and experience descriptions to surface unverified claims."
            )

    with c3:
        with st.container(border=True):
            st.markdown("### 🛡️ JD Alignment")
            st.write(
                "Combines exact keyword matching with semantic similarity "
                "to pinpoint missing requirements and skills gaps."
            )