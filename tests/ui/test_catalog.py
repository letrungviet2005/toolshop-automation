"""UI tests for catalog search, sorting, category filtering, and product details."""
import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage

pytestmark = [pytest.mark.ui, pytest.mark.regression]

@pytest.mark.ui
def test_search_unknown_keyword_shows_no_results_message(page):
    """Goal: verify empty search state when no product matches the query.
    Precondition: home page is loaded and 'zzz-no-such-tool' matches no catalog items.
    Expected: 'There are no products found.' is shown and zero product cards appear."""
    home = HomePage(page).open().search("zzz-no-such-tool")
    expect(home.no_results).to_have_text("There are no products found.")
    expect(home.product_names).to_have_count(0)


@pytest.mark.ui
@pytest.mark.parametrize("order", ["price,asc", "price,desc"])
def test_sort_by_price_orders_products(page, order):
    """Goal: verify product sorting by price in ascending and descending order.
    Precondition: home page displays multiple products with numeric prices.
    Expected: displayed product prices are ordered according to the selected sort direction."""
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()
    home.sort_by(order)
    expect(home.sorting_completed).to_be_visible()
    prices = home.prices()
    assert prices, "Expected non-empty product price list after sorting"
    assert prices == sorted(prices, reverse=order.endswith("desc")), prices


@pytest.mark.ui
@pytest.mark.smoke
def test_filter_category_hammer_shows_matching_products(page):
    """Goal: verify category filtering narrows the catalog to Hammer products.
    Precondition: home page is loaded and the Hammer category exists in the sidebar.
    Expected: filtered product list is non-empty and every displayed product name contains 'hammer'."""
    home = HomePage(page).open().filter_by_category("Hammer")
    expect(home.filter_completed).to_be_visible()
    expect(home.product_names.first).to_be_visible()
    names = home.product_names.all_inner_texts()
    assert names, "Hammer filter returned no products"
    assert all("hammer" in name.lower() for name in names), names


def test_catalogue_next_page_shows_other_products(page):
    """Goal: navigate to the next catalogue page without depending on product IDs.
    Precondition: the seeded catalogue has more than one page.
    Expected: the next page renders its response and differs from the first page."""
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()
    first_page_names = home.product_names.all_inner_texts()
    expected_names = home.go_to_next_page().last_page_names
    expect(home.product_names).to_have_text(expected_names)
    assert expected_names and expected_names != first_page_names


@pytest.mark.ui
def test_product_detail_displays_matching_name_and_price(page):
    """Goal: verify opening a product card displays the same name and unit price on the detail page.
    Precondition: home page lists at least one product with visible name and price.
    Expected: product detail page shows the exact name and unit price clicked from the catalog."""
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()
    expected_name = home.product_names.first.inner_text().strip()
    expected_price = home.product_prices.first.inner_text().strip().lstrip("$")
    product = home.open_product(expected_name)
    expect(product.name).to_have_text(expected_name)
    expect(product.unit_price).to_have_text(expected_price)


@pytest.mark.ui
def test_header_displays_contact_and_search_labels(page):
    """Goal: verify navigation Contact link and Search button display accurate labels.
    Precondition: home page is loaded.
    Expected: navigation link text is 'Contact' and search button text is 'Search'."""
    home = HomePage(page).open()
    expect(home.nav_contact).to_have_text("Contact")
    expect(home.search_button).to_have_text("Search")
