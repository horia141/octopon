/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { EntityId } from './EntityId';
import type { OrganisationName } from './OrganisationName';
/**
 * Update organisation args.
 */
export type UpdateOrganisationArgs = {
    organisation_ref_id: EntityId;
    name: {
        should_change: boolean;
        value?: OrganisationName;
    };
};

