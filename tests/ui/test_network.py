"""UI tests using page.route() to block resources and mock product API responses."""
import json
import re

import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage, PRODUCT_LIST

EMPTY_PAGE = {
    "current_page": 1,
    "data": [],
    "from": None,
    "last_page": 1,
    "per_page": 9,
    "to": None,
    "total": 0,
}


@pytest.mark.ui
def test_home_without_images_still_lists_products(page):
    """Goal: verify the home page remains usable when image resources are aborted.
    Precondition: page.route() aborts image requests before navigation.
    Expected: product names are visible and at least one image request was intercepted."""
    blocked = []

    def block_images(route):
        blocked.append(route.request.url)
        route.abort()

    page.route(re.compile(r"\.(png|jpe?g|webp|avif|svg)(\?.*)?$"), block_images)
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()
    assert blocked, "Expected at least one image request to be aborted"


@pytest.mark.ui
def test_home_with_empty_product_list_shows_no_results(page):
    """Goal: verify the empty catalog UI state when the product list API returns no items.
    Precondition: page.route() fulfills the product list endpoint with an empty page before navigation.
    Expected: 'There are no products found.' is displayed and zero product cards are rendered."""
    page.route(
        PRODUCT_LIST,
        lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body=json.dumps(EMPTY_PAGE),
        ),
    )
    home = HomePage(page).open()
    expect(home.no_results).to_have_text("There are no products found.")
    expect(home.product_names).to_have_count(0)
