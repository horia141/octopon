/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { SourceChange } from './SourceChange';
import type { SourceFileDiff } from './SourceFileDiff';
/**
 * A change to the source of an app, with what it did to each file.
 */
export type SourceDiff = {
    change: SourceChange;
    files: Array<SourceFileDiff>;
};

