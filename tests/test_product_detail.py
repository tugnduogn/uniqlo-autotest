"""Product detail tests (CSV cases DETAIL_01-05).

These tests only look at a product page: they pick colors and sizes and view
photos and reviews, but never add anything to the cart.
"""
import pytest

from uniqlo_test.pages.product_page import ProductPage


@pytest.fixture
def product(driver, settings):
    """A ProductPage already showing the first in-stock search result."""
    page = ProductPage(driver, settings)
    page.go_to_search()
    page.search(settings.search_keyword)
    assert page.result_count() >= 1, f"Search for {settings.search_keyword!r} returned no products."
    page.open_first_available()
    page.scroll_to_top()
    return page


@pytest.mark.demo
def test_DETAIL_01_view_product_detail(product, settings):
    """Name, price, rating, photos, colors, sizes and the description are all shown."""
    assert product.title(), "The product has no name."
    assert product.price(), "The product shows no price."
    assert product.rating_label(), "The product shows no rating."

    position = product.gallery_position()
    assert position is not None, "The photo counter is not shown."
    assert position == (1, position[1]) and position[1] >= 1, f"Unexpected photo counter {position}."

    assert product.option_labels("Màu đã chọn ", "Chọn màu "), "No color options."
    assert product.option_labels("Kích cỡ đã chọn ", "Chọn kích cỡ "), "No size options."

    assert product._scroll_to("Mô tả") is not None, "The description section was not found."
    assert product._scroll_to("Chi Tiết") is not None, "The details section was not found."


def test_DETAIL_02_choose_color_and_size(product, settings):
    """Picking another color and size updates the selection and keeps it in stock."""
    colors = product.option_labels("Màu đã chọn ", "Chọn màu ")
    other_colors = [c.removeprefix("Chọn màu ") for c in colors if c.startswith("Chọn màu ")]
    assert other_colors, "The product has only one color, so there is nothing to switch to."
    new_color = other_colors[0]
    product.choose_color(new_color)
    product.wait.until(lambda _: product.selected_color() == new_color)

    sizes = product.option_labels("Kích cỡ đã chọn ", "Chọn kích cỡ ")
    other_sizes = [s.removeprefix("Chọn kích cỡ ") for s in sizes if s.startswith("Chọn kích cỡ ")]
    assert other_sizes, "The product has only one size, so there is nothing to switch to."
    new_size = other_sizes[0]
    product.choose_size(new_size)
    product.wait.until(lambda _: product.selected_size() == new_size)

    assert product._scroll_to(settings.label("IN_STOCK")) is not None, (
        f"{new_color} / {new_size} should show the in-stock label."
    )


def test_DETAIL_03_view_reviews(product):
    """The review section shows the rating, the review count and a summary."""
    label = product.rating_label()
    assert label, "The product shows no rating."
    assert "trên 5 sao" in label and "lượt đánh giá" in label, f"Unexpected rating label: {label!r}"

    assert product._scroll_to("Tóm tắt đánh giá", tries=10) is not None, (
        "The review summary was not found below the product."
    )
    assert product.visible("Đánh giá", 1) or product._scroll_to("Đánh giá") is not None


@pytest.mark.demo
def test_DETAIL_04_gallery_zoom_and_swipe(product):
    """Swiping moves between photos; tapping opens a full-screen viewer; Back returns."""
    current, total = product.gallery_position()
    if total < 2:
        pytest.skip("The product has a single photo, so swiping cannot be checked.")
    assert current == 1

    product.swipe_gallery()
    product.wait.until(lambda _: (product.gallery_position() or (0, 0))[0] == 2)

    product.open_gallery_viewer()
    # The viewer shows "Loading" over the product page for a while before it takes over.
    product.wait_for(lambda: not product.on_product_page(), "the full-screen viewer to open", 40)
    # The viewer first shows "Loading"; its counter appears a moment later.
    product.wait_for(
        lambda: product.gallery_position() is not None, "the full-screen viewer's photo counter"
    )

    product.driver.back()
    product.wait.until(lambda _: product.on_product_page())
    assert product.gallery_position() is not None, "The product page did not return after closing the viewer."


@pytest.mark.skip(
    reason="Not reproducible with current data: all 24 color/size variants of the default "
    "search result (Heattech) are in stock. Needs a known sold-out product."
)
def test_DETAIL_05_sold_out_variant():
    """A sold-out size disables the add-to-cart button or shows a sold-out notice."""
