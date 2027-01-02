/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { QuickEditMessage } from './QuickEditMessage';
import type { QuickEditSummary } from './QuickEditSummary';
import type { RunEvent } from './RunEvent';
import type { RunEventId } from './RunEventId';
/**
 * What is new in a quick edit.
 */
export type FollowQuickEditResult = {
    quick_edit?: (QuickEditSummary | null);
    messages?: (Array<QuickEditMessage> | null);
    events: Array<RunEvent>;
    through?: (RunEventId | null);
};

