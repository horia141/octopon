#!/usr/bin/env bash

# What several tasks need. They source it from the root of the repository.

# The files that git knows or would add, by pathspec, one on each line.
repo_files() {
  git ls-files --cached --others --exclude-standard --deduplicate -- "$@" |
    while IFS= read -r file; do
      # One that was deleted, but not committed yet, is still listed.
      if [[ -f "$file" ]]; then echo "$file"; fi
    done
}

# The folder of each Python package in src.
python_packages() {
  repo_files 'src/**/pyproject.toml' | xargs -r -n 1 dirname
}

# The folder of each TypeScript package in src that has tests.
ts_test_packages() {
  repo_files 'src/**/vitest.config.ts' | xargs -r -n 1 dirname
}
