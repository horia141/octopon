import { Alert, AlertTitle, Box } from "@mui/material";
import { Env } from "@octopon/webapi-client";
import { StatusCodes } from "http-status-codes";
import { useContext } from "react";
import type { Params } from "react-router";
import { isRouteErrorResponse, useParams, useRouteError } from "react-router";

import { GlobalPropertiesContext } from "#/core/config-client";
import { EntityPanel } from "#/core/infra/component/layout/entity-panel";
import { LifecyclePanel } from "#/core/infra/component/layout/lifecycle-panel";
import { StandaloneContainer } from "#/core/infra/component/layout/standalone-container";

function ErrorDevDetails({ error }: { error: unknown }) {
  const globalProperties = useContext(GlobalPropertiesContext);

  if (globalProperties.env === Env.PRODUCTION) {
    return null;
  }

  if (isRouteErrorResponse(error)) {
    return (
      <Box sx={{ overflowX: "auto" }}>
        <pre>{error.statusText}</pre>
        <pre>{JSON.stringify(error.data, null, 2)}</pre>
      </Box>
    );
  }

  if (error instanceof Error) {
    return (
      <Box sx={{ overflowX: "auto" }}>
        <pre>{error.message}</pre>
        <pre>{error.stack}</pre>
      </Box>
    );
  }

  return null;
}

function NotFoundAlert({ label }: { label: string }) {
  return (
    <Alert severity="warning">
      <AlertTitle>Error</AlertTitle>
      {label}
    </Alert>
  );
}

function GenericErrorAlert({
  label,
  error,
}: {
  label: string;
  error: unknown;
}) {
  return (
    <Alert severity="error">
      <AlertTitle>Danger</AlertTitle>
      {label}
      <ErrorDevDetails error={error} />
    </Alert>
  );
}

function UnknownErrorAlert() {
  return (
    <Alert severity="error">
      <AlertTitle>Critical</AlertTitle>
      Unknown error!
    </Alert>
  );
}

/**
 * What the error means for the user, independent of where it is shown. The
 * server-side handlers in `errors.server.ts` turn API failures into responses,
 * so anything a loader or action threw arrives here as either a route error
 * response or a plain error.
 */
type ErrorKind = "not-found" | "error" | "unknown";

function classifyError(error: unknown): ErrorKind {
  if (isRouteErrorResponse(error)) {
    return error.status === StatusCodes.NOT_FOUND ? "not-found" : "error";
  }

  return error instanceof Error ? "error" : "unknown";
}

interface ErrorLabels {
  /** Left out for a page that has nothing to find. */
  notFound?: () => string;
  error: () => string;
}

function ErrorAlert(props: { labelsFor: ErrorLabels }) {
  const error = useRouteError();

  switch (classifyError(error)) {
    case "not-found":
      if (props.labelsFor.notFound !== undefined) {
        return <NotFoundAlert label={props.labelsFor.notFound()} />;
      }
    // falls through
    case "error":
      return (
        <GenericErrorAlert label={props.labelsFor.error()} error={error} />
      );
    case "unknown":
      return <UnknownErrorAlert />;
  }
}

/** What shows instead of a page that has no other boundary around it. */
export function makeRootErrorBoundary(labelsFor: ErrorLabels) {
  function ErrorBoundary() {
    return (
      <StandaloneContainer>
        <LifecyclePanel>
          <ErrorAlert labelsFor={labelsFor} />
        </LifecyclePanel>
      </StandaloneContainer>
    );
  }

  return ErrorBoundary;
}

/** What shows instead of the first column of a place, with the menu around it. */
export function makeTrunkErrorBoundary(title: string, labelsFor: ErrorLabels) {
  function ErrorBoundary() {
    return (
      <EntityPanel kind="trunk" key="error" title={title}>
        <ErrorAlert labelsFor={labelsFor} />
      </EntityPanel>
    );
  }

  return ErrorBoundary;
}

/** What shows instead of a list that was opened from the first column of a place. */
export function makeBranchErrorBoundary(
  returnLocation: (params: Params) => string,
  labelsFor: ErrorLabels,
) {
  function ErrorBoundary() {
    return (
      <EntityPanel
        kind="branch"
        key="error"
        inputsEnabled={true}
        returnLocation={returnLocation(useParams())}
      >
        <ErrorAlert labelsFor={labelsFor} />
      </EntityPanel>
    );
  }

  return ErrorBoundary;
}

/** What shows instead of what was opened from a list, which stays beside it. */
export function makeLeafErrorBoundary(
  returnLocation: string | ((params: Params) => string),
  labelsFor: ErrorLabels,
) {
  function ErrorBoundary() {
    const params = useParams();
    return (
      <EntityPanel
        kind="leaf"
        key="error"
        fakeKey="error"
        inputsEnabled={true}
        returnLocation={
          typeof returnLocation === "string"
            ? returnLocation
            : returnLocation(params)
        }
      >
        <ErrorAlert labelsFor={labelsFor} />
      </EntityPanel>
    );
  }

  return ErrorBoundary;
}

/** What shows instead of the side detail of a leaf, which stays beside it. */
export function makeLeafletErrorBoundary(
  returnLocation: (params: Params) => string,
  labelsFor: ErrorLabels,
) {
  function ErrorBoundary() {
    return (
      <EntityPanel
        kind="leaflet"
        key="error"
        fakeKey="error"
        inputsEnabled={true}
        returnLocation={returnLocation(useParams())}
      >
        <ErrorAlert labelsFor={labelsFor} />
      </EntityPanel>
    );
  }

  return ErrorBoundary;
}
