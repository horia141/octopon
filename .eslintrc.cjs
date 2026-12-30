/** @type {import("eslint").Linter.Config} */
module.exports = {
  root: true,
  overrides: [
    {
      files: ["**/*.toml"],
      parser: "toml-eslint-parser",
      plugins: ["toml"],
      extends: ["plugin:toml/recommended"],
    },
  ],
};
