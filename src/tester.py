import json
from io import TextIOBase
from src.utils import is_valid_proxy


class ProxyTester:
    def __init__(self, timeout: int = 30, threads: int = 500):
        self.timeout = timeout
        self.threads = threads

    def test_proxy(self, proxy: str, func) -> bool:
        if not is_valid_proxy(proxy): raise ValueError
        return func(proxy)

    def test_list(self, data: list[str], func) -> dict[str, list[str]]:
        if not isinstance(data, list): raise TypeError
        result: dict[str, list[str]] = {"passed": [], "failed": []}
        for proxy in data:
            if not is_valid_proxy(proxy): raise ValueError
            if self.test_proxy(proxy, func):
                result["passed"].append(proxy)
            else:
                result["failed"].append(proxy)

        return result

    def test_json(self, file: str | TextIOBase, func) -> dict[str, list[str]]:
        if isinstance(file, str):
            with open(file) as json_file:
                data = json.load(json_file)
        elif isinstance(file, TextIOBase):
            data = json.load(file)
        else:
            raise TypeError

        return self.test_list(data, func)