import logging
from contextlib import contextmanager

import allure
from playwright.sync_api import Error

logger = logging.getLogger("colorlon")


@contextmanager
def step(title):
    logger.info(title)
    with allure.step(title):
        yield


def attach_failure(page, phase):
    logger.error("Сбой на этапе %s", phase)
    try:
        screenshot = page.screenshot(
            mask=[page.locator("input, textarea, [contenteditable], iframe, header, footer")],
            timeout=5000,
        )
        allure.attach(screenshot, "Экран при сбое", allure.attachment_type.PNG)
    except Error:
        logger.warning("Не удалось получить снимок браузера")
        allure.attach("Страница закрыта или браузер не ответил вовремя.",
                      "Причина отсутствия скриншота", allure.attachment_type.TEXT)
