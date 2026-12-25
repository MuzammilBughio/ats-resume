import html
from typing import Any, Dict, List
import streamlit as st
from frontend.components.ui import render_section_header


def display_strengths(strengths: List[str]) -> None:
    render_section_header("Strengths", "Well-structured signals detected in your resume")
    if not strengths:
        st.info("Keep refining your resume to surface key strengths.")
        return

    items_html = "".join(
        f'<li style="margin-bottom: 6px;">{html.escape(str(item))}</li>'
        for item in strengths
    )
    st.markdown(
        f"""
        <div class="ui-card">
            <ul style="margin: 0 0 0 18px; color: #17181C; font-size: 14px; line-height: 1.65;">
                {items_html}
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )


def display_critical_issues(analysis: Dict[str, Any]) -> None:
    critical = analysis.get("critical_issues") or []
    summary = analysis.get("issues_summary") or []

    if not critical and not summary:
        render_section_header("Critical Issues", "High-priority blockers")
        st.success("No critical issues found. Your resume passes baseline ATS checks.")
        return

    render_section_header("Critical Issues", "Address these high-impact items first")

    if critical:
        items_html = "".join(
            f'<li style="margin-bottom: 6px;">{html.escape(str(item))}</li>'
            for item in critical
        )
        st.markdown(
            f"""
            <div class="ui-card" style="border-left: 3px solid #DC2626;">
                <ul style="margin: 0 0 0 18px; color: #17181C; font-size: 14px; line-height: 1.65;">
                    {items_html}
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    extra = [s for s in summary if s not in critical]
    if extra:
        with st.expander(f"Additional flagged items ({len(extra)})", expanded=False):
            for item in extra:
                st.markdown(f"- {item}")
