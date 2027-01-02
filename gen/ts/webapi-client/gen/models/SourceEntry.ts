/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { SourcePath } from './SourcePath';
/**
 * Something in a folder of the source of an app: another folder, or a file.
 */
export type SourceEntry = {
    path: SourcePath;
    is_folder: boolean;
    size?: (number | null);
};

