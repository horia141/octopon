"""Tests for loading all that a tool of an agent gave."""

import pytest
from jupiter.framework.errors import InputValidationError
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.service.record import output_key
from octopon.core.builder.sub.quick_edit.use_case.load_output import (
    LoadQuickEditOutputArgs,
    LoadQuickEditOutputUseCase,
)
from octopon.core.testing.app_to_edit import AppToEdit
from octopon.core.testing.world import World


async def test_it_is_all_there(world: World) -> None:
    """If there is more of it than what the conversation has."""
    edit = await AppToEdit.make(world)
    quick_edit = await edit.entity(await edit.start())
    event_id = RunEventId(1, 5)
    await world.ports.need_object_store().save(
        output_key(quick_edit.run_ref_id, event_id), b"All of it"
    )

    async def load(event_id: RunEventId) -> str:
        result = await world.execute(
            LoadQuickEditOutputUseCase,
            LoadQuickEditOutputArgs(
                organisation_ref_id=edit.organisation,
                ref_id=quick_edit.ref_id,
                event_id=event_id,
            ),
        )
        return result.output

    assert await load(event_id) == "All of it"
    with pytest.raises(InputValidationError, match="no more of this"):
        await load(RunEventId(1, 6))
