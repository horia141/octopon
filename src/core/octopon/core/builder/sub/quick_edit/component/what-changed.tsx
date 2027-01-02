import { Link, Stack, Typography } from "@mui/material";
import {
  type QuickEditSummary,
  QuickEditStatus,
  type SourceFileDiff,
} from "@octopon/webapi-client";
import { Link as RouterLink } from "react-router";

import { FileDiff } from "#/core/apps/sub/source/component/file-diff";
import { isAgentAtIt } from "#/core/builder/sub/quick_edit/status";

interface WhatChangedProps {
  quickEdit: QuickEditSummary;
  /** Which files are different from the app, and how. */
  files: readonly SourceFileDiff[];
  /** The change that an accepted one became, or all of them until it is there. */
  history: string;
}

/** What a quick edit would do to the app, or did. */
export function WhatChanged({ quickEdit, files, history }: WhatChangedProps) {
  switch (quickEdit.status) {
    case QuickEditStatus.ACCEPTED:
      return (
        <Typography>
          It is in the app now, as{" "}
          <Link component={RouterLink} to={history}>
            a change in its history
          </Link>
          .
        </Typography>
      );
    case QuickEditStatus.DISCARDED:
      return <Typography>It was discarded, and changed nothing.</Typography>;
    default:
      return (
        <Stack spacing={1}>
          {isAgentAtIt(quickEdit.status) && (
            <Typography variant="caption">
              This is as of when it last finished something.
            </Typography>
          )}
          {files.length === 0 ? (
            <Typography>Nothing is different from the app yet.</Typography>
          ) : (
            files.map((file) => <FileDiff key={file.path} file={file} />)
          )}
        </Stack>
      );
  }
}
