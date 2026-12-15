"""Cart tests (CSV cases CART_ADD_01-03 and CART_01-05).

The cart needs a signed-in account (signed out, the app shows "YÊU CẦU ĐĂNG NHẬP"), so
every test takes the `signed_in` fixture from conftest.py.

None of these tests presses checkout or creates an order. They leave the account
as they found it: the cart must be empty before each test, and each test removes
only what it added (see the `cart_state` fixture in conftest.py).
"""
import pytest

from uniqlo_test.pages.cart_page import CartPage
from uniqlo_test.pages.product_page import ProductPage


@pytest.fixture
def pages(driver, settings):
    return ProductPage(driver, settings), CartPage(driver, settings)


def start_with_empty_cart(cart, settings):
    """Reach the cart from wherever the last test stopped; fail if it holds items."""
    assert cart.go_back_until(settings.label("CART_BUTTON")), "Could not reach the cart icon."
    cart.open_cart()
    if not cart.confirm_empty():
        pytest.fail("The cart already has items; empty it before running this test.")
    assert cart.go_back_until(settings.label("SEARCH_BUTTON")), "Could not leave the cart."


def add_product(products, settings, cart_state):
    """Search, pick an in-stock product and add it once; return (name, color, size)."""
    variant = products.find_in_stock_product(settings.search_keyword)
    products.add_to_cart()
    cart_state.added = True
    return variant


@pytest.mark.demo
def test_CART_ADD_01_add_product_success(pages, settings, cart_state, signed_in):
    """The product appears in the cart with the chosen color/size and quantity 1."""
    products, cart = pages
    start_with_empty_cart(cart, settings)

    name, color, size = add_product(products, settings, cart_state)
    products.open_cart_from_sheet()
    cart.wait_for_items()

    assert cart.has_item(name, color, size), (
        f"Cart does not show {name!r} in {color!r} / {size!r}."
    )
    assert cart.item_count() == 1, f"Expected 1 cart line, found {cart.item_count()}."
    assert cart.quantity() == 1, f"Expected quantity 1, found {cart.quantity()}."


@pytest.mark.skip(
    reason="Not reproducible: the app preselects the first color and size (M), and "
    "tapping the selected size does not clear it, so 'no size chosen' cannot be reached."
)
def test_CART_ADD_02_add_without_size():
    """Add to cart without choosing a size -> the app asks for one."""


def test_CART_ADD_03_add_same_product_twice(pages, settings, cart_state, signed_in):
    """Adding the same variant twice raises the quantity to 2 on a single line."""
    products, cart = pages
    start_with_empty_cart(cart, settings)

    name, color, size = add_product(products, settings, cart_state)
    products.close_added_sheet()
    products.add_to_cart()
    products.open_cart_from_sheet()
    cart.wait_for_items()

    assert cart.item_count() == 1, f"Expected one merged line, found {cart.item_count()}."
    assert cart.has_item(name, color, size), (
        f"Cart does not show {name!r} in {color!r} / {size!r}."
    )
    cart.wait_for(lambda: cart.quantity() == 2, "quantity 2 after adding twice")
    cart.wait_totals_match(2)


def test_CART_01_view_cart(pages, settings, cart_state, signed_in):
    """The cart shows the product, quantity, unit price and a matching total."""
    products, cart = pages
    start_with_empty_cart(cart, settings)

    name, color, size = add_product(products, settings, cart_state)
    products.open_cart_from_sheet()
    cart.wait_for_items()

    assert cart.has_item(name, color, size), (
        f"Cart does not show {name!r} in {color!r} / {size!r}."
    )
    assert cart.quantity() == 1
    assert cart.unit_price() > 0, "The cart shows no price."
    cart.wait_totals_match(1)


@pytest.mark.demo
def test_CART_02_update_quantity(pages, settings, cart_state, signed_in):
    """Raising and lowering the quantity updates the totals accordingly."""
    products, cart = pages
    start_with_empty_cart(cart, settings)

    add_product(products, settings, cart_state)
    products.open_cart_from_sheet()
    cart.wait_for_items()
    cart.wait_totals_match(1)

    cart.increase_quantity()
    cart.wait_totals_match(2)

    cart.decrease_quantity()
    cart.wait_totals_match(1)


def test_CART_03_remove_product(pages, settings, cart_state, signed_in):
    """Removing the only product (after confirming) leaves the cart empty."""
    products, cart = pages
    start_with_empty_cart(cart, settings)

    add_product(products, settings, cart_state)
    products.open_cart_from_sheet()
    cart.wait_for_items()
    assert cart.item_count() == 1

    cart.remove_first_item()
    assert cart.confirm_empty(), "Cart is not empty after removing the product."
    cart_state.added = False


def test_CART_04_empty_cart(pages, settings, cart_state, signed_in):
    """An empty cart says so and offers no checkout button.

    The CSV also expects a 'continue shopping' button; this app instead shows a
    purchase-history link and recommended products, so that part is not asserted.
    """
    _, cart = pages
    assert cart.go_back_until(settings.label("CART_BUTTON")), "Could not reach the cart icon."
    cart.open_cart()

    if not cart.confirm_empty():
        pytest.fail("The cart already has items; empty it before running this test.")
    assert cart.item_count() == 0
    assert not cart.visible("THANH TOÁN"), "An empty cart should not offer checkout."


def test_CART_05_apply_coupon(pages, settings, cart_state, signed_in):
    """The coupon dialog opens; with UNIQLO_PROMO_CODE set, the code lowers the total."""
    products, cart = pages
    start_with_empty_cart(cart, settings)

    add_product(products, settings, cart_state)
    products.open_cart_from_sheet()
    cart.wait_for_items()
    cart.wait_totals_match(1)
    total_before = cart.grand_total()

    cart.open_coupon_dialog()
    assert cart.coupon_dialog_open(), "The coupon dialog did not open."

    if not settings.promo_code:
        cart.close_coupon_dialog()
        pytest.skip("UNIQLO_PROMO_CODE is not set; only opening the dialog was checked.")

    cart.apply_coupon(settings.promo_code)
    cart.click_text(settings.label("COUPON_APPLY"))
    cart.wait_for(lambda: cart.grand_total() < total_before, "a lower total after the coupon")
