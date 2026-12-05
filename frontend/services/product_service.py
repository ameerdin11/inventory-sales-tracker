from services.api_client import api_request


def get_products(
    token: str,
    search: str | None = None,
    category_id: int | None = None,
    supplier_id: int | None = None,
):
    params = {}
    if search:
        params["search"] = search
    if category_id is not None:
        params["category_id"] = category_id
    if supplier_id is not None:
        params["supplier_id"] = supplier_id
    return api_request("GET", "/products", token=token, params=params)


def get_low_stock_products(token: str):
    return api_request("GET", "/products/low-stock", token=token)


def create_product(product: dict, token: str):
    return api_request("POST", "/products", token=token, json=product)


def update_product(product_id: int, product: dict, token: str):
    return api_request("PUT", f"/products/{product_id}", token=token, json=product)


def delete_product(product_id: int, token: str):
    return api_request("DELETE", f"/products/{product_id}", token=token)