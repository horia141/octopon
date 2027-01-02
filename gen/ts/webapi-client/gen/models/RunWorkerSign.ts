/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
/**
 * The worker of a run is still there, or is about to leave.
 *
 * It leaves when there was nothing to do for a while. The next thing that the run is told
 * takes another worker.
 *
 */
export type RunWorkerSign = {
    leaving: boolean;
    kind: RunWorkerSign.kind;
};
export namespace RunWorkerSign {
    export enum kind {
        RUN_WORKER_SIGN = 'run-worker-sign',
    }
}

