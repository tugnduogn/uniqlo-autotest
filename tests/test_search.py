"""Search tests (CSV cases SEARCH_01-05).

Searching adds the keyword to the app's search history; nothing else on the
account changes, and the cart is never touched.
"""
import pytest

from uniqlo_test.pages.product_page import ProductPage


@pytest.fixture
def products(driver, settings):
    page = ProductPage(driver, settings)
    page.go_to_search()
    return page


@pytest.mark.demo
def test_SEARCH_01_valid_keyword(products, settings):
    """A real keyword lists matching products, each with a name and a price.

    The app exposes each tile as one text (name + price); the photo has no node of
    its own, so it is not asserted separately.
    """
    keyword = settings.search_keyword
    products.submit_search(keyword)
    assert products.wait_results_or_empty() == "results", f"No products found for {keyword!r}."

    total = products.result_total()
    assert total is not None and total > 0, f"The result count label reads {total!r}."

    tiles = products.tile_descriptions()
    assert tiles, "No product tiles are on screen."
    assert all("VND" in tile for tile in tiles), f"A tile shows no price: {tiles}"
    assert any(keyword.lower() in tile.lower() for tile in tiles), (
        f"None of the first results mentions {keyword!r}: {tiles}"
    )


@pytest.mark.demo
def test_SEARCH_02_no_results(products):
    """A nonsense keyword shows the 'no results' message and alternatives."""
    keyword = "xyzabc123"
    products.submit_search(keyword)
    assert products.wait_results_or_empty() == "empty", "Expected the 'no results' message."

    assert products.result_total() == 0, f"The result count label reads {products.result_total()!r}."
    assert products.result_count() == 0
    # The app offers other ways to find something, including browsing by category.
    assert products.visible("Tìm theo danh mục", 2), "No 'search by category' suggestion is shown."


def test_SEARCH_03_empty_search(products):
    """Submitting an empty box runs no search and stays on the suggestions page."""
    products.submit_search("")

    assert products.on_search_page(), "The app left the search start page."
    assert products.result_count() == 0, "An empty search listed products."
    assert products.result_total() is None, "An empty search showed a result count."


def test_SEARCH_04_special_characters(products):
    """Special characters are handled safely: no crash, a normal 'no results' page."""
    products.submit_search("@#$%")

    assert products.wait_results_or_empty() == "empty"
    assert products.result_total() == 0
    assert products.driver.current_package == products.settings.app_package, "The app crashed."


def test_SEARCH_05_search_history(products, settings):
    """A keyword searched before is listed in the history and searches again when tapped."""
    keyword = settings.search_keyword
    products.search(keyword)

    products.go_to_search()
    products.open_search()
    assert products.on_search_page(), "The search start page did not open."
    assert keyword in products.history_keywords(), (
        f"{keyword!r} is not in the search history: {products.history_keywords()}"
    )

    products.open_history_item(keyword)
    assert products.wait_results_or_empty() == "results", "Tapping the history entry found nothing."
    assert (products.result_total() or 0) > 0
