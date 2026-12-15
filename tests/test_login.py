import os
import time

import pytest
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait

from uniqlo_test.pages.login_page import LoginPage


def page(driver, settings):
    return LoginPage(driver, settings)


def assert_signed_in(login_page, settings):
    if login_page.password_reset_required(seconds=1):
        pytest.fail(
            "The app requires this account to reset its password after the "
            "system update. Reset the test account password, update "
            "UNIQLO_PASSWORD in .env, then rerun LOGIN_01."
        )
    assert login_page.signed_in(seconds=settings.timeout), (
        "Expected the account/profile screen after successful login."
    )


def assert_expected_account(login_page, settings):
    if settings.expected_account_name:
        assert login_page.visible(settings.expected_account_name, settings.timeout)


def invalid_login(login_page, email, password, error_key="LOGIN_ERROR"):
    login_page.open_login()
    login_page.fill_credentials(email, password)
    login_page.submit()
    login_page.assert_error(error_key)


def test_LOGIN_01_valid_credentials(driver, settings):
    """CSV LOGIN_01: valid email/password signs in and shows the correct account."""
    login = page(driver, settings)
    login.sign_in(settings.email, settings.password)
    assert_signed_in(login, settings)
    assert_expected_account(login, settings)


def test_LOGIN_02_wrong_password(driver, settings):
    """CSV LOGIN_02: registered email with incorrect password."""
    invalid_login(page(driver, settings), settings.email, settings.wrong_password)


def test_LOGIN_03_unknown_email(driver, settings):
    """CSV LOGIN_03: email that has not been registered."""
    invalid_login(page(driver, settings), settings.unknown_email, settings.password)


def test_LOGIN_04_empty_email(driver, settings):
    """CSV LOGIN_04: email is empty."""
    login = page(driver, settings)
    login.open_login()
    login.fill_credentials("", settings.password)
    login.submit()
    login.assert_error("EMAIL_REQUIRED_ERROR")


def test_LOGIN_05_empty_password(driver, settings):
    """CSV LOGIN_05: password is empty."""
    login = page(driver, settings)
    login.open_login()
    login.fill_credentials(settings.email, "")
    login.submit()
    login.assert_error("PASSWORD_REQUIRED_ERROR")


def test_LOGIN_06_both_fields_empty(driver, settings):
    """CSV LOGIN_06: both required fields are empty."""
    login = page(driver, settings)
    login.open_login()
    login.fill_credentials("", "")
    button = login.wait_text(settings.label("LOGIN_SUBMIT"))
    if button.is_enabled():
        button.click()
        login.assert_error("BOTH_REQUIRED_ERROR")
    else:
        login.assert_still_on_login()


@pytest.mark.parametrize(
    ("case_id", "email"),
    [
        ("LOGIN_07_a", "abc"),
        ("LOGIN_07_b", "abc@"),
        ("LOGIN_07_c", "' @mail.com"),
    ],
)
def test_LOGIN_07_invalid_email_format(driver, settings, case_id, email):
    """CSV LOGIN_07: malformed email inputs."""
    invalid_login(page(driver, settings), email, settings.password, "EMAIL_FORMAT_ERROR")


def test_LOGIN_08_email_with_outer_spaces(driver, settings):
    """CSV LOGIN_08: app trims the email or shows a clear validation error."""
    login = page(driver, settings)
    login.sign_in(f"  {settings.email}  ", settings.password)
    if login.signed_in(seconds=5):
        assert_expected_account(login, settings)
    else:
        login.assert_error("LOGIN_ERROR")


def test_LOGIN_09_email_case_insensitive(driver, settings):
    """CSV LOGIN_09: uppercase email with valid password."""
    login = page(driver, settings)
    login.sign_in(settings.email.upper(), settings.password)
    assert_signed_in(login, settings)
    assert_expected_account(login, settings)


def test_LOGIN_10_password_is_case_sensitive(driver, settings):
    """CSV LOGIN_10: password with changed letter case must be rejected."""
    invalid_login(
        page(driver, settings),
        settings.email,
        settings.case_changed_password,
    )


def test_LOGIN_11_toggle_password_visibility(driver, settings):
    """CSV LOGIN_11: eye control reveals then masks an unchanged sample value."""
    login = page(driver, settings)
    login.open_login()
    sample_password = "MaskCheck123!"
    login.fill_credentials(settings.email, sample_password)
    field = login.wait_field(settings.label("PASSWORD_FIELD"))
    original_mask_state = field.get_attribute("password")
    login.toggle_password_visibility()
    WebDriverWait(driver, settings.timeout).until(
        lambda current: current.find_element(
            *login.field_locator(settings.label("PASSWORD_FIELD"))
        ).get_attribute("password") != original_mask_state
    )
    shown_field = login.wait_field(settings.label("PASSWORD_FIELD"))
    assert shown_field.get_attribute("text") == sample_password
    login.toggle_password_visibility()
    WebDriverWait(driver, settings.timeout).until(
        lambda current: current.find_element(
            *login.field_locator(settings.label("PASSWORD_FIELD"))
        ).get_attribute("password") == original_mask_state
    )
