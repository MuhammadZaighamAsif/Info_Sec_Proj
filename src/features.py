import ipaddress
from urllib.parse import urlsplit

import tldextract

MAX_LENGTH = 2048
KEYWORDS = ("login", "signin", "verify", "secure", "account",
            "update", "confirm", "password", "banking", "wallet")

# suffix_list_urls=() uses the bundled suffix list, so nothing is downloaded.
_extract = tldextract.TLDExtract(suffix_list_urls=(), include_psl_private_domains=True)


def parse_url(url):
    """Return (clean_url, parts, host), or raise ValueError with a readable message."""
    if not isinstance(url, str) or not url.strip():
        raise ValueError("Please enter a URL.")
    url = url.strip()
    if len(url) > MAX_LENGTH:
        raise ValueError("The URL is too long.")
    if any(c.isspace() or not c.isprintable() for c in url):
        raise ValueError("The URL contains spaces or hidden characters.")
    try:
        parts = urlsplit(url)
        host = (parts.hostname or "").rstrip(".")
        parts.port  # raises ValueError for an invalid port
    except ValueError:
        raise ValueError("This URL is not valid.") from None
    if parts.scheme not in ("http", "https"):
        raise ValueError("Enter a full link starting with http:// or https://")
    if not host:
        raise ValueError("The URL has no website name.")
    return url, parts, host


def is_ip(host):
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return host.isdigit()  # an IP written as one number


def registered_domain(host):
    """Main domain, used to keep related URLs in the same data split."""
    if is_ip(host):
        return host
    found = _extract(host)
    if found.domain and found.suffix:
        return f"{found.domain}.{found.suffix}"
    return host


def extract_features(url):
    url, parts, host = parse_url(url)
    ip = is_ip(host)
    bare_host = host.removeprefix("www.")

    # Rebuild the URL without "www." and without a lone trailing "/".
    netloc = parts.netloc.lower()
    userinfo, at, hostport = netloc.rpartition("@")
    netloc = userinfo + at + hostport.removeprefix("www.")
    path = "" if parts.path == "/" else parts.path
    text = netloc + path
    if parts.query:
        text += "?" + parts.query
    if parts.fragment:
        text += "#" + parts.fragment

    subdomain = "" if ip else _extract(bare_host).subdomain
    digits = sum(c.isdigit() for c in text)
    lowered = text.lower()

    return {
        "url_length": len(text),
        "host_length": len(bare_host),
        "path_length": len(path),
        "query_length": len(parts.query),
        "num_subdomains": len(subdomain.split(".")) if subdomain else 0,
        "is_ip": int(ip),
        "uses_https": int(parts.scheme == "https"),
        "num_dots": text.count("."),
        "num_hyphens": text.count("-"),
        "num_digits": digits,
        "digit_ratio": digits / len(text),
        "has_at": int("@" in url),
        "num_percent": url.count("%"),
        "num_params": len([p for p in parts.query.split("&") if p]),
        "has_punycode": int(any(label.startswith("xn--") for label in host.split("."))),
        "num_keywords": sum(word in lowered for word in KEYWORDS),
        # Hostname-only features, used by the --host-only experiment.
        "host_dots": bare_host.count("."),
        "host_hyphens": bare_host.count("-"),
        "host_digits": sum(c.isdigit() for c in bare_host),
        "host_digit_ratio": sum(c.isdigit() for c in bare_host) / max(len(bare_host), 1),
        "host_keywords": sum(word in bare_host for word in KEYWORDS),
    }


# Features that depend only on the hostname, so paths and queries cannot affect them.
HOST_ONLY = ("host_length", "num_subdomains", "is_ip", "has_punycode", "host_dots",
             "host_hyphens", "host_digits", "host_digit_ratio", "host_keywords")
