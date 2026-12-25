import streamlit as st

CSS = """
<style>
:root { --bg:#1A0933; --side:#12052A; --card:#2E1461; --raise:#3D1C7A; --line:#6D3FC0;
        --accent:#9333EA; --text:#F3E8FF; --muted:#CDB4F6; }
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] { background:var(--bg) !important; color:var(--text) !important; }
[data-testid="stHeader"], [data-testid="stBottom"] > div { background:var(--bg) !important; }
[data-testid="stSidebar"], [data-testid="stSidebar"] > div { background:var(--side) !important; }
h1,h2,h3,h4,h5,h6,p,li,label,.stApp strong,.ui-page-title,.ui-section-title,.ui-card-title,
[data-testid="stMetricValue"] { color:var(--text) !important; }
.ui-breadcrumb,.ui-page-sub,.ui-section-sub,.ui-card-desc,.sidebar-section-label,
[data-testid="stCaptionContainer"] p,[data-testid="stMetricLabel"] p { color:var(--muted) !important; }
.ui-topbar,.ui-section-header,hr { border-color:var(--line) !important; }

/* cards and containers */
.ui-card,[data-testid="stForm"],[data-testid="stExpander"] details,[data-testid="stMetric"],
[data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stVerticalBlock"] [data-testid="stFileUploader"]) {
  background:var(--card) !important; border-color:var(--line) !important; }
[data-testid="stExpander"] summary:hover { background:var(--raise) !important; }
[data-testid="stMetric"] { border:1px solid var(--line); border-radius:10px; padding:12px 16px; }

/* inputs */
[data-baseweb="input"],[data-baseweb="base-input"],[data-baseweb="textarea"],input,textarea,
[data-testid="stFileUploaderDropzone"],pre,code { background:var(--side) !important; color:var(--text) !important; border-color:var(--line) !important; }
input::placeholder,textarea::placeholder { color:#A98BD9 !important; }

/* buttons */
.stButton button,.stDownloadButton button,.stFormSubmitButton button,.stLinkButton a,
[data-testid="stFileUploaderDropzone"] button {
  background:var(--raise) !important; color:var(--text) !important; border:1px solid var(--line) !important; }
button[kind="primary"],button[kind="primaryFormSubmit"],[data-testid="stBaseButton-primary"],
[data-testid="stBaseButton-primaryFormSubmit"] { background:var(--accent) !important; border-color:#C084FC !important; color:#fff !important; }
.stButton button:hover,.stDownloadButton button:hover,.stFormSubmitButton button:hover,.stLinkButton a:hover { background:#7E22CE !important; }
button p,.stLinkButton a p { color:inherit !important; }
button:focus-visible,a:focus-visible { outline:2px solid #E9D5FF !important; outline-offset:2px; }

/* tabs, alerts, progress */
[data-baseweb="tab-list"] { background:transparent !important; }
[data-baseweb="tab"][aria-selected="true"] p { color:#D8B4FE !important; }
[data-baseweb="tab-highlight"] { background:#C084FC !important; }
[data-testid="stAlert"] > div,[data-testid="stAlertContainer"] { background:var(--raise) !important; color:var(--text) !important; }
.ui-progress-track { background:var(--side) !important; }

/* pills, badges, icons */
.ui-pill,.ui-badge,.ui-icon-box { background:var(--raise) !important; color:var(--text) !important; border-color:var(--line) !important; }
.ui-pill-blue { background:#6D28D9 !important; }
.ui-pill-pink { background:#86198F !important; }
.ui-badge-success .ui-badge-dot { background:#D8B4FE !important; }
.ui-badge-info .ui-badge-dot,.ui-badge-neutral .ui-badge-dot { background:#A855F7 !important; }
.ui-badge-warning .ui-badge-dot { background:#C084FC !important; }
.ui-badge-error .ui-badge-dot { background:#E879F9 !important; }
</style>
"""


def inject_theme() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
