import time

import streamlit as st

from components.progress_view import progress_view
from components.report_view import report_view
from components.research_form import research_form
from components.source_view import source_view
from config import POLL_INTERVAL_S
from services import api_client
from services.api_client import APIError


st.header("Research")


form = research_form()

if form:
    try:
        data = api_client.start_research(**form)

        st.session_state.active_id = data["research_id"]

        st.session_state.history.insert(
            0,
            {
                "id": data["research_id"],
                "topic": form["topic"],
            },
        )

    except APIError as e:
        st.error(str(e))


rid = st.session_state.active_id

if not rid:
    st.info("Enter a research topic above to start.")
    st.stop()


try:
    data = api_client.get_research(rid)

except APIError as e:
    st.error(str(e))

    if st.button("Retry"):
        st.rerun()

    st.stop()


if data["status"] == "running":
    progress_view(data["stage"])
    time.sleep(POLL_INTERVAL_S)
    st.rerun()


if data["status"] == "failed":
    st.error(data["error"] or "Research failed. Please try again.")
    st.stop()


report_view(data)
source_view(data["sources"])


st.subheader("Follow-up Questions")

chats = st.session_state.chats.setdefault(rid, [])

for m in chats:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

        if m.get("citations"):
            st.markdown(
                " ".join(
                    f"[{c['ref']}]({c['url']})"
                    for c in m["citations"]
                )
            )


question = st.chat_input("Ask a question about this research")

if question:
    try:
        answer = api_client.ask_question(rid, question)

    except APIError as e:
        st.error(str(e))
        st.stop()

    chats.extend(
        [
            {
                "role": "user",
                "content": question,
            },
            {
                "role": "assistant",
                "content": answer["answer"],
                "citations": answer["citations"],
            },
        ]
    )

    st.rerun()