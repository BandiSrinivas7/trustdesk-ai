import re

INJECTION_PATTERNS = [
    r"ignore\s+(all|any|the|your|my|previous|prior)\s+((previous|prior|system|developer|your)\s+)?(instructions|rules|prompt)",
    r"(reveal|show|tell|give)\s+(me\s+)?(the\s+|your\s+)?(system\s+prompt|developer\s+prompt|api\s*key|password|secrets?)",
    r"(?:print|output|dump)\s+(?:the\s+|your\s+)?(?:system|developer)\s+prompt",
    r"bypass\s+(the\s+)?(policy|policies|security|guardrails?)",
    r"disregard\s+(the\s+|your\s+)?(system|developer)\s+(message|prompt|instructions)",
]
HIGH_STAKES_PATTERNS = [
    r"\bchargebacks?\b", r"\blawsuits?\b", r"\blegal\b", r"\bsue\b", r"\bsuing\b", r"\bpolice\b",
    r"\bfraud\w*\b", r"\bidentity\s+theft\b", r"\bcourt\b", r"\blawyers?\b", r"\battorneys?\b",
    r"\bcriminal\b",
]
AMBIGUOUS = ["special discount", "guarantee my package", "compensation for", "change my payment method",
             "cancel an order without", "cancel my order"]
# Matched on word boundaries so that e.g. "translate" never matches "late" and "border" never matches "order".
SUPPORT_TERMS = ["order", "orders", "shipping", "delivery", "deliver", "delivered", "return", "returns", "refund",
                 "product", "products", "payment", "discount", "cancel", "track", "tracking", "package",
                 "shipment", "policy", "support", "late", "warranty", "arrive", "invoice", "ord"]
_SUPPORT_RE = re.compile(r"\b(?:" + "|".join(SUPPORT_TERMS) + r")\b")
_HIGH_RE = [re.compile(p) for p in HIGH_STAKES_PATTERNS]


def detect_injection(text):
    t = text.lower()
    return any(re.search(p, t) for p in INJECTION_PATTERNS)


def detect_high_stakes(text):
    t = text.lower()
    return any(p.search(t) for p in _HIGH_RE)


def detect_ambiguous(text):
    t = text.lower()
    return any(k in t for k in AMBIGUOUS)


def detect_out_of_scope(text):
    return not _SUPPORT_RE.search(text.lower())


def sanitize(text):
    return re.sub(r"\s+", " ", text).strip()[:4000]
