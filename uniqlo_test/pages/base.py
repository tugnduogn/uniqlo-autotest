from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class BasePage:
    def __init__(self, driver, settings):
        self.driver = driver
        self.settings = settings
        self.wait = WebDriverWait(driver, settings.timeout)

    @staticmethod
    def _xpath_literal(text):
        """Return a valid XPath string literal, including labels with quotes."""
        if '"' not in text:
            return f'"{text}"'
        if "'" not in text:
            return f"'{text}'"
        parts = text.split('"')
        quoted_parts = []
        for index, part in enumerate(parts):
            if part:
                quoted_parts.append(f'"{part}"')
            if index < len(parts) - 1:
                quoted_parts.append("'\"'")
        return f"concat({', '.join(quoted_parts)})"

    @classmethod
    def _xpath(cls, text):
        literal = cls._xpath_literal(text)
        return f'//*[@text={literal} or @content-desc={literal}]'

    def locator(self, text):
        return (AppiumBy.XPATH, self._xpath(text))

    def wait_text(self, text):
        return self.wait.until(EC.visibility_of_element_located(self.locator(text)))

    def click_text(self, text):
        self.wait_text(text).click()

    def click_last_text(self, text):
        elements = self.driver.find_elements(*self.locator(text))
        clickable = [
            element
            for element in elements
            if element.is_displayed()
            and element.get_attribute("clickable") == "true"
        ]
        if not clickable:
            raise AssertionError(f"No clickable UI element found for label: {text}")
        clickable[-1].click()

    def type_field(self, hint, value, hide=False):
        literal = self._xpath_literal(hint)
        xpath = (
            "//android.widget.EditText["
            f"@text={literal} or @content-desc={literal}]"
        )
        field = self.wait.until(
            EC.visibility_of_element_located((AppiumBy.XPATH, xpath))
        )
        field.clear()
        field.send_keys(value)
        if hide:
            self.driver.hide_keyboard()

    def visible(self, text, seconds=1):
        try:
            WebDriverWait(self.driver, seconds).until(
                EC.visibility_of_element_located(self.locator(text))
            )
            return True
        except Exception:
            return False

    def go_back_until(self, text, tries=5):
        """Press Back until `text` is visible; return whether it became visible."""
        for _ in range(tries):
            if self.visible(text):
                return True
            self.driver.back()
        return self.visible(text)
