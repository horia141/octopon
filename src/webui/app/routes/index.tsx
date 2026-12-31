import { GLOBAL_PROPERTIES } from "@octopon/core/config-server";
import { getGuestApiClient } from "@octopon/core/infra/api-clients.server";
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
    <main>
      <h1>{publicName}</h1>
      <p>{description}</p>
      <ul>
        <li>The server {serverWorks ? "works" : "does not work"}</li>
        {serverWorks && (
          <li>The database {databaseWorks ? "works" : "does not work"}</li>
        )}
      </ul>
    </main>
  );
}
