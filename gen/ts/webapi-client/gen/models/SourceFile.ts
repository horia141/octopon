/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { SourceContent } from './SourceContent';
import type { SourcePath } from './SourcePath';
/**
 * A file in the source of an app, with its text if it has some to show.
 */
export type SourceFile = {
    path: SourcePath;
    size: number;
    content: SourceContent;
    text: string;
};

