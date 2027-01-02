import {
  Box,
  Card,
  FormControl,
  FormLabel,
  Radio,
  RadioGroup,
  Stack,
  Typography,
} from "@mui/material";
import type { AppTemplate } from "@octopon/webapi-client";
import { useId } from "react";

import type { ActionResult } from "#/core/infra/action-result";
import { FieldError } from "#/core/infra/component/errors";
import { strataColors } from "#/core/infra/component/strata-tokens";

interface TemplatePickerProps {
  templates: readonly AppTemplate[];
  inputsEnabled: boolean;
  actionResult: ActionResult<unknown> | undefined;
}

/** What an app can start from, of which one is picked. None is to begin with. */
export function TemplatePicker(props: TemplatePickerProps) {
  const id = useId();

  return (
    <FormControl fullWidth disabled={!props.inputsEnabled}>
      <FormLabel id={id} sx={{ marginBottom: 0.75 }}>
        What it starts from
      </FormLabel>
      <RadioGroup name="template" aria-labelledby={id} defaultValue="">
        <Stack spacing={0.75}>
          {props.templates.map((template) => (
            <TemplateCard key={template.name} template={template} />
          ))}
        </Stack>
      </RadioGroup>
      <FieldError actionResult={props.actionResult} fieldName="/template" />
    </FormControl>
  );
}

function TemplateCard({ template }: { template: AppTemplate }) {
  const id = useId();

  return (
    <Card
      component="label"
      sx={{
        display: "flex",
        alignItems: "flex-start",
        padding: 0.75,
        cursor: "pointer",
        "&:hover": { backgroundColor: "action.hover" },
        "&:has(:checked)": { borderColor: strataColors.amber },
        "&:has(:focus-visible)": {
          boxShadow: `inset 2px 0 0 ${strataColors.amber}`,
        },
      }}
    >
      <Radio
        size="small"
        value={template.name}
        slotProps={{
          input: {
            "aria-labelledby": `${id}-title`,
            "aria-describedby": `${id}-about`,
          },
        }}
      />
      <Box sx={{ minWidth: 0, paddingTop: 0.5 }}>
        <Typography id={`${id}-title`} variant="subtitle2" component="div">
          {template.title}
        </Typography>
        <Box id={`${id}-about`}>
          <Typography variant="body2">{template.purpose}</Typography>
          <Typography variant="body2" sx={{ color: "text.secondary" }}>
            {template.contents}
          </Typography>
        </Box>
      </Box>
    </Card>
  );
}
