from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from uniqlo_test.pages.base import BasePage


class LoginPage(BasePage):
    def field_locator(self, hint):
        # The current app exposes stable IDs for these unlabeled WebView inputs.
        field_id = {
            "USERNAME_FIELD": "email-input",
            "PASSWORD_FIELD": "password-input",
        }
        if hint in field_id:
            hint = field_id[hint]
        literal = self._xpath_literal(hint)
        return (AppiumBy.XPATH, f'//*[@resource-id={literal}]')

    def field(self, hint):
        return self.driver.find_element(*self.field_locator(hint))

    @staticmethod
    def replace_field_value(field, value):
        field.clear()
        field.send_keys(Keys.BACKSPACE * 256)
        if value:
            field.send_keys(value)

    def wait_field(self, hint):
        return self.wait.until(
            EC.visibility_of_element_located(self.field_locator(hint))
        )

    def open_login(self):
        email_hint = self.settings.label("USERNAME_FIELD")
        if self.visible_field(email_hint):
            return

        account = self.settings.label("ACCOUNT")
        # Recover from an in-app secondary screen left by the prior test.
        for _ in range(3):
            if self.visible_field(email_hint) or self.visible(account):
                break
            self.driver.back()
        if self.visible(account):
            self.click_text(account)

        if not self.visible_field(email_hint):
            profile = self.settings.label("PROFILE")
            if self.visible(profile):
                self.click_text(profile)
            logout = self.settings.optional_label("LOGOUT")
            if logout and self.visible(logout):
                self.click_text(logout)
                confirm = self.settings.optional_label("LOGOUT_CONFIRM")
                if confirm and self.visible(confirm):
                    self.click_text(confirm)
            if not self.visible_field(email_hint):
                self.click_text(self.settings.label("LOGIN"))
        self.wait_field(email_hint)

    def visible_field(self, hint, seconds=1):
        try:
            WebDriverWait(self.driver, seconds).until(
                EC.visibility_of_element_located(self.field_locator(hint))
            )
            return True
        except Exception:
            return False

    def wait_for_login_form_to_close(self, seconds=None):
        try:
            WebDriverWait(self.driver, seconds or self.settings.timeout).until_not(
                EC.visibility_of_element_located(
                    self.field_locator(self.settings.label("USERNAME_FIELD"))
                )
            )
            return True
        except Exception:
            return False

    def fill_credentials(self, email, password):
        email_field = self.wait_field(self.settings.label("USERNAME_FIELD"))
        self.replace_field_value(email_field, email)
        password_fields = self.driver.find_elements(
            *self.field_locator(self.settings.label("PASSWORD_FIELD"))
        )
        if password_fields:
            password_field = password_fields[0]
            self.replace_field_value(password_field, password)
        try:
            self.driver.hide_keyboard()
        except Exception:
            pass

    def toggle_password_visibility(self):
        labels = {
            self.settings.label("PASSWORD_TOGGLE"),
            self.settings.optional_label("PASSWORD_TOGGLE_AFTER_SHOW"),
        }
        labels.discard("")
        predicates = [
            f"@content-desc={self._xpath_literal(label)} or @text={self._xpath_literal(label)}"
            for label in labels
        ]
        locator = (
            AppiumBy.XPATH,
            "//android.widget.Button[" + " or ".join(predicates) + "]",
        )
        buttons = [
            button
            for button in self.driver.find_elements(*locator)
            if button.is_displayed()
        ]
        if not buttons:
            raise AssertionError("Password visibility control was not found.")
        buttons[-1].click()

    def submit(self):
        self.click_text(self.settings.label("LOGIN_SUBMIT"))

    def sign_in(self, email, password):
        self.open_login()
        self.fill_credentials(email, password)
        self.submit()

    def signed_in(self, seconds=2):
        marker = self.settings.optional_label("SIGNED_IN_MARKER")
        if marker:
            return self.visible(marker, seconds)
        try:
            WebDriverWait(self.driver, seconds).until_not(
                EC.visibility_of_element_located(
                    self.field_locator(self.settings.label("USERNAME_FIELD"))
                )
            )
            return True
        except Exception:
            return False

    def password_reset_required(self, seconds=1):
        """Detect the app's notice that migrated accounts must reset passwords."""
        phrase = "Hệ thống của chúng tôi đã được cập nhật"
        literal = self._xpath_literal(phrase)
        locator = (
            AppiumBy.XPATH,
            f"//*[contains(@text, {literal}) or contains(@content-desc, {literal})]",
        )
        try:
            WebDriverWait(self.driver, seconds).until(
                EC.visibility_of_element_located(locator)
            )
            return True
        except Exception:
            return False

    def assert_error(self, key="LOGIN_ERROR"):
        message = self.settings.optional_label(key)
        if message:
            assert self.visible(message, seconds=5), (
                f"Expected validation/error text was not shown: {message}"
            )
        assert not self.signed_in(), "Invalid credentials unexpectedly signed in."
        if not message:
            self.assert_still_on_login()

    def assert_still_on_login(self):
        assert self.visible_field(self.settings.label("USERNAME_FIELD")), (
            "Expected to remain on the login form."
        )
        assert not self.signed_in(), "Unexpected authenticated state."

    def logout(self):
        account = self.settings.label("ACCOUNT")
        if self.visible(account):
            self.click_text(account)
        profile = self.settings.label("PROFILE")
        if self.visible(profile):
            self.click_text(profile)
        logout = self.settings.optional_label("LOGOUT")
        if logout and self.visible(logout):
            self.click_text(logout)
        confirm = self.settings.optional_label("LOGOUT_CONFIRM")
        if confirm and self.visible(confirm):
            self.click_text(confirm)
        login_button = self.settings.label("LOGIN")
        if not self.visible(login_button) and not self.visible_field(
            self.settings.label("USERNAME_FIELD")
        ):
            if self.visible(account):
                self.click_text(account)
            if self.visible(profile):
                self.click_text(profile)
        assert self.visible(login_button) or self.visible_field(
            self.settings.label("USERNAME_FIELD")
        ), (
            "Login entry was not visible after logout."
        )
        assert not self.signed_in(), "Account still appears signed in."
