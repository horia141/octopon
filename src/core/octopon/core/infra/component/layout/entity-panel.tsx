import { Box, Stack } from "@mui/material";
import {
  type JSX,
  type PropsWithChildren,
  useContext,
  useEffect,
  useRef,
} from "react";
import { Form, useLocation } from "react-router";

import {
  IntentInterceptorProvider,
  interceptIntentSubmit,
} from "#/core/infra/component/intent-interceptor";
import type { IntentHandlers } from "#/core/infra/component/intent-interceptor";
import type { ColumnChip } from "#/core/infra/component/layout/column-chip";
import { ColumnHeader } from "#/core/infra/component/layout/column-header";
import type { ColumnMenuEntry } from "#/core/infra/component/layout/column-menu-entry";
import { StrataColumnFrame } from "#/core/infra/component/layout/strata-column-frame";
import { strataEnterName } from "#/core/infra/component/layout/strata-enter-name";
import {
  strataMarkNavPosition,
  strataNavPositionOf,
} from "#/core/infra/component/layout/strata-nav-position";
import { STRATA_NAV_KEY_ATTRIBUTE } from "#/core/infra/component/layout/strata-scroll-column";
import { useRouteLabel } from "#/core/infra/component/layout/use-route-label";
import { useStrataColumn } from "#/core/infra/component/layout/use-strata-column";
import { useStrataColumnItemKeys } from "#/core/infra/component/layout/use-strata-column-item-keys";
import { useStrataPosition } from "#/core/infra/component/layout/use-strata-position";
import { ShellMenuContext } from "#/core/infra/component/shell/shell-menu-context";
import { StrataHeaderLendContext } from "#/core/infra/component/strata-header-lend-context";
import { StrataSectionStack } from "#/core/infra/component/strata-section-stack";
import { DisplayType } from "#/core/infra/component/use-nested-entities";
import { useSectionFiltersPreserver } from "#/core/infra/component/use-section-filter";
import { saveNavPosition } from "#/core/infra/nav-restoration";
import {
  extractBranchFromPath,
  extractTrunkFromPath,
} from "#/core/infra/routes";
import {
  restoreScrollPosition,
  saveScrollPosition,
} from "#/core/infra/scroll-restoration";
import { strataTrunkTitle } from "#/core/infra/strata/strata-trunk-title";

/** How long a page that makes an entity keeps taking the focus into its name. */
const NAME_WATCH_MS = 2000;

interface EntityPanelCommonProps {
  /** What it is about. Left out, it is the name its route has. */
  title?: string;
  /** What is so about it, such as that it is archived. */
  chips?: readonly ColumnChip[];
  /** What else can be done with it, behind `⋯`. */
  menu?: readonly ColumnMenuEntry[];
  /**
   * The panel id for the sections in it, which makes them a stack:
   * they can be collapsed, and split out into columns. Left out where the
   * panel has no sections to stack, or does it itself.
   */
  sectionsPanelId?: string;
  /**
   * Whether the panel has a place among the items of the column before it, with
   * `o` and `p` to move along them. Leave it on for an item of a list. Turn it
   * off for a place that is not an item, such as a page of an organisation, which
   * the column before it only links to.
   */
  showPosition?: boolean;
  /**
   * Whether what is drawn selected in the panel is the item whose page is open
   * beside it, and not the item `j` and `k` were last on. Turn it on for a panel
   * that is a menu of places, such as an organisation, where the open one is the
   * only one that means anything and a stale pick would say the wrong place.
   */
  selectionFollowsPage?: boolean;
}

/** An entity or a page that makes one: it has a form, and nothing else is a list. */
interface EntityPanelLeafProps {
  /** A leaflet is the side detail of a leaf. */
  kind: "leaf" | "leaflet";
  /** Keeps the panel's scroll as it was, and remounts it for another entity. */
  fakeKey: string;
  inputsEnabled: boolean;
  /**
   * Where the "close this panel" control goes. Left out where the panel has no
   * parent to return to, and then that control isn't shown at all.
   */
  returnLocation?: string;
  disabled?: boolean;
  /** Form intents the panel's content handles itself, instead of submitting. */
  intentHandlers?: IntentHandlers;
  /**
   * Controls in the header, such as a button to the entity's settings, small
   * and folded when there is no room. What submits a form of the body names it
   * (`ActionSingle`'s `form`), as the header is a form of its own.
   */
  actions?: JSX.Element;
}

