/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { AgentTurnEnd } from './AgentTurnEnd';
/**
 * How a turn of an agent ended, and what it took.
 */
export type AgentOutcome = {
    end: AgentTurnEnd;
    problem: string;
    cost_usd: number;
    session_id?: (string | null);
    kind: AgentOutcome.kind;
};
export namespace AgentOutcome {
    export enum kind {
        AGENT_OUTCOME = 'agent-outcome',
    }
}

