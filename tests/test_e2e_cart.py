import pytest

from uniqlo_test.pages.cart_page import CartPage
from uniqlo_test.pages.login_page import LoginPage
from uniqlo_test.pages.product_page import ProductPage


class CartState:
    """Records whether this test put something into the cart."""

    added = False


@pytest.fixture
def cart_state(driver, settings):
    state = CartState()
    yield state
    # Only remove what this test added; never touch a cart it did not fill.
    if not state.added:
        return
    try:
        cart = CartPage(driver, settings)
        cart.go_back_until(settings.label("CART_BUTTON"))
        cart.open_cart()
        cart.clear()
    except Exception as exc:
        print(f"\nCart cleanup failed, check the cart manually: {exc}")


@pytest.mark.demo
def test_E2E_01_login_cart_logout(driver, settings, cart_state):
    """Login, add one product to the cart, check it, remove it, log out. No checkout."""
    login = LoginPage(driver, settings)
    products = ProductPage(driver, settings)
    cart = CartPage(driver, settings)

    # 1. Sign in
    login.sign_in(settings.email, settings.password)
    assert login.signed_in(seconds=settings.timeout), "Not signed in after login."

    # Login lands on the profile screen, which has no cart icon; go back to the tab.
    assert cart.go_back_until(settings.label("CART_BUTTON")), "Could not leave the profile screen."

    # Precondition: leave any pre-existing cart contents alone.
    cart.open_cart()
    if not cart.is_empty():
        pytest.fail("The cart already has items; empty it before running this test.")
    assert cart.go_back_until(settings.label("SEARCH_BUTTON")), "Could not leave the cart."

    # 2-3. Search and open the first in-stock product
    products.search(settings.search_keyword)
    assert products.result_count() >= 1, "Search returned no products."
    name = products.open_first_available()
    assert name, "Product page has no title."

    # 4-5. Pick color/size, add to cart, open the cart
    color, size = products.select_available_variant()
    products.add_to_cart()
    cart_state.added = True
    products.open_cart_from_sheet()
    cart.wait_loaded()
    assert cart.has_item(name, color, size), (
        f"Cart does not show {name!r} in {color!r} / {size!r}."
    )
    assert cart.item_count() == 1, f"Expected 1 cart line, found {cart.item_count()}."

    # 6. Remove it
    cart.remove_first_item()
    assert cart.is_empty(), "Cart is not empty after removing the product."
    cart_state.added = False

    # 7. Log out
    assert cart.go_back_until(settings.label("ACCOUNT")), "Could not reach the account tab."
    login.logout()
