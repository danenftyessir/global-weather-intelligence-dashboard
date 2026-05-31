import streamlit as st

st.set_page_config(
    page_title="Global Weather Intelligence Dashboard",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

pages = [
    st.Page("pages/1_Global_Overview.py", title="Global Overview"),
    st.Page("pages/2_Trend_Analysis.py", title="Trend Analysis"),
    st.Page("pages/3_Air_Quality_Explorer.py", title="Air Quality Explorer"),
    st.Page("pages/4_Data_Explorer.py", title="Data Explorer"),
]

pg = st.navigation(pages, position="hidden")
pg.run()
