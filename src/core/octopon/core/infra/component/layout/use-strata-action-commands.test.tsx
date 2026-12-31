import { act, screen, waitFor } from "@testing-library/react";
import { useEffect, useRef } from "react";
import { Form } from "react-router";
import { beforeEach, describe, expect, it } from "vitest";

import type { StrataCommand } from "#/core/infra/component/layout/strata-command";
import { useStrataActionCommands } from "#/core/infra/component/layout/use-strata-action-commands";
import {
  ActionSingle,
  NavSingle,
} from "#/core/infra/component/section-actions";
import { renderWithProviders } from "#/core/testing/render";

// What the section offered, the last time it was drawn.
const offered: { commands: StrataCommand[] } = { commands: [] };

function Section({ inputsEnabled = true }: { inputsEnabled?: boolean }) {
  const ref = useRef<HTMLFormElement>(null);
  const commands = useStrataActionCommands(
    ref,
    [
      NavSingle({ text: "Open", link: "/next" }),
      ActionSingle({ text: "Archive", value: "archive" }),
    ],
    inputsEnabled,
  );
  useEffect(() => {
    offered.commands = commands;
  });
  return <Form ref={ref} method="post" action="/save" />;
}

describe("useStrataActionCommands", () => {
  beforeEach(() => {
    offered.commands = [];
  });

  it("offers a section's actions as commands that do what their buttons do", async () => {
    const posted: string[] = [];
    const { container } = renderWithProviders(<Section />, {
      path: "/here",
      routes: [
        {
          path: "/save",
          action: async ({ request }) => {
            posted.push(String((await request.formData()).get("intent")));
            return null;
          },
        },
        { path: "/next", Component: () => <p>next page</p> },
      ],
    });
    await waitFor(() => expect(container.querySelector("form")).toBeTruthy());

    expect(offered.commands.map((it) => it.label)).toEqual(["Open", "Archive"]);

    await act(async () => {
      offered.commands[1].run();
    });
    await waitFor(() => expect(posted).toEqual(["archive"]));
  });

  it("goes where a link of the section leads", async () => {
    renderWithProviders(<Section />, {
      path: "/here",
      routes: [{ path: "/next", Component: () => <p>next page</p> }],
    });
    await waitFor(() => expect(offered.commands.length).toBeGreaterThan(0));

    await act(async () => {
      offered.commands[0].run();
    });

    expect(await screen.findByText("next page")).toBeTruthy();
  });

  it("offers them disabled while the inputs are", async () => {
    renderWithProviders(<Section inputsEnabled={false} />);

    await waitFor(() => expect(offered.commands.length).toBeGreaterThan(0));
    expect(offered.commands.every((it) => it.disabled)).toBe(true);
  });
});
