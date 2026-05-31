import streamlit as st
from dashboard.theme import TEXT_PRIMARY, TEXT_SECONDARY

_NAV_PAGES = [
    ("pages/1_Global_Overview.py", "Global Overview"),
    ("pages/2_Trend_Analysis.py", "Trend Analysis"),
    ("pages/3_Air_Quality_Explorer.py", "Air Quality Explorer"),
    ("pages/4_Data_Explorer.py", "Data Explorer"),
]


def render_topnav() -> None:
    st.markdown('<div class="topnav-bar">', unsafe_allow_html=True)
    cols = st.columns(len(_NAV_PAGES))
    for col, (path, label) in zip(cols, _NAV_PAGES):
        with col:
            st.page_link(path, label=label, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)


def render_page_header(title: str, subtitle: str) -> None:
    # Main title
    st.markdown(
        f'<h1 style="font-size:48px;font-weight:800;color:{TEXT_PRIMARY};margin:0 0 12px 0;line-height:1.1;letter-spacing:-1px;">Global Weather Intelligence Dashboard</h1>',
        unsafe_allow_html=True,
    )
    # Navigation below main title (no separator)
    render_topnav()
    st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
    # Sub-title + description
    st.markdown(
        f"""
        <div style="padding:8px 0 4px 0;margin-bottom:20px;">
            <h2 style="font-size:36px;font-weight:700;color:{TEXT_PRIMARY};margin:0 0 4px 0;letter-spacing:-0.5px;">{title}</h2>
            <p style="font-size:14px;color:{TEXT_SECONDARY};margin:4px 0 0 0;">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(text: str) -> None:
    st.markdown(
        f'<h3 style="font-size:18px;font-weight:600;color:{TEXT_PRIMARY};margin-bottom:8px;">{text}</h3>',
        unsafe_allow_html=True,
    )


def render_divider() -> None:
    st.divider()


def render_empty_state(message: str = "No data matches the current filters.") -> None:
    st.info(message)
