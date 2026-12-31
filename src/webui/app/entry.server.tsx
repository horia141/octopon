import { PassThrough } from "node:stream";

import { GLOBAL_PROPERTIES } from "@octopon/core/config-server";
import { registerApiClients } from "@octopon/core/infra/api-clients.server";
import {
  AUTH_TOKEN_NAME,
  ENV_HEADER,
  INSTANCE_HEADER,
  UNIVERSE_HEADER,
  VERSION_HEADER,
} from "@octopon/core/infra/names";
import { createReadableStreamFromReadable } from "@react-router/node";
import { renderToPipeableStream } from "react-dom/server";
import type { EntryContext } from "react-router";
import { ServerRouter } from "react-router";

import { SERVICE_PROPERTIES } from "~/logic/config.server";
import { getSession } from "~/sessions";

// Tell core how this site builds an API client.
registerApiClients({
  webApiServerUrl: SERVICE_PROPERTIES.webApiServerUrl,
  getAuthToken: async (request) => {
    const session = await getSession(request.headers.get("Cookie"));
    return session.get(AUTH_TOKEN_NAME);
  },
  loginPath: "/app/lifecycle/login/local/login",
});

// What a page still waits for after this long is given up on. The page itself gets a little
// longer, so that React does not cut a stream that is within its budget.
export const streamTimeout = 5000;
const ABORT_DELAY = streamTimeout + 1000;

export default function handleRequest(
  request: Request,
  responseStatusCode: number,
  responseHeaders: Headers,
  routerContext: EntryContext,
): Promise<Response> {
  return new Promise((resolve, reject) => {
    let didError = false;

    const { pipe, abort } = renderToPipeableStream(
      <ServerRouter context={routerContext} url={request.url} />,
      {
        onShellReady() {
          const body = new PassThrough();
          body.on("close", () => clearTimeout(giveUp));

          // Say the encoding outright. Left to guess, the browser can read UTF-8 as Latin-1,
          // and every page with a character outside ASCII then fails to hydrate.
          responseHeaders.set("Content-Type", "text/html; charset=utf-8");
          responseHeaders.set(UNIVERSE_HEADER, GLOBAL_PROPERTIES.universe);
          responseHeaders.set(ENV_HEADER, GLOBAL_PROPERTIES.env);
          responseHeaders.set(INSTANCE_HEADER, GLOBAL_PROPERTIES.instance);
          responseHeaders.set(VERSION_HEADER, GLOBAL_PROPERTIES.version);
          responseHeaders.set("X-Frame-Options", "DENY");

          resolve(
            // Not Node's own `Readable.toWeb`: when the client goes away with data still
            // queued, it writes to the closed stream from an event handler, which nothing can
            // catch and which ends the process.
            new Response(createReadableStreamFromReadable(body), {
              headers: responseHeaders,
              status: didError ? 500 : responseStatusCode,
            }),
          );

          pipe(body);
        },
        onShellError(error: unknown) {
          clearTimeout(giveUp);
          reject(error);
        },
        onError(error: unknown) {
          didError = true;
          console.error(error);
        },
      },
    );

    const giveUp = setTimeout(abort, ABORT_DELAY);
  });
}
