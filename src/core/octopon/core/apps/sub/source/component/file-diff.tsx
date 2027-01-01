import { Box, Typography } from "@mui/material";
import type { SourceFileDiff } from "@octopon/webapi-client";
import { SourceContent, SourceFileChange } from "@octopon/webapi-client";

import { strataColors, strataType } from "#/core/infra/component/strata-tokens";

interface FileDiffProps {
  file: SourceFileDiff;
}

/**
 * What a change did to a file: a line that was added has a `+` before it, and
 * one that was removed a `-`. It opens and closes, as a change can have many.
 */
export function FileDiff({ file }: FileDiffProps) {
  return (
    <Box
      component="details"
      open
      sx={{
        fontFamily: (theme) => theme.typography.caption.fontFamily,
        fontSize: strataType.path.size,
        lineHeight: `${strataType.body.lineHeight}px`,
        "& summary": { cursor: "pointer", overflowWrap: "anywhere" },
      }}
    >
      <summary>
        {file.old_path && `${file.old_path} → `}
        {file.path}{" "}
        <Box component="span" sx={{ color: strataColors.textFaint }}>
          {fileChangeName(file.change)}
        </Box>
      </summary>
      <DiffContent file={file} />
    </Box>
  );
}

function DiffContent({ file }: FileDiffProps) {
  switch (file.content) {
    case SourceContent.NOT_TEXT:
      return <Typography>This file is not text, such as an image.</Typography>;
    case SourceContent.TOO_LONG:
      return <Typography>This is too long to show here.</Typography>;
    case SourceContent.TEXT:
      return file.lines === "" ? null : (
        <Box
          component="pre"
          // A region that scrolls has to be reached with the keyboard too.
          tabIndex={0}
          role="region"
          aria-label={`What changed in ${file.path}`}
          sx={{ margin: 0, overflowX: "auto", font: "inherit", tabSize: 4 }}
        >
          {runsOf(file.lines).map(({ sign, lines }, at) => (
            <Box key={at} component="span" sx={{ color: COLORS[sign] }}>
              {lines}
            </Box>
          ))}
        </Box>
      );
  }
}

const COLORS: Record<string, string> = {
  "+": strataColors.tealText,
  "-": strataColors.coral,
  // Where in the file it is, and that it does not end with an empty line.
  "@": strataColors.textFaint,
  "\\": strataColors.textFaint,
};

interface Run {
  sign: string;
  lines: string;
}

/** The lines, with those next to each other that start with the same sign in one. */
function runsOf(patch: string): Run[] {
  const runs: Run[] = [];
  for (const line of patch.split("\n")) {
    const sign = line.charAt(0);
    const last = runs.at(-1);
    if (last?.sign === sign) {
      last.lines += `${line}\n`;
    } else {
      runs.push({ sign, lines: `${line}\n` });
    }
  }
  return runs;
}

/** What people call it. */
function fileChangeName(change: SourceFileChange): string {
  switch (change) {
    case SourceFileChange.ADDED:
      return "added";
    case SourceFileChange.CHANGED:
      return "changed";
    case SourceFileChange.MOVED:
      return "moved";
    case SourceFileChange.REMOVED:
      return "removed";
  }
}
