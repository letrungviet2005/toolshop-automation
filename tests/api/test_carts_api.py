"""API tests for Toolshop cart creation and item persistence."""
import pytest

pytestmark = [pytest.mark.api, pytest.mark.regression]

@pytest.fixture
def new_cart(api):
    """Create a fresh cart via POST /carts and return its identifier."""
    response = api.post("/carts")
    assert response.status == 201, response.text()
    return response.json()["id"]


@pytest.mark.api
def test_cart_add_product_quantity_two_is_stored(api, new_cart):
    """Goal: verify adding a product to a cart via POST is persisted when read back via GET.
    Precondition: new_cart fixture creates an empty cart and catalog has at least one product.
    Expected: GET /carts/{id} returns 1 item with quantity 2 and matching product_id."""
    product = api.get("/products", params={"page": 1}).json()["data"][0]
    added = api.post(f"/carts/{new_cart}", data={"product_id": product["id"], "quantity": 2})
    assert added.ok, added.text()
    items = api.get(f"/carts/{new_cart}").json()["cart_items"]
    assert len(items) == 1
    assert items[0]["quantity"] == 2
    assert str(items[0]["product_id"]) == str(product["id"])
