from services.api_client import api_request


def register_user(user: dict):
    return api_request("POST", "/auth/register", json=user)


def login_user(user: dict):
    return api_request("POST", "/auth/login", json=user)


def get_profile(token: str):
    return api_request("GET", "/auth/me", token=token)