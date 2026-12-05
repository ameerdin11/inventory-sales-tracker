from services.api_client import api_request


def get_suppliers(token: str):
    return api_request("GET", "/suppliers", token=token)


def create_supplier(supplier: dict, token: str):
    return api_request("POST", "/suppliers", token=token, json=supplier)


def update_supplier(supplier_id: int, supplier: dict, token: str):
    return api_request("PUT", f"/suppliers/{supplier_id}", token=token, json=supplier)


def delete_supplier(supplier_id: int, token: str):
    return api_request("DELETE", f"/suppliers/{supplier_id}", token=token)