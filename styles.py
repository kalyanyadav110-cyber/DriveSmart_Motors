"""
styles.py
Single Responsibility: one function that injects the app's custom CSS.
Keeps visual styling out of the page logic.
"""
import streamlit as st

CUSTOM_CSS = """
<style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }

    /* page background: black with a subtle red glow, like FAST Timetable AI */
    .stApp {
        background:
            radial-gradient(circle at 50% 15%, rgba(225, 29, 42, 0.18) 0%, rgba(10, 10, 10, 0) 55%),
            #0A0A0A;
    }

    .hero {
        background: linear-gradient(135deg, #3A0A0F 0%, #0A0A0A 100%);
        border: 1px solid #3A1418;
        border-radius: 16px;
        padding: 28px 32px;
        margin-bottom: 24px;
        box-shadow: 0 8px 24px rgba(225, 29, 42, 0.15);
    }
    .hero h1 {
        color: white;
        margin: 0;
        font-size: 1.8rem;
        font-weight: 700;
    }
    .hero h1 .accent {
        color: #E11D2A;
    }
    .hero p {
        color: #B8ABAB;
        margin: 4px 0 0 0;
        font-size: 0.95rem;
    }

    .team-ribbon {
        position: relative;
        overflow: hidden;
        border: 1px solid rgba(225, 29, 42, 0.22);
        border-radius: 999px;
        background: linear-gradient(135deg, rgba(35, 12, 15, 0.96), rgba(10, 10, 10, 0.92));
        margin-bottom: 16px;
        box-shadow:
            0 10px 28px rgba(225, 29, 42, 0.14),
            inset 0 1px 0 rgba(255, 255, 255, 0.04);
        backdrop-filter: blur(8px);
    }
    .team-ribbon::before {
        content: "";
        position: absolute;
        inset: 0;
        background: linear-gradient(90deg, transparent 0%, rgba(255, 255, 255, 0.04) 50%, transparent 100%);
        pointer-events: none;
    }
    .team-ribbon__track {
        display: flex;
        width: max-content;
        gap: 36px;
        padding: 12px 22px;
        animation: team-ribbon-scroll 38s linear infinite;
        will-change: transform;
    }
    .team-ribbon__item {
        color: #F5F1F1;
        font-size: 1rem;
        font-weight: 650;
        white-space: nowrap;
        letter-spacing: 0.03em;
        text-shadow: 0 1px 0 rgba(0, 0, 0, 0.35);
    }
    @keyframes team-ribbon-scroll {
        from {
            transform: translateX(0);
        }
        to {
            transform: translateX(-50%);
        }
    }

    .metric-card {
        background: #120A0A;
        border: 1px solid #2A1416;
        border-radius: 14px;
        padding: 18px 20px;
        text-align: left;
    }
    .metric-card .label {
        color: #9B8B8B;
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .metric-card .value {
        color: #F5F1F1;
        font-size: 1.6rem;
        font-weight: 700;
        margin-top: 4px;
    }

    .badge {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .badge-available { background: #062B1A; color: #6EE7B7; }
    .badge-sold { background: #3A0A0F; color: #FCA5A5; }

    div[data-testid="stExpander"] {
        border: 1px solid #2A1416;
        border-radius: 12px;
        background: #120A0A;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px 8px 0 0;
    }
    .stTabs [aria-selected="true"] {
        color: #E11D2A !important;
        border-bottom-color: #E11D2A !important;
    }

    /* primary buttons -> red accent */
    .stButton > button[kind="primary"], .stButton > button {
        background-color: #E11D2A;
        border: 1px solid #E11D2A;
        color: white;
    }
    .stButton > button:hover {
        background-color: #C1141F;
        border: 1px solid #C1141F;
        color: white;
    }
</style>
"""


def inject_custom_css():
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def hero(title: str, subtitle: str):
    st.markdown(
        f"""
        <div class="hero">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def metric_card(label: str, value: str):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="label">{label}</div>
            <div class="value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def team_ribbon(items: list[str]):
    repeated_items = items + items
    content = "".join(f'<div class="team-ribbon__item">{item}</div>' for item in repeated_items)
    st.markdown(
        f"""
        <div class="team-ribbon" aria-label="Project team ribbon">
            <div class="team-ribbon__track">
                {content}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def status_badge(status: str) -> str:
    cls = "badge-available" if status == "Available" else "badge-sold"
    return f'<span class="badge {cls}">{status}</span>'