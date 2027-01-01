"""The private keys that Apple gives, as they come out of a variable."""

import re
from typing import Final

_PEM_BODY: Final[re.Pattern[str]] = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----(.*?)-----END [A-Z ]*PRIVATE KEY-----", re.S
)


def normalized_private_key_pem(raw: str) -> str:
    r"""The key as it is in the file of Apple, whatever became of its lines in a variable.

    They can be a literal ``\n`` or a space there, and the first and last can be missing.
    """
    pem = raw.replace("\\n", "\n")
    match = _PEM_BODY.search(pem)
    body = re.sub(r"\s+", "", match.group(1) if match else pem)
    lines = [body[i : i + 64] for i in range(0, len(body), 64)]
    return "\n".join(
        ["-----BEGIN PRIVATE KEY-----", *lines, "-----END PRIVATE KEY-----", ""]
    )
