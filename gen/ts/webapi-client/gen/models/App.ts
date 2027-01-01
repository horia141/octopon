/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { AppDescription } from './AppDescription';
import type { AppName } from './AppName';
import type { AppSourceKey } from './AppSourceKey';
import type { AppStatus } from './AppStatus';
import type { AppTemplateName } from './AppTemplateName';
import type { AppTemplateVersion } from './AppTemplateVersion';
import type { EntityId } from './EntityId';
import type { Timestamp } from './Timestamp';
/**
 * What people build. It belongs to an organisation, and not to who created it.
 */
export type App = {
    ref_id: EntityId;
    version: number;
    archived: boolean;
    archival_reason?: (string | null);
    created_time: Timestamp;
    last_modified_time: Timestamp;
    archived_time?: (Timestamp | null);
    name: AppName;
    organisation_ref_id: string;
    description?: (AppDescription | null);
    status: AppStatus;
    template: AppTemplateName;
    template_version: AppTemplateVersion;
    source_key: AppSourceKey;
};

