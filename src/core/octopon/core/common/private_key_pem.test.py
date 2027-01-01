"""Tests for the private keys that Apple gives."""

from typing import Final

import pytest
from octopon.core.common.private_key_pem import normalized_private_key_pem

_BODY: Final[list[str]] = ["a" * 64, "b" * 64, "c="]
_PEM: Final[str] = "\n".join(
    ["-----BEGIN PRIVATE KEY-----", *_BODY, "-----END PRIVATE KEY-----", ""]
)


@pytest.mark.parametrize(
    "raw",
    [
        _PEM,
        _PEM.replace("\n", "\\n"),
        _PEM.replace("\n", " "),
        _PEM.replace("\n", "\r\n"),
        "".join(_BODY),
    ],
    ids=["as-it-is", "written-out", "spaces", "windows", "only-the-middle"],
)
def test_it_is_as_in_the_file_again(raw: str) -> None:
    """Whatever a variable made of its lines."""
    assert normalized_private_key_pem(raw) == _PEM
