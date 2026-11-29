import allure
import pytest

from core.diagnostics import step
from ui.auth import AuthPage


@pytest.mark.parametrize("case_id, field, value, message", [
    ("AUTH-02", "USER_PHONE_NUMBER", "", "Заполните это поле"),
    ("AUTH-04", "USER_PHONE_NUMBER", "1", "Неверный формат"),
], ids=["AUTH-02-blank-phone", "AUTH-04-phone-format"])
def test_phone_validation(page, settings, case_id, field, value, message):
    title = "Пустой телефон" if case_id == "AUTH-02" else "Неполный номер телефона"
    allure.dynamic.title(f"{case_id} · {title}")
    allure.dynamic.label("case_id", case_id)
    auth = AuthPage(page, settings.timeout)
    with step("Открыть форму входа по телефону"):
        auth.open()
    with step("Проверить локальный отказ без запроса кода"):
        auth.validate(field, value, message)


@allure.title("AUTH-03 · Пустой пароль на вкладке e-mail")
@allure.label("case_id", "AUTH-03")
def test_blank_password(page, settings):
    auth = AuthPage(page, settings.timeout)
    with step("Открыть вкладку e-mail и указать учебный логин"):
        auth.open()
        auth.select_email()
        auth.field("USER_LOGIN").fill("student@example.invalid")
    with step("Проверить обязательность пароля без отправки формы"):
        auth.validate("USER_PASSWORD", "", "Заполните это поле")
