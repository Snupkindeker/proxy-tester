import json
import logging
from concurrent.futures import ThreadPoolExecutor
from io import TextIOBase
from src.utils import is_valid_proxy
from src.test_funcs import test_cloudflare

logger = logging.getLogger(__name__)


class ProxyTester:
    def __init__(self, threads: int = 500):
        self.threads = threads

    def test_proxy(self, proxy: str, func) -> bool:
        if not is_valid_proxy(proxy): raise ValueError
        try:
            ok = bool(func(proxy))
        except Exception as e:
            logger.debug(f"{proxy} failed: {e}")
            return False
        logger.debug(f"{proxy} {'passed' if ok else 'failed'}")
        return ok

    def test_list(self, data: list[str], func) -> dict[str, list[str]]:
        if not isinstance(data, list): raise TypeError
        for proxy in data:
            if not is_valid_proxy(proxy): raise ValueError
        result: dict[str, list[str]] = {"passed": [], "failed": []}
        logger.info(f"testing {len(data)} proxies with {self.threads} threads")
        with ThreadPoolExecutor(max_workers=self.threads) as executor:
            for proxy, ok in zip(data, executor.map(lambda p: self.test_proxy(p, func), data)):
                result["passed" if ok else "failed"].append(proxy)
        logger.info(f"passed: {len(result['passed'])}, failed: {len(result['failed'])}")
        return result

    def test_json(self, file: str | TextIOBase, func) -> dict[str, list[str]]:
        if isinstance(file, str):
            with open(file) as json_file:
                data = json.load(json_file)
        elif isinstance(file, TextIOBase):
            data = json.load(file)
        else:
            raise TypeError
        logger.info(f"loaded {len(data)} proxies from json")
        return self.test_list(data, func)


if __name__ == "__main__":
    tester = ProxyTester(threads=500)
    result = tester.test_json("proxies.json", test_cloudflare)
    print(result)