/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { RunCommand } from './RunCommand';
import type { RunEvent } from './RunEvent';
import type { RunEventId } from './RunEventId';
import type { RunSummary } from './RunSummary';
/**
 * What is new in a run, since what whoever follows it knows of already.
 */
export type RunNews = {
    run?: (RunSummary | null);
    commands?: (Array<RunCommand> | null);
    events: Array<RunEvent>;
    through?: (RunEventId | null);
};

