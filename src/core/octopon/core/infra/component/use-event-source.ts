import { useEffect, useRef, useState } from "react";

// How long until it tries again by itself, if the browser gave up.
const BEFORE_RETRY_MS = 3000;
// How long it can be gone before that is worth a word. It ends every minute, and the browser
// then takes a few seconds to ask again.
const WORTH_A_WORD_MS = 8000;

/**
 * Hears what a route sends with `followUseCase`, for as long as somebody has the page in front of
 * them and `on`. It says whether it is connected.
 *
 * A page in the background hears the rest once it is back. So the server can tell whether whoever
 * has it open sees what happens, or has to be sent a notification.
 */
export function useEventSource<T>(
  path: string,
  options: {
    on: boolean;
    /** What the page has already. Only what it is when this starts counts. */
    after: string | null;
    onNews: (news: T) => void;
  },
): boolean {
  const { on } = options;
  const [isConnected, setIsConnected] = useState(true);
  const latest = useRef(options);
  latest.current = options;

  useEffect(() => {
    if (!on) {
      return;
    }
    let after = latest.current.after;
    let source: EventSource | undefined;
    let retry: ReturnType<typeof setTimeout> | undefined;
    let word: ReturnType<typeof setTimeout> | undefined;

    function open() {
      const opened = new EventSource(
        after === null ? path : `${path}?after=${encodeURIComponent(after)}`,
      );
      source = opened;
      opened.onopen = () => {
        clearTimeout(word);
        word = undefined;
        setIsConnected(true);
      };
      opened.onmessage = (event: MessageEvent<string>) => {
        after = event.lastEventId || after;
        latest.current.onNews(JSON.parse(event.data) as T);
      };
      opened.onerror = () => {
        word ??= setTimeout(() => setIsConnected(false), WORTH_A_WORD_MS);
        // It asks again by itself after most things, and not after an error.
        if (opened.readyState === EventSource.CLOSED) {
          retry = setTimeout(open, BEFORE_RETRY_MS);
        }
      };
    }

    function close() {
      source?.close();
      clearTimeout(retry);
      clearTimeout(word);
      word = undefined;
      setIsConnected(true);
    }

    function openIfSeen() {
      if (document.visibilityState !== "hidden") {
        open();
      }
    }

    function onVisibilityChange() {
      close();
      openIfSeen();
    }

    openIfSeen();
    document.addEventListener("visibilitychange", onVisibilityChange);
    return () => {
      document.removeEventListener("visibilitychange", onVisibilityChange);
      close();
    };
  }, [path, on]);

  return isConnected;
}
