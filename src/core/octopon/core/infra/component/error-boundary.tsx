import { Alert, AlertTitle, Box } from "@mui/material";
import { Env } from "@octopon/webapi-client";
import { StatusCodes } from "http-status-codes";
import { useContext } from "react";
import { isRouteErrorResponse, useRouteError } from "react-router";

import { GlobalPropertiesContext } from "#/core/config-client";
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

interface RootErrorLabels {
  /** Left out for a page that has nothing to find. */
  notFound?: () => string;
  error: () => string;
}

function RootErrorAlert(props: { labelsFor: RootErrorLabels }) {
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
export function makeRootErrorBoundary(labelsFor: RootErrorLabels) {
  function ErrorBoundary() {
    return (
      <StandaloneContainer>
        <LifecyclePanel>
          <RootErrorAlert labelsFor={labelsFor} />
        </LifecyclePanel>
      </StandaloneContainer>
    );
  }

  return ErrorBoundary;
}
