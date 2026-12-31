// Wiring: says which file serves which address.
import type { RouteConfig } from "@react-router/dev/routes";
import { index, route } from "@react-router/dev/routes";

export default [
  index("routes/index.tsx"),
  route("healthz", "routes/healthz.tsx"),
] satisfies RouteConfig;
