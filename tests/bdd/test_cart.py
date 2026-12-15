"""BDD: search a product, add its quantity and verify the cart arithmetic."""
import pytest
from playwright.sync_api import expect
from pytest_bdd import given, parsers, scenarios, then, when

from pages.home_page import HomePage

pytestmark = [pytest.mark.bdd, pytest.mark.ui, pytest.mark.regression]

scenarios("cart.feature")


@given("I am on the home page with an empty cart", target_fixture="home")
def home(page):
    """A new browser context gives each Examples row its own empty cart."""
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()
    return home


@when(parsers.parse('I search for "{keyword}"'))
def search(home, keyword):
    home.search(keyword)
    expect(home.search_completed).to_be_visible()
    expect(home.search_caption).to_contain_text(keyword)


@when(parsers.parse('I open the product "{product}"'), target_fixture="product_page")
def open_product(home, product):
    product_page = home.open_product(product)
    expect(product_page.name).to_have_text(product)
    return product_page


@when(parsers.parse("I add the product with quantity {quantity:d}"), target_fixture="unit_price")
def add_product(product_page, quantity):
    unit_price = product_page.price()
    product_page.add_to_cart(quantity=quantity)
    expect(product_page.cart_quantity).to_have_text(str(quantity))
    return unit_price


@when("I view the cart", target_fixture="cart")
def view_cart(product_page):
    return product_page.go_to_cart()


@then(parsers.parse('the cart contains "{product}" with quantity {quantity:d}'))
def cart_contents(cart, product, quantity):
    expect(cart.product_titles).to_have_count(1)
    expect(cart.product_titles).to_have_text([product])
    expect(cart.quantities).to_have_value(str(quantity))


@then(parsers.parse("its line price equals the unit price times {quantity:d}"))
def line_price(cart, unit_price, quantity):
    assert cart.line_totals() == [pytest.approx(unit_price * quantity)]


@then("the cart total equals the sum of its line prices")
def total_price(cart):
    assert cart.total_value() == pytest.approx(sum(cart.line_totals()))
