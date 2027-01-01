/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { AppTemplateName } from './AppTemplateName';
import type { AppTemplateVersion } from './AppTemplateVersion';
/**
 * A template, as people see it when they pick one.
 */
export type AppTemplate = {
    name: AppTemplateName;
    version: AppTemplateVersion;
    title: string;
    purpose: string;
    contents: string;
};

