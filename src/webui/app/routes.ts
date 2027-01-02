// Wiring: says which file serves which address.
import type { RouteConfig } from "@react-router/dev/routes";
import { index, layout, prefix, route } from "@react-router/dev/routes";

export default [
  index("routes/index.tsx"),
  route("healthz", "routes/healthz.tsx"),
  route("frontdoor", "routes/frontdoor.tsx"),
  ...prefix("app", [
    layout("routes/app/signed-in.tsx", [
      index("routes/app/index.tsx"),
      route("account", "routes/app/account.tsx", [
        route("password", "routes/app/account/password.tsx"),
        route("devices/:deviceId", "routes/app/account/devices/$deviceId.tsx"),
      ]),
      route("organisations", "routes/app/organisations.tsx", [
        route("new", "routes/app/organisations/new.tsx"),
      ]),
      route(
        "organisations/:organisationId",
        "routes/app/organisations/$organisationId.tsx",
        [
          index("routes/app/organisations/$organisationId/index.tsx"),
          route("apps", "routes/app/organisations/$organisationId/apps.tsx", [
            route(
              "new",
              "routes/app/organisations/$organisationId/apps/new.tsx",
            ),
            route(
              ":appId",
              "routes/app/organisations/$organisationId/apps/$appId.tsx",
              [
                route(
                  "quick-edits",
                  "routes/app/organisations/$organisationId/apps/$appId/quick-edits.tsx",
                  [
                    route(
                      "new",
                      "routes/app/organisations/$organisationId/apps/$appId/quick-edits/new.tsx",
                    ),
                    route(
                      ":quickEditId",
                      "routes/app/organisations/$organisationId/apps/$appId/quick-edits/$quickEditId.tsx",
                    ),
                    route(
                      ":quickEditId/follow",
                      "routes/app/organisations/$organisationId/apps/$appId/quick-edits/$quickEditId/follow.ts",
                    ),
                    route(
                      ":quickEditId/outputs/:eventId",
                      "routes/app/organisations/$organisationId/apps/$appId/quick-edits/$quickEditId/outputs/$eventId.ts",
                    ),
                  ],
                ),
                route(
                  "files",
                  "routes/app/organisations/$organisationId/apps/$appId/files.tsx",
                  [
                    // The list around it shows the folder, so this has nothing to.
                    route(
                      "folder/*",
                      "routes/app/organisations/$organisationId/apps/$appId/files/folder.tsx",
                    ),
                    route(
                      "file/*",
                      "routes/app/organisations/$organisationId/apps/$appId/files/file.tsx",
                    ),
                  ],
                ),
                route(
                  "history",
                  "routes/app/organisations/$organisationId/apps/$appId/history.tsx",
                  [
                    route(
                      ":changeId",
                      "routes/app/organisations/$organisationId/apps/$appId/history/$changeId.tsx",
                    ),
                  ],
                ),
              ],
            ),
          ]),
          route("about", "routes/app/organisations/$organisationId/about.tsx", [
            index("routes/app/organisations/$organisationId/about/index.tsx"),
            route(
              "general",
              "routes/app/organisations/$organisationId/about/general.tsx",
            ),
            route(
              "members",
              "routes/app/organisations/$organisationId/about/members.tsx",
              [
                route(
                  "invite",
                  "routes/app/organisations/$organisationId/about/members/invite.tsx",
                ),
                route(
                  "invites/:inviteId",
                  "routes/app/organisations/$organisationId/about/members/invites/$inviteId.tsx",
                ),
                route(
                  ":memberId",
                  "routes/app/organisations/$organisationId/about/members/$memberId.tsx",
                ),
              ],
            ),
          ]),
        ],
      ),
    ]),
    route("devices/notifications", "routes/app/devices/notifications.tsx"),
    route("devices/seen", "routes/app/devices/seen.tsx"),
    ...prefix("lifecycle", [
      route(
        "email-verification/verify",
        "routes/app/lifecycle/email-verification/verify.tsx",
      ),
      route(
        "init/local/create-user",
        "routes/app/lifecycle/init/local/create-user.tsx",
      ),
      ...prefix("init/apple", [
        route("native", "routes/app/lifecycle/init/apple/native.tsx"),
        route("prepare", "routes/app/lifecycle/init/apple/prepare.tsx"),
        route("ready", "routes/app/lifecycle/init/apple/ready.tsx"),
        route(
          "create-or-login-user",
          "routes/app/lifecycle/init/apple/create-or-login-user.tsx",
        ),
      ]),
      ...prefix("init/google", [
        route("native", "routes/app/lifecycle/init/google/native.tsx"),
        route("prepare", "routes/app/lifecycle/init/google/prepare.tsx"),
        route("ready", "routes/app/lifecycle/init/google/ready.tsx"),
        route(
          "create-or-login-user",
          "routes/app/lifecycle/init/google/create-or-login-user.tsx",
        ),
      ]),
      route("invite/:inviteId", "routes/app/lifecycle/invite/$inviteId.tsx"),
      ...prefix("link/apple", [
        route("native", "routes/app/lifecycle/link/apple/native.tsx"),
        route("prepare", "routes/app/lifecycle/link/apple/prepare.tsx"),
        route("link-auth", "routes/app/lifecycle/link/apple/link-auth.tsx"),
      ]),
      ...prefix("link/google", [
        route("native", "routes/app/lifecycle/link/google/native.tsx"),
        route("prepare", "routes/app/lifecycle/link/google/prepare.tsx"),
        route("link-auth", "routes/app/lifecycle/link/google/link-auth.tsx"),
      ]),
      route("login/local/login", "routes/app/lifecycle/login/local/login.tsx"),
      route("logout", "routes/app/lifecycle/logout.tsx"),
      route(
        "util/local/reset-password",
        "routes/app/lifecycle/util/local/reset-password.tsx",
      ),
      route(
        "util/local/show-recovery-token",
        "routes/app/lifecycle/util/local/show-recovery-token.tsx",
      ),
    ]),
  ]),
] satisfies RouteConfig;
