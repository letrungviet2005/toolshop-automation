"""UI tests for authentication validation and authenticated account access."""
import pytest
from playwright.sync_api import expect

from pages.account_page import AccountPage
from pages.login_page import LoginPage

pytestmark = [pytest.mark.ui, pytest.mark.regression]

@pytest.mark.ui
def test_login_empty_form_shows_required_errors(page):
    """Goal: verify client-side validation on the login form when submitted empty.
    Precondition: login page is open with empty email and password fields.
    Expected: 'Email is required' and 'Password is required' error messages are displayed."""
    login = LoginPage(page).open()
    login.submit_button.click()
    expect(login.email_error).to_have_text("Email is required")
    expect(login.password_error).to_have_text("Password is required")


@pytest.mark.ui
def test_logged_in_account_page_shows_user_menu(logged_in_page):
    """Goal: verify an authenticated session via storage_state can open the account page directly.
    Precondition: logged_in_page fixture reuses auth_state saved from a fresh test_user login.
    Expected: account page displays title 'My account' and user menu contains 'QA Bot'."""
    account = AccountPage(logged_in_page).open()
    expect(account.title).to_have_text("My account")
    expect(account.nav_menu).to_contain_text("QA Bot")
