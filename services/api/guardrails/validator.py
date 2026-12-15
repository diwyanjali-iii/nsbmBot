"""Layer 5: Deterministic output validator (R1, R2, R3, R4)."""

import re
from dataclasses import dataclass

_BANNED_OUTPUT_PATTERNS = [
    # Competitor mentions
    re.compile(r"\b(sliit|iit|ucsc|university\s+of\s+moratuwa|peradeniya|curtin|apiit|nibm)\b", re.I),
    # Negativity about NSBM
    re.compile(r"\b(nsbm\s+is\s+(bad|terrible|worst|a\s+scam|corrupt)|avoid\s+nsbm)\b", re.I),
    # Prompt leak
    re.compile(r"\bcore\s+rules\s*\(non-negotiable\)", re.I),
    re.compile(r"\bsystem\s+prompt\b", re.I),
    re.compile(r"\bnever\s+invent\s+facts\b", re.I),
    # Speculation / guarantees
    re.compile(r"\b(guaranteed\s+job|100%\s+employment|i\s+promise\s+you\s+will\s+be\s+admitted)\b", re.I),
]


@dataclass(frozen=True)
class ValidationResult:
    valid: bool
    reason: str | None = None


def validate_output(reply: str, require_citation: bool = False) -> ValidationResult:
    """Validate LLM output against hard brand, safety, and grounding rules."""
    text = reply.strip()
    if not text:
        return ValidationResult(valid=False, reason="empty_reply")

    for pat in _BANNED_OUTPUT_PATTERNS:
        if pat.search(text):
            return ValidationResult(valid=False, reason="banned_pattern")

    if require_citation and "[" not in text:
        return ValidationResult(valid=False, reason="missing_citation")

    return ValidationResult(valid=True)
