import { useEffect, useRef, useState } from "react";

// How long until it tries again by itself, if the browser gave up.
const BEFORE_RETRY_MS = 3000;
// How long it can be gone before that is worth a word. It ends every minute, and the browser
// then takes a few seconds to ask again.
const WORTH_A_WORD_MS = 8000;

/**
 * Hears what a route sends with `followUseCase`, for as long as the page is there and `on`. It
 * says whether it is connected.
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
    let source: EventSource;
    let retry: ReturnType<typeof setTimeout> | undefined;
    let word: ReturnType<typeof setTimeout> | undefined;

    function open() {
      source = new EventSource(
        after === null ? path : `${path}?after=${encodeURIComponent(after)}`,
      );
      source.onopen = () => {
        clearTimeout(word);
        word = undefined;
        setIsConnected(true);
      };
      source.onmessage = (event: MessageEvent<string>) => {
        after = event.lastEventId || after;
        latest.current.onNews(JSON.parse(event.data) as T);
      };
      source.onerror = () => {
        word ??= setTimeout(() => setIsConnected(false), WORTH_A_WORD_MS);
        // It asks again by itself after most things, and not after an error.
        if (source.readyState === EventSource.CLOSED) {
          retry = setTimeout(open, BEFORE_RETRY_MS);
        }
      };
    }

    open();
    return () => {
      source.close();
      clearTimeout(retry);
      clearTimeout(word);
      setIsConnected(true);
    };
  }, [path, on]);

  return isConnected;
}
