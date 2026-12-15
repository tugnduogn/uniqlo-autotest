import time

from appium.webdriver.common.appiumby import AppiumBy

from uniqlo_test.pages.product_page import ProductPage

TAB_XPATH = '//android.widget.Button[@content-desc="{}"]'
TILE_XPATH = '//*[starts-with(@content-desc, "FRProductTile-")]'
ADDED_SHEET = "Đã thêm vào Mục Yêu Thích"
EMPTY_PREFIX = "Có 0 sản phẩm"


class WishlistPage(ProductPage):
    """Heart button on the product page and the wishlist tab. Never goes past the cart."""

    # --- product page -------------------------------------------------------

    def in_wishlist(self):
        """True when the product page's heart reads 'added'."""
        return self.visible("add_to_wishlist_button_true", 1)

    def tap_heart(self):
        """Tap the heart on the product page and wait for the 'added' sheet."""
        target = "add_to_wishlist_button_false"
        self._scroll_to(target)
        self.click_text(target)
        self.wait_text(ADDED_SHEET)

    def close_added_sheet(self):
        self.driver.back()
        self.wait.until(lambda _: not self.visible(ADDED_SHEET, 1))

    # --- wishlist tab -------------------------------------------------------

    def _tab(self, label):
        self.wait.until(
            lambda d: [e for e in d.find_elements(AppiumBy.XPATH, TAB_XPATH.format(label)) if e.is_displayed()]
        )[0].click()

    def open_tab(self):
        self._tab("Yêu thích")
        # A notification-permission dialog can cover the tab; decline it.
        self.wait.until(
            lambda _: self.visible("KHÔNG NHẬN", 1) or self.visible("FRNavigationHeader-WishlistPage", 1)
        )
        if self.visible("KHÔNG NHẬN", 1):
            self.click_text("KHÔNG NHẬN")
            self.wait_text("FRNavigationHeader-WishlistPage")
        self._dismiss_tooltip()
        self.wait.until(lambda _: self.item_count() > 0 or self.is_empty())

    def _dismiss_tooltip(self):
        """Close the 'choose a store' hint, which can sit over the first item."""
        close = [
            e
            for e in self.driver.find_elements(
                AppiumBy.XPATH, '//*[@content-desc="closeButtonSemanticLabel"]'
            )
            if e.is_displayed()
        ]
        if close:
            close[0].click()
            time.sleep(1)

    def reload(self):
        """Leave the tab and come back; removed items only vanish after this."""
        self._tab("Trang chủ")
        self.wait.until(lambda _: self.can_search())
        self.open_tab()

    def item_count(self):
        return len(
            [e for e in self.driver.find_elements(AppiumBy.XPATH, TILE_XPATH) if e.is_displayed()]
        )

    def is_empty(self):
        return any(
            (e.get_attribute("content-desc") or e.text or "").startswith(EMPTY_PREFIX)
            for e in self.driver.find_elements(
                AppiumBy.XPATH, f'//*[starts-with(@text, "{EMPTY_PREFIX}") or starts-with(@content-desc, "{EMPTY_PREFIX}")]'
            )
        )

    def confirm_empty(self):
        """Empty after a fresh load of the tab."""
        self.reload()
        return self.is_empty() and self.item_count() == 0

    def has_product(self, name):
        return self.visible(name, 2)

    def remove_first(self):
        """Un-heart the first item; it only leaves the list after the tab reloads."""
        self._dismiss_tooltip()
        self.wait_text("FRButtonToggle-0")
        self.click_text("FRButtonToggle-0")
        self.wait_text("iconToggle-FRButtonToggle-0-untoggled")

    def clear(self):
        """Remove every item. Only call for a wishlist this test filled itself."""
        for _ in range(10):
            if self.confirm_empty():
                return
            self.remove_first()
        raise AssertionError("The wishlist could not be emptied.")

    def add_first_to_cart(self):
        self.wait_text("FRButtoncart-0")
        self.click_text("FRButtoncart-0")
        self.wait_text(self.settings.label("ADDED_TO_CART"))
