"""Tests for notifications, with a browser that has nobody to get them from.

What a browser cannot do here is to subscribe at its push service, so that is made up. The address is
at a push service that we know, and nothing is sent there. What is pushed comes from the test.
"""

import json
import re
from collections.abc import Callable, Iterator

import pytest
from playwright.sync_api import BrowserType, Page, expect

from itests.helpers import (
    HAS_NOTIFICATIONS,
    sign_in,
    sign_up_and_go_on,
    wait_for_hydration,
)

pytestmark = pytest.mark.skipif(
    not HAS_NOTIFICATIONS, reason="The instance has no notifications"
)

# With the base point of the curve as the key, which is as good as any.
_SUBSCRIBES = """
    const subscription = {
      toJSON: () => ({
        endpoint: "https://itests.push.services.mozilla.com/wpush/v2/nobody",
        keys: {
          p256dh: "BGsX0fLhLEJH-Lzm5WOkQPJ3A32BLeszoPShOUXYmMKWT-NC4v4af5uO5-tKfA-eFivOM1drMV7Oy7ZAaDe_UfU",
          auth: "c2l4dGVlbi1ieXRlcy1vaw",
        },
      }),
      unsubscribe: async () => true,
    };
    let subscribed = null;
    PushManager.prototype.subscribe = async () => (subscribed = subscription);
    PushManager.prototype.getSubscription = async () => subscribed;
"""

# The first one that is shown, or nothing if there is none within three seconds. It waits by itself,
# as `wait_for_function` takes the first answer of what is async.
_SHOWN = """
    async () => {
      const registration = await navigator.serviceWorker.ready;
      for (let attempt = 0; attempt < 30; attempt++) {
        const [shown] = await registration.getNotifications();
        if (shown) return { title: shown.title, body: shown.body, ...shown.data };
        await new Promise((resolve) => setTimeout(resolve, 100));
      }
      return null;
    }
"""


@pytest.fixture()
def notified(
    browser_type: BrowserType,
    browser_type_launch_args: dict[str, object],
    browser_context_args: dict[str, object],
) -> Iterator[Page]:
    """In a browser that allows notifications, and can subscribe.

    The one that the other tests use is smaller, and always says no to them.
    """
    browser = browser_type.launch(
        **{**browser_type_launch_args, "channel": "chromium"}  # type: ignore[arg-type]
    )
    page: Page = browser.new_page(**browser_context_args)  # type: ignore[arg-type]
    page.context.grant_permissions(["notifications"])
    page.add_init_script(_SUBSCRIBES)
    yield page
    browser.close()


def _push(page: Page, notification: dict[str, str]) -> object:
    """Push to the service worker of the page, in place of the push service, and see what it shows.

    On a busy machine the browser loses one every now and then, so it is pushed again if nothing
    is shown.
    """
    session = page.context.new_cdp_session(page)
    active: list[str] = []
    session.on(
        "ServiceWorker.workerVersionUpdated",
        lambda event: active.extend(
            one["registrationId"]
            for one in event["versions"]
            if one["status"] == "activated"
        ),
    )
    session.send("ServiceWorker.enable")
    for _ in range(100):
        if active:
            break
        page.wait_for_timeout(100)
    assert active, "The service worker did not start within ten seconds"

    for _ in range(5):
        session.send(
            "ServiceWorker.deliverPushMessage",
            {
                "origin": page.evaluate("window.location.origin"),
                "registrationId": active[-1],
                "data": json.dumps(notification),
            },
        )
        if shown := page.evaluate(_SHOWN):
            return shown
    return None


def test_who_turns_notifications_on_is_shown_what_is_pushed(
    notified: Page, somebody_else: Callable[[], Page]
) -> None:
    """They are on for that browser, and can be switched off from another."""
    page = notified
    address = sign_up_and_go_on(page, "Peggy")
    page.goto("/app/account")
    wait_for_hydration(page)

    page.get_by_role("button", name="Turn on notifications here").click()
    expect(page.get_by_text("They are on for this device.")).to_be_visible()

    path = "/app/organisations"
    shown = _push(page, {"title": "It works", "text": "Here it is", "path": path})
    assert shown == {"title": "It works", "body": "Here it is", "path": path}

    other = somebody_else()
    sign_in(other, address)
    other.goto("/app/account")
    wait_for_hydration(other)
    other.get_by_role("link", name=re.compile("Notifications on")).click()
    is_on = other.get_by_role("switch", name="Notifications on this device")
    expect(is_on).to_be_checked()
    expect(other.get_by_role("button", name="Send a test")).to_be_visible()
    is_on.click()
    expect(
        other.get_by_role("link", name=re.compile("Notifications on"))
    ).to_have_count(0)
    expect(other.get_by_role("button", name="Send a test")).to_have_count(0)
