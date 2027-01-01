import type { PushChannel } from "@octopon/webapi-client";

/** What the instance can push through, for a device to be turned on with. */
export interface PushOffering {
  channels: PushChannel[];
  /** What a browser subscribes with, where web push is one of them. */
  publicKey: string | null;
}
