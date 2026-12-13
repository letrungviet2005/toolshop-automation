"""API tests for Toolshop user validation and authenticated profile access."""
import pytest


@pytest.mark.api
def test_register_empty_body_returns_422_with_field_errors(api):
    """Goal: verify server-side validation rejects empty registration payloads.
    Precondition: none.
    Expected: HTTP 422 with validation error keys for email and password."""
    response = api.post("/users/register", data={})
    assert response.status == 422, response.text()
    errors = response.json()
    assert "email" in errors and "password" in errors, errors


@pytest.mark.api
def test_users_me_with_token_returns_own_profile(api, auth_headers, test_user):
    """Goal: verify a Toolshop bearer token grants access to the user's own profile.
    Precondition: session fixture registers test_user and obtains auth_headers.
    Expected: HTTP 200 and returned email matches test_user['email']."""
    response = api.get("/users/me", headers=auth_headers)
    assert response.status == 200, response.text()
    assert response.json()["email"] == test_user["email"]
