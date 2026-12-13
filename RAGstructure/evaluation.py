
from deepeval.metrics import (
    AnswerRelevancyMetric,
    FaithfulnessMetric,
    ContextualRelevancyMetric,
    GEval,
)

from deepeval.test_case import (
    LLMTestCase,
    SingleTurnParams,
)

from RAGstructure.eval_model import GroqJudge


# ---------------------------------------------------------
# Evaluation configuration
# ---------------------------------------------------------

THRESHOLD = 0.7

judge = GroqJudge(
    model="openai/gpt-oss-20b"
)


# ---------------------------------------------------------
# Initialize metrics
# ---------------------------------------------------------

METRICS = {
    "Answer Relevancy": AnswerRelevancyMetric(
        model=judge,
        threshold=THRESHOLD,
        include_reason=True,
    ),

    "Faithfulness": FaithfulnessMetric(
        model=judge,
        threshold=THRESHOLD,
        include_reason=True,
    ),

    "Contextual Relevancy": ContextualRelevancyMetric(
        model=judge,
        threshold=THRESHOLD,
        include_reason=True,
    ),

    "Citation Relevancy": GEval(
        name="Citation Relevancy",
        criteria=(
            "Evaluate whether citations in the actual answer "
            "support the factual claims they accompany. "
            "Check whether the cited information exists in "
            "the retrieval context. Penalize unsupported "
            "claims, irrelevant citations, and missing "
            "citations for factual claims."
        ),
        evaluation_params=[
            SingleTurnParams.INPUT,
            SingleTurnParams.ACTUAL_OUTPUT,
            SingleTurnParams.RETRIEVAL_CONTEXT,
        ],
        model=judge,
        threshold=THRESHOLD,
    ),

    "Correctness": GEval(
        name="Correctness",
        criteria=(
            "Evaluate whether the actual answer correctly "
            "answers the input question and agrees with "
            "the expected answer. Penalize factual errors, "
            "missing important information, and "
            "unsupported claims."
        ),
        evaluation_params=[
            SingleTurnParams.INPUT,
            SingleTurnParams.ACTUAL_OUTPUT,
            SingleTurnParams.EXPECTED_OUTPUT,
        ],
        model=judge,
        threshold=THRESHOLD,
    ),
}


# ---------------------------------------------------------
# Normalize context
# ---------------------------------------------------------

def normalize_context(context):

    if context is None:
        return []

    if isinstance(context, str):
        return [context]

    if isinstance(context, list):

        normalized = []

        for item in context:

            if isinstance(item, str):
                normalized.append(item)

            elif isinstance(item, dict):

                normalized.append(
                    item.get("page_content")
                    or item.get("content")
                    or item.get("text")
                    or str(item)
                )

            else:
                normalized.append(str(item))

        return normalized

    return [str(context)]


# ---------------------------------------------------------
# Evaluate individual answer
# ---------------------------------------------------------

def evaluate_answer(
    question: str,
    answer: str,
    context,
    expected_answer: str = None,
):

    context = normalize_context(context)

    # Build test case
    test_case = LLMTestCase(
        input=question,
        actual_output=answer,
        retrieval_context=context,
        expected_output=expected_answer,
    )

    evaluation_results = {}

    # Run each metric
    for metric_name, metric in METRICS.items():

        # Correctness requires an expected answer
        if (
            metric_name == "Correctness"
            and not expected_answer
        ):

            evaluation_results[metric_name] = {
                "score": None,
                "reason": (
                    "Expected answer not provided. "
                    "Correctness evaluation skipped."
                ),
                "success": None,
            }

            continue

        try:

            metric.measure(test_case)

            score = getattr(metric, "score", None)

            if score is not None:
                score = float(score)

            reason = getattr(
                metric,
                "reason",
                None
            )

            evaluation_results[metric_name] = {
                "score": score,
                "reason": reason,
                "success": (
                    score >= THRESHOLD
                    if score is not None
                    else None
                ),
            }

        except Exception as error:

            evaluation_results[metric_name] = {
                "score": None,
                "reason": str(error),
                "success": None,
            }

    return {
        "threshold": THRESHOLD,
        "metrics": evaluation_results,
    }
