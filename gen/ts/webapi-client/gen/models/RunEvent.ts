/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { AgentPlan } from './AgentPlan';
import type { AgentQuestion } from './AgentQuestion';
import type { AgentSaid } from './AgentSaid';
import type { AgentToolUse } from './AgentToolUse';
import type { AgentWriting } from './AgentWriting';
import type { RunCommandChanged } from './RunCommandChanged';
import type { RunEventId } from './RunEventId';
import type { RunTurnEnded } from './RunTurnEnded';
import type { RunWorkerSign } from './RunWorkerSign';
import type { Timestamp } from './Timestamp';
/**
 * Something that the worker of a run said, with its place in the run.
 */
export type RunEvent = {
    event_id: RunEventId;
    time: Timestamp;
    what: (AgentWriting | AgentSaid | AgentToolUse | AgentPlan | AgentQuestion | RunCommandChanged | RunTurnEnded | RunWorkerSign);
};

