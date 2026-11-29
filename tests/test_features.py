import pytest

from src.features import HOST_ONLY, extract_features


def test_basic_features():
    f = extract_features("https://a.b.example.com/login?x=1&y=2")
    assert f["num_subdomains"] == 2
    assert f["uses_https"] == 1
    assert f["num_params"] == 2
    assert f["num_keywords"] == 1


def test_www_and_trailing_slash_are_ignored():
    assert extract_features("https://www.example.com/") == extract_features("https://example.com")


def test_ip_and_punycode():
    assert extract_features("http://192.0.2.1/a")["is_ip"] == 1
    assert extract_features("http://[2001:db8::1]/")["is_ip"] == 1
    assert extract_features("http://xn--example-test.com")["has_punycode"] == 1


@pytest.mark.parametrize("bad", [
    None, 123, "", "   ", "example.com", "ftp://example.com", "javascript:alert(1)",
    "http://", "http://[broken", "http://example.com:99999",
    "http://exa mple.com", "http://example.com/" + "a" * 3000,
])
def test_invalid_input_is_rejected(bad):
    with pytest.raises(ValueError):
        extract_features(bad)


def test_host_only_features_ignore_path_query_and_scheme():
    plain = extract_features("https://www.example.com")
    long = extract_features("http://example.com/login/page-2?id=12345")
    assert all(plain[name] == long[name] for name in HOST_ONLY)
