/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { EntityId } from './EntityId';
import type { EntityName } from './EntityName';
import type { QuickEditStage } from './QuickEditStage';
import type { QuickEditText } from './QuickEditText';
import type { SourceChangeId } from './SourceChangeId';
import type { Timestamp } from './Timestamp';
/**
 * One change to an app that an agent makes.
 *
 * It belongs to the app, and not to who started it. What is said and done in it is in its run,
 * and the files are on a branch of the source of the app.
 *
 */
export type QuickEdit = {
    ref_id: EntityId;
    version: number;
    archived: boolean;
    archival_reason?: (string | null);
    created_time: Timestamp;
    last_modified_time: Timestamp;
    archived_time?: (Timestamp | null);
    name: EntityName;
    organisation_ref_id: string;
    app_ref_id: EntityId;
    run_ref_id: EntityId;
    started_by_user_ref_id: EntityId;
    wish: QuickEditText;
    stage: QuickEditStage;
    based_on: SourceChangeId;
    has_changes: boolean;
    change_id?: (SourceChangeId | null);
};

