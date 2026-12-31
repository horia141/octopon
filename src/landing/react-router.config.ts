import type { Config } from "@react-router/dev/config";

export default {
  // No server: every page is made when the site is built, and is a file from then on. A page
  // that is not listed here is not made at all.
  ssr: false,
  prerender: ["/"],
} satisfies Config;
