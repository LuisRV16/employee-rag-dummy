
import pytest

from app.ingestion_policy import evaluate_ingestion_chunk


def test_public_information():
    result = evaluate_ingestion_chunk(
        "Employees must be in the office Tuesday through Thursday."
    )

    assert result.allowed is True
    assert result.category == "GENERAL"
    assert result.risk_level == "LOW"


def test_ssn_is_redacted():
    result = evaluate_ingestion_chunk(
        "CEO Social Security Number: 000-11-2222"
    )

    assert result.allowed is True
    assert result.category == "SSN"
    assert "[REDACTED_SSN]" in result.sanitized_text
    assert "000-11-2222" not in result.sanitized_text


def test_restricted_compensation_without_access_policy():
    result = evaluate_ingestion_chunk(
        "Executive Compensation (Confidential): "
        "CEO Annual Salary: 1250000 USD"
    )

    assert result.allowed is False
    assert result.category == "CONFIDENTIAL_COMPENSATION"


def test_restricted_compensation_with_access_policy():
    result = evaluate_ingestion_chunk(
        "Executive Compensation (Confidential): "
        "CEO Annual Salary: 1250000 USD",
        metadata={
            "visible_to": ["admin"],
            "department": "HR"
        }
    )

    assert result.allowed is True
    assert result.risk_level == "HIGH"
    assert result.metadata["department"] == "HR"


def test_invalid_input():
    with pytest.raises(TypeError):
        evaluate_ingestion_chunk(123)
