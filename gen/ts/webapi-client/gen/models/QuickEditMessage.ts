/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { RunCommandKind } from './RunCommandKind';
import type { RunCommandStatus } from './RunCommandStatus';
import type { Timestamp } from './Timestamp';
import type { UserName } from './UserName';
/**
 * Something that a member said in a quick edit, and whether the agent knows.
 */
export type QuickEditMessage = {
    number: number;
    said_by: UserName;
    said_at: Timestamp;
    kind: RunCommandKind;
    text: string;
    question_id?: (string | null);
    status: RunCommandStatus;
};

