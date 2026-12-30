"""Reading the settings of the server from the environment."""

from typing import Final

from forge.core.env import Env
from forge.core.required_variable import required_variable
from forge.webapi.service_properties import ForgeWebApiProperties

_FAKE_KEY: Final[str] = "FAKEFAKE"


def build_service_properties(env: Env) -> ForgeWebApiProperties:
    """What the environment says, once the config files are read into it."""
    auth_token_secret = required_variable("AUTH_TOKEN_SECRET")
    # That one is in git, so with it anybody could sign in as anybody.
    if env.is_live and auth_token_secret == _FAKE_KEY:
        raise ValueError(f"AUTH_TOKEN_SECRET has to be a real key in {env.value}")
    return ForgeWebApiProperties(
        host=required_variable("HOST"),
        port=int(required_variable("PORT")),
        postgres_db_url=required_variable("POSTGRES_DB_URL"),
        auth_token_secret=auth_token_secret,
    )
