from services.api_client import api_request


def create_movement(movement: dict, token: str):
    return api_request("POST", "/stock-movements", token=token, json=movement)


def get_movements(
    token: str,
    product_id: int | None = None,
    movement_type: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
):
    params = {}
    if product_id is not None:
        params["product_id"] = product_id
    if movement_type:
        params["movement_type"] = movement_type
    if start_date:
        params["start_date"] = start_date
    if end_date:
        params["end_date"] = end_date
    return api_request("GET", "/stock-movements", token=token, params=params)