import aiohttp
from aiohttp import ClientSession, BasicAuth


def is_valid_ipv4(inp: str) -> bool:
    inp = inp.strip()
    if inp.count(".") != 3: return False
    if not inp.replace(".", "").isdigit(): return False
    for d in inp.split("."):
        if not (0 <= int(d) <= 255): return False

    return True

def is_valid_ipv6(inp: str) -> bool:
    inp = inp.strip()
    if not inp: return False
    if inp.count("::") > 1: return False
    if ":::" in inp: return False
    if inp.startswith(":") and not inp.startswith("::"): return False
    if inp.endswith(":") and not inp.endswith("::"): return False

    if "::" in inp:
        left, right = inp.split("::")
        parts = (left.split(":") if left else []) + (right.split(":") if right else [])
        compressed = True
    else:
        parts = inp.split(":")
        compressed = False

    ipv4_groups = 0
    if parts and "." in parts[-1]:
        if "" in parts[-1].split("."): return False
        if not is_valid_ipv4(parts[-1]): return False
        ipv4_groups = 2
        parts = parts[:-1]

    for p in parts:
        if not p or len(p) > 4: return False
        for c in p:
            if c not in "0123456789abcdefABCDEF": return False

    total = len(parts) + ipv4_groups
    if compressed:
        if total > 7: return False
    else:
        if total != 8: return False

    return True

def is_valid_ip(inp: str) -> bool:
    inp = inp.strip()
    return is_valid_ipv4(inp) or is_valid_ipv6(inp)

def is_valid_port(inp: str) -> bool:
    inp = inp.strip()
    if not inp.isdigit(): return False
    if not (0 <= int(inp) <= 65535): return False

    return True

def is_valid_ip_port(inp: str) -> bool:
    inp = inp.strip()
    if ":" not in inp: return False
    ip, port = inp.split(":")
    if not is_valid_ip(ip) or not is_valid_port(port): return False

    return True

def is_valid_protocol(inp: str) -> bool:
    inp = inp.strip()
    return inp in ("http://", "https://", "socks5://")

def is_valid_proxy(inp: str) -> bool:
    inp = inp.strip()
    if inp[-1] == "/": inp = inp[:-1]
    if "//" not in inp: return False
    protocol, ip_port = inp[:inp.find("//") + 2], inp[inp.find("//") + 2:]
    if not is_valid_ip_port(ip_port): return False

    return True

def is_valid_test_result(result: dict[str, list[str]]) -> bool:
    if not isinstance(result, dict): return False
    if None in (result.get("passed"), result.get("failed")): return False
    if not isinstance(result.get("passed"), list) or not isinstance(result.get("failed"), list): return False
    for i in result.get("passed"):
        if not is_valid_proxy(i): return False
    for i in result.get("failed"):
        if not is_valid_proxy(i): return False
    return True

def format_result(result: dict[str, list[str]]) -> str:
    if not is_valid_test_result(result): raise ValueError("Invalid test result")

    passed: str = "\n".join(result["passed"])
    failed: str = "\n".join(result["failed"])

    return f"""---------- PROXY TEST RESULTS ----------
---------- ✅ PASSED ----------
{passed}
---------- ❌ FAILED ----------
{failed}"""

def get_client_sessions(result: dict[str, list[str]]) -> list[ClientSession]:
    if not is_valid_test_result(result): raise ValueError("Invalid test result")

    sessions: list[ClientSession] = []
    for proxy in result.get("passed"):
        session = ClientSession(proxy=proxy)
        sessions.append(session)

    return sessions