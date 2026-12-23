import pandas as pd
import plotly.express as px
import streamlit as st


def source_view(sources: list[dict]) -> None:
    st.subheader("Sources")

    if not sources:
        st.info("No sources were collected.")
        return

    df = pd.DataFrame(sources)

    st.dataframe(
        df[["ref", "title", "site", "published_date"]].fillna("Not available"),
        hide_index=True,
    )

    counts = df["site"].value_counts().reset_index()

    st.plotly_chart(
        px.bar(
            counts,
            x="site",
            y="count",
            title="Sources by website",
        )
    )

    for s in sources:
        with st.container(border=True):
            st.markdown(f"*[{s['ref']}] {s['title']}*")

            st.caption(
                f"{s['site']} | Published: "
                f"{s.get('published_date') or 'Not available'}"
            )

            st.write(s.get("excerpt", ""))

            st.link_button(
                "Open original source",
                s["url"],
            )