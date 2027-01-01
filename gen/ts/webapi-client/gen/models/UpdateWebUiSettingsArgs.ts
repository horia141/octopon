/* generated using openapi-typescript-codegen -- do not edit */
/* istanbul ignore file */
/* tslint:disable */
/* eslint-disable */
import type { ColorScheme } from './ColorScheme';
/**
 * Update web UI settings args.
 */
export type UpdateWebUiSettingsArgs = {
    color_scheme: {
        should_change: boolean;
        value?: ColorScheme;
    };
    use_expanded_rail: {
        should_change: boolean;
        value?: boolean;
    };
};

