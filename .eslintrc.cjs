// Each package is checked with its own tsconfig, which has its aliases.
const typescript = (folder) => ({
  files: [`${folder}/**/*.{ts,tsx,mts}`],
  parserOptions: {
    tsconfigRootDir: __dirname,
    project: [`${folder}/tsconfig.json`],
  },
  settings: {
    "import/resolver": { typescript: { project: `${folder}/tsconfig.json` } },
  },
});

/** @type {import("eslint").Linter.Config} */
module.exports = {
  root: true,
  overrides: [
    {
      files: ["**/*.{ts,tsx,mts}"],
      env: { browser: true, node: true, es2022: true },
      parser: "@typescript-eslint/parser",
      parserOptions: {
        ecmaVersion: 2022,
        sourceType: "module",
        ecmaFeatures: { jsx: true },
      },
      plugins: [
        "@typescript-eslint",
        "react",
        "react-hooks",
        "jsx-a11y",
        "import",
      ],
      extends: [
        "eslint:recommended",
        "plugin:@typescript-eslint/recommended",
        "plugin:react/recommended",
        "plugin:react-hooks/recommended",
        "plugin:jsx-a11y/recommended",
        "plugin:import/errors",
        "plugin:import/warnings",
        "plugin:import/typescript",
        "prettier",
      ],
      rules: {
        "react/react-in-jsx-scope": "off",
        "react/jsx-uses-react": "off",
        "import/order": [
          "warn",
          {
            groups: [
              "builtin",
              "external",
              "internal",
              ["parent", "sibling", "index"],
            ],
            "newlines-between": "always",
            alphabetize: { order: "asc" },
          },
        ],
        "@typescript-eslint/no-unused-vars": [
          "warn",
          { argsIgnorePattern: "^_" },
        ],
        // Strata keeps what the last render gave in a ref, for what reads it later.
        "react-hooks/refs": "off",
        // Import by the alias of the package instead, as `~/` or `#/core/`.
        // An icon comes from its own file, as all of them together take the dev server
        // half a minute to load.
        "no-restricted-imports": [
          "error",
          {
            patterns: [".*"],
            paths: [
              {
                name: "@mui/icons-material",
                message: 'Import it as "@mui/icons-material/Menu".',
              },
            ],
          },
        ],
      },
      settings: { react: { version: "detect" } },
    },
    {
      // The service worker and its test, which the browser and vitest take as they are.
      files: ["src/webui/public/**/*.js"],
      env: { es2022: true, serviceworker: true },
      parserOptions: { ecmaVersion: 2022, sourceType: "module" },
      extends: ["eslint:recommended", "prettier"],
    },
    typescript("src/core"),
    typescript("src/desktop"),
    typescript("src/landing"),
    typescript("src/mobile"),
    typescript("src/shell"),
    typescript("src/webui"),
    {
      files: ["**/*.toml"],
      parser: "toml-eslint-parser",
      plugins: ["toml"],
      extends: ["plugin:toml/recommended"],
    },
  ],
};