def test_LOGIN_12_no_network_during_login(driver, settings):
    """CSV LOGIN_12: offline login reports a connection issue without crashing."""
    login = page(driver, settings)
    login.open_login()
    login.fill_credentials(settings.email, settings.password)
    original_network = driver.network_connection
    try:
        driver.set_network_connection(0)
        login.submit()
        network_error = settings.optional_label("NETWORK_ERROR")
        if network_error:
            assert login.visible(network_error, seconds=10)
        else:
            login.assert_still_on_login()
        assert driver.current_package == settings.app_package
    finally:
        driver.set_network_connection(original_network)


def test_LOGIN_13_session_survives_app_restart(driver, settings):
    """CSV LOGIN_13: authenticated state remains after force-stop/reopen."""
    login = page(driver, settings)
    login.sign_in(settings.email, settings.password)
    assert_signed_in(login, settings)
    driver.terminate_app(settings.app_package)
    driver.activate_app(settings.app_package)
    assert driver.current_package == settings.app_package
    login.click_text(settings.label("ACCOUNT"))
    if not login.signed_in(seconds=1):
        profile = settings.label("PROFILE")
        if login.visible(profile):
            login.click_text(profile)
    assert_signed_in(login, settings)
    assert_expected_account(login, settings)


def test_LOGIN_14_logout_and_sign_in_again(driver, settings):
    """CSV LOGIN_14: logout clears the account view and valid sign-in works again."""
    login = page(driver, settings)
    login.sign_in(settings.email, settings.password)
    assert_signed_in(login, settings)
    login.logout()
    login.sign_in(settings.email, settings.password)
    assert_signed_in(login, settings)
    assert_expected_account(login, settings)


def test_LOGIN_16_submit_button_tapped_three_times(driver, settings):
    """CSV LOGIN_16: repeated valid submits produce one authenticated session."""
    login = page(driver, settings)
    login.open_login()
    login.fill_credentials(settings.email, settings.password)
    button = login.wait_text(settings.label("LOGIN_SUBMIT"))
    for _ in range(3):
        try:
            button.click()
        except Exception:
            break
        time.sleep(0.05)
    assert_signed_in(login, settings)
    assert driver.current_package == settings.app_package
def test_LOGIN_17_forgot_password_and_register_navigation(driver, settings):
    """CSV LOGIN_17: both links open the correct screen and return to login."""
    login = page(driver, settings)
    login.open_login()
    login.click_last_text(settings.label("FORGOT_PASSWORD"))
    forgot_screen = settings.optional_label("FORGOT_PASSWORD_SCREEN")
    if forgot_screen:
        assert login.visible(forgot_screen, settings.timeout)
    else:
        assert login.wait_for_login_form_to_close(settings.timeout), (
            "Forgot password did not leave the login form."
        )
    driver.back()
    login.open_login()
    assert login.visible_field(settings.label("USERNAME_FIELD"), settings.timeout)

    login.click_text(settings.label("REGISTER"))
    register_screen = settings.optional_label("REGISTER_SCREEN")
    if register_screen:
        assert login.visible(register_screen, settings.timeout)
    else:
        assert login.wait_for_login_form_to_close(settings.timeout), (
            "Register link did not leave the login form."
        )
    driver.back()
    login.open_login()
    assert login.visible_field(settings.label("USERNAME_FIELD"), settings.timeout)


def test_LOGIN_18_special_and_injection_strings(driver, settings):
    """CSV LOGIN_18: input payloads are rejected without exposing a system error."""
    login = page(driver, settings)
    invalid_login(
        login,
        " OR 1=1 --",
        "<script>alert(1)</script>",
    )
    assert driver.current_package == settings.app_package


def test_LOGIN_19_return_key_navigation_and_submit(driver, settings):
    """CSV LOGIN_19: Return moves between fields and submits from password."""
    login = page(driver, settings)
    login.open_login()
    email_field = login.wait_field(settings.label("USERNAME_FIELD"))
    login.replace_field_value(email_field, settings.email)
    email_field.send_keys(Keys.RETURN)

    active_field = driver.switch_to.active_element
    login.replace_field_value(active_field, settings.password)
    active_field.send_keys(Keys.RETURN)
    assert_signed_in(login, settings)


@pytest.mark.skipif(
    os.getenv("UNIQLO_ENABLE_LOCKOUT_TEST", "").strip().lower()
    not in {"1", "true", "yes"},
    reason="Set UNIQLO_ENABLE_LOCKOUT_TEST=true to permit five failed attempts.",
)
def test_LOGIN_15_repeated_wrong_password_attempts(driver, settings):
    """CSV LOGIN_15: five failures show protection/error and do not crash."""
    login = page(driver, settings)
    login.open_login()
    for _ in range(5):
        login.fill_credentials(settings.email, settings.wrong_password)
        login.submit()
        lockout = settings.optional_label("LOCKOUT")
        if lockout and login.visible(lockout, seconds=2):
            break
        error = settings.optional_label("LOGIN_ERROR")
        if error and login.visible(error, seconds=2):
            continue
        login.assert_still_on_login()
    assert not login.signed_in()
    if lockout:
        assert login.visible(lockout, seconds=2) or login.visible(
            settings.optional_label("LOGIN_ERROR"), seconds=2
        ), "No lockout/protection or login error appeared after repeated failures."
    assert driver.current_package == settings.app_package
