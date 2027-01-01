"""Tests for making the source of an app."""

import asyncio
import dataclasses
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Any

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from jupiter.framework.storage.repository import EntityNotFoundError
from octopon.core.apps.name import AppName
from octopon.core.apps.root import App
from octopon.core.apps.service.finish import FinishAppService
from octopon.core.apps.status import AppStatus
from octopon.core.apps.sub.source.impl.git import GitAppSource
from octopon.core.apps.sub.source.path import SourcePath
from octopon.core.apps.sub.template.name import AppTemplateName
from octopon.core.apps.sub.template.templates import AppTemplates
from octopon.core.apps.sub.template.version import AppTemplateVersion
from octopon.core.testing.world import World


class _StoppedError(BaseException):
    """The server stops, so nothing of ours that handles an error runs."""


@pytest.fixture()
def templates(tmp_path: Path) -> Callable[[str], AppTemplates]:
    """Our templates as they are in a release, which has one: `tool`."""

    def release(version: str) -> AppTemplates:
        folder = tmp_path / version
        (folder / "tool" / "files").mkdir(parents=True)
        (folder / "tool" / "template.yaml").write_text(
            f"name: tool\ntitle: Tool\npurpose: All\ncontents: It\nversion: {version}\n"
        )
        (folder / "tool" / "files" / "README.md").write_text(f"{{{{name}}}} {version}")
        return AppTemplates(folder)

    return release


async def _save_app(world: World) -> App:
    """An app as it is before it has its source."""
    organisation = await world.create_organisation()
    async with world.uow() as uow:
        return await uow.get_for(App).create(
            App.new_app(
                world.domain_context(),
                organisation,
                AppName("Groceries"),
                None,
                AppTemplateName("tool"),
                AppTemplateVersion("1.0.0"),
            )
        )


async def _load(world: World, ref_id: EntityId) -> App:
    async with world.uow() as uow:
        return await uow.get_for(App).load_by_id(ref_id, allow_archived=True)


async def _readme(world: World, app: App) -> str | None:
    source = world.ports.need_app_source()
    return (await source.read_file(app.source_key, SourcePath("README.md"))).text


def _service(world: World, templates: AppTemplates) -> FinishAppService:
    return FinishAppService(dataclasses.replace(world.ports, app_templates=templates))


def _stop_before(
    monkeypatch: pytest.MonkeyPatch, owner: type, method: str, call: int
) -> None:
    """Have the server stop right before this call of it."""
    real: Callable[..., Awaitable[Any]] = getattr(owner, method)
    calls = 0

    async def maybe_stop(*args: Any, **kwargs: Any) -> Any:
        nonlocal calls
        calls += 1
        if calls == call:
            raise _StoppedError
        return await real(*args, **kwargs)

    # Git is run without the object, so it is replaced as such.
    static = isinstance(vars(owner)[method], staticmethod)
    monkeypatch.setattr(
        owner, method, staticmethod(maybe_stop) if static else maybe_stop
    )


@pytest.mark.parametrize(
    ("owner", "method", "call"),
    [
        (GitAppSource, "create", 1),
        # While git makes the repository, and while it puts the files in.
        (GitAppSource, "_run", 1),
        (GitAppSource, "_run", 2),
        (GitAppSource, "_remove_unfinished", 1),
        (FinishAppService, "_mark_ready", 1),
    ],
)
async def test_we_can_be_stopped_at_any_moment(
    world: World,
    templates: Callable[[str], AppTemplates],
    monkeypatch: pytest.MonkeyPatch,
    owner: type,
    method: str,
    call: int,
) -> None:
    """It is ready later, and was made once."""
    service = _service(world, templates("1.0.0"))
    app = await _save_app(world)
    with monkeypatch.context() as patched:
        _stop_before(patched, owner, method, call)
        with pytest.raises(_StoppedError):
            await service.do_it(world.domain_context(), app)
    app = await _load(world, app.ref_id)
    assert app.status == AppStatus.CREATING

    app = await service.do_it(world.domain_context(), app)

    assert app == await _load(world, app.ref_id)
    assert app.status == AppStatus.READY
    assert await _readme(world, app) == "Groceries 1.0.0"
    source = world.ports.need_app_source()
    assert len(await source.find_changes(app.source_key, limit=10)) == 1
    assert await source.find_all() == [app.source_key]


async def test_an_app_gets_the_version_that_there_is_now(
    world: World, templates: Callable[[str], AppTemplates]
) -> None:
    """And knows that."""
    app = await _save_app(world)

    app = await _service(world, templates("1.1.0")).do_it(world.domain_context(), app)

    assert app.template_version == AppTemplateVersion("1.1.0")
    assert await _readme(world, app) == "Groceries 1.1.0"


async def test_an_app_knows_the_version_that_it_was_made_from(
    world: World,
    templates: Callable[[str], AppTemplates],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Also if there is a new one by the time that it is ready."""
    app = await _save_app(world)
    with monkeypatch.context() as patched:
        _stop_before(patched, FinishAppService, "_mark_ready", 1)
        with pytest.raises(_StoppedError):
            await _service(world, templates("1.1.0")).do_it(world.domain_context(), app)

    app = await _service(world, templates("1.2.0")).do_it(
        world.domain_context(), await _load(world, app.ref_id)
    )

    assert app.status == AppStatus.READY
    assert app.template_version == AppTemplateVersion("1.1.0")
    assert await _readme(world, app) == "Groceries 1.1.0"


async def test_one_that_is_ready_stays_as_it_is(
    world: World, templates: Callable[[str], AppTemplates]
) -> None:
    """Also when two do it at the same moment, such as somebody and the job."""
    service = _service(world, templates("1.0.0"))
    app = await _save_app(world)

    await asyncio.gather(
        *(service.do_it(world.domain_context(), app) for _ in range(3))
    )
    app = await _load(world, app.ref_id)

    assert app.status == AppStatus.READY
    source = world.ports.need_app_source()
    assert len(await source.find_changes(app.source_key, limit=10)) == 1
    assert await service.do_it(world.domain_context(), app) is app


async def test_one_that_is_deleted_in_the_meantime_stays_so(
    world: World, templates: Callable[[str], AppTemplates]
) -> None:
    """What was made for it is left over, which is cleaned up once a day."""
    app = await _save_app(world)
    async with world.uow() as uow:
        await uow.get_for(App).remove(world.domain_context(), app.ref_id)

    with pytest.raises(EntityNotFoundError):
        await _service(world, templates("1.0.0")).do_it(world.domain_context(), app)


async def test_one_whose_template_is_gone_stays_unfinished(world: World) -> None:
    """Nobody takes one away, so this is a mistake of ours."""
    with pytest.raises(InputValidationError, match="no template tool"):
        await FinishAppService(world.ports).do_it(
            world.domain_context(), await _save_app(world)
        )
