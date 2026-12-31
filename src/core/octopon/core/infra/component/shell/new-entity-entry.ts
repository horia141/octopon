/** One kind of thing the menu of new things can start creating. */
export interface NewEntityEntry {
  /** What it is called, and what its letter comes from. */
  label: string;
  /** The page that creates it. */
  to: string;
}
