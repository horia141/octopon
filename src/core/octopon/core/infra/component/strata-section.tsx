import { Box, Stack } from "@mui/material";
import { useContext, useEffect, useRef } from "react";
import type { PropsWithChildren } from "react";
import { createPortal } from "react-dom";

import { StrataColumnsContext } from "#/core/infra/component/layout/strata-columns-context";
import type { StrataCommand } from "#/core/infra/component/layout/strata-command";
import { StrataCommandKind } from "#/core/infra/component/layout/strata-command-kind";
import { useStrataHeaderSlot } from "#/core/infra/component/layout/strata-header-slot";
import { strataMakeCommand } from "#/core/infra/component/layout/strata-make-command";
import { useStrataCommands } from "#/core/infra/component/layout/use-strata-commands";
import { SectionHeader } from "#/core/infra/component/section-header";
import { StrataSectionPlaceholder } from "#/core/infra/component/strata-section-placeholder";
import { useStrataSections } from "#/core/infra/component/strata-sections-context";
import { strataColors, strataType } from "#/core/infra/component/strata-tokens";
import { strataSplitKey } from "#/core/infra/strata/strata-columns-with-splits";

interface StrataSectionProps {
  /** Unique in its stack. It is the section's DOM id and what the URL keeps. */
  id: string;
  title: string;
  /** A short summary or count, kept visible while the section is collapsed. */
  summary?: string;
  /** The column that it can be split out into: the units it takes, and whether it may take more. */
  split: { size: 1 | 2 | 3; grow?: boolean };
}

/**
 * One section of a `StrataSectionStack`: a header with the title and a summary,
 * over a body. The header collapses the body, and pulls the section out into a
 * column of its own: its body is then drawn into that column, from here, so its
 * data, forms and fetchers stay as they are, and a placeholder row stays in its
 * place. The column is never given up for lack of room: it narrows to a peek or
 * a spine, as any column does. The body stays mounted while collapsed, so a
 * form in it keeps what was typed.
 */
