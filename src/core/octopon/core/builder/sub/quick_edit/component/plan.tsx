import { Box } from "@mui/material";
import type { AgentPlanStep } from "@octopon/webapi-client";

import {
  strataColors,
  strataPatterns,
} from "#/core/infra/component/strata-tokens";

/** What the agent is working through, with what is done. */
export function Plan({ steps }: { steps: readonly AgentPlanStep[] }) {
  if (steps.length === 0) {
    return null;
  }
  return (
    <Box
      component="ul"
      aria-label="Plan"
      sx={{
        listStyle: "none",
        margin: 0,
        padding: 1,
        border: `1px solid ${strataColors.line}`,
      }}
    >
      {steps.map((step, at) => (
        <Box
          key={at}
          component="li"
          sx={{
            display: "flex",
            gap: 1,
            overflowWrap: "anywhere",
            color: step.done ? "text.secondary" : "text.primary",
          }}
        >
          <Box
            component="span"
            role="img"
            aria-label={nameOf(step)}
            sx={{
              flex: "none",
              fontFamily: (theme) => theme.typography.caption.fontFamily,
            }}
          >
            {GLYPHS[glyphOf(step)]}
          </Box>
          {step.what}
        </Box>
      ))}
    </Box>
  );
}

const GLYPHS = strataPatterns.checkboxGlyphs;

function glyphOf(step: AgentPlanStep): keyof typeof GLYPHS {
  return step.done ? "done" : step.started ? "working" : "open";
}

function nameOf(step: AgentPlanStep): string {
  return step.done ? "Done" : step.started ? "Started" : "To do";
}
