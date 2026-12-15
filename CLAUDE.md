# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Appium (UiAutomator2) + pytest UI tests for the UNIQLO Vietnam Android app (`com.uniqlo.vn.catalogue`), running on an emulator. They cover CSV cases LOGIN_01–LOGIN_19 (the CSV, `UNIQLO_Test case.csv`, is not in the repo) plus one end-to-end flow, `test_E2E_01_login_cart_logout` (log in, add a product to the cart, remove it, log out). Registration, forgot-password and purchase flows are out of scope; the suite must not create orders or press checkout.

`PROJECT_STATUS.md` (Vietnamese) tracks progress and which tests have actually been run. Locators for the E2E flow and for LOGIN_01/02/03/04/05/06/07/08/10/11/12/14/18 were checked against app 26.10.1. LOGIN_09/13/16/17/19 failed once only because the app answered "Đã xảy ra lỗi hệ thống" at login, so they are still unverified; LOGIN_15 has not been run. `artifacts\survey\NOTES.md` lists the real locators found in the app.

## Commands (PowerShell)

```powershell
python -m venv .venv                      # first time only
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
npm install                               # Appium server and UiAutomator2 driver
npx appium                                # keep running in a second window
adb devices                               # emulator must show state "device"

pytest -v tests/test_login.py             # full login suite
pytest -v tests/test_e2e_cart.py          # end-to-end login + cart flow
pytest -v tests/test_cart.py              # cart cases CART_ADD_01-03, CART_01-05
pytest -v tests/test_product_detail.py    # product detail cases DETAIL_01-05
pytest -v tests/test_search.py            # search cases SEARCH_01-05
pytest -v tests/test_filter.py            # filter and sort cases FILTER_01-05
pytest -v tests/test_wishlist.py          # wishlist cases WISH_01-05
pytest -v -m demo tests/test_login.py tests/test_search.py tests/test_filter.py tests/test_product_detail.py tests/test_cart.py tests/test_wishlist.py tests/test_e2e_cart.py   # demo subset (12 items), in presentation order; see DEMO_GUIDE.md
pytest -v tests/test_login.py::test_LOGIN_01_valid_credentials   # one case
pytest -v -k LOGIN_07                     # the three parametrized variants
pytest --collect-only -q                  # import/collection check, no device needed (50 items)
python smoke_test.py                      # connect and dump the current UI XML
```

No build or lint tooling is configured, and `npm test` is a placeholder.

`smoke_test.py` is standalone: it hardcodes the Appium URL and package and does not read `.env`. Use it or Appium Inspector to find real labels and IDs.

## Architecture

`tests/test_login.py` and `tests/test_e2e_cart.py` → `LoginPage` / `ProductPage` / `CartPage` → `BasePage`, with `Settings` (`uniqlo_test/config.py`) supplying both configuration and UI labels. `tests/conftest.py` creates a new driver for each test and, if the test body fails, saves a screenshot and UI XML to `artifacts\`.

**Device state carries over between tests.** The driver uses `noReset`, so a new session inherits whatever screen and login state the last test left. `LoginPage.open_login()` is the recovery step: it presses Back out of secondary screens and logs out if needed before reaching the form. Start new tests through it (or `sign_in()`).

**Labels and locators.** `settings.label(KEY)` reads `UNIQLO_<KEY>_TEXT` from the environment, falling back to `DEFAULT_LABELS` (Vietnamese strings). `label` and `optional_label` behave identically.

- `BasePage` matches text labels against `@text` or `@content-desc`.
- The email and password inputs are unlabeled WebView fields, so `LoginPage.field_locator` matches them by `resource-id` (`email-input`, `password-input`). An override of `UNIQLO_USERNAME_FIELD_TEXT` / `UNIQLO_PASSWORD_FIELD_TEXT` is therefore treated as a resource ID.

**Empty labels weaken assertions instead of failing.** The error, network, lockout and destination-screen labels default to `""`. With no override, `assert_error` only checks that the app stayed on the login form and is not signed in, and similar fallbacks apply in LOGIN_12 and LOGIN_17. A passing negative case does not show that the right message appeared.

`signed_in()` can give a false positive on the member tab (it looks signed in for guests too: barcode, "Hồ sơ", coupons); the reliable signal is "Đăng xuất" on the profile screen, which the `signed_in`/`signed_out` fixtures in `tests/conftest.py` use. The cart needs a real sign-in (guests see "YÊU CẦU ĐĂNG NHẬP"), so cart tests take the `signed_in` fixture. `signed_in()` returns True if either `SIGNED_IN_MARKER` ("Đăng xuất", only on the profile screen) or `SIGNED_IN_MEMBER_MARKER` (`MembershipIconListView-Hồ sơ`, on the member tab) is visible. It still returns False for a logged-in user on any other screen. After a successful login the app lands on the profile screen, which has no cart icon, so go back to the member tab before using the cart.

**E2E flow and cart.** `ProductPage` searches (`UNIQLO_SEARCH_KEYWORD`, default "Heattech"), opens the first in-stock result and adds it to the cart. `CartPage` has no checkout helper on purpose. `tests/test_cart.py` covers the cart cases; CART_ADD_02 is skipped (the app preselects a size) and CART_05 skips without `UNIQLO_PROMO_CODE`. `tests/test_product_detail.py` covers DETAIL_01-04 and never touches the cart; DETAIL_05 is skipped because every variant of the default product is in stock. `tests/test_search.py` covers SEARCH_01-05 (it adds keywords to the app's search history and does not clear them). `tests/test_filter.py` covers FILTER_01-05 through `FilterPage` (a `ProductPage` subclass); the sheet options are plain labelled Views clicked by label, and a new search resets all filters. `tests/test_wishlist.py` covers WISH_01-05 through `WishlistPage`: it needs an empty account wishlist, signs in or out as needed, and WISH_03 is a strict xfail because the app lets signed-out users use the wishlist. `ProductPage.search()` works from both the home search bar and the magnifier icon. The cart is a WebView that can take ~10 seconds to render, and an empty cart still lists recommended products, and it first paints a stale empty view before the real lines load (so use `wait_for_items()` / `confirm_empty()`, never a single `is_empty()` right after opening), so `has_item` checks the name together with the "Màu sắc:" and "Kích cỡ:" lines. The test fails if the cart is not empty at the start, and its fixture removes only what the test added.

## Configuration and safety

- `.env` (copied from `.env.example`, gitignored) holds a dedicated test account. `UNIQLO_USERNAME` and `UNIQLO_PASSWORD` are the only required keys. Do not overwrite an existing `.env`, and keep credentials out of code and docs.
- `.env.example` defines `UNIQLO_WRONG_PASSWORD=` with no value. A blank value is used as an empty password; the derived fallback applies only when the line is removed, so set a value or delete the line.
- LOGIN_15 makes five wrong-password attempts and can lock the account. It runs only with `UNIQLO_ENABLE_LOCKOUT_TEST=true`.
- LOGIN_12 turns the emulator's network off and restores it in a `finally` block.
- Many logins in a short time made the app answer "Đã xảy ra lỗi hệ thống" once. Avoid running the whole suite repeatedly back to back.
