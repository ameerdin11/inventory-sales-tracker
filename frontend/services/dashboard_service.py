from services.api_client import api_request


def get_dashboard(token: str):
    return api_request("GET", "/dashboard", token=token)