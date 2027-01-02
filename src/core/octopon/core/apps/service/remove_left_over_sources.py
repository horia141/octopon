"""Service for deleting the sources that no app has."""

from typing import Final

from octopon.core.apps.root import App
from octopon.core.config import OctoponPorts


class RemoveLeftOverSourcesService:
    """Deletes the sources that are still there after their app was deleted."""

    _ports: Final[OctoponPorts]

    def __init__(self, ports: OctoponPorts) -> None:
        """Constructor."""
        self._ports = ports

    async def do_it(self) -> int:
        """Delete them, and say how many there were."""
        source = self._ports.need_app_source()
        # In this order. An app is saved before its source is made, so that of an app which is
        # created in between is either not in the first, or its app is in the second.
        kept = await source.find_all()
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            apps = await uow.get_for(App).find_all_generic(allow_archived=True)
        left_over = set(kept) - {app.source_key for app in apps}
        for key in left_over:
            await source.remove(key)
        return len(left_over)
