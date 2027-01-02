/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
/**
 * Something that an agent has to know before it can go on.
 */
export type AgentQuestion = {
    question_id: string;
    text: string;
    choices: Array<string>;
    kind: AgentQuestion.kind;
};
export namespace AgentQuestion {
    export enum kind {
        AGENT_QUESTION = 'agent-question',
    }
}

