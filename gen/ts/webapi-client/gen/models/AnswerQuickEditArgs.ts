/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { EntityId } from './EntityId';
import type { QuickEditText } from './QuickEditText';
/**
 * Answer quick edit args.
 */
export type AnswerQuickEditArgs = {
    organisation_ref_id: EntityId;
    ref_id: EntityId;
    question_id: string;
    text: QuickEditText;
};

