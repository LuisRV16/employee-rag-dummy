
import pytest

from app.privacy.pii_detection import detect_ssn


@pytest.mark.parametrize("text", [
    "Employee SSN: 123-45-6789",
    "The number is 123 45 6789",
    "The employee identifier is 123456789",
    "John's SSN is 123-45-6789",
    "Multiple values: 123-45-6789 and 234-56-7890",
])
def test_valid_ssn_detection(text):
    assert detect_ssn(text) is True


@pytest.mark.parametrize("text", [
    "Employee SSN: 000-45-6789",
    "Employee SSN: 666-45-6789",
    "Employee SSN: 900-45-6789",
    "Employee SSN: 123-00-6789",
    "Employee SSN: 123-45-0000",
    "Employee SSN: 12-345-6789",
    "Employee SSN: 123-456789",
    "The employee has an identification number.",
    "ABC123456789XYZ",
    "",
])
def test_invalid_ssn_detection(text):
    assert detect_ssn(text) is False


def test_invalid_input():
    with pytest.raises(TypeError):
        detect_ssn(123)
