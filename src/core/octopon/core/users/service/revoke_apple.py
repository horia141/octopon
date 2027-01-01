"""Giving back what we have from Apple."""

import logging
from typing import Final

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.context import DomainContext
from jupiter.framework.storage.repository import EntityNotFoundError
from octopon.core.config import OctoponPorts
from octopon.core.users.sub.auth_apple.root import AuthApple

LOGGER = logging.getLogger(__name__)


class RevokeAppleService:
    """Gives back what we have from Apple for a user, as Apple requires when an account closes.

    If that fails it is only logged. We then still have it, and so can try again.
    """

    _ports: Final[OctoponPorts]

    def __init__(self, ports: OctoponPorts) -> None:
        """Constructor."""
        self._ports = ports

    async def do_it(self, ctx: DomainContext, user_ref_id: EntityId) -> None:
        """Give it back, if there is any."""
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            try:
                auth = await uow.get_for(AuthApple).load_by_parent(user_ref_id)
            except EntityNotFoundError:
                return
        if auth.refresh_token is None:
            return

        try:
            if self._ports.apple_oauth_client is None:
                raise Exception("This program does not talk to Apple")
            await self._ports.apple_oauth_client.revoke(auth.refresh_token)
        except Exception:
            LOGGER.exception(
                "Could not revoke what we have from Apple for the user %s", user_ref_id
            )
            return

        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            await uow.get_for(AuthApple).save(auth.revoked(ctx))
