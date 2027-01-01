// A device for a test, as the web API sends it.
import {
  AppDistribution,
  AppPlatform,
  AppShell,
  type Device,
} from "@octopon/webapi-client";

/** Chrome on a Windows computer, last used on the 5th of June. */
export function aDevice(overrides: Partial<Device> = {}): Device {
  return {
    ref_id: "1",
    version: 1,
    archived: false,
    created_time: "2026-01-02T09:00:00Z",
    last_modified_time: "2026-01-02T09:00:00Z",
    user_ref_id: "1",
    name: "Chrome on Windows",
    has_chosen_name: false,
    device_id: "11111111-1111-4111-8111-111111111111",
    app_shell: AppShell.BROWSER,
    app_platform: AppPlatform.DESKTOP_WINDOWS,
    app_distribution: AppDistribution.WEB,
    app_version: "0.1.0",
    last_seen_on: "2026-06-05",
    ...overrides,
  };
}
