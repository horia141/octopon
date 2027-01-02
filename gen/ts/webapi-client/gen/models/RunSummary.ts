/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { RunStatus } from './RunStatus';
/**
 * How far a run is, for whoever follows it. What only the agent needs is not in it.
 */
export type RunSummary = {
    status: RunStatus;
    problem?: (string | null);
    cost_usd: number;
    cost_limit_usd: number;
};

