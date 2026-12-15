"""API tests for Toolshop status, product listing, search, and 4xx error handling."""
import json
from pathlib import Path

import pytest

pytestmark = [pytest.mark.api, pytest.mark.regression]
KEYWORDS = json.loads(
    (Path(__file__).parents[2] / "data" / "search_keywords.json").read_text(encoding="utf-8")
)


@pytest.mark.smoke
@pytest.mark.api
def test_status_returns_toolshop(api):
    """Goal: verify the Toolshop API health endpoint responds normally.
    Precondition: API_URL points to a running Toolshop API instance.
    Expected: HTTP 200 and app_name equals Toolshop."""
    response = api.get("/status")
    assert response.status == 200, response.text()
    assert response.json()["app_name"] == "Toolshop"


@pytest.mark.api
def test_products_first_page_has_pagination_and_product_shape(api):
    """Goal: verify the JSON pagination contract and item structure of GET /products.
    Precondition: Toolshop catalog has seeded products.
    Expected: pagination keys exist, 0 < len(data) <= per_page, and each item has valid id, name, and price > 0."""
    response = api.get("/products", params={"page": 1})
    assert response.status == 200, response.text()
    body = response.json()
    for key in ("current_page", "data", "per_page", "total", "last_page"):
        assert key in body, f"missing key {key}"
    assert 0 < len(body["data"]) <= body["per_page"]
    for product in body["data"]:
        assert isinstance(product["id"], (str, int))
        assert isinstance(product["name"], str) and product["name"].strip()
        assert isinstance(product["price"], (int, float)) and product["price"] > 0


@pytest.mark.api
@pytest.mark.parametrize("case", KEYWORDS, ids=[c["keyword"] for c in KEYWORDS])
def test_search_api_returns_only_matching_names(api, case):
    """Goal: verify GET /products/search filters products by keyword from JSON data.
    Precondition: data/search_keywords.json contains valid catalog keywords.
    Expected: HTTP 200, non-empty data list, and every product name contains the expected substring."""
    response = api.get("/products/search", params={"q": case["keyword"]})
    assert response.status == 200, response.text()
    names = [p["name"] for p in response.json()["data"]]
    assert names, f"no results for {case['keyword']}"
    assert all(case["must_contain"] in name.lower() for name in names), names


@pytest.mark.api
@pytest.mark.parametrize(
    "path, expected",
    [("/users/me", 401), ("/products/does-not-exist", 404)],
    ids=["unauthorized-profile-401", "missing-product-404"],
)
def test_protected_or_missing_resource_returns_4xx(api, path, expected):
    """Goal: verify 4xx error responses for protected and nonexistent endpoints.
    Precondition: request is sent without an Authorization header.
    Expected: HTTP 401 for /users/me and HTTP 404 for a nonexistent product id."""
    response = api.get(path)
    assert response.status == expected, response.text()
