import { Box, Chip, Stack, Typography } from "@mui/material";
import type { Device } from "@octopon/webapi-client";
import { useContext } from "react";

import { dayOf } from "#/core/common/timestamp";
import { GlobalPropertiesContext } from "#/core/config-client";
import { EntityCard, EntityLink } from "#/core/infra/component/entity-card";
import { devicePath } from "#/core/infra/routes";
import { deviceKind } from "#/core/users/sub/device/device-name";

interface DeviceListProps {
  devices: readonly Device[];
  /** The id of the one that the page is open on, if it has one yet. */
  currentDeviceId: string | undefined;
  /** The ids of those that get notifications. */
  notifiedRefIds: readonly string[];
}

/** The devices of a user, each leading to where it can be renamed. */
export function DeviceList({
  devices,
  currentDeviceId,
  notifiedRefIds,
}: DeviceListProps) {
  const { publicName } = useContext(GlobalPropertiesContext);

  return (
    <>
      <Typography>
        The browsers and apps that you use {publicName} in. One stays here when
        you sign out on it, and cannot be signed out from here. It leaves by
        itself once you have not used it for 90 days.
      </Typography>
      {devices.length === 0 && (
        <Typography>
          There are none yet. This one shows up when you open {publicName} on it
          again.
        </Typography>
      )}
      <div>
        {devices.map((device) => (
          <EntityCard key={device.ref_id} entityId={`device-${device.ref_id}`}>
            <EntityLink to={devicePath(device.ref_id)}>
              <Box sx={{ minWidth: 0 }}>
                <Typography>{device.name}</Typography>
                <Typography variant="body2" color="text.secondary">
                  {deviceKind(device)}. Last used {lastSeenOn(device)}.
                </Typography>
              </Box>
              <Stack
                direction="row"
                spacing={1}
                useFlexGap
                sx={{
                  marginLeft: "auto",
                  flexWrap: "wrap",
                  justifyContent: "flex-end",
                }}
              >
                {notifiedRefIds.includes(device.ref_id) && (
                  <Chip size="small" label="Notifications on" />
                )}
                {device.device_id === currentDeviceId && (
                  <Chip size="small" color="primary" label="This device" />
                )}
              </Stack>
            </EntityLink>
          </EntityCard>
        ))}
      </div>
    </>
  );
}

/** The day that a device was last used, as in "Jan 30, 2027". */
export function lastSeenOn(device: Pick<Device, "last_seen_on">): string {
  // It is a day of the user already, so it is not to move to another.
  return dayOf(`${device.last_seen_on}T00:00:00Z`, "UTC");
}
