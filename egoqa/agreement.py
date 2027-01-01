"""Inter-rater agreement: Cohen's kappa and label confusion summary."""
from __future__ import annotations

from collections import Counter


def cohens_kappa(rater_a: list[str], rater_b: list[str]) -> dict:
    """Cohen's kappa for two raters labelling the same items.

    Returns kappa (-1..1), observed agreement, expected agreement, and a
    plain-language band. Kappa corrects for agreement expected by chance,
    which raw percent-agreement hides.
    """
    if len(rater_a) != len(rater_b):
        raise ValueError("Rater label lists must have equal length")
    n = len(rater_a)
    if n == 0:
        raise ValueError("Cannot compute kappa on zero items")
    observed = sum(1 for a, b in zip(rater_a, rater_b) if a == b) / n
    count_a, count_b = Counter(rater_a), Counter(rater_b)
    expected = sum((count_a[k] / n) * (count_b[k] / n)
                   for k in set(count_a) | set(count_b))
    kappa = 1.0 if expected == 1.0 else (observed - expected) / (1 - expected)
    if kappa >= 0.8:
        band = "almost perfect"
    elif kappa >= 0.6:
        band = "substantial"
    elif kappa >= 0.4:
        band = "moderate"
    elif kappa >= 0.2:
        band = "fair"
    else:
        band = "slight/poor — retrain raters or fix the rubric"
    return {"items": n, "observed_agreement": round(observed, 4),
            "expected_agreement": round(expected, 4),
            "kappa": round(kappa, 4), "interpretation": band}


def disagreement_report(rater_a: list[str], rater_b: list[str]) -> list[dict]:
    """Most common label confusions between two raters, worst first."""
    pairs = Counter((a, b) for a, b in zip(rater_a, rater_b) if a != b)
    return [{"rater_a": a, "rater_b": b, "count": c}
            for (a, b), c in pairs.most_common()]
