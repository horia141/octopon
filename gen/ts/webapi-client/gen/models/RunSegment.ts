/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { RunEventId } from './RunEventId';
/**
 * A file with some of what happened in a run, which is all from one worker.
 *
 * It has one event on each line, and never changes.
 *
 */
export type RunSegment = {
    first: RunEventId;
    last: RunEventId;
    object_key: string;
};

