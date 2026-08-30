"""Rule-based risk score (0-100).

This is deliberately not "AI" and not a black box: it's a fixed, documented
sum of factors a detection rule observed, capped at 100. Anyone reading a
finding's evidence can recompute the score by hand. See docs/detection-rules.md
for why each factor has the weight it does.
"""

FACTOR_FAILED_AUTH = 10
FACTOR_SUSPICIOUS_IP_BEHAVIOR = 20
FACTOR_MULTIPLE_ACCOUNTS_TARGETED = 20
FACTOR_SUCCESS_AFTER_BRUTE_FORCE = 40
# Not one of the original four factors -- privilege escalation is its own
# distinct signal (a normal account suddenly acting as an admin), weighted on
# par with a successful brute force since both represent a likely-compromised
# or misused account rather than just noisy/suspicious traffic.
FACTOR_UNEXPECTED_PRIVILEGED_ACTION = 40
MAX_SCORE = 100


def compute_risk_score(factors: dict[str, int]) -> int:
    """factors is a {label: points} map kept in the finding's evidence so the
    score is always explainable, e.g. {"failed_auth": 50, "success_after_brute_force": 40}."""
    return min(sum(factors.values()), MAX_SCORE)
