/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { EntityId } from './EntityId';
import type { QuickEditStatus } from './QuickEditStatus';
import type { QuickEditText } from './QuickEditText';
import type { SourceChangeId } from './SourceChangeId';
import type { Timestamp } from './Timestamp';
import type { UserName } from './UserName';
/**
 * What people see of a quick edit, but for what was said in it.
 */
export type QuickEditSummary = {
    version: number;
    ref_id: EntityId;
    app_ref_id: EntityId;
    started_by: UserName;
    created_time: Timestamp;
    wish: QuickEditText;
    status: QuickEditStatus;
    problem?: (string | null);
    has_changes: boolean;
    change_id?: (SourceChangeId | null);
    cost_usd: number;
    cost_limit_usd: number;
};

