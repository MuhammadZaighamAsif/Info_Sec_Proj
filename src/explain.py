"""Rule-based warning signs. These do not explain the model's internal decision."""

# Limits were checked on validation data: each rule fires more often on phishing
# URLs than on legitimate ones. See reports/v2_warning_rules.txt.
RULES = [
    ("is_ip", lambda v: v == 1, "Uses a numeric IP address instead of a website name."),
    ("has_punycode", lambda v: v == 1, "Uses encoded international characters, which can imitate other names."),
    ("has_at", lambda v: v == 1, "Contains '@', which can hide where a link really goes."),
    ("num_subdomains", lambda v: v >= 3, "Has many subdomains."),
    ("host_length", lambda v: v > 40, "The website name is unusually long."),
    ("host_hyphens", lambda v: v >= 2, "The website name has several hyphens."),
    ("host_digit_ratio", lambda v: v > 0.2, "The website name contains many digits."),
    ("num_keywords", lambda v: v >= 1, "Contains words often used to request sign-in or account details."),
    ("uses_https", lambda v: v == 0, "Does not use HTTPS."),
]


def warning_signs(features):
    return [message for name, check, message in RULES if check(features[name])]
