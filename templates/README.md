# Templates

What an app starts with. Each folder is a template: `template.yaml` describes it, and `files` is what an
app gets a copy of. Nothing in it runs in ThoughtForge.

[The license](LICENSE) is not that of the rest of the repository: anybody can do anything with what is in
here.

## What `template.yaml` has

| Key | What it is |
| --- | --- |
| `name` | That of the folder. An app remembers it, so it cannot change |
| `title`, `purpose`, `contents` | What people see when they pick one: what it is called, who or what it is for, and what is in it |
| `version` | Goes up with every change to the files: the last number for a fix, the middle one for the rest |
| `checksum` | Of the files of that version. `mise run check` says what it should be |

## What is filled in

| In a file | Becomes | Use it |
| --- | --- | --- |
| `{{name}}` | `Ada's "Big" App` | In Markdown, and between double quotes elsewhere. It is escaped for both |
| `{{slug}}` | `ada-s-big-app` | For a command, or a package of npm or PyPI. At most 40 characters |
| `{{package}}` | `ada_s_big_app` | For a Python package |

The last two also go in the names of files and folders. Code is better off without the name, as a
formatter may want to write it in another way. It can read it from a JSON file, as the sites do.

## Changing one

- Every template has the tasks `install`, `check`, `lint:fix` and `test`, and its own checks pass from the
  start. `mise run test:templates` makes an app from each and tries that, with an awkward name.
- It stands on its own. What two of them share is there twice.
- Tools have fixed versions, and packages a lock file.
- To change or update the packages of one, make an app from it and work there:
  1. `mise exec -- python tasks/_resources/test/make_apps.py <folder> <template> --name Placeholder` makes one.
  2. Change its packages there, say with `uv lock --upgrade`, or `pnpm update`.
  3. Copy the lock file back, and put `{{slug}}` where `uv.lock` says `placeholder`.
