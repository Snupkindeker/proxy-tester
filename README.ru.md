[English](README.md) | [Русский](README.ru.md)

# proxy-tester

Быстрый многопоточный тестер прокси для HTTP, HTTPS и SOCKS5.

## Возможности

- 🔥 Проверка сотен прокси одновременно (по умолчанию: 500 потоков)
- 🧪 Подключаемые функции проверки — Cloudflare, Google или свой endpoint
- 📋 Входные данные: обычный Python-список или JSON-файл
- ✅ Встроенная валидация формата прокси (протокол + IPv4/IPv6 + порт)
- 🧩 Простой API — один класс, минимум кода
- 📦 Минимум зависимостей

## Требования

- Python 3.10+
- `requests` (с поддержкой SOCKS через `requests[socks]`)
- `aiohttp` и `aiohttp-socks` (используются вспомогательными утилитами)

## Установка

```bash
git clone https://github.com/Snupkindeker/proxy-tester.git
cd proxy-tester

pip install -r requirements.txt
```

Или как редактируемый пакет:

```bash
pip install -e .
```

## Быстрый старт

Создайте файл `proxies.json` в корне проекта — JSON-массив строк с прокси:

```json
[
  "http://1.2.3.4:8080",
  "socks5://5.6.7.8:1080",
  "http://[2001:db8::1]:3128"
]
```

Запустите тестер из корня проекта:

```bash
python -m src.tester
```

По умолчанию прокси проверяются по `https://www.cloudflare.com/cdn-cgi/trace` через `test_cloudflare`. Чтобы использовать другую функцию проверки, отредактируйте блок `__main__` в `src/tester.py` (например, `test_google`).

После `pip install -e .` та же команда работает из любого каталога.

## Использование как библиотеки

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

### Загрузка прокси из JSON-файла

```python
result = tester.test_json("proxies.json", test_cloudflare)
```

### Проверка через Google

```python
from src.test_funcs import test_google

result = tester.test_json("proxies.json", test_google)
```

## Своя функция проверки

Функция проверки — это любой callable, принимающий строку с прокси и возвращающий `bool`:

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

Передайте её в любой метод `ProxyTester`:

```python
result = tester.test_list(proxies, test_custom)
```

## Структура проекта

```
proxy-tester/
├── src/
│   ├── tester.py       # Класс ProxyTester + точка входа
│   ├── utils.py        # Валидация и вспомогательные функции
│   └── test_funcs.py   # Готовые функции проверки прокси
├── requirements.txt
├── pyproject.toml
├── README.md
├── README.ru.md
└── LICENSE
```

## Справочник API

### `ProxyTester(threads: int = 500)`

Запускает проверки прокси параллельно через `ThreadPoolExecutor`.

| Метод | Описание |
|---|---|
| `test_proxy(proxy, func)` | Проверить один прокси. Возвращает `bool` |
| `test_list(data, func)` | Проверить список прокси. Возвращает `{"passed": [...], "failed": [...]}` |
| `test_json(file, func)` | Загрузить прокси из JSON-пути или файлового объекта и проверить |

### Формат прокси

Прокси задаются строками вида:

```
<protocol>://<ip>:<port>
```

- `<protocol>` — один из `http://`, `https://`, `socks5://`
- `<ip>` — корректный IPv4 или IPv6
- `<port>` — целое число из диапазона `0..65535`

Завершающие слэши игнорируются.

### Вспомогательные функции (`src/utils.py`)

- `is_valid_test_result(result)` — валидировать словарь результата
- `format_result(result)` — красиво отформатировать результат в строку
- `get_client_sessions(result)` — создать `aiohttp.ClientSession` для каждого прошедшего прокси (для async-сценариев)

## Лицензия

MIT — см. [LICENSE](LICENSE).

## Автор

**Snupkindeker** — 2026-2027
