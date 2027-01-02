"""Runs in the sample domain: a use case that an agent works for, and the buses."""

import json
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Final, Literal, TypeVar
from unittest.mock import MagicMock

import fakeredis
from jupiter.framework import run as run_module
from jupiter.framework.auth.auth_token import AuthToken
from jupiter.framework.auth.auth_token_stamper import AuthTokenStamper
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.base.trace_id import TraceId
from jupiter.framework.context import DomainContext
from jupiter.framework.object_store.impl.folder import FolderObjectStore
from jupiter.framework.progress_reporter.reporters.noop import (
    NoOpProgressReporterFactory,
)
from jupiter.framework.realm.standard import ModuleExplorerRealmCodecRegistry
from jupiter.framework.run.agent.options import AgentOptions
from jupiter.framework.run.agent.outcome import AgentOutcome
from jupiter.framework.run.agent_use_case import AgentUseCase, find_agent_use_cases
from jupiter.framework.run.bus.bus import RunBus
from jupiter.framework.run.bus.impl.in_memory import InMemoryRunBus
from jupiter.framework.run.bus.impl.redis import RedisRunBus
from jupiter.framework.run.command import RunCommand
from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.run.ports import RunPorts
from jupiter.framework.run.run import Run
from jupiter.framework.run.service.record import RecordRunService
from jupiter.framework.run.service.tell import TellRunService
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.testing import sample
from jupiter.framework.testing import sample_run_world as this_module
from jupiter.framework.testing.fixed_time_provider import FixedTimeProvider
from jupiter.framework.testing.kept_invocation_recorder import (
    KeptMutationInvocationRecorder,
)
from jupiter.framework.testing.sample.book import Book
from jupiter.framework.testing.sample.book_name import BookName
from jupiter.framework.testing.sample_app_support import (
    SAMPLE_AUTH_TOKEN_SECRET,
    SampleLoggedInMutationContext,
)
from jupiter.framework.testing.sample_context import (
    SampleComponentProperties,
    sample_ctx,
)
from jupiter.framework.testing.sample_properties import SampleGlobalProperties
from jupiter.framework.testing.sample_world import AnySampleWorld
from jupiter.framework.time_provider import TimeProvider
from jupiter.framework.update_action import UpdateAction
from jupiter.framework.use_case import LoggedInSession
from jupiter.framework.use_case_io import UseCaseArgsBase, use_case_args
from jupiter.framework.value import CompositeValue, value
from redis.asyncio import Redis

REDIS_URL_ENV: Final[str] = "TEST_REDIS_URL"
COST_LIMIT_USD: Final[float] = 2.0
_MessageT = TypeVar("_MessageT", bound=CompositeValue)

BusKind = Literal["in-memory", "redis"]
BUS_KINDS: Final[tuple[BusKind, ...]] = ("in-memory", "redis")


@use_case_args
class ReviewBookArgs(UseCaseArgsBase):
    """Review book args."""

    book_ref_id: EntityId
    wish: str


@value
class ReviewBookBrief(CompositeValue):
    """What the agent knows of the book."""

    book_ref_id: EntityId
    wish: str
    # What the book is called by the time that a worker starts.
    called: str | None = None


@value
class ReviewBookResult(CompositeValue):
    """What the agent wrote of the book."""

    text: str


class ReviewBookUseCase(
    AgentUseCase[
        RunPorts,
        SampleGlobalProperties,
        SampleComponentProperties,
        LoggedInSession,
        SampleLoggedInMutationContext,
        ReviewBookArgs,
        ReviewBookBrief,
        ReviewBookResult,
    ]
):
    """Have an agent write a review of a book."""

    async def _construct_context(
        self, auth_token: AuthToken, domain_context: DomainContext
    ) -> SampleLoggedInMutationContext:
        return SampleLoggedInMutationContext(
            auth_token=auth_token, domain_context=domain_context
        )

    def get_cost_limit_usd(self) -> float:
        """What a run may cost."""
        return COST_LIMIT_USD

    async def prepare(
        self,
        uow: DomainUnitOfWork,
        context: SampleLoggedInMutationContext,
        args: ReviewBookArgs,
        run_ref_id: EntityId,
    ) -> ReviewBookBrief:
        """Check that there is such a book."""
        book = await uow.get_for(Book).load_by_id(args.book_ref_id)
        return ReviewBookBrief(book_ref_id=book.ref_id, wish=args.wish)

    @staticmethod
    async def equip(ports: RunPorts, brief: ReviewBookBrief) -> ReviewBookBrief:
        """Look up the book as it is now."""
        async with ports.domain_storage_engine.get_unit_of_work() as uow:
            book = await uow.get_for(Book).load_by_id(brief.book_ref_id)
        return replace(brief, called=str(book.name))

    @staticmethod
    async def set_up(brief: ReviewBookBrief, folder: Path) -> None:
        """Put it where the agent can read it."""
        if brief.called is not None:
            (folder / "book.txt").write_text(f"The book is called {brief.called}. ")

    @staticmethod
    def options(brief: ReviewBookBrief, folder: Path) -> AgentOptions:
        """How the agent is set up."""
        return AgentOptions(instructions="Write in plain words.")

    @staticmethod
    def first_prompt(brief: ReviewBookBrief) -> str:
        """What the agent is told first."""
        return f"Review this: {brief.wish}"

    @staticmethod
    async def collect(
        brief: ReviewBookBrief, outcome: AgentOutcome, folder: Path
    ) -> ReviewBookResult:
        """What the agent wrote, in all the files that it left."""
        return ReviewBookResult(
            text="".join(path.read_text() for path in sorted(folder.iterdir()))
        )

    @staticmethod
    async def apply(
        ports: RunPorts,
        uow: DomainUnitOfWork,
        ctx: DomainContext,
        brief: ReviewBookBrief,
        result: ReviewBookResult,
    ) -> None:
        """Keep what was wished for as the name of the book, as this domain has no texts."""
        if result.text == "Nonsense":
            raise Exception("The review makes no sense")
        book = await uow.get_for(Book).load_by_id(brief.book_ref_id)
        await uow.get_for(Book).save(
            book.update(
                ctx,
                name=UpdateAction.change_to(BookName(brief.wish)),
                genre=UpdateAction.do_nothing(),
            )
        )


