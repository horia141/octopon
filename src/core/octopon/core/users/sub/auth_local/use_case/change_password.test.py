"""Tests for changing a password."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.testing.world import (
    DEFAULT_PASSWORD,
    WITH_GOOGLE_APPLE,
    MakeWorld,
    World,
)
from octopon.core.users.sub.auth_local.password_new_plain import PasswordNewPlain
from octopon.core.users.sub.auth_local.password_plain import PasswordPlain
from octopon.core.users.sub.auth_local.root import AuthLocal
from octopon.core.users.sub.auth_local.use_case.change_password import (
    ChangePasswordArgs,
    ChangePasswordUseCase,
    InvalidChangePasswordCredentialsError,
)
from octopon.core.users.testing.google import google_user_info

_NEW = "battery-staple-42"


def _args(current: str = DEFAULT_PASSWORD) -> ChangePasswordArgs:
    return ChangePasswordArgs(
        current_password=PasswordPlain(current),
        new_password=PasswordNewPlain(_NEW),
        new_password_repeat=PasswordNewPlain(_NEW),
    )


async def _password_works(world: World, password: str) -> bool:
    async with world.uow() as uow:
        auth = await uow.get_for(AuthLocal).load_by_parent(world.user_ref_id)
    return auth.check_password_against(PasswordPlain(password))


async def test_only_the_new_one_works_then(world: World) -> None:
    """And neither is in the log."""
    await world.execute(ChangePasswordUseCase, _args())

    assert await _password_works(world, _NEW)
    assert not await _password_works(world, DEFAULT_PASSWORD)
    recorder = world.invocation_recorder
    records, _ = await recorder.find_all_invocation_records_by_context_str(
        f"user:{world.user_ref_id}", 0, 100
    )
    [record] = [it for it in records if it.name == "ChangePasswordUseCase"]
    assert _NEW not in str(record.args)
    assert DEFAULT_PASSWORD not in str(record.args)


async def test_it_takes_the_current_one(world: World) -> None:
    """Being signed in is not enough, as that can be on a computer that they left."""
    with pytest.raises(InvalidChangePasswordCredentialsError):
        await world.execute(ChangePasswordUseCase, _args("not-the-password"))

    assert await _password_works(world, DEFAULT_PASSWORD)


async def test_who_has_none_adds_one_instead(make_world: MakeWorld) -> None:
    """There is no current one to know."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        bob = await world.sign_up_with_google(google_user_info())
        with pytest.raises(InputValidationError, match="no password to change"):
            await world.execute(ChangePasswordUseCase, _args(), as_user=bob)
