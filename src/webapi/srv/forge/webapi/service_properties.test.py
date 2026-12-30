"""Tests for the settings of the server."""

from forge.webapi.service_properties import ForgeWebApiProperties


def test_has_what_it_is_given() -> None:
    """Its address, its database and its key."""
    properties = ForgeWebApiProperties("127.0.0.1", 80, "postgresql://a", "key")
    assert (properties.host, properties.port) == ("127.0.0.1", 80)
    assert properties.postgres_db_url == "postgresql://a"
    assert properties.auth_token_secret == "key"
