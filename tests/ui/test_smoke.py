import re

import pytest
from playwright.sync_api import expect

from pages.contact_page import ContactPage
from pages.home_page import HomePage
from pages.login_page import LoginPage


@pytest.mark.smoke
@pytest.mark.ui
def test_search_pliers_shows_only_matching_products(page):
    """Goal: search filters products by keyword.
    Precondition: the product catalog contains pliers.
    Expected: results are nonempty and every product name contains 'pliers'."""
    home = HomePage(page).open().search("pliers")
    expect(home.search_completed).to_be_visible()
    expect(home.search_caption).to_contain_text("pliers")
    expect(home.product_names.first).to_be_visible()
    names = home.product_names.all_inner_texts()
    assert names, "Search returned no products"
    assert all("pliers" in name.lower() for name in names), names


@pytest.mark.smoke
@pytest.mark.ui
def test_add_three_claw_hammers_updates_cart_badge(page):
    """Goal: adding a product uses the selected quantity.
    Precondition: Claw Hammer exists and the browser context has an empty cart.
    Expected: adding three Claw Hammers displays a cart badge of 3."""
    product = HomePage(page).open().open_product("Claw Hammer")
    expect(product.name).to_have_text("Claw Hammer")
    product.add_to_cart(quantity=3)
    expect(product.toast).to_contain_text("Product added to shopping cart")
    expect(product.cart_quantity).to_have_text("3")


@pytest.mark.smoke
@pytest.mark.ui
def test_login_nonexistent_email_shows_error(page):
    """Goal: invalid credentials are rejected.
    Precondition: nobody-here@example.com has no account.
    Expected: Invalid email or password appears and the URL ends in /auth/login."""
    login = LoginPage(page).open().login("nobody-here@example.com", "Wrong-Password-123")
    expect(login.error).to_contain_text("Invalid email or password")
    expect(page).to_have_url(re.compile(r"/auth/login$"))


@pytest.mark.smoke
@pytest.mark.ui
def test_empty_contact_form_shows_required_errors(page):
    """Goal: the contact form validates mandatory fields.
    Precondition: the contact form is open with all fields empty.
    Expected: Subject is required and Message is required are displayed."""
    contact = ContactPage(page).open().submit()
    expect(contact.errors).to_contain_text(["Subject is required", "Message is required"])
