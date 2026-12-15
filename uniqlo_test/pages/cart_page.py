from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from uniqlo_test.pages.base import BasePage

# The cart is a WebView that renders late; an empty cart also lists recommended
# products, so a name alone does not prove an item is in the cart.
ITEM_LINE_XPATH = '//*[starts-with(@text, "Màu sắc:")]'
LOAD_TIMEOUT = 40


class CartPage(BasePage):
    """Cart screen. Has no checkout helpers on purpose."""

    def open_cart(self):
        self.click_text(self.settings.label("CART_BUTTON"))
        self.wait_loaded()

    def wait_loaded(self):
        empty = self.settings.label("CART_EMPTY")
        WebDriverWait(self.driver, LOAD_TIMEOUT).until(
            lambda d: d.find_elements(AppiumBy.XPATH, self._xpath(empty))
            or d.find_elements(AppiumBy.XPATH, ITEM_LINE_XPATH)
        )

    def is_empty(self):
        return self.visible(self.settings.label("CART_EMPTY"))

    def item_count(self):
        return len(self.driver.find_elements(AppiumBy.XPATH, ITEM_LINE_XPATH))

    def has_item(self, name, color, size):
        """True if the cart shows this name with the chosen color and size."""
        def text_visible(xpath):
            return bool(
                [e for e in self.driver.find_elements(AppiumBy.XPATH, xpath) if e.is_displayed()]
            )

        literal = self._xpath_literal
        return (
            text_visible(f"//*[@text={literal(name)}]")
            and text_visible(f'//*[starts-with(@text, "Màu sắc:") and contains(@text, {literal(color)})]')
            and text_visible(f'//*[starts-with(@text, "Kích cỡ:") and contains(@text, {literal(size)})]')
        )

    def remove_first_item(self):
        self.click_text(self.settings.label("CART_REMOVE"))
        self.click_text(self.settings.label("CART_REMOVE_CONFIRM"))
        self.wait.until(lambda _: self.item_count() == 0 or self.is_empty())

    def clear(self):
        """Remove every item. Only call for a cart this test filled itself."""
        for _ in range(10):
            if self.item_count() == 0:
                return
            self.remove_first_item()
