import { screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { renderWithProviders } from "#/core/testing/render";
import { DeviceList } from "#/core/users/sub/device/component/device-list";
import { aDevice } from "#/core/users/sub/device/testing/device";

const LAPTOP = aDevice({ ref_id: "1", device_id: "laptop" });
const PHONE = aDevice({
  ref_id: "2",
  device_id: "phone",
  name: "The phone",
});

describe("the list of devices", () => {
  it("leads to each of them, and marks the one in use and those with notifications", () => {
    renderWithProviders(
      <DeviceList
        devices={[LAPTOP, PHONE]}
        currentDeviceId="phone"
        notifiedRefIds={["1"]}
      />,
    );

    const phone = screen.getByRole("link", { name: /The phone/u });
    expect(phone).toHaveAttribute("href", "/app/account/devices/2");
    expect(within(phone).getByText("This device")).toBeInTheDocument();
    const laptop = screen.getByRole("link", { name: /Chrome on Windows/u });
    expect(within(laptop).queryByText("This device")).toBeNull();
    expect(within(laptop).getByText("Notifications on")).toBeInTheDocument();
    expect(within(phone).queryByText("Notifications on")).toBeNull();
    expect(
      within(laptop).getByText("Browser on Windows. Last used Jun 5, 2026."),
    ).toBeInTheDocument();
  });

  it("marks none when this one has no id yet", () => {
    renderWithProviders(
      <DeviceList
        devices={[LAPTOP]}
        currentDeviceId={undefined}
        notifiedRefIds={[]}
      />,
    );

    expect(screen.queryByText("This device")).toBeNull();
  });

  it("says when there are none", () => {
    renderWithProviders(
      <DeviceList
        devices={[]}
        currentDeviceId={undefined}
        notifiedRefIds={[]}
      />,
    );

    expect(screen.getByText(/There are none yet/u)).toBeInTheDocument();
  });
});
