import { Box } from "@mui/material";

import { strataColors, strataType } from "#/core/infra/component/strata-tokens";

interface FileTextProps {
  text: string;
}

/**
 * The text of a file, with the numbers of its lines. A long line scrolls in
 * here. It is two blocks of text and not an element for each line, as a file
 * can have many thousands. The numbers are not copied with the text.
 */
export function FileText({ text }: FileTextProps) {
  const count = text.replace(/\r?\n$/, "").split("\n").length;
  const numbers = Array.from({ length: count }, (_, at) => at + 1).join("\n");

  return (
    <Box
      // A region that scrolls has to be reached with the keyboard too.
      tabIndex={0}
      role="region"
      aria-label="Text"
      sx={{
        display: "flex",
        overflowX: "auto",
        "& pre": {
          margin: 0,
          fontFamily: (theme) => theme.typography.caption.fontFamily,
          fontSize: strataType.path.size,
          lineHeight: `${strataType.body.lineHeight}px`,
          tabSize: 4,
        },
      }}
    >
      <Box
        component="pre"
        aria-hidden
        sx={{
          position: "sticky",
          left: 0,
          flexShrink: 0,
          paddingRight: "0.75rem",
          textAlign: "right",
          userSelect: "none",
          color: strataColors.textFaint,
          backgroundColor: "background.paper",
        }}
      >
        {numbers}
      </Box>
      <pre>{text}</pre>
    </Box>
  );
}
