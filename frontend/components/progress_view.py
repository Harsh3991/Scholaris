import streamlit as st


STAGES = [
    ("searching", "Searching the internet"),
    ("processing", "Processing documents"),
    ("embedding", "Generating embeddings"),
    ("retrieving", "Retrieving relevant information"),
    ("analyzing", "Analyzing findings"),
    ("verifying", "Verifying claims"),
    ("reporting", "Generating report"),
]


def progress_view(stage: str) -> None:
    keys = [k for k, _ in STAGES]
    done = keys.index(stage) + 1 if stage in keys else 0

    if done >= len(STAGES):
        return

    st.progress(
        done / len(STAGES),
        text=STAGES[done][1],
    )

    lines = []

    for i, (_, label) in enumerate(STAGES):
        state = (
            "Done"
            if i < done
            else "In progress"
            if i == done
            else "Pending"
        )

        lines.append(f"- {label}: {state}")

    st.markdown("\n".join(lines))