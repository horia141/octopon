import type { FollowQuickEditResult } from "@octopon/webapi-client";
import { useEffect, useRef, useState } from "react";
import { useRevalidator } from "react-router";

import {
  type QuickEditConversation,
  startConversation,
  withNews,
} from "#/core/builder/sub/quick_edit/conversation";
import { isQuickEditOver } from "#/core/builder/sub/quick_edit/status";
import { useEventSource } from "#/core/infra/component/use-event-source";

/**
 * The conversation of a quick edit, as it happens.
 *
 * It starts from what the loader of the page has. Once how far it is changes, all that is on the
 * page is loaded again, such as what changed in the files, and the columns beside it.
 */
export function useQuickEditConversation(
  address: string,
  loaded: FollowQuickEditResult,
): { conversation: QuickEditConversation; isConnected: boolean } {
  const [conversation, setConversation] = useState(() =>
    startConversation(loaded),
  );
  const [known, setKnown] = useState(loaded);
  if (loaded !== known) {
    setKnown(loaded);
    setConversation((now) => withNews(now, loaded));
  }

  const { status } = conversation.quickEdit;
  const isConnected = useEventSource<FollowQuickEditResult>(
    `${address}/follow`,
    {
      on: !isQuickEditOver(status),
      after: conversation.through,
      onNews: (news) => setConversation((now) => withNews(now, news)),
    },
  );

  const { revalidate } = useRevalidator();
  const lastStatus = useRef(status);
  useEffect(() => {
    if (status !== lastStatus.current) {
      lastStatus.current = status;
      void revalidate();
    }
  }, [status, revalidate]);

  return { conversation, isConnected };
}
