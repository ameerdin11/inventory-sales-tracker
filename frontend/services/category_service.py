from services.api_client import api_request


def get_categories(token: str):
    return api_request("GET", "/categories", token=token)


def create_category(category: dict, token: str):
    return api_request("POST", "/categories", token=token, json=category)


def update_category(category_id: int, category: dict, token: str):
    return api_request("PUT", f"/categories/{category_id}", token=token, json=category)


def delete_category(category_id: int, token: str):
    return api_request("DELETE", f"/categories/{category_id}", token=token)