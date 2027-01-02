/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { AppName } from './AppName';
import type { EntityId } from './EntityId';
import type { QuickEditText } from './QuickEditText';
import type { SourceBranch } from './SourceBranch';
import type { SourceBundle } from './SourceBundle';
/**
 * What the agent of a quick edit gets.
 */
export type QuickEditBrief = {
    quick_edit_ref_id: EntityId;
    app_name: AppName;
    wish: QuickEditText;
    branch: SourceBranch;
    source?: (SourceBundle | null);
};

