"""API tests for Toolshop user validation and authenticated profile access."""
import pytest

pytestmark = [pytest.mark.api, pytest.mark.regression]


def test_register_response_does_not_expose_password(registration_fields):
    """Goal: ensure registration does not return a password or password hash.
    Precondition: the session registers a unique account through APIRequestContext.
    Expected: the successful registration JSON has no password field."""
    assert "password" not in registration_fields, (
        f"Registration must omit password; returned keys: {registration_fields}"
    )


def test_login_with_own_account_returns_bearer_token(api, test_user):
    """Goal: verify the login API returns a usable bearer token.
    Precondition: a unique session account was registered by test_user.
    Expected: HTTP 200, token_type bearer and a nonempty string access_token."""
    response = api.post(
        "/users/login", data={"email": test_user["email"], "password": test_user["password"]}
    )
    assert response.status == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert isinstance(body["access_token"], str) and body["access_token"]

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
