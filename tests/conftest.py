from datetime import datetime
from html import escape
from pathlib import Path
import re

import pytest

from uniqlo_test.config import Settings
from uniqlo_test.driver import create_driver
from uniqlo_test.pages.cart_page import CartPage


@pytest.fixture(scope="session")
def settings():
    return Settings.from_env()


@pytest.fixture
def driver(settings):
    app_driver = create_driver(settings)
    yield app_driver
    app_driver.quit()


class CartState:
    """Records whether this test put something into the cart."""

    added = False


@pytest.fixture
def cart_state(driver, settings):
    state = CartState()
    yield state
    cart = CartPage(driver, settings)
    # Only remove what this test added; never touch a cart it did not fill.
    if state.added:
        try:
            if not cart.visible("Xe đẩy"):
                cart.go_back_until(settings.label("CART_BUTTON"))
                cart.open_cart()
            else:
                cart.wait_loaded()
            cart.clear()
        except Exception as exc:
            print(f"\nCart cleanup failed, check the cart manually: {exc}")
    # Leave the app on a top-level tab so the next test can start from there.
    try:
        cart.go_back_until(settings.label("ACCOUNT"), tries=8)
    except Exception:
        pass


def redact(source, settings):
    """Remove passwords: the UI XML holds the password field's text in plain form."""
    secrets = {settings.password, settings.wrong_password, settings.case_changed_password}
    for secret in sorted(filter(None, secrets), key=len, reverse=True):
        source = source.replace(secret, "***").replace(escape(secret), "***")
    return source


def save_failure_artifacts(app_driver, settings, nodeid):
    folder = Path("artifacts")
    folder.mkdir(exist_ok=True)
    name = re.sub(r"[^A-Za-z0-9_.-]+", "_", nodeid)
    prefix = folder / f"{datetime.now():%Y%m%d_%H%M%S}_{name}"
    try:
        app_driver.save_screenshot(str(prefix.with_suffix(".png")))
        prefix.with_suffix(".xml").write_text(
            redact(app_driver.page_source, settings), encoding="utf-8"
        )
        print(f"\nFailure screenshot and UI: {folder.resolve()}")
    except Exception as exc:
        print(f"\nCould not save failure artifacts: {exc}")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    result = yield
    report = result.get_result()
    # Capture before any fixture teardown (e.g. cart cleanup) changes the screen.
    app_driver = getattr(item, "funcargs", {}).get("driver")
    if report.when == "call" and report.failed and app_driver is not None:
        save_failure_artifacts(app_driver, item.funcargs["settings"], item.nodeid)
