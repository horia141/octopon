/** A status in a column's header, such as `● published`. */
export interface ColumnChip {
  id: string;
  label: string;
  /** What clicking it does, or what it means, for the pointer and for screen readers. */
  title: string;
  /** Drawn in the colour of what is good news, with a dot before it. */
  live?: boolean;
  /** Left out for one that only says something. */
  onClick?: () => void;
}
