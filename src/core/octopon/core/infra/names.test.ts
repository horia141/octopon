// @vitest-environment node
import { readFileSync } from "node:fs";
import { join } from "node:path";

import { describe, expect, it } from "vitest";

import * as names from "#/core/infra/names";

const SRC = join(import.meta.dirname, "../../../..");
const PYTHON = [
  "webapi/srv/octopon/webapi/config.py",
  "alib/py/framework/jupiter/framework/base/trace_id.py",
]
  .map((path) => readFileSync(join(SRC, path), "utf8"))
  .join("\n");

describe("the names", () => {
  it.each(Object.entries(names))("has %s as the server does", (name, value) => {
    expect(PYTHON).toContain(`${name}: Final[str] = "${value}"`);
  });
});
