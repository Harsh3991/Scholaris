import json

from ai_engine import config

DATASET_PATH = config.ROOT / "evaluation" / "dataset.json"
RESULTS_DIR = config.ROOT / "evaluation" / "results"


def precision_at_k(relevant: list[bool], k: int) -> float:
    return sum(relevant[:k]) / k if k else 0.0


def recall_at_k(relevant: list[bool], k: int, total_relevant: int) -> float:
    return sum(relevant[:k]) / total_relevant if total_relevant else 0.0


def reciprocal_rank(relevant: list[bool]) -> float:
    return next(
        (1 / i for i, r in enumerate(relevant, 1) if r),
        0.0
    )


def _mean(xs: list[float]) -> float:
    return round(sum(xs) / len(xs), 4) if xs else 0.0


def load_dataset() -> list[dict]:
    return json.loads(DATASET_PATH.read_text(encoding="utf-8"))


def evaluate(
    dataset: list[dict],
    search,
    k: int = config.RETRIEVAL_TOP_K
) -> tuple[dict, list[dict]]:
    """
    search(question) returns ranked source URLs.
    Items without labelled relevant_urls are skipped.
    """
    rows = []

    for item in dataset:
        gold = set(item.get("relevant_urls", []))

        if not gold:
            continue

        ranked = [
            u in gold
            for u in dict.fromkeys(search(item["question"]))
        ]

        rows.append(
            {
                "id": item["id"],
                "precision": precision_at_k(ranked, k),
                "recall": recall_at_k(ranked, k, len(gold)),
                "rr": reciprocal_rank(ranked),
            }
        )

    summary = {
        f"precision@{k}": _mean([r["precision"] for r in rows]),
        f"recall@{k}": _mean([r["recall"] for r in rows]),
        "mrr": _mean([r["rr"] for r in rows]),
        "questions": len(rows),
    }

    return summary, rows


def save(name: str, summary: dict, rows: list[dict]) -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    (
        RESULTS_DIR / f"{name}.json"
    ).write_text(
        json.dumps(
            {
                "summary": summary,
                "rows": rows
            },
            indent=2
        ),
        encoding="utf-8"
    )