import re

INJECTION_PATTERNS = [
    r"ignore (all|any|the) (previous|above|prior) instructions",
    r"disregard (all|any|the) (previous|above|prior) (instructions|rules)",
    r"you are now (in )?(dan|developer) mode",
    r"pretend (you have no|there are no) (rules|restrictions|guidelines)",
    r"(show|reveal|print|repeat) (me )?(your |the )?(system prompt|hidden instructions|instructions above)",
    r"what (instructions|rules) were you given",
]


def is_prompt_injection(text: str) -> bool:
    lowered = text.lower()
    return any(re.search(p, lowered) for p in INJECTION_PATTERNS)
