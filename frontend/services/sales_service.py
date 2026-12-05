from services.api_client import api_request


def create_sale(sale: dict, token: str):
    return api_request("POST", "/sales", token=token, json=sale)


def get_sales(
    token: str,
    product_id: int | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
):
    params = {}
    if product_id is not None:
        params["product_id"] = product_id
    if start_date:
        params["start_date"] = start_date
    if end_date:
        params["end_date"] = end_date
    return api_request("GET", "/sales", token=token, params=params)