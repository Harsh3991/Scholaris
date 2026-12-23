import streamlit as st
from components.sidebar import render_sidebar
from config import APP_NAME

st.set_page_config(
    page_title=APP_NAME,
    layout="wide",
)


for key, default in {
    "history": [],
    "active_id": None,
    "chats": {},
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


render_sidebar()


st.navigation(
    [
        st.Page("pages/research.py", title="Research", default=True),
        st.Page("pages/sample.py", title="Sample report"),
        st.Page("pages/history.py", title="History"),
        st.Page("pages/about.py", title="About"),
    ]
).run()