"""A notification, as it is sent to a device."""

from jupiter.framework.base.timestamp import Timestamp
from jupiter.framework.realm.realm import DatabaseRealm, only_in_realm
from jupiter.framework.value import CompositeValue, value
from octopon.core.common.url_path import UrlPath


@value
@only_in_realm(DatabaseRealm)
class Notification(CompositeValue):
    """A notification, as it is sent to a device."""

    title: str
    text: str
    # The page a click on it opens: a path of the web UI, and never a URL.
    path: UrlPath
    # Past this, a device that was off or offline does not get it any more.
    expires_at: Timestamp
