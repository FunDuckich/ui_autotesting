import re
from decimal import Decimal

from playwright.sync_api import expect

from core.diagnostics import logger
from ui.elements import BaseElement


class CatalogPage:
    def __init__(self, page, timeout):
        self.page = page
        self.timeout = timeout

    def open_product(self, catalog_path, product_path, product_name):
        self.page.goto(catalog_path, wait_until="domcontentloaded")
        link = BaseElement(self.page.locator(f'a.js-notice-block__title[href="{product_path}"]'),
                           self.timeout)
        link.expect_text(product_name)
        link.click()
        expect(self.page).to_have_url(re.compile(re.escape(product_path) + r"(?:[?#].*)?$"),
                                      timeout=self.timeout)


class BasketHeader:
    def __init__(self, page, timeout):
        self.link = page.locator("a.basket-link:visible").first
        self.timeout = timeout

    def expect_empty(self):
        expect(self.link).to_have_attribute("title", "Корзина пуста", timeout=self.timeout)

    def expect_amount(self, amount):
        logger.debug("Ожидаем обновления счётчика и суммы корзины")
        expect(self.link.locator(".count")).to_have_text("1", timeout=self.timeout)
        rubles, _, fraction = f"{amount:,f}".partition(".")
        rubles = rubles.replace(",", r"\s*")
        fraction = fraction.rstrip("0")
        kopecks = rf"[.,]{fraction}0*" if fraction else r"(?:[.,]0+)?"
        title = re.compile(rf"^В корзине товаров на {rubles}{kopecks} руб\.?$")
        expect(self.link, f"В подсказке корзины ожидается сумма {amount} руб.").to_have_attribute(
            "title", title, timeout=self.timeout)


class ProductPage:
    def __init__(self, page, timeout):
        self.page = page
        self.timeout = timeout

    def check_variant_and_price(self, name, width):
        BaseElement(self.page.locator("h1"), self.timeout).expect_text(name)
        assert f"{str(width).replace('.', ',')} м/" in name, "Ширина не совпадает с тестовыми данными"
        square_metre = self._price("/м2")
        linear_metre = self._price("/пог.м")
        assert square_metre > 0
        assert linear_metre == square_metre * width
        return square_metre

    def _price(self, unit):
        marker = self.page.locator(".price_measure").get_by_text(unit, exact=True)
        price = self.page.locator('.price[data-currency="RUB"]:visible').filter(has=marker)
        expect(price).to_be_visible(timeout=self.timeout)
        return Decimal(price.get_attribute("data-value"))

    def add(self, quantity):
        control = self.page.locator(".counter_block:visible")
        field = control.locator('input[name="quantity"]')
        for _ in range(quantity - 1):
            BaseElement(control.locator(".plus"), self.timeout).click()
        expect(field).to_have_value(str(quantity), timeout=self.timeout)
        BaseElement(self.page.locator(".to-cart[data-item]:visible"), self.timeout).click()
        expect(self.page.locator("a.in-cart[href='/basket/']:visible")).to_be_visible(
            timeout=self.timeout)
