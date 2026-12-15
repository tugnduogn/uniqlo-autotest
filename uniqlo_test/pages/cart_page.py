import re
import time
import xml.etree.ElementTree as ET

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from uniqlo_test.pages.base import BasePage

# The cart is a WebView that renders late; an empty cart also lists recommended
# products, so a name alone does not prove an item is in the cart.
ITEM_LINE_XPATH = '//*[starts-with(@text, "Màu sắc:")]'
LOAD_TIMEOUT = 40
RELOAD_AFTER = 15
# Two cart lines are far more than this many pixels apart; one line's duplicate nodes are not.
LINE_GAP = 100
UPDATE_TIMEOUT = 40
# The WebView first paints the empty-cart view, then swaps in the real lines.
EMPTY_SETTLE_SECONDS = 10

# The quantity buttons are labelled "Decrease 2 to 1 Button" / "Increase 2 to 3 Button".
QTY_BUTTON_XPATH = '//*[starts-with(@content-desc, "Decrease ")]'
UNIT_PRICE_XPATH = '//*[starts-with(@text, "price is ")]'


def parse_vnd(text):
    """'1.275.000 VND' -> 1275000."""
    digits = re.sub(r"\D", "", text or "")
    if not digits:
        raise AssertionError(f"No amount found in {text!r}.")
    return int(digits)


