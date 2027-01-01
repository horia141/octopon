/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { SourceContent } from './SourceContent';
import type { SourceFileChange } from './SourceFileChange';
import type { SourcePath } from './SourcePath';
/**
 * What a change did to a file, line by line.
 */
export type SourceFileDiff = {
    path: SourcePath;
    old_path?: (SourcePath | null);
    change: SourceFileChange;
    content: SourceContent;
    lines: string;
};

