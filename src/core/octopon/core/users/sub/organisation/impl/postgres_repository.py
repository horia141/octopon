"""The organisations and invites, in Postgres."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.realm.realm import RealmCodecRegistry
from jupiter.framework.storage.postgres.repository import (
    PostgresLeafEntityRepository,
    PostgresRootEntityRepository,
)
from octopon.core.users.sub.organisation.root import (
    Organisation,
    OrganisationNotFoundError,
    OrganisationRepository,
)
from octopon.core.users.sub.organisation.sub.invite.external_id import InviteExternalId
from octopon.core.users.sub.organisation.sub.invite.root import (
    Invite,
    InviteNotFoundError,
    InviteRepository,
)
from sqlalchemy import MetaData, select
from sqlalchemy.ext.asyncio import AsyncConnection


class PostgresOrganisationRepository(
    PostgresRootEntityRepository[Organisation], OrganisationRepository
):
    """The organisations, in Postgres."""

    def __init__(
        self,
        realm_codec_registry: RealmCodecRegistry,
        connection: AsyncConnection,
        metadata: MetaData,
    ) -> None:
        """Constructor."""
        super().__init__(
            realm_codec_registry,
            connection,
            metadata,
            not_found_err_cls=OrganisationNotFoundError,
        )

    async def lock(self, ref_id: EntityId) -> None:
        """Have others wait who want to lock it too, until this unit of work is done."""
        await self._connection.execute(
            select(self._table.c.ref_id)
            .where(self._table.c.ref_id == ref_id.as_int())
            .with_for_update()
        )


class PostgresInviteRepository(PostgresLeafEntityRepository[Invite], InviteRepository):
    """The invites, in Postgres."""

    def __init__(
        self,
        realm_codec_registry: RealmCodecRegistry,
        connection: AsyncConnection,
        metadata: MetaData,
    ) -> None:
        """Constructor."""
        super().__init__(
            realm_codec_registry,
            connection,
            metadata,
            not_found_err_cls=InviteNotFoundError,
        )

    async def load_by_external_id(self, external_id: InviteExternalId) -> Invite:
        """Load the invite that a link is for, whatever became of it."""
        query_stmt = select(self._table).where(
            self._table.c.external_id == str(external_id)
        )
        result = (await self._connection.execute(query_stmt)).first()
        if result is None:
            raise InviteNotFoundError("This invite does not exist")
        return self._row_to_entity(result)
