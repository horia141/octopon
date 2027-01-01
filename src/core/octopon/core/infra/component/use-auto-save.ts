import { useCallback, useEffect, useRef, useState } from "react";
import type { Fetcher } from "react-router";

import { useIsomorphicLayoutEffect } from "#/core/infra/component/use-isomorphic-layout-effect";

// How long `saved` stays on once a save is back.
const SAVED_FOR_MS = 1000;

export interface AutoSave {
  /**
   * Say there is a change to save: it is sent at once, or, while a save is on
   * its way, as soon as that one is back, so only one is ever under way and
   * the last change is the last one sent.
   */
  changed: () => void;
  /** A change is waiting to be sent, or one sent is not back yet. */
  saving: boolean;
  /** A save came back, and nothing changed since: for a second. */
  saved: boolean;
}

/**
 * Saves an editor's changes as they are made, with the fetcher `save` submits
 * to. A save is back when the fetcher, busy with it, is idle again: an idle
 * fetcher right after the submit has not started yet, and its data, from the
 * save before, says nothing about this one.
 */
export function useAutoSave(
  state: Fetcher["state"],
  save: () => void,
): AutoSave {
  const saveRef = useRef(save);
  useIsomorphicLayoutEffect(() => {
    saveRef.current = save;
  });
  const [dirty, setDirty] = useState(false);
  const [sent, setSent] = useState(false);
  const [saved, setSaved] = useState(false);
  // How many times it was sent, each of which is one submit.
  const [sends, setSends] = useState(0);
  const [previous, setPrevious] = useState(state);

  if (previous !== state) {
    setPrevious(state);
    if (sent && state === "idle") {
      // One is back. What changed in the meantime goes next.
      if (dirty) {
        setDirty(false);
        setSends(sends + 1);
      } else {
        setSent(false);
        setSaved(true);
      }
    }
  }

  useEffect(() => {
    if (sends > 0) {
      saveRef.current();
    }
  }, [sends]);

  useEffect(() => {
    if (!saved) {
      return;
    }
    const timer = setTimeout(() => setSaved(false), SAVED_FOR_MS);
    return () => clearTimeout(timer);
  }, [saved]);

  const changed = useCallback(() => {
    setSaved(false);
    if (sent) {
      setDirty(true);
    } else {
      setSent(true);
      setSends(sends + 1);
    }
  }, [sent, sends]);

  return { changed, saving: sent, saved };
}
