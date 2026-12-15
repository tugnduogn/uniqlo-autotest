"""Filter and sort tests (CSV cases FILTER_01-05) on the search result list.

A fresh search resets every filter and the sort order, so each test starts from
the full list. The tests only read product pages; the cart is never touched.
"""
import pytest

from uniqlo_test.pages.filter_page import FilterPage


@pytest.fixture
def results(driver, settings):
    """A FilterPage showing the unfiltered results for the search keyword."""
    page = FilterPage(driver, settings)
    page.go_to_search()
    page.search(settings.search_keyword)
    page.baseline = page.result_total()
    assert page.baseline and page.baseline > 1, f"Too few results to filter: {page.baseline!r}."
    return page


@pytest.mark.demo
def test_FILTER_01_filter_by_gender_category(results):
    """Ticking NAM keeps only men's products."""
    results.open_filter()
    results.expand("Giới tính")
    results.tick("NAM")
    results.apply_filter()

    total = results.result_total()
    assert 0 < total < results.baseline, f"Expected fewer than {results.baseline}, got {total}."

    results.open_first_available()
    assert "NAM" in results.size_heading().upper(), (
        f"The first result is not a men's product: {results.size_heading()!r}"
    )


def test_FILTER_02_filter_by_size(results):
    """Ticking size M keeps only products that come in M."""
    results.open_filter()
    results.expand("Kích cỡ")
    results.show_more_options()
    results.tick("M")
    results.apply_filter()

    total = results.result_total()
    assert 0 < total <= results.baseline, f"Unexpected result count {total}."

    results.open_first_available()
    sizes = results.option_labels("Kích cỡ đã chọn ", "Chọn kích cỡ ")
    assert any(label.endswith(" M") for label in sizes), f"The first result has no size M: {sizes}"


def test_FILTER_03_filter_by_price_range(results):
    """Narrowing the price slider keeps only products inside the chosen range."""
    results.open_filter()
    results.open_price_section()
    before = results.footer_count()

    results.drag_price_handle(0, 300)
    results.drag_price_handle(1, -300)
    results.wait_for(lambda: results.footer_count() != before, "the count to change after moving the sliders")
    low, high = results.price_range()
    assert low > 0 or high is not None, "The sliders did not move."
    results.apply_filter()

    total = results.result_total()
    assert 0 < total < results.baseline, f"Expected fewer than {results.baseline}, got {total}."
    prices = results.listed_prices(screens=2)
    assert prices, "No prices could be read from the list."
    outside = [p for p in prices if p < low or (high is not None and p > high)]
    assert not outside, f"Prices outside {low}-{high}: {outside}"


@pytest.mark.demo
def test_FILTER_04_sort_by_price(results):
    """'Từ thấp đến cao' puts cheaper products first and 'Từ cao đến thấp' the reverse."""
    default_prices = results.listed_prices()
    assert len(set(default_prices)) > 1, "The default list has a single price; sorting cannot be seen."

    results.choose_sort("Từ thấp đến cao")
    ascending = results.listed_prices()
    assert ascending == sorted(ascending), f"Not in ascending order: {ascending}"
    assert ascending[0] <= min(default_prices), (
        f"The cheapest listed ({ascending[0]}) is not the cheapest seen by default ({min(default_prices)})."
    )

    results.choose_sort("Từ cao đến thấp")
    descending = results.listed_prices()
    assert descending == sorted(descending, reverse=True), f"Not in descending order: {descending}"
    assert descending[0] >= max(default_prices), (
        f"The dearest listed ({descending[0]}) is below the dearest seen by default ({max(default_prices)})."
    )
    assert descending[0] > ascending[0]


def test_FILTER_05_clear_filters(results):
    """'Xóa tất cả' removes the filters and the full list returns."""
    results.open_filter()
    results.expand("Giới tính")
    results.tick("NAM")
    results.apply_filter()
    assert results.result_total() < results.baseline

    results.open_filter()
    assert results.filters_in_use(), "The sheet does not show the active filter."
    results.clear_all()
    results.apply_filter()

    assert results.result_total() == results.baseline, (
        f"Expected the full list ({results.baseline}) after clearing, got {results.result_total()}."
    )
