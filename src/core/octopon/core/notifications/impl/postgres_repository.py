"""PostgreSQL implementation of the repository of which devices get notifications."""

from collections.abc import Mapping
from typing import Final, cast

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.realm.realm import RealmCodecRegistry, RealmThing
from jupiter.framework.storage.postgres.repository import PostgresRecordRepository
from jupiter.framework.storage.postgres.row import RowType
from jupiter.framework.storage.repository import (
    RecordAlreadyExistsError,
    RecordNotFoundError,
)
from octopon.core.notifications.device_notification_settings import (
    DeviceNotificationSettings,
    DeviceNotificationSettingsRepository,
)
from octopon.core.notifications.push_address import PushAddress
from sqlalchemy import (
    Boolean,
    Column,
    ColumnElement,
    DateTime,
    ForeignKey,
    Integer,
    MetaData,
    String,
    Table,
    delete,
    insert,
    select,
    update,
)
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncConnection


class PostgresDeviceNotificationSettingsRepository(
    PostgresRecordRepository[DeviceNotificationSettings, EntityId],
    DeviceNotificationSettingsRepository,
):
    """Postgres implementation of the repository of which devices get notifications."""

    _settings_table: Final[Table]

    def __init__(
        self,
        realm_codec_registry: RealmCodecRegistry,
        connection: AsyncConnection,
        metadata: MetaData,
    ) -> None:
        """Constructor."""
        super().__init__(realm_codec_registry, connection, metadata)
        self._settings_table = Table(
            "device_notification_settings",
            metadata,
            Column("created_time", DateTime(timezone=True), nullable=False),
            Column("last_modified_time", DateTime(timezone=True), nullable=False),
            Column(
                "device_ref_id",
                Integer,
                ForeignKey("device.ref_id"),
                primary_key=True,
            ),
            Column("user_ref_id", Integer, ForeignKey("user.ref_id"), nullable=False),
            Column("is_on", Boolean, nullable=False),
            Column("push_address", String, nullable=True),
            keep_existing=True,
        )

    async def create(
        self, record: DeviceNotificationSettings
    ) -> DeviceNotificationSettings:
        """Create the settings of a device."""
        try:
            await self._connection.execute(
                insert(self._settings_table).values(**self._to_row(record))
            )
        except IntegrityError as err:
            raise RecordAlreadyExistsError(
                f"Notification settings for device {record.key} already exist"
            ) from err
        return record

    async def save(
        self, record: DeviceNotificationSettings
    ) -> DeviceNotificationSettings:
        """Save the settings of a device."""
        result = await self._connection.execute(
            update(self._settings_table)
            .where(self._settings_table.c.device_ref_id == record.key.as_int())
            .values(**self._to_row(record))
        )
        if result.rowcount == 0:
            raise RecordNotFoundError(
                f"Notification settings for device {record.key} do not exist"
            )
        return record

    async def remove(self, key: EntityId) -> None:
        """Remove the settings of a device."""
        result = await self._connection.execute(
            delete(self._settings_table).where(
                self._settings_table.c.device_ref_id == key.as_int()
            )
        )
        if result.rowcount == 0:
            raise RecordNotFoundError(
                f"Notification settings for device {key} do not exist"
            )

    async def load_by_key_optional(
        self, key: EntityId
    ) -> DeviceNotificationSettings | None:
        """Load the settings of a device, if it has any."""
        found = await self._find(self._settings_table.c.device_ref_id == key.as_int())
        return found[0] if found else None

    async def find_all(
        self, prefix: EntityId | list[EntityId]
    ) -> list[DeviceNotificationSettings]:
        """Find the settings of a device, or of several."""
        prefixes = prefix if isinstance(prefix, list) else [prefix]
        return await self._find(
            self._settings_table.c.device_ref_id.in_(
                [ref_id.as_int() for ref_id in prefixes]
            )
        )

    async def find_all_for_user(
        self, user_ref_id: EntityId
    ) -> list[DeviceNotificationSettings]:
        """Find those of the devices of a user."""
        return await self._find(
            self._settings_table.c.user_ref_id == user_ref_id.as_int()
        )

    async def find_all_at(
        self, push_address: PushAddress
    ) -> list[DeviceNotificationSettings]:
        """Find those of the devices, of any user, with a push address."""
        return await self._find(
            self._settings_table.c.push_address
            == self._realm_codec_registry.db_encode(push_address)
        )

    async def _find(
        self, which: ColumnElement[bool]
    ) -> list[DeviceNotificationSettings]:
        result = await self._connection.execute(
            select(self._settings_table)
            .where(which)
            .order_by(self._settings_table.c.device_ref_id)
        )
        return [self._row_to_entity(row) for row in result]

    def _to_row(self, record: DeviceNotificationSettings) -> Mapping[str, RealmThing]:
        return cast(
            Mapping[str, RealmThing], self._realm_codec_registry.db_encode(record)
        )

    def _row_to_entity(self, row: RowType) -> DeviceNotificationSettings:
        return self._realm_codec_registry.db_decode(
            DeviceNotificationSettings, cast(Mapping[str, RealmThing], row._mapping)
        )
