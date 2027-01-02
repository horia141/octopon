/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { RunCommandStatus } from './RunCommandStatus';
/**
 * What became of something that a run was told.
 */
export type RunCommandChanged = {
    number: number;
    status: RunCommandStatus;
    kind: RunCommandChanged.kind;
};
export namespace RunCommandChanged {
    export enum kind {
        RUN_COMMAND_CHANGED = 'run-command-changed',
    }
}

