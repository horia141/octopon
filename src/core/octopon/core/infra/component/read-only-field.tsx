import { FormControl, InputLabel, OutlinedInput } from "@mui/material";

interface ReadOnlyFieldProps {
  id: string;
  label: string;
  value: string;
  /** For a value that can have several lines. */
  multiline?: boolean;
}

/** A labelled value to read, which is not for changing. */
export function ReadOnlyField(props: ReadOnlyFieldProps) {
  return (
    <FormControl fullWidth>
      <InputLabel htmlFor={props.id} shrink>
        {props.label}
      </InputLabel>
      <OutlinedInput
        id={props.id}
        label={props.label}
        notched
        readOnly
        multiline={props.multiline}
        value={props.value}
      />
    </FormControl>
  );
}
