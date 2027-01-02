/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
/**
 * The place of an event in its run.
 *
 * Each worker that a run gets has the next epoch, and numbers what it says from 1. So
 * all that a worker says comes after all that those before it said.
 *
 */
export type RunEventId = string;
