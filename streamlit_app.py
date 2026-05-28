import streamlit as st

st.set_page_config(
    page_title="Global Weather Intelligence Dashboard",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

from dashboard.theme import inject_global_css  # noqa: E402

inject_global_css()

st.title("Global Weather Intelligence Dashboard")
st.markdown(
    "Select a page from the sidebar to explore global weather and air-quality patterns "
    "across capital cities worldwide."
)
st.markdown("---")
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.page_link("pages/1_Global_Overview.py", label="Global Overview", icon=None)
with col2:
    st.page_link("pages/2_Trend_Analysis.py", label="Trend Analysis", icon=None)
with col3:
    st.page_link("pages/3_Air_Quality_Explorer.py", label="Air Quality Explorer", icon=None)
with col4:
    st.page_link("pages/4_Data_Explorer.py", label="Data Explorer", icon=None)
