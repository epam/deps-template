from http import HTTPStatus
from typing import Any, Dict, Optional

from dependency_injector.wiring import Provide, inject
from fastapi import Request

from deps_template.extras.auth.deps_auth import DepsAuthService
from deps_template.extras.auth.exceptions import (
    DepsAuthError,
    EmptyAuthorizationHeader,
    InvalidAuthorizationHeaderFormat,
    InvalidJWTError,
)
from deps_template.infrastructure.access_management.context_vars import user

from .exceptions import AuthError

__all__ = ["set_user_from_jwt", "get_current_user_tenant"]

PUBLIC_ENDPOINTS = (
    "/api/template/v1/docs",
    "/api/template/debug/500",
    "/api/template/healthcheck",
    "/api/template/v1/service-info/version",
    "/favicon.ico",
    "/api/template/v1/openapi.json",
)


@inject
def set_user_from_jwt(
    request: Request,
    auth_service: DepsAuthService = Provide["deps_auth_service"],
) -> None:
    if request.url.path in PUBLIC_ENDPOINTS:
        return

    try:
        user_credentials = auth_service.authorize(request.headers)
        _validate_user_organisation(user_credentials)
        user.set(user_credentials)
    except (EmptyAuthorizationHeader, InvalidAuthorizationHeaderFormat) as e:
        raise AuthError(
            detail=str(e),
            status_code=HTTPStatus.UNAUTHORIZED,
        )
    except InvalidJWTError:
        raise AuthError(
            detail="Invalid JWT",
            status_code=HTTPStatus.UNAUTHORIZED,
        )
    except DepsAuthError as e:
        raise AuthError(
            detail=str(e),
            status_code=HTTPStatus.INTERNAL_SERVER_ERROR,
        )


def _validate_user_organisation(decoded_token: Dict[str, Any]) -> None:
    if not decoded_token.get("organisation"):
        raise AuthError(
            detail="User without organisation.",
            status_code=HTTPStatus.FORBIDDEN,
        )


def get_current_user_tenant() -> str:
    current_user = user.get(None)

    return get_user_tenant(current_user)


@inject
def get_user_tenant(
    user_object: Optional[Dict[str, Any]],
    default_tenant: str = Provide["config.authentication.default_organisation"],
) -> str:
    if user_object is None:
        return default_tenant

    return user_object["organisation"]
