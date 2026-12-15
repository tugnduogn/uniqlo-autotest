import re
import time

from appium.webdriver.common.appiumby import AppiumBy

from uniqlo_test.pages.product_page import TILE_XPATH, ProductPage

PRICE_IN_TILE = re.compile(r"([\d.]+)\s*VND")


class FilterPage(ProductPage):
    """Filter sheet, sort sheet and result ordering on the product list.

    The list and sheets are WebViews; options are plain labelled Views, so they are
    clicked by label. Applying a filter never touches the cart.
    """

    # --- sheets -------------------------------------------------------------

    def open_filter(self):
        self.click_text("Bộ lọc")
        self.wait_text("Giới tính")

    def apply_filter(self):
        self.click_text("XEM")
        self.wait.until(lambda _: not self.visible("XEM", 1))
        self.wait.until(lambda _: self.result_total() is not None)

    def footer_count(self):
        """N from the sheet's 'N (các) sản phẩm' button, which updates as options change."""
        return self.result_total()

    def expand(self, section):
        """Open an accordion section of the filter sheet (scrolling to it if needed)."""
        self.scroll_sheet_to(section)
        if self.visible(f"ITO_icon_collapse-{section}", 1):
            self.click_text(section)
            self.wait_text(f"ITO_icon_expand-{section}")

    def scroll_sheet_to(self, text, tries=6):
        for _ in range(tries):
            if self.visible(text, 1):
                return
            self.driver.swipe(540, 1700, 540, 800, 500)
        assert self.visible(text, 1), f"{text!r} was not found in the filter sheet."

    def tick(self, label):
        """Tick (or untick) a checkbox option by its label and wait for the count to update."""
        before = self.footer_count()
        self.scroll_sheet_to(label)
        self.click_text(label)
        self.wait_for(lambda: self.footer_count() != before, f"the count to change after {label!r}")

    def show_more_options(self):
        # The label reads "＋10 thêm" (full-width plus, count varies), as text or content-desc.
        xpath = (
            '//android.widget.Button[contains(@text, "thêm") or contains(@content-desc, "thêm")]'
        )
        self.scroll_sheet_to_xpath(xpath)
        self.driver.find_element(AppiumBy.XPATH, xpath).click()

    def scroll_sheet_to_xpath(self, xpath, tries=6):
        for _ in range(tries):
            if [e for e in self.driver.find_elements(AppiumBy.XPATH, xpath) if e.is_displayed()]:
                return
            self.driver.swipe(540, 1700, 540, 800, 500)
        raise AssertionError(f"Not found in the filter sheet: {xpath}")

    def filters_in_use(self):
        """True when the open filter sheet lists active filters ('Đang dùng bộ lọc')."""
        return self.visible("Đang dùng bộ lọc", 1)

    def clear_all(self):
        self.click_text("Xóa tất cả")
        self.wait.until(lambda _: not self.filters_in_use())

    # --- price slider -------------------------------------------------------

    def price_range_label(self):
        for node in self._screen_nodes():
            text = (node.get("text") or node.get("content-desc") or "").strip()
            if text.startswith("VND") and "〜" in text:
                return text
        return ""

    def price_range(self):
        """(min, max) in VND from the slider label; max is None for 'Tối đa'."""
        label = self.price_range_label()
        assert label, "The price range label is not on screen."
        low, _, high = label.partition("〜")
        low_digits = re.sub(r"\D", "", low)
        high_digits = re.sub(r"\D", "", high)
        return int(low_digits or 0), (int(high_digits) if high_digits else None)

    def _seekbars(self):
        return self.driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.SeekBar")

    def open_price_section(self):
        self.expand("Giá")
        for _ in range(4):
            bars = [b for b in self._seekbars() if b.is_displayed() and b.rect["y"] < 2100]
            if len(bars) == 2:
                return
            self.driver.swipe(540, 1700, 540, 1000, 500)
        raise AssertionError("The price sliders did not come into view.")

    def drag_price_handle(self, which, dx):
        """Drag the 'min' (0) or 'max' (1) handle sideways by dx pixels."""
        bars = self._seekbars()
        rect = bars[which].rect
        y = rect["y"] + rect["height"] // 2
        x = rect["x"] + rect["width"] // 2
        self.driver.swipe(x, y, x + dx, y, 1200)

    # --- sorting ------------------------------------------------------------

    def choose_sort(self, label):
        self.click_text("Sắp xếp theo")
        self.wait_text("Xếp hạng cao nhất")
        self.click_text(label)
        self.click_text("ĐÓNG")
        self.wait.until(lambda _: not self.visible("ĐÓNG", 1))

    # --- reading the list ---------------------------------------------------

    def _tile_prices_on_screen(self):
        prices = {}
        for tile in self.driver.find_elements(AppiumBy.XPATH, TILE_XPATH):
            index = int(tile.get_attribute("resource-id").split("_")[1])
            match = PRICE_IN_TILE.search(tile.get_attribute("content-desc") or "")
            if match:
                prices[index] = int(match.group(1).replace(".", ""))
        return prices

    def scroll_list_to_top(self):
        for _ in range(8):
            self.driver.swipe(540, 800, 540, 1900, 300)
        time.sleep(1)

    def listed_prices(self, screens=4):
        """Prices of the first products in list order, reading `screens` screens down."""
        self.scroll_list_to_top()
        seen = {}
        for _ in range(screens):
            seen.update(self._tile_prices_on_screen())
            self.driver.swipe(540, 1900, 540, 800, 500)
            time.sleep(1.2)
        seen.update(self._tile_prices_on_screen())
        return [seen[index] for index in sorted(seen)]

    def size_heading(self):
        """The product page's 'Kích cỡ: NAM M' line, or ''."""
        for node in self._screen_nodes():
            text = (node.get("text") or node.get("content-desc") or "").strip()
            if text.startswith("Kích cỡ:"):
                return text
        return ""
