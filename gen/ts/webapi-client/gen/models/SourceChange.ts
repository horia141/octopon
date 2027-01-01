/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { SourceChangeId } from './SourceChangeId';
import type { Timestamp } from './Timestamp';
/**
 * A change to the source of an app: who made it, when, and why.
 */
export type SourceChange = {
    id: SourceChangeId;
    author: string;
    made_at: Timestamp;
    title: string;
    text: string;
};

