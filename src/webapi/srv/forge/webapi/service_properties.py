"""The settings of the server."""

from dataclasses import dataclass

from jupiter.framework.service_properties import ServiceProperties


@dataclass(frozen=True)
class ForgeWebApiProperties(ServiceProperties):
    """The settings that only the server has."""

    host: str
    port: int
    postgres_db_url: str
    auth_token_secret: str
