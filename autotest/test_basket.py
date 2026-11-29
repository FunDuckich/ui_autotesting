from decimal import Decimal

import allure

from core.diagnostics import step
from ui.shop import BasketHeader, CatalogPage, ProductPage


@allure.title("CART-01 · Подбор линолеума и проверка корзины")
@allure.label("case_id", "CART-01")
def test_linoleum_basket(page, settings):
    data = settings.data
    quantity = int(data["quantity"])
    assert quantity >= 2, "Для проверки пересчёта укажите количество от двух"
    allure.dynamic.parameter("Товар", data["product_name"])
    allure.dynamic.parameter("Количество, м²", quantity)
    basket = BasketHeader(page, settings.timeout)

    with step("Найти заданный вариант в каталоге и открыть карточку"):
        CatalogPage(page, settings.timeout).open_product(
            data["catalog_path"], data["product_path"], data["product_name"]
        )
        basket.expect_empty()

    product = ProductPage(page, settings.timeout)
    with step("Сверить название, ширину и цену за квадратный и погонный метр"):
        price = product.check_variant_and_price(data["product_name"], Decimal(data["width"]))

    with step("Изменить количество, добавить товар и проверить общую сумму корзины"):
        product.add(quantity)
        basket.expect_amount(price * quantity)
