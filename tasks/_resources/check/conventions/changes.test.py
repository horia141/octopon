"""Each change has what `changes/README.md` asks for, and is built as it was approved."""

import hashlib
import re
from collections import Counter

import pytest
from change import STATUSES, Change, all_changes

_ADR_STATUS = re.compile(r"^## Status\n\n(\w+)", re.MULTILINE)

each_change = pytest.mark.parametrize(
    "change", all_changes(), ids=lambda change: change.folder.name
)


def test_numbers_are_used_once() -> None:
    """Two branches can take the same number. The second to be merged gets a new one."""
    counts = Counter(change.number for change in all_changes())
    assert [number for number, count in counts.items() if count > 1] == []


@each_change
def test_has_what_every_change_has(change: Change) -> None:
    """A numbered folder with a status, a brief and a PRD."""
    assert change.number, "the folder has to be named like 0002.due-dates"
    assert change.status in STATUSES
    assert [
        name for name in ("brief.md", "prd.md") if not (change.folder / name).is_file()
    ] == []


@each_change
def test_adrs_follow_the_status(change: Change) -> None:
    """An ADR is proposed for as long as its change is a draft, and not after."""
    if change.status == "rejected":
        return
    for name in change.documents:
        if name.startswith("adrs/"):
            match = _ADR_STATUS.search((change.folder / name).read_text())
            assert match, f"{name} has no status"
            assert (match[1] == "Proposed") == (change.status == "draft"), name


@each_change
def test_is_what_was_approved(change: Change) -> None:
    """The documents are those that were approved. A draft has no approval yet."""
    if change.status not in ("approved", "done"):
        assert change.approved == {}
        return
    assert sorted(change.approved) == sorted(change.documents)
    for name, checksum in change.approved.items():
        if change.status == "done" and name.startswith("adrs/"):
            continue  # It can get a note that another ADR replaced it.
        text = (change.folder / name).read_bytes()
        assert (
            hashlib.sha256(text).hexdigest() == checksum
        ), f"{name} changed after its approval"
