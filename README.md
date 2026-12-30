[English](README.md) | [Русский](README.ru.md)

# proxy-tester

Fast multithreaded proxy tester for HTTP, HTTPS, and SOCKS5 proxies.

## Features

- 🔥 Test hundreds of proxies concurrently (default: 500 worker threads)
- 🧪 Pluggable check functions — validate proxies against Cloudflare, Google, or your own endpoint
- 📋 Accepts plain Python lists or JSON files as input
- ✅ Built-in proxy format validation (protocol + IPv4/IPv6 + port)
- 🧩 Simple API — one class, drop-in usage
- 📦 Minimal dependencies

## Requirements

- Python 3.10+
- `requests` (with SOCKS support via `requests[socks]`)
- `aiohttp` and `aiohttp-socks` (used by helper utilities)

## Installation

```bash
git clone https://github.com/Snupkindeker/proxy-tester.git
cd proxy-tester

pip install -r requirements.txt
```

Or install as an editable package:

```bash
pip install -e .
```

## Quick start

Create a `proxies.json` file in the project root — a JSON array of proxy strings:

```json
[
  "http://1.2.3.4:8080",
  "socks5://5.6.7.8:1080",
  "http://[2001:db8::1]:3128"
]
```

Run the tester from the project root:

```bash
python -m src.tester
```

By default it checks each proxy against `https://www.cloudflare.com/cdn-cgi/trace` using `test_cloudflare`. To use a different check function, edit the `__main__` block in `src/tester.py` (e.g. use `test_google`).

After `pip install -e .`, the same command works from any directory.

## Usage as a library

```python
from src.tester import ProxyTester
from src.test_funcs import test_cloudflare

proxies = [
    "http://1.2.3.4:8080",
    "socks5://5.6.7.8:1080",
]

tester = ProxyTester(threads=500)
result = tester.test_list(proxies, test_cloudflare)

print("PASSED:")
print("\n".join(result["passed"]))
print("FAILED:")
print("\n".join(result["failed"]))
```

### Loading proxies from a JSON file

```python
result = tester.test_json("proxies.json", test_cloudflare)
```

### Using the Google check

```python
from src.test_funcs import test_google

result = tester.test_json("proxies.json", test_google)
```

## Writing your own check function

A check function is any callable that accepts a proxy string and returns a boolean:

```python
import requests

def test_custom(proxy: str) -> bool:
    try:
        r = requests.get(
            "https://example.com/",
            proxies={"http": proxy, "https": proxy},
            timeout=5,
        )
        return r.status_code == 200
    except Exception:
        return False
```

Pass it to any `ProxyTester` method:

```python
result = tester.test_list(proxies, test_custom)
```

## Project structure

```
proxy-tester/
├── src/
│   ├── tester.py       # ProxyTester class + entry point
│   ├── utils.py        # Validation and result helpers
│   └── test_funcs.py   # Predefined proxy check functions
├── requirements.txt
├── pyproject.toml
├── README.md
├── README.ru.md
└── LICENSE
```

## API reference

### `ProxyTester(threads: int = 500)`

Runs proxy checks concurrently in a `ThreadPoolExecutor`.

| Method | Description |
|---|---|
| `test_proxy(proxy, func)` | Test a single proxy. Returns `bool` |
| `test_list(data, func)` | Test a list of proxies. Returns `{"passed": [...], "failed": [...]}` |
| `test_json(file, func)` | Load proxies from a JSON path or file object and test them |

### Proxy format

Proxies must be strings of the form:

```
<protocol>://<ip>:<port>
```

- `<protocol>` — one of `http://`, `https://`, `socks5://`
- `<ip>` — valid IPv4 or IPv6 address
- `<port>` — integer in `0..65535`

Trailing slashes are ignored.

### Result helpers (`src/utils.py`)

- `is_valid_test_result(result)` — validate a result dict
- `format_result(result)` — pretty-print a result as a string
- `get_client_sessions(result)` — create `aiohttp.ClientSession` objects for every passed proxy (for async workflows)

## License

MIT — see [LICENSE](LICENSE).

## Author

**Snupkindeker** — 2026-2027
