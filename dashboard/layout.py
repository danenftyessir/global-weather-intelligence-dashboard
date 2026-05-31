import streamlit as st
from dashboard.theme import TEXT_PRIMARY

_NAV_PAGES = [
    ("Global Overview",      "/"),
    ("Trend Analysis",       "/Trend_Analysis"),
    ("Air Quality Explorer", "/Air_Quality_Explorer"),
    ("Data Explorer",        "/Data_Explorer"),
]


def render_page_header(title: str, subtitle: str = "") -> None:
    other_pages = [(label, url) for label, url in _NAV_PAGES if label != title]
    links_html = "".join(
        f'<a class="page-nav-item" href="{url}" target="_self">{label}</a>'
        for label, url in other_pages
    )
    st.markdown(
        f"""
        <details class="page-nav-dropdown">
            <summary class="page-nav-title">
                {title}<span class="page-nav-arrow">&#9662;</span>
            </summary>
            <div class="page-nav-menu">
                {links_html}
            </div>
        </details>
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
