/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
/**
 * Something that an agent said, all of it.
 */
export type AgentSaid = {
    text: string;
    cut_off: boolean;
    kind: AgentSaid.kind;
};
export namespace AgentSaid {
    export enum kind {
        AGENT_SAID = 'agent-said',
    }
}

