/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { AppDescription } from './AppDescription';
import type { AppName } from './AppName';
import type { AppTemplateName } from './AppTemplateName';
import type { EntityId } from './EntityId';
/**
 * Create app args.
 */
export type CreateAppArgs = {
    organisation_ref_id: EntityId;
    name: AppName;
    description?: (AppDescription | null);
    template: AppTemplateName;
};

