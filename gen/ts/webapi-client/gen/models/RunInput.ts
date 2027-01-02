/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { RunCommandGiven } from './RunCommandGiven';
import type { RunEventsSaved } from './RunEventsSaved';
import type { RunWorkerStart } from './RunWorkerStart';
/**
 * Something that the server tells a worker.
 */
export type RunInput = {
    what: (RunWorkerStart | RunCommandGiven | RunEventsSaved);
};

