// Wiring: says which file serves which address. Each one is also in `prerender` in
// react-router.config.ts, as there is no server to make it later.
import type { RouteConfig } from "@react-router/dev/routes";
import { index } from "@react-router/dev/routes";

export default [index("routes/home.tsx")] satisfies RouteConfig;
