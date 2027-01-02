/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { AgentOutcome } from './AgentOutcome';
import type { RunPayload } from './RunPayload';
/**
 * The agent of a run is not working any more, and this is what came out.
 */
export type RunTurnEnded = {
    outcome: AgentOutcome;
    result?: (RunPayload | null);
    memory?: (string | null);
    kind: RunTurnEnded.kind;
};
export namespace RunTurnEnded {
    export enum kind {
        RUN_TURN_ENDED = 'run-turn-ended',
    }
}

