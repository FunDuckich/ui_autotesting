from urllib.parse import urlsplit

from playwright.sync_api import expect

from core.diagnostics import logger
from ui.elements import BaseElement


class AuthPage:
    def __init__(self, page, timeout):
        self.page = page
        self.timeout = timeout
        self.form = page.locator("#auth-page-form")

    def open(self):
        self.page.goto("/auth/", wait_until="domcontentloaded")
        expect(self.form).to_be_visible(timeout=self.timeout)
        self.page.wait_for_function('() => !!window.jQuery?.data(document.querySelector("#auth-page-form"), "validator")')

    def field(self, name):
        return BaseElement(self.form.locator(f'input[name="{name}"]:visible'), self.timeout)

    def select_email(self):
        self.form.locator('a[href="#auth_by_login"]').click()

    def validate(self, field_name, value, message):
        submitted = []

        def block(route):
            request = route.request
            address = urlsplit(request.url)
            analytics_ping = (
                request.resource_type == "ping"
                and address.hostname == "mc.yandex.ru"
                and address.path.startswith("/watch/")
            )
            if not analytics_ping and (request.method != "GET" or address.path.rstrip("/") == "/auth"):
                submitted.append(request.method)
            route.abort()

        field_id = self.field(field_name).locator.get_attribute("id")
        self.page.context.route("**/*", block)
        self.page.context.route_web_socket("**/*", lambda socket: socket.close())
        self.field(field_name).fill(value)
        logger.debug("Ожидаем сообщение локальной валидации")
        self.form.locator('button[type="submit"]:visible').click()
        error = self.form.locator(f'label.error[for="{field_id}"]:visible')
        BaseElement(error, self.timeout).expect_text(message)
        expect(self.form).to_be_visible(timeout=self.timeout)
        self.page.wait_for_function('() => !!window.jQuery?.data(document.querySelector("#auth-page-form"), "validator")')
        assert urlsplit(self.page.url).path.rstrip("/") == "/auth"
        assert not submitted, "Форма попыталась отправить запрос вместо локального отказа"
