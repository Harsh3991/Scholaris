import streamlit as st


def research_form() -> dict | None:
    with st.form("research_form"):
        st.subheader("Start Research")

        topic = st.text_input(
            "Research topic",
            max_chars=300,
            placeholder="What would you like to research?",
        )
        research_depth = st.selectbox(
            "Research depth",
            options=("quick", "standard", "detailed"),
            index=1,
            format_func=str.title,
        )
        max_sources = st.slider(
            "Maximum sources",
            min_value=1,
            max_value=8,
            value=8,
        )
        submitted = st.form_submit_button("Start research", type="primary")

    if not submitted:
        return None

    topic = topic.strip()
    if not 3 <= len(topic) <= 300:
        st.error("Topic must be between 3 and 300 characters.")
        return None

    return {
        "topic": topic,
        "research_depth": research_depth,
        "max_sources": max_sources,
    }
