import { Box, Link } from "@mui/material";
import { Fragment } from "react";
import { Link as RouterLink } from "react-router";

import { strataType } from "#/core/infra/component/strata-tokens";
import { useSectionFiltersPreserver } from "#/core/infra/component/use-section-filter";
import { appFolder } from "#/core/infra/routes";

interface FolderPathProps {
  organisationId: string;
  appId: string;
  /** Not the top one, which is in no other. */
  folder: string;
}

/** Where a folder is in an app, with a way to each of those that it is in. */
export function FolderPath(props: FolderPathProps) {
  const preserveFilters = useSectionFiltersPreserver();
  const names = props.folder.split("/");

  return (
    <Box
      component="nav"
      aria-label="Folder"
      sx={{
        px: "0.75rem",
        fontFamily: (theme) => theme.typography.caption.fontFamily,
        fontSize: strataType.path.size,
        overflowWrap: "anywhere",
      }}
    >
      {["Top", ...names].map((name, depth) => (
        <Fragment key={depth}>
          {depth > 0 && " / "}
          {depth === names.length ? (
            <span aria-current="page">{name}</span>
          ) : (
            <Link
              component={RouterLink}
              to={preserveFilters(
                appFolder(
                  props.organisationId,
                  props.appId,
                  names.slice(0, depth).join("/"),
                ),
              )}
            >
              {name}
            </Link>
          )}
        </Fragment>
      ))}
    </Box>
  );
}
