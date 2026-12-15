"""UI interactions: keyboard price slider and an external link opening a new tab."""
import re

import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage

pytestmark = [pytest.mark.ui, pytest.mark.regression]


def test_price_slider_max_20_shows_only_products_up_to_20(page):
    """Goal: limit catalog prices using the maximum price slider.
    Precondition: a fresh home page starts with the maximum price set to 100.
    Expected: four PageDown presses set 20 and the rendered response contains only prices <= 20."""
    home = HomePage(page).open()
    expected_names = home.lower_max_price(presses=4)
    expect(home.price_slider_max).to_have_attribute("aria-valuenow", "20")
    expect(home.product_names).to_have_text(expected_names)
    prices = home.prices()
    assert prices, "Expected products after lowering the maximum price"
    assert all(0 < price <= 20 for price in prices), prices


def test_footer_github_link_opens_in_new_tab(page, source_repository_url):
    """Goal: open the linked Toolshop source repository without leaving the shop.
    Precondition: the home page contains an external GitHub link in its footer.
    Expected: a distinct page opens at the Toolshop repository and the original catalog remains visible."""
    home = HomePage(page).open()
    original_url = page.url
    github_tab = home.open_github_in_new_tab()
    try:
        assert github_tab is not page
        expect(github_tab).to_have_url(
            re.compile("^" + re.escape(source_repository_url) + r"(?:[/?#].*)?$")
        )
        expect(page).to_have_url(original_url)
        expect(home.product_names.first).to_be_visible()
    finally:
        github_tab.close()
