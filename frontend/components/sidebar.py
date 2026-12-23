import streamlit as st

from config import APP_NAME
from services.api_client import check_backend_health


@st.cache_data(ttl=30)
def _backend_ok() -> bool:
    return check_backend_health()


def render_sidebar() -> None:
    with st.sidebar:
        st.title(APP_NAME)

        st.caption(
            "AI-powered autonomous research assistant using RAG, "
            "LLMs and multi-agent workflows."
        )

        if _backend_ok():
            st.success("Backend connected")
        else:
            st.error("Backend unavailable")

        with st.expander("About"):
            st.write(
                "Enter a topic to generate a cited research report "
                "from live web sources."
            )