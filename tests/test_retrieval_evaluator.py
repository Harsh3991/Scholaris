from ai_engine.evaluation.retrieval_evaluator import evaluate


def test_evaluate_scores_only_labeled_questions():
    dataset = [
        {
            "id": 1,
            "question": "question one",
            "relevant_urls": ["a", "b"],
        },
        {
            "id": 2,
            "question": "question two",
            "relevant_urls": [],
        },
    ]

    summary, rows = evaluate(
        dataset,
        lambda question: ["a", "c", "b"],
        k=2,
    )

    assert summary == {
        "precision@2": 0.5,
        "recall@2": 0.5,
        "mrr": 1.0,
        "questions": 1,
    }
    assert rows == [
        {
            "id": 1,
            "precision": 0.5,
            "recall": 0.5,
            "rr": 1.0,
        }
    ]
