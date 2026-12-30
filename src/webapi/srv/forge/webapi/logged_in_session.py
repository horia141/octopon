"""Who a request is from, if that has to be somebody."""

from fastapi import HTTPException, Request
from forge.webapi.guest_session import guest_session
from jupiter.framework.use_case import LoggedInSession
from starlette.status import HTTP_401_UNAUTHORIZED


def logged_in_session(request: Request, version: str) -> LoggedInSession:
    """The session of somebody who is signed in. Others are refused."""
    guest = guest_session(request, version)
    if guest.auth_token_ext is None:
        raise HTTPException(
            status_code=HTTP_401_UNAUTHORIZED,
            detail="Not signed in",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return LoggedInSession(
        component_properties=guest.component_properties,
        trace_id=guest.trace_id,
        auth_token_ext=guest.auth_token_ext,
    )