/** What a list has, which an entity that is one and the first column share. */
interface EntityPanelListProps {
  inputsEnabled?: boolean;
  /** How many items the list holds after its filters. */
  count?: number;
  /** Controls in the header, such as the list's filters, small and folded when there is no room. */
  actions?: JSX.Element;
}

/** An entity that is also a list of others, with a way to make one. */
interface EntityPanelBranchProps extends EntityPanelListProps {
  kind: "branch";
  returnLocation: string;
}

/**
 * The first column of a place, a list (the apps, the members): it is always
 * there, so it has no way to close it, and it is not an entity, so it has no
 * place in a list and no stack of sections. Its title is the place on the rail,
 * unless it says one.
 */
interface EntityPanelTrunkProps extends EntityPanelListProps {
  kind: "trunk";
}

export type EntityPanelProps = EntityPanelCommonProps &
  (EntityPanelLeafProps | EntityPanelBranchProps | EntityPanelTrunkProps);

const NO_INTENT_HANDLERS: IntentHandlers = {};

const DISPLAY_TYPES = {
  trunk: DisplayType.TRUNK,
  branch: DisplayType.BRANCH,
  leaf: DisplayType.LEAF,
  leaflet: DisplayType.LEAFLET,
} as const;

/**
 * A column of a route: the header with its title, chips, position and `⋯` menu,
 * over the content and the sections stack. A `branch` is an entity that is also
 * a list (a count and controls in the header, its own way to create an item
 * among them); a `leaf` and a `leaflet`, which is its side detail, are the
 * entity or the page that creates one, and may handle form intents themselves;
 * a `trunk` is the list that starts a place, with none of what is of an entity.
 * The ids of the parts keep the kind (`leaf-panel-content`), which the tests
 * find them by.
 */
