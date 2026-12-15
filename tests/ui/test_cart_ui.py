"""UI tests for shopping cart calculations and navigation."""
import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage

pytestmark = [pytest.mark.ui, pytest.mark.regression]

@pytest.mark.ui
@pytest.mark.smoke
def test_cart_line_price_equals_unit_price_times_quantity(page):
    """Goal: verify cart line total and grand total match unit price multiplied by quantity.
    Precondition: fresh browser context with an empty cart and 'Combination Pliers' in catalog.
    Expected: cart shows 1 item whose line total equals unit_price * 2 and grand total equals sum of lines."""
    product = HomePage(page).open().open_product("Combination Pliers")
    expect(product.unit_price).to_be_visible()
    unit_price = product.price()
    product.add_to_cart(quantity=2)
    expect(product.cart_quantity).to_have_text("2")
    cart = product.go_to_cart()
    expect(cart.product_titles).to_have_count(1)
    assert cart.line_totals() == [pytest.approx(unit_price * 2)]
    assert cart.total_value() == pytest.approx(sum(cart.line_totals()))


@pytest.mark.ui
def test_cart_continue_shopping_returns_to_home(page):
    """Goal: verify Continue Shopping navigates from the cart back to the product catalog.
    Precondition: fresh browser context with one 'Hammer' added to the cart.
    Expected: clicking Continue Shopping displays the home page product grid again."""
    product = HomePage(page).open().open_product("Hammer").add_to_cart()
    expect(product.cart_quantity).to_have_text("1")
    cart = product.go_to_cart()
    expect(cart.product_titles.first).to_have_text("Hammer")
    cart.continue_shopping.click()
    expect(HomePage(page).product_names.first).to_be_visible()
