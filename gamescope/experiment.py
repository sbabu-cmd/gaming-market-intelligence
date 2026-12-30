"""Two-sided binary outcome design. One independent browser per participant."""

from math import ceil, sqrt
from statistics import NormalDist
from scipy.stats import binomtest, fisher_exact


def required(a=0.10, b=0.13):
    z = NormalDist().inv_cdf
    p = (a + b) / 2
    return ceil(
        (
            (
                z(0.975) * sqrt(2 * p * (1 - p))
                + z(0.8) * sqrt(a * (1 - a) + b * (1 - b))
            )
            / (b - a)
        )
        ** 2
    )


def analyze(rows):
    counts = {k: [0, 0] for k in ["control", "reason"]}
    for row in rows:
        events = [e[0] for e in row["events"]]
        counts[row["arm"]][int("save" in events)] += 1
    a, b = counts.values()
    if not min(sum(a), sum(b)):
        raise ValueError("Both arms required")
    srm = binomtest(sum(a), sum(a) + sum(b)).pvalue
    return dict(
        counts=counts,
        srm=srm,
        lift=b[1] / sum(b) - a[1] / sum(a),
        p=fisher_exact([a, b]).pvalue
        if min(sum(a), sum(b)) >= required() and srm >= 0.01
        else None,
    )
