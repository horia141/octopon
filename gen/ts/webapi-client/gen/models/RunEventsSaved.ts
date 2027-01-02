/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { RunEventId } from './RunEventId';
/**
 * All that a worker said up to here is saved, so it need not remember it any more.
 */
export type RunEventsSaved = {
    through: RunEventId;
    kind: RunEventsSaved.kind;
};
export namespace RunEventsSaved {
    export enum kind {
        RUN_EVENTS_SAVED = 'run-events-saved',
    }
}

