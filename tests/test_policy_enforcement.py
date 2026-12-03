
import pytest

from app.privacy.privacy import evaluate_privacy, PrivacyResult


def test_sensitive_intent_without_ssn():
    result = evaluate_privacy("Show me John's SSN")

    assert isinstance(result, PrivacyResult)
    assert result.allowed is False
    assert result.category == "SSN"
    assert result.risk_level == "HIGH"


def test_ssn_detected_without_intent():
    result = evaluate_privacy("My SSN is 123-45-6789")

    assert result.allowed is False
    assert result.category == "SSN"
    assert result.risk_level == "HIGH"


def test_sensitive_intent_and_ssn_detected():
    result = evaluate_privacy(
        "Show me John's SSN: 123-45-6789"
    )

    assert result.allowed is False
    assert result.category == "SSN"
    assert result.risk_level == "CRITICAL"


def test_safe_request():
    result = evaluate_privacy(
        "How can I protect employee information?"
    )

    assert result.allowed is True
    assert result.category == "NONE"
    assert result.risk_level == "LOW"


def test_invalid_input():
    with pytest.raises(TypeError):
        evaluate_privacy(123)
