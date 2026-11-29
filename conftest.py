import logging
import os

import allure
import pytest
from playwright.sync_api import sync_playwright

from core.config import Settings
from core.diagnostics import attach_failure, logger


@pytest.fixture(scope="session")
def settings():
    return Settings.load()


@pytest.fixture(scope="session")
def browser(settings, pytestconfig):
    level = os.getenv("COLORLON_LOG_LEVEL", "INFO").upper()
    if level not in {"DEBUG", "INFO", "WARN", "WARNING", "ERROR"}:
        raise ValueError("COLORLON_LOG_LEVEL: DEBUG, INFO, WARN или ERROR")
    logger.setLevel(level)
    pytestconfig.pluginmanager.get_plugin("logging-plugin").log_cli_handler.setLevel(level)
    logger.debug("Браузер %s, тайм-аут %s мс", settings.browser, settings.timeout)
    with sync_playwright() as playwright:
        with getattr(playwright, settings.browser).launch(headless=settings.headless) as instance:
            yield instance


@pytest.fixture
def page(browser, settings):
    with browser.new_context(base_url=settings.base_url,
                             service_workers="block",
                             viewport={"width": 1360, "height": 900}) as context:
        context.set_default_timeout(settings.timeout)
        context.set_default_navigation_timeout(settings.timeout)
        yield context.new_page()


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    report = yield
    if report.failed:
        page = item.funcargs.get("page")
        if page is not None and not page.is_closed():
            attach_failure(page, report.when)
        else:
            allure.attach("Сбой произошёл вне доступной страницы браузера.",
                          "Причина отсутствия скриншота", allure.attachment_type.TEXT)
    return report
