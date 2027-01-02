import { describe, expect, it } from "vitest";

import {
  ACCOUNT_PATH,
  appFile,
  appFolder,
  appHistory,
  appPath,
  appQuickEdits,
  devicePath,
  extractFileFromPath,
  extractFolderFromPath,
  folderOf,
  isAppPath,
  isSignedInPath,
  RefIdSchema,
  extractBranchFromPath,
  extractOrganisationFromPath,
  extractTrunkFromPath,
  organisationAbout,
  organisationHome,
  organisationMembers,
  organisationGeneral,
} from "#/core/infra/routes";

describe("the parts of an address", () => {
  it.each([
    [
      "/app/organisations/12/apps/7/settings",
      "/app/organisations/12/apps",
      "/app/organisations/12/apps/7",
    ],
    [
      "/app/organisations/12/apps",
      "/app/organisations/12/apps",
      "/app/organisations/12/apps",
    ],
    ["/app/organisations/new", "/app/organisations", "/app/organisations/new"],
    ["/app/devices/3", "/app/devices", "/app/devices/3"],
    ["/app", "/app", "/app"],
  ])("of %s are %s and %s", (path, trunk, branch) => {
    expect(extractTrunkFromPath(path)).toBe(trunk);
    expect(extractBranchFromPath(path)).toBe(branch);
  });
});

describe("the organisation of an address", () => {
  it.each([
    ["/app/organisations/12", "12"],
    ["/app/organisations/12/apps/7", "12"],
    ["/app/organisations/new", null],
    ["/app/organisations", null],
    ["/app/account", null],
  ])("of %s is %s", (path, refId) => {
    expect(extractOrganisationFromPath(path)).toBe(refId);
  });

  it("has its apps as where somebody gets", () => {
    expect(extractOrganisationFromPath(organisationHome("12"))).toBe("12");
    expect(organisationHome("12")).toBe("/app/organisations/12/apps");
  });

  it("has a place next to them for what is general and for its members", () => {
    const about = organisationAbout("12");

    expect(about).toBe("/app/organisations/12/about");
    expect(organisationGeneral("12")).toBe(`${about}/general`);
    expect(organisationMembers("12")).toBe(`${about}/members`);
    expect(extractTrunkFromPath(`${organisationMembers("12")}/31`)).toBe(about);
  });
});

describe("an id in an address", () => {
  it.each([
    ["12", true],
    ["abc", false],
    ["-1", false],
    ["", false],
    ["99999999999", false],
  ])("can be %s: %s", (raw, can) => {
    expect(RefIdSchema.safeParse(raw).success).toBe(can);
  });
});

describe("a page only for who is signed in", () => {
  it.each([
    ["/app", true],
    [ACCOUNT_PATH, true],
    ["/app/organisations/12/apps", true],
    ["/app/lifecycle/login/local/login", false],
    ["/app/lifecycle", false],
    ["/apples", false],
    ["/", false],
  ])("is at %s: %s", (path, is) => {
    expect(isSignedInPath(path)).toBe(is);
  });
});

describe("the pages of the app", () => {
  it.each([
    ["/app", true],
    ["/app/lifecycle/login/local/login", true],
    [devicePath("3"), true],
    ["/", false],
    ["/apples", false],
    ["/healthz", false],
  ])("have %s among them: %s", (path, isOne) => {
    expect(isAppPath(path)).toBe(isOne);
  });
});

describe("the addresses in an app", () => {
  const files = "/app/organisations/12/apps/7/files";

  it("have the folder or the file", () => {
    expect(appPath("12", "7")).toBe("/app/organisations/12/apps/7");
    expect(appFolder("12", "7", "")).toBe(files);
    expect(appFolder("12", "7", "src/core")).toBe(`${files}/folder/src/core`);
    expect(appFile("12", "7", "src/a.py")).toBe(`${files}/file/src/a.py`);
    expect(appHistory("12", "7")).toBe(`${appPath("12", "7")}/history`);
    expect(appHistory("12", "7", "a1")).toBe(`${appHistory("12", "7")}/a1`);
    const quickEdits = `${appPath("12", "7")}/quick-edits`;
    expect(appQuickEdits("12", "7")).toBe(quickEdits);
    expect(appQuickEdits("12", "7", "5")).toBe(`${quickEdits}/5`);
  });

  it.each([
    "src",
    "src/core",
    "a folder/100% #1?",
    "src/%2F",
    "files/folder/x",
    "ünï/[a]",
  ])("say that the folder is %s", (folder) => {
    expect(extractFolderFromPath(appFolder("12", "7", folder))).toBe(folder);
    const file = appFile("12", "7", `${folder}/a.py`);
    expect(extractFolderFromPath(file)).toBe(folder);
    expect(extractFileFromPath(file)).toBe(`${folder}/a.py`);
  });

  it("say that it is the top one", () => {
    expect(extractFolderFromPath(files)).toBe("");
    expect(extractFolderFromPath(appFile("12", "7", "README.md"))).toBe("");
    expect(extractFolderFromPath(appPath("12", "7"))).toBe("");
    expect(extractFileFromPath(files)).toBe("");
    expect(folderOf("src/core/a.py")).toBe("src/core");
  });
});
