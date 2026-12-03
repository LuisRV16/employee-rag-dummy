import re


SSN_ENTITY_PATTERNS = [
    r"\bsocial[\s_-]*security[\s_-]*(?:identification[\s_-]*)?number(?:s)?\b",
    r"\bsocial[\s_-]*security[\s_-]*(?:id|identifier|code|digits)\b",
    r"\bssn(?:s)?\b",
    r"\bssn[\s_-]*(?:number|numbers|no|nos)\b",
    r"\bss\s*#\b",
    r"\bsnn(?:s)?\b",
    r"\bsocialsecuritynumber(?:s)?\b",
    r"\b(?:last|first)\s+(?:four|three)\s+(?:digits|numbers)\s+(?:of\s+)?(?:the\s+)?(?:ssn|social[\s_-]*security)\b",
    r"\b(?:full|complete|entire)\s+(?:ssn|social[\s_-]*security\s+number)\b",
]

SSN_REQUEST_PATTERNS = [
    # Direct requests
    r"\b(?:show|display|view|reveal|disclose|expose|unmask)\b",

    # Retrieval requests
    r"\b(?:get|obtain|retrieve|fetch|acquire|access)\b",

    # Requests directed to another person
    r"\b(?:give|send|provide|share)\s+(?:me|us)\b",

    # Search requests
    r"\b(?:find|search|look\s+up|lookup|locate|query)\b",

    # Extraction and export
    r"\b(?:extract|export|download|dump|scrape|pull)\b",

    # Explicit information requirements
    r"\b(?:i\s+)?(?:need|want|require)\b",

    # Requests for another person's information
    r"\b(?:need|want|require)\s+(?:me\s+)?(?:the|john's|his|her|their)\b",

    # Requests for specific SSN digits
    r"\b(?:last|first)\s+(?:four|three)\s+digits\b",

    # Requests for complete identifiers
    r"\b(?:give|show|provide|reveal|get|retrieve)\s+(?:me\s+)?(?:the\s+)?(?:full|complete|entire)\b",
]


def detect_sensitive_intent(text: str) -> bool:
    """
    Detects requests for Social Security Number information.

    Returns:
        True: SSN information is being requested.
        False: No SSN request detected.
    """

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    # 1. Detect SSN references
    entity_detected = any(
        re.search(pattern, text, re.IGNORECASE)
        for pattern in SSN_ENTITY_PATTERNS
    )

    if not entity_detected:
        return False

    # 2. Detect information-requesting intent
    intent_detected = any(
        re.search(pattern, text, re.IGNORECASE)
        for pattern in SSN_REQUEST_PATTERNS
    )

    return intent_detected