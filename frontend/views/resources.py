import streamlit as st
from frontend.components.ui import render_section_header, render_topbar


def render() -> None:
    """Render the resources page."""
    if not st.session_state.get("access_token"):
        st.warning("Authentication required.")
        return

    render_topbar(
        title="Resources & Guidelines",
        subtitle="Reference standards for ATS-compatible formatting and industry keywords.",
        breadcrumb="Workspace / Resources",
        status_label="Reference",
        status_tone="neutral",
    )

    render_section_header("ATS Optimization Standards", "Formatting and structural best practices")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            """
            <div class="ui-card" style="height: 100%;">
                <div class="ui-card-title" style="color: #15803D;">Recommended Practices</div>
                <ul style="margin: 10px 0 0 18px; color: #667085; font-size: 14px; line-height: 1.75;">
                    <li>Use standard section headings (Experience, Education, Skills)</li>
                    <li>Include relevant keywords from the target job description</li>
                    <li>Maintain clean, single-column layout hierarchy</li>
                    <li>List technical skills explicitly</li>
                    <li>Quantify achievements with concrete metrics</li>
                    <li>Use standard system fonts (Arial, Calibri, Inter)</li>
                    <li>Export as clean PDF or DOCX</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            """
            <div class="ui-card" style="height: 100%;">
                <div class="ui-card-title" style="color: #DC2626;">Patterns to Avoid</div>
                <ul style="margin: 10px 0 0 18px; color: #667085; font-size: 14px; line-height: 1.75;">
                    <li>Avoid nested tables and floating text boxes</li>
                    <li>Do not place contact details inside headers or footers</li>
                    <li>Avoid embedded images, charts, and decorative graphics</li>
                    <li>Do not use non-standard or custom display fonts</li>
                    <li>Avoid multi-column layouts that break reading order</li>
                    <li>Do not keyword-stuff hidden or repetitive terms</li>
                    <li>Spell out domain abbreviations on first use</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("---")
    render_section_header("Common ATS Keywords", "High-signal terms by domain")

    tab1, tab2, tab3 = st.tabs(["Engineering", "Business", "Design"])

    with tab1:
        st.markdown(
            """
            <div class="ui-card">
                <div class="ui-card-title">Software Engineering</div>
                <div class="ui-pill-list">
                    <span class="ui-pill ui-pill-blue">Python</span>
                    <span class="ui-pill ui-pill-blue">Java</span>
                    <span class="ui-pill ui-pill-blue">JavaScript</span>
                    <span class="ui-pill">React</span>
                    <span class="ui-pill">Django</span>
                    <span class="ui-pill">Spring</span>
                    <span class="ui-pill">Git</span>
                    <span class="ui-pill">Docker</span>
                    <span class="ui-pill">Kubernetes</span>
                    <span class="ui-pill">CI/CD</span>
                    <span class="ui-pill">Agile</span>
                    <span class="ui-pill">Scrum</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with tab2:
        st.markdown(
            """
            <div class="ui-card">
                <div class="ui-card-title">Business &amp; Management</div>
                <div class="ui-pill-list">
                    <span class="ui-pill ui-pill-blue">Project Management</span>
                    <span class="ui-pill ui-pill-blue">Stakeholder Engagement</span>
                    <span class="ui-pill">Budget Management</span>
                    <span class="ui-pill">Strategic Planning</span>
                    <span class="ui-pill">Team Leadership</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with tab3:
        st.markdown(
            """
            <div class="ui-card">
                <div class="ui-card-title">Creative &amp; Product Design</div>
                <div class="ui-pill-list">
                    <span class="ui-pill ui-pill-pink">UI/UX Design</span>
                    <span class="ui-pill ui-pill-pink">Wireframing &amp; Prototyping</span>
                    <span class="ui-pill">Adobe Creative Suite</span>
                    <span class="ui-pill">Brand Identity</span>
                    <span class="ui-pill">Visual Communication</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("---")
    render_section_header("ATS-Friendly Templates")
    st.info("Downloadable ATS-optimized resume templates are planned for a future release.")
