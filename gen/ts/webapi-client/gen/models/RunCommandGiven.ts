/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { RunCommandKind } from './RunCommandKind';
/**
 * Something that a worker is to have its agent do. It can come more than once.
 */
export type RunCommandGiven = {
    epoch: number;
    number: number;
    what: RunCommandKind;
    text: string;
    question_id?: (string | null);
    kind: RunCommandGiven.kind;
};
export namespace RunCommandGiven {
    export enum kind {
        RUN_COMMAND_GIVEN = 'run-command-given',
    }
}

