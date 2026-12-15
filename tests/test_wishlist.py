"""Wishlist tests (CSV cases WISH_01-05).

The account's wishlist must be empty before each test. A test removes only what
it added (see `wishlist_state`). WISH_04 also puts one product in the cart, which
the shared `cart_state` fixture removes. No test presses checkout.
"""
import pytest

from uniqlo_test.pages.cart_page import CartPage
from uniqlo_test.pages.login_page import LoginPage
from uniqlo_test.pages.wishlist_page import WishlistPage


class WishlistState:
    """Records whether this test put something into the wishlist."""

    added = False


@pytest.fixture
def wishlist(driver, settings):
    return WishlistPage(driver, settings)


@pytest.fixture
def wishlist_state(wishlist):
    state = WishlistState()
    yield state
    if state.added:
        try:
            wishlist.go_to_search()
            wishlist.open_tab()
            wishlist.clear()
        except Exception as exc:
            print(f"\nWishlist cleanup failed, check the wishlist manually: {exc}")
    try:
        wishlist.go_back_until(wishlist.settings.label("ACCOUNT"), tries=8)
    except Exception:
        pass


def go_to_member_tab(login, settings):
    login.go_back_until(settings.label("ACCOUNT"), tries=8)
    login.click_text(settings.label("ACCOUNT"))


@pytest.fixture
def signed_in(driver, settings):
    """Make sure the app is signed in (the CSV cases assume it) without logging in twice."""
    login = LoginPage(driver, settings)
    go_to_member_tab(login, settings)
    if not login.signed_in(seconds=5):
        login.sign_in(settings.email, settings.password)
        assert login.signed_in(seconds=settings.timeout), "Not signed in."
    login.go_back_until(settings.label("ACCOUNT"), tries=8)


@pytest.fixture
def signed_out(driver, settings):
    login = LoginPage(driver, settings)
    go_to_member_tab(login, settings)
    if login.signed_in(seconds=5):
        login.logout()
    login.go_back_until(settings.label("ACCOUNT"), tries=8)


def require_empty_wishlist(wishlist):
    wishlist.go_to_search()
    wishlist.open_tab()
    if not wishlist.confirm_empty():
        pytest.fail("The wishlist already has items; empty it before running this test.")


def heart_first_product(wishlist, settings, wishlist_state):
    """Search, open the first in-stock product and add it to the wishlist; return its name."""
    wishlist.go_to_search()
    wishlist.search(settings.search_keyword)
    name = wishlist.open_first_available()
    wishlist.scroll_to_top()
    wishlist.tap_heart()
    wishlist_state.added = True
    wishlist.close_added_sheet()
    return name


def test_WISH_01_add_to_wishlist(wishlist, settings, wishlist_state, signed_in):
    """Hearting a product turns its heart on and lists it in the wishlist."""
    require_empty_wishlist(wishlist)

    name = heart_first_product(wishlist, settings, wishlist_state)
    assert wishlist.in_wishlist(), "The heart did not change to 'added'."

    wishlist.open_tab()
    assert wishlist.item_count() == 1, f"Expected 1 wishlist item, found {wishlist.item_count()}."
    assert wishlist.has_product(name), f"{name!r} is not in the wishlist."


def test_WISH_02_remove_from_wishlist(wishlist, settings, wishlist_state, signed_in):
    """Un-hearting an item removes it; it is gone once the tab reloads."""
    require_empty_wishlist(wishlist)
    heart_first_product(wishlist, settings, wishlist_state)

    wishlist.open_tab()
    assert wishlist.item_count() == 1
    wishlist.remove_first()

    assert wishlist.confirm_empty(), "The item is still in the wishlist after removing it."
    wishlist_state.added = False


@pytest.mark.xfail(
    strict=True,
    reason="App differs from the CSV: a signed-out user can add to the wishlist without being "
    "asked to sign in. Remove this mark if the app is meant to ask.",
)
def test_WISH_03_wishlist_when_signed_out(wishlist, settings, wishlist_state, signed_out):
    """Signed out, hearting a product asks the user to sign in (per the CSV)."""
    wishlist.go_to_search()
    wishlist.search(settings.search_keyword)
    wishlist.open_first_available()
    wishlist.scroll_to_top()
    wishlist.click_text("add_to_wishlist_button_false")
    wishlist_state.added = True  # if the app did add it, remove it again afterwards

    assert wishlist.visible("ĐĂNG NHẬP", 5) or wishlist.visible("Đăng nhập", 1), (
        "No sign-in prompt appeared; the app added the product as a guest instead."
    )


def test_WISH_04_add_to_cart_from_wishlist(driver, settings, wishlist, wishlist_state, cart_state, signed_in):
    """'THÊM VÀO GIỎ HÀNG' in the wishlist puts the product in the cart."""
    cart = CartPage(driver, settings)
    require_empty_wishlist(wishlist)
    name = heart_first_product(wishlist, settings, wishlist_state)

    wishlist.open_tab()
    wishlist.add_first_to_cart()
    cart_state.added = True
    wishlist.click_text(settings.label("VIEW_CART"))
    cart.wait_for_items()

    assert cart.item_count() == 1, f"Expected 1 cart line, found {cart.item_count()}."
    assert cart.visible(name, 2), f"{name!r} is not in the cart."


def test_WISH_05_empty_wishlist(wishlist, signed_in):
    """An empty wishlist says so."""
    wishlist.go_to_search()
    wishlist.open_tab()
    if not wishlist.confirm_empty():
        pytest.skip("The wishlist has items that this test must not remove.")

    assert wishlist.is_empty(), 'The empty-wishlist message is not shown.'
