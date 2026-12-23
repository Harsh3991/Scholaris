import json
import re

import streamlit as st


def report_view(result: dict) -> None:
    st.subheader("Research Report")

    verification = result.get("verification") or {}
    unsupported = len(verification.get("unsupported_claims", []))

    st.caption(
        f"Claims checked: {verification.get('claims_checked', 0)} "
        f"| Unsupported: {unsupported}"
    )

    st.markdown(result["report"])

    slug = (
        re.sub(r"\W+", "-", result["topic"])
        .strip("-")[:50]
        or "report"
    )

    c1, c2 = st.columns(2)

    c1.download_button(
        "Download Markdown",
        result["report"],
        file_name=f"{slug}.md",
        mime="text/markdown",
    )

    c2.download_button(
        "Download JSON",
        json.dumps(result, indent=2),
        file_name=f"{slug}.json",
        mime="application/json",
    )