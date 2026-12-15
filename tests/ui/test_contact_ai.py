"""Reviewed contact form validation tests using ContactPage and exact assertions."""
import pytest
from playwright.sync_api import expect

from pages.contact_page import ContactPage

pytestmark = [pytest.mark.ui, pytest.mark.regression]

@pytest.mark.ui
def test_contact_without_subject_shows_error(page):
    """Goal: verify submitting the contact form without choosing a subject displays the required error.
    Precondition: contact page is open and all other mandatory fields are filled.
    Expected: validation error list contains 'Subject is required'."""
    contact = ContactPage(page).open()
    contact.first_name.fill("Minh")
    contact.last_name.fill("An")
    contact.email.fill("minh.an@example.com")
    contact.message.fill("This is a validation check message with more than fifty characters.")
    contact.submit()
    expect(contact.errors).to_have_text(["Subject is required"])


@pytest.mark.ui
def test_contact_non_empty_attachment_shows_error(page, tmp_path):
    """Goal: verify attaching a non-empty text file is rejected by Toolshop validation.
    Precondition: temporary non-empty .txt file created via pytest tmp_path.
    Expected: submitting the form displays 'File should be empty.'."""
    sample = tmp_path / "note.txt"
    sample.write_text("non-empty content", encoding="utf-8")
    contact = ContactPage(page).open()
    contact.fill_form(
        first="Minh",
        last="An",
        email="minh.an@example.com",
        subject="webmaster",
        message="This is a validation check message with more than fifty characters.",
    )
    contact.attach(sample).submit()
    expect(contact.errors).to_have_text(["File should be empty."])
