import streamlit as st


st.header("History")

st.caption(
    "Research sessions from the current application session. "
    "History resets when the app restarts."
)


if not st.session_state.history:
    st.info("No research yet. Start one from the Research page.")


for item in st.session_state.history:
    c1, c2 = st.columns([5, 1])

    c1.markdown(f"*{item['topic']}*")
    c1.caption(item["id"])

    if c2.button("Open", key=item["id"]):
        st.session_state.active_id = item["id"]
        st.switch_page("pages/research.py")