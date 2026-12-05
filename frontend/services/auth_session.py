from datetime import datetime, timezone

import jwt


AUTH_TOKEN_COOKIE = "inventory_access_token"


def get_saved_access_token(cookie_manager) -> str | None:
    token = cookie_manager.get(cookie=AUTH_TOKEN_COOKIE)
    return token if isinstance(token, str) else None


def save_access_token(cookie_manager, token: str) -> None:
    claims = jwt.decode(
        token,
        options={"verify_signature": False, "verify_exp": False},
    )
    expires_at = datetime.fromtimestamp(claims["exp"], tz=timezone.utc)
    cookie_manager.set(
        AUTH_TOKEN_COOKIE,
        token,
        expires_at=expires_at,
        same_site="strict",
    )


def clear_saved_access_token(cookie_manager) -> bool:
    if not get_saved_access_token(cookie_manager):
        return False

    cookie_manager.delete(AUTH_TOKEN_COOKIE)
    return True
