// Stands in for `#/core/infra/api-clients.server` in a test, so that a loader or
// an action gets the fake client of `fake-api-client.ts`:
//
//   vi.mock("#/core/infra/api-clients.server", () =>
//     import("#/core/testing/fake-api-clients-server"),
//   );
//   import { apiClient } from "#/core/testing/fake-api-client";
import type { ApiClient } from "@octopon/webapi-client";
import { vi } from "vitest";

import { apiClient } from "#/core/testing/fake-api-client";

export const registerApiClients = vi.fn();

export const getGuestApiClient = vi.fn(
  async (): Promise<ApiClient> => apiClient as unknown as ApiClient,
);

export const getApiClientWithToken = vi.fn(
  async (): Promise<ApiClient> => apiClient as unknown as ApiClient,
);

export const getLoggedInApiClient = vi.fn(
  async (): Promise<ApiClient> => apiClient as unknown as ApiClient,
);
