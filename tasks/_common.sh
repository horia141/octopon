#!/usr/bin/env bash

# What several tasks need. They source it from the root of the repository.
#
# The scripts have to run on bash 3.2, which is what macOS has. It knows no `mapfile`, for one,
# and takes an empty array for a variable that is not set.

# The files that git knows or would add, by pathspec, one on each line.
repo_files() {
  git ls-files --cached --others --exclude-standard --deduplicate -- "$@" |
    while IFS= read -r file; do
      # One that was deleted, but not committed yet, is still listed.
      if [[ -f "$file" ]]; then echo "$file"; fi
    done
}

# The folder of each file it gets.
folders() {
  while IFS= read -r file; do echo "${file%/*}"; done
}

# The folder of each Python package in src. The browser tests are one too, but not in there.
python_packages() {
  repo_files 'src/**/pyproject.toml' | folders
}

# The folder of each TypeScript package in src that has tests.
ts_test_packages() {
  repo_files 'src/**/vitest.config.ts' | folders
}
