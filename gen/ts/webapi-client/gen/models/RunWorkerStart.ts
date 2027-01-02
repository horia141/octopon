/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { RunCommandGiven } from './RunCommandGiven';
import type { RunPayload } from './RunPayload';
/**
 * What a worker starts with. Before it, the worker does nothing.
 */
export type RunWorkerStart = {
    epoch: number;
    use_case: string;
    brief: RunPayload;
    session_id?: (string | null);
    cost_left_usd: number;
    commands: Array<RunCommandGiven>;
    kind: RunWorkerStart.kind;
};
export namespace RunWorkerStart {
    export enum kind {
        RUN_WORKER_START = 'run-worker-start',
    }
}

