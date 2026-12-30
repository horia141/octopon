"""Who a request is from, if that does not matter."""

from fastapi import Request
from forge.core.component_properties import ForgeComponentProperties
from jupiter.framework.auth.auth_token_ext import AuthTokenExt
from jupiter.framework.base.trace_id import TRACE_ID_HEADER, TraceId
from jupiter.framework.use_case import GuestSession


def guest_session(request: Request, version: str) -> GuestSession:
    """The session of somebody who may be signed in, or not."""
    scheme, _, token = request.headers.get("Authorization", "").partition(" ")
    return GuestSession(
        component_properties=ForgeComponentProperties("webapi", version),
        trace_id=TraceId.from_header_or_new(request.headers.get(TRACE_ID_HEADER)),
        auth_token_ext=(
            AuthTokenExt(token) if scheme.lower() == "bearer" and token else None
        ),
    )
