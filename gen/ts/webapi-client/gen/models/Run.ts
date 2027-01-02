/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { EntityId } from './EntityId';
import type { RunPayload } from './RunPayload';
import type { RunStatus } from './RunStatus';
import type { Timestamp } from './Timestamp';
/**
 * One execution of a use case that an agent works for.
 *
 * It belongs to whatever its use case is about, which has its id. What is the same for all
 * of them is here: what the agent was told, how far it is, and what it costs.
 *
 */
export type Run = {
    ref_id: EntityId;
    version: number;
    archived: boolean;
    archival_reason?: (string | null);
    created_time: Timestamp;
    last_modified_time: Timestamp;
    archived_time?: (Timestamp | null);
    use_case: string;
    status: RunStatus;
    context_str: string;
    brief?: (RunPayload | null);
    epoch: number;
    has_worker: boolean;
    lost_worker_count: number;
    problem?: (string | null);
    session_id?: (string | null);
    cost_limit_usd: number;
    cost_usd: number;
    command_count: number;
};

