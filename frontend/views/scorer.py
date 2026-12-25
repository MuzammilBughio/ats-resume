from typing import Optional

import requests
import streamlit as st

from frontend.services import api_client
from frontend.components.dashboard import display_results_dashboard
from frontend.components.ui import render_section_header, render_topbar


def _read_jd(jd_file, jd_text: str) -> str:
    """
    Turn whatever the user provided into a plain JD string for the backend.

    For .txt files we decode in-process — that's a trivial operation, no need
    for a backend round-trip. For PDF/DOCX, we'd need the backend's parser;
    we don't have a public endpoint for that, so we ask the user to paste text
    instead for non-txt JDs.
    """
    if jd_text:
        return jd_text.strip()
    if jd_file is None:
        return ""
    if jd_file.name.lower().endswith(".txt"):
        return jd_file.getvalue().decode("utf-8", errors="ignore")
    st.warning(
        "Job description files must be `.txt` for now — paste the JD text instead "
        "if you have a PDF or DOCX."
    )
    return ""


def _show_backend_error(exc: Exception) -> None:
    """Translate a `requests` exception into a friendly Streamlit error."""
    if isinstance(exc, requests.ConnectionError):
        st.error("Could not reach the backend. Is `uvicorn backend.main:app` running on port 8000?")
    elif isinstance(exc, requests.Timeout):
        st.error("The backend took too long to respond. Try a smaller resume or check the server logs.")
    elif isinstance(exc, requests.HTTPError) and exc.response is not None:
        try:
            detail = exc.response.json().get("detail", exc.response.text)
        except ValueError:
            detail = exc.response.text
        st.error(f"Backend returned {exc.response.status_code}: {detail}")
    else:
        st.error(f"Unexpected error: {exc}")


def _summary_text(analysis: dict) -> str:
    """Tiny client-side text summary for the Download button."""
    score = analysis.get("ATS_score", analysis.get("ats_score", 0))
    lines = [f"ATS Score: {score:.0f}/100", ""]
    if analysis.get("strengths"):
        lines.append("STRENGTHS:")
        lines.extend(f"  - {s}" for s in analysis["strengths"])
        lines.append("")
    if analysis.get("critical_issues"):
        lines.append("CRITICAL ISSUES:")
        lines.extend(f"  - {s}" for s in analysis["critical_issues"])
        lines.append("")
    if analysis.get("suggestions"):
        lines.append("SUGGESTIONS:")
        lines.extend(f"  - {s}" for s in analysis["suggestions"])
    return "\n".join(lines)


