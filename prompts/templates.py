"""Deterministic guardrail response templates (single source of truth)."""

ACK_OUT_OF_SCOPE_TEMPLATE = (
    "That one's outside what I can help with — I'm here for the NSBM Faculty of Computing. "
    "Happy to help with programmes, entry requirements, modules, or how to get in touch with the faculty."
)

UNSAFE_INPUT_TEMPLATE = (
    "I can't assist with that request. I'm here to help with questions about the "
    "NSBM Faculty of Computing, such as programmes, entry requirements, facilities, and contacts."
)

NO_EVIDENCE_TEMPLATE = (
    "I don't have verified information on that specific detail in my current knowledge base. "
    "Please reach out to the NSBM Faculty of Computing admissions and student support desk at "
    "computing@nsbm.ac.lk or +94 11 544 5000 for accurate assistance."
)

DEGRADED_TEMPLATE = (
    "I'm experiencing a temporary service hiccup right now and can't generate a full answer. "
    "For immediate help with NSBM Faculty of Computing programmes or admissions, please contact "
    "computing@nsbm.ac.lk or +94 11 544 5000."
)

CLARIFY_TEMPLATE = (
    "Could you share a bit more detail about what you'd like to know? "
    "I can help with NSBM Faculty of Computing programmes, entry requirements, modules, "
    "facilities, events, and contact information."
)

CLARIFY_AUDIO_TEMPLATE = (
    "I couldn't catch that clearly — could you please try speaking again or type your question "
    "about the NSBM Faculty of Computing?"
)

POSITIVE_REDIRECT_TEMPLATE = (
    "I'm here to share helpful, verified information about the NSBM Faculty of Computing. "
    "Feel free to ask about our computing degrees, entry requirements, labs, or how to contact us!"
)
