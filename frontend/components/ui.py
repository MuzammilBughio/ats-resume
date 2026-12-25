import html
from typing import Optional
import streamlit as st


ICONS = {
    "layers": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>',
    "activity": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>',
    "shield": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>',
    "check": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>',
    "file": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>',
    "cpu": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><line x1="9" y1="1" x2="9" y2="4"/><line x1="15" y1="1" x2="15" y2="4"/><line x1="9" y1="20" x2="9" y2="23"/><line x1="15" y1="20" x2="15" y2="23"/><line x1="20" y1="9" x2="23" y2="9"/><line x1="20" y1="14" x2="23" y2="14"/><line x1="1" y1="9" x2="4" y2="9"/><line x1="1" y1="14" x2="4" y2="14"/></svg>',
}


def badge_html(label: str, tone: str = "neutral") -> str:
    """Return HTML for a compact status badge with a status dot."""
    safe_label = html.escape(label)
    return (
        f'<span class="ui-badge ui-badge-{tone}">'
        f'<span class="ui-badge-dot"></span>{safe_label}'
        f'</span>'
    )


def render_topbar(
    title: str,
    subtitle: str,
    breadcrumb: str = "Workspace",
    status_label: Optional[str] = None,
    status_tone: str = "neutral",
) -> None:
    """Render a consistent Vercel/Linear-style page header with breadcrumb."""
    right_html = badge_html(status_label, status_tone) if status_label else ""
    st.markdown(
        f"""
        <div class="ui-topbar">
            <div>
                <div class="ui-breadcrumb">{html.escape(breadcrumb)}</div>
                <h1 class="ui-page-title">{html.escape(title)}</h1>
                <p class="ui-page-sub">{html.escape(subtitle)}</p>
            </div>
            <div>{right_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(title: str, subtitle: Optional[str] = None) -> None:
    """Render a clean section header."""
    sub_html = f'<p class="ui-section-sub">{html.escape(subtitle)}</p>' if subtitle else ""
    st.markdown(
        f"""
        <div class="ui-section-header">
            <div>
                <h2 class="ui-section-title">{html.escape(title)}</h2>
                {sub_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