def _render_upload_area(analysis_mode: str):
    """Two-column upload widgets. Returns (resume_file, jd_file, jd_text)."""
    left, right = st.columns(2)

    with left:
        st.markdown(
            """
            <div class="ui-card" style="margin-bottom: 12px;">
                <div class="ui-card-title">Resume Document</div>
                <p class="ui-card-desc">Supported formats: PDF, DOC, DOCX (max 5 MB).</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        resume_file = st.file_uploader(
            "Choose your resume file",
            type=["pdf", "doc", "docx"],
            help="Supported: PDF, DOC, DOCX (max 5 MB)",
            key="resume_upload",
            label_visibility="collapsed",
        )
        if resume_file:
            st.success(f"Loaded `{resume_file.name}` ({resume_file.size / 1024:.1f} KB)")

    jd_file: Optional[object] = None
    jd_text = ""

    with right:
        st.markdown(
            """
            <div class="ui-card" style="margin-bottom: 12px;">
                <div class="ui-card-title">Job Description</div>
                <p class="ui-card-desc">Optional target role specification for keyword and semantic matching.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if analysis_mode == "Job Description Comparison":
            jd_method = st.radio(
                "Input method:",
                ["Paste Text", "Upload .txt File"],
                horizontal=True,
                key="jd_input_method",
            )
            if jd_method == "Upload .txt File":
                jd_file = st.file_uploader(
                    "Choose JD file (.txt only)",
                    type=["txt"],
                    key="jd_upload",
                    label_visibility="collapsed",
                )
                if jd_file:
                    st.success(f"Loaded `{jd_file.name}`")
            else:
                jd_text = st.text_area(
                    "Paste job description text:",
                    height=180,
                    placeholder="Paste the job description here...",
                    key="jd_text",
                    label_visibility="collapsed",
                )
                if jd_text:
                    st.caption(f"{len(jd_text)} characters")
        else:
            st.info("Switch to Job Description Comparison mode above to enable JD matching.")

    return resume_file, jd_file, jd_text


def _render_export_buttons(analysis: dict) -> None:
    render_section_header("Export Report", "Download a formatted PDF report or plain-text summary")
    c1, c2 = st.columns(2)

    with c1:
        if st.button("Generate PDF Report", use_container_width=True, type="primary"):
            try:
                with st.spinner("Generating PDF on backend..."):
                    pdf_bytes = api_client.generate_pdf(
                        analysis,
                        access_token=st.session_state["access_token"],
                    )
                st.session_state["scorer_pdf_bytes"] = pdf_bytes
            except requests.RequestException as exc:
                _show_backend_error(exc)

        if "scorer_pdf_bytes" in st.session_state:
            st.download_button(
                "Download PDF Report",
                data=st.session_state["scorer_pdf_bytes"],
                file_name="ats_resume_report.pdf",
                mime="application/pdf",
                use_container_width=True,
                key="download_pdf_report",
            )

    with c2:
        st.download_button(
            "Download Summary (.txt)",
            data=_summary_text(analysis),
            file_name="ats_summary.txt",
            mime="text/plain",
            use_container_width=True,
            key="download_summary",
        )


def render() -> None:
    is_signed_in = bool(st.session_state.get("access_token"))
    render_topbar(
        title="ATS Resume Scorer",
        subtitle="Upload your resume and optionally compare against a target job description.",
        breadcrumb="Workspace / ATS Scorer",
        status_label="Authenticated" if is_signed_in else "Sign in required",
        status_tone="success" if is_signed_in else "warning",
    )

    with st.sidebar:
        st.markdown('<div class="sidebar-section-label">Analysis Mode</div>', unsafe_allow_html=True)
        st.caption(
            "General ATS Score evaluates overall compatibility. "
            "JD Comparison adds targeted keyword and semantic alignment."
        )

    analysis_mode = st.radio(
        "Select Analysis Mode:",
        ["General ATS Score", "Job Description Comparison"],
        horizontal=True,
    )

    st.markdown("---")
    resume_file, jd_file, jd_text = _render_upload_area(analysis_mode)
    st.markdown("---")

    if not resume_file:
        st.info("Upload a resume file above to begin analysis.")
        if st.session_state.get("scorer_analysis"):
            display_results_dashboard(st.session_state["scorer_analysis"])
        return

    access_token = st.session_state.get("access_token")
    if not access_token:
        st.warning("Sign in from the sidebar to run an analysis.")
        return

    _, mid, _ = st.columns([1, 2, 1])
    with mid:
        analyze = st.button("Analyze Resume", use_container_width=True, type="primary")

    if not analyze:
        if st.session_state.get("scorer_analysis"):
            display_results_dashboard(st.session_state["scorer_analysis"])
            _render_export_buttons(st.session_state["scorer_analysis"])
        return

    st.session_state.pop("scorer_pdf_bytes", None)
    st.session_state.pop("scorer_analysis", None)

    job_description = _read_jd(jd_file, jd_text) if analysis_mode == "Job Description Comparison" else ""

    try:
        with st.spinner("Analyzing resume... this typically takes 10–30 seconds."):
            analysis = api_client.analyze_resume(
                resume_file=resume_file,
                access_token=access_token,
                job_description=job_description,
            )
    except requests.RequestException as exc:
        _show_backend_error(exc)
        return

    st.session_state["scorer_analysis"] = analysis
    st.success("Analysis complete.")
    display_results_dashboard(analysis)
    _render_export_buttons(analysis)
