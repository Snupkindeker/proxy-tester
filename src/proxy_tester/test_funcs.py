import requests


def _check(proxy: str, url: str, expected_status: int, timeout: float = 5) -> bool:
    proxy = proxy.strip()
    try:
        r = requests.get(url, proxies={"http": proxy, "https": proxy}, timeout=timeout)
        return r.status_code == expected_status
    except Exception:
        return False


def test_cloudflare(proxy: str) -> bool:
    return _check(proxy, "https://www.cloudflare.com/cdn-cgi/trace", 200)


def test_google(proxy: str) -> bool:
    return _check(proxy, "https://www.google.com/generate_204", 204)