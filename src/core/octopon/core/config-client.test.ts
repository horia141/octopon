import {
  Env,
  OctoponAgentBackend,
  OctoponAuthProvider,
  OctoponNotificationsBackend,
} from "@octopon/webapi-client";
import { describe, expect, it } from "vitest";

import { serverToClientGlobalProperties } from "#/core/config-client";

describe("serverToClientGlobalProperties", () => {
  it("hands the browser what it may know, and nothing else", () => {
    const known = {
      publicName: "The Product",
      description: "What it does",
      universe: "dev",
      env: Env.STAGING,
      instance: "ada",
      version: "1.2.3",
      authProvider: OctoponAuthProvider.LOCAL_GOOGLE_APPLE,
      notificationsBackend: OctoponNotificationsBackend.PUSH,
    };
    const server = {
      ...known,
      hostedGlobalWebUiUrl: "https://app.example.com",
      agentBackend: OctoponAgentBackend.PRETEND,
    };

    expect(serverToClientGlobalProperties(server)).toEqual(known);
  });
});
