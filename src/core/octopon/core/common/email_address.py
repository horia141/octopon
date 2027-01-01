"""An email address."""

from typing import cast

from email_validator import EmailNotValidError, ValidatedEmail, validate_email
from jupiter.framework.errors import InputValidationError
from jupiter.framework.realm.realm import (
    RealmDecoder,
    RealmThing,
    WebRealm,
)
from jupiter.framework.realm.standard import (
    PrimitiveAtomicValueDatabaseDecoder,
    PrimitiveAtomicValueDatabaseEncoder,
)
from jupiter.framework.value import AtomicValue, value


@value
class EmailAddress(AtomicValue[str]):
    """An email address."""

    the_address: str

    def __str__(self) -> str:
        """Transform this to a string version."""
        return self.the_address

    def is_same_as(self, other: "EmailAddress") -> bool:
        """Whether mail to both gets to the same person, in capitals or not."""
        return self.the_address.lower() == other.the_address.lower()


class EmailAddressDatabaseEncoder(PrimitiveAtomicValueDatabaseEncoder[EmailAddress]):
    """Encode to a database primitive."""

    def to_primitive(self, value: EmailAddress) -> str:
        """Encode to a database primitive."""
        return value.the_address


class EmailAddressDatabaseDecoder(PrimitiveAtomicValueDatabaseDecoder[EmailAddress]):
    """Decode from a database primitive."""

    def from_raw_str(self, primitive: str) -> EmailAddress:
        """Decode from a raw string."""
        email_address_str: str = primitive.strip()

        try:
            email_address_fix: ValidatedEmail = validate_email(
                email_address_str,
                check_deliverability=False,
            )
            return EmailAddress(cast(str, email_address_fix.normalized))
        except EmailNotValidError as err:
            raise InputValidationError(
                f"Invalid email address '{primitive}'",
            ) from err


class EmailAddressWebDecoder(RealmDecoder[EmailAddress, WebRealm]):
    """Decode an email address someone gives us, which has to be one that can exist.

    It is stricter than decoding from the database, so that what is there can still
    be read if this gets stricter.
    """

    def decode(self, value: RealmThing) -> EmailAddress:
        """Decode an email address from the web."""
        email_address = EmailAddressDatabaseDecoder().decode(value)
        # No top-level domain has a single letter. The DNS is not asked whether the
        # domain exists, as a slow answer would then stop people signing up.
        top_level_domain = email_address.the_address.rpartition(".")[2]
        if len(top_level_domain) == 1 and top_level_domain.isascii():
            raise InputValidationError(
                f"Invalid email address '{email_address}': "
                f"there is no '.{top_level_domain}' domain"
            )
        return email_address
