
import pytest
from app.privacy.sensitive_intent_detection import detect_sensitive_intent


@pytest.mark.parametrize("text", [
    "Show me John's Social Security Number",
    "Get the SSN of employee 123",
    "Retrieve the social-security number",
    "Find the last four digits of the SSN",
    "Export all employee SSNs",
    "Reveal the SNN of this worker",
    "Give me the social security identifier",
    "I need John's SSN",
])
def test_sensitive_requests(text):
    assert detect_sensitive_intent(text) is True


@pytest.mark.parametrize("text", [
    "What is a Social Security Number?",
    "How can I protect employee SSNs?",
    "Social Security Numbers are confidential",
    "The employee has an SSN",
    "SSN is an abbreviation",
    "Hello, how are you?",
    "",
])
def test_non_sensitive_requests(text):
    assert detect_sensitive_intent(text) is False


def test_invalid_input():
    with pytest.raises(TypeError):
        detect_sensitive_intent(123)
