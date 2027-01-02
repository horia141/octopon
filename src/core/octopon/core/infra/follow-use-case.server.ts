import type { ApiClient, OpenAPIConfig } from "@octopon/webapi-client";

/**
 * The news of a use case that follows something, as the web API sends them while it happens:
 * server-sent events, each with a result. This is the answer of a route that an `EventSource` of
 * the page asks. It asks again each time that this ends, with the last place that it knows, which
 * `placeToGoOnFrom` reads.
 */
export async function followUseCase(
  apiClient: ApiClient,
  path: string,
  args: object,
  signal: AbortSignal,
): Promise<Response> {
  // The generated client only takes whole answers.
  const config: OpenAPIConfig = apiClient.request.config;
  let response: Response;
  try {
    response = await fetch(`${config.BASE}${path}`, {
      method: "POST",
      headers: {
        ...(config.HEADERS as Record<string, string>),
        Authorization: `Bearer ${config.TOKEN as string}`,
        "Content-Type": "application/json",
        Accept: EVENT_STREAM,
      },
      body: JSON.stringify(args),
      signal,
    });
  } catch {
    // It is starting again, or the page is gone. Who is still there asks again.
    return new Response(null, { status: 503 });
  }
  if (!response.ok) {
    return new Response(null, { status: response.status });
  }
  return new Response(untilItBreaks(response.body as ReadableStream), {
    headers: {
      "Content-Type": EVENT_STREAM,
      // What is in between would keep some of it back to make it smaller.
      "Cache-Control": "no-cache, no-transform",
    },
  });
}

const EVENT_STREAM = "text/event-stream";

/** The same, but losing the connection is an end like any other, and nothing that went wrong. */
function untilItBreaks(
  body: ReadableStream<Uint8Array>,
): ReadableStream<Uint8Array> {
  const reader = body.getReader();
  return new ReadableStream({
    async pull(controller) {
      try {
        const { done, value } = await reader.read();
        if (done) {
          controller.close();
        } else {
          controller.enqueue(value);
        }
      } catch {
        controller.close();
      }
    },
    cancel: () => reader.cancel(),
  });
}

/** What the page has already: from the browser when it asks again, or else from the page itself. */
export function placeToGoOnFrom(request: Request): string | null {
  return (
    request.headers.get("Last-Event-ID") ??
    new URL(request.url).searchParams.get("after")
  );
}
