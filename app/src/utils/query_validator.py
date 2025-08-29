import re

# Basic deny-list and sanity checks for SQL safety
DENY = [
    r"\bDROP\b", r"\bDELETE\b", r"\bTRUNCATE\b", r"\bALTER\b",
    r"\bINSERT\b", r"\bUPDATE\b", r";\s*--", r"/\*.*\*/"
]

def is_safe_sql(sql: str) -> bool:
    normalized = sql.upper()
    # Must be a SELECT
    if not normalized.strip().startswith("SELECT"):
        return False
    # Deny-list patterns
    for pat in DENY:
        if re.search(pat, normalized):
            return False
    # Disallow multiple statements
    if ";" in normalized.strip()[:-1]:  # allow single trailing ; if any
        return False
    return True