class CartPage(BasePage):
    """Cart screen. Has no checkout helpers on purpose."""

    def open_cart(self):
        self.click_text(self.settings.label("CART_BUTTON"))
        try:
            self.wait_loaded()
        except TimeoutException:
            # Now and then the WebView paints nothing; opening it again fixes that.
            assert self.go_back_until(self.settings.label("CART_BUTTON")), "Could not reach the cart icon."
            self.click_text(self.settings.label("CART_BUTTON"))
            self.wait_loaded()

    def wait_loaded(self):
        empty = self.settings.label("CART_EMPTY")
        WebDriverWait(self.driver, LOAD_TIMEOUT).until(
            lambda d: d.find_elements(AppiumBy.XPATH, self._xpath(empty))
            or d.find_elements(AppiumBy.XPATH, ITEM_LINE_XPATH)
        )

    def is_empty(self):
        """Quick check. Right after opening the cart this can be a stale empty view."""
        return self.visible(self.settings.label("CART_EMPTY"))

    def reload(self):
        """Leave the cart and open it again; the WebView sometimes keeps a stale view."""
        assert self.go_back_until(self.settings.label("CART_BUTTON")), "Could not reach the cart icon."
        self.open_cart()

    def wait_for_items(self, reloads=2):
        """Wait until a cart line is on screen (use when items are expected).

        The cart can stay on its empty view for a long time after an add, so if no
        line appears within RELOAD_AFTER seconds the cart is reopened.
        """
        for attempt in range(reloads + 1):
            try:
                self.wait_for(lambda: self.item_count() > 0, "cart lines to appear", RELOAD_AFTER)
                return
            except AssertionError:
                if attempt == reloads:
                    raise
                self.reload()

    def confirm_empty(self, settle=EMPTY_SETTLE_SECONDS, wait=RELOAD_AFTER):
        """True only if the empty view shows (within `wait` s) and no line appears for `settle` s."""
        end = time.monotonic() + wait
        while not self.is_empty():
            if self.item_count() > 0 or time.monotonic() > end:
                return False
        end = time.monotonic() + settle
        while time.monotonic() < end:
            if self.item_count() > 0:
                return False
            time.sleep(1)
        return self.is_empty()

    def item_count(self):
        """Number of cart lines on screen.

        The WebView can expose one line's "Màu sắc:" text as two nodes at the same
        height, so nodes are grouped by vertical position instead of counted.
        """
        tops = []
        for node in ET.fromstring(self.driver.page_source).iter():
            if (node.get("text") or "").startswith("Màu sắc:"):
                match = re.match(r"\[\d+,(\d+)\]", node.get("bounds") or "")
                if match:
                    tops.append(int(match.group(1)))
        lines = 0
        previous = None
        for top in sorted(tops):
            if previous is None or top - previous > LINE_GAP:
                lines += 1
            previous = top
        return lines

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

    # --- quantity and money -------------------------------------------------

    def quantity(self):
        """Quantity of the first cart line, read from the Decrease button label."""
        buttons = self.driver.find_elements(AppiumBy.XPATH, QTY_BUTTON_XPATH)
        if not buttons:
            raise AssertionError("No quantity control is visible in the cart.")
        label = buttons[0].get_attribute("content-desc")
        match = re.match(r"Decrease (\d+) to", label)
        if not match:
            raise AssertionError(f"Unexpected quantity label: {label!r}")
        return int(match.group(1))

    def _first_text(self, xpath, what):
        elements = self.driver.find_elements(AppiumBy.XPATH, xpath)
        if not elements:
            raise AssertionError(f"The cart does not show {what}.")
        return elements[0].text

    def unit_price(self):
        return parse_vnd(self._first_text(UNIT_PRICE_XPATH, "a unit price"))

    def _amount_after(self, caption_matches, what):
        """First 'N VND' text that follows a caption in the screen's document order.

        Read from page_source because the driver's XPath cannot use following::.
        """
        seen_caption = False
        for node in ET.fromstring(self.driver.page_source).iter():
            text = (node.get("text") or "").strip()
            if not seen_caption:
                seen_caption = caption_matches(text)
            elif "VND" in text:
                return parse_vnd(text)
        raise AssertionError(f"The cart does not show {what}.")

    def line_total(self):
        return self._amount_after(lambda t: t.startswith("Tổng:"), "a line total")

    def grand_total(self):
        return self._amount_after(lambda t: t == "Tổng cộng", "the order total")

    def wait_for(self, condition, what, seconds=UPDATE_TIMEOUT):
        """Poll until `condition()` is true; the WebView updates a few seconds late."""
        def check(_):
            try:
                return condition()
            except Exception:
                return False

        try:
            WebDriverWait(self.driver, seconds).until(check)
        except Exception:
            raise AssertionError(f"Timed out waiting for {what}.") from None

    def _press_quantity(self, direction, expected):
        prefix = "Increase " if direction == "up" else "Decrease "
        button = self.wait.until(
            EC.element_to_be_clickable(
                (AppiumBy.XPATH, f'//*[starts-with(@content-desc, "{prefix}")]')
            )
        )
        button.click()
        self.wait_for(lambda: self.quantity() == expected, f"quantity {expected}")

    def increase_quantity(self):
        self._press_quantity("up", self.quantity() + 1)

    def decrease_quantity(self):
        self._press_quantity("down", self.quantity() - 1)

    def wait_totals_match(self, quantity):
        """Wait until the line and order totals equal unit price x quantity."""
        def settled():
            expected = self.unit_price() * quantity
            return self.line_total() == expected and self.grand_total() == expected

        self.wait_for(settled, f"totals for quantity {quantity}")

    # --- coupon dialog ------------------------------------------------------

    def open_coupon_dialog(self):
        xpath = f'//*[starts-with(@text, {self._xpath_literal(self.settings.label("CART_COUPON"))})]'
        self.wait.until(EC.element_to_be_clickable((AppiumBy.XPATH, xpath))).click()
        self.wait_text(self.settings.label("COUPON_DIALOG"))

    def coupon_dialog_open(self):
        return self.visible(self.settings.label("COUPON_DIALOG"))

    def close_coupon_dialog(self):
        self.click_text(self.settings.label("COUPON_CLOSE"))
        self.wait.until_not(lambda _: self.coupon_dialog_open())

    def apply_coupon(self, code):
        """Type a code in the open dialog and apply it. Does not touch checkout."""
        box = self.wait.until(
            EC.visibility_of_element_located((AppiumBy.XPATH, "//android.widget.EditText"))
        )
        box.click()
        self.driver.execute_script("mobile: type", {"text": code})
        self.click_text(self.settings.label("COUPON_ADD"))

    # --- removing -----------------------------------------------------------

    def scroll_to_top(self):
        """The WebView keeps its scroll position; bring the first line into view."""
        for _ in range(4):
            if self.item_count() or self.is_empty():
                return
            self.driver.swipe(540, 700, 540, 1900, 500)

    def remove_first_item(self):
        confirm = self.settings.label("CART_REMOVE_CONFIRM")
        # While the cart is still refreshing, a tap on "Xóa" can be swallowed; retry it.
        for _ in range(3):
            self.click_text(self.settings.label("CART_REMOVE"))
            if self.visible(confirm, seconds=6):
                break
        else:
            raise AssertionError("The remove confirmation dialog did not appear.")
        self.click_text(confirm)
        self.wait.until(lambda _: self.item_count() == 0 or self.is_empty())

    def clear(self):
        """Remove every item. Only call for a cart this test filled itself."""
        for _ in range(10):
            try:
                self.scroll_to_top()
                if self.item_count():
                    self.remove_first_item()
                elif self.confirm_empty():
                    return
            except (AssertionError, TimeoutException):
                self.reload()
        raise AssertionError("The cart could not be emptied.")
