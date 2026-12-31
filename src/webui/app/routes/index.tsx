import { Alert, Typography } from "@mui/material";
import { GLOBAL_PROPERTIES } from "@octopon/core/config-server";
import { getGuestApiClient } from "@octopon/core/infra/api-clients.server";
import { LifecyclePanel } from "@octopon/core/infra/component/layout/lifecycle-panel";
import { StandaloneContainer } from "@octopon/core/infra/component/layout/standalone-container";
import { SectionCard } from "@octopon/core/infra/component/section-card";
import type { LoaderFunctionArgs } from "react-router";
import { useLoaderData } from "react-router";

export async function loader({ request }: LoaderFunctionArgs) {
  const { publicName, description } = GLOBAL_PROPERTIES;

  try {
    const result = await getGuestApiClient(request).health.healthCheck({});
    return {
      publicName,
      description,
      serverWorks: true,
      databaseWorks: result.database_works,
    };
  } catch (error) {
    // That it does not work is what this page is there to say.
    console.error(error);
    return {
      publicName,
      description,
      serverWorks: false,
      databaseWorks: false,
    };
  }
}

/** Whether everything works. It is here until there is something to use. */
export default function Index() {
  const { publicName, description, serverWorks, databaseWorks } =
    useLoaderData<typeof loader>();

  return (
    <StandaloneContainer>
      <LifecyclePanel narrow>
        <SectionCard title="Status">
          <Typography variant="h1">{publicName}</Typography>
          <Typography color="textSecondary">{description}</Typography>
          <Check what="server" works={serverWorks} />
          {serverWorks && <Check what="database" works={databaseWorks} />}
        </SectionCard>
      </LifecyclePanel>
    </StandaloneContainer>
  );
}

function Check(props: { what: string; works: boolean }) {
  return (
    <Alert severity={props.works ? "success" : "error"}>
      The {props.what} {props.works ? "works" : "does not work"}
    </Alert>
  );
}
