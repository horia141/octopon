# The landing page

The public site. It is made with [React Router](https://reactrouter.com), and is only files once
it is built.

- `app/routes.ts` lists the addresses, and `app/routes` has a file for each. A new one also goes in
  `prerender` in `react-router.config.ts`, or it is not built.
- `mise run build:landing` builds it into `build/client`. Where its links lead is decided then, by
  `WEBUI_URL`. The build stops if that is not set.
