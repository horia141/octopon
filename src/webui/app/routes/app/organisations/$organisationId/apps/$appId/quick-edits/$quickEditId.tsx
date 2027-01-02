import { Conversation } from "@octopon/core/builder/sub/quick_edit/component/conversation";
import { WhatChanged } from "@octopon/core/builder/sub/quick_edit/component/what-changed";
import {
  isAgentAtIt,
  quickEditStatusName,
} from "@octopon/core/builder/sub/quick_edit/status";
import { useQuickEditConversation } from "@octopon/core/builder/sub/quick_edit/use-quick-edit-conversation";
import { usdOf } from "@octopon/core/common/money";
import { noErrorNoData } from "@octopon/core/infra/action-result";
import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import { makeLeafletErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { EntityPanel } from "@octopon/core/infra/component/layout/entity-panel";
import { StrataSection } from "@octopon/core/infra/component/strata-section";
import { DisplayType } from "@octopon/core/infra/component/use-nested-entities";
import {
  handleActionApiError,
  handleLoaderApiError,
} from "@octopon/core/infra/errors.server";
import {
  RefIdSchema,
  appHistory,
  appQuickEdits,
} from "@octopon/core/infra/routes";
import { standardShouldRevalidate } from "@octopon/core/infra/section-filters";
import type { StrataHandle } from "@octopon/core/infra/strata/strata-handle";
import type { StrataLabelInput } from "@octopon/core/infra/strata/strata-label";
import type { LoadQuickEditResult } from "@octopon/webapi-client";
import type { ActionFunctionArgs, LoaderFunctionArgs } from "react-router";
import { useLoaderData } from "react-router";
import { z } from "zod";
import { parseForm } from "zodix";

const ParamsSchema = z.object({
  organisationId: RefIdSchema,
  appId: RefIdSchema,
  quickEditId: RefIdSchema,
});

const QuickEditFormSchema = z.discriminatedUnion("intent", [
  z.object({ intent: z.literal("say"), text: z.string() }),
  z.object({
    intent: z.literal("answer"),
    questionId: z.string(),
    text: z.string(),
  }),
  z.object({ intent: z.literal("go-on"), text: z.string().trim() }),
  z.object({ intent: z.literal("try-again") }),
  z.object({ intent: z.literal("stop") }),
  z.object({ intent: z.literal("accept") }),
  z.object({ intent: z.literal("discard") }),
]);

export const handle = {
  displayType: DisplayType.LEAFLET,
  label: ({ loaderData }: StrataLabelInput) =>
    (loaderData as LoadQuickEditResult | undefined)?.quick_edit.wish ??
    "Quick edit",
  strata: { size: "B", grow: true } satisfies StrataHandle,
};

export async function loader({ request, params }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { organisationId, appId, quickEditId } = ParamsSchema.parse(params);
    const about = { organisation_ref_id: organisationId, ref_id: quickEditId };
    const [{ quick_edit, more_cost_usd: moreCostUsd }, news, { files }] =
      await Promise.all([
        apiClient.useCase.loadQuickEdit(about),
        // All of it, so that the page has it from the start. What comes next is followed.
        apiClient.useCase.followQuickEdit({ ...about, after: null }),
        apiClient.useCase.loadQuickEditDiff(about),
      ]);
    return { organisationId, appId, quick_edit, moreCostUsd, news, files };
  } catch (error) {
    handleLoaderApiError(error);
  }
}

export async function action({ request, params }: ActionFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { organisationId, quickEditId } = ParamsSchema.parse(params);
    const about = { organisation_ref_id: organisationId, ref_id: quickEditId };
    const form = await parseForm(request, QuickEditFormSchema);

    switch (form.intent) {
      case "say":
        await apiClient.useCase.sayToQuickEdit({ ...about, text: form.text });
        break;
      case "answer":
        await apiClient.useCase.answerQuickEdit({
          ...about,
          question_id: form.questionId,
          text: form.text,
        });
        break;
      case "go-on":
        await apiClient.useCase.goOnWithQuickEdit({
          ...about,
          text: form.text === "" ? null : form.text,
        });
        break;
      case "try-again":
        await apiClient.useCase.sayToQuickEdit({ ...about, text: "Try again" });
        break;
      case "stop":
        await apiClient.useCase.stopQuickEdit(about);
        break;
      case "accept":
        await apiClient.useCase.acceptQuickEdit(about);
        break;
      case "discard":
        await apiClient.useCase.discardQuickEdit(about);
        break;
    }
    return noErrorNoData();
  } catch (error) {
    return handleActionApiError(error);
  }
}

export const shouldRevalidate = standardShouldRevalidate;

/** A quick edit: what is said and done in it, and what it would change. */
export default function QuickEdit() {
  const { quick_edit: quickEdit } = useLoaderData<typeof loader>();
  // Another one starts anew.
  return <OneQuickEdit key={quickEdit.ref_id} />;
}

function OneQuickEdit() {
  const { organisationId, appId, moreCostUsd, news, files, ...loaded } =
    useLoaderData<typeof loader>();
  const address = appQuickEdits(
    organisationId,
    appId,
    loaded.quick_edit.ref_id,
  );
  const { conversation, isConnected } = useQuickEditConversation(address, news);
  const { quickEdit } = conversation;

  return (
    <EntityPanel
      kind="leaflet"
      fakeKey={`apps/${appId}/quick-edits/${quickEdit.ref_id}`}
      returnLocation={appQuickEdits(organisationId, appId)}
      inputsEnabled={true}
      sectionsPanelId="quick-edit"
      chips={[
        {
          id: "status",
          label: quickEditStatusName(quickEdit.status),
          title: "How far it is",
          live: isAgentAtIt(quickEdit.status),
        },
        {
          id: "cost",
          label: usdOf(quickEdit.cost_usd),
          title: `What it cost so far, of at most ${usdOf(quickEdit.cost_limit_usd)}`,
        },
      ]}
    >
      <StrataSection
        id="conversation"
        title="Conversation"
        split={{ size: 2, grow: true }}
      >
        <Conversation
          conversation={conversation}
          moreCostUsd={moreCostUsd}
          address={address}
          isConnected={isConnected}
        />
      </StrataSection>
      <StrataSection
        id="what-changed"
        title="What changed"
        summary={
          files.length === 0
            ? undefined
            : files.length === 1
              ? "1 file"
              : `${files.length} files`
        }
        split={{ size: 3, grow: true }}
      >
        <WhatChanged
          quickEdit={quickEdit}
          files={files}
          history={appHistory(
            organisationId,
            appId,
            quickEdit.change_id ?? undefined,
          )}
        />
      </StrataSection>
    </EntityPanel>
  );
}

export const ErrorBoundary = makeLeafletErrorBoundary(
  ({ organisationId, appId }) =>
    appQuickEdits(organisationId as string, appId as string),
  {
    notFound: () => "There is no such quick edit.",
    error: () => "Something went wrong with opening the quick edit.",
  },
);