export function StrataSection(props: PropsWithChildren<StrataSectionProps>) {
  const stack = useStrataSections();
  const columns = useContext(StrataColumnsContext);

  const parentKey = stack?.parentKey ?? null;
  const splittable = stack !== null && parentKey !== null && columns !== null;
  const registerSplit = columns?.registerSplit;
  const isSplit =
    splittable && columns.splits.some((split) => split.id === props.id);
  const host = splittable ? columns.splitHost(props.id) : null;
  const inColumn = isSplit && host !== null;

  // Offer the section as a column while it is on screen. The control of the
  // column calls the latest `setSplit`, not the one of the render it left.
  const setSplitRef = useRef(stack?.setSplit);
  setSplitRef.current = stack?.setSplit;
  const { size, grow } = props.split;
  useEffect(() => {
    if (!splittable || registerSplit === undefined) {
      return;
    }
    return registerSplit(
      { id: props.id, parentKey, title: props.title, size, grow },
      () => setSplitRef.current?.(props.id, false),
    );
  }, [splittable, registerSplit, props.id, parentKey, props.title, size, grow]);

  // In a column of its own, the header of that is its header too.
  const slot = useStrataHeaderSlot(inColumn ? strataSplitKey(props.id) : null);
  const collapsed = stack !== null && stack.isCollapsed(props.id, false);
  const bodyId = `${props.id}-body`;

  // How the section is laid out is offered to the menu of commands as the last
  // of its commands: the same things `z`, `c` and `⇧c` do, and the `▾` and `⇥`
  // of its header. It is where the section is on screen: in its stack, or in
  // the column it was split out into.
  const rootRef = useRef<HTMLDivElement>(null);
  const columnRef = useRef<HTMLDivElement>(null);
  const layoutCommands = (): StrataCommand[] => {
    if (inColumn) {
      return [
        strataMakeCommand({
          id: "layout-fold-back",
          label: "Fold back",
          kind: StrataCommandKind.LAYOUT,
          run: () => setSplitRef.current?.(props.id, false),
        }),
      ];
    }
    return [
      strataMakeCommand({
        id: "layout-collapse",
        label: collapsed ? "Expand" : "Collapse",
        kind: StrataCommandKind.LAYOUT,
        run: () => stack?.toggle(props.id, false),
      }),
      strataMakeCommand({
        id: "layout-split",
        label: "Split out",
        kind: StrataCommandKind.LAYOUT,
        disabled: !splittable,
        run: () => stack?.setSplit(props.id, true),
      }),
    ];
  };
  useStrataCommands(
    () => (inColumn ? columnRef.current : rootRef.current),
    layoutCommands,
  );

  const attributes = {
    "data-strata-section": props.id,
    "data-strata-section-title": props.title,
    "data-strata-section-panel": stack?.panelId,
    "data-strata-splittable": splittable ? "true" : undefined,
  };

  if (inColumn) {
    return (
      <Box id={props.id} {...attributes} data-strata-section-split="active">
        <StrataSectionPlaceholder
          title={props.title}
          onClick={() => columns.focusColumn(strataSplitKey(props.id))}
        />
        {createPortal(
          <Box
            ref={columnRef}
            {...attributes}
            data-strata-layout="true"
            data-strata-section-split="column"
            sx={{ pb: 1 }}
          >
            <Box id={bodyId} sx={{ px: 1, pt: 0.25 }}>
              <Stack spacing={1.25}>{props.children}</Stack>
            </Box>
          </Box>,
          host,
        )}
        {slot !== null &&
          props.summary !== undefined &&
          createPortal(
            <Box
              component="span"
              data-strata-section-summary
              sx={(theme) => ({
                flex: "none",
                fontFamily: theme.typography.caption.fontFamily,
                fontSize: strataType.meta.size,
                color: theme.palette.text.secondary,
                whiteSpace: "nowrap",
              })}
            >
              {props.summary}
            </Box>,
            slot.element,
          )}
      </Box>
    );
  }

  return (
    <Box
      id={props.id}
      ref={rootRef}
      {...attributes}
      data-strata-layout="true"
      tabIndex={-1}
      sx={{
        // As wide as the column, edge to edge, like the column's own header:
        // the panel pads its content, which this takes back.
        // Said three times over, as the `Stack` the sections are in sets their
        // margins to nothing, and would win otherwise.
        "&&&": { marginLeft: "-0.5rem", marginRight: "-0.5rem" },
        position: "relative",
        pb: collapsed ? 0 : 1,
        // The line on top, as a column has one: strong and quiet, amber while
        // the section is the one `j` and `k` put the keyboard focus on. The
        // first section sits right under the column's own line, so it has
        // none until it is the one marked.
        "&::before": {
          content: '""',
          position: "absolute",
          // Inside the section, not over the one above, which a column that
          // scrolls it to its top would cut off. It is the only line between
          // two sections: they have none under them. A string for the height,
          // as a bare 1 would be all of it.
          top: 0,
          left: 0,
          right: 0,
          height: "1px",
          backgroundColor: strataColors.lineStrong,
          pointerEvents: "none",
        },
        "&:first-of-type:not(:focus):not([data-strata-remembered])::before": {
          display: "none",
        },
        "&:focus": { outline: "none" },
        // The one `j` and `k` were last on keeps the line, as the item of a
        // list keeps its own, while the keyboard is elsewhere.
        "&:focus::before, &[data-strata-remembered]::before": {
          backgroundColor: strataColors.amber,
        },
      }}
    >
      <div data-strata-section-form>
        <SectionHeader
          bodyId={bodyId}
          title={props.title}
          summary={props.summary}
          collapsed={collapsed}
          onToggle={() => stack?.toggle(props.id, false)}
          splitAction={
            splittable
              ? {
                  label: `Split ${props.title} into its own column`,
                  onClick: () => stack.setSplit(props.id, true),
                }
              : undefined
          }
        />
        <Box id={bodyId} hidden={collapsed} sx={{ px: "1rem", pt: 1.75 }}>
          <Stack spacing={1.25}>{props.children}</Stack>
        </Box>
      </div>
    </Box>
  );
}
