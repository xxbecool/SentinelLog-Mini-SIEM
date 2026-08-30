from detection_engine.account_anomaly import MultiAccountRule
from detection_engine.base import DetectionRule
from detection_engine.brute_force import BruteForceRule
from detection_engine.privilege_escalation import PrivilegeEscalationRule
from detection_engine.suspicious_login import AccountCompromiseRule
from detection_engine.web_attack import WebScanningRule

# Order matters: correlation/engine.py's dedup lets AUTH-BRUTE-001 defer to
# an already-recorded AUTH-COMP-002/AUTH-MULTI-003 finding over the same
# events, so both of those must run before BruteForceRule for that deferral
# to see them. See _is_duplicate / _BRUTE_FORCE_DEFERS_TO in
# correlation/engine.py.
ALL_RULES: list[DetectionRule] = [
    AccountCompromiseRule(),
    MultiAccountRule(),
    BruteForceRule(),
    WebScanningRule(),
    PrivilegeEscalationRule(),
]
