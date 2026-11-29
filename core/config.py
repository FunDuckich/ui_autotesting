import json
import os
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit


@dataclass(frozen=True)
class Settings:
    base_url: str
    browser: str
    timeout: int
    headless: bool
    data: dict

    @classmethod
    def load(cls):
        base_url = os.getenv("COLORLON_URL", "https://colorlon-vtd.ru").rstrip("/")
        address = urlsplit(base_url)
        if address.scheme not in {"http", "https"} or address.netloc != address.hostname or address.path or address.query or address.fragment:
            raise ValueError("COLORLON_URL должен содержать только схему и имя сайта")
        browser = os.getenv("COLORLON_BROWSER", "chromium")
        if browser not in {"chromium", "firefox", "webkit"}:
            raise ValueError("COLORLON_BROWSER: chromium, firefox или webkit")
        timeout = int(os.getenv("COLORLON_TIMEOUT_MS", "25000"))
        if timeout <= 0:
            raise ValueError("COLORLON_TIMEOUT_MS должен быть больше нуля")
        default_data = Path(__file__).resolve().parents[1] / "testdata.json"
        data_path = Path(os.getenv("COLORLON_TEST_DATA", str(default_data)))
        data = json.loads(data_path.read_text(encoding="utf-8-sig"))
        for key in ("catalog_path", "product_path"):
            if not data[key].startswith("/catalog/") or not data[key].endswith("/"):
                raise ValueError(f"{key} должен быть путём внутри /catalog/")
        return cls(base_url, browser, timeout, os.getenv("COLORLON_HEADED") != "1", data)
