"""Tests for replacing a forgotten password."""

import pytest
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.world import (
    AS_GUEST,
    DEFAULT_EMAIL_ADDRESS,
    DEFAULT_PASSWORD,
    WITH_GOOGLE_APPLE,
    MakeWorld,
    World,
)
from octopon.core.users.sub.auth_local.password_new_plain import PasswordNewPlain
from octopon.core.users.sub.auth_local.password_plain import PasswordPlain
from octopon.core.users.sub.auth_local.root import AuthLocal
from octopon.core.users.sub.auth_local.sub.recovery_token.plain import (
    RecoveryTokenPlain,
)
from octopon.core.users.sub.auth_local.sub.recovery_token.root import RecoveryToken
from octopon.core.users.sub.auth_local.use_case.reset_password import (
    InvalidResetPasswordCredentialsError,
    ResetPasswordArgs,
    ResetPasswordResult,
    ResetPasswordUseCase,
)
from octopon.core.users.testing.google import google_user_info

_NEW = "battery-staple-42"


async def _new_recovery_token(world: World) -> RecoveryTokenPlain:
    """A recovery token of the world's user, whose own one was shown only to them."""
    async with world.uow() as uow:
        auth = await uow.get_for(AuthLocal).load_by_parent(world.user_ref_id)
        entity = await uow.get_for(RecoveryToken).load_by_parent(auth.ref_id)
        entity, token = entity.rotate(world.domain_context())
        await uow.get_for(RecoveryToken).save(entity)
    return token


async def _reset(
    world: World,
    token: RecoveryTokenPlain,
    email: EmailAddress = DEFAULT_EMAIL_ADDRESS,
) -> ResetPasswordResult:
    return await world.execute(
        ResetPasswordUseCase,
        ResetPasswordArgs(
            email_address=email,
            recovery_token=token,
            new_password=PasswordNewPlain(_NEW),
            new_password_repeat=PasswordNewPlain(_NEW),
        ),
        as_user=AS_GUEST,
    )


async def _password_works(world: World, password: str) -> bool:
    async with world.uow() as uow:
        auth = await uow.get_for(AuthLocal).load_by_parent(world.user_ref_id)
    return auth.check_password_against(PasswordPlain(password))


async def test_the_recovery_token_sets_a_new_password_once(world: World) -> None:
    """And a new token is handed back for next time."""
    token = await _new_recovery_token(world)

    result = await _reset(world, token)

    assert await _password_works(world, _NEW)
    assert not await _password_works(world, DEFAULT_PASSWORD)
    with pytest.raises(InvalidResetPasswordCredentialsError):
        await _reset(world, token)
    await _reset(world, result.new_recovery_token)


async def test_a_wrong_token_or_address_changes_nothing(world: World) -> None:
    """And it doesn't say which of the two was wrong."""
    token = await _new_recovery_token(world)

    with pytest.raises(InvalidResetPasswordCredentialsError, match="User email or"):
        await _reset(world, RecoveryTokenPlain.new_recovery_token())
    with pytest.raises(InvalidResetPasswordCredentialsError, match="User email or"):
        await _reset(world, token, EmailAddress("nobody@example.com"))

    assert await _password_works(world, DEFAULT_PASSWORD)


async def test_the_log_never_has_the_token_or_the_password(world: World) -> None:
    """Whether they were right or not."""
    token = await _new_recovery_token(world)
    with pytest.raises(InvalidResetPasswordCredentialsError):
        await _reset(world, RecoveryTokenPlain.new_recovery_token())
    await _reset(world, token)

    recorder = world.invocation_recorder
    records, _ = await recorder.find_all_invocation_records_by_context_str(
        "guest", 0, 100
    )
    resets = [record for record in records if record.name == "ResetPasswordUseCase"]
    assert len(resets) == 2
    for record in resets:
        assert record.args["recovery_token"] == "*" * 32
        assert token.token not in str(record.args)
        assert _NEW not in str(record.args)


async def test_who_signs_in_with_google_has_nothing_to_reset(
    make_world: MakeWorld,
) -> None:
    """It says no more than for a wrong token."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        await world.sign_up_with_google(google_user_info())
        with pytest.raises(InvalidResetPasswordCredentialsError, match="User email or"):
            await _reset(
                world,
                RecoveryTokenPlain.new_recovery_token(),
                EmailAddress("bob@example.com"),
            )
