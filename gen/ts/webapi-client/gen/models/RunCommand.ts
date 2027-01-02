/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { EntityId } from './EntityId';
import type { EntityName } from './EntityName';
import type { RunCommandKind } from './RunCommandKind';
import type { RunCommandStatus } from './RunCommandStatus';
import type { Timestamp } from './Timestamp';
/**
 * Something that somebody told a run.
 *
 * It is saved with the request that says it, and only then sent to the worker.
 *
 */
export type RunCommand = {
    ref_id: EntityId;
    version: number;
    archived: boolean;
    archival_reason?: (string | null);
    created_time: Timestamp;
    last_modified_time: Timestamp;
    archived_time?: (Timestamp | null);
    name: EntityName;
    run_ref_id: string;
    number: number;
    user_ref_id: EntityId;
    kind: RunCommandKind;
    text: string;
    question_id?: (string | null);
    status: RunCommandStatus;
};

