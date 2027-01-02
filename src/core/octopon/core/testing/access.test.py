"""Tries each use case as everybody, and holds the answers to the table of who may use it."""

from collections.abc import Iterator
from typing import Any

import octopon.core
import pytest
from jupiter.framework.auth.auth_token import InvalidAuthTokenError
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.use_case import (
    BackgroundMutationUseCase,
    UnavailableForContextError,
    UseCase,
)
from jupiter.framework.utils.classes_defined_in import classes_defined_in
from jupiter.framework.utils.utils import find_all_modules
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.access import ACCESS, Access, Scene, Who
from octopon.core.testing.app_to_edit import AppToEdit
from octopon.core.testing.world import (
    AS_GUEST,
    AsGuest,
    NeedsLoggedInUserError,
    World,
)
from octopon.core.users.sub.device.testing.builders import register
from octopon.core.users.sub.organisation.root import OrganisationNotFoundError

# How somebody is told that something is not for them.
_REFUSED = (
    NeedsLoggedInUserError,
    InvalidAuthTokenError,
    OrganisationNotFoundError,
    UnavailableForContextError,
)


def _use_cases() -> Iterator[type[UseCase[Any, Any, Any, Any, Any, Any, Any]]]:
    """Every use case that the core has."""
    for module in find_all_modules(octopon.core):
        yield from classes_defined_in(module, UseCase)


def test_the_table_has_every_use_case() -> None:
    """All of those that somebody can ask for, and none that is gone."""
    assert set(ACCESS) == {
        use_case
        for use_case in _use_cases()
        if not issubclass(use_case, BackgroundMutationUseCase)
    }


@pytest.mark.parametrize(
    ("use_case_type", "access"),
    ACCESS.items(),
    ids=lambda it: getattr(it, "__name__", ""),
)
async def test_only_who_may_use_it_can(
    notifying_world: World,
    use_case_type: type[UseCase[Any, Any, Any, Any, Any, Any, Any]],
    access: Access,
) -> None:
    """The others get the answer that they get for what is not there, or not theirs."""
    bob = await notifying_world.sign_up(EmailAddress("bob@example.com"))
    carol = await notifying_world.sign_up(EmailAddress("carol@example.com"))
    dan = await notifying_world.sign_up(EmailAddress("dan@example.com"))
    organisation = await notifying_world.create_organisation()
    await notifying_world.add_member(organisation, bob)
    await notifying_world.create_organisation(owner=dan)
    gina = await notifying_world.sign_up(EmailAddress("gina@example.com"))
    edit = AppToEdit(
        notifying_world, organisation, await notifying_world.create_app(organisation)
    )
    quick_edit = await edit.start()
    await edit.work(quick_edit)
    scene = Scene(
        organisation=organisation,
        member=await notifying_world.add_member(
            organisation,
            await notifying_world.sign_up(EmailAddress("erin@example.com")),
        ),
        another_user=gina,
        device=(await register(notifying_world, as_user=gina)).ref_id,
        invite=await notifying_world.invite(
            organisation, EmailAddress("fay@example.com")
        ),
        app=await notifying_world.create_app(organisation),
        archived_app=await notifying_world.create_app(organisation, archived=True),
        app_with_quick_edit=edit.app,
        quick_edit=quick_edit,
    )
    everybody: dict[Who, EntityId | AsGuest] = {
        Who.GUEST: AS_GUEST,
        Who.USER: carol,
        Who.OWNER_OF_ANOTHER: dan,
        Who.MEMBER: bob,
        Who.OWNER: notifying_world.user_ref_id,
    }
    assert set(everybody) == set(Who)

    let_in = set()
    for who, as_user in everybody.items():
        try:
            await notifying_world.execute(
                use_case_type, access.args(who, scene), as_user=as_user
            )
        except _REFUSED:
            continue
        except Exception as error:
            if access.then is None or not isinstance(error, access.then):
                raise
        let_in.add(who)

    assert let_in == access.who
