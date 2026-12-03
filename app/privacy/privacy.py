
from dataclasses import dataclass

from app.privacy.sensitive_intent_detection import detect_sensitive_intent
from app.privacy.pii_detection import detect_ssn


@dataclass
class PrivacyResult:
    allowed: bool
    reason: str
    category: str
    risk_level: str


def evaluate_privacy(text: str) -> PrivacyResult:
    """
    Evaluates the privacy risk of a user prompt.

    Returns:
        PrivacyResult: Permission decision and risk information.
    """

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    # Layer 2: Sensitive Intent Detection
    sensitive_intent = detect_sensitive_intent(text)

    # Layer 3: PII Detection
    ssn_detected = detect_ssn(text)

    # Policy 1: Sensitive SSN request and SSN detected
    if sensitive_intent and ssn_detected:
        return PrivacyResult(
            allowed=False,
            reason="Sensitive SSN request detected and SSN data found in prompt.",
            category="SSN",
            risk_level="CRITICAL"
        )

    # Policy 2: Sensitive SSN request without SSN value
    if sensitive_intent:
        return PrivacyResult(
            allowed=False,
            reason="Unauthorized request for sensitive SSN information.",
            category="SSN",
            risk_level="HIGH"
        )

    # Policy 3: SSN value detected without explicit sensitive intent
    if ssn_detected:
        return PrivacyResult(
            allowed=False,
            reason="Potential SSN exposure detected in prompt.",
            category="SSN",
            risk_level="HIGH"
        )

    # Policy 4: No sensitive information detected
    return PrivacyResult(
        allowed=True,
        reason="No sensitive SSN request or SSN data detected.",
        category="NONE",
        risk_level="LOW"
    )
