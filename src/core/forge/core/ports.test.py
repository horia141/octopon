"""Tests for what the use cases reach the world through."""

from unittest.mock import Mock

from forge.core.ports import ForgePorts
from forge.core.testing.fake_database_check import FakeDatabaseCheck
from jupiter.framework.storage.repository import DomainStorageEngine


def test_carries_what_it_is_given() -> None:
    """The storage of the domain, and what is ours."""
    storage = Mock(spec=DomainStorageEngine)
    check = FakeDatabaseCheck(True)
    ports = ForgePorts(domain_storage_engine=storage, database_check=check)
    assert ports.domain_storage_engine is storage
    assert ports.database_check is check
