import re

SSN_PATTERN = re.compile(
    r"(?<!\w)"
    r"(?P<area>[0-9]{3})"
    r"(?P<separator>[- ]?)"
    r"(?P<group>[0-9]{2})"
    r"(?P=separator)"
    r"(?P<serial>[0-9]{4})"
    r"(?!\w)"
)


def is_valid_ssn_structure(match: re.Match) -> bool:
    """
    Validates the structural rules of a US Social Security Number.

    This does not verify whether the SSN was actually issued.
    """

    area = match.group("area")
    group = match.group("group")
    serial = match.group("serial")

    # Invalid area numbers
    if area == "000" or area == "666" or area.startswith("9"):
        return False

    # Invalid group number
    if group == "00":
        return False

    # Invalid serial number
    if serial == "0000":
        return False

    return True


def detect_ssn(text: str) -> bool:
    """
    Detects structurally valid US SSNs in a text prompt.

    Args:
        text (str): Input prompt.

    Returns:
        bool: True if a structurally valid SSN is detected.
              False otherwise.
    """

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    # Search for SSN candidates
    matches = SSN_PATTERN.finditer(text)

    # Validate each candidate
    for match in matches:
        if is_valid_ssn_structure(match):
            return True

    return False