export function EntityPanel(props: PropsWithChildren<EntityPanelProps>) {
  const location = useLocation();
  // Closing a panel goes back to whatever is under it filtered as it was.
  const preserveFilters = useSectionFiltersPreserver();
  const containerRef = useRef<HTMLDivElement>(null);
  const column = useStrataColumn(DISPLAY_TYPES[props.kind]);
  const shellMenu = useContext(ShellMenuContext);

  const list = props.kind === "branch" || props.kind === "trunk" ? props : null;
  const leaf = props.kind === "branch" || props.kind === "trunk" ? null : props;
  const isLeaf = leaf !== null;
  const isTrunk = props.kind === "trunk";
  const followsPage = props.selectionFollowsPage === true;
  const pageToFollow = followsPage ? location.pathname : null;
  // What the ids of its parts start with.
  const prefix = isLeaf ? "leaf" : props.kind;
  const inputsEnabled = props.inputsEnabled ?? false;
  const intentHandlers = leaf?.intentHandlers ?? NO_INTENT_HANDLERS;
  // Scroll is kept for the panel, and it is remounted, by this.
  const scrollKey =
    leaf !== null
      ? leaf.fakeKey
      : isTrunk
        ? extractTrunkFromPath(location.pathname)
        : extractBranchFromPath(location.pathname);

  // Its place among the items of the list before it, for the header, and `o`
  // and `p` to move along it while it has the focus.
  const position = useStrataPosition(
    isTrunk || props.showPosition === false
      ? null
      : (column.column?.key ?? null),
    column.column !== null && (column.column.focused || column.column.alone),
  );

  // A panel whose header has controls of its own (the one that is a form, which
  // is not a first column's list) hands the first card of its content its row,
  // as the first section of a stack has it.
  const showControls = leaf?.disabled !== true;
  const lendsToHeader = isTrunk || showControls;
  const lendsToCards = props.sectionsPanelId === undefined && lendsToHeader;

  const children = (
    <IntentInterceptorProvider handlers={intentHandlers}>
      {props.sectionsPanelId === undefined ? (
        <StrataHeaderLendContext.Provider value={lendsToCards}>
          {props.children}
        </StrataHeaderLendContext.Provider>
      ) : (
        <StrataSectionStack
          panelId={props.sectionsPanelId}
          lendsToHeader={lendsToHeader}
        >
          {props.children}
        </StrataSectionStack>
      )}
    </IntentInterceptorProvider>
  );

  // A panel that is a list, with no sections, has it as its own: `e`, `j`, `k`
  // and `↵` go through its items. One with a stack of sections leaves them to it.
  useStrataColumnItemKeys(containerRef);

  // A panel folded to a spine, as the one before the focused one is on a
  // phone, is kept mounted and keeps its scroll, but the page can move it while
  // it is out of sight (what the column on top of it does to the page). What it
  // had before is what it goes back to, and what happens to it folded is not
  // kept.
  const folded = column.column?.state === "spine";
  const foldedRef = useRef(folded);
  foldedRef.current = folded;

  useEffect(() => {
    if (containerRef.current === null) {
      return;
    }

    const theRef = containerRef.current;

    // A page that makes an entity has no scroll worth keeping.
    if (isLeaf && scrollKey.endsWith("/new")) {
      return;
    }

    function handleScrollSpecial() {
      if (!foldedRef.current) {
        saveScrollPosition(theRef, scrollKey);
      }
    }

    // Where `j` and `k` had got to is kept with the scroll.
    function handleFocusIn() {
      if (foldedRef.current) {
        return;
      }
      const position = strataNavPositionOf(theRef);
      if (position !== null) {
        if (!followsPage) {
          saveNavPosition(scrollKey, position);
        }
        mark();
      }
    }

    // What `j` and `k` were last on stays drawn selected.
    function mark() {
      const column = theRef.closest<HTMLElement>("[data-strata-column]");
      if (column !== null) {
        strataMarkNavPosition(column);
      }
    }

    restoreScrollPosition(theRef, scrollKey);
    const frame = requestAnimationFrame(mark);
    // A list that is drawn again (what an item opened changes the page, and
    // its cards with it) loses the mark with the cards it was on: it is put
    // back when nothing in the column has it.
    let remark = 0;
    const observer = new MutationObserver(() => {
      cancelAnimationFrame(remark);
      remark = requestAnimationFrame(() => {
        if (
          !foldedRef.current &&
          theRef.querySelector("[data-strata-remembered]") === null
        ) {
          mark();
        }
      });
    });
    observer.observe(theRef, { childList: true, subtree: true });
    theRef.addEventListener("scroll", handleScrollSpecial);
    theRef.addEventListener("focusin", handleFocusIn);

    return () => {
      cancelAnimationFrame(frame);
      cancelAnimationFrame(remark);
      observer.disconnect();
      theRef.removeEventListener("scroll", handleScrollSpecial);
      theRef.removeEventListener("focusin", handleFocusIn);
    };
    // A panel whose selection follows the page marks again when the page moves.
  }, [containerRef, scrollKey, isLeaf, followsPage, pageToFollow]);

  // Coming back from a spine, the panel is where it was left.
  useEffect(() => {
    const theRef = containerRef.current;
    if (folded || theRef === null || (isLeaf && scrollKey.endsWith("/new"))) {
      return;
    }
    const frame = requestAnimationFrame(() =>
      restoreScrollPosition(theRef, scrollKey),
    );
    return () => cancelAnimationFrame(frame);
  }, [folded, scrollKey, isLeaf]);

  // A page that makes an entity starts in its name, ready to type; `Escape`
  // leaves the field for the column, as it does from any other. The menu
  // or the button that made the entity may hand the focus back to where it was
  // just after the form is up, so it is tried again every frame for a while, as long
  // as the focus is nowhere in particular, and once the inputs can be written
  // in, if they could not be.
  const makesEntity =
    isLeaf &&
    (scrollKey.endsWith("/new") || /\/new(-[a-z-]+)?$/.test(location.pathname));
  const nameWaiting = useRef(false);
  useEffect(() => {
    const container = containerRef.current;
    if (!makesEntity || container === null) {
      return;
    }
    nameWaiting.current = !strataEnterName(container, false);
    // The first time the page is opened the column is still sliding in, and
    // what opened it (a menu closing, a button that gets its focus back) takes
    // the focus after the form is up, at a time nobody can tell in advance. So
    // for a short while the name is gone into again whenever the focus is
    // nowhere in particular, every frame, until the user presses a key or
    // clicks: from then on the focus is theirs.
    let watching = true;
    const stop = () => {
      watching = false;
    };
    window.addEventListener("keydown", stop, true);
    window.addEventListener("pointerdown", stop, true);
    const until = performance.now() + NAME_WATCH_MS;
    let frame = 0;
    const watch = () => {
      if (!watching || performance.now() > until) {
        return;
      }
      const active = document.activeElement;
      const typing =
        active instanceof HTMLElement &&
        active.closest("input, textarea, select") !== null &&
        active.closest("[data-strata-column]") !== null;
      if (!typing && strataEnterName(container, false)) {
        nameWaiting.current = false;
      }
      frame = requestAnimationFrame(watch);
    };
    frame = requestAnimationFrame(watch);
    return () => {
      watching = false;
      cancelAnimationFrame(frame);
      window.removeEventListener("keydown", stop, true);
      window.removeEventListener("pointerdown", stop, true);
    };
  }, [makesEntity, scrollKey]);
  useEffect(() => {
    const container = containerRef.current;
    if (inputsEnabled && nameWaiting.current && container !== null) {
      nameWaiting.current = !strataEnterName(container, false);
    }
  }, [inputsEnabled]);

  // What is not an entity of its own is called what its route calls it.
  const routeLabel = useRouteLabel();
  const title =
    props.title ??
    (isTrunk
      ? strataTrunkTitle(location.pathname, [
          ...shellMenu.entries,
          ...shellMenu.ownEntries,
        ])
      : (routeLabel ?? "Detail"));

  const header = (
    <ColumnHeader
      id={`${prefix}-panel-controls`}
      title={title}
      count={list?.count}
      position={position}
      chips={props.chips}
      controls={list?.actions ?? leaf?.actions}
      slot={lendsToHeader ? (column.column?.key ?? undefined) : undefined}
      menu={props.menu}
      close={
        props.kind === "trunk" || props.returnLocation === undefined
          ? undefined
          : {
              to: preserveFilters(props.returnLocation),
              label: "Close",
              title: "Close",
            }
      }
    />
  );

  const body = (
    <>
      {isTrunk
        ? header
        : showControls && (
            <Form
              id={`${prefix}-panel-form`}
              method="post"
              onSubmit={(event) => interceptIntentSubmit(event, intentHandlers)}
            >
              {header}
            </Form>
          )}

      <div
        id={`${prefix}-panel-content`}
        ref={containerRef}
        data-strata-scroll
        // A panel whose selection follows the page keeps no place of its own.
        {...(followsPage ? {} : { [STRATA_NAV_KEY_ATTRIBUTE]: scrollKey })}
      >
        <Stack spacing={2}>{children}</Stack>
        {isLeaf && <Box sx={{ height: "4rem" }}></Box>}
      </div>
    </>
  );

  return (
    <StrataColumnFrame
      id={`${props.kind}-panel`}
      key={scrollKey}
      column={column.column}
      label={
        isTrunk ? "list" : props.kind === "leaflet" ? "side detail" : "detail"
      }
      onFocus={column.focus}
      fallbackLeft={column.offsetLeft}
      animate={column.animate}
    >
      {body}
    </StrataColumnFrame>
  );
}
