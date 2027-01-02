/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
/**
 * The next words of something that an agent is about to have said.
 *
 * It is only for those who watch. All of it comes as what the agent said, after it.
 *
 */
export type AgentWriting = {
    text: string;
    kind: AgentWriting.kind;
};
export namespace AgentWriting {
    export enum kind {
        AGENT_WRITING = 'agent-writing',
    }
}

