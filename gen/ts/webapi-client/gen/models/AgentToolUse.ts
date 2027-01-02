/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
/**
 * Something that an agent did, such as reading a file or running a command.
 *
 * It comes twice with the same id: when it starts, and with the output once it is over.
 *
 */
export type AgentToolUse = {
    tool_use_id: string;
    tool: string;
    about: string;
    output?: (string | null);
    failed: boolean;
    cut_off: boolean;
    kind: AgentToolUse.kind;
};
export namespace AgentToolUse {
    export enum kind {
        AGENT_TOOL_USE = 'agent-tool-use',
    }
}

