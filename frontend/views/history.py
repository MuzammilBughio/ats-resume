import requests
import streamlit as st

from frontend.services import api_client
from frontend.components.ui import render_section_header, render_topbar


def _show_backend_error(exc: Exception) -> None:
    if isinstance(exc, requests.ConnectionError):
        st.error("Could not reach the backend. Is it running on port 8000?")
    elif isinstance(exc, requests.HTTPError) and exc.response is not None:
        st.error(f"Backend returned {exc.response.status_code}: {exc.response.text}")
    else:
        st.error(f"Unexpected error: {exc}")


def render() -> None:
    access_token = st.session_state.get("access_token")
    render_topbar(
        title="Analysis History",
        subtitle="Audit log of past resume evaluations saved to your account.",
        breadcrumb="Workspace / History",
        status_label="Synced" if access_token else "Signed out",
        status_tone="info" if access_token else "neutral",
    )

    if not access_token:
        st.warning("Sign in from the sidebar to view your analysis history.")
        return

    try:
        history = api_client.get_history(access_token)
    except requests.RequestException as exc:
        _show_backend_error(exc)
        return

    if not history:
        st.markdown(
            """
            <div class="ui-card" style="text-align:center; padding: 36px 24px;">
                <div class="ui-card-title">No analyses recorded</div>
                <p class="ui-card-desc" style="margin-bottom: 16px;">
                    Run your first resume evaluation on the ATS Scorer page to populate your history.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        _, mid, _ = st.columns([1.5, 1, 1.5])
        with mid:
            if st.button("Go to ATS Scorer", use_container_width=True, type="primary"):
                st.session_state.current_view = "scorer"
                st.rerun()
        return

    scores = [float(e.get("ats_score", 0)) for e in history]
    avg_score = sum(scores) / len(scores) if scores else 0.0
    latest_score = scores[0] if scores else 0.0

    k1, k2, k3 = st.columns(3)
    k1.metric("Total Analyses", len(history))
    k2.metric("Average Score", f"{avg_score:.0f}/100")
    k3.metric("Latest Score", f"{latest_score:.0f}/100")

    st.markdown("---")
    render_section_header("Saved Evaluations", f"{len(history)} record(s)")

    for idx, entry in enumerate(history):
        filename = entry.get("filename", "resume")
        ats_score = float(entry.get("ats_score", 0))
        created_at = entry.get("created_at", "")
        analysis = entry.get("analysis_result", {}) or {}

        component_scores = analysis.get("component_scores", {}) or {}
        jd_comparison = analysis.get("jd_comparison") or analysis.get("jd_match_analysis")

        with st.expander(f"{filename}  —  {ats_score:.0f}/100  —  {created_at}"):
            c1, c2, c3 = st.columns(3)
            with c1:
                st.metric("Overall", f"{ats_score:.0f}/100")
                st.metric("Formatting", f"{component_scores.get('formatting', 0):.0f}/20")
            with c2:
                st.metric("Keywords", f"{component_scores.get('keywords', 0):.0f}/25")
                st.metric("Content", f"{component_scores.get('content', 0):.0f}/25")
            with c3:
                st.metric("Skill Validation", f"{component_scores.get('skill_validation', 0):.0f}/15")
                st.metric("ATS Compatibility", f"{component_scores.get('ats_compatibility', 0):.0f}/15")

            if jd_comparison:
                st.markdown(f"**JD Match:** `{jd_comparison.get('match_percentage', 0):.0f}%`")

            entry_id = entry.get("id")
            if entry_id:
                if st.button("Delete Entry", key=f"delete_{idx}", type="secondary"):
                    try:
                        api_client.delete_history_entry(str(entry_id), access_token)
                        st.success("Entry deleted.")
                        st.rerun()
                    except requests.RequestException as exc:
                        _show_backend_error(exc)
