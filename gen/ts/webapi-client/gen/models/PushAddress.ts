/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
/**
 * Where a device gets its pushes: a channel, and what it needs to reach the device.
 *
 * It is written as the channel and then what the browser, the phone or the Mac gave, as in
 * `web-push {...}` or `apple 0a1b...`. It is masked in the mutation records and to
 * clients, who only ever give us one.
 *
 */
export type PushAddress = string;
