from playwright.sync_api import expect


class BaseElement:
    def __init__(self, locator, timeout):
        self.locator = locator
        self.timeout = timeout

    def click(self):
        self.locator.click()

    def fill(self, value):
        self.locator.fill(value)

    def text(self):
        return self.locator.inner_text().strip()

    def expect_text(self, value):
        expect(self.locator).to_have_text(value, timeout=self.timeout)
