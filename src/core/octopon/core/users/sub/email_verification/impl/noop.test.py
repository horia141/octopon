"""Tests for the no-op email sender."""

import asyncio

import pytest
from octopon.core.common.email_address import EmailAddress
from octopon.core.env import Env
from octopon.core.users.sub.email_verification.impl.noop import NoOpEmailSender
from octopon.core.users.sub.email_verification.verification_code_plain import (
    VerificationCodePlain,
)

_CODE = VerificationCodePlain("123456")


def test_a_local_instance_prints_the_code_instead_of_sending_it(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """In a box, with the address it was for, cut if it does not fit."""
    long = "ada." * 20 + "@example.com"

    asyncio.run(
        NoOpEmailSender(Env.LOCAL).send_email(EmailAddress("ada@example.com"), _CODE)
    )
    asyncio.run(NoOpEmailSender(Env.LOCAL).send_email(EmailAddress(long), _CODE))

    printed = capsys.readouterr().out
    assert "To:   ada@example.com" in printed
    assert "│ 123456 │" in printed
    assert "No email was sent." in printed
    lines = printed.splitlines()
    assert any(line.endswith("... ║") for line in lines)
    assert len({len(line) for line in lines if line}) == 1


def test_only_a_local_instance_prints(capsys: pytest.CaptureFixture[str]) -> None:
    """Elsewhere a code in the log would let whoever reads it in."""
    asyncio.run(
        NoOpEmailSender(Env.STAGING).send_email(EmailAddress("ada@example.com"), _CODE)
    )

    assert capsys.readouterr().out == ""
