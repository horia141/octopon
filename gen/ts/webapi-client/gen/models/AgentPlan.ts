/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { AgentPlanStep } from './AgentPlanStep';
/**
 * What an agent is working through. Each one replaces the one before it.
 */
export type AgentPlan = {
    steps: Array<AgentPlanStep>;
    kind: AgentPlan.kind;
};
export namespace AgentPlan {
    export enum kind {
        AGENT_PLAN = 'agent-plan',
    }
}

