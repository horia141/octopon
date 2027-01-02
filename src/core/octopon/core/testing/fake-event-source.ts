// An `EventSource` that a test drives, as browsers only have a real one.
//
//   const sources = fakeEventSources();
//   ...
//   act(() => sources.last().send({ count: 1 }, "1"));
import { vi } from "vitest";

export class FakeEventSource {
  static readonly CONNECTING = 0;
  static readonly OPEN = 1;
  static readonly CLOSED = 2;

  readyState = FakeEventSource.CONNECTING;
  onopen: (() => void) | null = null;
  onmessage: ((event: { data: string; lastEventId: string }) => void) | null =
    null;
  onerror: (() => void) | null = null;

  constructor(readonly url: string) {}

  close() {
    this.readyState = FakeEventSource.CLOSED;
  }

  open() {
    this.readyState = FakeEventSource.OPEN;
    this.onopen?.();
  }

  send(data: unknown, id = "") {
    this.onmessage?.({ data: JSON.stringify(data), lastEventId: id });
  }

  /** It lost the connection, and asks again by itself unless it gives up. */
  fail(givesUp: boolean) {
    this.readyState = givesUp
      ? FakeEventSource.CLOSED
      : FakeEventSource.CONNECTING;
    this.onerror?.();
  }
}

/** All that are opened from now on, until the end of the test file. */
export function fakeEventSources(): {
  all: FakeEventSource[];
  last: () => FakeEventSource;
} {
  const all: FakeEventSource[] = [];
  vi.stubGlobal(
    "EventSource",
    class extends FakeEventSource {
      constructor(url: string) {
        super(url);
        all.push(this);
      }
    },
  );
  return { all, last: () => all[all.length - 1] };
}
