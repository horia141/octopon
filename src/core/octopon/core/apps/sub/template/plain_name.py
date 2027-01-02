"""The name of an app for where only a plain one will do."""

import keyword
import re
import sys
import unicodedata
from collections.abc import Callable
from typing import Final

from jupiter.framework.realm.realm import only_in_realm
from jupiter.framework.value import CompositeValue, value
from octopon.core.apps.name import AppName

# Long enough to be recognised, and short enough for a line of code.
_MAX_LENGTH: Final[int] = 40
# Python finds these first, so nothing else can have their name.
_TAKEN_IN_PYTHON: Final[frozenset[str]] = frozenset(
    {*keyword.kwlist, *sys.stdlib_module_names, "test"}
)


@value
@only_in_realm()
class PlainAppName(CompositeValue):
    """The name of an app for where only a plain one will do, such as that of a command."""

    # Small letters, digits and dashes, starting with a letter.
    slug: str

    @staticmethod
    def from_name(
        name: AppName, is_taken: Callable[[str], bool] = lambda slug: False
    ) -> "PlainAppName":
        """What is left of a name, as in `cafe-nr-5` of `Café Nr. 5!`.

        It starts with `app` if it would not start with a letter, and if something that the
        app uses has that name already.
        """
        # Takes letters apart from what is on top of them, which is then left out.
        letters = unicodedata.normalize("NFKD", name.the_name.casefold())
        plain = "".join(it for it in letters if not unicodedata.combining(it))
        slug = re.sub(r"[^a-z0-9]+", "-", plain).strip("-")
        if (
            not slug[:1].isalpha()
            or slug.replace("-", "_") in _TAKEN_IN_PYTHON
            or is_taken(slug)
        ):
            slug = f"app-{slug}"
        return PlainAppName(slug=slug[:_MAX_LENGTH].strip("-"))

    @property
    def package(self) -> str:
        """The same for a Python package, where a dash would be a minus."""
        return self.slug.replace("-", "_")