def run_codecs() -> ModuleExplorerRealmCodecRegistry:
    """What turns the messages of runs into text, and back."""
    return ModuleExplorerRealmCodecRegistry.build_from_module_root(
        sample, run_module, this_module
    )


@asynccontextmanager
async def redis_client() -> AsyncIterator[Redis]:
    """A Redis with nothing in it.

    It is a stand-in within this process, unless `TEST_REDIS_URL` names a real one. That is
    emptied, so it has to be one for tests.
    """
    url = os.environ.get(REDIS_URL_ENV)
    redis = Redis.from_url(url) if url else fakeredis.FakeAsyncRedis()
    await redis.flushdb()
    try:
        yield redis
    finally:
        await redis.aclose()


@asynccontextmanager
async def run_bus(kind: BusKind) -> AsyncIterator[RunBus]:
    """A bus with nothing in it."""
    if kind == "in-memory":
        yield InMemoryRunBus(run_codecs())
        return
    async with redis_client() as redis:
        yield RedisRunBus(run_codecs(), redis)


@dataclass(frozen=True)
class SampleRunWorld:
    """The sample domain, with runs."""

    sample: AnySampleWorld
    bus: RunBus
    ports: RunPorts
    invocations: KeptMutationInvocationRecorder

    @staticmethod
    def on(
        world: AnySampleWorld, bus: RunBus, folder: Path | None = None
    ) -> "SampleRunWorld":
        """The sample domain of a world, with a bus for its runs and a folder for files."""
        return SampleRunWorld(
            sample=world,
            bus=bus,
            ports=RunPorts(
                domain_storage_engine=world.storage_engine,
                run_bus=bus,
                object_store=None if folder is None else FolderObjectStore(folder),
            ),
            invocations=KeptMutationInvocationRecorder(),
        )

    def record_run(self) -> RecordRunService:
        """What saves what happens in the runs."""
        return RecordRunService(
            self.ports,
            run_codecs(),
            find_agent_use_cases(this_module),
            self.invocations,
        )

    async def load_run(self, run_ref_id: EntityId) -> Run:
        """A run, as it is saved."""
        async with self.sample.uow() as uow:
            return await uow.get_for(Run).load_by_id(run_ref_id)

    async def load_commands(self, run_ref_id: EntityId) -> list[RunCommand]:
        """What a run was told, the oldest first."""
        async with self.sample.uow() as uow:
            commands = await uow.get_for(RunCommand).find_all(run_ref_id)
        return sorted(commands, key=lambda command: command.number)

    async def tell(
        self,
        run_ref_id: EntityId,
        kind: RunCommandKind,
        text: str = "",
        question_id: str | None = None,
    ) -> RunCommand:
        """Tell a run something, as the server does."""
        tell_run = TellRunService(self.ports)
        async with self.sample.uow() as uow:
            command = await tell_run.save(
                uow,
                sample_ctx(),
                run_ref_id=run_ref_id,
                user_ref_id=EntityId("8"),
                kind=kind,
                text=text,
                question_id=question_id,
            )
        await tell_run.send(run_ref_id)
        return command

    async def start_review(self, wish: str = "be kind") -> EntityId:
        """Have an agent review a book, and give the id of the run."""
        book = await self.sample.new_book(await self.sample.new_shelf())
        return await self.review(book.ref_id, wish)

    async def review(self, book_ref_id: EntityId, wish: str) -> EntityId:
        """Execute the use case, as somebody who is logged in."""
        time_provider = FixedTimeProvider()
        # The library that checks tokens looks at the real time.
        stamper = AuthTokenStamper(SAMPLE_AUTH_TOKEN_SECRET, TimeProvider())
        use_case = ReviewBookUseCase(
            self.ports,
            SampleGlobalProperties(),
            time_provider,
            run_codecs(),
            MagicMock(),
            self.invocations,
            NoOpProgressReporterFactory(),
            stamper,
        )
        _, result = await use_case.execute(
            LoggedInSession(
                component_properties=SampleComponentProperties(),
                trace_id=TraceId.new(),
                auth_token_ext=stamper.stamp_for_general_long(EntityId("7")).to_ext(),
            ),
            ReviewBookArgs(book_ref_id=book_ref_id, wish=wish),
        )
        return result.run_ref_id


def there_and_back(message: _MessageT) -> _MessageT:
    """A value, after it was turned into text and back, as when it is carried."""
    codecs = run_codecs()
    return codecs.db_decode(
        type(message), json.loads(json.dumps(codecs.db_encode(message), default=str))
    )
