import re
import xml.etree.ElementTree as ET

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from uniqlo_test.pages.base import BasePage

TILE_XPATH = (
    '//*[starts-with(@resource-id, "ECProductTile_") '
    'and contains(@resource-id, "_ProductListView")]'
)
SELECTED_COLOR_PREFIX = "Màu đã chọn "
SELECTED_SIZE_PREFIX = "Kích cỡ đã chọn "


class ProductPage(BasePage):
    """Search results and product detail. Never goes past the cart."""

    def can_search(self):
        return self.visible(self.settings.label("SEARCH_BUTTON")) or self.visible(
            self.settings.label("SEARCH_BAR")
        )

    def open_search(self):
        """Open the search box from the icon (most screens) or the home search bar."""
        if self.visible(self.settings.label("SEARCH_BUTTON")):
            self.click_text(self.settings.label("SEARCH_BUTTON"))
        else:
            self.click_text(self.settings.label("SEARCH_BAR"))

    def submit_search(self, keyword):
        """Open the search box, type `keyword` (may be empty) and press Enter."""
        self.open_search()
        # The box is redrawn right after the screen opens; look it up again if it went stale.
        for attempt in range(3):
            try:
                box = self.wait.until(
                    EC.visibility_of_element_located(
                        (AppiumBy.XPATH, "//android.widget.EditText")
                    )
                )
                box.click()
                break
            except StaleElementReferenceException:
                if attempt == 2:
                    raise
        if keyword:
            box.clear()  # the box can still hold the previous keyword
            self.driver.execute_script("mobile: type", {"text": keyword})
        self.driver.press_keycode(66)  # KEYCODE_ENTER

    def search(self, keyword):
        """Search and wait for product tiles; once in a while the first try shows nothing."""
        for attempt in range(2):
            self.submit_search(keyword)
            try:
                self.wait.until(
                    EC.visibility_of_element_located((AppiumBy.XPATH, TILE_XPATH))
                )
                return
            except TimeoutException:
                if attempt == 1:
                    raise

    def wait_results_or_empty(self):
        """Wait for either product tiles or the 'no results' message; return which."""
        empty = self.settings.label("SEARCH_EMPTY")

        def settled(_):
            if self.driver.find_elements(AppiumBy.XPATH, TILE_XPATH):
                return "results"
            if self.visible(empty, 1):
                return "empty"
            return False

        return self.wait.until(settled)

    def result_total(self):
        """N from the '97 (các) sản phẩm' label above the list, or None."""
        for node in self._screen_nodes():
            text = (node.get("text") or node.get("content-desc") or "").strip()
            match = re.match(r"^(\d+) \(các\) sản phẩm$", text)
            if match:
                return int(match.group(1))
        return None

    def tile_descriptions(self):
        """content-desc (name + price ...) of the product tiles on screen."""
        return [
            e.get_attribute("content-desc") or ""
            for e in self.driver.find_elements(AppiumBy.XPATH, TILE_XPATH)
        ]

    def on_search_page(self):
        """True on the search start page (trending words and history)."""
        return self.visible(self.settings.label("SEARCH_TRENDING"), 2)

    def history_keywords(self):
        keywords = []
        for node in self._screen_nodes():
            desc = node.get("content-desc") or ""
            if desc.startswith("ECTypeaheadProps-") and not desc.startswith(
                ("ECTypeaheadProps-Title-", "ECTypeaheadProps-Icon-")
            ):
                keywords.append(desc.removeprefix("ECTypeaheadProps-"))
        return keywords

    def open_history_item(self, keyword):
        self.click_text(f"ECTypeaheadProps-{keyword}")

    def result_count(self):
        return len(self.driver.find_elements(AppiumBy.XPATH, TILE_XPATH))

    def open_first_available(self, max_tiles=5):
        """Open the first result whose page shows it is in stock; return its title."""
        for index in range(max_tiles):
            tiles = self.driver.find_elements(AppiumBy.XPATH, TILE_XPATH)
            if index >= len(tiles):
                break
            tiles[index].click()
            if self._wait_in_stock():
                return self.title()
            self.driver.back()
            self.wait.until(
                EC.visibility_of_element_located((AppiumBy.XPATH, TILE_XPATH))
            )
        raise AssertionError(f"No in-stock product among the first {max_tiles} results.")

    def _wait_in_stock(self):
        try:
            WebDriverWait(self.driver, self.settings.timeout).until(
                EC.visibility_of_element_located(
                    (AppiumBy.XPATH, '//*[@resource-id="product_title"]')
                )
            )
        except Exception:
            return False
        self._scroll_to(self.settings.label("IN_STOCK"))
        return self.visible(self.settings.label("IN_STOCK"))

    def title(self):
        # product_title is only a container; the name is on a child node.
        nodes = self.driver.find_elements(
            AppiumBy.XPATH, '//*[@resource-id="product_title"]/descendant-or-self::*'
        )
        for node in nodes:
            for value in (node.text, node.get_attribute("content-desc")):
                value = (value or "").strip()
                if value and value != "null":
                    return value
        return ""

    def _selected(self, prefix):
        elements = self.driver.find_elements(
            AppiumBy.XPATH, f'//*[starts-with(@content-desc, "{prefix}")]'
        )
        if not elements:
            return ""
        return elements[0].get_attribute("content-desc")[len(prefix):].strip()

    def select_available_variant(self):
        """Make sure a color and a size are selected; return (color, size)."""
        color = self._selected(SELECTED_COLOR_PREFIX)
        if not color:
            self._click_first_chip("Chọn màu ")
            color = self._selected(SELECTED_COLOR_PREFIX)
        self._scroll_to(SELECTED_SIZE_PREFIX, prefix=True)
        size = self._selected(SELECTED_SIZE_PREFIX)
        if not size:
            self._click_first_chip("Chọn kích cỡ ")
            size = self._selected(SELECTED_SIZE_PREFIX)
        assert color and size, f"Could not select a color/size (color={color!r}, size={size!r})."
        return color, size

    def _click_first_chip(self, prefix):
        chips = self.driver.find_elements(
            AppiumBy.XPATH, f'//*[starts-with(@content-desc, "{prefix}")]'
        )
        if not chips:
            raise AssertionError(f"No option found starting with: {prefix}")
        chips[0].click()

    def _scroll_to(self, text, prefix=False, tries=6):
        if prefix:
            xpath = f'//*[starts-with(@content-desc, "{text}")]'
        else:
            xpath = self._xpath(text)
        for _ in range(tries):
            found = [e for e in self.driver.find_elements(AppiumBy.XPATH, xpath) if e.is_displayed()]
            if found and found[0].location["y"] < 2100:
                return found[0]
            self.driver.swipe(540, 1800, 540, 900, 500)
        return None

    def add_to_cart(self):
        button = self._scroll_to(self.settings.label("ADD_TO_CART"))
        assert button is not None, "Add-to-cart button was not found on the product page."
        button.click()
        self.wait_text(self.settings.label("ADDED_TO_CART"))

    def open_cart_from_sheet(self):
        self.click_text(self.settings.label("VIEW_CART"))

    def go_to_search(self, tries=8):
        """Press Back until a search entry (icon or home search bar) is visible."""
        for _ in range(tries):
            if self.can_search():
                return
            self.driver.back()
        assert self.can_search(), "Could not get back to a screen with search."

    # --- product detail -----------------------------------------------------

    def _screen_nodes(self):
        return list(ET.fromstring(self.driver.page_source).iter())

    def price(self):
        """First price on the page, as text, or ''."""
        for node in self._screen_nodes():
            text = (node.get("text") or node.get("content-desc") or "").strip()
            if PRICE_RE.match(text):
                return text
        return ""

    def rating_label(self):
        """'Được đánh giá 4.9 trên 5 sao dựa trên 903 lượt đánh giá', or ''."""
        for node in self._screen_nodes():
            text = (node.get("text") or node.get("content-desc") or "").strip()
            if text.startswith(RATING_PREFIX):
                return text
        return ""

    def option_labels(self, prefix_chosen, prefix_other):
        """content-desc of every chip of one kind, e.g. 'Màu đã chọn NAVY', 'Chọn màu WHITE'."""
        return [
            node.get("content-desc")
            for node in self._screen_nodes()
            if (node.get("content-desc") or "").startswith((prefix_chosen, prefix_other))
        ]

    def _choose(self, prefix):
        # Picking an option redraws the page, so a found chip can go stale; look it up again.
        for attempt in range(3):
            try:
                self._scroll_to(prefix, prefix=True)
                self._click_first_chip(prefix)
                return
            except StaleElementReferenceException:
                if attempt == 2:
                    raise

    def choose_color(self, color):
        self._choose(f"Chọn màu {color}")

    def choose_size(self, size):
        self._choose(f"Chọn kích cỡ {size}")

    def selected_color(self):
        return self._selected(SELECTED_COLOR_PREFIX)

    def selected_size(self):
        return self._selected(SELECTED_SIZE_PREFIX)

    def wait_for(self, condition, what, seconds=15):
        """Poll until `condition()` is true, ignoring errors raised while the page redraws."""
        def check(_):
            try:
                return condition()
            except Exception:
                return False

        try:
            WebDriverWait(self.driver, seconds).until(check)
        except Exception:
            raise AssertionError(f"Timed out waiting for {what}.") from None

    def on_product_page(self):
        """True while the product title (found by resource-id) is on screen."""
        return any(
            e.is_displayed()
            for e in self.driver.find_elements(
                AppiumBy.XPATH, '//*[@resource-id="product_title"]'
            )
        )

    def scroll_to_top(self):
        for _ in range(6):
            if self.on_product_page() and self._selected(SELECTED_COLOR_PREFIX):
                return
            self.driver.swipe(540, 700, 540, 1900, 400)

    def gallery_position(self):
        """(current, total) from the photo counter, or None when it is not on screen."""
        digits = []
        for node in self._screen_nodes():
            text = (node.get("text") or node.get("content-desc") or "").strip()
            match = re.match(r"\[(\d+),\d+\]\[(\d+),\d+\]", node.get("bounds") or "")
            if text.isdigit() and match and 500 <= int(match.group(1)) and int(match.group(2)) <= 580:
                digits.append((int(match.group(1)), int(text)))
        if len(digits) < 2:
            return None
        digits.sort()
        return digits[0][1], digits[1][1]

    def swipe_gallery(self):
        self.driver.swipe(900, GALLERY_SWIPE_Y, 200, GALLERY_SWIPE_Y, 400)

    def open_gallery_viewer(self):
        self.driver.tap([(540, GALLERY_SWIPE_Y)])

    def close_added_sheet(self):
        """Dismiss the 'added to cart' sheet and stay on the product page."""
        self.click_text(self.settings.label("ADDED_SHEET_CLOSE"))
        self.wait.until_not(lambda _: self.visible(self.settings.label("VIEW_CART")))

    def find_in_stock_product(self, keyword):
        """Search and open the first in-stock result; return (name, color, size)."""
        self.search(keyword)
        assert self.result_count() >= 1, f"Search for {keyword!r} returned no products."
        name = self.open_first_available()
        assert name, "Product page has no title."
        color, size = self.select_available_variant()
        return name, color, size


PRICE_RE = re.compile(r"^\d[\d.]*\s*VND$")
RATING_PREFIX = "Được đánh giá"
GALLERY_SWIPE_Y = 520  # the photo area while the product page is scrolled to the top


def product_name_from_tile(description):
    """Strip the price and promo text from a tile's content-desc."""
    return re.split(r"\s+[\d.]+\s*VND", description)[0].strip()
