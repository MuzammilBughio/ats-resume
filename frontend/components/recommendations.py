import html
from typing import Any, Dict

import streamlit as st
from frontend.components.ui import render_section_header


def display_recommendations(analysis: Dict[str, Any]) -> None:
    suggestions = analysis.get("suggestions") or []
    if not suggestions:
        return

    render_section_header("Recommendations", "Additional improvements for higher ATS compatibility")
    items_html = "".join(
        f'<li style="margin-bottom: 6px;">{html.escape(str(s))}</li>'
        for s in suggestions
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
