import { failureQuery, FailureReason } from "#/shell/lib/failure";
import { startPage } from "#/shell/lib/start-page";
import * as adapter from "#adapter";

function giveUp(reason: FailureReason, detail: string | number): void {
  const query = new URLSearchParams(failureQuery(reason, detail));
  window.location.replace(`error.html?${query}`);
}

async function open(): Promise<void> {
  const url = await adapter.frontDoorUrl();
  document.getElementById("server")!.textContent = new URL(url).host;

  // This page stays until the server answers, and its timer goes with it. What the page
  // runs in notices when there is no way to the server, or when it answers with an error.
  window.location.href = url;
  setTimeout(
    () => giveUp(FailureReason.TIMEOUT, __SHELL__.loadTimeoutMs / 1000),
    __SHELL__.loadTimeoutMs,
  );
}

startPage();
await adapter.init();
await open().catch((error: unknown) =>
  giveUp(FailureReason.NOT_STARTED, String(error)),
);
