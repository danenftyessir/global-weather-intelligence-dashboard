import streamlit as st
from dashboard.theme import TEXT_PRIMARY, TEXT_SECONDARY


def render_page_header(title: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <h1 style="font-size:28px;font-weight:700;color:{TEXT_PRIMARY};margin-bottom:4px;margin-top:0;">{title}</h1>
        <p style="font-size:14px;color:{TEXT_SECONDARY};margin-top:0;margin-bottom:16px;">{subtitle}</p>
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
