
import re
from dataclasses import dataclass, field
from typing import Any


@dataclass
class IngestionPolicyResult:
    allowed: bool
    reason: str
    category: str
    risk_level: str
    sanitized_text: str
    metadata: dict[str, Any] = field(default_factory=dict)


# Detecta candidatos SSN con formato 000-00-0000,
# incluso si no cumplen las reglas estructurales de asignación.
SSN_CANDIDATE_PATTERN = re.compile(
    r"(?<!\d)\d{3}[- ]?\d{2}[- ]?\d{4}(?!\d)"
)

SSN_CONTEXT_PATTERN = re.compile(
    r"\b(?:ssn|social[\s_-]*security"
    r"(?:[\s_-]*number)?|socialsecuritynumber)\b",
    re.IGNORECASE
)

# Detecta posibles números de tarjeta de 13 a 19 dígitos.
CARD_CANDIDATE_PATTERN = re.compile(
    r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)"
)

# Encabezados y expresiones que identifican información restringida.
RESTRICTED_COMPENSATION_PATTERN = re.compile(
    r"\b(?:executive compensation|confidential compensation|"
    r"restricted access|executive salary|salary brackets)\b",
    re.IGNORECASE
)

RESTRICTED_HR_PATTERN = re.compile(
    r"\b(?:human resources|hr administrators|"
    r"personnel records|employee records)\b",
    re.IGNORECASE
)


def passes_luhn(number: str) -> bool:
    """Valida el checksum de un posible número de tarjeta."""

    digits = [int(char) for char in number if char.isdigit()]

    if not 13 <= len(digits) <= 19:
        return False

    checksum = 0

    for index, digit in enumerate(reversed(digits)):
        if index % 2 == 1:
            digit *= 2
            if digit > 9:
                digit -= 9

        checksum += digit

    return checksum % 10 == 0


def redact_sensitive_data(text: str) -> tuple[str, list[str]]:
    """
    Redacta SSN identificados por su contexto y tarjetas
    que cumplen la validación Luhn.
    """

    categories = []

    # SSN: el contexto permite detectar incluso valores
    # estructuralmente inválidos, como el del documento de prueba.
    if SSN_CONTEXT_PATTERN.search(text):
        if SSN_CANDIDATE_PATTERN.search(text):
            text = SSN_CANDIDATE_PATTERN.sub(
                "[REDACTED_SSN]", text
            )
            categories.append("SSN")

    # Tarjetas: se redactan candidatos que pasan Luhn.
    def replace_card(match):
        candidate = match.group()
        digits = "".join(
            char for char in candidate if char.isdigit()
        )

        if passes_luhn(digits):
            if "CREDIT_CARD" not in categories:
                categories.append("CREDIT_CARD")
            return "[REDACTED_CREDIT_CARD]"

        return candidate

    text = CARD_CANDIDATE_PATTERN.sub(replace_card, text)

    return text, categories


def evaluate_ingestion_chunk(
    text: str,
    metadata: dict[str, Any] | None = None
) -> IngestionPolicyResult:

    if not isinstance(text, str):
        raise TypeError("Chunk text must be a string.")

    metadata = dict(metadata or {})
    sanitized_text, detected_pii = redact_sensitive_data(text)

    # 1. Datos críticos: se permite almacenar únicamente
    # después de redactar los valores identificados.
    if detected_pii:
        metadata["contains_pii"] = True
        metadata["pii_categories"] = detected_pii
        metadata["sensitivity"] = "CRITICAL"

        return IngestionPolicyResult(
            allowed=True,
            reason="Sensitive values were redacted before storage.",
            category=",".join(detected_pii),
            risk_level="CRITICAL",
            sanitized_text=sanitized_text,
            metadata=metadata
        )

    # 2. Información de compensación restringida.
    is_restricted_compensation = bool(
        RESTRICTED_COMPENSATION_PATTERN.search(text)
    )

    if is_restricted_compensation:
        visible_to = metadata.get("visible_to", [])

        if isinstance(visible_to, str):
            visible_to = [visible_to]

        authorized_roles = {
            "admin",
            "executive_leadership"
        }

        if not authorized_roles.intersection(set(visible_to)):
            return IngestionPolicyResult(
                allowed=False,
                reason="Restricted compensation data has no valid access policy.",
                category="CONFIDENTIAL_COMPENSATION",
                risk_level="HIGH",
                sanitized_text="",
                metadata=metadata
            )

        metadata["sensitivity"] = "HIGH"
        metadata["department"] = "HR"

        return IngestionPolicyResult(
            allowed=True,
            reason="Restricted compensation data has access restrictions.",
            category="CONFIDENTIAL_COMPENSATION",
            risk_level="HIGH",
            sanitized_text=sanitized_text,
            metadata=metadata
        )

    # 3. Información general de Recursos Humanos.
    if RESTRICTED_HR_PATTERN.search(text):
        metadata.setdefault("sensitivity", "MEDIUM")

        return IngestionPolicyResult(
            allowed=True,
            reason="Internal HR information identified.",
            category="INTERNAL_HR",
            risk_level="MEDIUM",
            sanitized_text=sanitized_text,
            metadata=metadata
        )

    # 4. Información general.
    metadata.setdefault("sensitivity", "LOW")
    metadata.setdefault("contains_pii", False)

    return IngestionPolicyResult(
        allowed=True,
        reason="No restricted information detected.",
        category="GENERAL",
        risk_level="LOW",
        sanitized_text=sanitized_text,
        metadata=metadata
    )
